import sys
import sqlite3
import bcrypt
from PySide6.QtWidgets import (QApplication, QDialog, QVBoxLayout, QLineEdit,
                               QPushButton, QLabel, QMessageBox)
from camera_project.ui.main_window import MainWindow

class LoginDialog(QDialog):
    """
    A simple login dialog to authenticate users against the database.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Login")
        self.account_type = None

        layout = QVBoxLayout(self)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        login_button = QPushButton("Login")
        login_button.clicked.connect(self.check_credentials)

        layout.addWidget(QLabel("Username:"))
        layout.addWidget(self.username_input)
        layout.addWidget(QLabel("Password:"))
        layout.addWidget(self.password_input)
        layout.addWidget(login_button)

    def check_credentials(self):
        """
        Checks the entered username and password against the database.
        """
        username = self.username_input.text()
        password = self.password_input.text().encode('utf-8') # Encode password for bcrypt

        if not username or not password:
            QMessageBox.warning(self, "Login Failed", "Please enter both username and password.")
            return

        try:
            conn = sqlite3.connect("users.db")
            cursor = conn.cursor()
            cursor.execute("SELECT password, account_type FROM users WHERE name = ?", (username,))
            result = cursor.fetchone()
            conn.close()

            if result:
                hashed_password, account_type = result
                if bcrypt.checkpw(password, hashed_password):
                    self.account_type = account_type
                    self.accept() # Close the dialog successfully
                else:
                    QMessageBox.warning(self, "Login Failed", "Invalid username or password.")
            else:
                QMessageBox.warning(self, "Login Failed", "Invalid username or password.")
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Database Error", f"Could not connect to the user database: {e}")
            self.setup_default_admin()


    def setup_default_admin(self):
        """Creates a default admin if the database is not set up."""
        try:
            conn = sqlite3.connect("users.db")
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    password BLOB NOT NULL,
                    account_type TEXT NOT NULL,
                    login_count INTEGER DEFAULT 0,
                    total_time_spent REAL DEFAULT 0
                )
            ''')
            # Check if an admin user exists
            cursor.execute("SELECT id FROM users WHERE name = 'admin'")
            if not cursor.fetchone():
                salt = bcrypt.gensalt()
                hashed_password = bcrypt.hashpw(b'admin', salt)
                cursor.execute("INSERT INTO users (name, password, account_type) VALUES (?, ?, ?)",
                               ('admin', hashed_password, 'Administrator'))
                conn.commit()
                QMessageBox.information(self, "Database Setup",
                                        "No users found. A default admin account has been created with username 'admin' and password 'admin'.")
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Database Error", f"Failed to set up the database: {e}")



if __name__ == '__main__':
    app = QApplication(sys.argv)

    login_dialog = LoginDialog()

    # Show the login dialog and wait for it to be accepted
    if login_dialog.exec() == QDialog.DialogCode.Accepted:
        account_type = login_dialog.account_type

        main_window = MainWindow(typeAccont=account_type)
        main_window.showMaximized()

        sys.exit(app.exec())
    else:
        # If login is cancelled, the application exits
        sys.exit(0)
