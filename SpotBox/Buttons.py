import RPi.GPIO as GPIO
import logging

GPIO.setmode(GPIO.BCM)

# GPIO.setup(16, GPIO.IN, pull_up_down=GPIO.PUD_UP)
# GPIO.setup(20, GPIO.IN, pull_up_down=GPIO.PUD_UP)
# GPIO.setup(21, GPIO.IN, pull_up_down=GPIO.PUD_UP)

# These are the physical pins for the BCM GPIOs used by keypad.py.
PIN_KEY_1 = 13 # GPIO13
PIN_KEY_2 = 6 # GPIO6
PIN_KEY_3 = 26 # GPIO26
PIN_KEY_4 = 19 # GPIO19
KEY_PINS = [
    # PIN_KEY_1,
    PIN_KEY_2,
    PIN_KEY_3,
    PIN_KEY_4
]
for pin in KEY_PINS:
    GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)

class Buttons:
    def __init__(self, mpd, spotify):
        self.mpd = mpd
        self.spotify = spotify

        self._registerButtonForShutdown()

    def _registerButtonForShutdown(self):
        # GPIO.add_event_detect(16, GPIO.BOTH, callback=self.callbackButtonEvent, bouncetime=200)
        # GPIO.add_event_detect(20, GPIO.BOTH, callback=self.callbackButtonEvent, bouncetime=200)
        # GPIO.add_event_detect(21, GPIO.BOTH, callback=self.callbackButtonEvent, bouncetime=200)
        for pin in KEY_PINS:
            GPIO.add_event_detect(pin, GPIO.BOTH, callback=self.callbackButtonEvent, bouncetime=200)

    def callbackButtonEvent(self, pin):
        if GPIO.input(pin) == 0:
            logging.info("Button pressed: " + "Prev" if pin == PIN_KEY_2 else "Play/Pause" if PIN_KEY_3 else "Next")

        if GPIO.input(PIN_KEY_2) == 0:
            self.mpd.previous()
            # self.spotify.previous()
        if GPIO.input(PIN_KEY_3) == 0:
            self.mpd.playPause()
            # self.spotify.playPause()
        if GPIO.input(PIN_KEY_4) == 0:
            self.mpd.next()
            # self.spotify.next()
