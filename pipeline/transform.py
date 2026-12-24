"""Transform: turn one very wide table into two tidy ones, and check them."""
import pandas as pd

from pipeline.config import COUNTRIES, FIRST_YEAR, SOURCES


def transform(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (yearly, generation).

    yearly:     one row per country and year
    generation: one row per country, year and energy source
    """
    keep = raw["country"].isin(COUNTRIES) & (raw["year"] >= FIRST_YEAR)
    df = raw[keep].dropna(subset=["electricity_generation", "carbon_intensity_elec"])

    yearly = df.rename(columns={
        "electricity_generation": "generation_twh",
        "electricity_demand": "demand_twh",
        "net_elec_imports": "net_imports_twh",
        "carbon_intensity_elec": "carbon_intensity",
    })[["country", "year", "generation_twh", "demand_twh",
        "net_imports_twh", "carbon_intensity"]].reset_index(drop=True)

    generation = (
        df.rename(columns=SOURCES)
        .melt(id_vars=["country", "year"], value_vars=list(SOURCES.values()),
              var_name="source", value_name="twh")
    )
    return yearly, generation


def check(yearly: pd.DataFrame, generation: pd.DataFrame) -> None:
    """Stop the pipeline if the data does not make sense."""
    problems = []
    if set(yearly["country"]) != set(COUNTRIES):
        problems.append("a country is missing")
    if yearly.duplicated(["country", "year"]).any():
        problems.append("duplicate country-year rows")
    if yearly.isna().any().any() or generation.isna().any().any():
        problems.append("missing values")
    if (generation["twh"] < 0).any():
        problems.append("negative generation")

    # The sources must add up to the reported total (1% or 0.1 TWh of slack).
    total = generation.groupby(["country", "year"])["twh"].sum()
    reported = yearly.set_index(["country", "year"])["generation_twh"]
    slack = (reported * 0.01).clip(lower=0.1)
    if ((total - reported).abs() > slack).any():
        problems.append("sources do not add up to total generation")

    if problems:
        raise ValueError("Data quality check failed: " + "; ".join(problems))
