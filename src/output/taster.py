# taster.py - MODUL 3: Taster (kurz = Kalibrieren, lang = Pause)
import time

from machine import Pin

import config
class Button:
    """Entprellter Taster gegen GND (interner Pull-up).
    poll() liefert beim Loslassen "short" (kurz) oder "long" (>= LONG_PRESS_MS), sonst None."""
 
    def __init__(self, pin, debounce_ms=50, long_ms=config.LONG_PRESS_MS):
        self.pin = Pin(pin, Pin.IN, Pin.PULL_UP)
        self.debounce = debounce_ms
        self.long_ms = long_ms
        self._down = False
        self._t = time.ticks_ms()            # Zeitpunkt der letzten Loslassen-Flanke
        self._t_down = self._t
 
    def poll(self):
        v = self.pin.value()
        now = time.ticks_ms()
        if v == 0 and not self._down:
            if time.ticks_diff(now, self._t) > self.debounce:
                self._down = True
                self._t_down = now
        elif v == 1 and self._down:
            self._down = False
            self._t = now
            held = time.ticks_diff(now, self._t_down)
            return "long" if held >= self.long_ms else "short"
        return None
    