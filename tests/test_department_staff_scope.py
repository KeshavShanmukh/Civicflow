import tempfile
import unittest
from pathlib import Path

from backend.database import initialize, read_connection
from backend.platform import CivicFlowPlatform
from backend.service import CivicFlowService, DomainError


class DepartmentStaffScopeTests(unittest.TestCase):
    def test_staff_reads_and_analytics_are_limited_to_their_department(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "civicflow.sqlite3"
            initialize(database_path)
            core = CivicFlowService(database_path)
            platform = CivicFlowPlatform(database_path, core)
            administrator, _ = core.demo_session("admin")
            staff, _ = core.demo_session("staff")

            visible_reports = core.state(staff)["reports"]
            self.assertTrue(visible_reports)
            self.assertEqual(
                {report["department"] for report in visible_reports}, {"Roads"}
            )
            self.assertEqual(core.analytics(staff)["total"], len(visible_reports))
            self.assertFalse(platform.search(staff, "streetlight"))
            self.assertTrue(all(
                point["department"] == "Roads"
                for point in platform.city_map_data(staff)["points"]
            ))
            self.assertTrue(all(
                policy["department"] == "Roads"
                for policy in platform.sla_policies(staff)
            ))
            snapshot = platform.analytics_snapshot(
                staff, "city", "city", 0, 9_999_999_999_999
            )
            self.assertEqual(snapshot["metrics"]["total"], len(visible_reports))
            with self.assertRaises(DomainError):
                platform.city_map_data(staff, department="Electrical")
            with self.assertRaises(DomainError):
                platform.analytics_snapshot(
                    staff, "department", "Electrical", 0, 9_999_999_999_999
                )

            platform.add_comment(
                administrator, "CF-1041", "Electrical team is investigating."
            )
            with self.assertRaises(DomainError):
                platform.comments(staff, "CF-1041")

            with read_connection(database_path) as connection:
                work_order = connection.execute(
                    "SELECT id FROM work_orders WHERE report_id='CF-1041'"
                ).fetchone()
            self.assertIsNotNone(work_order)
            with self.assertRaises(DomainError):
                platform.work_order(staff, work_order["id"])
            with self.assertRaises(DomainError):
                platform.worker_profile(staff, "worker-3")


if __name__ == "__main__":
    unittest.main()
