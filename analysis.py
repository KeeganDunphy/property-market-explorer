"""Check historical property transactions and summarize prices with SQL."""

from pathlib import Path
import json
import numpy as np
import pandas as pd
import sqlite3

PROJECT_DIR = Path(__file__).resolve().parent


def save(report, data):
    """Write the evidence consumed by the checks and portfolio charts."""
    reports_dir = PROJECT_DIR / "reports"
    reports_dir.mkdir(exist_ok=True)
    (reports_dir / "results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (PROJECT_DIR / "web-data.json").write_text(
        json.dumps(data, separators=(",", ":")), encoding="utf-8"
    )
    print(json.dumps(report["summary"], indent=2))


def analyze_market():
    transactions = pd.read_csv(PROJECT_DIR / "data/transactions.csv")
    transactions.columns = ["id", "date", "age", "distance", "stores", "lat", "lon", "price"]
    assert (
        len(transactions) == 414
        and not transactions.isna().any().any()
        and transactions.id.is_unique
    )
    connection = sqlite3.connect(":memory:")
    transactions.to_sql("properties", connection, index=False)
    sql = """
SELECT CASE WHEN distance<500 THEN 'Under 500 m' WHEN distance<1500 THEN '500–1499 m' ELSE '1500 m or more' END AS mrt_band,
    COUNT(*) AS transactions,ROUND(AVG(price),2) AS mean_unit_price,ROUND(AVG(age),1) AS mean_age FROM properties
GROUP BY mrt_band
ORDER BY AVG(distance)"""
    groups = pd.read_sql_query(sql, connection).to_dict("records")
    connection.close()
    records = [
        {k: round(float(v), 5) for k, v in row.items()} for row in transactions.to_dict("records")
    ]
    report = {
        "summary": {
            "transactions": 414,
            "median_price": round(float(transactions.price.median()), 2),
            "mean_price": round(float(transactions.price.mean()), 2),
            "date_min": float(transactions.date.min()),
            "date_max": float(transactions.date.max()),
        },
        "groups": groups,
        "analysis_sql": sql,
        "unit": "10,000 New Taiwan dollars per ping; 1 ping ≈ 3.3 m². Not total property price.",
        "source": "Yeh, I. (2018). Real Estate Valuation. UCI. DOI: 10.24432/C5J30W. CC BY 4.0.",
        "checks": {
            "no_missing": True,
            "unique_record_ids": True,
            "nonnegative_distance_age_stores": bool(
                (transactions[["distance", "age", "stores"]] >= 0).all().all()
            ),
            "positive_prices": bool((transactions.price > 0).all()),
        },
        "limitations": [
            "Historical Sindian District sample, not a current or representative US housing market.",
            "Distance/price association is descriptive and does not establish causation.",
            "No appraisal model or individual investment recommendation.",
            "Filtered samples can be small; show sample sizes.",
        ],
    }
    save(report, {"report": report, "rows": records})


if __name__ == "__main__":
    analyze_market()
