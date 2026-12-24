"""Replay all examples and write each step's result and SMT formulas to its `output` folder."""

import io
import os
import shutil
from contextlib import redirect_stdout
from pathlib import Path

from intentchecker.cli import load_function, main

os.chdir(Path(__file__).parent)
GAUGE, CODE, STD = "examples/gauge_block", "examples/gauge_block/4_code_check", "examples/std_deviation"
CONFIRMED = f"{GAUGE}/3_confirmed/specification.yaml"

STEPS = [  # title, folder, commands
    ("1. The task description is ambiguous", f"{GAUGE}/1_ambiguity",
     [["clarify", f"{GAUGE}/1_ambiguity/specification.yaml"]]),
    ("2. The added limit is inconsistent with the chosen weights", f"{GAUGE}/2_inconsistency",
     [["clarify", f"{GAUGE}/2_inconsistency/specification.yaml"]]),
    ("3. The revised description is consistent and unambiguous", f"{GAUGE}/3_confirmed",
     [["clarify", CONFIRMED]]),
    ("4. The code is checked against the confirmed specification", CODE,
     [["test", f"{CODE}/generated_code.py:test_reference_value"],
      ["check", CONFIRMED, f"{CODE}/generated_code.py:reference_value"],
      ["check", CONFIRMED, f"{CODE}/corrected_code.py:reference_value"],
      ["contract", CONFIRMED, f"{CODE}/python_code.py:reference_value"],
      ["check", CONFIRMED, f"{CODE}/python_code.py:reference_value"]]),
    ("Further example: np.std", STD,
     [["check", f"{STD}/specification.yaml", f"{STD}/code.py:population"],
      ["check", f"{STD}/specification.yaml", f"{STD}/code.py:sample"]]),
    ("Further example: a variable that the text does not define", "examples/unaligned_variable",
     [["clarify", "examples/unaligned_variable/specification.yaml"]]),
]


def run(command: list[str], output: Path) -> str:
    """Run one command and return what it prints."""
    if command[0] == "test":
        load_function(command[1])()
        return f"The code's own test passes: {command[1]}\n"
    smt = [] if command[0] == "contract" else ["--smt", str(output)]
    text = io.StringIO()
    with redirect_stdout(text):
        main(command + smt)
    if command[0] == "contract":
        (output / "contract_for_crosshair.py").write_text(text.getvalue(), encoding="utf-8")
        text = io.StringIO("Contract written to contract_for_crosshair.py\n")
    title = "" if command[0] == "test" else f"$ intentcheck {' '.join(command)}\n"
    return title + text.getvalue()


for title, folder, commands in STEPS:
    output = Path(folder) / "output"
    shutil.rmtree(output, ignore_errors=True)
    output.mkdir()
    result = "\n".join(run(command, output) for command in commands)
    (output / "result.txt").write_text(result, encoding="utf-8")
    print(f"=== {title}\n\n{result}")
