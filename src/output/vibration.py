# vibration.py - MODUL 3: Vibrationsmotor (und optional Buzzer)
from machine import Pin, PWM

import config
from Processing.haltungs_auswertung import ALARM


class Actuators:
    def __init__(self):
        self.motor = PWM(Pin(config.PIN_MOTOR), freq=200)
        self.buzzer = None
        if config.PIN_BUZZER is not None:
            self.buzzer = PWM(Pin(config.PIN_BUZZER), freq=2000)
        self.off()
 
    def off(self):
        self.motor.duty_u16(0)
        if self.buzzer:
            self.buzzer.duty_u16(0)
 
    def update(self, state, now_ms):
        """Nicht blockierend: im ALARM pulsiert der Motor (300 ms an, 700 ms aus)."""
        if state == ALARM and (now_ms % 1000) < 300:
            self.motor.duty_u16(config.MOTOR_DUTY)
            if self.buzzer:
                self.buzzer.duty_u16(32768 if config.USE_BUZZER else 0)
        else:
            self.off()
