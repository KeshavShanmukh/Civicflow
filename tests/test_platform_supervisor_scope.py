import tempfile
import unittest
from pathlib import Path

from backend.database import initialize
from backend.platform import CivicFlowPlatform
from backend.service import CivicFlowService, DomainError


class SupervisorReportScopeTests(unittest.TestCase):
    def test_supervisor_cannot_read_comments_from_another_department(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "civicflow.sqlite3"
            initialize(database_path)
            core = CivicFlowService(database_path)
            platform = CivicFlowPlatform(database_path, core)
            administrator, _ = core.demo_session("admin")
            supervisor, _ = core.demo_session("supervisor")

            platform.add_comment(administrator, "CF-1041", "Review confirms the streetlight is out.")

            with self.assertRaises(DomainError) as error:
                platform.comments(supervisor, "CF-1041")

            self.assertEqual(error.exception.status, 403)


if __name__ == "__main__":
    unittest.main()
