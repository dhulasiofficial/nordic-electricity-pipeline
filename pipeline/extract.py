"""Extract: download the Our World in Data energy dataset (about 9 MB)."""
import urllib.request

from pipeline.config import DATA_URL, RAW_CSV


def download(force: bool = False):
    """Download the CSV once; later runs reuse the local copy."""
    if RAW_CSV.exists() and not force:
        return RAW_CSV
    RAW_CSV.parent.mkdir(parents=True, exist_ok=True)
    partial = RAW_CSV.with_suffix(".part")
    urllib.request.urlretrieve(DATA_URL, partial)
    partial.replace(RAW_CSV)  # a broken download never looks like a finished one
    return RAW_CSV
