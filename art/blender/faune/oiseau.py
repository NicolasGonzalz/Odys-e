"""Les mouvements d'un oiseau. Ses deux jeux d'ailes (pliées, ouvertes) alternent : `AILES` dit lequel montrer."""
from math import pi, sin

from allures import sway, wave
from clip import Clip
from quadrupede import part

AILES = {"envol": "ouvertes", "vol": "ouvertes", "plane": "ouvertes", "atterrit": "ouvertes", "tombe": "ouvertes"}
FLYING = part(corps=dict(pitch=28), cou=dict(pitch=34), tete=dict(pitch=-40), queue=dict(pitch=-4), pattes=dict(corps=1, repli=74))
STILL = {**{f"{bone}.{axis}": 0 for bone in ("corps", "cou", "tete", "bec_bas", "queue") for axis in ("pitch", "yaw", "roll")},
         "corps.x": 0, "corps.y": 0, "corps.z": 0, "ailes.haut_1": 0, "ailes.haut_2": 0, "ailes.haut_3": 0, "ailes.arriere": 0,
         "pied_R.x": 0, "pied_R.z": 0, "pied_L.x": 0, "pied_L.z": 0, "pattes.corps": 0, "pattes.repli": 0}


def pose(*parts, **groups):
    values = dict(STILL)
    for other in parts:
        values.update(other)
    return {**values, **part(**groups)}


def flap(period, amount, late=0.0):
    """Le battement : l'aile descend tendue, remonte pliée ; le bout suit avec du retard."""
    def move(t):
        down, trail, tip = wave(t, period, late), wave(t, period, late + 0.10), wave(t, period, late + 0.19)
        return {"ailes.haut_1": amount * down, "ailes.haut_2": amount * 0.62 * trail - 0.30 * amount * max(0.0, wave(t, period, late - 0.22)), "ailes.haut_3": amount * 0.55 * tip,
                "ailes.arriere": 9 * max(0.0, wave(t, period, late - 0.22)), "corps.z": -0.10 * wave(t, period, late + 0.06), "corps.pitch": 5 * wave(t, period, late + 0.2)}
    return move


class Oiseau:
    def __init__(self, spec, body):
        self.spec, self.body = spec, body

    def clips(self):
        return [self.idle(), self.alert(), self.peck(), self.hop(), self.take_off(), self.fly(), self.glide(), self.land(), self.fall(), self.death()]

    def idle(self):
        """La tête va par à-coups, comme chez tous les oiseaux."""
        looks = [(0, 0, 0), (0.9, 38, 4), (1.7, 30, -6), (2.4, -20, 8), (3.3, -44, 0), (4.0, -10, 10)]
        keys = [(0, "droit", pose())]
        for (t, yaw, pitch), (_t, before, tilt) in zip(looks[1:], looks):
            keys += [(t, "droit", pose(tete=dict(yaw=before, pitch=tilt))), (t + 0.10, "freine", pose(tete=dict(yaw=yaw, pitch=pitch)))]
        keys += [(4.8, "droit", keys[-1][2]), (4.9, "freine", pose()), (5.0, "droit", pose())]
        return Clip("repos", 5.0, keys, loop=True, moves=[sway("corps.pitch", 2.4, 2.5), sway("queue.pitch", 2.5, 1.25)])

    def alert(self):
        up = pose(corps=dict(pitch=-18, z=0.02), cou=dict(pitch=-14), tete=dict(pitch=20))
        side = {**up, "tete.yaw": 40}
        return Clip("alerte", 2.0, [(0, "droit", up), (0.9, "droit", up), (1.0, "freine", side), (1.8, "droit", side), (1.9, "freine", up), (2.0, "droit", up)], loop=True, moves=[sway("queue.pitch", 5, 0.5)])

    def peck(self):
        down = self._beak_down()
        up = pose(corps=dict(pitch=24, z=-0.04), cou=dict(pitch=18), tete=dict(pitch=-6))
        jab = {**down, "cou.pitch": down["cou.pitch"] - 14, "bec_bas.pitch": 14}
        keys = [(0, "doux", up), (0.35, "doux", up), (0.50, "frappe", down), (0.62, "droit", jab), (0.72, "frappe", down), (0.84, "droit", jab), (0.94, "frappe", down), (1.25, "doux", up), (2.4, "doux", up)]
        return Clip("broute", 2.4, keys, loop=True, events={"picore": [0.5, 0.72, 0.94]}, moves=[sway("tete.yaw", 8, 2.4)])

    def _beak_down(self):
        """Penché juste assez pour que le bec touche le sol."""
        low, high = 0.0, 1.5
        for _ in range(16):
            k = (low + high) / 2
            values = pose(corps=dict(pitch=2 * self.spec["penche"] * k, z=-0.12), cou=dict(pitch=52 * k), tete=dict(pitch=22 * k), queue=dict(pitch=-8))
            low, high = (k, high) if self.body.lowest_beak(values) > 0.03 else (low, k)
        return values

    def hop(self):
        """Petits bonds à pieds joints."""
        period, reach = 0.42, 0.9

        def move(t):
            k = t / period
            air = max(0.0, sin(pi * (k - 0.3) / 0.7)) if k > 0.3 else 0.0
            crouch = -0.16 * sin(pi * k / 0.3) if k < 0.3 else 0.0
            x = reach * (0.5 - k / 0.3) * 0.5 if k < 0.3 else reach * 0.5 * ((k - 0.3) / 0.7 - 0.5)
            foot = {f"pied_{side}.{axis}": value for side in "RL" for axis, value in (("x", x), ("z", 0.42 * air))}
            return {**foot, "corps.z": crouch + 0.44 * air, "corps.pitch": 12 * sin(2 * pi * k), "tete.pitch": -6 * sin(2 * pi * k), "queue.pitch": -7 * air}
        speed = round(reach * 0.5 * self.body.scale / (0.3 * period), 3)
        return Clip("marche", period, [(0, "droit", pose())], loop=True, speed=speed, events={"pas": [0.0]}, moves=[move])

    # --- En vol ------------------------------------------------------------------------------------
    def _beat(self):
        return self.spec["battement"]

    def take_off(self):
        """Il s'accroupit, saute et bat fort des ailes ; le jeu l'élève pendant ce temps."""
        beat = self._beat() * 0.8
        crouch = pose(corps=dict(z=-0.30, pitch=-8), cou=dict(pitch=10))
        jump = pose(corps=dict(z=0.10, pitch=-52), cou=dict(pitch=16), tete=dict(pitch=10), pattes=dict(corps=0.3, repli=20))
        away = pose(FLYING, corps=dict(pitch=-12))
        seconds = round(0.16 + 3 * beat, 3)
        strong = flap(beat, 46, 0.25)
        return Clip("envol", seconds, [(0, "doux", pose()), (0.12, "freine", crouch), (0.24, "freine", jump), (seconds, "doux", away)], events={"envol": 0.14},
                    moves=[lambda t: part(ailes=dict(haut_1=26 * max(0.0, 1 - t / seconds))) if t > 0.12 else {}, lambda t: strong(t - 0.16) if t > 0.12 else part(ailes=dict(haut_1=12 + 230 * t, haut_2=8 + 100 * t, arriere=max(0.0, 58 - 480 * t)))])

    def fly(self):
        beat = self._beat()
        return Clip("vol", beat, [(0, "droit", pose(FLYING))], loop=True, speed=self.spec["vitesse"], events={"aile": [round(beat * 0.3, 3)]}, moves=[flap(beat, self.spec["ampleur"], 0.0)])

    def glide(self):
        spread = pose(FLYING, corps=dict(pitch=22), ailes=dict(haut_1=9, haut_2=-3, haut_3=5), queue=dict(pitch=2))
        return Clip("plane", 4.0, [(0, "droit", spread)], loop=True, speed=self.spec["vitesse"] * 0.9, moves=[
            sway("corps.roll", 7, 4.0), sway("queue.roll", -9, 4.0, 0.05), sway("ailes.haut_3", 3, 1.0), sway("ailes.haut_2", 1.5, 2.0), sway("tete.yaw", 14, 4.0, 0.3)])

    def land(self):
        """Il se cabre, freine des ailes, tend les pattes."""
        beat = self._beat() * 0.85
        flare = pose(corps=dict(pitch=-68), cou=dict(pitch=22), tete=dict(pitch=16), queue=dict(pitch=22), pattes=dict(corps=1, repli=-22))
        touch = pose(corps=dict(pitch=-20, z=-0.20), pattes=dict(corps=0), ailes=dict(arriere=16, haut_1=14))
        seconds = round(2.5 * beat + 0.22, 3)
        brake = flap(beat, 38, 0.0)
        return Clip("atterrit", seconds, [(0, "doux", pose(FLYING)), (seconds * 0.45, "doux", flare), (seconds * 0.8, "doux", touch), (seconds, "doux", pose(ailes=dict(arriere=58, haut_1=4)))],
                    events={"aile": [round(beat * 0.3, 3), round(beat * 1.3, 3)], "pas": [round(seconds * 0.8, 3)]}, moves=[lambda t: part(ailes=dict(haut_1=24 * t / seconds)) if t < seconds * 0.8 else {}, lambda t: brake(t) if t < seconds * 0.8 else {}])

    # --- Mort --------------------------------------------------------------------------------------
    def fall(self):
        """Touché en vol : il tombe en vrille, ailes en désordre."""
        limp = pose(corps=dict(pitch=96), cou=dict(pitch=20), ailes=dict(haut_1=48, haut_2=30, haut_3=24, arriere=16), pattes=dict(corps=1, repli=30))
        return Clip("tombe", 0.7, [(0, "droit", limp)], loop=True, moves=[lambda t: {"corps.yaw": 360 * t / 0.7}, sway("corps.roll", 30, 0.7), sway("ailes.haut_2", 14, 0.35), sway("ailes.haut_3", 16, 0.35, 0.2)])

    def death(self):
        low = self.spec["flanc"] - self.body.middle.z / self.body.scale
        side = pose(corps=dict(roll=164, z=low, pitch=-24), cou=dict(pitch=14, yaw=18), tete=dict(pitch=10, yaw=24), bec_bas=dict(pitch=10), queue=dict(pitch=-6), pattes=dict(corps=1, repli=34))
        stagger = pose(corps=dict(roll=40, z=-0.25, pitch=20), cou=dict(pitch=-10), bec_bas=dict(pitch=16))
        return Clip("mort", 1.2, [(0, "doux", pose()), (0.15, "freine", stagger), (0.45, "frappe", side), (0.55, "freine", {**side, "corps.z": low + 0.10}), (0.68, "frappe", side), (1.2, "droit", side)],
                    events={"touche": 0.0, "tombe": 0.45})
