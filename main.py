"""Run the whole pipeline: python main.py [--refresh]"""
import argparse

import pandas as pd

from pipeline import charts, extract, load, model, transform
from pipeline.config import REPORTS


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="download the data again")
    args = parser.parse_args()
    REPORTS.mkdir(exist_ok=True)

    print("1/4 Extract")
    raw = pd.read_csv(extract.download(force=args.refresh))

    print("2/4 Transform and check")
    yearly, generation = transform.transform(raw)
    transform.check(yearly, generation)

    print("3/4 Load into SQLite")
    load.load(yearly, generation)
    print(f"    {len(yearly)} country-years, {len(generation)} generation rows")

    print("4/4 Analyse")
    summary = load.query("SELECT * FROM country_summary ORDER BY change_pct")
    summary.round(1).to_csv(REPORTS / "country_summary.csv", index=False)
    results = model.backtest(load.query("SELECT * FROM model_input"))
    results.round(1).to_csv(REPORTS / "predictions.csv", index=False)
    scores = model.score(results)
    scores.round(1).to_csv(REPORTS / "model_scores.csv")
    charts.intensity_chart(yearly)
    charts.finland_mix_chart(generation)

    print("\nCarbon intensity, g CO2/kWh")
    print(summary.round(1).to_string(index=False))
    print("\nModel error (mean absolute error, g CO2/kWh)")
    print(scores.round(1).to_string())


if __name__ == "__main__":
    main()
