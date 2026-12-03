import tempfile
import unittest
from pathlib import Path

from backend.database import initialize
from backend.platform import CivicFlowPlatform
from backend.service import CivicFlowService, DomainError


class DepartmentAdminScopeTests(unittest.TestCase):
    def test_department_admin_is_limited_to_own_reports_and_workers(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "civicflow.sqlite3"
            initialize(database_path)
            core = CivicFlowService(database_path)
            platform = CivicFlowPlatform(database_path, core)
            administrator, _ = core.demo_session("admin")
            department_admin, _ = core.demo_session("department_admin")

            visible_reports = core.state(department_admin)["reports"]
            self.assertTrue(visible_reports)
            self.assertEqual(
                {report["department"] for report in visible_reports}, {"Roads"}
            )
            analytics = core.analytics(department_admin)
            self.assertEqual(analytics["total"], len(visible_reports))
            self.assertTrue(
                all(row["name"] == "Roads" for row in analytics["departments"])
            )
            self.assertFalse(platform.search(department_admin, "streetlight"))

            platform.add_comment(
                administrator, "CF-1041", "The electrical department is reviewing this."
            )
            with self.assertRaises(DomainError) as error:
                platform.comments(department_admin, "CF-1041")
            self.assertEqual(error.exception.status, 403)

            with self.assertRaises(DomainError) as error:
                platform.worker_profile(department_admin, "worker-3")
            self.assertEqual(error.exception.status, 403)


if __name__ == "__main__":
    unittest.main()
