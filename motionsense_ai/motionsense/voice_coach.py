"""Offline AI Voice Coach using pyttsx3 (with Windows COM init & SAPI fallback) in a background thread."""

from __future__ import annotations

import ctypes
import queue
import subprocess
import sys
import threading
import time
from typing import Optional

try:
    import pyttsx3  # type: ignore
except ImportError:  # pragma: no cover
    pyttsx3 = None


def _speak_blocking(text: str) -> None:
    """Speak one utterance reliably on Windows/macOS/Linux."""
    if pyttsx3 is not None:
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 175)
            engine.say(text)
            engine.runAndWait()
            try:
                engine.stop()
            except Exception:
                pass
            return
        except Exception:
            pass

    if sys.platform == "win32":
        safe = text.replace("'", " ")
        cmd = (
            "Add-Type -AssemblyName System.Speech; "
            f"(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{safe}')"
        )
        try:
            subprocess.run(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", cmd],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=8,
            )
        except Exception:
            pass


class VoiceCoach:
    """Thread-safe offline text-to-speech coach with rate-limiting and mute toggle."""

    def __init__(self, enabled: bool = True, cooldown_seconds: float = 2.5) -> None:
        self.enabled = enabled and (pyttsx3 is not None or sys.platform == "win32")
        self.cooldown_seconds = cooldown_seconds
        self._queue: "queue.Queue[Optional[str]]" = queue.Queue(maxsize=3)
        self._last_spoken_text: str = ""
        self._last_spoken_at: float = 0.0
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

        if self.enabled:
            self._thread = threading.Thread(target=self._worker, daemon=True)
            self._thread.start()

    def _worker(self) -> None:
        if sys.platform == "win32":
            try:
                ctypes.windll.ole32.CoInitialize(None)
            except Exception:
                pass

        try:
            while not self._stop_event.is_set():
                try:
                    text = self._queue.get(timeout=0.3)
                except queue.Empty:
                    continue
                if text is None:
                    break
                if self.enabled:
                    _speak_blocking(text)
        finally:
            if sys.platform == "win32":
                try:
                    ctypes.windll.ole32.CoUninitialize()
                except Exception:
                    pass

    def speak(self, text: str, force: bool = False) -> None:
        """Queue a short spoken cue if enabled and outside the cooldown window."""
        if not self.enabled or not text:
            return
        now = time.monotonic()
        if not force:
            if text == self._last_spoken_text and (now - self._last_spoken_at) < self.cooldown_seconds * 2:
                return
            if (now - self._last_spoken_at) < self.cooldown_seconds:
                return

        self._last_spoken_text = text
        self._last_spoken_at = now
        try:
            while self._queue.full():
                self._queue.get_nowait()
            self._queue.put_nowait(text)
        except queue.Full:
            pass

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled and (pyttsx3 is not None or sys.platform == "win32")
        if self.enabled and self._thread is None and not self._stop_event.is_set():
            self._thread = threading.Thread(target=self._worker, daemon=True)
            self._thread.start()

    def close(self) -> None:
        self._stop_event.set()
        try:
            self._queue.put_nowait(None)
        except queue.Full:
            pass
