from PyQt6.QtCore import QThread, pyqtSignal
import cv2
import os
from ..core.face_training import Training_Face_Model

class ImageCaptureThread(QThread):
    """
    A QThread for capturing images from a camera feed to be used for face recognition training.
    """
    progress_updated = pyqtSignal(int)
    capture_finished = pyqtSignal()

    def __init__(self, subfolder_path, cap, face_cascade_path, parent=None):
        super().__init__(parent)
        self.subfolder_path = subfolder_path
        self.cap = cap
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + face_cascade_path)
        self.running = True
        self.images_to_capture = 100

    def detect_face(self, image):
        """
        Detects faces in a given image.
        """
        gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return self.face_cascade.detectMultiScale(gray_image, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

    def crop_faces(self, image, faces):
        """
        Crops the detected faces from an image.
        """
        return [image[y:y+h, x:x+w] for (x, y, w, h) in faces]

    def run(self):
        """
        Starts the image capture process.
        """
        captured_count = 0
        while captured_count < self.images_to_capture and self.running:
            ret, frame = self.cap.read()
            if ret:
                faces = self.detect_face(frame)
                if len(faces) > 0:
                    # Save the first detected face
                    (x, y, w, h) = faces[0]
                    face_img = frame[y:y+h, x:x+w]

                    # Save the captured face image
                    output_path = os.path.join(self.subfolder_path, f'image_{captured_count}.jpg')
                    cv2.imwrite(output_path, face_img)

                    captured_count += 1
                    progress = int((captured_count / self.images_to_capture) * 100)
                    self.progress_updated.emit(progress)

            # A short sleep to avoid overwhelming the CPU
            self.msleep(100)

        self.stop()
        self.capture_finished.emit()

    def stop(self):
        """
        Stops the image capture thread.
        """
        self.running = False
        if self.cap.isOpened():
            self.cap.release()
