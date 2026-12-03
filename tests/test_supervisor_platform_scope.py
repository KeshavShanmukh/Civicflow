import tempfile
import unittest
from pathlib import Path

from backend.database import initialize
from backend.platform import CivicFlowPlatform
from backend.service import CivicFlowService, DomainError


class SupervisorPlatformScopeTests(unittest.TestCase):
    def test_supervisor_analytics_and_operations_stay_in_department(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "civicflow.sqlite3"
            initialize(database_path)
            core = CivicFlowService(database_path)
            platform = CivicFlowPlatform(database_path, core)
            administrator, _ = core.demo_session("admin")
            supervisor, _ = core.demo_session("supervisor")

            self.assertTrue(all(
                point["department"] == "Roads"
                for point in platform.city_map_data(supervisor)["points"]
            ))
            with self.assertRaises(DomainError):
                platform.city_map_data(supervisor, department="Electrical")
            self.assertEqual(
                sum(item["count"] for item in platform.hotspot_analysis(supervisor)), 1
            )
            snapshot = platform.analytics_snapshot(
                supervisor, "city", "city", 0, 9_999_999_999_999
            )
            self.assertEqual(snapshot["metrics"]["total"], 1)
            with self.assertRaises(DomainError):
                platform.analytics_snapshot(
                    supervisor, "department", "Electrical", 0, 9_999_999_999_999
                )
            self.assertTrue(all(
                policy["department"] == "Roads"
                for policy in platform.sla_policies(supervisor)
            ))
            with self.assertRaises(DomainError):
                platform.sla_policies(supervisor, "Electrical")
            with self.assertRaises(DomainError):
                platform.worker_profile(supervisor, "worker-3")
            with self.assertRaises(DomainError):
                platform.update_worker_availability(
                    supervisor, "worker-3", "offline", None, None
                )

            report_id = core.create_report({
                "id": "demo-citizen", "name": "Alex Morgan", "role": "citizen"
            }, {
                "category": "Streetlight",
                "description": "A streetlight is broken beside this dark alley.",
                "location": "Electrical test location",
            })["reportId"]
            order = platform.create_work_order(
                administrator, report_id, "Replace the damaged streetlight."
            )
            with self.assertRaises(DomainError):
                platform.work_order(supervisor, order["id"])
            with self.assertRaises(DomainError):
                platform.update_work_order_status(
                    supervisor, order["id"], "In Progress", "Started work."
                )


if __name__ == "__main__":
    unittest.main()
