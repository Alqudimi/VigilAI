import sqlite3
import sys

from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from camera_project.ui.main_window import MainWindow
from camera_project.utils.auth import (
    create_initial_admin,
    initialize_schema,
    verify_password,
)

DB_PATH = "users.db"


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
        password = self.password_input.text().encode(
            "utf-8"
        )  # Encode password for bcrypt

        if not username or not password:
            QMessageBox.warning(
                self, "Login Failed", "Please enter both username and password."
            )
            return

        try:
            conn = sqlite3.connect("users.db")
            cursor = conn.cursor()
            cursor.execute(
                "SELECT password, account_type FROM users WHERE name = ?", (username,)
            )
            result = cursor.fetchone()
            conn.close()

            if result:
                hashed_password, account_type = result
                if verify_password(hashed_password, password.decode("utf-8")):
                    self.account_type = account_type
                    self.accept()  # Close the dialog successfully
                else:
                    QMessageBox.warning(
                        self, "Login Failed", "Invalid username or password."
                    )
            else:
                QMessageBox.warning(
                    self, "Login Failed", "Invalid username or password."
                )
        except sqlite3.Error as e:
            QMessageBox.critical(
                self, "Database Error", f"Could not connect to the user database: {e}"
            )
            self.setup_default_admin()

    def setup_default_admin(self):
        """Initialize the database and require a user-chosen admin password."""
        try:
            conn = sqlite3.connect(DB_PATH)
            initialize_schema(conn)
            existing = conn.execute(
                "SELECT 1 FROM users WHERE name = ? LIMIT 1", ("admin",)
            ).fetchone()
            if existing:
                conn.close()
                return

            password, accepted = QInputDialog.getText(
                self,
                "Create administrator",
                "Choose an administrator password:",
                QLineEdit.EchoMode.Password,
            )
            if not accepted or not password:
                conn.close()
                QMessageBox.warning(
                    self,
                    "Setup required",
                    "An administrator password is required before signing in.",
                )
                return
            confirmation, confirmed = QInputDialog.getText(
                self,
                "Confirm administrator password",
                "Enter the administrator password again:",
                QLineEdit.EchoMode.Password,
            )
            if not confirmed or password != confirmation:
                conn.close()
                QMessageBox.warning(
                    self, "Setup failed", "The passwords did not match."
                )
                return
            if create_initial_admin(conn, password):
                QMessageBox.information(
                    self,
                    "Database Setup",
                    "The administrator account was created successfully.",
                )
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(
                self, "Database Error", f"Failed to set up the database: {e}"
            )


if __name__ == "__main__":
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
