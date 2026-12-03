import tempfile
import unittest
from pathlib import Path

from backend.database import initialize
from backend.platform import CivicFlowPlatform
from backend.service import CivicFlowService, DomainError


class WorkerSelfServiceTests(unittest.TestCase):
    def test_worker_account_maps_to_its_staff_record_for_self_service(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "civicflow.sqlite3"
            initialize(database_path)
            core = CivicFlowService(database_path)
            platform = CivicFlowPlatform(database_path, core)
            worker, _ = core.demo_session("worker")

            profile = platform.worker_profile(worker, "worker-1")
            self.assertEqual(profile["worker"]["name"], worker["name"])
            availability = platform.update_worker_availability(
                worker, "worker-1", "offline", None, None
            )
            self.assertEqual(availability["status"], "offline")

            with self.assertRaises(DomainError) as error:
                platform.worker_profile(worker, "worker-2")
            self.assertEqual(error.exception.status, 403)
            with self.assertRaises(DomainError) as error:
                platform.update_worker_availability(
                    worker, "worker-2", "offline", None, None
                )
            self.assertEqual(error.exception.status, 403)


if __name__ == "__main__":
    unittest.main()
