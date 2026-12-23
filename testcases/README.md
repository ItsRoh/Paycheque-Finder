# Synthetic case construction

`cases.jsonl` contains 100 distinct synthetic people, each with one to six consecutive calendar months and at least 15 transactions per represented month. The seeded generator is `models/generator.py`; seed: `20261222`. `generation_manifest.json` records the profile assigned to each case for offline analysis only; `run.py` does not read it.

Eight borrower profiles are represented: salaried worker with side gigs, delivery partner, home-based tailor, kirana shop, seasonal labourer, commission salesperson, small trader, and self-employed service provider. Histories include UPI, CASH, NEFT, IMPS and OTHER transactions, household spending, business input costs, explicit EMI debits, and selected confusing inflows such as refunds, own-account transfers and loan disbursements.

Truth is generated from each simulated borrower's latent monthly earning process. For business profiles, it represents net receipts after the generator's modeled supplier/material costs, not gross turnover. Seasonal and commission profiles vary by month; their truth is the mean monthly earning over the observed window. Existing EMI is generated as a recurring fixed obligation and is separate from living expenses.

These cases are synthetic scenarios, not sampled or calibrated to real customer records. Narrations and event ratios are simplified assumptions. They should be supplemented with independent external validation before any real lending use.
