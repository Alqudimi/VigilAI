from PyQt6.QtCore import QThread, pyqtSignal
import cv2
import numpy as np
import os
from ..core.face_training import Training_Face_Model

class TrainingThread(QThread):
    """
    A QThread that handles the face recognition training process in the background.
    """
    progress_updated = pyqtSignal(int)
    training_finished = pyqtSignal()

    def __init__(self, path_folder, haar_cascade_path, model_path, new_person_id, new_person_name, parent=None):
        super().__init__(parent)
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + haar_cascade_path)
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.path_folder = path_folder
        self.model_path = model_path
        self.face_trainer = Training_Face_Model(haar_cascade_path, model_path, path_folder)
        # Store the new person's details
        self.new_person_id = new_person_id
        self.new_person_name = new_person_name

    def run(self):
        """
        Starts the training thread.
        """
        # First, update the JSON file with the new person's name and ID
        self.face_trainer.update_single_label(self.new_person_id, self.new_person_name)

        # Use the centralized method in face_trainer
        faces, ids = self.face_trainer._prepare_training_data()

        if not faces or not ids:
            print("Training data is insufficient.")
            self.training_finished.emit()
            return

        self.recognizer.train(faces, np.array(ids))
        self.recognizer.save(self.model_path)

        # Clean up the temporary folders
        self.face_trainer.delete_temp_folders()

        self.training_finished.emit()
