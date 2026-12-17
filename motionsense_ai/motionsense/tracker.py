"""State-machine rep counter, 3-color form analysis, incomplete-rep detection, calibration, and summary."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

from motionsense.exercises import (
    EXERCISES,
    LEFT_ELBOW,
    LEFT_SHOULDER,
    RIGHT_ANKLE,
    RIGHT_HIP,
    RIGHT_SHOULDER,
    ExerciseConfig,
)
from motionsense.geometry import calculate_angle, horizontal_drift, vertical_tilt_angle


FEEDBACK_GOOD = "good"        # Green
FEEDBACK_WARNING = "warning"  # Amber/Yellow
FEEDBACK_ERROR = "error"      # Red


@dataclass
class CalibrationState:
    """Two-step interactive calibration state (press 'S' at start and end positions)."""

    step: int = 0
    captured_start: Optional[float] = None
    captured_mid: Optional[float] = None

    def capture(self, current_angle: float) -> Tuple[int, str]:
        if self.step == 0 or self.step == 2:
            self.captured_start = round(current_angle, 1)
            self.captured_mid = None
            self.step = 1
            return (
                1,
                f"Start position captured ({self.captured_start:.0f}°). Move to end position & press 'S'.",
            )
        self.captured_mid = round(current_angle, 1)
        self.step = 2
        return (
            2,
            f"Calibrated! Start: {self.captured_start:.0f}° | End: {self.captured_mid:.0f}°",
        )


@dataclass
class FrameAnalysis:
    """Result of analyzing a single frame of pose landmarks."""

    angle: float
    stage: str              # "START" | "MID"
    reps: int
    target_reps: int
    correct_reps: int
    incorrect_reps: int
    feedback_text: str
    feedback_level: str     # "good" | "warning" | "error"
    progress_ratio: float
    suggestion_text: str
    correction_direction: str = "none"  # "up" | "down" | "inward" | "none"
    form_errors: List[str] = field(default_factory=list)
    error_counts: Dict[str, int] = field(default_factory=dict)


@dataclass
class SessionSummary:
    """Aggregated workout metrics displayed on Screen 6."""

    exercise_name: str
    total_reps: int
    correct_reps: int
    incorrect_reps: int
    accuracy_pct: float
    calories_burned: float
    duration_seconds: float
    muscles_worked: str
    form_errors: Dict[str, int]


class ExerciseTracker:
    """Full-cycle state machine for rep counting, form checking, and incomplete-rep coaching."""

    def __init__(
        self,
        exercise_key: str,
        target_reps: int = 10,
        weight_kg: float = 5.0,
    ) -> None:
        if exercise_key not in EXERCISES:
            raise ValueError(f"Unsupported exercise: {exercise_key}")
        self.config: ExerciseConfig = EXERCISES[exercise_key]
        self.target_reps = max(1, int(target_reps))
        self.weight_kg = max(0.0, float(weight_kg))

        self.start_threshold: float = self.config.start_threshold
        self.mid_threshold: float = self.config.mid_threshold
        self.calibration = CalibrationState()

        self.stage: str = "START"
        self.reps: int = 0
        self.correct_reps: int = 0
        self.incorrect_reps: int = 0

        self._entered_effort: bool = False
        self._cycle_errors: List[str] = []
        self.form_error_counts: Dict[str, int] = {}

        self._started_at: float = time.monotonic()
        self._ended_at: Optional[float] = None
        self._last_feedback: Tuple[str, str] = ("Ready — begin your first rep", FEEDBACK_GOOD)
        self._last_suggestion: str = self.config.posture_tips[0]
        self._last_direction: str = "none"

    def calibrate_step(self, current_angle: float) -> str:
        """Capture start or end angle when the user presses 'S'."""
        step, msg = self.calibration.capture(current_angle)
        if step == 2 and self.calibration.captured_start is not None and self.calibration.captured_mid is not None:
            if self.config.inverted:
                low = min(self.calibration.captured_start, self.calibration.captured_mid)
                high = max(self.calibration.captured_start, self.calibration.captured_mid)
                if high - low >= 20.0:
                    self.start_threshold = low + 5.0
                    self.mid_threshold = high - 5.0
                else:
                    msg = "Angle range too small (<20°). Using previous thresholds."
            else:
                high = max(self.calibration.captured_start, self.calibration.captured_mid)
                low = min(self.calibration.captured_start, self.calibration.captured_mid)
                if high - low >= 20.0:
                    self.start_threshold = max(low + 15.0, high - 5.0)
                    self.mid_threshold = min(high - 15.0, low + 5.0)
                else:
                    msg = "Angle range too small (<20°). Using previous thresholds."
        self._last_feedback = (msg, FEEDBACK_GOOD)
        return msg

    def _record_error(self, error_label: str) -> None:
        if error_label not in self._cycle_errors:
            self._cycle_errors.append(error_label)

    def _fix_for(self, error_label: str) -> str:
        return self.config.mistake_fixes.get(error_label, self.config.posture_tips[0])

    def _check_posture_errors(self, landmarks: Dict[int, Sequence[float]]) -> List[str]:
        errors: List[str] = []
        key = self.config.key

        if key == "bicep_curl":
            if LEFT_SHOULDER in landmarks and LEFT_ELBOW in landmarks:
                if horizontal_drift(landmarks[LEFT_SHOULDER], landmarks[LEFT_ELBOW]) > 0.12:
                    errors.append("Arm Swing — elbow drifts sideways")
        elif key == "push_up":
            if RIGHT_SHOULDER in landmarks and RIGHT_HIP in landmarks and RIGHT_ANKLE in landmarks:
                hip_angle = calculate_angle(
                    landmarks[RIGHT_SHOULDER], landmarks[RIGHT_HIP], landmarks[RIGHT_ANKLE]
                )
                if hip_angle < 155.0:
                    errors.append("Hip Sag — back not straight")
        elif key in ("squat", "deadlift"):
            if RIGHT_SHOULDER in landmarks and RIGHT_HIP in landmarks:
                limit = 35.0 if key == "squat" else 55.0
                if vertical_tilt_angle(landmarks[RIGHT_SHOULDER], landmarks[RIGHT_HIP]) > limit:
                    errors.append("Forward Lean — chest drops")
        elif key == "lunges":
            if RIGHT_SHOULDER in landmarks and RIGHT_HIP in landmarks:
                if vertical_tilt_angle(landmarks[RIGHT_SHOULDER], landmarks[RIGHT_HIP]) > 25.0:
                    errors.append("Torso Lean — keep chest upright")
        elif key in ("shoulder_press", "lateral_raise"):
            if RIGHT_SHOULDER in landmarks and RIGHT_HIP in landmarks:
                if vertical_tilt_angle(landmarks[RIGHT_SHOULDER], landmarks[RIGHT_HIP]) > 18.0:
                    errors.append("Leaning — core not stable")

        return errors

    def _incomplete_mid_error_label(self) -> str:
        mapping = {
            "bicep_curl": "Incomplete Curl",
            "push_up": "Incomplete Depth",
            "squat": "Incomplete Squat Depth",
            "shoulder_press": "Incomplete Depth",
            "deadlift": "Incomplete Hinge Depth",
            "lunges": "Incomplete Lunge Depth",
            "lateral_raise": "Incomplete Raise",
            "jumping_jacks": "Incomplete Raise",
        }
        return mapping.get(self.config.key, "Incomplete Depth")

    def _incomplete_return_error_label(self) -> str:
        mapping = {
            "bicep_curl": "Incomplete Extension",
            "push_up": "Incomplete Extension",
            "squat": "Incomplete Standing Return",
            "shoulder_press": "Incomplete Lockout",
            "deadlift": "Incomplete Lockout",
            "lunges": "Incomplete Standing Return",
            "lateral_raise": "Incomplete Lowering",
            "jumping_jacks": "Incomplete Lowering",
        }
        return mapping.get(self.config.key, "Incomplete Extension")

    def _direction_for_mid(self) -> str:
        if self.config.key in ("squat", "push_up", "deadlift", "lunges"):
            return "down"
        return "up"

    def _direction_for_return(self) -> str:
        if self.config.key in ("lateral_raise", "jumping_jacks", "bicep_curl"):
            return "down"
        return "up"

    def _direction_for_error(self, err: str) -> str:
        low = err.lower()
        if "sag" in low or "lean" in low or "curl" in low or "raise" in low or "lockout" in low or "standing" in low:
            return "up"
        if "depth" in low or "lowering" in low or "extension" in low:
            return "down"
        if "swing" in low:
            return "inward"
        return "none"

    def update(self, landmarks: Dict[int, Sequence[float]]) -> FrameAnalysis:
        """Process one frame of landmarks, update state machine, and return analysis."""
        a_idx, b_idx, c_idx = self.config.landmarks
        if a_idx not in landmarks or b_idx not in landmarks or c_idx not in landmarks:
            return FrameAnalysis(
                angle=0.0,
                stage=self.stage,
                reps=self.reps,
                target_reps=self.target_reps,
                correct_reps=self.correct_reps,
                incorrect_reps=self.incorrect_reps,
                feedback_text="Move fully into camera frame",
                feedback_level=FEEDBACK_WARNING,
                progress_ratio=min(1.0, self.reps / self.target_reps),
                suggestion_text="Step back so your full body / joints are visible.",
                correction_direction="none",
                form_errors=[],
                error_counts=dict(self.form_error_counts),
            )

        angle = calculate_angle(landmarks[a_idx], landmarks[b_idx], landmarks[c_idx])
        live_errors = self._check_posture_errors(landmarks)
        for err in live_errors:
            self._record_error(err)

        inv = self.config.inverted

        def reached_mid(a: float) -> bool:
            return a >= self.mid_threshold if inv else a <= self.mid_threshold

        def reached_start(a: float) -> bool:
            return a <= self.start_threshold if inv else a >= self.start_threshold

        def in_effort_zone(a: float) -> bool:
            return a > self.start_threshold + 15.0 if inv else a < self.start_threshold - 25.0

        def returned_early(a: float) -> bool:
            return a <= self.start_threshold + 5.0 if inv else a >= self.start_threshold - 5.0

        def returning_stall(a: float) -> bool:
            return a < self.mid_threshold - 20.0 if inv else a > self.mid_threshold + 25.0

        if self.stage == "START":
            if reached_mid(angle):
                self.stage = "MID"
                self._entered_effort = False
                ret_err = self._incomplete_return_error_label()
                self._last_feedback = ("Good range! Now return to start", FEEDBACK_GOOD)
                self._last_suggestion = self._fix_for(ret_err)
                self._last_direction = self._direction_for_return()
            elif in_effort_zone(angle):
                self._entered_effort = True
                mid_err = self._incomplete_mid_error_label()
                if not live_errors:
                    self._last_feedback = (
                        f"Keep going — reach {int(self.mid_threshold)}° ({int(angle)}° now)",
                        FEEDBACK_WARNING,
                    )
                    self._last_suggestion = self._fix_for(mid_err)
                    self._last_direction = self._direction_for_mid()
            elif self._entered_effort and returned_early(angle):
                mid_err = self._incomplete_mid_error_label()
                self.form_error_counts[mid_err] = self.form_error_counts.get(mid_err, 0) + 1
                self._last_feedback = (f"Rep not counted: {mid_err}", FEEDBACK_ERROR)
                self._last_suggestion = self._fix_for(mid_err)
                self._last_direction = self._direction_for_mid()
                self._entered_effort = False
                self._cycle_errors = []

        elif self.stage == "MID":
            if reached_start(angle):
                self.reps += 1
                if self._cycle_errors:
                    self.incorrect_reps += 1
                    for err in self._cycle_errors:
                        self.form_error_counts[err] = self.form_error_counts.get(err, 0) + 1
                    first_err = self._cycle_errors[0]
                    self._last_feedback = (f"Fix form: {first_err}", FEEDBACK_ERROR)
                    self._last_suggestion = self._fix_for(first_err)
                    self._last_direction = self._direction_for_error(first_err)
                else:
                    self.correct_reps += 1
                    self._last_feedback = ("Good form! Full range", FEEDBACK_GOOD)
                    self._last_suggestion = "Great rep! Maintain the same controlled tempo."
                    self._last_direction = "none"

                self.stage = "START"
                self._entered_effort = False
                self._cycle_errors = []
            elif returning_stall(angle) and not live_errors:
                ret_err = self._incomplete_return_error_label()
                self._last_feedback = (
                    f"Return fully to {int(self.start_threshold)}° ({int(angle)}° now)",
                    FEEDBACK_WARNING,
                )
                self._last_suggestion = self._fix_for(ret_err)
                self._last_direction = self._direction_for_return()

        if live_errors:
            feedback_text = live_errors[0]
            feedback_level = FEEDBACK_ERROR
            suggestion_text = self._fix_for(live_errors[0])
            correction_direction = self._direction_for_error(live_errors[0])
        else:
            feedback_text, feedback_level = self._last_feedback
            suggestion_text = self._last_suggestion
            correction_direction = self._last_direction

        return FrameAnalysis(
            angle=angle,
            stage=self.stage,
            reps=self.reps,
            target_reps=self.target_reps,
            correct_reps=self.correct_reps,
            incorrect_reps=self.incorrect_reps,
            feedback_text=feedback_text,
            feedback_level=feedback_level,
            progress_ratio=min(1.0, self.reps / self.target_reps),
            suggestion_text=suggestion_text,
            correction_direction=correction_direction,
            form_errors=list(live_errors),
            error_counts=dict(self.form_error_counts),
        )

    def finish(self) -> SessionSummary:
        if self._ended_at is None:
            self._ended_at = time.monotonic()
        duration = max(1.0, self._ended_at - self._started_at)
        accuracy = (self.correct_reps / self.reps * 100.0) if self.reps > 0 else 0.0
        calories = round(
            self.reps * (self.config.base_kcal_per_rep + self.weight_kg * self.config.weight_kcal_factor),
            1,
        )
        return SessionSummary(
            exercise_name=self.config.name,
            total_reps=self.reps,
            correct_reps=self.correct_reps,
            incorrect_reps=self.incorrect_reps,
            accuracy_pct=round(accuracy, 1),
            calories_burned=calories,
            duration_seconds=round(duration, 1),
            muscles_worked=self.config.muscles_worked,
            form_errors=dict(self.form_error_counts),
        )
