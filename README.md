# Property Market Explorer

Did homes closer to transit sell for more? This analysis checks 414 historical property transactions from Sindian District, New Taipei City, loads them into SQLite, and compares unit prices by distance to the nearest MRT station.

The sample's median unit price is **38.45 in units of 10,000 TWD per ping**. Mean unit prices decrease across the three distance bands, with sample counts shown alongside each comparison.

[Interactive case study](https://sites.google.com/view/keegan-d-portfolio/property-explorer)

![Mean historical unit price by MRT distance band](reports/results.svg)

## Reproduce

Use Python 3.12. The original spreadsheet has been converted to a CSV with readable column names. All 414 records are included.

```shell
python -m venv .venv
# Activate .venv using the command for your shell.
python -m pip install -r requirements.txt
python analysis.py
python verify.py
python render_results.py
```

The scripts resolve paths relative to their own location. `analysis.py` writes the report and records consumed by the portfolio filters. GitHub Actions reruns the analysis and checks for each push or pull request.

## Analysis decisions

- Check missing values, unique IDs, positive prices, and nonnegative distance, age, and store counts before reporting results.
- Load the records into SQLite and group them into under 500 metres, 500–1,499 metres, and 1,500 metres or more.
- Keep the original price unit. A ping is approximately 3.3 square metres, and the target is unit price rather than the total sale value.
- Display group sizes. Filtering changes the amount of evidence behind a comparison.

The full SQL is saved as `analysis_sql` in [the report](reports/results.json). The chart uses means from that query. The portfolio also shows medians and the middle half of prices in each band.

## Interpretation

The nearest group has higher observed prices, but this is an association in a small historical sample. Location, age, transaction timing, and unobserved property characteristics can all contribute. The project supports exploratory analysis rather than an appraisal or a causal estimate of transit value.

## Repository guide

- `analysis.py` validates records and executes the summary SQL.
- `data/transactions.csv` preserves source values under readable column names.
- `verify.py` checks the evidence rows and grouped transaction totals.
- `reports/results.json` contains prices, group counts, SQL, and coverage.
- `render_results.py` produces the README chart from the saved SQL output.

## Data

Yeh, I. (2018), *Real Estate Valuation*, UCI Machine Learning Repository, DOI [10.24432/C5J30W](https://doi.org/10.24432/C5J30W), CC BY 4.0. Transactions cover 2012–2013. See [data/README.md](data/README.md) for source and column details.
