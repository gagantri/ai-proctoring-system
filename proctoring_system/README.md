# 🎓 ProctorAI — AI-Based Online Exam Proctoring System

> **University Project** · macOS Compatible · Flask + OpenCV + AI

A next-level online exam proctoring system with real-time AI monitoring, stunning UI, and comprehensive activity logging.

---

## 🚀 Quick Start (macOS)

```bash
# 1. Navigate to project folder
cd proctoring_system

# 2. Run setup script
chmod +x run_mac.sh
./run_mac.sh
```

Or manually:
```bash
python3 -m venv venv
source venv/bin/activate
pip install flask opencv-python numpy sounddevice
python3 app.py
```

Open **http://localhost:5000** in your browser.

---

## 🔑 Demo Credentials

| Role    | Email                | Password   |
|---------|----------------------|------------|
| Admin   | admin@exam.com       | admin123   |
| Student | student@exam.com     | student123 |

---

## ✨ Features

### 🛡 AI Detection Modules
| Module | Technology | Status |
|--------|-----------|--------|
| **Face Detection** | OpenCV Haar Cascades | ✅ Active |
| **Eye Gaze Tracking** | OpenCV + HOG | ✅ Active |
| **Blink Detection** | Frame analysis | ✅ Active |
| **Head Pose Estimation** | solvePnP (6DOF) | ✅ Active |
| **Mouth/Talking Detection** | Cascade classifier | ✅ Active |
| **Object Detection** | Contour analysis | ✅ Active |
| **Audio Monitoring** | sounddevice | ✅ Active |
| **Tab Switch Detection** | Browser API | ✅ Active |
| **Multiple Face Detection** | OpenCV | ✅ Active |

### 📊 Admin Console
- Live violation feed with real-time updates
- Risk score dashboard
- `activity.txt` live log viewer
- Student session monitoring
- Severity classification (HIGH / MEDIUM / LOW)

### 🎯 Student Exam Interface
- Webcam live feed with corner-bracket overlay
- Real-time detection status panel
- In-exam violation log
- Timer with color-coded urgency
- Tab switch warning overlay
- Smart alert toast system
- Score calculation on submit

### 🔔 Alert System
- Non-blocking toast notifications (top-right)
- Severity-coded: 🚨 HIGH · ⚠️ MEDIUM · ℹ️ LOW
- Auto-dismiss after 5 seconds
- Click to dismiss early
- Max 4 visible at once (FIFO)

---

## 🗂 Project Structure

```
proctoring_system/
├── app.py                  # Flask application & routes
├── requirements.txt        # Python dependencies
├── run_mac.sh              # macOS setup & run script
├── proctoring.db           # SQLite database (auto-created)
├── activity.txt            # Violation log file (auto-created)
│
├── utils/
│   ├── face_detector.py    # Face & eye detection
│   ├── eye_tracker.py      # Gaze & blink analysis
│   ├── head_pose.py        # 3D head pose estimation
│   ├── audio_monitor.py    # Microphone monitoring
│   ├── object_detector.py  # Phone/object detection
│   └── activity_logger.py  # activity.txt writer
│
└── templates/
    ├── login.html           # Cyber-styled login page
    ├── student_dashboard.html  # Exam selection
    ├── exam.html            # Live proctored exam
    └── admin_dashboard.html # Admin control center
```

---

## 🗄 Database Schema

```sql
users         (id, name, email, password, role)
exams         (id, title, duration, created_at)
violations    (id, student_id, exam_id, type, severity, timestamp, details)
exam_sessions (id, student_id, exam_id, start_time, end_time, status, risk_score)
```

---

## 📝 activity.txt Format

```
[2024-01-15 14:32:05] [HIGH] [Student:2] NO_FACE — Face not detected
[2024-01-15 14:32:08] [MEDIUM] [Student:2] LOOKING_AWAY — Student looking away
[2024-01-15 14:32:45] [HIGH] [Student:2] TAB_SWITCH — Tab switch #1
```

---

## ⚙️ macOS Permissions

When running for the first time, macOS will request:
- **Camera** — Required for face/eye/object detection
- **Microphone** — Required for audio monitoring

Grant these in **System Settings → Privacy & Security**.

---

## 🧪 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3, Flask |
| Computer Vision | OpenCV 4.x |
| Face Detection | Haar Cascades |
| Head Pose | solvePnP (6DOF) |
| Audio | sounddevice |
| Database | SQLite |
| Frontend | HTML5, CSS3, Vanilla JS |
| Fonts | Space Mono, Syne |

---

## 📬 Contact

For queries or feedback, connect on [LinkedIn](https://www.linkedin.com/in/krishnakumaragrawal/)
