"""Diagnosztika: kiderítjük, MI blokkolja a kezelőfelület szálát (ez okozza a kép megakadását)."""
from __future__ import annotations

import sys
import threading
import time
import traceback


class UiWatchdog:
    """A kezelőfelület szála rendszeresen jelez (beat). Ha egy jelzés késik, a figyelő szál lekéri, hogy a
    felület szála éppen melyik függvényben áll, és a blokkolás végén naplózza (idő + hívási lánc)."""

    def __init__(self, main_id: int, log, thr: float = 0.07, max_samples: int = 3):
        self.main_id, self.log, self.thr, self.max_samples = main_id, log, thr, max_samples
        self.beat_t = time.perf_counter()
        self.samples: list[str] = []
        self.count = 0
        self._stop = threading.Event()
        self._th = threading.Thread(target=self._run, name="ui-watchdog", daemon=True)
        self._th.start()

    def stop(self):
        self._stop.set()

    def beat(self, now: float | None = None):
        now = now or time.perf_counter()
        gap = now - self.beat_t
        self.beat_t = now
        if self.samples:
            self.count += 1
            self.log.warning("A kezelőfelület %.0f ms-ig blokkolt (%d. eset). Ezt csinálta közben:\n%s",
                             gap * 1000, self.count, "\n---\n".join(self.samples))
            self.samples = []

    def _stack(self) -> str:
        fr = sys._current_frames().get(self.main_id)
        if fr is None:
            return "?"
        steps = traceback.extract_stack(fr)[-7:]
        return "\n".join(f"  {s.filename.replace(chr(92), '/').split('/')[-1]}:{s.lineno} {s.name}" for s in steps)

    def _run(self):
        while not self._stop.wait(0.012):
            gap = time.perf_counter() - self.beat_t
            n = len(self.samples)
            if gap > self.thr * (n + 1) and n < self.max_samples:
                try:
                    self.samples.append(self._stack())
                except Exception:
                    pass
