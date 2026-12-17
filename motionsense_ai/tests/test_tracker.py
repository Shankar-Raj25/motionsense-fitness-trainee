"""Unit tests for geometry, rep counting state machine, form checking, and calibration."""

from __future__ import annotations

import math

import pytest

from motionsense.exercises import (
    LEFT_ELBOW,
    LEFT_SHOULDER,
    LEFT_WRIST,
    RIGHT_ANKLE,
    RIGHT_ELBOW,
    RIGHT_HIP,
    RIGHT_KNEE,
    RIGHT_SHOULDER,
    RIGHT_WRIST,
)
from motionsense.geometry import calculate_angle
from motionsense.tracker import FEEDBACK_ERROR, FEEDBACK_GOOD, ExerciseTracker


def _point_at_angle(origin, length, degrees):
    rad = math.radians(degrees)
    return (origin[0] + length * math.cos(rad), origin[1] + length * math.sin(rad))


def test_calculate_angle_right_angle():
    assert calculate_angle((0.0, 1.0), (0.0, 0.0), (1.0, 0.0)) == pytest.approx(90.0, abs=0.1)


def test_calculate_angle_straight_line():
    assert calculate_angle((0.0, 0.0), (1.0, 0.0), (2.0, 0.0)) == pytest.approx(180.0, abs=0.1)


def test_bicep_curl_full_cycle_good_form():
    tracker = ExerciseTracker("bicep_curl", target_reps=10, weight_kg=5.0)

    # Extended position (~170 deg)
    lm_down = {
        LEFT_SHOULDER: (0.5, 0.3),
        LEFT_ELBOW: (0.5, 0.5),
        LEFT_WRIST: (0.52, 0.7),
    }
    res1 = tracker.update(lm_down)
    assert res1.stage == "START"
    assert res1.reps == 0

    # Curled position (~25 deg)
    lm_up = {
        LEFT_SHOULDER: (0.5, 0.3),
        LEFT_ELBOW: (0.5, 0.5),
        LEFT_WRIST: (0.48, 0.33),
    }
    res2 = tracker.update(lm_up)
    assert res2.stage == "MID"
    assert res2.reps == 0

    # Return to extended -> Rep +1
    res3 = tracker.update(lm_down)
    assert res3.stage == "START"
    assert res3.reps == 1
    assert res3.correct_reps == 1
    assert res3.incorrect_reps == 0
    assert res3.feedback_level == FEEDBACK_GOOD


def test_bicep_curl_arm_swing_marks_incorrect_rep():
    tracker = ExerciseTracker("bicep_curl", target_reps=5, weight_kg=5.0)

    # Elbow drifts sideways (> 0.12 from shoulder x=0.5)
    lm_swing = {
        LEFT_SHOULDER: (0.5, 0.3),
        LEFT_ELBOW: (0.7, 0.5),
        LEFT_WRIST: (0.68, 0.32),
    }
    res_mid = tracker.update(lm_swing)
    assert res_mid.feedback_level == FEEDBACK_ERROR
    assert "Arm Swing" in res_mid.feedback_text

    # Return cleanly
    lm_end = {
        LEFT_SHOULDER: (0.5, 0.3),
        LEFT_ELBOW: (0.5, 0.5),
        LEFT_WRIST: (0.5, 0.7),
    }
    res_end = tracker.update(lm_end)
    assert res_end.reps == 1
    assert res_end.incorrect_reps == 1
    assert res_end.correct_reps == 0


def test_push_up_hip_sag_and_rep_count():
    tracker = ExerciseTracker("push_up", target_reps=10, weight_kg=0.0)

    # Straight arms, straight body
    lm_start = {
        RIGHT_SHOULDER: (0.3, 0.4),
        RIGHT_ELBOW: (0.3, 0.55),
        RIGHT_WRIST: (0.3, 0.7),
        RIGHT_HIP: (0.5, 0.4),
        RIGHT_ANKLE: (0.7, 0.4),
    }
    tracker.update(lm_start)

    # Lowered arms (~80 deg) with good straight body
    lm_low = {
        RIGHT_SHOULDER: (0.3, 0.6),
        RIGHT_ELBOW: (0.4, 0.65),
        RIGHT_WRIST: (0.3, 0.7),
        RIGHT_HIP: (0.5, 0.6),
        RIGHT_ANKLE: (0.7, 0.6),
    }
    assert tracker.update(lm_low).stage == "MID"

    res = tracker.update(lm_start)
    assert res.reps == 1
    assert res.correct_reps == 1


def test_squat_and_shoulder_press_configs():
    squat = ExerciseTracker("squat", target_reps=5, weight_kg=10.0)
    # Standing (175 deg)
    squat.update({
        RIGHT_HIP: (0.5, 0.5),
        RIGHT_KNEE: (0.5, 0.7),
        RIGHT_ANKLE: (0.51, 0.9),
        RIGHT_SHOULDER: (0.5, 0.3),
    })
    # Squat depth (~70 deg)
    squat.update({
        RIGHT_HIP: (0.4, 0.7),
        RIGHT_KNEE: (0.55, 0.7),
        RIGHT_ANKLE: (0.5, 0.9),
        RIGHT_SHOULDER: (0.42, 0.5),
    })
    # Return standing
    res = squat.update({
        RIGHT_HIP: (0.5, 0.5),
        RIGHT_KNEE: (0.5, 0.7),
        RIGHT_ANKLE: (0.51, 0.9),
        RIGHT_SHOULDER: (0.5, 0.3),
    })
    assert res.reps == 1

    summary = squat.finish()
    assert summary.total_reps == 1
    assert summary.calories_burned > 0
    assert "Quadriceps" in summary.muscles_worked


def test_two_step_calibration_updates_thresholds():
    tracker = ExerciseTracker("bicep_curl", target_reps=10, weight_kg=5.0)
    msg1 = tracker.calibrate_step(155.0)
    assert "Start position captured" in msg1
    msg2 = tracker.calibrate_step(50.0)
    assert "Calibrated!" in msg2
    assert tracker.start_threshold == pytest.approx(150.0, abs=0.1)
    assert tracker.mid_threshold == pytest.approx(55.0, abs=0.1)
