"""Model: predict next year's carbon intensity, and test it honestly.

Every prediction for a year uses a model trained only on earlier years. The
result is compared with a simple baseline: "next year will be like this year".
"""
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ["carbon_intensity", "last_change", "fossil_share", "wind_share", "import_share"]
FIRST_TEST_YEAR = 2011


def backtest(data: pd.DataFrame, first_test_year: int = FIRST_TEST_YEAR) -> pd.DataFrame:
    """Walk forward one year at a time. `year` in the result is the predicted year."""
    data = data.dropna(subset=FEATURES + ["next_intensity"]).copy()
    data["target_year"] = data["year"] + 1
    # The model learns the change, so it only has to improve on the baseline.
    data["change"] = data["next_intensity"] - data["carbon_intensity"]

    results = []
    for year in range(first_test_year, data["target_year"].max() + 1):
        train = data[data["target_year"] < year]
        test = data[data["target_year"] == year]
        model = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
        model.fit(train[FEATURES], train["change"])
        results.append(pd.DataFrame({
            "country": test["country"],
            "year": year,
            "actual": test["next_intensity"],
            "baseline": test["carbon_intensity"],
            "ridge": test["carbon_intensity"] + model.predict(test[FEATURES]),
        }))
    return pd.concat(results, ignore_index=True)


def score(results: pd.DataFrame) -> pd.DataFrame:
    """Mean absolute error in g CO2/kWh, per country and overall."""
    errors = results[["country"]].copy()
    for name in ("baseline", "ridge"):
        errors[name] = (results[name] - results["actual"]).abs()
    table = errors.groupby("country").mean()
    table.loc["All countries"] = errors[["baseline", "ridge"]].mean()
    return table
