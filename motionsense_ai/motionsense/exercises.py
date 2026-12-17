"""Exercise definitions (8 strength exercises), landmark triplets, thresholds, and posture tips."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple


# MediaPipe Pose Landmark Indices (33-point body model)
LEFT_SHOULDER = 11
RIGHT_SHOULDER = 12
LEFT_ELBOW = 13
RIGHT_ELBOW = 14
LEFT_WRIST = 15
RIGHT_WRIST = 16
LEFT_HIP = 23
RIGHT_HIP = 24
LEFT_KNEE = 25
RIGHT_KNEE = 26
LEFT_ANKLE = 27
RIGHT_ANKLE = 28


@dataclass(frozen=True)
class ExerciseConfig:
    """Configuration for a supported strength exercise."""

    key: str
    name: str
    joint_name: str
    landmarks: Tuple[int, int, int]
    start_threshold: float  # Angle in starting position
    mid_threshold: float    # Angle in peak/bottom position
    cycle_label: str
    muscles_worked: str
    base_kcal_per_rep: float
    weight_kcal_factor: float
    posture_tips: Tuple[str, ...]
    mistake_fixes: Dict[str, str]
    inverted: bool = False  # True when angle increases from START -> MID (e.g. Lateral Raise, Jumping Jacks)


EXERCISES: Dict[str, ExerciseConfig] = {
    "bicep_curl": ExerciseConfig(
        key="bicep_curl",
        name="Bicep Curl",
        joint_name="Left Elbow Angle",
        landmarks=(LEFT_SHOULDER, LEFT_ELBOW, LEFT_WRIST),
        start_threshold=160.0,
        mid_threshold=40.0,
        cycle_label="Extended -> Curled -> Extended",
        muscles_worked="Biceps, Forearms",
        base_kcal_per_rep=0.35,
        weight_kcal_factor=0.06,
        posture_tips=(
            "Keep upper arm & elbow pinned close to your torso",
            "Curl all the way up (elbow <= 40°)",
            "Lower smoothly to full arm extension (>= 160°)",
        ),
        mistake_fixes={
            "Arm Swing — elbow drifts sideways": "Pin your elbow to your ribs; don't swing your shoulder.",
            "Incomplete Curl": "Curl higher until elbow reaches <= 40° so the rep counts.",
            "Incomplete Extension": "Straighten your arm fully (>= 160°) at the bottom.",
        },
    ),
    "push_up": ExerciseConfig(
        key="push_up",
        name="Push Up",
        joint_name="Right Elbow Angle",
        landmarks=(RIGHT_SHOULDER, RIGHT_ELBOW, RIGHT_WRIST),
        start_threshold=160.0,
        mid_threshold=90.0,
        cycle_label="Arms Straight -> Lowered -> Straight",
        muscles_worked="Chest, Triceps, Shoulders, Core",
        base_kcal_per_rep=0.55,
        weight_kcal_factor=0.03,
        posture_tips=(
            "Keep body in a straight plank line (squeeze core & glutes)",
            "Lower chest until elbows bend to <= 90°",
            "Push back up to full lockout (>= 160°)",
        ),
        mistake_fixes={
            "Hip Sag — back not straight": "Tighten your core and glutes to keep hips level.",
            "Incomplete Depth": "Lower your chest further until elbows reach <= 90°.",
            "Incomplete Extension": "Push all the way up to straight arms (>= 160°).",
        },
    ),
    "squat": ExerciseConfig(
        key="squat",
        name="Squat",
        joint_name="Right Knee Angle",
        landmarks=(RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE),
        start_threshold=170.0,
        mid_threshold=80.0,
        cycle_label="Standing -> Squat Depth -> Standing",
        muscles_worked="Quadriceps, Glutes, Hamstrings, Core",
        base_kcal_per_rep=0.65,
        weight_kcal_factor=0.05,
        posture_tips=(
            "Keep chest lifted & back neutral (avoid leaning forward)",
            "Sit hips back & down until knees reach <= 80°",
            "Drive through heels to stand tall (>= 170°)",
        ),
        mistake_fixes={
            "Forward Lean — chest drops": "Keep your chest proud and eyes forward.",
            "Incomplete Squat Depth": "Sit lower until knees bend to <= 80° to count rep.",
            "Incomplete Standing Return": "Stand all the way up (>= 170°) to finish rep.",
        },
    ),
    "shoulder_press": ExerciseConfig(
        key="shoulder_press",
        name="Shoulder Press",
        joint_name="Right Elbow Angle",
        landmarks=(RIGHT_SHOULDER, RIGHT_ELBOW, RIGHT_WRIST),
        start_threshold=160.0,
        mid_threshold=80.0,
        cycle_label="Arms Low -> Overhead -> Arms Low",
        muscles_worked="Deltoids, Triceps, Upper Back",
        base_kcal_per_rep=0.45,
        weight_kcal_factor=0.06,
        posture_tips=(
            "Brace your core & keep torso upright (no back arch)",
            "Lower weights to shoulder level (<= 80°)",
            "Press overhead to full lockout (>= 160°)",
        ),
        mistake_fixes={
            "Leaning — core not stable": "Tighten abs and ribs; avoid leaning backward.",
            "Incomplete Depth": "Lower arms to <= 80° at shoulder height before pressing.",
            "Incomplete Lockout": "Press fully overhead (>= 160°) to complete the rep.",
        },
    ),
    "deadlift": ExerciseConfig(
        key="deadlift",
        name="Deadlift",
        joint_name="Right Hip Hinge Angle",
        landmarks=(RIGHT_SHOULDER, RIGHT_HIP, RIGHT_KNEE),
        start_threshold=165.0,
        mid_threshold=100.0,
        cycle_label="Standing -> Hip Hinge -> Standing",
        muscles_worked="Hamstrings, Glutes, Lower Back",
        base_kcal_per_rep=0.70,
        weight_kcal_factor=0.06,
        posture_tips=(
            "Keep spine neutral & chest proud during hinge",
            "Push hips back until torso hinges to <= 100°",
            "Drive hips forward to stand upright (>= 165°)",
        ),
        mistake_fixes={
            "Forward Lean — chest drops": "Keep shoulders pulled back and spine flat.",
            "Incomplete Hinge Depth": "Hinge hips further back until angle reaches <= 100°.",
            "Incomplete Lockout": "Stand fully tall (>= 165°) and squeeze glutes at top.",
        },
    ),
    "lunges": ExerciseConfig(
        key="lunges",
        name="Lunges",
        joint_name="Right Knee Angle",
        landmarks=(RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE),
        start_threshold=165.0,
        mid_threshold=90.0,
        cycle_label="Standing -> Lunge Depth -> Standing",
        muscles_worked="Quads, Glutes, Hamstrings, Balance",
        base_kcal_per_rep=0.60,
        weight_kcal_factor=0.05,
        posture_tips=(
            "Keep torso upright & shoulders stacked over hips",
            "Lower back knee until front knee reaches <= 90°",
            "Push off front heel to return standing (>= 165°)",
        ),
        mistake_fixes={
            "Torso Lean — keep chest upright": "Lift your chest and brace your core.",
            "Incomplete Lunge Depth": "Lower hips until front knee bends to <= 90°.",
            "Incomplete Standing Return": "Return fully upright (>= 165°) to count rep.",
        },
    ),
    "lateral_raise": ExerciseConfig(
        key="lateral_raise",
        name="Lateral Raise",
        joint_name="Right Shoulder Angle",
        landmarks=(RIGHT_HIP, RIGHT_SHOULDER, RIGHT_ELBOW),
        start_threshold=25.0,
        mid_threshold=85.0,
        cycle_label="Arms Down -> Shoulder Height -> Down",
        muscles_worked="Lateral Deltoids, Upper Traps",
        base_kcal_per_rep=0.35,
        weight_kcal_factor=0.05,
        posture_tips=(
            "Stand tall with slight bend in elbows",
            "Raise arms sideways to shoulder height (>= 85°)",
            "Lower slowly back to sides (<= 25°)",
        ),
        mistake_fixes={
            "Leaning — core not stable": "Keep torso still; don't swing body to lift.",
            "Incomplete Raise": "Lift arms higher to shoulder level (>= 85°).",
            "Incomplete Lowering": "Lower arms back to your sides (<= 25°) between reps.",
        },
        inverted=True,
    ),
    "jumping_jacks": ExerciseConfig(
        key="jumping_jacks",
        name="Jumping Jacks",
        joint_name="Right Shoulder Angle",
        landmarks=(RIGHT_HIP, RIGHT_SHOULDER, RIGHT_ELBOW),
        start_threshold=35.0,
        mid_threshold=140.0,
        cycle_label="Arms Down -> Overhead -> Arms Down",
        muscles_worked="Full Body, Cardio, Shoulders, Calves",
        base_kcal_per_rep=0.50,
        weight_kcal_factor=0.01,
        posture_tips=(
            "Land softly on balls of feet with knees slightly bent",
            "Swing arms all the way overhead (>= 140°)",
            "Return arms cleanly to sides (<= 35°)",
        ),
        mistake_fixes={
            "Incomplete Raise": "Reach arms higher overhead (>= 140°) so the rep counts.",
            "Incomplete Lowering": "Bring arms all the way down to sides (<= 35°).",
        },
        inverted=True,
    ),
}
