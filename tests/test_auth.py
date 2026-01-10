import unittest
import bcrypt
import sqlite3
import os

class TestAuth(unittest.TestCase):

    def setUp(self):
        """Set up a temporary database for testing."""
        self.db_path = "test_users.db"
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                name TEXT NOT NULL UNIQUE,
                password BLOB NOT NULL,
                account_type TEXT NOT NULL
            )
        ''')
        self.conn.commit()

    def tearDown(self):
        """Remove the temporary database after tests."""
        self.conn.close()
        os.remove(self.db_path)

    def test_password_hashing(self):
        """
        Tests that a password can be hashed, stored, and then verified correctly.
        """
        password = "test_password"
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)

        # Store in dummy database
        self.cursor.execute("INSERT INTO users (name, password, account_type) VALUES (?, ?, ?)",
                            ("testuser", hashed_password, "Regular User"))
        self.conn.commit()

        # Retrieve from database
        self.cursor.execute("SELECT password FROM users WHERE name = ?", ("testuser",))
        stored_hash = self.cursor.fetchone()[0]

        # Verify
        self.assertTrue(bcrypt.checkpw(password.encode('utf-8'), stored_hash))
        self.assertFalse(bcrypt.checkpw("wrong_password".encode('utf-8'), stored_hash))

if __name__ == '__main__':
    unittest.main()
