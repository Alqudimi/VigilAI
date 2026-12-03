import sqlite3
import unittest

from camera_project.utils.auth import (
    create_initial_admin,
    initialize_schema,
    verify_password,
)


class TestAuthSetup(unittest.TestCase):
    def setUp(self) -> None:
        self.connection = sqlite3.connect(":memory:")

    def tearDown(self) -> None:
        self.connection.close()

    def test_schema_initialization_does_not_create_default_user(self) -> None:
        initialize_schema(self.connection)

        users = self.connection.execute("SELECT name FROM users").fetchall()

        self.assertEqual(users, [])

    def test_initial_admin_uses_user_supplied_password(self) -> None:
        created = create_initial_admin(self.connection, "correct horse battery staple")

        self.assertTrue(created)
        row = self.connection.execute(
            "SELECT name, password, account_type FROM users"
        ).fetchone()
        self.assertIsNotNone(row)
        assert row is not None
        self.assertEqual(row[0], "admin")
        self.assertEqual(row[2], "Administrator")
        self.assertTrue(verify_password(row[1], "correct horse battery staple"))
        self.assertFalse(verify_password(row[1], "admin"))

    def test_existing_admin_is_not_overwritten(self) -> None:
        self.assertTrue(create_initial_admin(self.connection, "first-password"))

        created_again = create_initial_admin(self.connection, "second-password")

        self.assertFalse(created_again)
        row = self.connection.execute(
            "SELECT password FROM users WHERE name = ?", ("admin",)
        ).fetchone()
        self.assertIsNotNone(row)
        assert row is not None
        self.assertTrue(verify_password(row[0], "first-password"))
        self.assertFalse(verify_password(row[0], "second-password"))

    def test_empty_password_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            create_initial_admin(self.connection, "")


if __name__ == "__main__":
    unittest.main()
