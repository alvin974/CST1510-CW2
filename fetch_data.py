"""
fetch_data.py - Week 8: get data from an API and save it as DATA/raw.csv.

Run it:  python fetch_data.py
"""

from pathlib import Path

import pandas as pd
import requests

# ---- Settings: the only part you change for your own data ------------------

URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
PARAMS = {"format": "geojson", "minmagnitude": 2.5, "limit": 500, "orderby": "time"}
RECORDS_KEY = "features"          # the key that holds the list of records (None if the reply is already a list)

RENAME = {                        # ugly column name -> short column name
    "properties_mag": "mag",
    "properties_place": "place",
    "properties_time": "time",
    "properties_magType": "mag_type",
    "properties_sig": "significance",
    "properties_tsunami": "tsunami",
}
KEEP = ["time", "place", "mag", "mag_type", "depth_km", "significance", "tsunami"]   # the columns you want
MUST_HAVE = ["mag"]               # drop any row that is empty in these columns

RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"

# ---- The functions ------------------------------------------------------------


def get_data(url, params):
    """Ask the API for data. Returns the JSON reply, or None if something went wrong."""
    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()          # turns 404, 500 ... into an error
        return response.json()
    except requests.RequestException as error:
        print("Could not get the data:", error)
        return None


def make_table(data, records_key):
    """Turn the JSON reply into a pandas table."""
    records = data[records_key] if records_key else data
    return pd.json_normalize(records, sep="_")      # nested {"a": {"b": 1}} becomes column a_b


def tidy_data(df):
    """Rename, keep and clean the columns."""
    df = df.rename(columns=RENAME)

    # Earthquakes only: the coordinates arrive as a list [longitude, latitude, depth]
    if "geometry_coordinates" in df.columns:
        df["depth_km"] = df["geometry_coordinates"].apply(
            lambda coords: coords[2] if isinstance(coords, (list, tuple)) and len(coords) > 2 else None
        )
    else:
        df["depth_km"] = None

    if "time" in df.columns:
        df["time"] = pd.to_datetime(df["time"], unit="ms", errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S")
    else:
        df["time"] = None

    df = df.reindex(columns=KEEP)
    df = df.dropna(subset=MUST_HAVE)
    return df


def save_data(df, path):
    """Save the table as a CSV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} rows to {path}")


class EarthquakeSource:
    """Fetch, clean and save data from one configured earthquake API."""

    def __init__(self, url=URL, params=None):
        self.url = url
        self.params = params.copy() if params is not None else PARAMS.copy()

    def fetch(self):
        """Get the API reply and return the cleaned table, or None on a request error."""
        data = get_data(self.url, self.params)
        if data is None:
            return None

        table = make_table(data, RECORDS_KEY)
        return tidy_data(table)

    def save(self, table, path=RAW_FILE):
        """Save a cleaned table to a CSV file."""
        save_data(table, path)


def main():
    """Refresh the CSV used by the database and Streamlit app."""
    source = EarthquakeSource()
    table = source.fetch()
    if table is not None:
        print(table.head())
        source.save(table, RAW_FILE)


if __name__ == "__main__":
    main()
