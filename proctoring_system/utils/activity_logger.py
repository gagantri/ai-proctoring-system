"""
Activity Logger — writes activity.txt
"""
import os
import threading
from datetime import datetime


class ActivityLogger:
    def __init__(self, filepath="activity.txt"):
        self.filepath = filepath
        self._lock = threading.Lock()

    def log(self, event_type, severity="INFO", details="", student_id=None):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sid = f"[Student:{student_id}]" if student_id else ""
        line = f"[{timestamp}] [{severity}] {sid} {event_type} — {details}\n"
        with self._lock:
            with open(self.filepath, "a") as f:
                f.write(line)

    def get_recent(self, n=50):
        if not os.path.exists(self.filepath):
            return []
        with self._lock:
            with open(self.filepath, "r") as f:
                lines = f.readlines()
        return lines[-n:]

    def clear(self):
        with self._lock:
            open(self.filepath, "w").close()
