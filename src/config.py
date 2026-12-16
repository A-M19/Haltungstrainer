# config.py - zentrale Einstellungen (Pins, Adressen, Achsen, Schwellwerte)
# =====================================================================
# Gemessen wird EINE Bewegung: Vorbeugen / Zuruecklehnen (eine Ebene).
# Pro Sensor entsteht genau ein Winkel. Links/rechts und hoch/runter
# werden nicht ausgewertet.
#
# PINBELEGUNG ESP32 DevKit V1
#   GPIO21  SDA   -> MPU6050 SDA (und OLED SDA, sobald vorhanden)
#   GPIO22  SCL   -> MPU6050 SCL (und OLED SCL)
#   GPIO25  Motor -> 1 kOhm -> Basis NPN (Kollektor an Motor -, Emitter GND)
#   GPIO27  Taster gegen GND (interner Pull-up)
#   3V3     VCC der Sensoren, Motor (+); GND gemeinsame Masse
#
# BEDIENUNG: Taster kurz = Kalibrieren (aufrecht sitzen), lang = Pause an/aus
# =====================================================================

# --- Ausbaustufe: hier umstellen, wenn Hardware dazukommt ---
USE_OLED = False                 # True, sobald das Display angeschlossen ist

# I2C-Adresse je Sensor (kein Multiplexer: beide MPU6050 parallel an SDA/SCL)
#   Sensor 1 "oben":  AD0 an GND -> 0x68
#   Sensor 2 "unten": AD0 an 3V3 -> 0x69
SENSOR_ADDRS = (0x68, 0x69)
# SENSOR_ADDRS = (0x68,)                          # nur 1 Sensor
SENSOR_NAMES = ("oben", "unten")                  # nur zur Orientierung (Position am Ruecken)

# --- Achsen: Montage des Sensors am Ruecken (fuer ALLE Sensoren gleich) ---
# Die Ebene "vorne/hinten" wird von zwei Achsen aufgespannt. Die dritte Achse
# (links/rechts) wird nur vom Gyro genutzt und nicht ausgewertet.
AXIS_UP = "x"                    # Achse entlang der Wirbelsaeule ("x", "y" oder "z")
AXIS_FWD = "z"                   # Achse vom Ruecken weg (nach vorne/hinten)
SIGN_UP = 1                      # -1, falls die Achse nach UNTEN zeigt (aufrecht: ca. -1 g)
SIGN_FWD = 1                     # -1, damit "Vorbeugen" einen positiven Winkel ergibt
# Gyro-Vorzeichen: Sensor ruhig vorbeugen. Steigt der Winkel und zeigt die
# Drehrate (tools/test_sensoren.py, Spalte w) positive Werte -> 1, sonst -1.
GYRO_SIGN = 1

# --- I2C ---
PIN_SDA = 21
PIN_SCL = 22
I2C_ID = 0
I2C_FREQ = 100_000
OLED_ADDR = 0x3C

# --- Aktorik / Bedienung ---
PIN_MOTOR = 25
PIN_BUZZER = None                # z. B. 26, falls ein Buzzer angeschlossen ist
PIN_BUTTON = 27
USE_BUZZER = False
MOTOR_DUTY = 52000               # 0..65535; an Nennspannung des Motors anpassen
LONG_PRESS_MS = 1000             # Taster laenger gedrueckt = Pause

# --- Messung / Filter ---
MESS_INTERVALL_MS = 20           # Zeitabstand zwischen zwei Messungen in der Hauptschleife
DISPLAY_MS = 500
ALPHA = 0.98                     # Komplementaerfilter: Anteil Gyro
ACC_G_MIN = 0.8                  # nur wenn |a| in diesem Bereich liegt (in g),
ACC_G_MAX = 1.2                  # wird der Beschleunigungswinkel genutzt (Stoesse ignorieren)
GYRO_CAL_SAMPLES = 10
GYRO_KAL_INTERVALL_MS = 5        # Zeitabstand zwischen zwei Messungen bei der Gyro-Kalibrierung
SENSOR_AUFWACH_MS = 10           # Zeit, bis der MPU6050 nach dem Aufwecken bereit ist
SENSOR_MAX_ERRORS = 5

# --- Haltungsbewertung ---
WARN_ANGLE = 10.0                # Grad Abweichung von der Kalibrierung
SEGMENT_ANGLE = 8.0              # Grad Differenz benachbarter Sensoren (ab 2 Sensoren)
HYSTERESE = 2.0
ALARM_DELAY_S = 10               # zum Testen kleiner setzen (z. B. 3)