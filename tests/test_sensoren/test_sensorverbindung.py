from machine import Pin, I2C

# I2C-Verbindung initialisieren
# GPIO 21 = SDA
# GPIO 22 = SCL

i2c = I2C(
    0,
    sda=Pin(21),
    scl=Pin(22),
    freq=100000
)

# Verfügbare I2C-Geräte suchen
devices = i2c.scan()

print("I2C-SCAN GESTARTET")

if devices:
    print("Gefundene Geräte:")

    for device in devices:
        print("Adresse:", hex(device))
else:
    print("Keine I2C-Geräte gefunden!")