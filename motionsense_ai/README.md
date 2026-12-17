# MotionSense AI — AI-Powered Fitness & Yoga Trainer

Real-time repetition counting, Yoga Asana pose-hold tracking, and form alignment analysis using **Python 3.12**, **MediaPipe Pose (33 body landmarks)**, **OpenCV**, **NumPy**, and **Tkinter**.

## Features

- **4 Strength Exercises (Rep Counting & Form Analysis)**:
  - **Bicep Curl** (Left Elbow Angle — detects *Arm Swing*)
  - **Push Up** (Right Elbow Angle — detects *Hip Sag*)
  - **Squat** (Right Knee Angle — detects *Forward Lean*)
  - **Shoulder Press** (Right Elbow Angle — detects *Core Leaning*)
- **12 Yoga Asanas (Pose Hold Timer & Alignment Cues)**:
  - *Standing*: **Tadasana** (Mountain), **Trikonasana** (Triangle), **Virabhadrasana I & II** (Warrior I & II), **Utkatasana** (Chair)
  - *Balancing*: **Vrikshasana** (Tree)
  - *Floor*: **Bhujangasana** (Cobra), **Adho Mukha Svanasana** (Downward Dog), **Phalakasana** (Plank), **Setu Bandhasana** (Bridge)
  - *Seated*: **Paschimottanasana** (Seated Forward Bend), **Sukhasana / Padmasana** (Easy / Lotus)
- **3-Color Real-Time Form Feedback**: Green (*Good form / Aligned*), Amber (*Partial range / Move into frame*), Red (*Form or alignment error*).
- **2-Step Interactive Calibration**: Press `S` at the start position and `S` at the end position to personalize angle thresholds for strength exercises.
- **6-Screen Desktop GUI**: Splash → Select Exercise / Yoga Asana → Video Source (Webcam or `.mp4`/`.mov`/`.avi`) → Set Target (Reps/Weight or Hold Seconds) → Live CV Tracker → Session Summary.

## Setup & Run (Windows PowerShell / VS Code)

```powershell
# 1. Create a Python 3.12 virtual environment
py -3.12 -m venv .venv

# 2. Install pinned compatible dependencies
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 3. Run unit tests
.\.venv\Scripts\python.exe -m pytest -v

# 4. Launch the desktop app
.\.venv\Scripts\python.exe main.py
```

## Project Structure

```text
motionsense_ai/
├── main.py
├── requirements.txt
├── README.md
├── motionsense/
│   ├── __init__.py
│   ├── exercises.py      # Strength exercise configs, landmarks, thresholds, calorie factors
│   ├── yoga.py           # 12 Yoga Asanas configs & real-time hold/alignment tracker
│   ├── geometry.py       # NumPy arctan2 angle & posture tilt calculations
│   ├── tracker.py        # State machine rep counter, form checker, calibration, summary
│   ├── pose_detector.py  # MediaPipe 33-point Pose wrapper & OpenCV overlay
│   └── ui/
│       ├── __init__.py
│       ├── theme.py      # Dark navy & emerald UI theme
│       └── app.py        # 6-screen Tkinter GUI (Strength + Yoga modes)
└── tests/
    ├── test_tracker.py   # Pytest suite for strength rep-counting logic
    └── test_yoga.py      # Pytest suite for Yoga Asana pose alignment & hold timer
```
