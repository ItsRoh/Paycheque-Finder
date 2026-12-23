# Explanation screen

Run from the submission root:

```bash
python frontend/server.py --input testcases/cases.jsonl --host 127.0.0.1 --port 8765
```

Then open `http://127.0.0.1:8765`. The local standard-library HTTP server loads the input, discards truth through the parser, runs the same estimator used by `run.py`, and serves a one-screen English/Hindi explanation with monthly estimates and transaction-level reasons. Stop with Ctrl+C.
