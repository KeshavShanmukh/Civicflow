import tempfile
import unittest
from pathlib import Path

from backend.database import initialize
from backend.platform import CivicFlowPlatform
from backend.service import CivicFlowService, DomainError


class AccountLockEnforcementTests(unittest.TestCase):
    def test_lock_blocks_login_and_revokes_existing_sessions(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "civicflow.sqlite3"
            initialize(database_path)
            service = CivicFlowService(database_path)
            platform = CivicFlowPlatform(database_path, service)
            administrator, _ = service.demo_session("admin")
            email = "resident@example.test"
            password = "CivicFlow123"
            user, session_token = service.register("Resident User", email, password)

            platform.set_account_lock(administrator, user["id"], True, 10)

            self.assertIsNone(service.user_for_token(session_token))
            with self.assertRaises(DomainError) as error:
                service.authenticate(email, password)
            self.assertEqual(error.exception.status, 423)

            platform.set_account_lock(administrator, user["id"], False)
            authenticated_user, new_token = service.authenticate(email, password)
            self.assertEqual(authenticated_user["id"], user["id"])
            self.assertIsNotNone(service.user_for_token(new_token))


if __name__ == "__main__":
    unittest.main()
