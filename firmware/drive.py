from machine import Pin, PWM

import config
from util import clamp, arduino_map


class Drive:
    """Tracción diferencial con dos servos de rotación continua."""

    def __init__(self):
        self.left = PWM(Pin(config.SERVO_LEFT), freq=config.PWM_FREQ)
        self.right = PWM(Pin(config.SERVO_RIGHT), freq=config.PWM_FREQ)
        self.throttle = 0
        self.turn = 0
        self.stop()

    def _write(self, left_us, right_us):
        self.left.duty_ns(left_us * 1000)
        self.right.duty_ns(right_us * 1000)

    def drive(self, throttle, turn):
        """throttle y turn van de -100 a 100."""
        self.throttle = throttle
        self.turn = turn

        left = clamp(throttle + turn, -100, 100)
        right = clamp(throttle - turn, -100, 100)

        off = config.MAX_OFFSET
        left_us = config.LEFT_NEUTRAL + arduino_map(left, -100, 100, -off, off)
        # El servo derecho va montado al revés, por eso el rango invertido
        right_us = config.RIGHT_NEUTRAL + arduino_map(right, -100, 100, off, -off)

        self._write(left_us, right_us)

    def stop(self):
        self.throttle = 0
        self.turn = 0
        self._write(config.LEFT_NEUTRAL, config.RIGHT_NEUTRAL)

    def deinit(self):
        self.stop()
        self.left.deinit()
        self.right.deinit()
