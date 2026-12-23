# Paycheque Finder (PS-01)

A deterministic, explainable estimator for sustainable monthly income and EMI capacity from one to six months of transaction history. The implementation uses Python 3.11 standard-library modules only; no ML model, network access, API key or GPU is required.

## Run the benchmark entry

```bash
python run.py --input testcases/cases.jsonl --output predictions.csv
```

The entry accepts the organiser's PS-01 JSONL format and writes exactly:
`case_id,stable_monthly_income,income_lower_bound,existing_emi,max_emi`.

The estimator ignores the optional `truth` field. In the affordability convention used here, `max_emi` is the **total monthly EMI ceiling** (40% of conservative lower-bound income); available room for a new loan is `max(0, max_emi - existing_emi)`. The organiser should confirm this interpretation if a Q\&A clarification is published.

## Generate synthetic cases

```bash
python -m models.generator --output testcases/cases.jsonl --count 100 --seed 20261222 --manifest testcases/generation_manifest.json
```

The generator uses eight synthetic profiles and stores truth only in the JSONL benchmark file. Do not pass truth to inference. The generator is a simulation, not a sample of actual Indian bank customers.

## Evaluate locally

```bash
python evaluate.py --input testcases/cases.jsonl --output report/evaluation.json
python tools/bfb_checker.py --problem PS-01 --repo . --run
```

To use `--sample`, run the checker from the outer final kit directory, where its sibling `ps01-paycheque-finder/sample/` directory is provided:

```bash
python bfb_checker.py --problem PS-01 --repo submission --run --sample
```

## Run the bilingual explanation screen

```bash
python frontend/server.py --input testcases/cases.jsonl --host 127.0.0.1 --port 8765
```

Open `http://127.0.0.1:8765` in a browser. Choose a case and switch between English and Hindi. The UI is built from estimator outputs and transaction evidence; it does not display or use ground truth.

## Demo and written deliverables

* `report/memo.pdf`: two-page decision memo.

* `report/deck.pdf` / `report/deck.pptx`: judge-facing project deck.

* `demo/paycheque_finder_demo.mp4`: 4 minute 25 second narrated walkthrough; it uses synthetic text-to-speech and captured project visuals. `demo/narration.txt` contains the transcript.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Project structure

* `run.py`: organiser-compatible inference entry point.

* `models/parser.py`: strict parser for the organiser's JSONL contract; intentionally drops truth.

* `models/classifier.py`: auditable deterministic transaction rules.

* `models/estimator.py`: recurring/earned-income aggregation, lower bound, EMI and affordability.

* `models/generator.py`: seeded synthetic borrower and transaction generator.

* `evaluate.py`, `models/metrics.py`: offline scoring diagnostics.

* `frontend/`: English/Hindi borrower and reviewer explanation screen.

* `report/`: decision memo, short summary, deck and local metrics.

## Limitations

Narrations are not proof of economic purpose. The available schema has no counterparty IDs, account linkage, cash receipts ledger, loan schedule, household budget or verified business accounts. The system therefore excludes ambiguous credits, treats cash deposits conservatively, estimates business net receipts only when input-cost narrations are visible, and reports uncertainty for short or incomplete histories. It is a decision-support prototype, not a credit approval system.
