"""
Eye Gaze & Blink Detection Module
macOS Compatible — OpenCV based
"""
import cv2
import numpy as np
import time


class EyeTracker:
    def __init__(self):
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_eye.xml"
        )
        self.blink_counter = 0
        self.last_blink_time = time.time()
        self.frame_counter = 0
        self.eye_closed_frames = 0
        self.EYE_CLOSED_THRESHOLD = 3  # frames before counting as blink

    def analyze(self, frame, landmarks=None):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        result = {
            "looking_away": False,
            "blink_detected": False,
            "eyes_visible": 0,
            "gaze_direction": "CENTER"
        }
        eyes = self.eye_cascade.detectMultiScale(gray, 1.1, 10)
        result["eyes_visible"] = len(eyes)

        if len(eyes) == 0:
            self.eye_closed_frames += 1
            if self.eye_closed_frames > self.EYE_CLOSED_THRESHOLD:
                result["blink_detected"] = True
                result["looking_away"] = True
        else:
            if self.eye_closed_frames > 0:
                self.blink_counter += 1
            self.eye_closed_frames = 0

        # Gaze direction estimation from eye positions
        if len(eyes) >= 2:
            eye_centers = [(ex + ew//2, ey + eh//2) for (ex, ey, ew, eh) in eyes[:2]]
            avg_x = sum(c[0] for c in eye_centers) / 2
            if avg_x < w * 0.35:
                result["gaze_direction"] = "LEFT"
                result["looking_away"] = True
            elif avg_x > w * 0.65:
                result["gaze_direction"] = "RIGHT"
                result["looking_away"] = True
            else:
                result["gaze_direction"] = "CENTER"

        result["total_blinks"] = self.blink_counter
        return result


class MouthTracker:
    def __init__(self):
        self.mouth_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_mcs_mouth.xml"
        )
        self.open_frames = 0

    def analyze(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        # Focus on lower half of frame for mouth detection
        lower_half = gray[h//2:, :]
        mouths = self.mouth_cascade.detectMultiScale(
            lower_half, scaleFactor=1.7, minNeighbors=20, minSize=(25, 15)
        )
        result = {
            "mouth_open": False,
            "talking_detected": False,
            "mouth_count": len(mouths)
        }
        if len(mouths) > 0:
            # Analyze mouth aspect ratio
            for (mx, my, mw, mh) in mouths:
                aspect_ratio = mh / mw if mw > 0 else 0
                if aspect_ratio > 0.3:
                    self.open_frames += 1
                    if self.open_frames > 5:
                        result["mouth_open"] = True
                        result["talking_detected"] = True
                else:
                    self.open_frames = max(0, self.open_frames - 1)
        return result
