from machine import Pin, I2C

# I2C initialisieren
i2c = I2C(0, sda=Pin(21), scl=Pin(22), freq=100000)

# Alle angeschlossenen Geräte suchen
devices = i2c.scan()

print("Gefundene I2C-Geräte:")

for device in devices:
    print(hex(device))