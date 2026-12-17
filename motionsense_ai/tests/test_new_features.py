"""Unit tests for new exercises, SQLite workout history, and voice coach."""

from __future__ import annotations

from motionsense.exercises import (
    EXERCISES,
    RIGHT_ANKLE,
    RIGHT_ELBOW,
    RIGHT_HIP,
    RIGHT_KNEE,
    RIGHT_SHOULDER,
)
from motionsense.history import HistoryStore
from motionsense.tracker import ExerciseTracker
from motionsense.voice_coach import VoiceCoach


def test_eight_strength_exercises_registered():
    assert len(EXERCISES) == 8
    for name in ("deadlift", "lunges", "lateral_raise", "jumping_jacks"):
        assert name in EXERCISES


def test_inverted_lateral_raise_rep_counting():
    tracker = ExerciseTracker("lateral_raise", target_reps=10, weight_kg=5.0)
    arms_down = {
        RIGHT_HIP: (0.5, 0.6),
        RIGHT_SHOULDER: (0.5, 0.3),
        RIGHT_ELBOW: (0.53, 0.5),   # ~6 deg
    }
    arms_up = {
        RIGHT_HIP: (0.5, 0.6),
        RIGHT_SHOULDER: (0.5, 0.3),
        RIGHT_ELBOW: (0.8, 0.3),    # ~90 deg
    }
    assert tracker.update(arms_down).stage == "START"
    assert tracker.update(arms_up).stage == "MID"
    res = tracker.update(arms_down)
    assert res.reps == 1
    assert res.correct_reps == 1


def test_deadlift_rep_counting():
    tracker = ExerciseTracker("deadlift", target_reps=5, weight_kg=20.0)
    standing = {
        RIGHT_SHOULDER: (0.5, 0.2),
        RIGHT_HIP: (0.5, 0.5),
        RIGHT_KNEE: (0.5, 0.75),
    }
    hinged = {
        RIGHT_SHOULDER: (0.7, 0.48),
        RIGHT_HIP: (0.5, 0.5),
        RIGHT_KNEE: (0.52, 0.75),
    }
    tracker.update(standing)
    assert tracker.update(hinged).stage == "MID"
    assert tracker.update(standing).reps == 1


def test_history_store_save_and_query(tmp_path):
    store = HistoryStore(db_path=tmp_path / "test_history.db")
    store.save_session(
        mode="Strength",
        activity_name="Bicep Curl",
        result_text="10 reps (9 good)",
        accuracy_pct=90.0,
        calories_burned=6.5,
        duration_seconds=42.0,
        errors_summary="Arm Swing (1x)",
    )
    rows = store.list_sessions()
    assert len(rows) == 1
    assert rows[0].activity_name == "Bicep Curl"
    totals = store.get_totals()
    assert totals["total_sessions"] == 1
    assert totals["total_calories"] == 6.5


def test_voice_coach_safe_init_and_close():
    vc = VoiceCoach(enabled=False)
    vc.speak("Test cue")
    vc.close()
