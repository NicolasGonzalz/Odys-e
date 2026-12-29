"""Les outils communs des mouvements de boss : décrire une pose, balancer, trembler."""
from math import pi, sin


def part(**groups):
    """part(torse=dict(pitch=10)) -> {"torse.pitch": 10} : quelques réglages, sans toucher aux autres."""
    return {f"{bone}.{name}": value for bone, values in groups.items() for name, value in values.items()}


def still(bones, turns=("pitch", "yaw", "roll")):
    """Ces os comme au repos : la base sur laquelle toutes les poses d'un boss s'écrivent."""
    return {f"{bone}.{turn}": 0 for bone in bones for turn in turns}


def sway(name, amount, period, late=0.0):
    return lambda t: {name: amount * sin(2 * pi * (t / period - late))}


def shake(name, amount, rate, start, end):
    """Un tremblement qui monte puis s'éteint entre `start` et `end`."""
    def move(t):
        if not start < t < end:
            return {name: 0.0}
        inside = (t - start) / (end - start)
        return {name: amount * sin(2 * pi * rate * t) * min(1.0, 6 * inside, 6 * (1 - inside))}
    return move


def ramp(name, amount, start, end):
    """De 0 à `amount` à vitesse constante entre `start` et `end` : une pièce qui tourne."""
    return lambda t: {name: amount * min(1.0, max(0.0, (t - start) / (end - start)))}
