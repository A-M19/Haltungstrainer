#Überarbeiten!!!


# winkel.py - Neigungswinkel aus Sensordaten berechnen (Komplementaerfilter)
# Pro Sensor gibt es ein WinkelFilter-Objekt. Es berechnet EINEN Winkel:
# Vorbeugen (+) / Zuruecklehnen (-), in Grad.
#
# Idee des Komplementaerfilters:
#   - Gyroskop: reagiert schnell und ruhig, driftet aber mit der Zeit weg.
#   - Beschleunigung: kein Drift, aber unruhig bei Bewegung/Stoessen.
#   -> Winkel = 98 % Gyro-Schaetzung + 2 % Beschleunigungs-Winkel (ALPHA in config.py)
from math import atan2, degrees, sqrt

import config

_ACHSEN = {"x": 0, "y": 1, "z": 2}


class WinkelFilter:
    def __init__(self):
        if (config.AXIS_UP not in _ACHSEN or config.AXIS_FWD not in _ACHSEN
                or config.AXIS_UP == config.AXIS_FWD):
            raise ValueError("AXIS_UP und AXIS_FWD: zwei verschiedene Achsen aus x, y, z")
        self._i_hoch = _ACHSEN[config.AXIS_UP]          # Achse entlang der Wirbelsaeule
        self._i_vor = _ACHSEN[config.AXIS_FWD]          # Achse vom Ruecken weg
        self._i_dreh = 3 - self._i_hoch - self._i_vor   # Drehachse (links/rechts)

        self.winkel = 0.0                   # aktueller Winkel in Grad
        self.gyro_offset = (0.0, 0.0, 0.0)  # aus kalibrierung.gyro_offset_messen()
        self._gestartet = False

    def beschleunigungs_winkel(self, beschleunigung):
        """Winkel nur aus der Schwerkraft (zwei Achsen in der Ebene vorne/hinten)."""
        hoch = config.SIGN_UP * beschleunigung[self._i_hoch]
        vor = config.SIGN_FWD * beschleunigung[self._i_vor]
        return degrees(atan2(vor, hoch))

    def aktualisieren(self, beschleunigung, drehrate, dt):
        """Neue Messung einrechnen. dt = Zeit seit der letzten Messung in Sekunden."""
        acc_winkel = self.beschleunigungs_winkel(beschleunigung)

        # Erste Messung: direkt den Beschleunigungs-Winkel als Startwert nehmen
        if not self._gestartet:
            self.winkel = acc_winkel
            self._gestartet = True
            return self.winkel

        # Gyro: Drehrate (ohne Offset) mal Zeit = Winkelaenderung
        rate = config.GYRO_SIGN * (drehrate[self._i_dreh] - self.gyro_offset[self._i_dreh])
        gyro_winkel = self.winkel + rate * dt

        # Betrag der Beschleunigung: ca. 1 g in Ruhe, deutlich mehr/weniger bei Stoessen
        b = beschleunigung
        betrag = sqrt(b[0] * b[0] + b[1] * b[1] + b[2] * b[2])

        if config.ACC_G_MIN <= betrag <= config.ACC_G_MAX:
            # Ruhig: Beschleunigung korrigiert den Gyro-Drift
            a = config.ALPHA
            self.winkel = a * gyro_winkel + (1 - a) * acc_winkel
        else:
            # Stoss/Bewegung: Beschleunigung unzuverlaessig -> nur Gyro
            self.winkel = gyro_winkel
        return self.winkel
