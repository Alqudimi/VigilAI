from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
                               QPushButton, QMessageBox, QInputDialog, QComboBox, QLineEdit, QLabel)
from ..utils.camera_database import get_all_cameras, add_camera, update_camera, delete_camera

class CameraManagementDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Camera Management")
        self.setMinimumSize(600, 400)

        layout = QVBoxLayout(self)

        self.camera_table = QTableWidget()
        self.camera_table.setColumnCount(4)
        self.camera_table.setHorizontalHeaderLabels(["ID", "Name", "Type", "Source"])
        self.camera_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.camera_table)

        button_layout = QHBoxLayout()
        add_button = QPushButton("Add Camera")
        add_button.clicked.connect(self.add_camera_dialog)
        edit_button = QPushButton("Edit Camera")
        edit_button.clicked.connect(self.edit_camera_dialog)
        delete_button = QPushButton("Delete Camera")
        delete_button.clicked.connect(self.delete_camera)

        button_layout.addWidget(add_button)
        button_layout.addWidget(edit_button)
        button_layout.addWidget(delete_button)
        layout.addLayout(button_layout)

        self.load_cameras()

    def load_cameras(self):
        """Loads camera data from the database and populates the table."""
        cameras = get_all_cameras()
        self.camera_table.setRowCount(len(cameras))
        for row, cam in enumerate(cameras):
            self.camera_table.setItem(row, 0, QTableWidgetItem(str(cam[0])))
            self.camera_table.setItem(row, 1, QTableWidgetItem(cam[1]))
            self.camera_table.setItem(row, 2, QTableWidgetItem(cam[2]))
            self.camera_table.setItem(row, 3, QTableWidgetItem(cam[3]))

    def add_camera_dialog(self):
        """Shows a dialog to add a new camera."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Add New Camera")
        layout = QVBoxLayout(dialog)

        name_edit = QLineEdit()
        name_edit.setPlaceholderText("Camera Name (e.g., Front Door)")
        type_combo = QComboBox()
        type_combo.addItems(["local", "ip"])
        source_edit = QLineEdit()
        source_edit.setPlaceholderText("0 for webcam, rtsp://... for IP cam")

        ok_button = QPushButton("OK")
        ok_button.clicked.connect(dialog.accept)

        layout.addWidget(QLabel("Name:"))
        layout.addWidget(name_edit)
        layout.addWidget(QLabel("Type:"))
        layout.addWidget(type_combo)
        layout.addWidget(QLabel("Source:"))
        layout.addWidget(source_edit)
        layout.addWidget(ok_button)

        if dialog.exec():
            name = name_edit.text()
            cam_type = type_combo.currentText()
            source = source_edit.text()
            if name and source:
                success, message = add_camera(name, cam_type, source)
                QMessageBox.information(self, "Result", message)
                self.load_cameras()
            else:
                QMessageBox.warning(self, "Input Error", "Name and Source cannot be empty.")

    def edit_camera_dialog(self):
        """Shows a dialog to edit the selected camera."""
        selected_row = self.camera_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Selection Error", "Please select a camera to edit.")
            return

        cam_id = int(self.camera_table.item(selected_row, 0).text())
        current_name = self.camera_table.item(selected_row, 1).text()
        current_type = self.camera_table.item(selected_row, 2).text()
        current_source = self.camera_table.item(selected_row, 3).text()

        dialog = QDialog(self)
        dialog.setWindowTitle("Edit Camera")
        layout = QVBoxLayout(dialog)

        name_edit = QLineEdit(current_name)
        type_combo = QComboBox()
        type_combo.addItems(["local", "ip"])
        type_combo.setCurrentText(current_type)
        source_edit = QLineEdit(current_source)

        ok_button = QPushButton("OK")
        ok_button.clicked.connect(dialog.accept)

        layout.addWidget(QLabel("Name:"))
        layout.addWidget(name_edit)
        layout.addWidget(QLabel("Type:"))
        layout.addWidget(type_combo)
        layout.addWidget(QLabel("Source:"))
        layout.addWidget(source_edit)
        layout.addWidget(ok_button)

        if dialog.exec():
            name = name_edit.text()
            cam_type = type_combo.currentText()
            source = source_edit.text()
            if name and source:
                success, message = update_camera(cam_id, name, cam_type, source)
                QMessageBox.information(self, "Result", message)
                self.load_cameras()
            else:
                QMessageBox.warning(self, "Input Error", "Name and Source cannot be empty.")

    def delete_camera(self):
        """Deletes the selected camera after confirmation."""
        selected_row = self.camera_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Selection Error", "Please select a camera to delete.")
            return

        cam_id = int(self.camera_table.item(selected_row, 0).text())
        confirm = QMessageBox.question(self, "Confirm Deletion",
                                       "Are you sure you want to delete this camera?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            success, message = delete_camera(cam_id)
            QMessageBox.information(self, "Result", message)
            self.load_cameras()
