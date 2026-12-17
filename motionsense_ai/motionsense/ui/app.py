"""Tkinter desktop GUI for MotionSense AI (8 Exercises + 12 Yoga Asanas + Voice Coach + History)."""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Optional, Union

import cv2
from PIL import Image, ImageTk

from motionsense.exercises import EXERCISES
from motionsense.history import HistoryStore
from motionsense.pose_detector import PoseDetector
from motionsense.tracker import (
    FEEDBACK_ERROR,
    FEEDBACK_GOOD,
    FEEDBACK_WARNING,
    ExerciseTracker,
    SessionSummary,
)
from motionsense.ui import theme
from motionsense.i18n import localized_activity_name, tr
from motionsense.posture_clone import PostureCloneWidget
from motionsense.voice_coach import VoiceCoach
from motionsense.yoga import YOGA_ASANAS, YogaSummary, YogaTracker


FEEDBACK_BG = {
    FEEDBACK_GOOD: "#0F3D2E",
    FEEDBACK_WARNING: "#3D2E0A",
    FEEDBACK_ERROR: "#3F1419",
}

FEEDBACK_FG = {
    FEEDBACK_GOOD: theme.ACCENT_GREEN,
    FEEDBACK_WARNING: theme.ACCENT_AMBER,
    FEEDBACK_ERROR: theme.ACCENT_RED,
}


class MotionSenseApp(tk.Tk):
    """Main desktop application managing all MotionSense AI screens."""

    def __init__(self) -> None:
        super().__init__()
        self.title("MotionSense AI — AI-Powered Fitness & Yoga Trainer")
        self.geometry("1220x780")
        self.minsize(960, 660)
        self.configure(bg=theme.BG_DARK)

        self.mode: str = "exercise"
        self.selected_exercise: str = "bicep_curl"
        self.selected_asana: str = "tadasana"
        self.video_source: Optional[str] = None
        self.target_reps: int = 10
        self.weight_kg: float = 5.0
        self.target_hold_seconds: int = 30
        self.voice_enabled: bool = True
        self.lang: str = "en"
        self._clone_widget: Optional[PostureCloneWidget] = None

        self._history = HistoryStore()
        self._voice = VoiceCoach(enabled=self.voice_enabled, language=self.lang)

        self._cap: Optional[cv2.VideoCapture] = None
        self._detector: Optional[PoseDetector] = None
        self._tracker: Optional[Union[ExerciseTracker, YogaTracker]] = None
        self._running: bool = False
        self._after_id: Optional[str] = None
        self._last_angle: float = 160.0
        self._last_rep_spoken: int = 0
        self._yoga_target_spoken: bool = False
        self._photo_ref: Optional[ImageTk.PhotoImage] = None

        self._container = tk.Frame(self, bg=theme.BG_DARK)
        self._container.pack(fill="both", expand=True)

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.show_splash()

    def _clear_container(self) -> None:
        self._stop_capture()
        self._clone_widget = None
        self.unbind("<KeyPress-s>")
        self.unbind("<KeyPress-S>")
        for widget in self._container.winfo_children():
            widget.destroy()

    def _stop_capture(self) -> None:
        self._running = False
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except tk.TclError:
                pass
            self._after_id = None
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        if self._detector is not None:
            self._detector.close()
            self._detector = None

    def _on_close(self) -> None:
        self._stop_capture()
        self._voice.close()
        self.destroy()

    # ------------------------------------------------------------------
    # Screen 1 — Splash
    # ------------------------------------------------------------------
    def _toggle_language(self, screen: str = "splash") -> None:
        self.lang = "hi" if self.lang == "en" else "en"
        self._voice.set_language(self.lang)
        if screen == "splash":
            self.show_splash()
        elif screen == "select":
            self.show_exercise_select()
        elif screen == "live":
            if hasattr(self, "_lang_btn") and self._lang_btn.winfo_exists():
                self._lang_btn.config(text=tr(self.lang, "lang_toggle"))
            if hasattr(self, "_voice_btn") and self._voice_btn.winfo_exists():
                self._voice_btn.config(text=tr(self.lang, "voice_on" if self.voice_enabled else "voice_off"))
            if hasattr(self, "_finish_btn") and self._finish_btn.winfo_exists():
                self._finish_btn.config(text=tr(self.lang, "finish_session"))
            if hasattr(self, "_coach_title_lbl") and self._coach_title_lbl.winfo_exists():
                if self.mode == "yoga":
                    name = localized_activity_name(self.lang, "yoga", self.selected_asana, YOGA_ASANAS[self.selected_asana].sanskrit_name)
                else:
                    name = localized_activity_name(self.lang, "exercise", self.selected_exercise, EXERCISES[self.selected_exercise].name)
                self._coach_title_lbl.config(text=f"{tr(self.lang, 'posture_coach')} — {name}")
            if self._clone_widget is not None and self._clone_widget.winfo_exists():
                self._clone_widget.set_language(self.lang)

    def show_splash(self) -> None:
        self._clear_container()
        tk.Button(
            self._container,
            text=f"🌐 {tr(self.lang, 'lang_toggle')}",
            bg=theme.BG_CARD,
            fg=theme.ACCENT_TEAL,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=6,
            command=lambda: self._toggle_language("splash"),
        ).place(relx=0.98, rely=0.03, anchor="ne")
        frame = tk.Frame(self._container, bg=theme.BG_DARK)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            frame,
            text=tr(self.lang, "badge"),
            bg=theme.BG_CARD,
            fg=theme.ACCENT_TEAL,
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=5,
        ).pack(pady=(0, 18))

        title_row = tk.Frame(frame, bg=theme.BG_DARK)
        title_row.pack()
        tk.Label(
            title_row,
            text="MotionSense ",
            bg=theme.BG_DARK,
            fg=theme.TEXT_PRIMARY,
            font=("Segoe UI", 36, "bold"),
        ).pack(side="left")
        tk.Label(
            title_row,
            text="AI",
            bg=theme.BG_DARK,
            fg=theme.ACCENT_GREEN,
            font=("Segoe UI", 36, "bold"),
        ).pack(side="left")

        tk.Label(
            frame,
            text=tr(self.lang, "subtitle"),
            bg=theme.BG_DARK,
            fg=theme.TEXT_MUTED,
            font=("Segoe UI", 13),
        ).pack(pady=(8, 28))

        tk.Button(
            frame,
            text=tr(self.lang, "start_btn"),
            bg=theme.ACCENT_GREEN,
            fg=theme.TEXT_DARK,
            activebackground=theme.ACCENT_TEAL,
            activeforeground=theme.TEXT_DARK,
            font=("Segoe UI", 13, "bold"),
            relief="flat",
            cursor="hand2",
            padx=36,
            pady=12,
            command=self.show_exercise_select,
        ).pack(pady=(0, 12))

        tk.Button(
            frame,
            text=tr(self.lang, "history_btn"),
            bg=theme.BG_CARD,
            fg=theme.TEXT_PRIMARY,
            activebackground=theme.BG_CARD_HOVER,
            activeforeground=theme.TEXT_PRIMARY,
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            cursor="hand2",
            padx=28,
            pady=9,
            command=self.show_history,
        ).pack(pady=(0, 24))

        tk.Label(
            frame,
            text=tr(self.lang, "tagline"),
            bg=theme.BG_DARK,
            fg=theme.TEXT_MUTED,
            font=("Segoe UI", 11, "italic"),
        ).pack()

    # ------------------------------------------------------------------
    # Screen 2 — Select Exercise (8) or Yoga Asana (12)
    # ------------------------------------------------------------------
    def show_exercise_select(self, active_tab: Optional[str] = None) -> None:
        self._clear_container()
        if active_tab in ("exercise", "yoga"):
            self.mode = active_tab

        tk.Button(
            self._container,
            text=f"🌐 {tr(self.lang, 'lang_toggle')}",
            bg=theme.BG_CARD,
            fg=theme.ACCENT_TEAL,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=6,
            command=lambda: self._toggle_language("select"),
        ).place(relx=0.98, rely=0.03, anchor="ne")
        wrapper = tk.Frame(self._container, bg=theme.BG_DARK)
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            wrapper,
            text=tr(self.lang, "select_title"),
            bg=theme.BG_DARK,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_TITLE,
        ).pack(pady=(0, 6))

        tk.Label(
            wrapper,
            text=tr(self.lang, "select_sub"),
            bg=theme.BG_DARK,
            fg=theme.TEXT_MUTED,
            font=theme.FONT_SUBHEAD,
        ).pack(pady=(0, 16))

        tab_row = tk.Frame(wrapper, bg=theme.BG_DARK)
        tab_row.pack(pady=(0, 18))

        ex_bg = theme.ACCENT_GREEN if self.mode == "exercise" else theme.BG_CARD
        ex_fg = theme.TEXT_DARK if self.mode == "exercise" else theme.TEXT_PRIMARY
        yg_bg = theme.ACCENT_TEAL if self.mode == "yoga" else theme.BG_CARD
        yg_fg = theme.TEXT_DARK if self.mode == "yoga" else theme.TEXT_PRIMARY

        tk.Button(
            tab_row,
            text=f"{tr(self.lang, 'tab_exercise')} ({len(EXERCISES)})",
            bg=ex_bg,
            fg=ex_fg,
            font=theme.FONT_BUTTON,
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=9,
            command=lambda: self.show_exercise_select("exercise"),
        ).pack(side="left", padx=6)

        tk.Button(
            tab_row,
            text=f"{tr(self.lang, 'tab_yoga')} ({len(YOGA_ASANAS)})",
            bg=yg_bg,
            fg=yg_fg,
            font=theme.FONT_BUTTON,
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=9,
            command=lambda: self.show_exercise_select("yoga"),
        ).pack(side="left", padx=6)

        grid = tk.Frame(wrapper, bg=theme.BG_DARK)
        grid.pack()

        if self.mode == "exercise":
            for idx, (key, cfg) in enumerate(EXERCISES.items()):
                r, c = divmod(idx, 2)
                tk.Button(
                    grid,
                    text=f"{cfg.name}\n{cfg.muscles_worked}",
                    bg=theme.BG_CARD,
                    fg=theme.TEXT_PRIMARY,
                    activebackground=theme.ACCENT_TEAL,
                    activeforeground=theme.TEXT_DARK,
                    font=("Segoe UI", 11, "bold"),
                    relief="flat",
                    cursor="hand2",
                    width=36,
                    pady=12,
                    highlightthickness=1,
                    highlightbackground=theme.BORDER_SUBTLE,
                    command=lambda k=key: self._select_exercise(k),
                ).grid(row=r, column=c, padx=8, pady=6)
        else:
            for idx, (key, cfg) in enumerate(YOGA_ASANAS.items()):
                r, c = divmod(idx, 2)
                tk.Button(
                    grid,
                    text=f"{cfg.sanskrit_name} ({cfg.name})\n{cfg.category} • {cfg.benefits}",
                    bg=theme.BG_CARD,
                    fg=theme.TEXT_PRIMARY,
                    activebackground=theme.ACCENT_TEAL,
                    activeforeground=theme.TEXT_DARK,
                    font=("Segoe UI", 10, "bold"),
                    relief="flat",
                    cursor="hand2",
                    width=36,
                    pady=10,
                    highlightthickness=1,
                    highlightbackground=theme.BORDER_SUBTLE,
                    command=lambda k=key: self._select_asana(k),
                ).grid(row=r, column=c, padx=7, pady=5)

        tk.Button(
            wrapper,
            text="← Back",
            bg=theme.BG_DARK,
            fg=theme.TEXT_MUTED,
            activebackground=theme.BG_CARD,
            activeforeground=theme.TEXT_PRIMARY,
            font=theme.FONT_BODY,
            relief="flat",
            cursor="hand2",
            pady=8,
            command=self.show_splash,
        ).pack(pady=(14, 0))

    def _select_exercise(self, key: str) -> None:
        self.mode = "exercise"
        self.selected_exercise = key
        self.show_video_source()

    def _select_asana(self, key: str) -> None:
        self.mode = "yoga"
        self.selected_asana = key
        self.show_video_source()

    # ------------------------------------------------------------------
    # Screen 3 — Video Source
    # ------------------------------------------------------------------
    def show_video_source(self) -> None:
        self._clear_container()
        frame = tk.Frame(self._container, bg=theme.BG_DARK)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        if self.mode == "yoga":
            cfg = YOGA_ASANAS[self.selected_asana]
            subtitle = f"Yoga Asana: {cfg.sanskrit_name} ({cfg.name})"
        else:
            subtitle = f"Exercise: {EXERCISES[self.selected_exercise].name}"

        tk.Label(
            frame,
            text="Select Video Source",
            bg=theme.BG_DARK,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_TITLE,
        ).pack(pady=(0, 6))

        tk.Label(
            frame,
            text=subtitle,
            bg=theme.BG_DARK,
            fg=theme.ACCENT_TEAL,
            font=theme.FONT_SUBHEAD,
        ).pack(pady=(0, 26))

        tk.Button(
            frame,
            text="Upload Video File (.mp4, .mov, .avi)",
            bg=theme.BG_CARD,
            fg=theme.TEXT_PRIMARY,
            activebackground=theme.ACCENT_TEAL,
            activeforeground=theme.TEXT_DARK,
            font=theme.FONT_BUTTON,
            relief="flat",
            cursor="hand2",
            width=36,
            pady=14,
            command=self._choose_video_file,
        ).pack(pady=8)

        tk.Button(
            frame,
            text="Start Webcam",
            bg=theme.ACCENT_GREEN,
            fg=theme.TEXT_DARK,
            activebackground=theme.ACCENT_TEAL,
            activeforeground=theme.TEXT_DARK,
            font=theme.FONT_BUTTON,
            relief="flat",
            cursor="hand2",
            width=36,
            pady=14,
            command=self._choose_webcam,
        ).pack(pady=8)

        tk.Button(
            frame,
            text="← Back",
            bg=theme.ACCENT_BLUE,
            fg=theme.TEXT_PRIMARY,
            activebackground=theme.BG_CARD_HOVER,
            activeforeground=theme.TEXT_PRIMARY,
            font=theme.FONT_BUTTON,
            relief="flat",
            cursor="hand2",
            width=36,
            pady=12,
            command=lambda: self.show_exercise_select(self.mode),
        ).pack(pady=(16, 0))

    def _choose_video_file(self) -> None:
        path = filedialog.askopenfilename(
            title="Select Workout / Yoga Video",
            filetypes=[("Video Files", "*.mp4 *.mov *.avi *.mkv"), ("All Files", "*.*")],
        )
        if path:
            self.video_source = path
            self.show_reps_weight()

    def _choose_webcam(self) -> None:
        self.video_source = None
        self.show_reps_weight()

    # ------------------------------------------------------------------
    # Screen 4 — Set Target
    # ------------------------------------------------------------------
    def show_reps_weight(self) -> None:
        self._clear_container()
        frame = tk.Frame(self._container, bg=theme.BG_DARK)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        if self.mode == "yoga":
            cfg = YOGA_ASANAS[self.selected_asana]
            tk.Label(
                frame,
                text="Set Pose Hold Duration",
                bg=theme.BG_DARK,
                fg=theme.TEXT_PRIMARY,
                font=theme.FONT_TITLE,
            ).pack(pady=(0, 8))

            tk.Label(
                frame,
                text=cfg.alignment_cue,
                bg=theme.BG_DARK,
                fg=theme.TEXT_MUTED,
                font=theme.FONT_BODY,
            ).pack(pady=(0, 14))

            self._summary_pill = tk.Label(
                frame,
                text=f"{cfg.sanskrit_name}  |  Hold Target: {self.target_hold_seconds}s",
                bg=theme.BG_CARD,
                fg=theme.ACCENT_GREEN,
                font=("Segoe UI", 14, "bold"),
                padx=28,
                pady=12,
                highlightthickness=1,
                highlightbackground=theme.ACCENT_TEAL,
            )
            self._summary_pill.pack(pady=(0, 22))

            dur_row = tk.Frame(frame, bg=theme.BG_DARK)
            dur_row.pack(pady=(0, 26))
            for sec in (15, 30, 45, 60, 90):
                tk.Button(
                    dur_row,
                    text=f"{sec}s",
                    bg=theme.BG_CARD,
                    fg=theme.TEXT_PRIMARY,
                    activebackground=theme.ACCENT_TEAL,
                    activeforeground=theme.TEXT_DARK,
                    font=theme.FONT_BUTTON,
                    relief="flat",
                    cursor="hand2",
                    width=6,
                    pady=9,
                    command=lambda s=sec: self._set_hold_seconds(s),
                ).pack(side="left", padx=6)

            start_label = "Start Yoga Session"
        else:
            tk.Label(
                frame,
                text="Set Reps & Weight",
                bg=theme.BG_DARK,
                fg=theme.TEXT_PRIMARY,
                font=theme.FONT_TITLE,
            ).pack(pady=(0, 14))

            self._summary_pill = tk.Label(
                frame,
                text=f"Reps: {self.target_reps}  |  Weight: {self.weight_kg:g} kg",
                bg=theme.BG_CARD,
                fg=theme.ACCENT_GREEN,
                font=("Segoe UI", 14, "bold"),
                padx=28,
                pady=12,
                highlightthickness=1,
                highlightbackground=theme.ACCENT_TEAL,
            )
            self._summary_pill.pack(pady=(0, 22))

            tk.Label(
                frame,
                text="Target Repetitions",
                bg=theme.BG_DARK,
                fg=theme.TEXT_MUTED,
                font=theme.FONT_BODY,
            ).pack(pady=(0, 8))

            reps_row = tk.Frame(frame, bg=theme.BG_DARK)
            reps_row.pack(pady=(0, 20))
            for count in (5, 10, 15, 20, 25, 30):
                tk.Button(
                    reps_row,
                    text=str(count),
                    bg=theme.BG_CARD,
                    fg=theme.TEXT_PRIMARY,
                    activebackground=theme.ACCENT_TEAL,
                    activeforeground=theme.TEXT_DARK,
                    font=theme.FONT_BUTTON,
                    relief="flat",
                    cursor="hand2",
                    width=5,
                    pady=8,
                    command=lambda c=count: self._set_reps(c),
                ).pack(side="left", padx=5)

            tk.Label(
                frame,
                text="Weight (kg)",
                bg=theme.BG_DARK,
                fg=theme.TEXT_MUTED,
                font=theme.FONT_BODY,
            ).pack(pady=(0, 8))

            weight_row = tk.Frame(frame, bg=theme.BG_DARK)
            weight_row.pack(pady=(0, 24))
            for w in (0, 2.5, 5, 10, 15, 20):
                tk.Button(
                    weight_row,
                    text=f"{w:g} kg",
                    bg=theme.BG_CARD,
                    fg=theme.TEXT_PRIMARY,
                    activebackground=theme.ACCENT_TEAL,
                    activeforeground=theme.TEXT_DARK,
                    font=theme.FONT_BODY,
                    relief="flat",
                    cursor="hand2",
                    width=7,
                    pady=7,
                    command=lambda val=w: self._set_weight(val),
                ).pack(side="left", padx=4)

            start_label = "Start Exercise"

        tk.Button(
            frame,
            text=start_label,
            bg=theme.ACCENT_RED,
            fg=theme.TEXT_PRIMARY,
            activebackground="#DC2626",
            activeforeground=theme.TEXT_PRIMARY,
            font=("Segoe UI", 13, "bold"),
            relief="flat",
            cursor="hand2",
            width=30,
            pady=12,
            command=self.show_live_tracker,
        ).pack(pady=(0, 12))

        tk.Button(
            frame,
            text="← Back",
            bg=theme.BG_DARK,
            fg=theme.TEXT_MUTED,
            font=theme.FONT_BODY,
            relief="flat",
            cursor="hand2",
            command=self.show_video_source,
        ).pack()

    def _set_reps(self, count: int) -> None:
        self.target_reps = count
        self._summary_pill.config(text=f"Reps: {self.target_reps}  |  Weight: {self.weight_kg:g} kg")

    def _set_weight(self, kg: float) -> None:
        self.weight_kg = float(kg)
        self._summary_pill.config(text=f"Reps: {self.target_reps}  |  Weight: {self.weight_kg:g} kg")

    def _set_hold_seconds(self, sec: int) -> None:
        self.target_hold_seconds = sec
        cfg = YOGA_ASANAS[self.selected_asana]
        self._summary_pill.config(text=f"{cfg.sanskrit_name}  |  Hold Target: {sec}s")

    # ------------------------------------------------------------------
    # Screen 5 — Live CV Tracker + Posture Coach + Voice Coach
    # ------------------------------------------------------------------
    def show_live_tracker(self) -> None:
        self._clear_container()

        source = 0 if self.video_source is None else self.video_source
        cap = cv2.VideoCapture(source)
        if not cap.isOpened():
            messagebox.showerror(
                "Camera / Video Error",
                "Could not open the selected webcam or video file.",
            )
            self.show_video_source()
            return

        self._cap = cap
        self._detector = PoseDetector()
        self._last_rep_spoken = 0
        self._yoga_target_spoken = False

        if self.mode == "yoga":
            self._tracker = YogaTracker(
                asana_key=self.selected_asana,
                target_seconds=self.target_hold_seconds,
            )
            posture_tips = YOGA_ASANAS[self.selected_asana].posture_tips
            coach_title = localized_activity_name(self.lang, "yoga", self.selected_asana, YOGA_ASANAS[self.selected_asana].sanskrit_name)
            self._voice.speak(tr(self.lang, "voice_starting", name=coach_title), force=True)
        else:
            self._tracker = ExerciseTracker(
                exercise_key=self.selected_exercise,
                target_reps=self.target_reps,
                weight_kg=self.weight_kg,
            )
            posture_tips = EXERCISES[self.selected_exercise].posture_tips
            coach_title = localized_activity_name(self.lang, "exercise", self.selected_exercise, EXERCISES[self.selected_exercise].name)
            self._voice.speak(tr(self.lang, "voice_starting", name=coach_title), force=True)

        self._running = True

        hud = tk.Frame(self._container, bg=theme.BG_CARD, padx=16, pady=10)
        hud.pack(fill="x")

        initial_counter = (
            f"{tr(self.lang, 'hold_prefix')}: 0.0s/{self.target_hold_seconds}s"
            if self.mode == "yoga"
            else f"{tr(self.lang, 'reps_prefix')}: 0/{self.target_reps}"
        )
        self._reps_label = tk.Label(
            hud,
            text=initial_counter,
            bg=theme.BG_DARK,
            fg=theme.ACCENT_GREEN,
            font=("Segoe UI", 14, "bold"),
            padx=14,
            pady=6,
        )
        self._reps_label.pack(side="left", padx=(0, 10))

        badge_text = (
            YOGA_ASANAS[self.selected_asana].sanskrit_name
            if self.mode == "yoga"
            else f"{self.weight_kg:g} kg"
        )
        self._weight_badge = tk.Label(
            hud,
            text=badge_text,
            bg=theme.BG_DARK,
            fg=theme.ACCENT_BLUE,
            font=("Segoe UI", 12, "bold"),
            padx=12,
            pady=6,
        )
        self._weight_badge.pack(side="left", padx=(0, 10))

        self._stage_label = tk.Label(
            hud,
            text=tr(self.lang, "aligning") if self.mode == "yoga" else tr(self.lang, "stage_start"),
            bg=theme.BG_DARK,
            fg=theme.TEXT_PRIMARY,
            font=("Segoe UI", 13, "bold"),
            padx=14,
            pady=6,
        )
        self._stage_label.pack(side="left")

        self._finish_btn = tk.Button(
            hud,
            text=tr(self.lang, "finish_session"),
            bg=theme.ACCENT_RED,
            fg=theme.TEXT_PRIMARY,
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=6,
            command=self._finish_session,
        )
        self._finish_btn.pack(side="right")

        self._lang_btn = tk.Button(
            hud,
            text=f"🌐 {tr(self.lang, 'lang_toggle')}",
            bg=theme.BG_DARK,
            fg=theme.ACCENT_TEAL,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=10,
            pady=6,
            command=lambda: self._toggle_language("live"),
        )
        self._lang_btn.pack(side="right", padx=(0, 8))

        self._voice_btn = tk.Button(
            hud,
            text=tr(self.lang, "voice_on" if self.voice_enabled else "voice_off"),
            bg=theme.ACCENT_TEAL if self.voice_enabled else theme.BG_DARK,
            fg=theme.TEXT_DARK if self.voice_enabled else theme.TEXT_MUTED,
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=6,
            command=self._toggle_voice,
        )
        self._voice_btn.pack(side="right", padx=(0, 10))

        if self.mode == "exercise":
            tk.Button(
                hud,
                text=tr(self.lang, "calibrate"),
                bg=theme.ACCENT_AMBER,
                fg=theme.TEXT_DARK,
                font=("Segoe UI", 11, "bold"),
                relief="flat",
                cursor="hand2",
                padx=12,
                pady=6,
                command=self._trigger_calibration,
            ).pack(side="right", padx=(0, 10))

        self._progress_canvas = tk.Canvas(
            self._container,
            height=10,
            bg=theme.BG_CARD,
            highlightthickness=0,
        )
        self._progress_canvas.pack(fill="x", padx=16, pady=(6, 6))
        self._progress_rect = self._progress_canvas.create_rectangle(
            0, 0, 0, 10, fill=theme.ACCENT_GREEN, width=0
        )

        body = tk.Frame(self._container, bg=theme.BG_DARK)
        body.pack(fill="both", expand=True, padx=16, pady=4)

        self._video_label = tk.Label(body, bg=theme.BG_DARK)
        self._video_label.pack(side="left", fill="both", expand=True, padx=(0, 12))

        coach_panel = tk.Frame(
            body,
            bg=theme.BG_CARD,
            width=310,
            padx=12,
            pady=10,
            highlightthickness=1,
            highlightbackground=theme.BORDER_SUBTLE,
        )
        coach_panel.pack(side="right", fill="y")
        coach_panel.pack_propagate(False)

        self._coach_title_lbl = tk.Label(
            coach_panel,
            text=f"{tr(self.lang, 'posture_coach')} — {coach_title}",
            bg=theme.BG_CARD,
            fg=theme.ACCENT_TEAL,
            font=("Segoe UI", 11, "bold"),
            anchor="w",
            wraplength=280,
            justify="left",
        )
        self._coach_title_lbl.pack(fill="x", pady=(0, 6))

        clone_key = self.selected_asana if self.mode == "yoga" else self.selected_exercise
        self._clone_widget = PostureCloneWidget(
            coach_panel,
            mode=self.mode,
            activity_key=clone_key,
            lang=self.lang,
            width=260,
            height=205,
        )
        self._clone_widget.pack(fill="x", pady=(0, 8))

        tk.Label(
            coach_panel,
            text=tr(self.lang, "ideal_checklist"),
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 4))

        for tip in posture_tips:
            tk.Label(
                coach_panel,
                text=f"• {tip}",
                bg=theme.BG_CARD,
                fg=theme.TEXT_PRIMARY,
                font=("Segoe UI", 10),
                anchor="w",
                wraplength=268,
                justify="left",
            ).pack(fill="x", pady=3)

        tk.Label(
            coach_panel,
            text=tr(self.lang, "live_fix_ex") if self.mode == "exercise" else tr(self.lang, "live_fix_yoga"),
            bg=theme.BG_CARD,
            fg=theme.ACCENT_AMBER,
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(16, 4))

        self._suggestion_box = tk.Label(
            coach_panel,
            text=posture_tips[0],
            bg=theme.BG_DARK,
            fg=theme.ACCENT_GREEN,
            font=("Segoe UI", 10, "bold"),
            padx=10,
            pady=10,
            anchor="w",
            wraplength=256,
            justify="left",
        )
        self._suggestion_box.pack(fill="x", pady=(0, 14))

        tk.Label(
            coach_panel,
            text=tr(self.lang, "mistakes_session"),
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(4, 4))

        self._mistakes_label = tk.Label(
            coach_panel,
            text=tr(self.lang, "none_yet"),
            bg=theme.BG_CARD,
            fg=theme.ACCENT_GREEN,
            font=("Segoe UI", 10),
            anchor="nw",
            wraplength=268,
            justify="left",
        )
        self._mistakes_label.pack(fill="both", expand=True)

        banner_start_text = (
            YOGA_ASANAS[self.selected_asana].alignment_cue
            if self.mode == "yoga"
            else tr(self.lang, "banner_start_ex")
        )
        self._feedback_banner = tk.Label(
            self._container,
            text=banner_start_text,
            bg=FEEDBACK_BG[FEEDBACK_GOOD],
            fg=FEEDBACK_FG[FEEDBACK_GOOD],
            font=("Segoe UI", 13, "bold"),
            pady=11,
        )
        self._feedback_banner.pack(fill="x", padx=16, pady=(4, 14))

        if self.mode == "exercise":
            self.bind("<KeyPress-s>", lambda _e: self._trigger_calibration())
            self.bind("<KeyPress-S>", lambda _e: self._trigger_calibration())

        self._update_frame()

    def _toggle_voice(self) -> None:
        self.voice_enabled = not self.voice_enabled
        self._voice.set_enabled(self.voice_enabled)
        self._voice_btn.config(
            text=tr(self.lang, "voice_on" if self.voice_enabled else "voice_off"),
            bg=theme.ACCENT_TEAL if self.voice_enabled else theme.BG_DARK,
            fg=theme.TEXT_DARK if self.voice_enabled else theme.TEXT_MUTED,
        )

    def _trigger_calibration(self) -> None:
        if not isinstance(self._tracker, ExerciseTracker):
            return
        msg = self._tracker.calibrate_step(self._last_angle)
        self._feedback_banner.config(
            text=msg,
            bg=FEEDBACK_BG[FEEDBACK_GOOD],
            fg=FEEDBACK_FG[FEEDBACK_GOOD],
        )
        self._voice.speak(msg, force=True)

    def _update_frame(self) -> None:
        if not self._running or self._cap is None or self._detector is None or self._tracker is None:
            return

        ret, frame = self._cap.read()
        if not ret:
            if self.video_source is not None:
                self._finish_session()
                return
            self._after_id = self.after(30, self._update_frame)
            return

        if self.video_source is None:
            frame = cv2.flip(frame, 1)

        landmarks, results = self._detector.process_frame(frame)
        analysis = self._tracker.update(landmarks)
        if analysis.angle > 0.0:
            self._last_angle = analysis.angle

        if isinstance(self._tracker, YogaTracker):
            joint_vertex = self._tracker.config.primary_joint_idx
            self._reps_label.config(
                text=f"{tr(self.lang, 'hold_prefix')}: {analysis.hold_seconds:.1f}s / {int(analysis.target_seconds)}s"
            )
            status_txt = tr(self.lang, "aligned") if analysis.aligned else tr(self.lang, "adjust")
            self._stage_label.config(text=f"{status_txt} ({int(analysis.angle)}°)")

            if analysis.hold_seconds >= analysis.target_seconds and not self._yoga_target_spoken:
                self._yoga_target_spoken = True
                self._voice.speak(tr(self.lang, "voice_yoga_done"), force=True)
            elif analysis.feedback_level == FEEDBACK_ERROR:
                self._voice.speak(analysis.feedback_text)
        else:
            joint_vertex = self._tracker.config.landmarks[1]
            self._reps_label.config(text=f"{tr(self.lang, 'reps_prefix')}: {analysis.reps}/{analysis.target_reps}")
            stage_arrow = tr(self.lang, "up") if analysis.stage == "MID" else tr(self.lang, "down")
            self._stage_label.config(text=f"{stage_arrow} ({int(analysis.angle)}°)")

            if analysis.reps > self._last_rep_spoken:
                self._last_rep_spoken = analysis.reps
                self._voice.speak(tr(self.lang, "voice_rep", n=analysis.reps), force=True)
            elif analysis.feedback_level == FEEDBACK_ERROR:
                self._voice.speak(analysis.feedback_text)

        annotated = self._detector.draw_overlay(frame, results, analysis, joint_vertex)

        rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb)
        img.thumbnail((720, 470))
        self._photo_ref = ImageTk.PhotoImage(image=img)
        self._video_label.config(image=self._photo_ref)

        bar_w = self._progress_canvas.winfo_width() or 800
        self._progress_canvas.coords(
            self._progress_rect, 0, 0, int(bar_w * analysis.progress_ratio), 10
        )

        self._feedback_banner.config(
            text=analysis.feedback_text,
            bg=FEEDBACK_BG[analysis.feedback_level],
            fg=FEEDBACK_FG[analysis.feedback_level],
        )

        self._suggestion_box.config(
            text=analysis.suggestion_text,
            fg=FEEDBACK_FG[analysis.feedback_level],
        )

        if analysis.error_counts:
            err_lines = "\n".join(f"• {k}: {v}x" for k, v in analysis.error_counts.items())
            self._mistakes_label.config(text=err_lines, fg=theme.ACCENT_RED)
        else:
            self._mistakes_label.config(text=tr(self.lang, "none_yet"), fg=theme.ACCENT_GREEN)

        self._after_id = self.after(15, self._update_frame)

    def _finish_session(self) -> None:
        summary = self._tracker.finish() if self._tracker else None
        self._stop_capture()
        if summary is not None:
            self._save_to_history(summary)
            self._voice.speak(tr(self.lang, "voice_session_done"), force=True)
            self.show_summary(summary)
        else:
            self.show_splash()

    def _save_to_history(self, summary: Union[SessionSummary, YogaSummary]) -> None:
        if isinstance(summary, YogaSummary):
            err_str = (
                "None"
                if not summary.alignment_issues
                else ", ".join(f"{k} ({v}x)" for k, v in summary.alignment_issues.items())
            )
            self._history.save_session(
                mode="Yoga",
                activity_name=summary.sanskrit_name,
                result_text=f"{summary.held_seconds:.1f}s / {int(summary.target_seconds)}s",
                accuracy_pct=summary.accuracy_pct,
                calories_burned=summary.calories_burned,
                duration_seconds=summary.total_duration_seconds,
                errors_summary=err_str,
            )
        else:
            err_str = (
                "None"
                if not summary.form_errors
                else ", ".join(f"{k} ({v}x)" for k, v in summary.form_errors.items())
            )
            self._history.save_session(
                mode="Strength",
                activity_name=summary.exercise_name,
                result_text=f"{summary.total_reps} reps ({summary.correct_reps} good)",
                accuracy_pct=summary.accuracy_pct,
                calories_burned=summary.calories_burned,
                duration_seconds=summary.duration_seconds,
                errors_summary=err_str,
            )

    # ------------------------------------------------------------------
    # Screen 6 — Session Summary
    # ------------------------------------------------------------------
    def show_summary(self, summary: Union[SessionSummary, YogaSummary]) -> None:
        self._clear_container()
        card = tk.Frame(
            self._container,
            bg=theme.BG_CARD,
            padx=36,
            pady=28,
            highlightthickness=2,
            highlightbackground=theme.ACCENT_TEAL,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        if isinstance(summary, YogaSummary):
            title = f"Yoga Summary — {summary.sanskrit_name}"
            rows = [
                ("Pose", summary.asana_name, theme.TEXT_PRIMARY),
                ("Time Held", f"{summary.held_seconds:.1f}s / {int(summary.target_seconds)}s", theme.ACCENT_GREEN),
                ("Alignment Accuracy", f"{summary.accuracy_pct:.1f}%", theme.ACCENT_TEAL),
                ("Calories", f"{summary.calories_burned:.2f} kcal", theme.ACCENT_AMBER),
                ("Session Time", f"{summary.total_duration_seconds:.1f} s", theme.TEXT_PRIMARY),
                ("Benefits", summary.benefits, theme.TEXT_PRIMARY),
            ]
            err_label = "Alignment Cues"
            err_dict = summary.alignment_issues
        else:
            title = f"Session Summary — {summary.exercise_name}"
            rows = [
                ("Total Reps", str(summary.total_reps), theme.TEXT_PRIMARY),
                ("Correct", str(summary.correct_reps), theme.ACCENT_GREEN),
                ("Incorrect", str(summary.incorrect_reps), theme.ACCENT_RED),
                ("Accuracy", f"{summary.accuracy_pct:.1f}%", theme.ACCENT_TEAL),
                ("Calories", f"{summary.calories_burned:.1f} kcal", theme.ACCENT_AMBER),
                ("Time Spent", f"{summary.duration_seconds:.1f} s", theme.TEXT_PRIMARY),
                ("Muscles Worked", summary.muscles_worked, theme.TEXT_PRIMARY),
            ]
            err_label = "Form Errors"
            err_dict = summary.form_errors

        tk.Label(
            card,
            text=title,
            bg=theme.BG_CARD,
            fg=theme.ACCENT_GREEN,
            font=theme.FONT_HEADING,
        ).pack(pady=(0, 18))

        for label, value, val_color in rows:
            row = tk.Frame(card, bg=theme.BG_CARD)
            row.pack(fill="x", pady=5)
            tk.Label(
                row,
                text=label,
                bg=theme.BG_CARD,
                fg=theme.TEXT_MUTED,
                font=theme.FONT_BODY,
                width=18,
                anchor="w",
            ).pack(side="left")
            tk.Label(
                row,
                text=value,
                bg=theme.BG_CARD,
                fg=val_color,
                font=theme.FONT_STAT,
                anchor="e",
            ).pack(side="right")

        err_text = (
            "None ✓"
            if not err_dict
            else ", ".join(f"{k} ({v}x)" for k, v in err_dict.items())
        )
        err_color = theme.ACCENT_GREEN if not err_dict else theme.ACCENT_RED
        err_row = tk.Frame(card, bg=theme.BG_CARD)
        err_row.pack(fill="x", pady=(10, 20))
        tk.Label(
            err_row,
            text=err_label,
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
            font=theme.FONT_BODY,
            width=18,
            anchor="w",
        ).pack(side="left")
        tk.Label(
            err_row,
            text=err_text,
            bg=theme.BG_CARD,
            fg=err_color,
            font=("Segoe UI", 11, "bold"),
            anchor="e",
            wraplength=280,
            justify="right",
        ).pack(side="right")

        btn_row = tk.Frame(card, bg=theme.BG_CARD)
        btn_row.pack()
        tk.Button(
            btn_row,
            text="New Workout",
            bg=theme.ACCENT_GREEN,
            fg=theme.TEXT_DARK,
            font=theme.FONT_BUTTON,
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=10,
            command=lambda: self.show_exercise_select(self.mode),
        ).pack(side="left", padx=6)
        tk.Button(
            btn_row,
            text="View History",
            bg=theme.ACCENT_BLUE,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_BUTTON,
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=10,
            command=self.show_history,
        ).pack(side="left", padx=6)
        tk.Button(
            btn_row,
            text="Home",
            bg=theme.BG_DARK,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_BUTTON,
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=10,
            command=self.show_splash,
        ).pack(side="left", padx=6)

    # ------------------------------------------------------------------
    # Screen 7 — Workout History & Progress Tracker
    # ------------------------------------------------------------------
    def show_history(self) -> None:
        self._clear_container()
        wrapper = tk.Frame(self._container, bg=theme.BG_DARK, padx=28, pady=22)
        wrapper.pack(fill="both", expand=True)

        header = tk.Frame(wrapper, bg=theme.BG_DARK)
        header.pack(fill="x", pady=(0, 14))
        tk.Label(
            header,
            text="Workout & Yoga Progress History",
            bg=theme.BG_DARK,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_HEADING,
        ).pack(side="left")

        tk.Button(
            header,
            text="← Back",
            bg=theme.BG_CARD,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_BUTTON,
            relief="flat",
            cursor="hand2",
            padx=16,
            pady=6,
            command=self.show_splash,
        ).pack(side="right")

        totals = self._history.get_totals()
        stats_row = tk.Frame(wrapper, bg=theme.BG_DARK)
        stats_row.pack(fill="x", pady=(0, 14))

        for label, val, color in (
            ("Total Sessions", str(totals["total_sessions"]), theme.ACCENT_GREEN),
            ("Total Calories", f"{totals['total_calories']} kcal", theme.ACCENT_AMBER),
            ("Avg Accuracy", f"{totals['avg_accuracy']}%", theme.ACCENT_TEAL),
        ):
            box = tk.Frame(
                stats_row,
                bg=theme.BG_CARD,
                padx=20,
                pady=12,
                highlightthickness=1,
                highlightbackground=theme.BORDER_SUBTLE,
            )
            box.pack(side="left", expand=True, fill="x", padx=6)
            tk.Label(box, text=label, bg=theme.BG_CARD, fg=theme.TEXT_MUTED, font=theme.FONT_BODY).pack()
            tk.Label(box, text=val, bg=theme.BG_CARD, fg=color, font=("Segoe UI", 18, "bold")).pack()

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "History.Treeview",
            background=theme.BG_CARD,
            foreground=theme.TEXT_PRIMARY,
            fieldbackground=theme.BG_CARD,
            rowheight=28,
            font=("Segoe UI", 10),
        )
        style.configure(
            "History.Treeview.Heading",
            background=theme.BG_DARK,
            foreground=theme.ACCENT_TEAL,
            font=("Segoe UI", 10, "bold"),
        )

        cols = ("date", "mode", "activity", "result", "accuracy", "calories", "errors")
        tree = ttk.Treeview(wrapper, columns=cols, show="headings", style="History.Treeview")
        for col, title, w in (
            ("date", "Date", 130),
            ("mode", "Mode", 80),
            ("activity", "Exercise / Asana", 160),
            ("result", "Reps / Hold", 150),
            ("accuracy", "Accuracy", 85),
            ("calories", "Calories", 90),
            ("errors", "Mistakes", 240),
        ):
            tree.heading(col, text=title)
            tree.column(col, width=w, anchor="w")

        for rec in self._history.list_sessions(limit=50):
            tree.insert(
                "",
                "end",
                values=(
                    rec.timestamp,
                    rec.mode,
                    rec.activity_name,
                    rec.result_text,
                    f"{rec.accuracy_pct:.1f}%",
                    f"{rec.calories_burned:.1f} kcal",
                    rec.errors_summary,
                ),
            )
        tree.pack(fill="both", expand=True)
