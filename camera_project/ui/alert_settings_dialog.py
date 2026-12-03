from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QListWidget, QPushButton

class AlertSettingsDialog(QDialog):
    """
    A QDialog for selecting which object classes should trigger an alert.
    """
    def __init__(self, parent, classnames):
        super().__init__(parent)
        self.setWindowTitle("Alert Settings")
        self.setMinimumSize(300, 400)

        self.selected_alerts = []

        self.layout = QVBoxLayout(self)

        self.instructions_label = QLabel("Select shapes to receive alerts for:", self)
        self.alert_shapes_list = QListWidget(self)
        self.alert_shapes_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.alert_shapes_list.addItems(classnames)

        self.save_button = QPushButton("Save Alerts", self)
        self.save_button.clicked.connect(self.save_alerts)

        self.layout.addWidget(self.instructions_label)
        self.layout.addWidget(self.alert_shapes_list)
        self.layout.addWidget(self.save_button)

        self.setLayout(self.layout)

    def save_alerts(self):
        """
        Saves the selected alert shapes and closes the dialog.
        """
        self.selected_alerts = [item.text() for item in self.alert_shapes_list.selectedItems()]
        self.accept()
