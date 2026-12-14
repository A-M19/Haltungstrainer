from machine import Pin, I2C
import time
import struct

# I2C initialisieren
i2c = I2C(0, sda=Pin(21), scl=Pin(22), freq=100000)

MPU = 0x68

# Sensor aufwecken
i2c.writeto_mem(MPU, 0x6B, b'\x00')

print("MPU6050 gestartet!")

while True:

    # 14 Bytes vom Sensor lesen
    data = i2c.readfrom_mem(MPU, 0x3B, 14)

    # Messwerte auslesen
    ax, ay, az, temp, gx, gy, gz = struct.unpack(">7h", data)

    # Werte umrechnen
    ax = ax / 16384
    ay = ay / 16384
    az = az / 16384

    gx = gx / 131
    gy = gy / 131
    gz = gz / 131

    # Ergebnisse anzeigen
    print("----------------------")
    print("Beschleunigung (g):")
    print("X:", round(ax, 2), "Y:", round(ay, 2), "Z:", round(az, 2))

    print("Gyroskop (Grad/s):")
    print("X:", round(gx, 2), "Y:", round(gy, 2), "Z:", round(gz, 2))

    time.sleep_ms(300)