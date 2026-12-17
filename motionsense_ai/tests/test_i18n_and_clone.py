"""Tests for EN/Hindi i18n helper and 360-degree 3D posture clone geometry."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from motionsense.exercises import EXERCISES
from motionsense.i18n import EXERCISE_NAMES_HI, YOGA_NAMES_HI, localized_activity_name, tr
from motionsense.posture_clone import BONES, _pose_for_activity
from motionsense.yoga import YOGA_ASANAS


def test_i18n_translations_cover_both_languages():
    assert tr("en", "start_btn") == "Start Exercise / Yoga"
    assert tr("hi", "start_btn") != tr("en", "start_btn")
    assert tr("hi", "voice_rep", n=3) == "रेप 3"


def test_all_exercises_and_yoga_have_hindi_names():
    for key in EXERCISES:
        assert key in EXERCISE_NAMES_HI
        assert localized_activity_name("hi", "exercise", key, key) == EXERCISE_NAMES_HI[key]
    for key in YOGA_ASANAS:
        assert key in YOGA_NAMES_HI
        assert localized_activity_name("hi", "yoga", key, key) == YOGA_NAMES_HI[key]


def test_3d_clone_poses_cover_all_activities():
    required_joints = {a for a, _, _ in BONES} | {b for _, b, _ in BONES}
    for key in EXERCISES:
        for phase in (0.0, 0.25, 0.5, 0.75):
            pose = _pose_for_activity("exercise", key, phase)
            assert required_joints.issubset(pose.keys())
    for key in YOGA_ASANAS:
        pose = _pose_for_activity("yoga", key, 0.25)
        assert required_joints.issubset(pose.keys())
