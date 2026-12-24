"""Specification format and its translation to SMT formulas.

A specification lists inputs, intermediate quantities and one output. Its requirements are
written in a small subset of Python expressions and are translated to Z3 formulas over the reals.
Arrays have a fixed length n for each query, so every array is a list of n real variables.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

import yaml
import z3


@dataclass(frozen=True)
class Requirement:
    id: str
    formula: str
    source: str | None = None  # None marks an assumption that the notes do not state


@dataclass
class Spec:
    name: str
    function: str
    inputs: dict[str, str]  # name -> "array" | "real"
    output: str
    intermediates: dict[str, str] = field(default_factory=dict)
    pre: list[Requirement] = field(default_factory=list)
    post: list[Requirement] = field(default_factory=list)
    hints: list[dict] = field(default_factory=list)  # inputs that appear in the notes
    min_length: int = 1

    def assumptions(self) -> list[Requirement]:
        return [r for r in self.pre + self.post if r.source is None]


def load_specs(path: str | Path) -> list[Spec]:
    """Load the candidate specifications in a YAML file (one to three)."""
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    req = lambda items: [Requirement(**r) for r in items or []]
    specs = []
    for cand in data.get("candidates") or [{"name": data.get("name", "S")}]:
        specs.append(
            Spec(
                name=cand["name"],
                function=data["function"],
                inputs=data["inputs"],
                output=data["output"],
                intermediates=data.get("intermediates") or {},
                pre=req(data.get("precondition")),
                post=req(data.get("postcondition")) + req(cand.get("postcondition")),
                hints=data.get("hints") or [],
                min_length=data.get("min_length", 1),
            )
        )
    return specs


def variables(decls: dict[str, str], n: int, suffix: str = "") -> dict:
    """Create Z3 variables: a list of n reals for an array, one real otherwise."""
    return {
        name: [z3.Real(f"{name}{suffix}_{i}") for i in range(n)] if kind == "array" else z3.Real(f"{name}{suffix}")
        for name, kind in decls.items()
    }


def flatten(env: dict) -> list:
    return [v for value in env.values() for v in (value if isinstance(value, list) else [value])]


class Translator(ast.NodeVisitor):
    """Translate one requirement to a Z3 formula. Arrays are handled elementwise."""

    def __init__(self, env: dict):
        self.env = env
        self.side: list = []  # definitions of square roots, divisors that must not be zero
        self.roots: list = []  # variables introduced for square roots

    def visit_Expression(self, node):
        return self.visit(node.body)

    def visit_Constant(self, node):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError(f"unsupported constant {node.value!r}")
        return z3.RealVal(Fraction(str(node.value)))

    def visit_Name(self, node):
        if node.id not in self.env:
            raise ValueError(f"unknown name {node.id!r}")
        return self.env[node.id]

    def visit_UnaryOp(self, node):
        if not isinstance(node.op, ast.USub):
            raise ValueError("unsupported unary operator")
        return self._map(lambda a: -a, self.visit(node.operand))

    def visit_BinOp(self, node):
        left = self.visit(node.left)
        if isinstance(node.op, ast.Pow):
            if not (isinstance(node.right, ast.Constant) and isinstance(node.right.value, int) and node.right.value >= 1):
                raise ValueError("only positive integer powers are supported")
            return self._map(lambda a: z3.Product([a] * node.right.value), left)
        ops = {
            ast.Add: lambda a, b: a + b,
            ast.Sub: lambda a, b: a - b,
            ast.Mult: lambda a, b: a * b,
            ast.Div: self._divide,
        }
        if type(node.op) not in ops:
            raise ValueError(f"unsupported operator {type(node.op).__name__}")
        return self._map(ops[type(node.op)], left, self.visit(node.right))

    def visit_Compare(self, node):
        ops = {
            ast.Eq: lambda a, b: a == b,
            ast.Gt: lambda a, b: a > b,
            ast.GtE: lambda a, b: a >= b,
            ast.Lt: lambda a, b: a < b,
            ast.LtE: lambda a, b: a <= b,
        }
        if len(node.ops) != 1 or type(node.ops[0]) not in ops:
            raise ValueError("only single comparisons are supported")
        result = self._map(ops[type(node.ops[0])], self.visit(node.left), self.visit(node.comparators[0]))
        return z3.And(result) if isinstance(result, list) else result

    def visit_Call(self, node):
        name = node.func.id if isinstance(node.func, ast.Name) else None
        if name in ("min", "max") and len(node.args) == 2 and not node.keywords:
            smaller = name == "min"
            a, b = (self.visit(arg) for arg in node.args)  # elementwise, like np.minimum
            return self._map(lambda p, q: z3.If(p < q if smaller else p > q, p, q), a, b)
        if len(node.args) != 1 or node.keywords:
            raise ValueError(f"wrong number of arguments for {name}")
        arg = self.visit(node.args[0])
        if name == "sqrt":
            return self._map(self._sqrt, arg)
        if not isinstance(arg, list):
            raise ValueError(f"{name} expects an array")
        if name == "sum":
            return z3.Sum(arg)
        if name == "len":
            return z3.RealVal(len(arg))
        if name in ("min", "max"):
            best = arg[0]
            for a in arg[1:]:
                best = z3.If(a < best if name == "min" else a > best, a, best)
            return best
        raise ValueError(f"unsupported function {name!r}")

    def generic_visit(self, node):
        raise ValueError(f"unsupported syntax {type(node).__name__}")

    def _sqrt(self, a):
        # r = sqrt(a) is encoded as r >= 0 and r*r = a
        r = z3.FreshReal("sqrt")
        self.roots.append(r)
        self.side.append(z3.And(r >= 0, r * r == a))
        return r

    def _divide(self, a, b):
        # Z3 gives a / 0 an arbitrary value, but in a specification it is undefined
        known = any(z3.eq(condition, b != 0) for condition in self.side)
        if not known and not (z3.is_rational_value(b) and b.as_fraction() != 0):
            self.side.append(b != 0)
        return a / b

    @staticmethod
    def _map(f, *args):
        lengths = {len(a) for a in args if isinstance(a, list)}
        if not lengths:
            return f(*args)
        n = lengths.pop()
        return [f(*(a[i] if isinstance(a, list) else a for a in args)) for i in range(n)]


def translate(req: Requirement, env: dict):
    """Return the Z3 formula of a requirement and the variables introduced for square roots."""
    tr = Translator(env)
    try:
        formula = tr.visit(ast.parse(req.formula, mode="eval"))
    except (ValueError, SyntaxError) as err:
        raise ValueError(f"{req.id}: {err} in {req.formula!r}") from err
    return (z3.And(formula, *tr.side) if tr.side else formula), tr.roots


FUNCTIONS = {"sum", "sqrt", "min", "max", "len"}


def unaligned_names(spec: Spec) -> list[tuple[str, str]]:
    """Names in formulas that match no input, intermediate quantity or output."""
    known = {*spec.inputs, *spec.intermediates, spec.output, *FUNCTIONS}
    return [
        (r.id, node.id)
        for r in spec.pre + spec.post
        for node in ast.walk(ast.parse(r.formula, mode="eval"))
        if isinstance(node, ast.Name) and node.id not in known
    ]
