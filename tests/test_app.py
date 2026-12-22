"""Offline tests for the app's data, database and user functions."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import pandas as pd
import requests

import fetch_data
from app_model.db import connect_database
from app_model.records import (
    add_record,
    count_records,
    delete_record,
    get_all_records,
    get_columns,
    load_csv,
    search_records,
    update_record,
)
from app_model.schema import create_user_table
from app_model.users import get_user, login_user, register_user


class FetchDataTests(unittest.TestCase):
    def test_make_table_flattens_api_records(self):
        data = {
            "features": [
                {
                    "properties": {"mag": 3.5, "place": "Test location", "time": 1700000000000},
                    "geometry": {"coordinates": [-120.0, 38.0, 7.0]},
                }
            ]
        }
        table = fetch_data.make_table(data, "features")
        self.assertIn("properties_mag", table.columns)
        self.assertIn("geometry_coordinates", table.columns)
        self.assertEqual(len(table), 1)

    def test_tidy_data_formats_and_selects_columns(self):
        raw = pd.DataFrame(
            {
                "properties_mag": [3.5],
                "properties_place": ["Test location"],
                "properties_time": [1700000000000],
                "properties_magType": ["ml"],
                "properties_sig": [50],
                "properties_tsunami": [0],
                "geometry_coordinates": [[-120.0, 38.0, 7.0]],
            }
        )
        clean = fetch_data.tidy_data(raw)
        self.assertEqual(
            list(clean.columns),
            ["time", "place", "mag", "mag_type", "depth_km", "significance", "tsunami"],
        )
        self.assertEqual(clean.loc[0, "depth_km"], 7.0)
        self.assertEqual(clean.loc[0, "time"], "2023-11-14 22:13:20")

    def test_tidy_data_drops_rows_without_magnitude(self):
        raw = pd.DataFrame(
            {
                "properties_mag": [2.8, None],
                "properties_place": ["Keep", "Drop"],
                "properties_time": [1700000000000, 1700000000001],
                "properties_magType": ["ml", "ml"],
                "properties_sig": [10, 0],
                "properties_tsunami": [0, 0],
                "geometry_coordinates": [[-120.0, 38.0, 4.0], [-120.0, 38.0, 5.0]],
            }
        )
        clean = fetch_data.tidy_data(raw)
        self.assertEqual(len(clean), 1)
        self.assertEqual(clean.loc[0, "place"], "Keep")

    def test_tidy_data_handles_empty_api_reply(self):
        clean = fetch_data.tidy_data(pd.DataFrame())
        self.assertEqual(len(clean), 0)
        self.assertEqual(
            list(clean.columns),
            ["time", "place", "mag", "mag_type", "depth_km", "significance", "tsunami"],
        )

    def test_tidy_data_handles_missing_coordinates_and_invalid_time(self):
        raw = pd.DataFrame(
            {
                "properties_mag": [3.0],
                "properties_place": ["Test location"],
                "properties_time": ["not a timestamp"],
                "properties_magType": ["ml"],
                "properties_sig": [10],
                "properties_tsunami": [0],
                "geometry_coordinates": [[]],
            }
        )
        clean = fetch_data.tidy_data(raw)
        self.assertEqual(len(clean), 1)
        self.assertTrue(pd.isna(clean.loc[0, "time"]))
        self.assertTrue(pd.isna(clean.loc[0, "depth_km"]))

    def test_save_data_creates_parent_folder_and_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "new" / "raw.csv"
            frame = pd.DataFrame({"mag": [2.5, 3.0]})
            fetch_data.save_data(frame, target)
            loaded = pd.read_csv(target)
            self.assertEqual(loaded["mag"].tolist(), [2.5, 3.0])

    @patch("fetch_data.requests.get")
    def test_get_data_returns_json_after_success(self, get):
        response = Mock()
        response.json.return_value = {"features": []}
        get.return_value = response
        self.assertEqual(fetch_data.get_data("https://example.test", {"limit": 1}), {"features": []})
        response.raise_for_status.assert_called_once_with()

    @patch("fetch_data.requests.get", side_effect=requests.Timeout("offline"))
    def test_get_data_handles_request_error(self, get):
        self.assertIsNone(fetch_data.get_data("https://example.test", {}))
        get.assert_called_once()

    @patch("fetch_data.get_data")
    def test_earthquake_source_fetches_and_saves_with_its_settings(self, get_data):
        get_data.return_value = {
            "features": [
                {
                    "properties": {
                        "mag": 3.5,
                        "place": "Test location",
                        "time": 1700000000000,
                        "magType": "ml",
                        "sig": 50,
                        "tsunami": 0,
                    },
                    "geometry": {"coordinates": [-120.0, 38.0, 7.0]},
                }
            ]
        }
        params = {"limit": 1}
        source = fetch_data.EarthquakeSource("https://example.test", params)
        params["limit"] = 2

        table = source.fetch()
        self.assertEqual(get_data.call_args.args, ("https://example.test", {"limit": 1}))
        self.assertEqual(table.loc[0, "place"], "Test location")

        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "source.csv"
            source.save(table, target)
            self.assertTrue(target.exists())
            self.assertEqual(pd.read_csv(target).loc[0, "mag"], 3.5)


class UserTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.conn = connect_database(Path(self.temp.name) / "users.db")
        create_user_table(self.conn)

    def tearDown(self):
        self.conn.close()
        self.temp.cleanup()

    def test_register_user_success_and_password_hash(self):
        ok, message = register_user(self.conn, "alvin", "securepass")
        self.assertTrue(ok)
        self.assertIn("Registered", message)
        stored = get_user(self.conn, "alvin")[2]
        self.assertNotEqual(stored, "securepass")
        self.assertTrue(stored.startswith("$2"))

    def test_register_rejects_empty_and_short_password(self):
        self.assertFalse(register_user(self.conn, "   ", "securepass")[0])
        self.assertFalse(register_user(self.conn, "alvin", "short")[0])
        self.assertIsNone(get_user(self.conn, "alvin"))

    def test_register_rejects_duplicate_username_case_insensitively(self):
        self.assertTrue(register_user(self.conn, "Alvin", "securepass")[0])
        self.assertFalse(register_user(self.conn, "alvin", "anotherpass")[0])

    def test_login_accepts_correct_password_and_rejects_wrong_password(self):
        register_user(self.conn, "alvin", "securepass")
        self.assertTrue(login_user(self.conn, "alvin", "securepass")[0])
        ok, message = login_user(self.conn, "alvin", "wrongpass")
        self.assertFalse(ok)
        self.assertEqual(message, "Wrong username or password.")
        self.assertFalse(login_user(self.conn, "missing", "wrongpass")[0])


class RecordTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)
        self.csv_path = self.folder / "raw.csv"
        pd.DataFrame(
            {
                "place": ["North test", "South test"],
                "mag": [3.2, 4.1],
                "time": ["2026-01-01", "2026-01-02"],
            }
        ).to_csv(self.csv_path, index=False)
        self.conn = connect_database(self.folder / "app.db")
        self.row_count = load_csv(self.conn, self.csv_path)

    def tearDown(self):
        self.conn.close()
        self.temp.cleanup()

    def test_load_csv_and_read_columns_and_count(self):
        self.assertEqual(self.row_count, 2)
        self.assertEqual(count_records(self.conn), 2)
        self.assertEqual(get_columns(self.conn), ["place", "mag", "time"])
        self.assertEqual(len(get_all_records(self.conn)), 2)

    def test_search_matches_text_and_keeps_user_text_as_a_value(self):
        found = search_records(self.conn, "place", "north")
        self.assertEqual(found["place"].tolist(), ["North test"])
        malicious_text = "'; DROP TABLE records; --"
        self.assertTrue(search_records(self.conn, "place", malicious_text).empty)
        self.assertEqual(count_records(self.conn), 2)

    def test_add_update_and_delete_record(self):
        add_record(self.conn, {"place": "New test", "mag": 2.7, "time": "2026-01-03"})
        self.assertEqual(count_records(self.conn), 3)
        row_id = int(get_all_records(self.conn).iloc[-1]["row_id"])
        self.assertEqual(update_record(self.conn, row_id, "place", "Updated test"), 1)
        self.assertEqual(get_all_records(self.conn).iloc[-1]["place"], "Updated test")
        self.assertEqual(delete_record(self.conn, row_id), 1)
        self.assertEqual(count_records(self.conn), 2)
        self.assertEqual(delete_record(self.conn, 9999), 0)

    def test_unknown_column_is_rejected(self):
        with self.assertRaises(ValueError):
            search_records(self.conn, "place; DROP TABLE records; --", "x")
        self.assertEqual(count_records(self.conn), 2)


if __name__ == "__main__":
    unittest.main()
