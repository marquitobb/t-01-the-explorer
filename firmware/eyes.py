import random
import time

import ssd1306

import config
from util import arduino_map


class Eyes:
    """Ojos animados en el OLED que reaccionan al movimiento."""

    EYE_W = 36
    EYE_H = 36
    BLINK_H = 6
    RADIUS = 10
    LEFT_X = 32
    RIGHT_X = 96
    EYE_Y = 32
    PUPIL_R = 6

    def __init__(self, i2c):
        self.oled = ssd1306.SSD1306_I2C(
            config.OLED_W, config.OLED_H, i2c, addr=config.OLED_ADDR
        )
        self.cur_x = 0.0
        self.cur_y = 0.0
        self.target_x = 0
        self.target_y = 0
        now = time.ticks_ms()
        self.last_move = now
        self.last_blink = now

    def _round_rect(self, x, y, w, h, r, c):
        fb = self.oled
        r = min(r, w // 2, h // 2)
        fb.fill_rect(x + r, y, w - 2 * r, h, c)
        fb.fill_rect(x, y + r, w, h - 2 * r, c)
        if r > 0:
            for cx, cy in (
                (x + r, y + r),
                (x + w - r - 1, y + r),
                (x + r, y + h - r - 1),
                (x + w - r - 1, y + h - r - 1),
            ):
                fb.ellipse(cx, cy, r, r, c, True)

    def draw(self, x, y, blink):
        fb = self.oled
        fb.fill(0)
        h = self.BLINK_H if blink else self.EYE_H
        for ex in (self.LEFT_X, self.RIGHT_X):
            self._round_rect(
                int(ex - self.EYE_W // 2 + x),
                int(self.EYE_Y - h // 2 + y),
                self.EYE_W,
                h,
                self.RADIUS,
                1,
            )
            if not blink:
                fb.ellipse(
                    int(ex + x), int(self.EYE_Y + y), self.PUPIL_R, self.PUPIL_R, 0, True
                )
        fb.show()

    def update(self, throttle, turn):
        now = time.ticks_ms()

        # Cada 1.5 s elige hacia dónde mirar según el movimiento
        if time.ticks_diff(now, self.last_move) > 1500:
            if abs(throttle) > 20:
                self.target_y = arduino_map(throttle, -100, 100, 8, -8)
                self.target_x = 0
            elif abs(turn) > 20:
                self.target_x = arduino_map(turn, -100, 100, -10, 10)
                self.target_y = 0
            else:
                self.target_x = random.randint(-8, 8)
                self.target_y = random.randint(-5, 5)
            self.last_move = now

        # Movimiento suave
        self.cur_x += (self.target_x - self.cur_x) * 0.1
        self.cur_y += (self.target_y - self.cur_y) * 0.1

        # Parpadeo cada 3 s (un cuadro)
        blink = False
        if time.ticks_diff(now, self.last_blink) > 3000:
            blink = True
            self.last_blink = now

        self.draw(self.cur_x, self.cur_y, blink)
