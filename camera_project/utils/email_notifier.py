import smtplib
import json
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
import os

CONFIG_FILE = "email_config.json"

class EmailNotifier:
    def __init__(self):
        self.config = self.load_config()

    def load_config(self):
        """Loads email configuration from the JSON file."""
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        return {}

    def save_config(self, config):
        """Saves email configuration to the JSON file."""
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=4)
        self.config = config

    def is_configured(self):
        """Check if the email notifier is configured."""
        return all(k in self.config for k in ['smtp_server', 'smtp_port', 'username', 'password', 'recipient_email'])


    def send_alert_email(self, subject, body, image_data):
        """
        Sends an email with an attached image.

        Args:
            subject (str): The subject of the email.
            body (str): The body text of the email.
            image_data (bytes): The raw bytes of the image to attach.
        """
        if not self.is_configured():
            print("Email notifier is not configured. Skipping email.")
            return

        try:
            msg = MIMEMultipart()
            msg['From'] = self.config['username']
            msg['To'] = self.config['recipient_email']
            msg['Subject'] = subject

            msg.attach(MIMEText(body, 'plain'))

            if image_data:
                image = MIMEImage(image_data, name="detection.jpg")
                msg.attach(image)

            with smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port']) as server:
                server.starttls()
                server.login(self.config['username'], self.config['password'])
                server.send_message(msg)
                print("Alert email sent successfully!")

        except smtplib.SMTPAuthenticationError:
            print("SMTP Authentication Error: Incorrect username or password.")
        except Exception as e:
            print(f"Failed to send email: {e}")
