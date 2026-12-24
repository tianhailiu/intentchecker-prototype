"""Clarify a specification, check code against it, or show the contract that CrossHair checks."""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

from .checks import Finding, check_ambiguity, check_consistency, example
from .contract import write_contract
from .smt import SmtLog
from .spec import Spec, load_specs, unaligned_names
from .symexec import check_code


def show(value) -> str:
    if value is None:
        return "none"
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "(" + ", ".join(show(v) for v in value) + ")"
    return f"{float(value):.6g}"


def show_inputs(values: dict) -> str:
    return ", ".join(f"{k} = {show(v)}" for k, v in values.items())


def describe(spec: Spec, req_id: str) -> str:
    req = next(r for r in spec.pre + spec.post if r.id == req_id)
    return f"    {req.id}: {req.formula}   [{req.source or 'assumption, not in the notes'}]"


def clarify(specs: list[Spec], bound: int, log: SmtLog) -> int:
    """Return 0 if the description is clear, 1 if there is a question for the researcher."""
    unaligned = sorted({item for s in specs for item in unaligned_names(s)})
    if unaligned:
        print("UNALIGNED NAME")
        for req_id, name in unaligned:
            print(f"    {req_id} uses {name!r}, which matches no declared quantity.")
        print("Question: which quantity does this name stand for?")
        return 1

    status, consistent = 0, []
    for i, spec in enumerate(specs, 1):
        finding = check_consistency(spec, bound, log, f"_S{i}" if len(specs) > 1 else "")
        if finding.verdict == "inconsistency":
            status = 1
            print(f"INCONSISTENCY in {spec.name}: no result satisfies all requirements")
            print(f"  Input: {show_inputs(finding.inputs)}")
            print("  Conflicting requirements:")
            for req_id in finding.conflict:
                print(describe(spec, req_id))
            print("Question: which of these requirements should change?")
            continue
        consistent.append(spec)
        print(f"{spec.name}: " + ("consistent" if finding.verdict == "ok" else "consistency undecided"))
        status = status or int(finding.verdict != "ok")
    if not consistent:
        return status

    finding = check_ambiguity(consistent, bound, log)
    if finding.verdict == "ambiguity":
        report_ambiguity(finding)
        return 1
    if finding.verdict == "undecided":
        print("Ambiguity undecided")
        return 1
    print(f"No ambiguity for arrays with up to {bound} elements")
    for spec in consistent:
        for values in spec.hints:
            if (found := example(spec, values)) is not None:
                print(f"Please confirm the example: {show_inputs(values)} gives {show_inputs(found)}")
        for req in spec.assumptions():
            print(f"Please confirm the assumption {req.id}: {req.formula}")
    return status


def report_ambiguity(finding: Finding) -> None:
    print("AMBIGUITY: one input, several allowed results")
    print(f"  Input: {show_inputs(finding.inputs)}")
    for name, values in finding.results.items():
        print(f"    {name}: " + " or ".join(show(v) for v in values))
    print("Question: which result is intended?")


def load_function(target: str):
    path, _, name = target.rpartition(":")
    if not path:
        raise SystemExit("CODE must have the form path/to/file.py:function")
    module_spec = importlib.util.spec_from_file_location(Path(path).stem, path)
    module = importlib.util.module_from_spec(module_spec)
    sys.path.insert(0, str(Path(path).resolve().parent))  # the code may import neighboring files
    try:
        module_spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return getattr(module, name)


def require_clear(specs: list[Spec], bound: int) -> Spec:
    if len(specs) != 1:
        raise SystemExit("The specification still has several candidates; run `intentcheck clarify` first.")
    unclear = unaligned_names(specs[0]) or any(
        finding.verdict in ("inconsistency", "ambiguity")
        for finding in (check_consistency(specs[0], bound), check_ambiguity(specs, bound))
    )
    if unclear:
        raise SystemExit("The specification is not clear yet; run `intentcheck clarify` first.")
    return specs[0]


def check(specs: list[Spec], target: str, bound: int, engine: str, seconds: float, log: SmtLog) -> int:
    spec = require_clear(specs, bound)
    try:
        report = check_code(load_function(target), spec, bound, engine, target, seconds, log)
    except ValueError as err:
        raise SystemExit(f"Cannot check {target}: {err}") from err
    print(f"{report.verdict.upper()}: {target}")
    if report.inputs is not None:
        print(f"  Input:    {show_inputs(report.inputs)}")
        print(f"  Expected: {show(report.expected)}")
        print(f"  Actual:   {show(report.actual)}")
        print(f"  Found by: {report.found_by}")
    elif report.detail:
        print(f"  {report.detail}")
    return 0 if report.verdict == "verified" else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="intentcheck", description=__doc__)
    parser.add_argument("--bound", type=int, default=3, help="largest array length (default: 3)")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("clarify", help="check a specification for inconsistencies and ambiguities")
    p.add_argument("spec")
    p.add_argument("--smt", metavar="FOLDER", help="write the SMT queries to this folder")
    p = sub.add_parser("check", help="check Python code against a confirmed specification")
    p.add_argument("spec")
    p.add_argument("code", help="path/to/file.py:function")
    p.add_argument("--smt", metavar="FOLDER", help="write the SMT queries to this folder")
    p.add_argument("--engine", choices=["auto", "builtin", "crosshair"], default="auto")
    p.add_argument("--seconds", type=float, default=20, help="time for CrossHair (default: 20)")
    p = sub.add_parser("contract", help="show the contract that CrossHair checks")
    p.add_argument("spec")
    p.add_argument("code", help="path/to/file.py:function")
    args = parser.parse_args(argv)
    specs, log = load_specs(args.spec), SmtLog(getattr(args, "smt", None))
    if args.command == "clarify":
        return clarify(specs, args.bound, log)
    if args.command == "contract":
        print(write_contract(require_clear(specs, args.bound), args.code, args.bound))
        return 0
    return check(specs, args.code, args.bound, args.engine, args.seconds, log)


if __name__ == "__main__":
    sys.exit(main())
