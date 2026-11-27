# T-01 The Explorer (Loropy)

Robot de orugas con ESP32-C3 Super Mini, 2 servos de rotación continua y OLED SSD1306.
El firmware está en **MicroPython**. Está portado de https://github.com/harshith-cmd/T-01-The-Explorer (licencia MIT); el original en C++ está en `reference/`.

## Estructura

```
firmware/          firmware del robot (MicroPython)
  main.py          arranque, recepción ESP-NOW y failsafe
  drive.py         tracción diferencial con los dos servos
  eyes.py          ojos animados en el OLED
  config.py        pines, neutros de servos, canal y failsafe
  util.py          clamp y map() estilo Arduino
tests/
  servo_test.py    prueba para saber si un servo es de 360° o de 180°
deploy.sh          sube el firmware a la placa
reference/arduino-original/   firmware original en C++ (solo de referencia)
```

## Pines

| Componente | Pin ESP32-C3 |
|---|---|
| OLED SDA | 4 |
| OLED SCL | 3 |
| Servo izquierdo (señal) | 5 |
| Servo derecho (señal) | 6 |
| Servos/OLED + | 5V (salida del SX1308) |
| GND | G |

## 1. Instalar MicroPython (una sola vez)

```bash
pip install esptool mpremote
ls /dev/cu.usbmodem*      # anota el puerto
# Firmware: https://micropython.org/download/ESP32_GENERIC_C3/ (versión 1.23 o más nueva)
esptool --chip esp32c3 --port /dev/cu.usbmodemXXXX erase_flash
esptool --chip esp32c3 --port /dev/cu.usbmodemXXXX write_flash -z 0x0 ESP32_GENERIC_C3-xxxx.bin
```

Si no detecta la placa: mantén BOOT, presiona RESET y suelta BOOT.

## 2. Probar un servo

```bash
mpremote run tests/servo_test.py
```

## 3. Subir el firmware del robot

```bash
chmod +x deploy.sh   # solo la primera vez
./deploy.sh
```

`main.py` arranca solo cada vez que la placa recibe energía. Para ver los mensajes usa `mpremote repl`; Ctrl+C detiene el programa y Ctrl+D lo reinicia.

## Protocolo del control (ESP-NOW)

- Canal Wi-Fi: 6.
- Paquete de 3 bytes: `int8 throttle`, `int8 turn`, `uint8 flags`. throttle y turn van de -100 a 100.
- Cualquier dirección destino funciona (broadcast o la MAC del robot).
- **Failsafe:** si no llega ningún paquete en `FAILSAFE_MS` (500 ms), el robot se detiene. El control debe enviar paquetes continuamente, por ejemplo cada 50 ms. Para desactivarlo pon `FAILSAFE_MS = 0` en `config.py`.

## Calibración

Si en reposo alguna oruga se mueve sola, ajusta `LEFT_NEUTRAL` / `RIGHT_NEUTRAL` en `firmware/config.py`, de 5 en 5 µs.

## Diferencias con el original en C++

- Failsafe nuevo (el original no lo tenía).
- Si el OLED no responde, el robot sigue funcionando sin pantalla.
- Acepta paquetes de cualquier control. El original registraba como control al primero que enviaba por broadcast.
