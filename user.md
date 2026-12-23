# Paycheque Finder (PS-01) — Run and Test Guide

This guide explains how to extract the submission, create a clean Python environment, run the estimator, execute its unit tests, and validate it with the organisers' `bfb_checker.py`.

> **Important:** A successful checker run verifies package compatibility and scores the entry on the cases being tested. It does not guarantee the same score on the organisers' hidden cases or other teams' datasets.

## 1. Extract the two ZIP files

Keep the original starter kit and the submission in separate directories. For example:

```text
D:\
├── starter-kit\
│   └── starter-kit\
│       ├── bfb_checker.py
│       └── ps01-paycheque-finder\
│           └── sample\
│
└── PaychequeFinder_Submission\
    ├── README.md
    ├── requirements.txt
    ├── run.py
    ├── models\
    ├── tests\
    ├── testcases\
    ├── report\
    ├── frontend\
    ├── demo\
    └── tools\
```

The folder containing `run.py` is the submission repository. Do not point `--repo` at its parent folder.

## 2. Create a fresh Python 3.11 virtual environment

Open **Command Prompt (CMD)** and move into the extracted submission directory:

```bat
cd /d D:\PaychequeFinder_Submission
```

Check that Python 3.12 is installed:

```bat
py -3.12 --version
```

Create and activate a clean virtual environment:

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
python --version
```

The last command should report Python 3.12.x.

Install the declared requirements:

```bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The project is designed to use Python's standard library only, so `requirements.txt` does not require third-party runtime packages.

## 3. Run the unit tests

From the submission root, run:

```bat
python -m unittest discover -s tests -v
```

All tests should finish with `OK`. The tests cover parser behaviour, truth isolation, generator validity and distinctness, core transaction classifications, and deterministic estimator output.

## 4. Run the estimator manually

Run the estimator on the 100 submitted cases:

```bat
python run.py --input testcases\cases.jsonl --output predictions.csv
```

The program should print a message similar to:

```text
Processed 100 cases -> predictions.csv
```

Open `predictions.csv` and verify that the first line is exactly:

```csv
case_id,stable_monthly_income,income_lower_bound,existing_emi,max_emi
```

There should be one header row and 100 prediction rows.

## 5. Run the official checker on all 100 submitted cases

Use the **original checker from the extracted starter kit**. Based on the example directory layout above, run:

```bat
python "D:\PaychequeFinder_Submission_Only\tools\bfb_checker.py" --problem PS-01 --repo "." --run
```

If your starter kit is stored somewhere else, replace the path to `bfb_checker.py` with its actual location.

This command checks the package layout and test cases, removes the `truth` block before running the estimator, executes `run.py` using the required command-line interface, validates the output CSV, checks repeat-run determinism, and scores the entry on the submitted 100 cases.

The checker should finish with `PASSED` and display the score on your own cases.

## 6. Run the official five-case sample test

Run:

```bat
python "D:\starter-kit\starter-kit\bfb_checker.py" --problem PS-01 --repo "." --run --sample
```

Use the original checker in the starter-kit directory for this test. The checker locates the official sample data relative to its own location.

The `--sample` option relaxes some size requirements because the official sample contains only five cases. It does **not** replace the full 100-case check in Step 5.

## 7. Optional: run the local evaluation report

To generate the project's additional evaluation diagnostics:

```bat
python evaluate.py --input testcases\cases.jsonl --output report\evaluation.json
```

This is a project diagnostic, separate from the official checker score.

## 8. Optional: launch the bilingual explanation screen

Start the local explanation server:

```bat
python frontend\server.py --input testcases\cases.jsonl --host 127.0.0.1 --port 8765
```

Open this address in your browser:

```text
http://127.0.0.1:8765
```

Choose a case and switch between English and Hindi. Stop the server with `Ctrl+C` in the Command Prompt window.

## 9. Final pre-submission checklist

* [ ] `run.py` is directly inside the submission root.

* [ ] Python 3.11 virtual environment activates successfully.

* [ ] `pip install -r requirements.txt` completes successfully.

* [ ] Unit tests pass.

* [ ] Manual execution produces `predictions.csv` with the required header and 100 rows.

* [ ] The full official checker passes on the 100 submitted cases.

* [ ] The official sample checker passes.

* [ ] `report/summary.md`, `report/memo.pdf`, and `report/deck.pdf` are present.

* [ ] The bilingual explanation screen launches.

* [ ] The demo video is present and has been reviewed.

* [ ] Do not include the `.venv` directory in the submission ZIP.

## 10. Troubleshooting

**`py -3.11`** **is not recognized or Python 3.11 is not found**\
Install Python 3.11, then open a new Command Prompt and retry. Do not assume a successful Python 3.13 run proves compatibility with the specified Python 3.11 environment.

**`can't open file ... bfb_checker.py`**\
Check the location of the original starter kit and update the checker path in the command. Keep the checker outside the submission directory when using `--sample`, so it can locate the sample folder bundled alongside it.

**`run.py`** **or a module cannot be found**\
Check that Command Prompt is currently inside the directory containing `run.py`. Run `dir` and confirm that `run.py`, `models`, `testcases`, and `requirements.txt` are visible.

**The checker reports a CSV or case-format error**\
Read the exact error printed by the checker. Do not modify the required CSV header or case format to work around it; fix the relevant parser, generator, or output code instead.

**The checker score is different from a previous run**\
Confirm that you are using the same `testcases/cases.jsonl`, the same submission files, and the original checker version. The estimator should be deterministic for identical input.

***

## Important evaluation note

The checker score is calculated on the tested cases only. Passing the local checker demonstrates that the package follows the available interface and behaves correctly on those inputs. The organisers also evaluate hidden cases and other teams' validated cases, so local success is not a guarantee of the final competition score.
