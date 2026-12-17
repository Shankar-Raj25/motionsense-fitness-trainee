"""Pure NumPy geometry utilities for 2D/3D pose landmark angle and alignment calculations."""

from __future__ import annotations

import numpy as np
from typing import Sequence


def calculate_angle(
    a: Sequence[float],
    b: Sequence[float],
    c: Sequence[float],
) -> float:
    """Calculate the interior angle (in degrees, 0-180) at vertex ``b`` formed by ``a-b-c``.

    Uses ``np.arctan2`` on the 2D (x, y) coordinates of each landmark.
    """
    ax, ay = float(a[0]), float(a[1])
    bx, by = float(b[0]), float(b[1])
    cx, cy = float(c[0]), float(c[1])

    radians = np.arctan2(cy - by, cx - bx) - np.arctan2(ay - by, ax - bx)
    angle = float(np.abs(radians * 180.0 / np.pi))

    if angle > 180.0:
        angle = 360.0 - angle

    return round(angle, 2)


def horizontal_drift(point_a: Sequence[float], point_b: Sequence[float]) -> float:
    """Return absolute normalized horizontal distance |x_a - x_b|."""
    return round(abs(float(point_a[0]) - float(point_b[0])), 4)


def vertical_tilt_angle(top: Sequence[float], bottom: Sequence[float]) -> float:
    """Return angle in degrees between segment (bottom -> top) and vertical axis.

    0° means perfectly upright; higher values indicate forward/sideways lean.
    """
    dx = abs(float(top[0]) - float(bottom[0]))
    dy = abs(float(top[1]) - float(bottom[1]))
    if dx == 0.0 and dy == 0.0:
        return 0.0
    angle = float(np.degrees(np.arctan2(dx, max(dy, 1e-6))))
    return round(angle, 2)
