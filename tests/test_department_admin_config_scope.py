import tempfile
import unittest
from pathlib import Path

from backend.database import initialize
from backend.platform import CivicFlowPlatform
from backend.service import CivicFlowService, DomainError


class DepartmentAdminConfigScopeTests(unittest.TestCase):
    def test_department_admin_cannot_change_or_read_other_departments(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "civicflow.sqlite3"
            initialize(database_path)
            core = CivicFlowService(database_path)
            platform = CivicFlowPlatform(database_path, core)
            department_admin, _ = core.demo_session("department_admin")

            with self.assertRaises(DomainError) as error:
                platform.update_department(
                    department_admin, "Electrical", {"description": "Changed outside scope."}
                )
            self.assertEqual(error.exception.status, 403)

            with self.assertRaises(DomainError):
                platform.set_department_categories(
                    department_admin, "Electrical", ["Streetlight"]
                )
            with self.assertRaises(DomainError):
                platform.set_department_region(department_admin, "Electrical", {
                    "regionName": "Electrical region",
                    "minLat": 10, "maxLat": 11, "minLon": 20, "maxLon": 21,
                })
            with self.assertRaises(DomainError):
                platform.set_department_policy(
                    department_admin, "Electrical", {"reviewRequired": True}
                )
            with self.assertRaises(DomainError):
                platform.configure_sla(
                    department_admin, "Electrical", "High", 24
                )
            with self.assertRaises(DomainError):
                platform.sla_policies(department_admin, "Electrical")
            self.assertTrue(all(
                policy["department"] == "Roads"
                for policy in platform.sla_policies(department_admin)
            ))

            with self.assertRaises(DomainError) as error:
                platform.set_account_lock(
                    department_admin, "demo-citizen", True, 10
                )
            self.assertEqual(error.exception.status, 403)


if __name__ == "__main__":
    unittest.main()
