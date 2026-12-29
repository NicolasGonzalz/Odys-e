"""Les allures : comment les pieds tournent, et ce que fait le corps pendant ce temps."""
from dataclasses import dataclass
from math import pi, sin


@dataclass
class Gait:
    period: float   # secondes par foulée
    reach: float    # course du pied posé, en hauteurs de hanche
    contact: float  # part de la foulée où il est posé
    lift: float     # hauteur du pied qui repasse
    phases: dict    # patte -> instant où elle se pose (0 à 1)

    def speed(self, scale):
        """m/s au sol sans que les pieds glissent."""
        return round(self.reach * scale / (self.contact * self.period), 3)


WALK = {"ar_L": 0.0, "av_L": 0.22, "ar_R": 0.5, "av_R": 0.72}
TROT = {"ar_L": 0.0, "av_R": 0.03, "ar_R": 0.5, "av_L": 0.53}
GALLOP = {"ar_L": 0.0, "ar_R": 0.09, "av_L": 0.40, "av_R": 0.52}
BOUND = {"ar_L": 0.0, "ar_R": 0.03, "av_L": 0.46, "av_R": 0.58}


def wave(t, period, late=0.0):
    return sin(2 * pi * (t / period - late))


def sway(name, amount, period, late=0.0):
    return lambda t: {name: amount * wave(t, period, late)}


def feet(gait, tiptoe=26, shift=None):
    """Pied posé : il recule à vitesse constante ; levé : il repasse devant, plié."""
    shift = shift or {}

    def move(t):
        values = {}
        for leg, start in gait.phases.items():
            phase = (t / gait.period - start) % 1.0
            x, z, pitch = _foot(gait, phase, tiptoe)
            values.update({f"pied_{leg}.x": x + shift.get(leg[:2], 0), f"pied_{leg}.z": z, f"pied_{leg}.pitch": pitch})
        return values
    return move


def _foot(gait, phase, tiptoe):
    if phase < gait.contact:
        k = phase / gait.contact
        leaving = max(0.0, (k - 0.6) / 0.4)
        return gait.reach * (0.5 - k), 0.0, tiptoe * leaving ** 2
    k = (phase - gait.contact) / (1 - gait.contact)
    eased = k * k * (3 - 2 * k)
    return gait.reach * (eased - 0.5), gait.lift * sin(pi * k) ** 1.1, tiptoe * (1 - k) ** 1.5 + 1.6 * tiptoe * sin(pi * k) * (1 - k) - 6 * k * sin(pi * k)


def footfalls(gait):
    """Instants des pas, pour les sons."""
    return sorted(round(start * gait.period, 3) for start in gait.phases.values())
