"""
AI-Based Online Exam Proctoring System
macOS Compatible — Flask Backend
"""

import os
import cv2
import json
import time
import base64
import sqlite3
import threading
import numpy as np
from datetime import datetime
from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, session, Response
)
from utils.face_detector import FaceDetector
from utils.eye_tracker import EyeTracker
from utils.head_pose import HeadPoseEstimator
from utils.audio_monitor import AudioMonitor
from utils.object_detector import ObjectDetector
from utils.activity_logger import ActivityLogger

app = Flask(__name__)
app.secret_key = os.urandom(24)

# ─── Global State ────────────────────────────────────────────────
camera = None
proctoring_active = False
alert_queue = []
session_data = {}

# ─── Database Setup ───────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect("proctoring.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'student'
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS exams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            duration INTEGER DEFAULT 60,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS violations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            exam_id INTEGER,
            violation_type TEXT,
            severity TEXT,
            timestamp TEXT,
            details TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS exam_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            exam_id INTEGER,
            start_time TEXT,
            end_time TEXT,
            status TEXT DEFAULT 'active',
            risk_score REAL DEFAULT 0.0
        )
    """)
    # Insert demo data
    try:
        c.execute("INSERT INTO users (name, email, password, role) VALUES (?,?,?,?)",
                  ("Admin User", "admin@exam.com", "admin123", "admin"))
        c.execute("INSERT INTO users (name, email, password, role) VALUES (?,?,?,?)",
                  ("John Student", "student@exam.com", "student123", "student"))
        c.execute("INSERT INTO exams (title, duration) VALUES (?,?)", ("Computer Science Final", 90))
        c.execute("INSERT INTO exams (title, duration) VALUES (?,?)", ("Mathematics Midterm", 60))
    except:
        pass
    conn.commit()
    conn.close()

# ─── Routes ───────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    conn = sqlite3.connect("proctoring.db")
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
    user = c.fetchone()
    conn.close()
    if user:
        session["user_id"] = user[0]
        session["user_name"] = user[1]
        session["role"] = user[4]
        return jsonify({"success": True, "role": user[4], "name": user[1]})
    return jsonify({"success": False, "message": "Invalid credentials"})

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("index"))
    if session.get("role") == "admin":
        return render_template("admin_dashboard.html", user=session)
    return render_template("student_dashboard.html", user=session)

@app.route("/exam/<int:exam_id>")
def exam(exam_id):
    if "user_id" not in session:
        return redirect(url_for("index"))
    conn = sqlite3.connect("proctoring.db")
    c = conn.cursor()
    c.execute("SELECT * FROM exams WHERE id=?", (exam_id,))
    exam_data = c.fetchone()
    conn.close()
    if not exam_data:
        return redirect(url_for("dashboard"))
    return render_template("exam.html", exam=exam_data, user=session)

@app.route("/proctor")
def proctor():
    if "user_id" not in session or session.get("role") != "admin":
        return redirect(url_for("index"))
    return render_template("proctor_view.html", user=session)

# ─── API Endpoints ────────────────────────────────────────────────
@app.route("/api/exams")
def get_exams():
    conn = sqlite3.connect("proctoring.db")
    c = conn.cursor()
    c.execute("SELECT * FROM exams")
    exams = [{"id": r[0], "title": r[1], "duration": r[2]} for r in c.fetchall()]
    conn.close()
    return jsonify(exams)

@app.route("/api/violations")
def get_violations():
    conn = sqlite3.connect("proctoring.db")
    c = conn.cursor()
    c.execute("""
        SELECT v.*, u.name FROM violations v
        LEFT JOIN users u ON v.student_id = u.id
        ORDER BY v.timestamp DESC LIMIT 50
    """)
    rows = c.fetchall()
    conn.close()
    violations = []
    for r in rows:
        violations.append({
            "id": r[0], "student_id": r[1], "exam_id": r[2],
            "type": r[3], "severity": r[4], "timestamp": r[5],
            "details": r[6], "student_name": r[7] or "Unknown"
        })
    return jsonify(violations)

@app.route("/api/stats")
def get_stats():
    conn = sqlite3.connect("proctoring.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users WHERE role='student'")
    students = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM violations")
    total_violations = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM violations WHERE severity='HIGH'")
    high_severity = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM exam_sessions WHERE status='active'")
    active_sessions = c.fetchone()[0]
    conn.close()
    return jsonify({
        "students": students,
        "total_violations": total_violations,
        "high_severity": high_severity,
        "active_sessions": active_sessions
    })

@app.route("/api/log_violation", methods=["POST"])
def log_violation():
    data = request.get_json()
    conn = sqlite3.connect("proctoring.db")
    c = conn.cursor()
    c.execute("""
        INSERT INTO violations (student_id, exam_id, violation_type, severity, timestamp, details)
        VALUES (?,?,?,?,?,?)
    """, (
        session.get("user_id", 1),
        data.get("exam_id", 1),
        data.get("type"),
        data.get("severity", "MEDIUM"),
        datetime.now().isoformat(),
        data.get("details", "")
    ))
    conn.commit()
    conn.close()
    # Log to activity file
    logger = ActivityLogger()
    logger.log(data.get("type"), data.get("severity"), data.get("details"))
    return jsonify({"success": True})

@app.route("/api/analyze_frame", methods=["POST"])
def analyze_frame():
    """Analyze a webcam frame for violations"""
    data = request.get_json()
    frame_b64 = data.get("frame", "")
    results = {
        "face_detected": False,
        "multiple_faces": False,
        "looking_away": False,
        "mouth_open": False,
        "phone_detected": False,
        "alerts": []
    }
    try:
        img_data = base64.b64decode(frame_b64.split(",")[1])
        nparr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        detector = FaceDetector()
        face_result = detector.detect(frame)
        results["face_detected"] = face_result["detected"]
        results["multiple_faces"] = face_result["count"] > 1
        if face_result["detected"]:
            eye_tracker = EyeTracker()
            eye_result = eye_tracker.analyze(frame, face_result.get("landmarks"))
            results["looking_away"] = eye_result.get("looking_away", False)
            head_estimator = HeadPoseEstimator()
            head_result = head_estimator.estimate(frame, face_result.get("landmarks"))
            results["head_turned"] = head_result.get("turned", False)
        obj_detector = ObjectDetector()
        obj_result = obj_detector.detect(frame)
        results["phone_detected"] = obj_result.get("phone_detected", False)
        # Build alerts
        if not results["face_detected"]:
            results["alerts"].append({"type": "NO_FACE", "severity": "HIGH", "msg": "Face not detected"})
        if results["multiple_faces"]:
            results["alerts"].append({"type": "MULTIPLE_FACES", "severity": "HIGH", "msg": "Multiple faces detected"})
        if results.get("looking_away"):
            results["alerts"].append({"type": "LOOKING_AWAY", "severity": "MEDIUM", "msg": "Student looking away"})
        if results["phone_detected"]:
            results["alerts"].append({"type": "PHONE_DETECTED", "severity": "HIGH", "msg": "Phone detected"})
    except Exception as e:
        results["error"] = str(e)
    return jsonify(results)

@app.route("/api/activity_log")
def get_activity_log():
    try:
        with open("activity.txt", "r") as f:
            lines = f.readlines()[-50:]
        return jsonify({"log": lines})
    except:
        return jsonify({"log": []})

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5001, host="0.0.0.0")
