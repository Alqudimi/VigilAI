import cv2
import os
import numpy as np
import json
import time

class FaceRecognitionSystem:
    """
    Handles face recognition using a trained model.
    """
    def __init__(self, haar_cascade_path='haarcascade_frontalface_default.xml', model_path='./data/data_FaceRecognitionSystem/trained_model.yml'):
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + haar_cascade_path)
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.labels = {}
        self.model_path = model_path
        if self.model_path and os.path.exists(self.model_path):
            self.recognizer.read(self.model_path)
        self.load_labels()
        self.last_unknown_saved_time = 0
        self.unknown_face_cooldown = 10 # seconds

    def train_model(self):
        """
        Trains the face recognition model with images from the specified directory.
        """
        faces, ids = self._prepare_training_data('./data/training_images')
        if not faces:
            print("No faces found to train.")
            return
        self.recognizer.train(faces, np.array(ids))
        self.recognizer.save(self.model_path)
        print(f"Model trained and saved at {self.model_path}")

    def recognize_face(self, frame):
        """
        Recognizes faces in a given frame.

        Args:
            frame: The video frame to process.

        Returns:
            A list of tuples, where each tuple contains the bounding box and the name of the recognized person.
        """
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray_frame, scaleFactor=1.32, minNeighbors=5)

        results = []
        for (x, y, w, h) in faces:
            roi_gray = gray_frame[y:y+h, x:x+w]
            label, confidence = self.recognizer.predict(roi_gray)

            if confidence < 50:
                name = self.labels.get(label, "Unknown")
                results.append(((x, y, w, h), name))
            else:
                name = "Unknown"
                results.append(((x, y, w, h), name))
                # Save the unknown face if cooldown has passed
                current_time = time.time()
                if current_time - self.last_unknown_saved_time > self.unknown_face_cooldown:
                    self.save_unknown_face(frame[y:y+h, x:x+w])
                    self.last_unknown_saved_time = current_time
        return results

    def save_unknown_face(self, face_image):
        """Saves an image of an unknown face to a directory."""
        save_dir = './data/unknown_faces'
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        timestamp = int(time.time())
        filename = os.path.join(save_dir, f'unknown_{timestamp}.jpg')
        cv2.imwrite(filename, face_image)
        print(f"Saved unknown face to {filename}")

    def draw_results(self, frame, results):
        """
        Draws the recognition results on the frame.

        Args:
            frame: The video frame to draw on.
            results: The recognition results from the recognize_face method.

        Returns:
            The frame with the results drawn on it.
        """
        for (x, y, w, h), name in results:
            color = (255, 0, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(frame, name, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        return frame

    def load_labels(self):
        """
        Loads face labels from the JSON file.
        """
        labels_file = './data/data_FaceRecognitionSystem/labels_face.json'
        if os.path.exists(labels_file):
            with open(labels_file, "r") as file:
                try:
                    # Load labels from JSON
                    loaded_labels = json.load(file)
                    # Convert keys from string (JSON) to int (recognizer)
                    self.labels = {int(k): v for k, v in loaded_labels.items()}
                except (json.JSONDecodeError, ValueError):
                    print("Could not parse labels file.")
                    self.labels = {}
        else:
            self.labels = {}
