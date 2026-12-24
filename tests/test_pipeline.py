"""Tests use small made-up data, so they run without a download."""
import pandas as pd
import pytest

from pipeline import load, model, transform
from pipeline.config import COUNTRIES, SOURCES


@pytest.fixture
def raw():
    rows = []
    for i, country in enumerate(COUNTRIES + ["Germany"]):
        for year in range(1999, 2021):
            row = {"country": country, "year": year, "electricity_generation": 60.0,
                   "electricity_demand": 50.0, "net_elec_imports": -10.0,
                   "carbon_intensity_elec": 300.0 - 5 * (year - 1999) + i}
            row.update({column: 10.0 for column in SOURCES})
            rows.append(row)
    return pd.DataFrame(rows)


@pytest.fixture
def database(raw, tmp_path):
    path = tmp_path / "test.db"
    load.load(*transform.transform(raw), database=path)
    return path


def test_transform_keeps_only_nordic_countries_from_2000(raw):
    yearly, generation = transform.transform(raw)
    assert set(yearly["country"]) == set(COUNTRIES)
    assert yearly["year"].min() == 2000
    assert len(generation) == len(yearly) * len(SOURCES)


def test_check_accepts_good_data(raw):
    transform.check(*transform.transform(raw))


def test_check_rejects_sources_that_do_not_add_up(raw):
    yearly, generation = transform.transform(raw)
    generation.loc[0, "twh"] += 20
    with pytest.raises(ValueError, match="add up"):
        transform.check(yearly, generation)


def test_check_rejects_missing_country(raw):
    yearly, generation = transform.transform(raw[raw["country"] != "Finland"])
    with pytest.raises(ValueError, match="country is missing"):
        transform.check(yearly, generation)


def test_shares_add_up_to_100(database):
    totals = load.query(
        "SELECT SUM(share_pct) AS total FROM source_share GROUP BY country, year", database)
    assert totals["total"].tolist() == pytest.approx([100.0] * len(totals))


def test_loading_twice_does_not_duplicate_rows(raw, database):
    before = load.query("SELECT COUNT(*) AS n FROM generation", database)["n"][0]
    load.load(*transform.transform(raw), database=database)
    assert load.query("SELECT COUNT(*) AS n FROM generation", database)["n"][0] == before


def test_backtest_never_uses_the_future(database):
    data = load.query("SELECT * FROM model_input", database)
    original = model.backtest(data)
    changed = data.copy()
    changed.loc[changed["year"] >= 2015, "next_intensity"] += 500  # targets 2016 onwards
    result = model.backtest(changed)
    early = original["year"] <= 2016
    assert result.loc[early, "ridge"].tolist() == pytest.approx(original.loc[early, "ridge"].tolist())
