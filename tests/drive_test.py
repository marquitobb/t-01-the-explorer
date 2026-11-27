# Prueba de manejo sin control: el robot hace una secuencia de movimientos.
# Servos en GPIO 5 (izquierdo) y 6 (derecho), rojo a 5V, cafe a G.
# Usa la misma logica de traccion que firmware/drive.py.
# Ctrl+C lo detiene en cualquier momento (ambos servos quedan en neutro).
#
# Pon el robot levantado (orugas al aire) la primera vez, para revisar
# que cada oruga gire hacia donde debe sin que salga corriendo.
from machine import Pin, PWM
import time

SERVO_LEFT = 5
SERVO_RIGHT = 6
# Copia aqui los neutros que encontraste con spin_test.py
LEFT_NEUTRAL = 1535
RIGHT_NEUTRAL = 1505
MAX_OFFSET = 200

left = PWM(Pin(SERVO_LEFT), freq=50)
right = PWM(Pin(SERVO_RIGHT), freq=50)


def clamp(v):
    return max(-100, min(100, v))


def amap(x, a, b, c, d):
    return int((x - a) * (d - c) / (b - a)) + c


def drive(throttle, turn):
    l = clamp(throttle + turn)
    r = clamp(throttle - turn)
    left.duty_ns((LEFT_NEUTRAL + amap(l, -100, 100, -MAX_OFFSET, MAX_OFFSET)) * 1000)
    right.duty_ns((RIGHT_NEUTRAL + amap(r, -100, 100, MAX_OFFSET, -MAX_OFFSET)) * 1000)


SEQUENCE = (
    ("quieto", 0, 0, 2),
    ("adelante", 60, 0, 3),
    ("quieto", 0, 0, 1),
    ("atras", -60, 0, 3),
    ("quieto", 0, 0, 1),
    ("pivote derecha", 0, 60, 2),
    ("quieto", 0, 0, 1),
    ("pivote izquierda", 0, -60, 2),
    ("quieto", 0, 0, 1),
    ("curva adelante-derecha", 60, 30, 3),
    ("quieto", 0, 0, 1),
)

try:
    for name, throttle, turn, secs in SEQUENCE:
        print("{:<24} throttle={:>4} turn={:>4}  ({} s)".format(name, throttle, turn, secs))
        drive(throttle, turn)
        time.sleep(secs)
finally:
    drive(0, 0)
    time.sleep_ms(200)
    left.deinit()
    right.deinit()
    print("listo")
