from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton, QScrollArea, QGridLayout, QListWidget,
                               QStackedWidget, QMessageBox, QDialog, QComboBox)
from PySide6.QtCore import Qt, QTimer
import pyttsx3
import time
import pandas as pd
import os
from collections import Counter

from ..core.object_detection import ObjectDetection
from ..core.face_recognition import FaceRecognitionSystem
from ..threads.voice_listener_thread import VoiceListenerBot
from ..utils.email_notifier import EmailNotifier
from ..utils.camera_database import get_all_cameras
from .camera_view import CameraView
from .control_panel import Control_Panel
from .excel_widget import Excel_Widget
from .management_dialog import Management_Dialog
from .email_config_dialog import EmailConfigDialog
from .camera_management_dialog import CameraManagementDialog
from ..utils.message_dialogs import MessagesDialog

class MainWindow(QMainWindow, MessagesDialog):
    """
    The main window of the application, integrating all components.
    """
    def __init__(self, typeAccont):
        super().__init__()
        self.setWindowTitle("Object Detection with Multiple Cameras")
        self.type_accont = typeAccont

        # Initialize core components
        self.detector = ObjectDetection()
        self.detector.main_window = self
        self.face_recognizer = FaceRecognitionSystem()
        self.email_notifier = EmailNotifier()
        self.engine = pyttsx3.init()

        # UI state
        self.drawing_mode = False
        self.camera_views = []
        self.camera_info = {}
        self.alert_label = []
        self.report_data = []
        self.temp_detected = []
        self.last_save_time = time.time()
        self.last_email_time = {} # Cooldown for email alerts

        self.init_ui()

        # Timer for saving reports
        self.save_timer = QTimer(self)
        self.save_timer.timeout.connect(self.save_report)
        self.save_timer.start(30000) # Save every 30 seconds

        # Voice listener thread
        vosk_model_path = './model/vosk-model-ar-0.22-linto-1.1.0/vosk-model-ar-0.22-linto-1.1.0'
        if os.path.exists(vosk_model_path):
            self.recognition_thread = VoiceListenerBot(vosk_model_path)
            self.recognition_thread.text_detected.connect(self.fun_bot)
            self.recognition_thread.start()
        else:
            print("Vosk model not found, voice commands will be disabled.")

    def init_ui(self):
        """Initializes the main user interface."""
        main_widget = QWidget()
        parent_layout = QVBoxLayout()
        main_layout = QHBoxLayout()

        # Header
        header_layout = self.create_header()
        parent_layout.addLayout(header_layout)

        # Control Panel
        self.control = Control_Panel(self.detector, self)
        self.control.start_button.clicked.connect(self.start_cameras)
        self.control.stop_button.clicked.connect(self.stop_cameras)
        self.control.add_zone_button.clicked.connect(self.toggle_drawing_mode)
        self.control.alert_settings_button.clicked.connect(self.open_alert_settings)
        self.control.email_settings_button.clicked.connect(self.open_email_config)
        self.control.set_alert_button.clicked.connect(self.open_alert_dialog)
        self.control.manage_cameras_button.clicked.connect(self.open_camera_management)
        self.control.target_classes_list.itemSelectionChanged.connect(self.up_data_class_name)

        # Main Display (stacked widget for different views)
        self.main_display = QStackedWidget()
        self.main_display.addWidget(self.control)
        self.Excel_gui = Excel_Widget(self)
        self.main_display.addWidget(self.Excel_gui)

        # Camera Views
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        scroll_content = QWidget()
        self.scroll_layout = QGridLayout(scroll_content)
        self.scroll_area.setWidget(scroll_content)

        # Camera List
        self.camera_list_widget = QListWidget(self)
        self.camera_list_widget.setFixedWidth(200)

        main_layout.addWidget(self.main_display)
        main_layout.addWidget(self.scroll_area)
        main_layout.addWidget(self.camera_list_widget)

        parent_layout.addLayout(main_layout)
        main_widget.setLayout(parent_layout)
        self.setCentralWidget(main_widget)
        self.apply_stylesheet(main_widget)

    def create_header(self):
        """Creates the header section of the UI."""
        header_layout = QHBoxLayout()
        header_label = QLabel("Object Detection System", self)
        header_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #fff;")

        main_button = QPushButton('Main Page')
        main_button.clicked.connect(lambda: self.display_page(0))

        excel_button = QPushButton('Reports')
        excel_button.clicked.connect(lambda: self.display_page(1))

        admin_button = QPushButton('Admin')
        admin_button.clicked.connect(self.open_window_admin)

        header_layout.addWidget(header_label)
        header_layout.addStretch()
        header_layout.addWidget(main_button)
        header_layout.addWidget(excel_button)
        header_layout.addWidget(admin_button)
        return header_layout

    def apply_stylesheet(self, widget):
        """Applies a stylesheet to the main widget."""
        widget.setStyleSheet("""
            QWidget { background-color: #2c2f38; color: #fff; }
            QPushButton { background-color: #444; border-radius: 5px; padding: 8px; }
            QLabel { color: #fff; font-size: 16px; }
            QListWidget { border: 1px solid #444; }
        """)

    def display_page(self, index):
        self.main_display.setCurrentIndex(index)

    def start_cameras(self):
        """Starts camera feeds based on the database configuration."""
        self.stop_cameras()
        cameras = get_all_cameras()

        target_classes = [item.text() for item in self.control.target_classes_list.selectedItems()]
        self.detector.target_classes = target_classes

        self.face_recognizer.load_labels()

        for i, cam in enumerate(cameras):
            cam_id, cam_name, cam_type, cam_source = cam

            # The source needs to be an integer for local webcams
            source = int(cam_source) if cam_type == 'local' else cam_source

            camera_view = CameraView(source, cam_name, i, self.detector, self.face_recognizer, self)
            self.camera_views.append(camera_view)
            self.scroll_layout.addWidget(camera_view, i // 2, i % 2)
            camera_view.start_camera()
            self.camera_list_widget.addItem(cam_name)
            self.camera_info[cam_name] = {'count': 0, 'types': {}}

    def stop_cameras(self):
        """Stops all active camera feeds."""
        for view in self.camera_views:
            view.stop_camera()
            self.scroll_layout.removeWidget(view)
            view.deleteLater()
        self.camera_views.clear()
        self.camera_list_widget.clear()

    def toggle_drawing_mode(self):
        self.drawing_mode = not self.drawing_mode
        for view in self.camera_views:
            view.set_drawing_enabled(self.drawing_mode)

        if self.drawing_mode:
            self.control.add_zone_button.setText("Finish Drawing")
            QMessageBox.information(self, "Drawing Mode",
                                    "Drawing mode enabled. Click and drag on any camera feed to define a zone.")
        else:
            self.control.add_zone_button.setText("Add Zone")

    def up_data_class_name(self):
        """Updates the target classes for detection."""
        self.detector.target_classes = [item.text() for item in self.control.target_classes_list.selectedItems()]

    def gui_update(self, camera_index, detected_count, label_counts, zone_detections):
        """Updates the GUI with detection information from a camera."""
        # This needs to be more robust, fetching the actual name from a list of camera objects
        try:
            camera_name = self.camera_views[camera_index].camera_name_label.text()
        except IndexError:
            camera_name = f"Camera {camera_index + 1}" # Fallback

        self.camera_info[camera_name] = {"count": detected_count, "types": label_counts}

        # Handle general alerts and saving
        all_detected_shapes = [label for label, count in label_counts.items() if count > 0 for _ in range(count)]
        if all_detected_shapes:
            self.temp_detected.append((camera_name, all_detected_shapes))
            for label in all_detected_shapes:
                if label in self.alert_label:
                    # To avoid duplicate alerts, we only trigger voice/popup for non-zone alerts here
                    if label not in zone_detections:
                        self.speak_alert(f"Alert: {label} detected at {camera_name}")
                        QMessageBox.warning(self, "Alert!", f"Alert!\nCamera: {camera_name}\nShape: {label}")

        # Handle specific zone-based email alerts
        if zone_detections:
            view = self.camera_views[camera_index]
            for label in zone_detections:
                # Check if this specific object type is set for alerts
                if label in self.alert_label:
                    self.speak_alert(f"Alert: {label} detected in a zone at {camera_name}")
                    QMessageBox.warning(self, "Zone Alert!", f"Alert!\nCamera: {camera_name}\nShape: {label} in zone")
                    self.trigger_email_alert(camera_index, label, view)

        self.update_camera_list()

    def update_camera_list(self):
        """Updates the list of cameras with current detection stats."""
        self.camera_list_widget.clear()
        for camera, info in self.camera_info.items():
            details = "\n".join([f" - {label}: {count}" for label, count in info["types"].items() if count > 0])
            self.camera_list_widget.addItem(f"{camera}\nDetected: {info['count']}\n{details}")

    def trigger_email_alert(self, camera_index, detected_object, view):
        """Sends an email alert if cooldown has passed."""
        cooldown_period = 60 # Seconds
        current_time = time.time()
        last_sent = self.last_email_time.get(camera_index, 0)

        if current_time - last_sent > cooldown_period:
            if not self.email_notifier.is_configured():
                print("Email alert triggered, but notifier is not configured.")
                return

            # Capture a frame for the email
            success, frame = view.cap.read()
            if success:
                _, img_encoded = cv2.imencode('.jpg', frame)
                image_data = img_encoded.tobytes()

                camera_name = f"Camera {camera_index + 1}"
                subject = f"Security Alert: {detected_object} Detected"
                body = f"A '{detected_object}' was detected by {camera_name} in a restricted zone."

                self.email_notifier.send_alert_email(subject, body, image_data)
                self.last_email_time[camera_index] = current_time

    def open_window_admin(self):
        """Opens the admin management dialog."""
        if self.type_accont == 'Administrator': # Assuming this is the admin type
            dialog = Management_Dialog(self)
            dialog.exec()
        else:
            self.Window_Warning('Access denied. Administrator privileges required.')

    def open_camera_management(self):
        """Opens the camera management dialog."""
        dialog = CameraManagementDialog(self)
        dialog.exec()
        # Automatically restart cameras to apply changes
        self.start_cameras()

    def open_email_config(self):
        """Opens the email configuration dialog."""
        dialog = EmailConfigDialog(self)
        dialog.exec()

    def open_alert_settings(self):
        """Opens the alert settings dialog."""
        dialog = self.control.open_alert_settings()

    def open_alert_dialog(self):
        """Opens a dialog to set a specific alert shape."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Set Alert Shape")
        layout = QVBoxLayout(dialog)
        combo_box = QComboBox(dialog)
        combo_box.addItems(self.detector.classnames)
        select_button = QPushButton("Set Alert", dialog)
        select_button.clicked.connect(lambda: self.set_alert_label(combo_box.currentText(), dialog))
        layout.addWidget(QLabel("Select a shape for alerts:", dialog))
        layout.addWidget(combo_box)
        layout.addWidget(select_button)
        dialog.exec()

    def set_alert_label(self, label, dialog):
        """Sets the shape for which to trigger alerts."""
        if label not in self.alert_label:
            self.alert_label.append(label)
        QMessageBox.information(self, "Alert Set", f"Alert set for shape: {label}")
        dialog.close()

    def speak_alert(self, message):
        """Uses text-to-speech to voice an alert."""
        self.engine.say(message)
        self.engine.runAndWait()

    def save_report(self):
        """Saves the detection report to a CSV file."""
        if not self.temp_detected:
            return

        report_data = []
        for camera_name, shapes in self.temp_detected:
            shape_counts = Counter(shapes)
            for shape, count in shape_counts.items():
                report_data.append({
                    "Time": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "Camera": camera_name,
                    "Shape": shape,
                    "Count": count
                })

        if report_data:
            df = pd.DataFrame(report_data)
            file_path = "detection_report.csv"
            df.to_csv(file_path, mode='a', header=not os.path.exists(file_path), index=False)
            print(f"Report saved at {time.ctime()}")
            self.temp_detected.clear()

    def fun_bot(self, text):
        """Handles voice commands."""
        print(f"Received command: {text}")
        # Command processing logic here...

    def closeEvent(self, event):
        """Handles the main window close event."""
        self.stop_cameras()
        if hasattr(self, 'recognition_thread'):
            self.recognition_thread.stop()
        self.save_report()
        event.accept()
