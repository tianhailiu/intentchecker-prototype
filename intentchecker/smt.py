"""SMT queries: solve them with Z3 and write the same formulas as readable SMT-LIB files."""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

import z3

TIMEOUT_MS = 20_000
z3.set_param("pp.min_alias_size", 1_000_000)  # print formulas without `let`
z3.set_param("pp.max_depth", 1_000_000)


def number(value) -> Fraction | float:
    """Convert a Z3 value; irrational algebraic numbers become floats."""
    if z3.is_algebraic_value(value):
        return float(value.approx(15).as_fraction())
    return value.as_fraction()


@dataclass
class Query:
    """A satisfiability query: a title and assertions, each with a comment."""

    title: str
    parts: list[tuple[str, z3.BoolRef]]
    show: list = field(default_factory=list)  # terms whose values are reported if the answer is sat
    answer: str = ""
    model: z3.ModelRef | None = None

    def check(self) -> str:
        s = z3.Solver()
        s.set("timeout", TIMEOUT_MS)
        s.add(*(formula for _, formula in self.parts))
        self.answer = str(s.check())
        self.model = s.model() if self.answer == "sat" else None
        return self.answer

    def value(self, term) -> Fraction | float:
        return number(self.model.eval(term, model_completion=True))

    def body(self) -> str:
        """Declarations, commented assertions and check-sat."""
        lines = [f"(declare-const {v.sexpr()} Real)" for v in constants(f for _, f in self.parts)]
        for comment, formula in self.parts:
            lines += ["", f"; {comment}", f"(assert {formula.sexpr()})"]
        lines.append(f"\n(check-sat) ; answer: {self.answer}")
        if self.model is not None and self.show:
            values = ", ".join(f"{t.sexpr()} = {float(self.value(t)):.6g}" for t in self.show)
            lines.append(f"(get-value ({' '.join(t.sexpr() for t in self.show)})) ; {values}")
        return "\n".join(lines)


def constants(formulas) -> list:
    """Free variables in the order in which they first occur."""
    found, seen = {}, set()

    def visit(e):
        if e.get_id() in seen:
            return
        seen.add(e.get_id())
        if z3.is_quantifier(e):
            visit(e.body())
        elif z3.is_const(e) and e.decl().kind() == z3.Z3_OP_UNINTERPRETED:
            found[e.get_id()] = e
        else:
            for child in e.children():
                visit(child)

    kept = list(formulas)  # keep references, because Z3 reuses the ids of deleted terms
    for f in kept:
        visit(f)
    return list(found.values())


class SmtLog:
    """Writes the decisive queries of a run to a folder; does nothing without a folder."""

    def __init__(self, folder: str | Path | None = None):
        self.folder = Path(folder) if folder else None

    def write(self, name: str, *queries: Query) -> None:
        if self.folder is None:
            return
        self.folder.mkdir(parents=True, exist_ok=True)
        quantified = any(z3.is_quantifier(f) for q in queries for _, f in q.parts)
        text = [f"(set-option :produce-models true)\n(set-logic {'NRA' if quantified else 'QF_NRA'})"]
        for q in queries:
            comment = "; " + q.title.replace("\n", "\n; ")
            block = f"{comment}\n{q.body()}"
            text.append(block if len(queries) == 1 else f"(push 1)\n{block}\n(pop 1)")
        (self.folder / f"{name}.smt2").write_text("\n\n".join(text) + "\n", encoding="utf-8")
