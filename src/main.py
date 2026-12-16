# main.py - Integration: Sensorik -> Logik -> Ausgabe
# Taster: kurz = Kalibrieren (aufrecht sitzen), lang = Pause an/aus
import time

from machine import I2C, Pin

import config
from sensors import SensorArray
from logic import PostureLogic
from outputs import make_display, Actuators, Button


def main():
    i2c = I2C(config.I2C_ID, sda=Pin(config.PIN_SDA), scl=Pin(config.PIN_SCL),
              freq=config.I2C_FREQ)
    print("I2C-Geraete:", [hex(a) for a in i2c.scan()])

    display = make_display(i2c)
    act = Actuators()
    button = Button(config.PIN_BUTTON)
    sensors = SensorArray(i2c)
    logic = PostureLogic()

    try:
        display.message("Starte...", "Sensoren init")
        print("Sensoren ok:", sensors.init())

        display.message("Nicht bewegen!", "Gyro-Kalibr.")
        sensors.calibrate_gyro()

        for _ in range(25):                       # Filter einschwingen lassen
            sensors.update()
            time.sleep_ms(config.LOOP_MS)
        display.message("Aufrecht sitzen", "Taste kurz = Kal.")

        last_disp = time.ticks_ms()
        last_log = last_disp
        while True:
            t0 = time.ticks_ms()

            sensors.update()                                         # Modul 1
            ev = button.poll()
            if ev == "short":                                        # Kalibrieren
                logic.calibrate(sensors.angle, sensors.ok)
                print("Kalibriert:", ["%.1f" % p for p in sensors.angle])
            elif ev == "long":                                       # Pause an/aus
                logic.toggle_pause()
                print("Pause:", logic.paused)
            state = logic.evaluate(sensors.angle, sensors.ok, t0)    # Modul 2
            act.update(state, t0)                                    # Modul 3

            if time.ticks_diff(t0, last_disp) >= config.DISPLAY_MS:
                display.show(state, logic.max_dev, logic.max_seg, logic.bad_seconds,
                             sensors.active_count(), sensors.n)
                last_disp = t0

            if time.ticks_diff(t0, last_log) >= 1000:                # Terminal-Ausgabe
                print(state, ["%.1f" % p for p in sensors.angle],
                      "dev=%.1f seg=%.1f t=%ds" % (logic.max_dev, logic.max_seg,
                                                   int(logic.bad_seconds)))
                last_log = t0

            used = time.ticks_diff(time.ticks_ms(), t0)
            if used < config.LOOP_MS:
                time.sleep_ms(config.LOOP_MS - used)
    finally:
        act.off()


main()