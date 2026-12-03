import csv
import io
import tempfile
import unittest
from pathlib import Path

from backend.database import initialize
from backend.service import CivicFlowService


class CsvExportTests(unittest.TestCase):
    def test_export_neutralizes_spreadsheet_formulas_in_report_text(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "civicflow.sqlite3"
            initialize(database_path)
            service = CivicFlowService(database_path)
            citizen = {
                "id": "demo-citizen",
                "name": "Alex Morgan",
                "role": "citizen",
            }
            administrator = {"id": "demo-admin", "name": "Jordan Lee", "role": "admin"}
            description = "=1+1 is a reportable road hazard"
            location = "=1+1 test location"

            service.create_report(citizen, {
                "category": "Pothole",
                "description": description,
                "location": location,
            })
            rows = csv.DictReader(io.StringIO(service.export_csv(administrator)))
            exported_report = next(row for row in rows if row["description"] == "'" + description)

            self.assertEqual(exported_report["title"], "'" + description)
            self.assertEqual(exported_report["location"], "'" + location)
            self.assertEqual(exported_report["category"], "Pothole")


if __name__ == "__main__":
    unittest.main()
