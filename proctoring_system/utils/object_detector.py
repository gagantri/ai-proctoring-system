"""
Object Detection Module
macOS Compatible — OpenCV HOG + lightweight heuristics
Falls back gracefully if YOLO weights are unavailable
"""
import cv2
import numpy as np


class ObjectDetector:
    def __init__(self):
        self.hog = cv2.HOGDescriptor()
        self.hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        self._init_phone_detector()

    def _init_phone_detector(self):
        """Initialize a simple rectangle/shape based phone detector"""
        self.phone_detection_enabled = True

    def detect_people(self, frame):
        """Detect number of people in frame"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, (320, 240))
        try:
            bodies, _ = self.hog.detectMultiScale(
                gray, winStride=(8, 8), padding=(4, 4), scale=1.05
            )
            return len(bodies)
        except:
            return 0

    def detect_phone(self, frame):
        """
        Simple phone heuristic:
        Detect dark rectangular objects with phone-like aspect ratio
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        phone_candidates = 0
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < 1000 or area > 50000:
                continue
            x, y, w, h = cv2.boundingRect(cnt)
            aspect = h / w if w > 0 else 0
            # Phone-like: tall rectangle (aspect ratio 1.5–2.5)
            if 1.5 < aspect < 2.8 and w > 30:
                phone_candidates += 1

        return phone_candidates >= 2  # require multiple matching contours

    def detect(self, frame):
        result = {
            "phone_detected": False,
            "extra_person": False,
            "person_count": 0,
            "objects": []
        }
        try:
            result["phone_detected"] = self.detect_phone(frame)
            person_count = self.detect_people(frame)
            result["person_count"] = person_count
            result["extra_person"] = person_count > 1
        except Exception as e:
            result["error"] = str(e)
        return result
