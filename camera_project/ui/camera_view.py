from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtGui import QImage, QPixmap, QPainter, QPen
from PySide6.QtCore import QTimer, Qt, QPoint, QRect
import cv2

class CameraView(QWidget):
    """
    A QWidget that displays a camera feed and performs object and face detection.
    It now includes functionality for drawing a geofencing zone.
    """
    def __init__(self, camera_source, camera_name, camera_index, detector, face_recognizer, parent=None):
        super().__init__(parent)
        self.detector = detector
        self.camera_source = camera_source
        self.camera_index = camera_index
        self.cap = cv2.VideoCapture(camera_source)
        self.face_recognizer = face_recognizer

        self.image_label = QLabel(self)
        self.image_label.setScaledContents(True)

        self.camera_name_label = QLabel(camera_name, self)

        self.layout = QVBoxLayout(self)
        self.layout.addWidget(self.camera_name_label)
        self.layout.addWidget(self.image_label)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_frame)

        self.setMinimumSize(320, 240)

        self.detected_count = {label: 0 for label in self.detector.target_classes}

        # Geofencing attributes
        self.drawing = False
        self.drawing_enabled = False
        self.start_point = QPoint()
        self.end_point = QPoint()
        self.zone = None

    def start_camera(self):
        """
        Starts the camera feed.
        """
        if not self.cap.isOpened():
            print(f"Error: Camera {self.camera_index} couldn't be opened.")
            return
        self.timer.start(30)

    def stop_camera(self):
        """
        Stops the camera feed.
        """
        self.timer.stop()
        if self.cap.isOpened():
            self.cap.release()

    def update_frame(self):
        """
        Updates the camera view with a new frame, including detection results.
        """
        success, frame = self.cap.read()
        if success:
            # Object detection
            # Scale zone to frame coordinates
            scaled_zone = None
            if self.zone and not self.image_label.pixmap().isNull():
                label_size = self.image_label.size()
                frame_size = frame.shape[1], frame.shape[0] # width, height

                if label_size.width() > 0 and label_size.height() > 0:
                    scale_x = frame_size[0] / label_size.width()
                    scale_y = frame_size[1] / label_size.height()

                    zone_x = int(self.zone.x() * scale_x)
                    zone_y = int(self.zone.y() * scale_y)
                    zone_w = int(self.zone.width() * scale_x)
                    zone_h = int(self.zone.height() * scale_y)
                    scaled_zone = QRect(zone_x, zone_y, zone_w, zone_h)


            frame, label_counts, zone_detections = self.detector.detect_objects(frame, scaled_zone)

            # Face recognition
            results = self.face_recognizer.recognize_face(frame)
            if results:
                frame = self.face_recognizer.draw_results(frame, results)

            # Convert to displayable format
            # Draw the zone if it exists
            if self.zone:
                # Get the geometry of the image_label relative to the CameraView widget
                label_geom = self.image_label.geometry()
                # Get the size of the pixmap
                pixmap_size = self.image_label.pixmap().size()

                # Calculate the scaling factor
                scale_x = pixmap_size.width() / label_geom.width()
                scale_y = pixmap_size.height() / label_geom.height()

                # Scale the zone coordinates
                zone_x = int((self.zone.x() - label_geom.x()) * scale_x)
                zone_y = int((self.zone.y() - label_geom.y()) * scale_y)
                zone_w = int(self.zone.width() * scale_x)
                zone_h = int(self.zone.height() * scale_y)

                # The drawing is now handled by paintEvent, so we remove the cv2 drawing
                # cv2.rectangle(frame, (zone_x, zone_y), (zone_x + zone_w, zone_y + zone_h), (0, 0, 255), 2)


            # Convert to displayable format
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame_rgb.shape
            bytes_per_line = ch * w
            q_img = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
            self.image_label.setPixmap(QPixmap.fromImage(q_img))

            # Update the main window with detection info
            detected_count = sum(label_counts.values())
            if self.detector.main_window:
                self.detector.main_window.gui_update(self.camera_index, detected_count, label_counts, zone_detections)

    def set_drawing_enabled(self, enabled):
        """Enable or disable zone drawing mode."""
        self.drawing_enabled = enabled
        if enabled:
            self.setCursor(Qt.CursorShape.CrossCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def mousePressEvent(self, event):
        """Handles the start of drawing a rectangle."""
        if self.drawing_enabled and event.button() == Qt.MouseButton.LeftButton:
            self.drawing = True
            self.start_point = event.pos()
            self.end_point = event.pos()
            self.update()

    def mouseMoveEvent(self, event):
        """Handles the drawing of the rectangle as the mouse moves."""
        if self.drawing_enabled and self.drawing:
            self.end_point = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        """Handles the end of drawing a rectangle, creating the zone."""
        if self.drawing_enabled and event.button() == Qt.MouseButton.LeftButton:
            self.drawing = False
            # Normalize the rectangle to ensure start_point is top-left
            self.zone = QRect(self.start_point, self.end_point).normalized()
            self.update()
            print(f"Zone defined for Camera {self.camera_index + 1}: {self.zone}")


    def paintEvent(self, event):
        """Draws the rectangle on the widget."""
        super().paintEvent(event)
        if self.drawing or self.zone:
            painter = QPainter(self)
            pen = QPen(Qt.GlobalColor.red, 2, Qt.PenStyle.SolidLine)
            painter.setPen(pen)
            rect = QRect(self.start_point, self.end_point).normalized() if self.drawing else self.zone
            painter.drawRect(rect)


    def closeEvent(self, event):
        """
        Handles the widget close event.
        """
        self.stop_camera()
        super().closeEvent(event)
