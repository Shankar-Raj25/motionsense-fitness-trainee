"""Bilingual UI localization (English / Hindi) for MotionSense AI desktop app."""

from __future__ import annotations

from typing import Dict

SUPPORTED_LANGUAGES = ("en", "hi")

UI_TEXT: Dict[str, Dict[str, str]] = {
    "en": {
        "badge": "AI-POWERED FITNESS & YOGA TRAINER",
        "subtitle": "Track Reps  •  Hold Asanas  •  AI Voice Coach  •  360° Posture Clone",
        "start_btn": "Start Exercise / Yoga",
        "history_btn": "Workout History",
        "tagline": '"Train Smart, Eat Right, Stay Fit!"',
        "lang_toggle": "हिंदी",
        "select_title": "Select Workout or Yoga Asana",
        "select_sub": "Choose rep-based strength training or real-time Yoga pose alignment",
        "tab_exercise": "Strength Exercises",
        "tab_yoga": "Yoga Asanas",
        "back": "← Back",
        "finish_session": "Finish Session",
        "voice_on": "Voice: ON",
        "voice_off": "Voice: OFF",
        "calibrate": "Calibrate (S)",
        "posture_coach": "Posture Coach",
        "ideal_checklist": "IDEAL POSTURE CHECKLIST",
        "live_fix_ex": "LIVE FIX TO COMPLETE REP",
        "live_fix_yoga": "LIVE ALIGNMENT FIX",
        "mistakes_session": "MISTAKES THIS SESSION",
        "none_yet": "None yet ✓",
        "aligning": "ALIGNING...",
        "aligned": "ALIGNED",
        "adjust": "ADJUST",
        "stage_start": "STAGE: START",
        "up": "↑ UP",
        "down": "↓ DOWN",
        "clone_title": "360° Right Posture Clone",
        "clone_drag": "Drag to rotate • 0°–360°",
        "auto_on": "Auto 360°: ON",
        "auto_off": "Auto 360°: OFF",
        "reset": "Reset",
        "reps_prefix": "REPS",
        "hold_prefix": "HOLD",
        "banner_start_ex": "Press 'S' at start & end positions to calibrate, or begin your reps",
        "voice_starting": "Starting {name}",
        "voice_rep": "Rep {n}",
        "voice_yoga_done": "Target hold completed! Great job.",
        "voice_session_done": "Workout session completed!",
    },
    "hi": {
        "badge": "एआई फिटनेस और योग ट्रेनर",
        "subtitle": "रेप गिनती  •  आसन होल्ड  •  एआई वॉइस कोच  •  360° पोस्चर क्लोन",
        "start_btn": "एक्सरसाइज / योग शुरू करें",
        "history_btn": "वर्कआउट इतिहास",
        "tagline": '"स्मार्ट ट्रेनिंग, सही आहार, स्वस्थ जीवन!"',
        "lang_toggle": "EN",
        "select_title": "एक्सरसाइज या योगासन चुनें",
        "select_sub": "स्ट्रेंथ ट्रेनिंग या रियल-टाइम योग पोस्चर अलाइनमेंट चुनें",
        "tab_exercise": "स्ट्रेंथ एक्सरसाइज",
        "tab_yoga": "योगासन",
        "back": "← वापस",
        "finish_session": "सेशन समाप्त करें",
        "voice_on": "वॉइस: चालू",
        "voice_off": "वॉइस: बंद",
        "calibrate": "कैलिब्रेट (S)",
        "posture_coach": "पोस्चर कोच",
        "ideal_checklist": "सही पोस्चर चेकलिस्ट",
        "live_fix_ex": "सही रेप के लिए लाइव सुझाव",
        "live_fix_yoga": "लाइव अलाइनमेंट सुझाव",
        "mistakes_session": "इस सेशन की गलतियाँ",
        "none_yet": "अभी कोई नहीं ✓",
        "aligning": "अलाइन हो रहा है...",
        "aligned": "सही पोस्चर",
        "adjust": "सुधारें",
        "stage_start": "स्टेज: शुरुआत",
        "up": "↑ ऊपर",
        "down": "↓ नीचे",
        "clone_title": "360° सही पोस्चर क्लोन",
        "clone_drag": "घुमाने के लिए ड्रैग करें • 0°–360°",
        "auto_on": "ऑटो 360°: चालू",
        "auto_off": "ऑटो 360°: बंद",
        "reset": "रीसेट",
        "reps_prefix": "रेप्स",
        "hold_prefix": "होल्ड",
        "banner_start_ex": "कैलिब्रेट करने के लिए शुरुआत व अंत में 'S' दबाएँ, या सीधे शुरू करें",
        "voice_starting": "{name} शुरू कर रहे हैं",
        "voice_rep": "रेप {n}",
        "voice_yoga_done": "लक्ष्य समय पूरा हुआ! बहुत बढ़िया।",
        "voice_session_done": "वर्कआउट सेशन पूरा हुआ!",
    },
}

EXERCISE_NAMES_HI: Dict[str, str] = {
    "bicep_curl": "बाइसेप कर्ल",
    "push_up": "पुश अप",
    "squat": "स्क्वैट",
    "shoulder_press": "शोल्डर प्रेस",
    "deadlift": "डेडलिफ्ट",
    "lunges": "लंजेस",
    "lateral_raise": "लेटरल रेज",
    "jumping_jacks": "जंपिंग जैक्स",
}

YOGA_NAMES_HI: Dict[str, str] = {
    "tadasana": "ताड़ासन",
    "vrikshasana": "वृक्षासन",
    "trikonasana": "त्रिकोणासन",
    "virabhadrasana_1": "वीरभद्रासन 1",
    "virabhadrasana_2": "वीरभद्रासन 2",
    "utkatasana": "उत्कटासन",
    "bhujangasana": "भुजंगासन",
    "adho_mukha_svanasana": "अधो मुख श्वानासन",
    "phalakasana": "फलकासन",
    "setu_bandhasana": "सेतु बंधासन",
    "paschimottanasana": "पश्चिमोत्तानासन",
    "sukhasana": "सुखासन",
}


def tr(lang: str, key: str, **kwargs: object) -> str:
    """Translate a UI key for the given language code ('en' or 'hi')."""
    table = UI_TEXT.get(lang, UI_TEXT["en"])
    text = table.get(key, UI_TEXT["en"].get(key, key))
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text


def localized_activity_name(lang: str, mode: str, key: str, fallback: str) -> str:
    """Return localized exercise or yoga asana name."""
    if lang == "hi":
        if mode == "yoga":
            return YOGA_NAMES_HI.get(key, fallback)
        return EXERCISE_NAMES_HI.get(key, fallback)
    return fallback
