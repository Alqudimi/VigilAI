import cv2
import os

class ObjectDetection:
    """
    Handles object detection using a pre-trained model.
    """
    def __init__(self, max_cameras=1, target_classes=None):
        self.classnames = []
        self.classfile = './model/coco.names'
        if os.path.exists(self.classfile):
            with open(self.classfile, 'r') as f:
                self.classnames = f.read().rstrip('\n').split('\n')

        self.target_classes = target_classes if target_classes else self.classnames
        self.config = './model/ssd_mobilenet_v3_large_coco_2020_01_14.pbtxt'
        self.weights = './model/frozen_inference_graph.pb'

        self.net = cv2.dnn_DetectionModel(self.weights, self.config)
        self.net.setInputSize(224, 224)
        self.net.setInputScale(1.0 / 127.5)
        self.net.setInputMean((127.5, 127.5, 127.5))
        self.net.setInputSwapRB(True)

        self.max_cameras = max_cameras
        self.video_sources = [cv2.VideoCapture(i) for i in range(self.max_cameras)]
        self.main_window = None

    def detect_objects(self, img, zone=None):
        """
        Detects objects in a given image frame.

        Args:
            img: The image frame to process.
            zone (QRect): A zone to check for object presence.

        Returns:
            A tuple containing:
            - The image with detections drawn on it.
            - A dictionary of total label counts.
            - A list of labels for objects detected *inside* the zone.
        """
        classIds, confs, bbox = self.net.detect(img, confThreshold=0.5)
        label_counts = {label: 0 for label in self.target_classes}
        zone_detections = []

        if len(classIds) != 0:
            for classId, confidence, box in zip(classIds.flatten(), confs.flatten(), bbox):
                label = ''
                try:
                    label = self.classnames[classId - 1]
                    if label not in self.target_classes:
                        continue
                except IndexError:
                    print(f"Warning: classId {classId} is out of range for the class names list.")
                    continue
                except Exception as e:
                    print(f"An error occurred during detection: {e}")

                color = (0, 255, 0)  # Default green

                # Check if the object is in the zone
                if zone:
                    center_x = box[0] + box[2] // 2
                    center_y = box[1] + box[3] // 2
                    if zone.contains(int(center_x), int(center_y)):
                        color = (0, 0, 255)  # Red for objects inside the zone
                        zone_detections.append(label)

                cv2.rectangle(img, box, color=color, thickness=2)
                cv2.putText(img, label, (box[0] + 10, box[1] + 30), cv2.FONT_HERSHEY_SIMPLEX, 1, color, thickness=2)

                if label in label_counts:
                    label_counts[label] += 1

        return img, label_counts, zone_detections
