"""
Head Pose Estimation Module
macOS Compatible — OpenCV + solvePnP
"""
import cv2
import numpy as np


class HeadPoseEstimator:
    def __init__(self):
        # 3D model points (generic face model)
        self.model_points = np.array([
            (0.0, 0.0, 0.0),          # Nose tip
            (0.0, -330.0, -65.0),     # Chin
            (-225.0, 170.0, -135.0),  # Left eye corner
            (225.0, 170.0, -135.0),   # Right eye corner
            (-150.0, -150.0, -125.0), # Left mouth corner
            (150.0, -150.0, -125.0)   # Right mouth corner
        ], dtype=np.float64)

        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

    def estimate(self, frame, landmarks=None):
        h, w = frame.shape[:2]
        focal_length = w
        center = (w / 2, h / 2)
        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1]
        ], dtype=np.float64)
        dist_coeffs = np.zeros((4, 1))

        result = {
            "turned": False,
            "pitch": 0.0,
            "yaw": 0.0,
            "roll": 0.0,
            "direction": "FORWARD"
        }

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(80, 80))

        if len(faces) == 0:
            return result

        # Use the largest face
        x, y, fw, fh = max(faces, key=lambda f: f[2] * f[3])

        # Approximate 2D image points from face bbox
        image_points = np.array([
            (x + fw//2, y + fh//2 - fh//8),    # Nose tip approx
            (x + fw//2, y + fh - 10),            # Chin
            (x + 10, y + fh//3),                 # Left eye
            (x + fw - 10, y + fh//3),            # Right eye
            (x + fw//4, y + int(fh * 0.75)),     # Left mouth
            (x + int(fw*0.75), y + int(fh*0.75)) # Right mouth
        ], dtype=np.float64)

        try:
            success, rotation_vec, translation_vec = cv2.solvePnP(
                self.model_points, image_points, camera_matrix, dist_coeffs,
                flags=cv2.SOLVEPNP_ITERATIVE
            )
            if success:
                rotation_mat, _ = cv2.Rodrigues(rotation_vec)
                pose_mat = cv2.hconcat([rotation_mat, translation_vec])
                _, _, _, _, _, _, angles = cv2.decomposeProjectionMatrix(pose_mat)
                pitch = float(angles[0])
                yaw = float(angles[1])
                roll = float(angles[2])
                result["pitch"] = round(pitch, 2)
                result["yaw"] = round(yaw, 2)
                result["roll"] = round(roll, 2)

                # Determine direction
                if abs(yaw) > 20:
                    result["turned"] = True
                    result["direction"] = "LEFT" if yaw < 0 else "RIGHT"
                elif pitch < -15:
                    result["turned"] = True
                    result["direction"] = "DOWN"
                elif pitch > 15:
                    result["turned"] = True
                    result["direction"] = "UP"
                else:
                    result["direction"] = "FORWARD"
        except Exception:
            pass

        return result
