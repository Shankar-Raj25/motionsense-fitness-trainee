"""MediaPipe 33-landmark Pose detector and OpenCV skeleton + correction-arrow renderer."""

from __future__ import annotations

from typing import Dict, Tuple

import cv2
import mediapipe as mp
import numpy as np

from motionsense.tracker import FEEDBACK_ERROR, FEEDBACK_GOOD, FEEDBACK_WARNING


COLOR_MAP_BGR: Dict[str, Tuple[int, int, int]] = {
    FEEDBACK_GOOD: (118, 230, 0),      # Emerald green (#00E676)
    FEEDBACK_WARNING: (0, 193, 255),   # Amber (#FFC107)
    FEEDBACK_ERROR: (68, 68, 239),     # Red (#EF4444)
}


class PoseDetector:
    """Wraps MediaPipe Pose for real-time 33-point landmark extraction and overlay drawing."""

    def __init__(
        self,
        min_detection_confidence: float = 0.6,
        min_tracking_confidence: float = 0.6,
    ) -> None:
        self._mp_pose = mp.solutions.pose
        self._mp_draw = mp.solutions.drawing_utils
        self._pose = self._mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            smooth_landmarks=True,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )

    def process_frame(self, bgr_frame: np.ndarray) -> Tuple[Dict[int, Tuple[float, float]], object]:
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self._pose.process(rgb)
        landmarks: Dict[int, Tuple[float, float]] = {}

        if results.pose_landmarks:
            for idx, lm in enumerate(results.pose_landmarks.landmark):
                if lm.visibility >= 0.4:
                    landmarks[idx] = (lm.x, lm.y)

        return landmarks, results

    def _draw_correction_arrow(
        self,
        annotated: np.ndarray,
        cx: int,
        cy: int,
        direction: str,
        color_bgr: Tuple[int, int, int],
    ) -> None:
        """Draw a clear directional arrow next to the target joint to guide form correction."""
        h, w, _ = annotated.shape
        ax = min(max(30, cx - 35), w - 30)
        ay = min(max(55, cy), h - 55)

        if direction == "up":
            start, end = (ax, ay + 25), (ax, ay - 30)
        elif direction == "down":
            start, end = (ax, ay - 25), (ax, ay + 30)
        elif direction == "inward":
            start, end = (ax + 30, ay), (ax - 25, ay)
        else:
            return

        cv2.arrowedLine(annotated, start, end, color_bgr, 4, tipLength=0.38)

    def draw_overlay(
        self,
        bgr_frame: np.ndarray,
        results: object,
        analysis: object,
        joint_landmark_idx: int,
    ) -> np.ndarray:
        """Draw 33-landmark skeleton, joint angle, correction arrow, and 3-color border."""
        annotated = bgr_frame.copy()
        level = getattr(analysis, "feedback_level", FEEDBACK_GOOD)
        accent_bgr = COLOR_MAP_BGR.get(level, (118, 230, 0))

        if getattr(results, "pose_landmarks", None):
            landmark_spec = self._mp_draw.DrawingSpec(color=accent_bgr, thickness=2, circle_radius=3)
            connection_spec = self._mp_draw.DrawingSpec(color=(210, 230, 240), thickness=2, circle_radius=2)
            self._mp_draw.draw_landmarks(
                annotated,
                results.pose_landmarks,
                self._mp_pose.POSE_CONNECTIONS,
                landmark_spec,
                connection_spec,
            )

            h, w, _ = annotated.shape
            lm = results.pose_landmarks.landmark[joint_landmark_idx]
            cx, cy = int(lm.x * w), int(lm.y * h)
            cv2.putText(
                annotated,
                f"{int(getattr(analysis, 'angle', 0))} deg",
                (max(10, cx + 10), max(25, cy - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                accent_bgr,
                2,
                cv2.LINE_AA,
            )

            direction = getattr(analysis, "correction_direction", "none")
            if level in (FEEDBACK_ERROR, FEEDBACK_WARNING) and direction != "none":
                self._draw_correction_arrow(annotated, cx, cy, direction, accent_bgr)

        h, w, _ = annotated.shape
        cv2.rectangle(annotated, (0, 0), (w - 1, h - 1), accent_bgr, 3)
        return annotated

    def close(self) -> None:
        self._pose.close()
