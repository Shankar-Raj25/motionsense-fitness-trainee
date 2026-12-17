# MotionSense AI — Fitness & Yoga Trainer

**Live Mobile Web App (PWA):** https://shankar-raj25.github.io/motionsense-fitness-trainee/

MotionSense AI is a real-time AI fitness and yoga posture coach powered by MediaPipe 33-landmark pose estimation. It includes both a **Progressive Web App (Mobile / Browser)** and a **Desktop Python Application (Tkinter + OpenCV + MediaPipe)**.

## Key Features

- **8 Strength Exercises:** Bicep Curl, Push Up, Squat, Shoulder Press, Deadlift, Lunges, Lateral Raise, and Jumping Jacks with state-machine rep counting and incomplete/half-rep detection.
- **12 Yoga Asanas:** Tadasana, Vrikshasana, Trikonasana, Virabhadrasana 1 & 2, Utkatasana, Bhujangasana, Adho Mukha Svanasana, Phalakasana, Setu Bandhasana, Paschimottanasana, and Sukhasana with pose-hold timers and alignment checks.
- **EN / हिंदी Language Toggle:** Switch the full interface and voice coaching between English and Hindi.
- **360° 3D Right Posture Clone:** Side-by-side interactive mannequin demonstrating ideal form from any angle (drag to rotate, `0°–360°` slider, Auto `360°` spin, and Reset).
- **Real-Time Voice Coach:** Web Speech API on mobile (with `hi-IN` support) and offline `pyttsx3` (with Windows COM init + SAPI fallback) on desktop.
- **Live Posture Correction & History:** Color-coded feedback, correction arrows, session summaries, and persistent workout logs (`localStorage` on mobile, SQLite on desktop).
- **Installable PWA:** Includes `manifest.json`, service worker (`sw.js`), and app icons so you can install it directly to your phone's home screen.

## Repository Structure

```text
motionsense-fitness-trainee/
├── index.html          # Mobile Web App (GitHub Pages entry point)
├── manifest.json       # PWA manifest
├── sw.js               # Service worker for offline shell caching
├── icon-192.png        # App icon (192x192)
├── icon-512.png        # App icon (512x512)
└── motionsense_ai/     # Desktop Python application (Tkinter + OpenCV + MediaPipe)
    ├── main.py
    ├── requirements.txt
    ├── motionsense/
    └── tests/
```

## Quick Start — Mobile Web App (PWA)

1. Open [MotionSense AI Live](https://shankar-raj25.github.io/motionsense-fitness-trainee/) in Chrome (Android) or Safari (iOS).
2. Tap **Install App** / **Add to Home Screen** to use it like a native app.
3. Grant camera permission, toggle **EN / हिंदी**, pick an exercise or yoga asana, and use the side-by-side **360° 3D Clone** as a live reference.

## Quick Start — Desktop Python App (Windows / PowerShell)

```powershell
cd motionsense_ai
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Run tests:

```powershell
python -m pytest -v
```

> **Note:** MediaPipe `0.10.21` is pinned for compatibility with Python `3.12` and `opencv-python==4.11.0.86` / `numpy==1.26.4`.

## Tech Stack

- **Mobile / Web:** HTML5, Tailwind CSS, Three.js (r128), MediaPipe Pose JS, Web Speech API, Service Worker / PWA
- **Desktop:** Python 3.12, Tkinter, OpenCV, MediaPipe, NumPy, Pillow, `pyttsx3`, SQLite

## License

Built by [Shankar Raj](https://github.com/Shankar-Raj25).
