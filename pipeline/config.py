"""Settings shared by every step of the pipeline."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_CSV = ROOT / "data" / "raw" / "owid-energy-data.csv"
DATABASE = ROOT / "data" / "nordic_electricity.db"
VIEWS_SQL = ROOT / "sql" / "views.sql"
REPORTS = ROOT / "reports"

DATA_URL = "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv"

COUNTRIES = ["Denmark", "Finland", "Iceland", "Norway", "Sweden"]
FIRST_YEAR = 2000

# Column in the source file -> name of the energy source in our database.
SOURCES = {
    "nuclear_electricity": "nuclear",
    "hydro_electricity": "hydro",
    "wind_electricity": "wind",
    "solar_electricity": "solar",
    "other_renewable_electricity": "bioenergy_other",
    "fossil_electricity": "fossil",
}
