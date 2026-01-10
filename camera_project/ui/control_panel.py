from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox,
                               QPushButton, QListWidget, QMessageBox, QDialog)
from PySide6.QtCore import Qt
import os
from .alert_settings_dialog import AlertSettingsDialog
from .management_dialog import Management_Dialog

class Control_Panel(QWidget):
    """
    A QWidget that provides controls for the camera and detection settings.
    """
    def __init__(self, detector, parent=None):
        super().__init__(parent)
        self.detector = detector
        self.classnames = []
        self.alert_labels = []

        control_layout = QVBoxLayout(self)

        # UI Elements
        self.manage_cameras_button = QPushButton("Manage Cameras", self)

        self.target_classes_list = QListWidget(self)
        self.target_classes_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)

        self.start_button = QPushButton("Start", self)
        self.stop_button = QPushButton("Stop", self)
        self.add_zone_button = QPushButton("Add Zone")
        self.alert_settings_button = QPushButton("Alert Settings", self)
        self.email_settings_button = QPushButton("Email Settings", self)
        self.set_alert_button = QPushButton("Set Alert Shape", self)

        # Layout
        header_control_layout = QHBoxLayout()
        titel_control = QLabel("Select Target Classes")
        header_control_layout.addWidget(titel_control)

        refresh_button = QPushButton('🔄️')
        refresh_button.clicked.connect(self.load_data)
        header_control_layout.addWidget(refresh_button)

        control_layout.addLayout(header_control_layout)
        control_layout.addWidget(self.target_classes_list)
        control_layout.addWidget(self.manage_cameras_button)
        control_layout.addWidget(self.start_button)
        control_layout.addWidget(self.stop_button)
        control_layout.addWidget(self.add_zone_button)
        control_layout.addWidget(self.alert_settings_button)
        control_layout.addWidget(self.email_settings_button)
        control_layout.addWidget(self.set_alert_button)

        self.setLayout(control_layout)
        self.load_data()

    def open_alert_settings(self):
        """Opens the alert settings dialog."""
        dialog = AlertSettingsDialog(self, self.detector.classnames)
        if dialog.exec():
            self.alert_labels = dialog.selected_alerts
            QMessageBox.information(self, "Alert Settings", f"Alerts updated for: {', '.join(self.alert_labels)}")

    def open_management_dialog(self):
        """Opens the management dialog."""
        dialog = Management_Dialog(self)
        dialog.exec()
        # After the dialog is closed, reload the class names
        self.load_data()

    def load_data(self):
        """Loads the object class names from the coco.name file."""
        coco_names_path = './model/coco.names'
        if os.path.exists(coco_names_path):
            self.classnames.clear()
            self.target_classes_list.clear()
            with open(coco_names_path, "r", encoding='utf-8') as file:
                self.classnames = [line.strip() for line in file.readlines() if line.strip()]
                self.target_classes_list.addItems(self.classnames)
        else:
            QMessageBox.warning(self, "File Not Found", f"Could not find the file: {coco_names_path}")
