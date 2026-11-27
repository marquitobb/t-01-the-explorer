# Prueba de giro continuo: confirma que el servo da vueltas completas (360).
# Gira 10 s en un sentido, se detiene, gira 10 s en el otro y se detiene.
# Ctrl+C lo detiene en cualquier momento (el servo queda en neutro).
# Senal en GPIO 5, rojo a 5V, cafe a G.
from machine import Pin, PWM
import time

SERVO_PIN = 5
NEUTRAL_US = 1500   # si en "quieto" se mueve un poco, ajusta este valor (ej. 1535)
SPEED_US = 300      # que tanto se aleja del neutro (300 = rapido)
SPIN_S = 10         # segundos girando en cada sentido

servo = PWM(Pin(SERVO_PIN), freq=50)


def pulse(us):
    servo.duty_ns(us * 1000)


try:
    for label, us, secs in (
        ("quieto", NEUTRAL_US, 2),
        ("girando sentido A", NEUTRAL_US + SPEED_US, SPIN_S),
        ("quieto", NEUTRAL_US, 2),
        ("girando sentido B", NEUTRAL_US - SPEED_US, SPIN_S),
        ("quieto", NEUTRAL_US, 2),
    ):
        print(label, "({} us, {} s)".format(us, secs))
        pulse(us)
        time.sleep(secs)
finally:
    pulse(NEUTRAL_US)
    time.sleep_ms(200)
    servo.deinit()
    print("listo")
