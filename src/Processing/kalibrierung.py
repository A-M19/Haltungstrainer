# kalibrierung.py - Gyro-Kalibrierung
# Ein ruhender Gyro misst nie genau 0 Grad/s, sondern einen kleinen Offset.
# Dieser Offset wird einmal beim Start gemessen und spaeter abgezogen,
# sonst "driftet" der berechnete Winkel langsam weg.
#
# (Die Kalibrierung der aufrechten Haltung per Taster steht in haltungs_auswertung.py.)
import time

import config


def gyro_offset_messen(sensor, anzahl=config.GYRO_CAL_SAMPLES):
    """Mittelwert der Drehrate im Ruhezustand (x, y, z) in Grad/s.
    Waehrend der Messung den Sensor NICHT bewegen.
    Gibt None zurueck, wenn der Sensor dabei ausfaellt."""
    summe = [0.0, 0.0, 0.0]
    gueltig = 0
    for _ in range(anzahl):
        messung = sensor.lesen()
        if messung is not None:
            _beschleunigung, drehrate = messung
            for k in range(3):
                summe[k] += drehrate[k]
            gueltig += 1
        time.sleep_ms(5)

    if gueltig == 0:
        return None
    return (summe[0] / gueltig, summe[1] / gueltig, summe[2] / gueltig)
