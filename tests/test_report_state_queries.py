import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import backend.service as service_module
from backend.database import initialize
from backend.service import CivicFlowService


class ReportStateQueryTests(unittest.TestCase):
    def test_report_histories_are_loaded_in_one_batched_query(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "civicflow.sqlite3"
            initialize(database_path)
            service = CivicFlowService(database_path)
            administrator = {"id": "demo-admin", "name": "Jordan Lee", "role": "admin"}
            statements = []
            original_read_connection = service_module.read_connection

            @contextmanager
            def traced_read_connection(path):
                with original_read_connection(path) as connection:
                    connection.set_trace_callback(statements.append)
                    yield connection

            with patch.object(service_module, "read_connection", traced_read_connection):
                state = service.state(administrator)

            history_queries = [
                statement for statement in statements if "FROM report_events" in statement
            ]
            self.assertEqual(len(history_queries), 1)
            self.assertEqual(len(state["reports"]), 5)
            self.assertTrue(next(
                report for report in state["reports"] if report["id"] == "CF-1042"
            )["history"])


if __name__ == "__main__":
    unittest.main()
