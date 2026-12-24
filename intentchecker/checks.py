"""Consistency and ambiguity checks on specifications (the specification loop)."""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from fractions import Fraction

import z3

from .smt import Query, SmtLog
from .spec import Spec, flatten, translate, variables

SILENT = SmtLog()


@dataclass
class Finding:
    """verdict is 'ok', 'inconsistency', 'ambiguity' or 'undecided'."""

    verdict: str
    inputs: dict | None = None
    results: dict = field(default_factory=dict)  # candidate name -> result(s)
    conflict: list[str] = field(default_factory=list)  # ids of conflicting requirements


def fix(env: dict, values: dict) -> list:
    """Constrain the input variables to concrete values."""
    out = []
    for name, var in env.items():
        val = values[name]
        for v, a in zip(var, val) if isinstance(var, list) else [(var, val)]:
            out.append(v == z3.RealVal(a if isinstance(a, Fraction) else Fraction(str(a))))
    return [("concrete input", z3.And(out))]


def read(query: Query, env: dict) -> dict:
    return {k: [query.value(x) for x in v] if isinstance(v, list) else query.value(v) for k, v in env.items()}


def label(req) -> str:
    return f"{req.id}: {req.formula}"


def pre(spec: Spec, x: dict) -> list:
    return [(f"precondition {label(r)}", translate(r, x)[0]) for r in spec.pre]


def post(spec: Spec, x: dict, n: int, suffix: str = ""):
    """Postcondition with its own copy of the output and the intermediate quantities.

    Returns that copy, the commented formulas, and all variables that belong to the copy.
    """
    own = variables({**spec.intermediates, spec.output: "real"}, n, suffix)
    formulas, names = [], flatten(own)
    for r in spec.post:
        formula, roots = translate(r, {**x, **own})
        formulas.append((label(r), formula))
        names += roots
    return own, formulas, names


def small_inputs(spec: Spec, bound: int):
    """Inputs that are easy to read: those from the notes first, then a small grid."""
    yield from spec.hints
    for n in range(spec.min_length, bound + 1):
        shape = [(k, n if kind == "array" else 1, kind) for k, kind in spec.inputs.items()]
        total = sum(m for _, m, _ in shape)
        for combo in itertools.product((10, 20, 30), repeat=total):
            it = iter(combo)
            yield {k: [next(it) for _ in range(m)] if kind == "array" else next(it) for k, m, kind in shape}


def lengths(values: dict) -> int:
    return next((len(v) for v in values.values() if isinstance(v, list)), 1)


def example_length(spec: Spec, bound: int) -> int:
    """Array length for which the SMT files are written: that of the example in the notes."""
    return min(lengths(spec.hints[0]) if spec.hints else max(2, spec.min_length), bound)


def valid(spec: Spec, values: dict) -> bool:
    x = variables(spec.inputs, lengths(values))
    return Query("valid input", fix(x, values) + pre(spec, x)).check() == "sat"


def example(spec: Spec, values: dict) -> dict | None:
    """Intermediate quantities and result for one concrete input, or None for an invalid input."""
    n = lengths(values)
    x = variables(spec.inputs, n)
    own, formulas, _ = post(spec, x, n)
    q = Query("example", fix(x, values) + pre(spec, x) + formulas)
    return read(q, own) if q.check() == "sat" else None


def expected_result(spec: Spec, values: dict):
    """The result of an unambiguous specification, or None for an invalid input."""
    found = example(spec, values)
    return found and found[spec.output]


def check_consistency(spec: Spec, bound: int = 3, log: SmtLog = SILENT, tag: str = "") -> Finding:
    """For all x: Pre(x) implies that some y satisfies Post(x, y). Search for a violation."""
    undecided = False
    for n in range(spec.min_length, bound + 1):
        x = variables(spec.inputs, n)
        _, formulas, own = post(spec, x, n)
        nothing = z3.ForAll(own, z3.Not(z3.And([f for _, f in formulas])))
        q = Query(
            f"{spec.name}, arrays of length {n}: is there a valid input for which no result satisfies all requirements?\n"
            "sat: the specification is inconsistent; unsat: it is consistent",
            pre(spec, x) + [("no result satisfies " + ", ".join(r.id for r in spec.post), nothing)],
        )
        answer = q.check()
        undecided |= answer == "unknown"
        if answer == "sat":
            known = (v for v in spec.hints if lengths(v) == n and valid(spec, v) and conflict(spec, v))
            values = next(known, None) or read(q, x)
            log.write(f"inconsistency{tag}", q)
            return Finding("inconsistency", values, conflict=conflict(spec, values, log, tag))
        if n == example_length(spec, bound):
            log.write(f"consistency{tag}", q)
    return Finding("undecided" if undecided else "ok")


def conflict(spec: Spec, values: dict, log: SmtLog = SILENT, tag: str = "") -> list[str]:
    """A minimal set of requirements that cannot be satisfied together for this input."""
    n = lengths(values)
    x = variables(spec.inputs, n)
    _, formulas, _ = post(spec, x, n)

    def query(core):
        chosen = [formulas[i] for i in core]
        return Query(f"{spec.name}: can these requirements hold together for this input?\nunsat: they conflict", fix(x, values) + chosen)

    core = list(range(len(formulas)))
    if query(core).check() != "unsat":
        return []
    for i in list(core):
        rest = [k for k in core if k != i]
        if query(rest).check() == "unsat":
            core = rest
    final = query(core)
    final.check()
    log.write(f"conflicting_requirements{tag}", final)
    return [spec.post[i].id for i in core]


def check_ambiguity(specs: list[Spec], bound: int = 3, log: SmtLog = SILENT) -> Finding:
    """Search for one input with two different results, within (i = j) or between (i < j) candidates."""
    undecided, found = False, []
    for i, j in itertools.combinations_with_replacement(range(len(specs)), 2):
        for n in range(specs[i].min_length, bound + 1):
            pair = [i, j]
            x, _, q = different_results(specs, pair, n)
            answer = q.check()
            undecided |= answer == "unknown"
            if answer == "sat":
                found.append((pair, read(q, x), q))
                break
            if len(specs) == 1 and n == example_length(specs[i], bound):
                log.write("ambiguity", q)
    if not found:
        return Finding("undecided" if undecided else "ok")
    log.write("ambiguity", *(q for _, _, q in found))
    involved = sorted({k for pair, _, _ in found for k in pair})
    if len(involved) == 1:
        involved *= 2
    # prefer a readable input on which all involved candidates differ
    readable = itertools.islice(small_inputs(specs[0], bound), 200)
    for values in itertools.chain(readable, [found[0][1]]):
        x, ys, q = different_results(specs, involved, lengths(values), values)
        if q.check() == "sat":
            break
    else:  # no single input separates all of them: show the first pair
        involved, values, q = found[0]
        _, ys, q = different_results(specs, involved, lengths(values), values)
        q.check()
    log.write("ambiguity_example", q)
    results = {}
    for k, y in zip(involved, ys):
        results.setdefault(specs[k].name, []).append(q.value(y))
    return Finding("ambiguity", values, results)


def different_results(specs: list[Spec], chosen: list[int], n: int, values: dict | None = None):
    """Query: do the chosen candidates allow pairwise different results for the same input?"""
    x = variables(specs[chosen[0]].inputs, n)
    parts, ys = fix(x, values) if values else [], []
    for position, k in enumerate(chosen):
        spec = specs[k]
        copy = f"!{k + 1}" + ("ab"[position] if chosen.count(k) == 2 else "")
        own, formulas, _ = post(spec, x, n, copy)
        parts += [(f"{spec.name}, {c}", f) for c, f in pre(spec, x) + formulas]
        ys.append(own[spec.output])
    parts.append(("the results differ", z3.Distinct(*ys)))
    names = " and ".join(dict.fromkeys(specs[k].name for k in chosen))
    title = f"{names}, arrays of length {n}: can the same input have different results?\nsat: the description is ambiguous"
    return x, ys, Query(title, parts, show=ys if values else [])
