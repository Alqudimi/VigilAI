from PySide6.QtWidgets import QDialog, QVBoxLayout, QLineEdit, QPushButton, QLabel, QMessageBox
from ..utils.email_notifier import EmailNotifier

class EmailConfigDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Email Notification Settings")
        self.notifier = EmailNotifier()
        self.config = self.notifier.load_config()

        layout = QVBoxLayout(self)

        self.server_input = QLineEdit(self.config.get('smtp_server', ''))
        self.port_input = QLineEdit(str(self.config.get('smtp_port', 587)))
        self.username_input = QLineEdit(self.config.get('username', ''))
        self.password_input = QLineEdit(self.config.get('password', ''))
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.recipient_input = QLineEdit(self.config.get('recipient_email', ''))

        save_button = QPushButton("Save Configuration")
        save_button.clicked.connect(self.save_settings)

        layout.addWidget(QLabel("SMTP Server:"))
        layout.addWidget(self.server_input)
        layout.addWidget(QLabel("SMTP Port:"))
        layout.addWidget(self.port_input)
        layout.addWidget(QLabel("Username (Email):"))
        layout.addWidget(self.username_input)
        layout.addWidget(QLabel("Password:"))
        layout.addWidget(self.password_input)
        layout.addWidget(QLabel("Recipient Email:"))
        layout.addWidget(self.recipient_input)
        layout.addWidget(save_button)

    def save_settings(self):
        """Validates input and saves the email configuration."""
        try:
            port = int(self.port_input.text())
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Port must be a number.")
            return

        new_config = {
            "smtp_server": self.server_input.text(),
            "smtp_port": port,
            "username": self.username_input.text(),
            "password": self.password_input.text(),
            "recipient_email": self.recipient_input.text()
        }

        # Basic validation
        if not all(new_config.values()):
            QMessageBox.warning(self, "Missing Information", "All fields are required.")
            return

        self.notifier.save_config(new_config)
        QMessageBox.information(self, "Success", "Email configuration saved successfully.")
        self.accept()
