from PySide6.QtWidgets import (QDialog, QVBoxLayout, QScrollArea, QWidget, QGridLayout,
                               QLabel, QPushButton, QHBoxLayout, QMessageBox)
from PySide6.QtGui import QPixmap
import os
from .add_face_window import Add_Face_In_Training

class UnknownFacesDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Review Unknown Faces")
        self.setMinimumSize(800, 600)
        self.unknown_faces_dir = './data/unknown_faces'

        self.main_layout = QVBoxLayout(self)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_content = QWidget()
        self.grid_layout = QGridLayout(self.scroll_content)

        self.scroll_area.setWidget(self.scroll_content)
        self.main_layout.addWidget(self.scroll_area)

        self.load_unknown_faces()

    def load_unknown_faces(self):
        """Loads and displays images from the unknown_faces directory."""
        # Clear existing widgets
        for i in reversed(range(self.grid_layout.count())):
            self.grid_layout.itemAt(i).widget().setParent(None)

        if not os.path.exists(self.unknown_faces_dir):
            self.grid_layout.addWidget(QLabel("No unknown faces have been saved yet."), 0, 0)
            return

        image_files = [f for f in os.listdir(self.unknown_faces_dir) if f.endswith('.jpg')]

        if not image_files:
            self.grid_layout.addWidget(QLabel("No unknown faces to review."), 0, 0)
            return

        row, col = 0, 0
        for image_file in image_files:
            pixmap = QPixmap(os.path.join(self.unknown_faces_dir, image_file))
            image_label = QLabel()
            image_label.setPixmap(pixmap.scaled(150, 150))

            add_button = QPushButton("Add Face")
            delete_button = QPushButton("Delete")

            # Use a lambda with a default argument to capture the current image_file
            add_button.clicked.connect(lambda _, f=image_file: self.add_face(f))
            delete_button.clicked.connect(lambda _, f=image_file: self.delete_face(f))

            image_widget = QWidget()
            layout = QVBoxLayout(image_widget)
            layout.addWidget(image_label)
            btn_layout = QHBoxLayout()
            btn_layout.addWidget(add_button)
            btn_layout.addWidget(delete_button)
            layout.addLayout(btn_layout)

            self.grid_layout.addWidget(image_widget, row, col)

            col += 1
            if col > 4:
                col = 0
                row += 1

    def add_face(self, image_file):
        """Opens the AddFaceWindow for the selected unknown face."""
        # This is a simplified integration. A real implementation would need
        # to pass the image data to the AddFaceWindow. For now, we'll just
        # open the window and the user has to re-capture.
        # Then, we delete the unknown face record.
        add_face_dialog = Add_Face_In_Training(parent=self)
        # The Add_Face_In_Training is not a QDialog, so we can't use exec().
        # We will assume for now that we just need to show it.
        # A more robust solution would be to make it a dialog or signal completion.
        add_face_dialog.show()
        self.delete_face(image_file, confirm=False) # Delete after adding
        QMessageBox.information(self, "Action Complete", "The 'Add Face' window has been opened. Please complete the process there. The unknown record has been removed.")
        self.load_unknown_faces() # Refresh the view


    def delete_face(self, image_file, confirm=True):
        """Deletes the selected unknown face image."""
        reply = QMessageBox.question(self, 'Confirm Delete',
                                     f'Are you sure you want to delete this image?',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                     QMessageBox.StandardButton.No) if confirm else QMessageBox.StandardButton.Yes

        if reply == QMessageBox.StandardButton.Yes:
            try:
                os.remove(os.path.join(self.unknown_faces_dir, image_file))
                if confirm:
                     QMessageBox.information(self, "Deleted", "Image successfully deleted.")
            except OSError as e:
                QMessageBox.warning(self, "Error", f"Could not delete file: {e}")
            self.load_unknown_faces() # Refresh
