# MotionSense AI (Desktop Python App)

Real-time desktop fitness and yoga trainer built with **Python 3.12, Tkinter, OpenCV, MediaPipe, NumPy, Pillow, pyttsx3, and SQLite**.

## Features

- **8 Strength Exercises:** Bicep Curl, Push Up, Squat, Shoulder Press, Deadlift, Lunges, Lateral Raise, Jumping Jacks
- **12 Yoga Asanas:** Full hold-timer and alignment tracking
- **EN / हिंदी Language Toggle:** Switch UI labels, activity names, and voice prompts between English and Hindi (`motionsense/i18n.py`)
- **360° 3D Right Posture Clone:** Pure-NumPy + Tkinter interactive skeleton demonstrating ideal posture with drag-to-rotate, `0°–360°` slider, Auto `360°`, and Reset (`motionsense/posture_clone.py`)
- **Offline AI Voice Coach:** `pyttsx3` with Windows COM initialization, Hindi voice auto-selection when installed, and PowerShell SAPI fallback (`motionsense/voice_coach.py`)
- **Workout History:** Persistent SQLite log viewable from the History screen (`motionsense/history.py`)
- **2-Step Calibration (`S` key)** and live posture correction arrows

## Setup (Windows / PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

## Run Tests

```powershell
python -m pytest -v
```

## Dependencies

- `mediapipe==0.10.21`
- `opencv-python==4.11.0.86`
- `numpy==1.26.4`
- `pillow>=10.0.0`
- `pyttsx3>=2.90`
- `pytest>=8.0.0`
