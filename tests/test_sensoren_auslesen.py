from machine import Pin, I2C
import time
import struct

# I2C initialisieren
i2c = I2C(0, sda=Pin(21), scl=Pin(22), freq=100000)

MPU = 0x68

# Sensor aufwecken
i2c.writeto_mem(MPU, 0x6B, b'\x00')

print("MPU6050 gestartet!")
# Letzten Messzeitpunkt speichern
letzte_messung = time.ticks_ms()

while True:

    jetzt = time.ticks_ms()

    # Prüfen, ob 5 Sekunden vergangen sind
    if time.ticks_diff(jetzt, letzte_messung) >= 5000:

        letzte_messung = jetzt

        # Sensordaten auslesen
        data = i2c.readfrom_mem(MPU, 0x3B, 14)

        ax, ay, az, _, gx, gy, gz = struct.unpack(">7h", data)

        # Beschleunigung umrechnen
        ax = ax / 16384
        ay = ay / 16384
        az = az / 16384

        # Gyroskop umrechnen
        gx = gx / 131
        gy = gy / 131
        gz = gz / 131

        # Ausgabe
        print("-------------------------")
        print("Beschleunigung (g):")
        print("X:", round(ax, 2), "Y:", round(ay, 2), "Z:", round(az, 2))

        print("Gyroskop (Grad/s):")
        print("X:", round(gx, 2), "Y:", round(gy, 2), "Z:", round(gz, 2))