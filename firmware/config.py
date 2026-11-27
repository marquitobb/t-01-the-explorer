# Configuración del robot T-01 The Explorer (MicroPython, ESP32-C3 Super Mini)

# ---------- OLED SSD1306 (I2C) ----------
SDA_PIN = 4
SCL_PIN = 3
OLED_ADDR = 0x3C
OLED_W = 128
OLED_H = 64
I2C_FREQ = 400000

# ---------- Servos de rotación continua ----------
SERVO_LEFT = 5
SERVO_RIGHT = 6
PWM_FREQ = 50

# Pulso (µs) en el que cada servo se queda quieto.
# Ajústalos si en reposo alguna oruga se mueve sola.
LEFT_NEUTRAL = 1535
RIGHT_NEUTRAL = 1505

# Cuánto se aleja del neutro a velocidad máxima (µs)
MAX_OFFSET = 200

# ---------- ESP-NOW ----------
ESPNOW_CHANNEL = 6

# Si no llega ningún paquete del control en este tiempo, el robot se detiene.
# Pon 0 para desactivarlo (el firmware original en C++ no lo tenía).
FAILSAFE_MS = 500
