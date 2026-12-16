import time
 
from machine import Pin, PWM
 
import config
from logic import ALARM
 
 
class Display:
    def __init__(self, i2c):
        import ssd1306                       # liegt in /lib auf dem ESP32
        self.oled = ssd1306.SSD1306_I2C(128, 64, i2c, config.OLED_ADDR)
 
    def message(self, line1, line2=""):
        o = self.oled
        o.fill(0)
        o.text(line1, 0, 20)
        o.text(line2, 0, 36)
        o.show()
 
    def show(self, state, max_dev, max_seg, secs, active, total):
        o = self.oled
        o.fill(0)
        o.text("Haltungswarner", 0, 0)
        o.text("Status: " + state, 0, 14)
        o.text("Abw:  %.1f deg" % max_dev, 0, 28)
        o.text("Kruem: %.1f deg" % max_seg, 0, 38)
        o.text("Zeit: %d s" % int(secs), 0, 48)
        o.text("Sens: %d/%d" % (active, total), 0, 56)
        o.show()
 
 
class ConsoleDisplay:
    """Ersatz ohne OLED: Meldungen im Terminal."""
 
    def message(self, line1, line2=""):
        print(line1, line2)
 
    def show(self, *args):
        pass
 
 
def make_display(i2c):
    return Display(i2c) if config.USE_OLED else ConsoleDisplay()

 