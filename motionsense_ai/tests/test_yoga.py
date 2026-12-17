"""Unit tests for Yoga Asanas pose alignment and hold timer."""

from __future__ import annotations

import pytest

from motionsense.exercises import (
    LEFT_ANKLE,
    LEFT_HIP,
    LEFT_KNEE,
    RIGHT_ANKLE,
    RIGHT_ELBOW,
    RIGHT_HIP,
    RIGHT_KNEE,
    RIGHT_SHOULDER,
    RIGHT_WRIST,
)
from motionsense.tracker import FEEDBACK_ERROR, FEEDBACK_GOOD
from motionsense.yoga import YOGA_ASANAS, YogaTracker


def test_all_12_yoga_asanas_registered():
    assert len(YOGA_ASANAS) == 12


def test_tadasana_good_alignment_accumulates_hold_time():
    tracker = YogaTracker("tadasana", target_seconds=15.0)
    good_pose = {
        RIGHT_SHOULDER: (0.5, 0.25),
        RIGHT_HIP: (0.5, 0.55),
        RIGHT_KNEE: (0.5, 0.75),
        RIGHT_ANKLE: (0.5, 0.95),
    }
    res1 = tracker.update(good_pose, dt_override=2.5)
    assert res1.aligned is True
    assert res1.feedback_level == FEEDBACK_GOOD
    assert res1.hold_seconds == pytest.approx(2.5, abs=0.1)


def test_phalakasana_hip_sag_flags_error_and_pauses_hold():
    tracker = YogaTracker("phalakasana", target_seconds=30.0)
    sagged = {
        RIGHT_SHOULDER: (0.25, 0.4),
        RIGHT_ELBOW: (0.25, 0.55),
        RIGHT_WRIST: (0.25, 0.7),
        RIGHT_HIP: (0.5, 0.65),   # Hip dropped -> angle < 155
        RIGHT_ANKLE: (0.75, 0.45),
    }
    res = tracker.update(sagged, dt_override=1.0)
    assert res.aligned is False
    assert res.feedback_level == FEEDBACK_ERROR
    assert "hip sag" in res.feedback_text.lower()
    assert res.hold_seconds == 0.0


def test_vrikshasana_and_summary():
    tracker = YogaTracker("vrikshasana", target_seconds=10.0)
    tree_pose = {
        RIGHT_SHOULDER: (0.5, 0.2),
        RIGHT_HIP: (0.52, 0.5),
        RIGHT_KNEE: (0.52, 0.72),
        RIGHT_ANKLE: (0.52, 0.95),  # Standing leg straight
        LEFT_HIP: (0.48, 0.5),
        LEFT_KNEE: (0.35, 0.62),    # Bent knee raised
        LEFT_ANKLE: (0.5, 0.68),
    }
    res = tracker.update(tree_pose, dt_override=5.0)
    assert res.aligned is True
    summary = tracker.finish()
    assert summary.held_seconds == pytest.approx(5.0, abs=0.1)
    assert summary.accuracy_pct == 100.0
