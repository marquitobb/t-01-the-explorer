def clamp(v, lo, hi):
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def arduino_map(x, in_min, in_max, out_min, out_max):
    """Igual que map() de Arduino: división entera truncando hacia cero."""
    return int((x - in_min) * (out_max - out_min) / (in_max - in_min)) + out_min
