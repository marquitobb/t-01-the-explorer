# CLAUDE.md: T-01 The Explorer

Contexto del proyecto para agentes de código. Léelo antes de modificar algo.

## Qué es

Robot de orugas compacto (carcasa impresa en 3D) con ESP32-C3 Super Mini, controlado por **ESP-NOW**. Tiene dos servos de rotación continua para la tracción diferencial y un OLED SSD1306 con ojos animados que reaccionan al movimiento.

- Basado en https://github.com/harshith-cmd/T-01-The-Explorer (MIT). Los modelos 3D están en MakerWorld, Printables y Cults3D.
- El original está en C++/Arduino. **Este proyecto usa MicroPython.** El original se conserva solo como referencia en `reference/arduino-original/` y no se modifica.
- Proyecto de Marco, dentro de `loropy/`.

## Reglas para agentes

- **Nunca hacer `git commit` ni `git push`.** Marco hace los commits a mano; los cambios se dejan en el working directory.
- El código de `firmware/` y `tests/` corre en **MicroPython**, no en CPython. Ver "Restricciones de MicroPython".
- No editar `reference/arduino-original/`.
- Documentación y comentarios en español.
- Antes de cambiar la lógica de tracción, verifica que siga coincidiendo con el original (ver "Equivalencia con el original").

## Hardware

### Componentes

| Componente | Cant. | Notas |
|---|---|---|
| ESP32-C3 Super Mini (Tecneu, 4 MB) | 1 | |
| Servo de **rotación continua 360°** | 2 | Tamaño micro 9 g (≈23×12 mm). MG90S 360° o SG90 360°/FS90R. Un MG90S/SG90 normal de 180° **no sirve**. |
| OLED SSD1306 I2C 128×64, dirección 0x3C | 1 | 0.96". La versión 128×32 no sirve. |
| Batería Li-ion 3.7 V | 1 | Tipo según la carcasa (18650 o LiPo). |
| Cargador TP4056 (de preferencia con protección DW01) | 1 | |
| Elevador DC-DC SX1308 | 1 | Ajustar la salida a ~5 V **antes** de conectar. |
| Interruptor | 1 | |
| Capacitor electrolítico 470–1000 µF | 1 | Recomendado entre 5 V y GND cerca de los servos, para evitar brownouts del C3. |

### Pines (ESP32-C3 Super Mini)

| Función | GPIO |
|---|---|
| OLED SDA | 4 |
| OLED SCL | 3 |
| Servo izquierdo (señal) | 5 |
| Servo derecho (señal) | 6 |

Disposición física de la Super Mini (la serigrafía marca solo el número):
- Un lado: `5V, G, 3.3, 4, 3, 2, 1, 0`
- El otro lado: `5, 6, 7, 8, 9, 10, 20, 21`. El 5 está en la punta opuesta al 21.

### Montaje mecánico

- El soporte impreso del servo no deja que asiente con las dos orejas de montaje. Hay que **cortar una oreja** (en la prueba se cortó la del lado izquierdo) y el servo entra bien. La otra oreja se queda para atornillar.
- El segundo servo va espejado: antes de cortar, presenta el servo en su soporte para ver qué oreja estorba en ese lado.

### Energía

Batería → TP4056 (B+/B−) → interruptor → SX1308 → 5 V para el ESP32-C3, el OLED y ambos servos. Todo con tierra común.

## Estructura

```
firmware/          firmware del robot (MicroPython), se copia a la raíz de la placa
  main.py          arranque, loop principal, recepción ESP-NOW, failsafe
  drive.py         clase Drive: tracción diferencial con PWM
  eyes.py          clase Eyes: animación en el OLED
  config.py        pines, neutros de servos, canal, failsafe
  util.py          clamp() y arduino_map()
tests/
  servo_test.py    distingue un servo de 360° de uno de 180° (señal en GPIO 5)
  drive_test.py    secuencia de manejo sin control (adelante, atrás, pivotes, curva)
  spin_test.py     giro continuo 10 s por sentido; sirve para confirmar 360° y calibrar el neutro
deploy.sh          instala ssd1306 con mip y copia firmware/*.py a la placa
reference/arduino-original/   firmware original C++ (PlatformIO), solo referencia
README.md          guía de uso
```

## Entorno de desarrollo (Mac)

```bash
conda create -n t01 python=3.12 -y
conda activate t01
pip install esptool mpremote
pip install micropython-esp32-stubs   # opcional, autocompletado en VS Code
```

Python 3.12 solo se usa en las herramientas del host. La placa corre MicroPython ≥ 1.23 (firmware `ESP32_GENERIC_C3`).

### Flujo

```bash
# Instalar MicroPython (una vez)
ls /dev/cu.usbmodem*
esptool --chip esp32c3 --port /dev/cu.usbmodemXXXX erase_flash
esptool --chip esp32c3 --port /dev/cu.usbmodemXXXX write_flash -z 0x0 ESP32_GENERIC_C3-xxxx.bin

# Probar un servo
mpremote run tests/servo_test.py

# Subir el firmware del robot
./deploy.sh            # o ./deploy.sh /dev/cu.usbmodemXXXX

# Consola
mpremote repl          # Ctrl+C detiene main.py, Ctrl+D reinicia
```

Los pines de la Super Mini deben ir **soldados**; apoyados en el protoboard no hacen contacto.

Si la placa no entra en modo de grabación: mantener BOOT, presionar RESET y soltar BOOT.

## Restricciones de MicroPython

- La sintaxis equivale a Python 3.4, más f-strings y `:=`. **No** usar `match`/`case`, dataclasses, type hints complejos, `typing` ni `asyncio` avanzado.
- Usar `time.ticks_ms()` y `time.ticks_diff()` para medir tiempos, nunca restar ticks directamente.
- `framebuf` no tiene round rect ni círculos rellenos nativos. Se usan `fill_rect` y `ellipse(..., True)`; el `ellipse` requiere MicroPython ≥ 1.20.
- El driver `ssd1306` no viene en el firmware. Se instala con `mpremote mip install ssd1306` (lo hace `deploy.sh`).
- Hay memoria limitada: evita crear objetos dentro del loop principal.

## Protocolo de control (ESP-NOW)

- Canal Wi-Fi **6**. El robot opera en modo STA, sin conectarse a ninguna red.
- Paquete de **3 bytes**, formato `struct` `"bbB"`:
  - `throttle`: int8, de −100 a 100 (adelante positivo)
  - `turn`: int8, de −100 a 100
  - `flags`: uint8, reservado (el firmware actual no lo usa)
- Se aceptan paquetes de cualquier MAC y con cualquier destino. Los paquetes de otro tamaño se ignoran.
- **Failsafe:** si no llega ningún paquete en `FAILSAFE_MS` (500 ms), el robot se detiene. El control debe transmitir continuamente (~cada 50 ms). Con `FAILSAFE_MS = 0` se desactiva.

## Lógica de tracción

```
left  = clamp(throttle + turn, -100, 100)
right = clamp(throttle - turn, -100, 100)
left_us  = LEFT_NEUTRAL  + map(left,  -100, 100, -MAX_OFFSET,  MAX_OFFSET)
right_us = RIGHT_NEUTRAL + map(right, -100, 100,  MAX_OFFSET, -MAX_OFFSET)   # servo derecho espejado
```

- PWM de 50 Hz con `duty_ns(us * 1000)`.
- Neutros: `LEFT_NEUTRAL` = 1535 µs y `RIGHT_NEUTRAL` = 1505 µs. `MAX_OFFSET` = 200 µs.
- Calibración: si una oruga se mueve en reposo, ajusta su neutro en `config.py` de 5 en 5 µs.

### Equivalencia con el original

`arduino_map()` replica `map()` de Arduino: división entera truncando hacia cero. Se verificó en simulación con CPython y stubs que los pulsos que salen de `Drive.drive()` coinciden exactamente con los del C++ original para todo el rango de throttle/turn.

## Ojos (OLED)

- Dos ojos de 36×36 con radio 10, centrados en x = 32 y x = 96, y = 32. Pupilas negras de radio 6.
- Cada 1.5 s se elige a dónde mirar: con |throttle| > 20 miran arriba o abajo, con |turn| > 20 miran a los lados, y si no, a una posición aleatoria.
- Suavizado: `cur += (target - cur) * 0.1` en cada cuadro.
- Cada 3 s parpadean durante un cuadro (altura 6).
- Si el OLED no responde al arrancar, el robot sigue funcionando sin pantalla.

## Estado y pendientes

- [x] Carcasa impresa (Bambu Lab).
- [x] Firmware portado a MicroPython (verificado en simulación, **no en hardware todavía**).
- [x] Probado el MG90S que se tenía (`tests/spin_test.py`): es de **180° (posicional)**, no sirve para la tracción.
- [ ] Comprar 2 servos de 360° (pendiente). Opciones vistas en Mercado Libre: paquete de 4 o de 10 MG90S 360° de UNIT Electronics.
- [ ] Probar el firmware en el robot armado y calibrar los neutros.
- [ ] Hacer el **control** (transmisor ESP-NOW), por ejemplo otro ESP32 con joystick en MicroPython, siguiendo el protocolo de arriba. El repo original no lo incluye.
- [ ] Definir el uso de `flags` (por ejemplo, botones o modos de los ojos).
