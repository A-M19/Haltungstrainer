# sensor_einlesen.py - MODUL 1: Sensorik
# Liest EINEN MPU6050 ueber I2C aus. Hier wird nur gemessen, nicht gerechnet:
# Die Winkelberechnung steht in Processing/winkel.py.
#
# Verdrahtung (kein Multiplexer): beide MPU6050 parallel an SDA/SCL
#   Sensor 1: AD0 an GND -> Adresse 0x68
#   Sensor 2: AD0 an 3V3 -> Adresse 0x69
import struct
import time

import config

# Register des MPU6050 (siehe Datenblatt)

# Unterstriche sind nicht zwingend notwendig, aber sie signalisieren, dass diese Variablen nur innerhalb dieses Moduls genutzt werden.

_REG_PWR = 0x6B             # Power Management (Sleep an/aus)
_REG_CFG = 0x1A             # interner Tiefpassfilter
_REG_GYRO = 0x1B            # Messbereich Gyroskop
_REG_ACC = 0x1C             # Messbereich Beschleunigung
_REG_DATA = 0x3B            # ab hier 14 Byte Messwerte

_ACC_SCALE = 16384.0        # Rohwert -> g      (Messbereich +-2 g)
_GYRO_SCALE = 131.0         # Rohwert -> Grad/s (Messbereich +-250 Grad/s)


class MPU6050:
    def __init__(self, i2c, adresse):
        self.i2c = i2c
        self.adresse = adresse
        self.ok = False                 # False = Sensor fehlt oder ist ausgefallen
        self._fehler = 0                # Lesefehler in Folge, counter

    def starten(self):
        """Sensor aufwecken und Messbereiche einstellen. Gibt True zurueck, wenn es klappt."""
        if self.adresse not in self.i2c.scan():
            print("Sensor 0x%02X nicht gefunden - AD0-Pin/Verkabelung pruefen" % self.adresse)
            self.ok = False
            return False
        try:
            self.i2c.writeto_mem(self.adresse, _REG_PWR, b"\x00")    # Sleep aus

            # Pruefen, ob seit dem Aufwecken SENSOR_AUFWACH_MS vergangen sind
            start = time.ticks_ms()
            wach = False
            while not wach:
                if time.ticks_diff(time.ticks_ms(), start) >= config.SENSOR_AUFWACH_MS:
                    wach = True

            # writeto_mem sendet Daten vom ESP an den Sensor. ändert die internen Register des Sensors. Infos dazu im Datenblatt des Sensors.
            self.i2c.writeto_mem(self.adresse, _REG_CFG, b"\x03")    # Tiefpass ca. 44 Hz 
            self.i2c.writeto_mem(self.adresse, _REG_GYRO, b"\x00")   # +-250 Grad/s, eher kleiner Messbereich, dafuer genauere Aufloesung
            self.i2c.writeto_mem(self.adresse, _REG_ACC, b"\x00")    # +-2 g Beschleunigungsbereich
            self.ok = True
        except OSError: #OSError ist vordefinierte Fehlerklasse in Python, die auftritt, wenn ein Betriebssystemfehler auftritt, z. B. wenn eine Datei nicht gefunden wird oder ein Netzwerkproblem auftritt.
            self.ok = False
        return self.ok

    def lesen(self):
        """Liefert (beschleunigung, drehrate) als zwei Tupel (x, y, z).
        Beschleunigung in g, Drehrate in Grad/s. Bei einem Lesefehler: None.
        Nach SENSOR_MAX_ERRORS Fehlern in Folge gilt der Sensor als ausgefallen."""
        try:
            d = self.i2c.readfrom_mem(self.adresse, _REG_DATA, 14) # umgekehrt zu writeto_mem: liest Daten vom Sensor und gibt sie an den ESP weiter
        except OSError:
            self._fehler += 1
            if self._fehler >= config.SENSOR_MAX_ERRORS:
                self.ok = False
            return None
        self._fehler = 0

        ax, ay, az, _temp, gx, gy, gz = struct.unpack(">7h", d)
        beschleunigung = (ax / _ACC_SCALE, ay / _ACC_SCALE, az / _ACC_SCALE)
        drehrate = (gx / _GYRO_SCALE, gy / _GYRO_SCALE, gz / _GYRO_SCALE)
        return beschleunigung, drehrate
