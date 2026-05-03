"""
Face Detection Module — macOS Compatible
Uses OpenCV Haar Cascades (no dlib dependency issues on mac)
with optional dlib upgrade path
"""
import cv2
import numpy as np


class FaceDetector:
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_eye.xml"
        )

    def detect(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80)
        )
        result = {
            "detected": len(faces) > 0,
            "count": len(faces),
            "faces": [],
            "landmarks": None
        }
        for (x, y, w, h) in faces:
            face_roi = gray[y:y+h, x:x+w]
            eyes = self.eye_cascade.detectMultiScale(face_roi)
            result["faces"].append({
                "bbox": [int(x), int(y), int(w), int(h)],
                "eyes_detected": len(eyes),
                "eye_coords": eyes.tolist() if len(eyes) > 0 else []
            })
        return result

    def draw_annotations(self, frame, detection_result):
        annotated = frame.copy()
        for face in detection_result.get("faces", []):
            x, y, w, h = face["bbox"]
            color = (0, 255, 120) if face["eyes_detected"] >= 2 else (0, 80, 255)
            cv2.rectangle(annotated, (x, y), (x+w, y+h), color, 2)
            label = f"Face ({face['eyes_detected']} eyes)"
            cv2.putText(annotated, label, (x, y-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        return annotated
