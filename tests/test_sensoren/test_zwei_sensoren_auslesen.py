from machine import Pin, I2C
import time
import struct

# =====================================
# I2C INITIALISIEREN
# =====================================

i2c = I2C(
    0,
    sda=Pin(21),
    scl=Pin(22),
    freq=100000
)

SENSOR_1 = 0x68
SENSOR_2 = 0x69

# =====================================
# SENSOREN ERKENNEN
# =====================================

devices = i2c.scan()

print("Gefundene I2C-Geräte:")

for device in devices:
    print(hex(device))

if SENSOR_1 not in devices or SENSOR_2 not in devices:
    raise Exception("Nicht beide MPU6050 gefunden! Verkabelung prüfen.")

print("Beide MPU6050 erfolgreich erkannt!")

# =====================================
# SENSOREN KONFIGURIEREN
# =====================================

for sensor in [SENSOR_1, SENSOR_2]:

    # Sensor aufwecken
    i2c.writeto_mem(sensor, 0x6B, b'\x00')

    # Gyroskop: +/- 250 Grad/s
    i2c.writeto_mem(sensor, 0x1B, b'\x00')

    # Beschleunigung: +/- 2g
    i2c.writeto_mem(sensor, 0x1C, b'\x00')

print("Beide Sensoren gestartet!")

# =====================================
# SENSORWERTE AUSLESEN
# =====================================

def sensor_auslesen(adresse):

    # 14 Bytes auslesen
    data = i2c.readfrom_mem(adresse, 0x3B, 14)

    # Rohdaten umwandeln
    ax, ay, az, _, gx, gy, gz = struct.unpack(">7h", data)       # wandelt die vom MPU6050 empfangenen 14 Bytes in sieben lesbare Zahlenwerte um

#Zeichen	Bedeutung
# >	Die Bytes werden in Big-Endian-Reihenfolge interpretiert (höherwertiges Byte zuerst).
# 7	Es werden sieben Werte umgewandelt.
# h	Jeder Wert ist eine vorzeichenbehaftete 16-Bit-Zahl (2 Bytes).
# weil wir die Temperatur ignorieren können, können wir _ schreiben

# Zahlenwerte stammen aus dem Datenblatt

    # Beschleunigung umrechnen
    ax = ax / 16384
    ay = ay / 16384
    az = az / 16384

    # Gyroskop umrechnen
    gx = gx / 131
    gy = gy / 131
    gz = gz / 131

    return ax, ay, az, gx, gy, gz


# =====================================
# MESSWERTE AUSGEBEN
# =====================================

print("Messung gestartet!")

letzte_messung = time.ticks_ms()

while True:

    jetzt = time.ticks_ms()

    # Alle 500 Millisekunden messen
    if time.ticks_diff(jetzt, letzte_messung) >= 500:

        letzte_messung = jetzt

        # Beide Sensoren auslesen
        s1 = sensor_auslesen(SENSOR_1)
        s2 = sensor_auslesen(SENSOR_2)

        # Sensor 1
        print("\n========== SENSOR 1 ==========")

        print("Beschleunigung (g):")
        print("X:", round(s1[0], 2),
              "Y:", round(s1[1], 2),
              "Z:", round(s1[2], 2))

        print("Gyroskop (Grad/s):")
        print("X:", round(s1[3], 2),
              "Y:", round(s1[4], 2),
              "Z:", round(s1[5], 2))

        # Sensor 2
        print("\n========== SENSOR 2 ==========")

        print("Beschleunigung (g):")
        print("X:", round(s2[0], 2),
              "Y:", round(s2[1], 2),
              "Z:", round(s2[2], 2))

        print("Gyroskop (Grad/s):")
        print("X:", round(s2[3], 2),
              "Y:", round(s2[4], 2),
              "Z:", round(s2[5], 2))

        print("--------------------------------")

