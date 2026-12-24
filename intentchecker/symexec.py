"""Check Python code against a confirmed specification by symbolic execution.

The code runs unmodified on NumPy arrays (or lists, if it does not use NumPy) whose elements are
symbolic values. A branch on a symbolic condition is explored in both directions, as far as the
solver finds them feasible. Pure Python code that this small executor cannot analyze is passed to
CrossHair.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import numpy as np
import z3

from .checks import SILENT, example_length, expected_result, fix, lengths, post, pre, read, small_inputs, valid
from .contract import LARGEST, SMALLEST, run_crosshair
from .smt import Query, SmtLog
from .spec import Spec, variables

MAX_PATHS = 64
TOLERANCE = 1e-9


class Unsupported(Exception):
    """The code uses an operation that the prototype cannot execute symbolically."""


class Explorer:
    """Replays the code once per path; `decisions` fixes the outcome of each branch."""

    def __init__(self, assumptions):
        self.assumptions = assumptions
        self.todo: list[list[bool]] = [[]]

    def start(self, decisions):
        self.decisions, self.taken, self.path = decisions, [], []

    def branch(self, condition) -> bool:
        k = len(self.taken)
        if k < len(self.decisions):
            choice = self.decisions[k]
        else:
            feasible = [c for c in (True, False) if self._feasible(condition if c else z3.Not(condition))]
            if not feasible:
                raise Unsupported("infeasible path")
            choice = feasible[0]
            if len(feasible) == 2:
                self.todo.append(self.taken + [False])
        self.taken.append(choice)
        self.path.append(condition if choice else z3.Not(condition))
        return choice

    def _feasible(self, condition):
        parts = [*self.assumptions, *(("path", c) for c in self.path), ("branch", condition)]
        return Query("feasible branch", parts).check() != "unsat"


def lift(value):
    if isinstance(value, Sym):
        return value.e
    if isinstance(value, (bool, np.bool_)):
        raise Unsupported("Boolean used as a number")
    if isinstance(value, (int, np.integer)):
        return z3.RealVal(int(value))
    if isinstance(value, (float, np.floating)) and math.isfinite(value):
        return z3.RealVal(Fraction(str(float(value))))
    if isinstance(value, Fraction):
        return z3.RealVal(value)
    raise Unsupported(f"value of type {type(value).__name__}")


class SymBool:
    def __init__(self, e, explorer):
        self.e, self.x = e, explorer

    def __bool__(self):
        return self.x.branch(self.e)


class Sym:
    """A symbolic real number."""

    __array_priority__ = 1000

    def __init__(self, e, explorer):
        self.e, self.x = e, explorer

    def _op(self, f, *others):
        return Sym(f(self.e, *(lift(o) for o in others)), self.x)

    def __add__(self, o): return self._op(lambda a, b: a + b, o)
    def __radd__(self, o): return self._op(lambda a, b: b + a, o)
    def __sub__(self, o): return self._op(lambda a, b: a - b, o)
    def __rsub__(self, o): return self._op(lambda a, b: b - a, o)
    def __mul__(self, o): return self._op(lambda a, b: a * b, o)
    def __rmul__(self, o): return self._op(lambda a, b: b * a, o)
    def __neg__(self): return self._op(lambda a: -a)
    def __pos__(self): return self
    def __abs__(self): return self._op(lambda a: z3.If(a >= 0, a, -a))

    def __truediv__(self, o): return self._divide(self.e, lift(o))
    def __rtruediv__(self, o): return self._divide(lift(o), self.e)

    def _divide(self, a, b):
        if self.x.branch(b == 0):
            raise ZeroDivisionError("division by zero")
        return Sym(a / b, self.x)

    def __pow__(self, k):
        if isinstance(k, (float, np.floating)) and float(k) == 0.5:
            return self.sqrt()
        if not (isinstance(k, (int, float, np.number)) and float(k).is_integer()):
            raise Unsupported(f"power {k!r}")
        k = int(k)
        if k == 0:
            return Sym(z3.RealVal(1), self.x)
        power = Sym(z3.Product([self.e] * abs(k)), self.x)
        return power if k > 0 else 1 / power

    def sqrt(self):
        r = z3.FreshReal("sqrt")
        if self.x.branch(self.e < 0):
            raise ValueError("square root of a negative number")
        self.x.path.append(z3.And(r >= 0, r * r == self.e))
        return Sym(r, self.x)

    def conjugate(self): return self

    @property
    def real(self): return self

    def _cmp(self, f, o): return SymBool(f(self.e, lift(o)), self.x)
    def __lt__(self, o): return self._cmp(lambda a, b: a < b, o)
    def __le__(self, o): return self._cmp(lambda a, b: a <= b, o)
    def __gt__(self, o): return self._cmp(lambda a, b: a > b, o)
    def __ge__(self, o): return self._cmp(lambda a, b: a >= b, o)
    def __eq__(self, o): return self._cmp(lambda a, b: a == b, o)
    def __ne__(self, o): return self._cmp(lambda a, b: a != b, o)
    __hash__ = None

    def __float__(self): raise Unsupported("conversion to float")
    def __int__(self): raise Unsupported("conversion to int")


@dataclass
class Report:
    """verdict is 'verified', 'violated', 'tested' or 'undecided'."""

    verdict: str
    detail: str = ""
    inputs: dict | None = None
    expected: float | None = None
    actual: float | str | None = None
    found_by: str = ""


def uses_numpy(func) -> bool:
    return any(value is np for value in getattr(func, "__globals__", {}).values())


def run_concrete(func, spec: Spec, values: dict):
    array = (lambda v: np.array(v, dtype=float)) if uses_numpy(func) else (lambda v: [float(x) for x in v])
    args = [array(v) if isinstance(v, list) else float(v) for v in (values[k] for k in spec.inputs)]
    try:
        with np.errstate(all="ignore"):
            return float(func(*args))
    except Exception as err:  # the checked code may fail in any way
        return f"{type(err).__name__}: {err}"


def replay(func, spec: Spec, values: dict, found_by: str) -> Report | None:
    """Run the code with floating-point numbers; return a report if it violates the contract."""
    if not valid(spec, values):
        return None
    want = expected_result(spec, values)
    if want is None:
        return None
    want, got = float(want), run_concrete(func, spec, values)
    if isinstance(got, float) and math.isclose(got, want, rel_tol=TOLERANCE, abs_tol=TOLERANCE):
        return None
    return Report("violated", "", values, want, got, found_by)


def check_code(
    func, spec: Spec, bound: int = 3, engine: str = "auto", target: str = "", seconds: float = 20, log: SmtLog = SILENT
) -> Report:
    """Compare code with the specification for all arrays of up to `bound` elements.

    engine is 'builtin' (the executor in this file), 'crosshair', or 'auto': first the built-in
    executor and then, for pure Python code that it could not analyze, CrossHair. CrossHair needs
    `target`, the location of the code as path/to/file.py:function.
    """
    if engine != "crosshair":
        report = execute(func, spec, bound, log)
        if report.verdict != "tested" or engine == "builtin" or uses_numpy(func) or not target:
            return report
    elif uses_numpy(func) or not target:
        raise ValueError("CrossHair is used only for Python code without NumPy, given as file.py:function")
    return check_with_crosshair(func, spec, bound, target, seconds)


def check_with_crosshair(func, spec: Spec, bound: int, target: str, seconds: float) -> Report:
    outcome, values = run_crosshair(spec, target, bound, seconds)
    if outcome == "violation" and (bad := replay(func, spec, values, "CrossHair")) is not None:
        return bad
    if outcome == "confirmed":
        size = f" and up to {bound} elements" if "array" in spec.inputs.values() else ""
        return Report("verified", f"by CrossHair, for zero and magnitudes from {SMALLEST} to {LARGEST}{size}")
    return Report("tested", f"CrossHair found no violation in {seconds:g} s, which is not a proof")


def execute(func, spec: Spec, bound: int, log: SmtLog = SILENT) -> Report:
    undecided = False
    try:
        for n in range(spec.min_length, bound + 1):
            queries = []
            for x, q in path_queries(func, spec, n):
                queries.append(q)
                answer = q.check()
                undecided |= answer == "unknown"
                if answer == "sat":
                    if (bad := confirm(func, spec, bound, n, x, q, log)) is not None:
                        return bad
                    undecided = True
            if n == example_length(spec, bound):
                log.write(f"no_violation_{func.__name__}", *queries)
    except (Unsupported, TypeError, AttributeError) as err:
        return run_tests(func, spec, bound, f"not executed symbolically: {err}")
    if undecided:
        return run_tests(func, spec, bound, "the solver did not decide every query")
    return Report("verified", f"for all valid inputs with up to {bound} elements, in real arithmetic")


def path_queries(func, spec: Spec, n: int):
    """One query per path through the code: can its result differ from the specified one?"""
    where = f"{Path(func.__code__.co_filename).name}:{func.__name__}"
    x = variables(spec.inputs, n)
    assumptions = pre(spec, x)
    explorer, count = Explorer(assumptions), 0
    while explorer.todo:
        count += 1
        if count > MAX_PATHS:
            raise Unsupported(f"more than {MAX_PATHS} paths")
        explorer.start(explorer.todo.pop())
        array = (lambda v: np.array(v, dtype=object)) if uses_numpy(func) else list
        wrap = lambda v: array([Sym(e, explorer) for e in v]) if isinstance(v, list) else Sym(v, explorer)
        own, formulas, _ = post(spec, x, n)
        y, code = own[spec.output], z3.Real("code!result")
        title = f"{where}, arrays of length {n}, path {count}: can the code violate the specification?\nsat: yes, unsat: no"
        try:
            out = lift(func(*(wrap(x[k]) for k in spec.inputs)))
            violation = formulas + [("result of the code", code == out), ("the code differs from the specification", code != y)]
        except (ZeroDivisionError, ValueError):
            title, violation = f"{where}, arrays of length {n}, path {count}: can the code fail on a valid input?", []
        path = [("branches taken by the code, including divisions by a nonzero number", z3.And(explorer.path))] if explorer.path else []
        parts = assumptions + path + violation
        yield x, Query(title, parts, show=[y, code] if violation else [])


def confirm(func, spec: Spec, bound: int, n: int, x: dict, q: Query, log: SmtLog) -> Report | None:
    """Replay a violation with floating-point numbers, preferably on an input that is easy to read."""
    readable = itertools.islice(small_inputs(spec, bound), 50)
    for values in itertools.chain(readable, [read(q, x)]):
        bad = replay(func, spec, values, "symbolic execution, replayed with floating-point numbers")
        if bad is None:
            continue
        shown = [q]
        if lengths(values) == n:  # the same query for the reported input
            at_input = Query("The same query for the reported input", fix(x, values) + q.parts, q.show)
            if at_input.check() == "sat":
                shown.append(at_input)
        q.show = []  # the values of an arbitrary counterexample are not informative
        log.write(f"violation_{func.__name__}", *shown)
        return bad
    return None


def run_tests(func, spec: Spec, bound: int, reason: str, limit: int = 200) -> Report:
    count = 0
    for values in small_inputs(spec, bound):
        if (bad := replay(func, spec, values, "running small inputs")) is not None:
            return bad
        count += 1
        if count == limit:
            break
    return Report("tested", f"on {count} inputs; {reason}")

