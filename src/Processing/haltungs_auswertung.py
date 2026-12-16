#Checken und kommentare ergänzen

# haltungs_auswertung.py - MODUL 2: Kalibrierung, Haltungsbewertung, Zustandsautomat
# Reine Logik, laeuft auch am PC (zum Testen ohne Hardware).
try:
    from time import ticks_diff
except ImportError:                      # CPython am PC
    def ticks_diff(a, b):
        return a - b

import config

KALIB = "KALIB."
GUT = "GUT"
WARNUNG = "WARNUNG"
ALARM = "ALARM"
PAUSE = "PAUSE"


class PostureLogic:
    def __init__(self):
        self.offsets = None              # Winkel der aufrechten Haltung je Sensor
        self.state = KALIB
        self.paused = False
        self.max_dev = 0.0               # groesste Abweichung (Grad)
        self.max_seg = 0.0               # groesste Segmentdifferenz (Grad)
        self.bad_seconds = 0.0
        self._bad_since = None

    def calibrate(self, angles, ok):
        """Aktuelle (aufrechte) Haltung als Nullpunkt speichern und Pause beenden."""
        self.offsets = list(angles)
        self.paused = False
        self.state = GUT
        self._bad_since = None
        self.max_dev = self.max_seg = self.bad_seconds = 0.0

    def toggle_pause(self):
        self.paused = not self.paused
        self._bad_since = None
        self.bad_seconds = 0.0

    def evaluate(self, angles, ok, now_ms):
        """Haltung bewerten, Zustand zurueckgeben (GUT/WARNUNG/ALARM/KALIB./PAUSE)."""
        if self.paused:
            self.state = PAUSE
            return self.state
        if self.offsets is None:
            self.state = KALIB
            return self.state

        dev = [(angles[i] - self.offsets[i]) if ok[i] else None
               for i in range(len(angles))]
        valid = [d for d in dev if d is not None]
        if not valid:
            return self.state

        # 1) Abweichung jedes Messpunkts von der aufrechten Haltung
        self.max_dev = max(abs(d) for d in valid)

        # 2) Kruemmung: Winkeldifferenz benachbarter Sensoren (ab 2 Sensoren)
        self.max_seg = 0.0
        for i in range(1, len(dev)):
            if dev[i] is not None and dev[i - 1] is not None:
                s = abs(dev[i] - dev[i - 1])
                if s > self.max_seg:
                    self.max_seg = s

        # Hysterese: wer schon "schlecht" ist, muss deutlicher zurueck
        h = config.HYSTERESE if self._bad_since is not None else 0.0
        bad = (self.max_dev > config.WARN_ANGLE - h or
               self.max_seg > config.SEGMENT_ANGLE - h)

        if bad:
            if self._bad_since is None:
                self._bad_since = now_ms
            self.bad_seconds = ticks_diff(now_ms, self._bad_since) / 1000
            self.state = ALARM if self.bad_seconds >= config.ALARM_DELAY_S else WARNUNG
        else:
            self._bad_since = None
            self.bad_seconds = 0.0
            self.state = GUT
        return self.state
    