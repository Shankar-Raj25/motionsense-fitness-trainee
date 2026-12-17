"""Pure-NumPy + Tkinter 360-degree 3D Right Posture Clone widget."""

from __future__ import annotations

import math
try:
    import tkinter as tk
except ImportError:  # pragma: no cover
    tk = None  # type: ignore
from typing import Dict, List, Tuple

from motionsense.i18n import tr
from motionsense.ui import theme

Vec3 = Tuple[float, float, float]
PoseDict = Dict[str, Vec3]

# Limb connections with semantic color roles
BONES: List[Tuple[str, str, str]] = [
    ("head", "neck", "head"),
    ("neck", "l_shoulder", "torso"),
    ("neck", "r_shoulder", "torso"),
    ("l_shoulder", "r_shoulder", "torso"),
    ("l_shoulder", "l_hip", "torso"),
    ("r_shoulder", "r_hip", "torso"),
    ("l_hip", "r_hip", "torso"),
    ("l_shoulder", "l_elbow", "arm"),
    ("l_elbow", "l_wrist", "arm"),
    ("r_shoulder", "r_elbow", "arm"),
    ("r_elbow", "r_wrist", "arm"),
    ("l_hip", "l_knee", "leg"),
    ("l_knee", "l_ankle", "leg"),
    ("r_hip", "r_knee", "leg"),
    ("r_knee", "r_ankle", "leg"),
]


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _lerp_pose(p1: PoseDict, p2: PoseDict, t: float) -> PoseDict:
    out: PoseDict = {}
    for k in p1:
        x1, y1, z1 = p1[k]
        x2, y2, z2 = p2[k]
        out[k] = (_lerp(x1, x2, t), _lerp(y1, y2, t), _lerp(z1, z2, t))
    return out


def _standing_base() -> PoseDict:
    return {
        "head": (0.0, 1.56, 0.0),
        "neck": (0.0, 1.34, 0.0),
        "l_shoulder": (-0.21, 1.28, 0.0),
        "r_shoulder": (0.21, 1.28, 0.0),
        "l_elbow": (-0.24, 0.98, 0.0),
        "r_elbow": (0.24, 0.98, 0.0),
        "l_wrist": (-0.25, 0.70, 0.04),
        "r_wrist": (0.25, 0.70, 0.04),
        "l_hip": (-0.12, 0.86, 0.0),
        "r_hip": (0.12, 0.86, 0.0),
        "l_knee": (-0.13, 0.46, 0.0),
        "r_knee": (0.13, 0.46, 0.0),
        "l_ankle": (-0.14, 0.06, 0.0),
        "r_ankle": (0.14, 0.06, 0.0),
    }


def _pose_for_activity(mode: str, key: str, phase: float) -> PoseDict:
    """Compute an ideal 3D pose (Y-up, meters) for an exercise or yoga asana."""
    t = 0.5 - 0.5 * math.cos(phase * 2.0 * math.pi)  # smooth 0 -> 1 -> 0
    base = _standing_base()

    if mode == "exercise":
        if key == "bicep_curl":
            end = dict(base)
            end["l_elbow"] = (-0.23, 0.98, 0.05)
            end["l_wrist"] = (-0.21, 1.24, 0.24)
            end["r_elbow"] = (0.23, 0.98, 0.05)
            end["r_wrist"] = (0.21, 1.24, 0.24)
            return _lerp_pose(base, end, t)

        if key == "squat":
            end = dict(base)
            end["head"] = (0.0, 1.24, 0.08)
            end["neck"] = (0.0, 1.02, 0.05)
            end["l_shoulder"] = (-0.21, 0.96, 0.06)
            end["r_shoulder"] = (0.21, 0.96, 0.06)
            end["l_elbow"] = (-0.22, 0.94, 0.30)
            end["r_elbow"] = (0.22, 0.94, 0.30)
            end["l_wrist"] = (-0.18, 0.98, 0.52)
            end["r_wrist"] = (0.18, 0.98, 0.52)
            end["l_hip"] = (-0.14, 0.52, -0.22)
            end["r_hip"] = (0.14, 0.52, -0.22)
            end["l_knee"] = (-0.17, 0.48, 0.20)
            end["r_knee"] = (0.17, 0.48, 0.20)
            end["l_ankle"] = (-0.16, 0.06, 0.0)
            end["r_ankle"] = (0.16, 0.06, 0.0)
            return _lerp_pose(base, end, t)

        if key == "push_up":
            top: PoseDict = {
                "head": (0.0, 0.66, 0.62),
                "neck": (0.0, 0.58, 0.46),
                "l_shoulder": (-0.22, 0.56, 0.40),
                "r_shoulder": (0.22, 0.56, 0.40),
                "l_elbow": (-0.24, 0.32, 0.40),
                "r_elbow": (0.24, 0.32, 0.40),
                "l_wrist": (-0.24, 0.06, 0.42),
                "r_wrist": (0.24, 0.06, 0.42),
                "l_hip": (-0.12, 0.40, -0.10),
                "r_hip": (0.12, 0.40, -0.10),
                "l_knee": (-0.12, 0.25, -0.45),
                "r_knee": (0.12, 0.25, -0.45),
                "l_ankle": (-0.12, 0.08, -0.78),
                "r_ankle": (0.12, 0.08, -0.78),
            }
            bot = dict(top)
            bot["head"] = (0.0, 0.34, 0.62)
            bot["neck"] = (0.0, 0.28, 0.46)
            bot["l_shoulder"] = (-0.22, 0.27, 0.40)
            bot["r_shoulder"] = (0.22, 0.27, 0.40)
            bot["l_elbow"] = (-0.36, 0.26, 0.34)
            bot["r_elbow"] = (0.36, 0.26, 0.34)
            bot["l_hip"] = (-0.12, 0.20, -0.10)
            bot["r_hip"] = (0.12, 0.20, -0.10)
            bot["l_knee"] = (-0.12, 0.14, -0.45)
            bot["r_knee"] = (0.12, 0.14, -0.45)
            return _lerp_pose(top, bot, t)

        if key == "shoulder_press":
            start = dict(base)
            start["l_elbow"] = (-0.38, 1.18, 0.05)
            start["r_elbow"] = (0.38, 1.18, 0.05)
            start["l_wrist"] = (-0.38, 1.44, 0.05)
            start["r_wrist"] = (0.38, 1.44, 0.05)
            end = dict(start)
            end["l_elbow"] = (-0.26, 1.50, 0.03)
            end["r_elbow"] = (0.26, 1.50, 0.03)
            end["l_wrist"] = (-0.22, 1.82, 0.02)
            end["r_wrist"] = (0.22, 1.82, 0.02)
            return _lerp_pose(start, end, t)

        if key == "deadlift":
            end = dict(base)
            end["head"] = (0.0, 1.10, 0.44)
            end["neck"] = (0.0, 1.00, 0.30)
            end["l_shoulder"] = (-0.21, 0.96, 0.26)
            end["r_shoulder"] = (0.21, 0.96, 0.26)
            end["l_elbow"] = (-0.20, 0.68, 0.24)
            end["r_elbow"] = (0.20, 0.68, 0.24)
            end["l_wrist"] = (-0.18, 0.42, 0.22)
            end["r_wrist"] = (0.18, 0.42, 0.22)
            end["l_hip"] = (-0.13, 0.72, -0.22)
            end["r_hip"] = (0.13, 0.72, -0.22)
            end["l_knee"] = (-0.14, 0.42, 0.06)
            end["r_knee"] = (0.14, 0.42, 0.06)
            return _lerp_pose(base, end, t)

        if key == "lunges":
            end = dict(base)
            end["head"] = (0.0, 1.32, 0.04)
            end["neck"] = (0.0, 1.10, 0.04)
            end["l_shoulder"] = (-0.21, 1.04, 0.04)
            end["r_shoulder"] = (0.21, 1.04, 0.04)
            end["l_elbow"] = (-0.24, 0.78, 0.04)
            end["r_elbow"] = (0.24, 0.78, 0.04)
            end["l_wrist"] = (-0.24, 0.56, 0.08)
            end["r_wrist"] = (0.24, 0.56, 0.08)
            end["l_hip"] = (-0.12, 0.62, 0.02)
            end["r_hip"] = (0.12, 0.62, 0.02)
            end["l_knee"] = (-0.14, 0.50, 0.36)
            end["l_ankle"] = (-0.14, 0.06, 0.36)
            end["r_knee"] = (0.14, 0.18, -0.18)
            end["r_ankle"] = (0.14, 0.08, -0.52)
            return _lerp_pose(base, end, t)

        if key == "lateral_raise":
            end = dict(base)
            end["l_elbow"] = (-0.50, 1.26, 0.02)
            end["r_elbow"] = (0.50, 1.26, 0.02)
            end["l_wrist"] = (-0.76, 1.24, 0.04)
            end["r_wrist"] = (0.76, 1.24, 0.04)
            return _lerp_pose(base, end, t)

        if key == "jumping_jacks":
            end = dict(base)
            end["l_elbow"] = (-0.42, 1.54, 0.02)
            end["r_elbow"] = (0.42, 1.54, 0.02)
            end["l_wrist"] = (-0.18, 1.84, 0.02)
            end["r_wrist"] = (0.18, 1.84, 0.02)
            end["l_knee"] = (-0.28, 0.46, 0.0)
            end["r_knee"] = (0.28, 0.46, 0.0)
            end["l_ankle"] = (-0.42, 0.06, 0.0)
            end["r_ankle"] = (0.42, 0.06, 0.0)
            return _lerp_pose(base, end, t)

        return base

    # Yoga mode: subtle breathing motion on steady ideal poses
    breathe = 0.015 * math.sin(phase * 2.0 * math.pi)
    pose = dict(base)
    if key == "tadasana":
        pose["l_wrist"] = (-0.24, 0.68, 0.06)
        pose["r_wrist"] = (0.24, 0.68, 0.06)
    elif key == "vrikshasana":
        pose["l_knee"] = (-0.32, 0.56, 0.08)
        pose["l_ankle"] = (-0.08, 0.48, 0.04)
        pose["l_elbow"] = (-0.28, 1.54, 0.04)
        pose["r_elbow"] = (0.28, 1.54, 0.04)
        pose["l_wrist"] = (-0.04, 1.80, 0.04)
        pose["r_wrist"] = (0.04, 1.80, 0.04)
    elif key == "trikonasana":
        pose["head"] = (0.44, 1.16, 0.0)
        pose["neck"] = (0.30, 1.04, 0.0)
        pose["l_shoulder"] = (0.22, 1.18, 0.0)
        pose["r_shoulder"] = (0.32, 0.90, 0.0)
        pose["l_elbow"] = (0.22, 1.46, 0.0)
        pose["l_wrist"] = (0.22, 1.72, 0.0)
        pose["r_elbow"] = (0.34, 0.62, 0.0)
        pose["r_wrist"] = (0.36, 0.34, 0.0)
        pose["l_ankle"] = (-0.42, 0.06, 0.0)
        pose["r_ankle"] = (0.42, 0.06, 0.0)
    elif key in ("virabhadrasana_1", "virabhadrasana_2"):
        pose["l_hip"] = (-0.12, 0.72, 0.0)
        pose["r_hip"] = (0.12, 0.72, 0.0)
        pose["r_knee"] = (0.40, 0.46, 0.0)
        pose["r_ankle"] = (0.42, 0.06, 0.0)
        pose["l_knee"] = (-0.30, 0.40, 0.0)
        pose["l_ankle"] = (-0.52, 0.06, 0.0)
        pose["head"] = (0.0, 1.40, 0.0)
        pose["neck"] = (0.0, 1.18, 0.0)
        pose["l_shoulder"] = (-0.21, 1.12, 0.0)
        pose["r_shoulder"] = (0.21, 1.12, 0.0)
        if key == "virabhadrasana_1":
            pose["l_elbow"] = (-0.20, 1.42, 0.0)
            pose["r_elbow"] = (0.20, 1.42, 0.0)
            pose["l_wrist"] = (-0.08, 1.70, 0.0)
            pose["r_wrist"] = (0.08, 1.70, 0.0)
        else:
            pose["l_elbow"] = (-0.50, 1.12, 0.0)
            pose["r_elbow"] = (0.50, 1.12, 0.0)
            pose["l_wrist"] = (-0.78, 1.12, 0.0)
            pose["r_wrist"] = (0.78, 1.12, 0.0)
    elif key == "utkatasana":
        pose = _pose_for_activity("exercise", "squat", 0.5)
        pose["l_elbow"] = (-0.24, 1.24, 0.24)
        pose["r_elbow"] = (0.24, 1.24, 0.24)
        pose["l_wrist"] = (-0.22, 1.50, 0.36)
        pose["r_wrist"] = (0.22, 1.50, 0.36)
    elif key == "bhujangasana":
        pose = {
            "head": (0.0, 0.72, 0.56),
            "neck": (0.0, 0.58, 0.44),
            "l_shoulder": (-0.20, 0.50, 0.38),
            "r_shoulder": (0.20, 0.50, 0.38),
            "l_elbow": (-0.24, 0.24, 0.36),
            "r_elbow": (0.24, 0.24, 0.36),
            "l_wrist": (-0.22, 0.08, 0.46),
            "r_wrist": (0.22, 0.08, 0.46),
            "l_hip": (-0.12, 0.14, 0.0),
            "r_hip": (0.12, 0.14, 0.0),
            "l_knee": (-0.12, 0.12, -0.36),
            "r_knee": (0.12, 0.12, -0.36),
            "l_ankle": (-0.12, 0.08, -0.72),
            "r_ankle": (0.12, 0.08, -0.72),
        }
    elif key == "adho_mukha_svanasana":
        pose = {
            "head": (0.0, 0.38, 0.24),
            "neck": (0.0, 0.48, 0.22),
            "l_shoulder": (-0.20, 0.44, 0.24),
            "r_shoulder": (0.20, 0.44, 0.24),
            "l_elbow": (-0.22, 0.25, 0.42),
            "r_elbow": (0.22, 0.25, 0.42),
            "l_wrist": (-0.22, 0.06, 0.58),
            "r_wrist": (0.22, 0.06, 0.58),
            "l_hip": (-0.14, 0.92, -0.06),
            "r_hip": (0.14, 0.92, -0.06),
            "l_knee": (-0.14, 0.48, -0.34),
            "r_knee": (0.14, 0.48, -0.34),
            "l_ankle": (-0.14, 0.06, -0.58),
            "r_ankle": (0.14, 0.06, -0.58),
        }
    elif key == "phalakasana":
        return _pose_for_activity("exercise", "push_up", 0.0)
    elif key == "setu_bandhasana":
        pose = {
            "head": (0.0, 0.14, -0.64),
            "neck": (0.0, 0.14, -0.46),
            "l_shoulder": (-0.20, 0.14, -0.40),
            "r_shoulder": (0.20, 0.14, -0.40),
            "l_elbow": (-0.24, 0.10, -0.14),
            "r_elbow": (0.24, 0.10, -0.14),
            "l_wrist": (-0.22, 0.08, 0.14),
            "r_wrist": (0.22, 0.08, 0.14),
            "l_hip": (-0.13, 0.48, 0.06),
            "r_hip": (0.13, 0.48, 0.06),
            "l_knee": (-0.14, 0.52, 0.44),
            "r_knee": (0.14, 0.52, 0.44),
            "l_ankle": (-0.14, 0.06, 0.46),
            "r_ankle": (0.14, 0.06, 0.46),
        }
    elif key == "paschimottanasana":
        pose = {
            "head": (0.0, 0.36, 0.24),
            "neck": (0.0, 0.38, 0.10),
            "l_shoulder": (-0.20, 0.36, 0.08),
            "r_shoulder": (0.20, 0.36, 0.08),
            "l_elbow": (-0.18, 0.24, 0.34),
            "r_elbow": (0.18, 0.24, 0.34),
            "l_wrist": (-0.12, 0.16, 0.58),
            "r_wrist": (0.12, 0.16, 0.58),
            "l_hip": (-0.14, 0.12, -0.18),
            "r_hip": (0.14, 0.12, -0.18),
            "l_knee": (-0.13, 0.12, 0.22),
            "r_knee": (0.13, 0.12, 0.22),
            "l_ankle": (-0.12, 0.10, 0.62),
            "r_ankle": (0.12, 0.10, 0.62),
        }
    elif key == "sukhasana":
        pose = {
            "head": (0.0, 1.00, 0.0),
            "neck": (0.0, 0.80, 0.0),
            "l_shoulder": (-0.20, 0.74, 0.0),
            "r_shoulder": (0.20, 0.74, 0.0),
            "l_elbow": (-0.26, 0.48, 0.06),
            "r_elbow": (0.26, 0.48, 0.06),
            "l_wrist": (-0.28, 0.28, 0.22),
            "r_wrist": (0.28, 0.28, 0.22),
            "l_hip": (-0.14, 0.16, 0.0),
            "r_hip": (0.14, 0.16, 0.0),
            "l_knee": (-0.34, 0.16, 0.18),
            "r_knee": (0.34, 0.16, 0.18),
            "l_ankle": (0.10, 0.10, 0.28),
            "r_ankle": (-0.10, 0.10, 0.24),
        }

    # Subtle breathing lift on upper body
    for k in ("head", "neck", "l_shoulder", "r_shoulder"):
        x, y, z = pose[k]
        pose[k] = (x, y + breathe, z)
    return pose


class PostureCloneWidget(tk.Frame if tk is not None else object):
    """Interactive 360-degree rotatable 3D skeleton clone showing ideal posture."""

    def __init__(
        self,
        master: tk.Misc,
        mode: str = "exercise",
        activity_key: str = "bicep_curl",
        lang: str = "en",
        width: int = 240,
        height: int = 250,
    ) -> None:
        super().__init__(
            master,
            bg=theme.BG_DARK,
            highlightthickness=1,
            highlightbackground=theme.BORDER_SUBTLE,
            padx=8,
            pady=6,
        )
        self.mode = mode
        self.activity_key = activity_key
        self.lang = lang
        self.yaw_deg = 0.0
        self.auto_rotate = False
        self._phase = 0.0
        self._drag_x = None
        self._anim_id = None

        self._title = tk.Label(
            self,
            text=tr(self.lang, "clone_title"),
            bg=theme.BG_DARK,
            fg=theme.ACCENT_GREEN,
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        )
        self._title.pack(fill="x")

        self._canvas = tk.Canvas(
            self,
            width=width,
            height=height,
            bg="#09131D",
            highlightthickness=0,
            cursor="fleur",
        )
        self._canvas.pack(fill="both", expand=True, pady=(4, 4))
        self._canvas.bind("<ButtonPress-1>", self._on_press)
        self._canvas.bind("<B1-Motion>", self._on_drag)
        self._canvas.bind("<ButtonRelease-1>", self._on_release)

        self._hint = tk.Label(
            self,
            text=tr(self.lang, "clone_drag"),
            bg=theme.BG_DARK,
            fg=theme.TEXT_MUTED,
            font=("Segoe UI", 8),
        )
        self._hint.pack(fill="x")

        self._slider = tk.Scale(
            self,
            from_=0,
            to=360,
            orient="horizontal",
            bg=theme.BG_DARK,
            fg=theme.TEXT_PRIMARY,
            troughcolor=theme.BG_CARD,
            activebackground=theme.ACCENT_GREEN,
            highlightthickness=0,
            showvalue=True,
            font=("Segoe UI", 8),
            command=self._on_slider,
        )
        self._slider.pack(fill="x")

        btn_row = tk.Frame(self, bg=theme.BG_DARK)
        btn_row.pack(fill="x", pady=(2, 0))

        self._auto_btn = tk.Button(
            btn_row,
            text=tr(self.lang, "auto_off"),
            bg=theme.BG_CARD,
            fg=theme.TEXT_PRIMARY,
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            cursor="hand2",
            padx=8,
            pady=2,
            command=self._toggle_auto,
        )
        self._auto_btn.pack(side="left", expand=True, fill="x", padx=(0, 3))

        self._reset_btn = tk.Button(
            btn_row,
            text=tr(self.lang, "reset"),
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            cursor="hand2",
            padx=8,
            pady=2,
            command=self._reset_view,
        )
        self._reset_btn.pack(side="right", expand=True, fill="x", padx=(3, 0))

        self._tick()

    def set_activity(self, mode: str, key: str) -> None:
        self.mode = mode
        self.activity_key = key

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self._title.config(text=tr(self.lang, "clone_title"))
        self._hint.config(text=tr(self.lang, "clone_drag"))
        self._auto_btn.config(text=tr(self.lang, "auto_on" if self.auto_rotate else "auto_off"))
        self._reset_btn.config(text=tr(self.lang, "reset"))

    def _on_press(self, event: tk.Event) -> None:
        self._drag_x = event.x
        self.auto_rotate = False
        self._update_auto_btn()

    def _on_drag(self, event: tk.Event) -> None:
        if self._drag_x is None:
            return
        dx = event.x - self._drag_x
        self._drag_x = event.x
        self.yaw_deg = (self.yaw_deg + dx * 1.1) % 360.0
        self._slider.set(int(self.yaw_deg))

    def _on_release(self, _event: tk.Event) -> None:
        self._drag_x = None

    def _on_slider(self, value: str) -> None:
        try:
            self.yaw_deg = float(value) % 360.0
        except ValueError:
            pass

    def _toggle_auto(self) -> None:
        self.auto_rotate = not self.auto_rotate
        self._update_auto_btn()

    def _update_auto_btn(self) -> None:
        if self.auto_rotate:
            self._auto_btn.config(
                text=tr(self.lang, "auto_on"),
                bg=theme.ACCENT_TEAL,
                fg=theme.TEXT_DARK,
            )
        else:
            self._auto_btn.config(
                text=tr(self.lang, "auto_off"),
                bg=theme.BG_CARD,
                fg=theme.TEXT_PRIMARY,
            )

    def _reset_view(self) -> None:
        self.yaw_deg = 0.0
        self.auto_rotate = False
        self._slider.set(0)
        self._update_auto_btn()

    def _project(self, pt: Vec3, yaw_rad: float, w: float, h: float) -> Tuple[float, float, float]:
        x, y, z = pt
        cy = math.cos(yaw_rad)
        sy = math.sin(yaw_rad)
        rx = x * cy + z * sy
        rz = -x * sy + z * cy
        ry = y - 0.90  # center vertically around torso
        dist = 3.2
        scale = min(w, h) * 0.85
        factor = dist / (dist - rz)
        sx = w * 0.5 + rx * scale * factor
        sy_px = h * 0.50 - ry * scale * factor
        return sx, sy_px, rz

    def _draw(self) -> None:
        w = max(120, self._canvas.winfo_width() or 240)
        h = max(120, self._canvas.winfo_height() or 250)
        c = self._canvas
        c.delete("all")

        yaw_rad = math.radians(self.yaw_deg)

        # Draw subtle 3D floor ring for spatial reference
        ring_pts = []
        for deg in range(0, 360, 24):
            a = math.radians(deg)
            px, py, _ = self._project((0.55 * math.cos(a), 0.04, 0.55 * math.sin(a)), yaw_rad, w, h)
            ring_pts.extend([px, py])
        c.create_polygon(ring_pts, outline="#1E3A52", fill="", width=1)

        pose = _pose_for_activity(self.mode, self.activity_key, self._phase)
        proj: Dict[str, Tuple[float, float, float]] = {
            name: self._project(pt, yaw_rad, w, h) for name, pt in pose.items()
        }

        # Painter's sort bones back-to-front by average Z
        sorted_bones = sorted(
            BONES,
            key=lambda b: (proj[b[0]][2] + proj[b[1]][2]) * 0.5,
        )
        bone_colors = {
            "head": "#2DD4BF",
            "torso": "#00E676",
            "arm": "#38BDF8",
            "leg": "#10B981",
        }
        for a, b, role in sorted_bones:
            x1, y1, z1 = proj[a]
            x2, y2, z2 = proj[b]
            thickness = max(3, int(6 + (z1 + z2) * 1.4))
            c.create_line(x1, y1, x2, y2, fill=bone_colors[role], width=thickness, capstyle="round")

        # Joints
        for name, (x, y, z) in sorted(proj.items(), key=lambda kv: kv[1][2]):
            if name == "head":
                r = max(8, int(13 + z * 2.5))
                c.create_oval(x - r, y - r, x + r, y + r, fill="#00E676", outline="#F1F5F9", width=1.5)
            else:
                r = max(3, int(4.5 + z * 0.8))
                c.create_oval(x - r, y - r, x + r, y + r, fill="#F1F5F9", outline="#0B1622", width=1)

        # Degree badge
        c.create_text(
            w - 8,
            12,
            text=f"{int(self.yaw_deg) % 360}°",
            anchor="ne",
            fill="#94A3B8",
            font=("Segoe UI", 8, "bold"),
        )

    def _tick(self) -> None:
        if not self.winfo_exists():
            return
        self._phase = (self._phase + 0.018) % 1.0
        if self.auto_rotate:
            self.yaw_deg = (self.yaw_deg + 1.8) % 360.0
            self._slider.set(int(self.yaw_deg))
        self._draw()
        self._anim_id = self.after(35, self._tick)

    def destroy(self) -> None:
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except tk.TclError:
                pass
            self._anim_id = None
        super().destroy()
