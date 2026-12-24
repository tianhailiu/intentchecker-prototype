# IntentChecker prototype

IntentChecker helps researchers clarify the description of a scientific calculation and then checks
whether AI-generated Python code implements it. This prototype shows the pipeline on one example: two
laboratories measured the same gauge block, and their results are combined into one reference value.

## Replay the example

Requires Python 3.10 or later.

```console
git clone https://github.com/tianhailiu/intentchecker-prototype
cd intentchecker-prototype
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
python run_examples.py
```

This takes about ten seconds and rewrites every `output` folder, so `git diff` shows whether your results
differ from the ones stored here. Only the input that CrossHair finds in step 4 can change.

## The pipeline, step by step

Each step in [`examples/gauge_block`](examples/gauge_block) has the user's input, the formal
specification, and an `output` folder with the result and the SMT formulas.

| Step | User input | Formal specification | Result | SMT formulas |
| --- | --- | --- | --- | --- |
| 1. Ambiguity | [text](examples/gauge_block/1_ambiguity/user_input.md) | [three readings](examples/gauge_block/1_ambiguity/specification.yaml) | [20, 15 or 12 nm](examples/gauge_block/1_ambiguity/output/result.txt) | [example](examples/gauge_block/1_ambiguity/output/ambiguity_example.smt2), [all](examples/gauge_block/1_ambiguity/output) |
| 2. Inconsistency | [text](examples/gauge_block/2_inconsistency/user_input.md) | [one reading](examples/gauge_block/2_inconsistency/specification.yaml) | [weight ratio 9:1 exceeds 2:1](examples/gauge_block/2_inconsistency/output/result.txt) | [conflict](examples/gauge_block/2_inconsistency/output/conflicting_requirements.smt2), [all](examples/gauge_block/2_inconsistency/output) |
| 3. Confirmation | [text](examples/gauge_block/3_confirmed/user_input.md) | [confirmed](examples/gauge_block/3_confirmed/specification.yaml) | [clear, 14 nm](examples/gauge_block/3_confirmed/output/result.txt) | [all](examples/gauge_block/3_confirmed/output) |
| 4. Code check | [code](examples/gauge_block/4_code_check) | from step 3 | [15 instead of 14 nm](examples/gauge_block/4_code_check/output/result.txt) | [violation](examples/gauge_block/4_code_check/output/violation_reference_value.smt2), [no violation](examples/gauge_block/4_code_check/output/no_violation_reference_value.smt2) |

Step 4 checks three programs:

- [`generated_code.py`](examples/gauge_block/4_code_check/generated_code.py) uses the weights 1/s. Its own
  test passes, but it violates the confirmed specification.
- [`corrected_code.py`](examples/gauge_block/4_code_check/corrected_code.py) calls `np.average` and is verified.
- [`python_code.py`](examples/gauge_block/4_code_check/python_code.py) silently drops a laboratory. The
  specification is translated to a [Python contract](examples/gauge_block/4_code_check/output/contract_for_crosshair.py),
  and [CrossHair](https://github.com/pschanely/CrossHair) finds a violation.

Two smaller examples show that `np.std` does not compute the sample standard deviation by default
([`std_deviation`](examples/std_deviation)), and that a formula uses a variable that the text does not
define ([`unaligned_variable`](examples/unaligned_variable)).

**The formal specifications and the example code were written by hand.** In the planned tool, a language
model generates them. Everything in the `output` folders is computed.

## Check the SMT formulas yourself

The `.smt2` files contain the formulas that the tool passes to the solver, with the requirement behind each
assertion and the expected answer as comments. Installing the prototype also installs Z3:

```console
$ z3 examples/gauge_block/1_ambiguity/output/ambiguity_example.smt2
sat
((y!1 20.0)
 (y!2 15.0)
 (y!3 12.0))
```

Here `y!1`, `y!2` and `y!3` are the results of the three readings for the same input. The files show the
queries for two laboratories; the tool solves the same queries for one to three laboratories.

## Verdicts

| Verdict | Meaning |
| --- | --- |
| `VERIFIED` | No valid input with up to three array elements violates the specification, in real arithmetic. Rounding is not covered. |
| `VIOLATED` | Running the code on the reported input gives a different result. |
| `TESTED` | No violation was found, but there is no proof. |

## Code

| File | Purpose |
| --- | --- |
| [`spec.py`](intentchecker/spec.py) | reads a specification and translates it to SMT formulas |
| [`checks.py`](intentchecker/checks.py) | searches for inconsistencies and ambiguities |
| [`symexec.py`](intentchecker/symexec.py) | executes Python and NumPy code symbolically |
| [`contract.py`](intentchecker/contract.py) | generates the contract for CrossHair |
| [`smt.py`](intentchecker/smt.py) | solves the SMT queries and writes them to files |
| [`cli.py`](intentchecker/cli.py) | commands `intentcheck clarify`, `check` and `contract` |

License: [Apache 2.0](LICENSE)
