# main.py - Integration: Sensoren -> Processing -> Output
# Taster: kurz = Kalibrieren (aufrecht sitzen), lang = Pause an/aus
import time

from machine import I2C, Pin

import config
from Sensoren.sensor_einlesen import MPU6050
from Processing.kalibrierung import gyro_offset_messen
from Processing.winkel import WinkelFilter
from Processing.haltungs_auswertung import PostureLogic
from output.display import make_display
from output.vibration import Actuators
from output.taster import Button


def winkel_aktualisieren(sensoren, filter_liste, dt):
    """Jeden Sensor einmal auslesen und seinen Winkel neu berechnen."""
    for sensor, filt in zip(sensoren, filter_liste):
        if not sensor.ok:
            continue
        messung = sensor.lesen()
        if messung is not None:
            beschleunigung, drehrate = messung
            filt.aktualisieren(beschleunigung, drehrate, dt)


def main():
    i2c = I2C(config.I2C_ID, sda=Pin(config.PIN_SDA), scl=Pin(config.PIN_SCL),
              freq=config.I2C_FREQ)
    print("I2C-Geraete:", [hex(a) for a in i2c.scan()])

    display = make_display(i2c)
    act = Actuators()
    button = Button(config.PIN_BUTTON)
    logic = PostureLogic()

    # Pro Sensor: ein MPU6050 (Hardware) und ein WinkelFilter (Berechnung)
    sensoren = [MPU6050(i2c, adresse) for adresse in config.SENSOR_ADDRS]
    filter_liste = [WinkelFilter() for _ in sensoren]

    def winkel():
        return [f.winkel for f in filter_liste]

    def sensor_ok():
        return [s.ok for s in sensoren]

    try:
        # --- 1. Sensoren starten ---
        display.message("Starte...", "Sensoren init")
        for sensor in sensoren:
            sensor.starten()
        print("Sensoren ok:", sensor_ok())

        # --- 2. Gyro-Offset messen ---
        display.message("Nicht bewegen!", "Gyro-Kalibr.")
        for sensor, filt in zip(sensoren, filter_liste):
            if sensor.ok:
                offset = gyro_offset_messen(sensor)
                if offset is not None:
                    filt.gyro_offset = offset

        # --- 3. Filter einschwingen lassen ---
        t_letzte = time.ticks_us()
        for _ in range(25):
            jetzt = time.ticks_us()
            winkel_aktualisieren(sensoren, filter_liste,
                                 time.ticks_diff(jetzt, t_letzte) / 1e6)
            t_letzte = jetzt
            time.sleep_ms(config.LOOP_MS)
        display.message("Aufrecht sitzen", "Taste kurz = Kal.")

        # --- 4. Hauptschleife ---
        last_disp = time.ticks_ms()
        last_log = last_disp
        while True:
            t0 = time.ticks_ms()

            # Sensoren: auslesen + Winkel berechnen
            jetzt = time.ticks_us()
            winkel_aktualisieren(sensoren, filter_liste,
                                 time.ticks_diff(jetzt, t_letzte) / 1e6)
            t_letzte = jetzt

            # Taster
            ev = button.poll()
            if ev == "short":                                        # Kalibrieren
                logic.calibrate(winkel(), sensor_ok())
                print("Kalibriert:", ["%.1f" % w for w in winkel()])
            elif ev == "long":                                       # Pause an/aus
                logic.toggle_pause()
                print("Pause:", logic.paused)

            # Processing: Haltung bewerten
            state = logic.evaluate(winkel(), sensor_ok(), t0)

            # Output: Vibration, Display, Terminal
            act.update(state, t0)

            if time.ticks_diff(t0, last_disp) >= config.DISPLAY_MS:
                aktiv = sum(1 for ok in sensor_ok() if ok)
                display.show(state, logic.max_dev, logic.max_seg, logic.bad_seconds,
                             aktiv, len(sensoren))
                last_disp = t0

            if time.ticks_diff(t0, last_log) >= 1000:
                print(state, ["%.1f" % w for w in winkel()],
                      "dev=%.1f seg=%.1f t=%ds" % (logic.max_dev, logic.max_seg,
                                                   int(logic.bad_seconds)))
                last_log = t0

            used = time.ticks_diff(time.ticks_ms(), t0)
            if used < config.LOOP_MS:
                time.sleep_ms(config.LOOP_MS - used)
    finally:
        act.off()


main()
