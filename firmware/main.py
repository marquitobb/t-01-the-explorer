# T-01 The Explorer: firmware del robot en MicroPython.
# Recibe por ESP-NOW paquetes de 3 bytes: int8 throttle, int8 turn, uint8 flags
# (throttle y turn de -100 a 100), en el canal Wi-Fi 6.
import struct
import time

import espnow
import network
from machine import I2C, Pin

import config
from drive import Drive
from eyes import Eyes

PACKET_FMT = "bbB"
PACKET_LEN = struct.calcsize(PACKET_FMT)  # 3


def setup_espnow():
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    sta.disconnect()
    sta.config(channel=config.ESPNOW_CHANNEL)
    e = espnow.ESPNow()
    e.active(True)
    return e


def setup_eyes():
    try:
        i2c = I2C(
            0, sda=Pin(config.SDA_PIN), scl=Pin(config.SCL_PIN), freq=config.I2C_FREQ
        )
        return Eyes(i2c)
    except OSError as err:
        # Sin pantalla el robot sigue funcionando
        print("OLED no encontrado:", err)
        return None


def main():
    drive = Drive()
    eyes = setup_eyes()
    e = setup_espnow()
    print("Robot ready")

    last_rx = time.ticks_ms()
    try:
        while True:
            # Procesa todos los paquetes pendientes sin bloquear
            while True:
                mac, msg = e.recv(0)
                if msg is None:
                    break
                if len(msg) != PACKET_LEN:
                    continue
                throttle, turn, flags = struct.unpack(PACKET_FMT, msg)
                drive.drive(throttle, turn)
                last_rx = time.ticks_ms()

            # Failsafe: si se pierde el control, se detiene
            if (
                config.FAILSAFE_MS
                and (drive.throttle or drive.turn)
                and time.ticks_diff(time.ticks_ms(), last_rx) > config.FAILSAFE_MS
            ):
                drive.stop()

            if eyes:
                eyes.update(drive.throttle, drive.turn)
            else:
                time.sleep_ms(10)
    finally:
        drive.stop()


main()
