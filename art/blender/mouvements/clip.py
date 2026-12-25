"""Un mouvement : des poses clés, reliées en douceur, et des mouvements réguliers par-dessus (souffle, recul)."""
from dataclasses import dataclass, field

FPS = 30

EASES = {
    "doux": lambda t: t * t * (3 - 2 * t),
    "frappe": lambda t: t ** 3,             # part lentement, arrive à pleine vitesse
    "freine": lambda t: 1 - (1 - t) ** 3,   # part d'un coup, se pose
    "droit": lambda t: t,
}


@dataclass
class Clip:
    name: str
    seconds: float
    keys: list                                  # [(instant, allure, {réglage: valeur})…]
    loop: bool = False
    speed: float = 0.0                          # m/s au sol, pour les pas en boucle
    events: dict = field(default_factory=dict)  # nom -> instant (s) ou [instants]
    moves: list = field(default_factory=list)   # fonctions instant -> {réglage: ajout}

    def at(self, t):
        values = {name: _between(track, t) for name, track in self._tracks().items()}
        for move in self.moves:
            for name, extra in move(t).items():
                values[name] = values.get(name, 0) + extra
        return values

    def frames(self):
        return round(self.seconds * FPS)

    def _tracks(self):
        if not hasattr(self, "_cache"):
            self._cache = {}
            for instant, ease, pose in self.keys:
                for name, value in pose.items():
                    self._cache.setdefault(name, []).append((instant, ease, value))
        return self._cache


def _between(track, t):
    """Un réglage absent d'une pose clé passe tout droit à la suivante qui le donne."""
    if t <= track[0][0]:
        return track[0][2]
    for (t0, _e, v0), (t1, ease, v1) in zip(track, track[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * EASES[ease]((t - t0) / (t1 - t0))
    return track[-1][2]
