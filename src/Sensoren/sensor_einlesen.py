# sensor_einlesen.py - MODUL 1: Sensorik (2x MPU6050 direkt am I2C-Bus, ohne Multiplexer)
# Liefert pro Sensor EINEN gefilterten Neigungswinkel (vorne/hinten).
#
# Verdrahtung: beide MPU6050 haengen parallel an SDA/SCL.
#   Sensor 1: AD0 an GND -> Adresse 0x68
#   Sensor 2: AD0 an 3V3 -> Adresse 0x69
import struct
import time
from math import atan2, degrees, sqrt

import config

_REG_PWR = 0x6B
_REG_CFG = 0x1A
_REG_GYRO = 0x1B
_REG_ACC = 0x1C
_REG_DATA = 0x3B
_ACC_SCALE = 16384.0        # +-2 g
_GYRO_SCALE = 131.0         # +-250 Grad/s
_IDX = {"x": 0, "y": 1, "z": 2}


class SensorArray:
    def __init__(self, i2c, addresses=config.SENSOR_ADDRS):
        if (config.AXIS_UP not in _IDX or config.AXIS_FWD not in _IDX
                or config.AXIS_UP == config.AXIS_FWD):
            raise ValueError("AXIS_UP und AXIS_FWD: zwei verschiedene Achsen aus x, y, z")
        if len(set(addresses)) != len(addresses):
            raise ValueError("Jeder Sensor braucht eine eigene I2C-Adresse (0x68 / 0x69)")
        self._iu = _IDX[config.AXIS_UP]
        self._if = _IDX[config.AXIS_FWD]
        self._ig = 3 - self._iu - self._if      # Gyro-Achse: senkrecht zur Ebene

        self.i2c = i2c
        self.addresses = tuple(addresses)       # I2C-Adresse je Sensor
        n = len(self.addresses)
        self.n = n
        self.ok = [False] * n
        self.angle = [0.0] * n                  # Neigung vorne/hinten in Grad
        self._bias = [(0.0, 0.0, 0.0)] * n      # Gyro-Offset (x, y, z)
        self._seeded = [False] * n
        self._errors = [0] * n
        self._t_last = None

    # --- MPU6050 ---
    def _read_raw(self, addr):
        d = self.i2c.readfrom_mem(addr, _REG_DATA, 14)
        ax, ay, az, _temp, gx, gy, gz = struct.unpack(">7h", d)
        return ((ax / _ACC_SCALE, ay / _ACC_SCALE, az / _ACC_SCALE),
                (gx / _GYRO_SCALE, gy / _GYRO_SCALE, gz / _GYRO_SCALE))

    def init(self):
        """Weckt alle Sensoren auf, setzt Messbereiche. Gibt ok-Liste zurueck."""
        found = self.i2c.scan()
        for i, addr in enumerate(self.addresses):
            if addr not in found:
                print("Sensor %d (0x%02X) nicht gefunden - AD0-Pin/Verkabelung pruefen"
                      % (i + 1, addr))
                self.ok[i] = False
                continue
            try:
                self.i2c.writeto_mem(addr, _REG_PWR, b"\x00")    # Sleep aus
                time.sleep_ms(10)
                self.i2c.writeto_mem(addr, _REG_CFG, b"\x03")    # Tiefpass ca. 44 Hz
                self.i2c.writeto_mem(addr, _REG_GYRO, b"\x00")   # +-250 Grad/s
                self.i2c.writeto_mem(addr, _REG_ACC, b"\x00")    # +-2 g
                self.ok[i] = True
            except OSError:
                self.ok[i] = False
        return self.ok

    def calibrate_gyro(self, samples=config.GYRO_CAL_SAMPLES):
        """Gyro-Offset im Ruhezustand bestimmen (Sensoren nicht bewegen)."""
        for i, addr in enumerate(self.addresses):
            if not self.ok[i]:
                continue
            s = [0.0, 0.0, 0.0]
            try:
                for _ in range(samples):
                    _a, g = self._read_raw(addr)
                    for k in range(3):
                        s[k] += g[k]
                    time.sleep_ms(5)
                self._bias[i] = (s[0] / samples, s[1] / samples, s[2] / samples)
            except OSError:
                self.ok[i] = False

    def update(self):
        """Alle Sensoren einmal lesen und den Winkel aktualisieren."""
        now = time.ticks_us()
        dt = 0.0 if self._t_last is None else time.ticks_diff(now, self._t_last) / 1e6
        self._t_last = now
        alpha = config.ALPHA

        for i, addr in enumerate(self.addresses):
            if not self.ok[i]:
                continue
            try:
                a, g = self._read_raw(addr)
                self._errors[i] = 0
            except OSError:
                self._errors[i] += 1
                if self._errors[i] >= config.SENSOR_MAX_ERRORS:
                    self.ok[i] = False
                continue

            # Zwei Beschleunigungsachsen in der Ebene vorne/hinten -> Winkel
            up = config.SIGN_UP * a[self._iu]
            fwd = config.SIGN_FWD * a[self._if]
            acc_angle = degrees(atan2(fwd, up))
            mag = sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])

            # Drehrate um die Achse senkrecht zur Ebene
            rate = config.GYRO_SIGN * (g[self._ig] - self._bias[i][self._ig])

            if not self._seeded[i]:
                self.angle[i] = acc_angle
                self._seeded[i] = True
                continue

            predicted = self.angle[i] + rate * dt          # Gyro: schnell, driftet
            if config.ACC_G_MIN <= mag <= config.ACC_G_MAX:
                # Komplementaerfilter: Beschleunigung korrigiert den Drift
                self.angle[i] = alpha * predicted + (1 - alpha) * acc_angle
            else:
                self.angle[i] = predicted                   # Stoss/Bewegung: nur Gyro

    def active_count(self):
        return sum(1 for o in self.ok if o)
