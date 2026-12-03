from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QLineEdit, QProgressBar, QSpacerItem, QSizePolicy
from PySide6.QtGui import QFont, QImage, QPixmap
from PySide6.QtCore import Qt, QTimer
import cv2
import os
import json
from ..threads.image_capture_thread import ImageCaptureThread
from ..threads.training_thread import TrainingThread

class Add_Face_In_Training(QWidget):
    """
    A QWidget for adding new faces to the face recognition system.
    It handles camera capture, image saving, and triggering the training process.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Face Recognition System")
        self.setGeometry(100, 100, 800, 600)
        self.setStyleSheet(self.get_stylesheet())

        self.main_layout = QVBoxLayout(self)
        self.cap = None
        self.timer = QTimer(self)
        self.capture_thread = None
        self.training_thread = None
        self.subfolder_path = ""

        self.face_cascade_path = "haarcascade_frontalface_default.xml"
        self.model_path = './data/data_FaceRecognitionSystem/trained_model.yml'
        self.training_images_path = './data/training_images'

        self.init_ui()

    def init_ui(self):
        """
        Initializes the user interface components.
        """
        title_label = QLabel("Face Recognition System")
        title_label.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(title_label)

        self.video_label = QLabel("Camera Feed")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setFixedSize(640, 480)
        self.main_layout.addWidget(self.video_label)

        self.start_camera_button = QPushButton("Start Camera")
        self.start_camera_button.setFont(QFont("Arial", 14))
        self.start_camera_button.clicked.connect(self.start_capture)
        self.main_layout.addWidget(self.start_camera_button)

        self.start_capture_button = QPushButton("Capture Images")
        self.start_capture_button.setFont(QFont("Arial", 14))
        self.start_capture_button.clicked.connect(self.start_image_capture)
        self.start_capture_button.hide()
        self.main_layout.addWidget(self.start_capture_button)

        self.label = QLabel("اسم البصمه الجديده")
        self.main_layout.addWidget(self.label)

        self.input_field = QLineEdit()
        self.main_layout.addWidget(self.input_field)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.hide()
        self.main_layout.addWidget(self.progress_bar)

        self.main_layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))

        self.status_label = QLabel("")
        self.status_label.setFont(QFont("Arial", 12))
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.status_label)

    def start_capture(self):
        """
        Starts the camera feed.
        """
        os.makedirs(self.training_images_path, exist_ok=True)
        self.subfolder_path = self.create_subfolder(self.training_images_path)

        # Use camera index 0 (default camera)
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.status_label.setText("Error: Could not open camera.")
            return

        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)
        self.start_capture_button.show()
        self.status_label.setText("Camera started.")

    def update_frame(self):
        """
        Updates the video feed label with the current camera frame.
        """
        ret, frame = self.cap.read()
        if ret:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame_rgb.shape
            bytes_per_line = ch * w
            q_image = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
            self.video_label.setPixmap(QPixmap.fromImage(q_image))

    def start_image_capture(self):
        """
        Starts the image capture thread.
        """
        if not self.cap or not self.cap.isOpened():
            self.status_label.setText("Camera not started.")
            return

        self.progress_bar.show()
        self.progress_bar.setValue(0)
        self.status_label.setText("Capturing images...")
        self.capture_thread = ImageCaptureThread(self.subfolder_path, self.cap, self.face_cascade_path)
        self.capture_thread.progress_updated.connect(self.update_progress)
        self.capture_thread.capture_finished.connect(self.capture_complete)
        self.capture_thread.start()

    def update_progress(self, value):
        self.progress_bar.setValue(value)

    def capture_complete(self):
        self.status_label.setText(f"Image capture complete. Images saved in: {self.subfolder_path}")
        self.progress_bar.hide()
        self.timer.stop() # Stop the preview
        self.start_training_thread()

    def start_training_thread(self):
        """
        Starts the training thread.
        """
        new_name = self.input_field.text().strip()
        if not new_name:
            self.status_label.setText("Please enter a name before training.")
            return

        self.status_label.setText("Starting training...")
        # Pass the new name and ID to the training thread
        new_id = self.load_next_id()
        self.training_thread = TrainingThread(
            path_folder=self.training_images_path,
            haar_cascade_path=self.face_cascade_path,
            model_path=self.model_path,
            new_person_id=new_id,
            new_person_name=new_name
        )
        self.training_thread.progress_updated.connect(self.update_progress)
        self.training_thread.training_finished.connect(self.training_complete)
        self.training_thread.start()

    def training_complete(self):
        self.status_label.setText("تم اضافه بصمه الوجه بنجاح")
        self.start_capture_button.setEnabled(True)

    def create_subfolder(self, base_folder):
        """
        Creates a new subfolder for the captured images.
        The subfolder is named with the next available integer ID.
        """
        new_id = self.load_next_id()
        new_subfolder_path = os.path.join(base_folder, str(new_id))
        os.makedirs(new_subfolder_path, exist_ok=True)
        return new_subfolder_path

    def load_next_id(self):
        """
        Determines the next available ID for a new face.
        """
        labels_file = './data/data_FaceRecognitionSystem/labels_face.json'
        if os.path.exists(labels_file):
            with open(labels_file, "r") as file:
                try:
                    data = json.load(file)
                    if data:
                        # Find the max key and add 1
                        return int(max(data.keys(), key=int)) + 1
                except (json.JSONDecodeError, ValueError):
                    pass # If file is empty or corrupt
        return 0 # Start with 0 if no file or data exists

    def closeEvent(self, event):
        """
        Handles the window close event to stop any running threads.
        """
        if self.capture_thread and self.capture_thread.isRunning():
            self.capture_thread.stop()
            self.capture_thread.wait()
        if self.training_thread and self.training_thread.isRunning():
            self.training_thread.quit()
            self.training_thread.wait()
        if self.cap and self.cap.isOpened():
            self.cap.release()
        event.accept()

    @staticmethod
    def get_stylesheet():
        return """
        QWidget {
            background-color: #f0f0f0;
            color: #333;
        }
        QLabel {
            color: #333;
        }
        QPushButton {
            background-color: #007BFF;
            color: white;
            border: none;
            border-radius: 5px;
            padding: 10px;
        }
        QPushButton:hover {
            background-color: #0056b3;
        }
        QLineEdit {
            padding: 5px;
            border: 1px solid #ccc;
            border-radius: 3px;
        }
        QProgressBar {
            border: 1px solid #ccc;
            border-radius: 5px;
            background-color: #f0f0f0;
            text-align: center;
        }
        QProgressBar::chunk {
            background-color: #007BFF;
        }
        """
