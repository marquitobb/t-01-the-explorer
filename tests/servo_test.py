# Prueba para saber si un servo es de 360 (rotacion continua) o de 180.
# MicroPython en ESP32-C3 Super Mini. Senal del servo en GPIO 5, rojo a 5V, cafe a G.
#
#   360: en 1500 us se queda quieto (o casi), en 2000/1000 gira rapido sin parar en cada sentido.
#   180: en 2000/1000 salta a un extremo (~90 grados) y se queda fijo; nunca da vueltas completas.
from machine import Pin, PWM
import time

SERVO_PIN = 5

servo = PWM(Pin(SERVO_PIN), freq=50)

try:
    for us, desc in (
        (1500, "centro / quieto"),
        (2000, "extremo / giro sentido A"),
        (1500, "centro / quieto"),
        (1000, "extremo / giro sentido B"),
        (1500, "centro / quieto"),
    ):
        print("pulso", us, "us ->", desc)
        servo.duty_ns(us * 1000)
        time.sleep(4)
finally:
    servo.deinit()
    print("listo")
