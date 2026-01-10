import os
import cv2
import numpy as np
import shutil
import json

class Training_Face_Model:
    """
    Manages the training process for the face recognition model.
    """
    def __init__(self, haar_cascade_path='haarcascade_frontalface_default.xml',
                 model_path='./data/data_FaceRecognitionSystem/trained_model.yml',
                 path_folder='./data/training_images'):
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + haar_cascade_path)
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.DATA_FACE_FILE = './data/data_FaceRecognitionSystem/labels_face.json'
        self.path_folder = path_folder
        self.model_path = model_path
        if self.model_path and os.path.exists(self.model_path):
            self.recognizer.read(self.model_path)

    def update_single_label(self, person_id, person_name):
        """
        Adds or updates a single person's name and ID in the labels JSON file.
        """
        labels = {}
        if os.path.exists(self.DATA_FACE_FILE):
            with open(self.DATA_FACE_FILE, "r") as file:
                try:
                    labels = json.load(file)
                except json.JSONDecodeError:
                    pass # File is empty or corrupt

        # Add or update the new entry (keys are strings in JSON)
        labels[str(person_id)] = person_name

        with open(self.DATA_FACE_FILE, "w") as file:
            json.dump(labels, file, indent=4)

    def _prepare_training_data(self):
        """
        Prepares training data by reading images from subdirectories.
        """
        faces = []
        ids = []
        for path, subdirnames, filenames in os.walk(self.path_folder):
            for filename in filenames:
                if filename.startswith("."):
                    continue
                img_path = os.path.join(path, filename)
                try:
                    id_ = int(os.path.basename(path))
                except ValueError:
                    continue # Skip directories with non-integer names

                img = cv2.imread(img_path)
                if img is None:
                    print(f"Image {img_path} not loaded properly")
                    continue

                gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                # Use detectMultiScale to find faces
                face_rects = self.face_cascade.detectMultiScale(gray_img, scaleFactor=1.32, minNeighbors=5)

                # We assume one face per training image
                if len(face_rects) != 1:
                    continue

                (x, y, w, h) = face_rects[0]
                roi_gray = gray_img[y:y+h, x:x+w]
                faces.append(roi_gray)
                ids.append(id_)
        return faces, ids

    def delete_temp_folders(self):
        """
        Deletes the temporary subfolders created during image capture after training is complete.
        """
        subfolders = [f for f in os.listdir(self.path_folder) if os.path.isdir(os.path.join(self.path_folder, f))]

        for subfolder in subfolders:
            subfolder_path = os.path.join(self.path_folder, subfolder)
            try:
                # To be safe, check if it's a directory before deleting
                if os.path.isdir(subfolder_path):
                    shutil.rmtree(subfolder_path)
                    print(f"تم حذف المجلد: {subfolder_path}")
            except OSError as e:
                print(f"Error deleting folder {subfolder_path}: {e}")
