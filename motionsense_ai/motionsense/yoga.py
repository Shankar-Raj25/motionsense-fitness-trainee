"""Yoga Asana definitions and real-time pose-hold & alignment tracker."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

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
from motionsense.geometry import calculate_angle, vertical_tilt_angle
from motionsense.tracker import FEEDBACK_ERROR, FEEDBACK_GOOD, FEEDBACK_WARNING


@dataclass(frozen=True)
class YogaAsanaConfig:
    key: str
    name: str
    sanskrit_name: str
    category: str
    primary_joint_idx: int
    focus_landmarks: Tuple[int, int, int]
    benefits: str
    kcal_per_minute: float
    alignment_cue: str
    posture_tips: Tuple[str, ...]


def _has(lm: Dict[int, Sequence[float]], *indices: int) -> bool:
    return all(i in lm for i in indices)


def _evaluate_asana(key: str, lm: Dict[int, Sequence[float]]) -> Tuple[float, List[str]]:
    errors: List[str] = []
    angle = 0.0

    if key == "tadasana":
        if _has(lm, RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE):
            angle = calculate_angle(lm[RIGHT_HIP], lm[RIGHT_KNEE], lm[RIGHT_ANKLE])
            if angle < 160.0:
                errors.append("Straighten knees fully")
        if _has(lm, RIGHT_SHOULDER, RIGHT_HIP):
            if vertical_tilt_angle(lm[RIGHT_SHOULDER], lm[RIGHT_HIP]) > 12.0:
                errors.append("Keep spine upright")

    elif key == "vrikshasana":
        if _has(lm, LEFT_HIP, LEFT_KNEE, LEFT_ANKLE) and _has(lm, RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE):
            left_knee = calculate_angle(lm[LEFT_HIP], lm[LEFT_KNEE], lm[LEFT_ANKLE])
            right_knee = calculate_angle(lm[RIGHT_HIP], lm[RIGHT_KNEE], lm[RIGHT_ANKLE])
            standing = max(left_knee, right_knee)
            bent = min(left_knee, right_knee)
            angle = bent
            if standing < 155.0:
                errors.append("Keep standing leg straight")
            if bent > 125.0:
                errors.append("Raise bent knee higher")
        if _has(lm, RIGHT_SHOULDER, RIGHT_HIP):
            if vertical_tilt_angle(lm[RIGHT_SHOULDER], lm[RIGHT_HIP]) > 15.0:
                errors.append("Keep torso centered")

    elif key == "trikonasana":
        if _has(lm, RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE):
            angle = calculate_angle(lm[RIGHT_HIP], lm[RIGHT_KNEE], lm[RIGHT_ANKLE])
            if angle < 155.0:
                errors.append("Keep front leg straight")
        if _has(lm, LEFT_HIP, LEFT_KNEE, LEFT_ANKLE):
            if calculate_angle(lm[LEFT_HIP], lm[LEFT_KNEE], lm[LEFT_ANKLE]) < 155.0:
                errors.append("Keep back leg straight")
        if _has(lm, RIGHT_SHOULDER, RIGHT_HIP):
            if vertical_tilt_angle(lm[RIGHT_SHOULDER], lm[RIGHT_HIP]) < 20.0:
                errors.append("Reach torso sideways into triangle")

    elif key == "virabhadrasana_1":
        if _has(lm, RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE) and _has(lm, LEFT_HIP, LEFT_KNEE, LEFT_ANKLE):
            r_knee = calculate_angle(lm[RIGHT_HIP], lm[RIGHT_KNEE], lm[RIGHT_ANKLE])
            l_knee = calculate_angle(lm[LEFT_HIP], lm[LEFT_KNEE], lm[LEFT_ANKLE])
            front, back = min(r_knee, l_knee), max(r_knee, l_knee)
            angle = front
            if front > 130.0:
                errors.append("Bend front knee deeper (80-120°)")
            if back < 145.0:
                errors.append("Straighten back leg")

    elif key == "virabhadrasana_2":
        if _has(lm, RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE) and _has(lm, LEFT_HIP, LEFT_KNEE, LEFT_ANKLE):
            r_knee = calculate_angle(lm[RIGHT_HIP], lm[RIGHT_KNEE], lm[RIGHT_ANKLE])
            l_knee = calculate_angle(lm[LEFT_HIP], lm[LEFT_KNEE], lm[LEFT_ANKLE])
            front, back = min(r_knee, l_knee), max(r_knee, l_knee)
            angle = front
            if front > 130.0:
                errors.append("Bend front knee deeper (80-120°)")
            if back < 145.0:
                errors.append("Keep back leg strong & straight")
        if _has(lm, RIGHT_SHOULDER, RIGHT_ELBOW, RIGHT_WRIST):
            if calculate_angle(lm[RIGHT_SHOULDER], lm[RIGHT_ELBOW], lm[RIGHT_WRIST]) < 145.0:
                errors.append("Extend arms straight out")

    elif key == "utkatasana":
        if _has(lm, RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE):
            angle = calculate_angle(lm[RIGHT_HIP], lm[RIGHT_KNEE], lm[RIGHT_ANKLE])
            if angle > 135.0:
                errors.append("Sit deeper into chair pose")
            elif angle < 65.0:
                errors.append("Lift hips slightly (avoid deep squat)")

    elif key == "bhujangasana":
        if _has(lm, RIGHT_SHOULDER, RIGHT_ELBOW, RIGHT_WRIST):
            angle = calculate_angle(lm[RIGHT_SHOULDER], lm[RIGHT_ELBOW], lm[RIGHT_WRIST])
            if angle < 100.0:
                errors.append("Press through palms to lift chest")
        if _has(lm, RIGHT_SHOULDER, RIGHT_HIP, RIGHT_KNEE):
            if calculate_angle(lm[RIGHT_SHOULDER], lm[RIGHT_HIP], lm[RIGHT_KNEE]) > 168.0:
                errors.append("Arch upper back & lift chest")

    elif key == "adho_mukha_svanasana":
        if _has(lm, RIGHT_SHOULDER, RIGHT_HIP, RIGHT_ANKLE):
            angle = calculate_angle(lm[RIGHT_SHOULDER], lm[RIGHT_HIP], lm[RIGHT_ANKLE])
            if angle > 115.0:
                errors.append("Lift hips higher into inverted V")
        if _has(lm, RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE):
            if calculate_angle(lm[RIGHT_HIP], lm[RIGHT_KNEE], lm[RIGHT_ANKLE]) < 145.0:
                errors.append("Straighten legs & press heels down")

    elif key == "phalakasana":
        if _has(lm, RIGHT_SHOULDER, RIGHT_HIP, RIGHT_ANKLE):
            angle = calculate_angle(lm[RIGHT_SHOULDER], lm[RIGHT_HIP], lm[RIGHT_ANKLE])
            if angle < 155.0:
                errors.append("Keep body straight — avoid hip sag")
        if _has(lm, RIGHT_SHOULDER, RIGHT_ELBOW, RIGHT_WRIST):
            if calculate_angle(lm[RIGHT_SHOULDER], lm[RIGHT_ELBOW], lm[RIGHT_WRIST]) < 150.0:
                errors.append("Keep arms straight under shoulders")

    elif key == "setu_bandhasana":
        if _has(lm, RIGHT_SHOULDER, RIGHT_HIP, RIGHT_KNEE):
            angle = calculate_angle(lm[RIGHT_SHOULDER], lm[RIGHT_HIP], lm[RIGHT_KNEE])
            if angle < 135.0:
                errors.append("Lift hips higher toward ceiling")
        if _has(lm, RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE):
            if calculate_angle(lm[RIGHT_HIP], lm[RIGHT_KNEE], lm[RIGHT_ANKLE]) > 125.0:
                errors.append("Keep heels closer to hips")

    elif key == "paschimottanasana":
        if _has(lm, RIGHT_SHOULDER, RIGHT_HIP, RIGHT_KNEE):
            angle = calculate_angle(lm[RIGHT_SHOULDER], lm[RIGHT_HIP], lm[RIGHT_KNEE])
            if angle > 90.0:
                errors.append("Fold torso closer toward legs")
        if _has(lm, RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE):
            if calculate_angle(lm[RIGHT_HIP], lm[RIGHT_KNEE], lm[RIGHT_ANKLE]) < 150.0:
                errors.append("Keep knees straight")

    elif key == "sukhasana":
        if _has(lm, RIGHT_SHOULDER, RIGHT_HIP):
            tilt = vertical_tilt_angle(lm[RIGHT_SHOULDER], lm[RIGHT_HIP])
            angle = round(90.0 - min(tilt, 90.0), 1)
            if tilt > 14.0:
                errors.append("Sit tall — keep spine upright")
        if _has(lm, RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE):
            if calculate_angle(lm[RIGHT_HIP], lm[RIGHT_KNEE], lm[RIGHT_ANKLE]) > 110.0:
                errors.append("Cross legs comfortably")

    return round(angle, 1), errors


def _yoga_arrow_direction(err: str) -> str:
    low = err.lower()
    if any(w in low for w in ("lift", "raise", "higher", "tall", "upright", "arch", "sag")):
        return "up"
    if any(w in low for w in ("deeper", "sit", "fold", "closer", "down")):
        return "down"
    return "up"


YOGA_ASANAS: Dict[str, YogaAsanaConfig] = {
    "tadasana": YogaAsanaConfig(
        key="tadasana",
        name="Mountain Pose",
        sanskrit_name="Tadasana",
        category="Standing",
        primary_joint_idx=RIGHT_KNEE,
        focus_landmarks=(RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE),
        benefits="Posture, Balance, Core Stability",
        kcal_per_minute=2.5,
        alignment_cue="Stand tall with straight knees and upright spine",
        posture_tips=("Feet grounded, knees straight (>= 160°)", "Spine tall and shoulders relaxed", "Breathe evenly while holding steady"),
    ),
    "vrikshasana": YogaAsanaConfig(
        key="vrikshasana",
        name="Tree Pose",
        sanskrit_name="Vrikshasana",
        category="Balancing",
        primary_joint_idx=LEFT_KNEE,
        focus_landmarks=(LEFT_HIP, LEFT_KNEE, LEFT_ANKLE),
        benefits="Balance, Ankle & Core Strength, Focus",
        kcal_per_minute=3.0,
        alignment_cue="Keep standing leg straight and raised knee bent",
        posture_tips=("Lock standing leg straight (>= 155°)", "Place raised foot on inner calf or thigh", "Keep hips level & torso centered"),
    ),
    "trikonasana": YogaAsanaConfig(
        key="trikonasana",
        name="Triangle Pose",
        sanskrit_name="Trikonasana",
        category="Standing",
        primary_joint_idx=RIGHT_KNEE,
        focus_landmarks=(RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE),
        benefits="Hamstrings, Hips, Spine Mobility",
        kcal_per_minute=3.2,
        alignment_cue="Keep both legs straight and tilt torso sideways",
        posture_tips=("Keep both front & back legs straight", "Hinge sideways from hips, not waist", "Stack shoulders vertically"),
    ),
    "virabhadrasana_1": YogaAsanaConfig(
        key="virabhadrasana_1",
        name="Warrior I",
        sanskrit_name="Virabhadrasana I",
        category="Standing",
        primary_joint_idx=RIGHT_KNEE,
        focus_landmarks=(RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE),
        benefits="Quads, Shoulders, Hip Flexors",
        kcal_per_minute=4.0,
        alignment_cue="Bend front knee 90° and keep back leg straight",
        posture_tips=("Bend front knee between 80°–120°", "Press back heel down, back leg straight", "Square hips forward & lift chest"),
    ),
    "virabhadrasana_2": YogaAsanaConfig(
        key="virabhadrasana_2",
        name="Warrior II",
        sanskrit_name="Virabhadrasana II",
        category="Standing",
        primary_joint_idx=RIGHT_KNEE,
        focus_landmarks=(RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE),
        benefits="Legs, Stamina, Shoulder Endurance",
        kcal_per_minute=4.0,
        alignment_cue="Bend front knee deeply and extend arms horizontally",
        posture_tips=("Bend front knee directly over ankle", "Keep back leg strong & straight", "Extend both arms parallel to floor"),
    ),
    "utkatasana": YogaAsanaConfig(
        key="utkatasana",
        name="Chair Pose",
        sanskrit_name="Utkatasana",
        category="Standing",
        primary_joint_idx=RIGHT_KNEE,
        focus_landmarks=(RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE),
        benefits="Quads, Glutes, Ankles, Core",
        kcal_per_minute=4.5,
        alignment_cue="Bend knees into chair depth and lift chest",
        posture_tips=("Sit hips back into 75°–125° knee bend", "Keep weight in heels & chest lifted", "Reach arms overhead alongside ears"),
    ),
    "bhujangasana": YogaAsanaConfig(
        key="bhujangasana",
        name="Cobra Pose",
        sanskrit_name="Bhujangasana",
        category="Floor",
        primary_joint_idx=RIGHT_ELBOW,
        focus_landmarks=(RIGHT_SHOULDER, RIGHT_ELBOW, RIGHT_WRIST),
        benefits="Lower Back, Spine Flexibility, Chest",
        kcal_per_minute=3.0,
        alignment_cue="Lift chest gently with shoulders relaxed",
        posture_tips=("Press palms lightly under shoulders", "Draw shoulders away from ears", "Keep hips & tops of feet grounded"),
    ),
    "adho_mukha_svanasana": YogaAsanaConfig(
        key="adho_mukha_svanasana",
        name="Downward Dog",
        sanskrit_name="Adho Mukha Svanasana",
        category="Floor",
        primary_joint_idx=RIGHT_HIP,
        focus_landmarks=(RIGHT_SHOULDER, RIGHT_HIP, RIGHT_ANKLE),
        benefits="Shoulders, Hamstrings, Full-Body Stretch",
        kcal_per_minute=3.8,
        alignment_cue="Form an inverted V with straight legs and arms",
        posture_tips=("Lift hips high to form inverted V (<= 115°)", "Lengthen spine & press palms firmly", "Keep legs straight & heels reaching down"),
    ),
    "phalakasana": YogaAsanaConfig(
        key="phalakasana",
        name="Plank Pose",
        sanskrit_name="Phalakasana",
        category="Floor",
        primary_joint_idx=RIGHT_HIP,
        focus_landmarks=(RIGHT_SHOULDER, RIGHT_HIP, RIGHT_ANKLE),
        benefits="Core, Shoulders, Wrists, Posture",
        kcal_per_minute=4.5,
        alignment_cue="Keep body in a straight line without hip sag",
        posture_tips=("Align shoulders, hips & ankles (>= 155°)", "Stack wrists directly under shoulders", "Engage core to prevent hip sag"),
    ),
    "setu_bandhasana": YogaAsanaConfig(
        key="setu_bandhasana",
        name="Bridge Pose",
        sanskrit_name="Setu Bandhasana",
        category="Floor",
        primary_joint_idx=RIGHT_HIP,
        focus_landmarks=(RIGHT_SHOULDER, RIGHT_HIP, RIGHT_KNEE),
        benefits="Glutes, Lower Back, Hip Opening",
        kcal_per_minute=3.2,
        alignment_cue="Lift hips high with knees bent around 90°",
        posture_tips=("Keep heels near glutes (~90° knee bend)", "Press feet down & lift hips toward ceiling", "Keep knees hip-width apart"),
    ),
    "paschimottanasana": YogaAsanaConfig(
        key="paschimottanasana",
        name="Seated Forward Bend",
        sanskrit_name="Paschimottanasana",
        category="Seated",
        primary_joint_idx=RIGHT_HIP,
        focus_landmarks=(RIGHT_SHOULDER, RIGHT_HIP, RIGHT_KNEE),
        benefits="Hamstrings, Spine Calm, Digestion",
        kcal_per_minute=2.6,
        alignment_cue="Keep knees straight and hinge forward from hips",
        posture_tips=("Keep legs extended & knees straight", "Hinge from hips rather than rounding neck", "Fold torso toward thighs comfortably"),
    ),
    "sukhasana": YogaAsanaConfig(
        key="sukhasana",
        name="Easy / Lotus Pose",
        sanskrit_name="Sukhasana / Padmasana",
        category="Seated",
        primary_joint_idx=RIGHT_HIP,
        focus_landmarks=(RIGHT_SHOULDER, RIGHT_HIP, RIGHT_KNEE),
        benefits="Mindfulness, Posture, Hip Mobility",
        kcal_per_minute=1.8,
        alignment_cue="Sit tall with crossed legs and relaxed shoulders",
        posture_tips=("Sit tall with upright spine (< 14° tilt)", "Cross shins comfortably below knees", "Rest hands on knees & relax shoulders"),
    ),
}


@dataclass
class YogaFrameAnalysis:
    angle: float
    aligned: bool
    hold_seconds: float
    target_seconds: float
    feedback_text: str
    feedback_level: str
    progress_ratio: float
    suggestion_text: str
    correction_direction: str = "none"
    form_errors: List[str] = field(default_factory=list)
    error_counts: Dict[str, int] = field(default_factory=dict)


@dataclass
class YogaSummary:
    asana_name: str
    sanskrit_name: str
    target_seconds: float
    held_seconds: float
    total_duration_seconds: float
    accuracy_pct: float
    calories_burned: float
    benefits: str
    alignment_issues: Dict[str, int]


class YogaTracker:
    def __init__(self, asana_key: str, target_seconds: float = 30.0) -> None:
        if asana_key not in YOGA_ASANAS:
            raise ValueError(f"Unsupported yoga asana: {asana_key}")
        self.config: YogaAsanaConfig = YOGA_ASANAS[asana_key]
        self.target_seconds = max(5.0, float(target_seconds))
        self.hold_seconds: float = 0.0
        self.aligned_frames: int = 0
        self.total_frames: int = 0
        self.alignment_issues: Dict[str, int] = {}

        self._started_at: float = time.monotonic()
        self._last_frame_at: Optional[float] = None
        self._ended_at: Optional[float] = None

    def update(
        self,
        landmarks: Dict[int, Sequence[float]],
        dt_override: Optional[float] = None,
    ) -> YogaFrameAnalysis:
        now = time.monotonic()
        if dt_override is not None:
            dt = max(0.0, float(dt_override))
        elif self._last_frame_at is None:
            dt = 0.0
        else:
            dt = min(0.5, max(0.0, now - self._last_frame_at))
        self._last_frame_at = now

        a_idx, b_idx, c_idx = self.config.focus_landmarks
        if not _has(landmarks, a_idx, b_idx, c_idx):
            return YogaFrameAnalysis(
                angle=0.0,
                aligned=False,
                hold_seconds=round(self.hold_seconds, 1),
                target_seconds=self.target_seconds,
                feedback_text="Move fully into camera frame",
                feedback_level=FEEDBACK_WARNING,
                progress_ratio=min(1.0, self.hold_seconds / self.target_seconds),
                suggestion_text="Step back so your full body is visible in frame.",
                correction_direction="none",
                form_errors=[],
                error_counts=dict(self.alignment_issues),
            )

        self.total_frames += 1
        angle, errors = _evaluate_asana(self.config.key, landmarks)

        if not errors:
            self.aligned_frames += 1
            self.hold_seconds += dt
            feedback_text = (
                f"Target reached! ({self.hold_seconds:.1f}s)"
                if self.hold_seconds >= self.target_seconds
                else "Hold steady! Great alignment"
            )
            feedback_level = FEEDBACK_GOOD
            suggestion_text = self.config.alignment_cue
            direction = "none"
            aligned = True
        else:
            for err in errors:
                self.alignment_issues[err] = self.alignment_issues.get(err, 0) + 1
            feedback_text = errors[0]
            feedback_level = FEEDBACK_ERROR
            suggestion_text = f"Fix: {errors[0]}"
            direction = _yoga_arrow_direction(errors[0])
            aligned = False

        return YogaFrameAnalysis(
            angle=angle,
            aligned=aligned,
            hold_seconds=round(self.hold_seconds, 1),
            target_seconds=self.target_seconds,
            feedback_text=feedback_text,
            feedback_level=feedback_level,
            progress_ratio=min(1.0, self.hold_seconds / self.target_seconds),
            suggestion_text=suggestion_text,
            correction_direction=direction,
            form_errors=errors,
            error_counts=dict(self.alignment_issues),
        )

    def finish(self) -> YogaSummary:
        if self._ended_at is None:
            self._ended_at = time.monotonic()
        duration = max(1.0, self._ended_at - self._started_at)
        accuracy = (self.aligned_frames / self.total_frames * 100.0) if self.total_frames > 0 else 0.0
        calories = round((self.hold_seconds / 60.0) * self.config.kcal_per_minute, 2)
        return YogaSummary(
            asana_name=self.config.name,
            sanskrit_name=self.config.sanskrit_name,
            target_seconds=self.target_seconds,
            held_seconds=round(self.hold_seconds, 1),
            total_duration_seconds=round(duration, 1),
            accuracy_pct=round(accuracy, 1),
            calories_burned=calories,
            benefits=self.config.benefits,
            alignment_issues=dict(self.alignment_issues),
        )
