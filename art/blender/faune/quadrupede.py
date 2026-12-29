"""Les mouvements d'un quadrupède, réglés par la fiche de son espèce (especes.py)."""
from allures import BOUND, GALLOP, TROT, WALK, Gait, feet, footfalls, sway, wave
from clip import Clip

LEGS = ("av_R", "av_L", "ar_R", "ar_L")


def part(**groups):
    """part(cou_1=dict(pitch=10)) -> {"cou_1.pitch": 10}"""
    return {f"{bone}.{name}": value for bone, values in groups.items() for name, value in values.items()}


def rest():
    """Tous les réglages à zéro : une pose clé doit les redonner tous pour y revenir."""
    bones = ("corps", "bassin", "dos", "poitrine", "cou_1", "cou_2", "tete", "machoire", "queue_1", "queue_2", "oreille_R", "oreille_L")
    values = {f"{bone}.{axis}": 0 for bone in bones for axis in ("pitch", "yaw", "roll")}
    values.update({f"corps.{axis}": 0 for axis in "xyz"})
    values.update({f"pied_{leg}.{axis}": 0 for leg in LEGS for axis in ("x", "y", "z", "pitch", "pli")})
    return {**values, "pattes.corps": 0}


def pose(*parts, **groups):
    values = rest()
    for other in parts:
        values.update(other)
    return {**values, **part(**groups)}


def ears(pitch=0, out=0):
    """Oreilles couchées en arrière (`pitch` < 0) et écartées."""
    return part(oreille_R=dict(pitch=pitch, roll=out), oreille_L=dict(pitch=pitch, roll=-out))


def neck(amount, weights):
    return {f"{bone}.pitch": amount * weight for bone, weight in zip(("cou_1", "cou_2", "tete"), weights)}


def reach_ground(body, base, weights, height=0.035):
    """La même pose, l'encolure baissée jusqu'à ce que le museau touche presque le sol."""
    low, high = 0.0, 1.6
    for _ in range(18):
        middle = (low + high) / 2
        if body.lowest_head({**base, **neck(middle, weights)}) > height:
            low = middle
        else:
            high = middle
    return {**base, **neck(low, weights)}


def flick(name, amount, at, seconds=0.22):
    """Un petit coup sec : une oreille, la queue."""
    def move(t):
        inside = (t - at) / seconds
        return {name: amount * wave(inside, 2) if 0 < inside < 1 else 0.0}
    return move


class Quadrupede:
    def __init__(self, spec, body):
        self.spec, self.body = spec, body
        self.gaits = {
            "marche": Gait(*spec["marche"], BOUND if spec.get("bondit") else WALK),
            "trot": Gait(*spec["trot"], BOUND if spec.get("bondit") else TROT),
            "course": Gait(*spec["course"], BOUND if spec.get("bondit") else GALLOP),
        }

    def clips(self):
        clips = [self.idle(), self.alert(), self.graze(), self.walk(), self.trot(), self.run(), self.hit(), self.death()]
        if self.spec.get("attaque"):
            clips.insert(6, self.attack())
        if self.spec.get("menace"):
            clips.insert(3, self.threat())
        if self.spec.get("hurle"):
            clips.insert(4, self.howl())
        return clips

    # --- Sur place ---------------------------------------------------------------------------------
    def _breath(self, period, amount=1.0):
        return [sway("corps.z", 0.006 * amount, period), sway("poitrine.pitch", 0.8 * amount, period, 0.1), sway("cou_1.pitch", -1.2 * amount, period, 0.15)]

    def idle(self):
        keys = [(0, "doux", pose()), (1.4, "doux", pose(cou_1=dict(yaw=10), tete=dict(yaw=12))), (2.6, "doux", pose(cou_1=dict(yaw=10), tete=dict(yaw=10, pitch=4))),
                (3.6, "doux", pose(cou_1=dict(yaw=-9), tete=dict(yaw=-10))), (5.0, "doux", pose(cou_1=dict(yaw=-8), tete=dict(yaw=-12, pitch=3))), (6.0, "doux", pose())]
        return Clip("repos", 6.0, keys, loop=True, moves=[*self._breath(3.0), sway("queue_1.yaw", self.spec.get("queue", 6), 2.0), sway("queue_2.yaw", self.spec.get("queue", 6), 2.0, 0.15),
                                                        flick("oreille_L.pitch", -32, 2.1), flick("oreille_R.pitch", -32, 4.3), flick("oreille_R.pitch", -26, 4.7)])

    def alert(self):
        """Tête haute, immobile, oreilles vers le bruit ; les petits se dressent."""
        if self.spec.get("se_dresse"):
            up = pose(corps=dict(pitch=-52, z=0.10, x=-0.10), cou_1=dict(pitch=10), cou_2=dict(pitch=14), tete=dict(pitch=28), queue_1=dict(pitch=46),
                      **{f"pied_{leg}": dict(x=-0.35, z=0.95, pli=-30, pitch=60) for leg in ("av_R", "av_L")})
        else:
            up = pose(ears(14), cou_1=dict(pitch=-self.spec["guet"]), cou_2=dict(pitch=-self.spec["guet"] * 0.5), tete=dict(pitch=self.spec["guet"] * 1.3), queue_1=dict(pitch=18))
        turned = {**up, "cou_1.yaw": 14, "tete.yaw": 16}
        keys = [(0, "doux", up), (1.6, "doux", up), (1.9, "freine", turned), (3.4, "doux", turned), (4.0, "freine", up)]
        return Clip("alerte", 4.0, keys, loop=True, moves=[*self._breath(2.0, 0.7), flick("oreille_L.yaw", 24, 1.0), flick("oreille_R.yaw", -24, 2.6)])

    def graze(self):
        """Broute ou flaire, le museau au ras du sol, un pas de côté de la tête puis l'autre."""
        base = pose(corps=dict(pitch=self.spec.get("plonge", 5), z=-0.02), poitrine=dict(pitch=self.spec.get("plonge", 5)), pied_av_R=dict(x=0.10), pied_av_L=dict(x=-0.08))
        down = reach_ground(self.body, base, self.spec["encolure"])
        left, right = {**down, "cou_1.yaw": 9, "tete.yaw": 6}, {**down, "cou_1.yaw": -10, "tete.yaw": -8}
        keys = [(0, "doux", down), (1.4, "doux", left), (2.0, "doux", left), (3.8, "doux", right), (4.6, "doux", right), (6.0, "doux", down)]
        chew = [sway("machoire.pitch", 5, 0.5), lambda t: {"machoire.pitch": 5}] if self.spec.get("broute") else []
        return Clip("broute", 6.0, keys, loop=True, moves=[*self._breath(3.0), *chew, sway("tete.pitch", 3.5, 1.0), sway("queue_1.yaw", 9, 1.5), flick("oreille_L.pitch", -30, 1.2),
                                                         flick("oreille_R.pitch", -30, 3.1)])

    def threat(self):
        """Prêt à bondir : bas sur les pattes, oreilles couchées, gueule entrouverte."""
        low = self._menacing()
        return Clip("menace", 2.0, [(0, "doux", low)], loop=True, events={"grogne": 0.1}, moves=[
            *self._breath(1.0, 1.4), sway("machoire.pitch", 3, 0.5), sway("tete.yaw", 5, 2.0), sway("corps.x", 0.02, 2.0), sway("queue_1.yaw", 4, 1.0)])

    def howl(self):
        up = pose(ears(-30), corps=dict(pitch=-7, z=-0.02), cou_1=dict(pitch=-26), cou_2=dict(pitch=-24), tete=dict(pitch=-28), machoire=dict(pitch=6), queue_1=dict(pitch=-8))
        cry = {**up, "machoire.pitch": 20, "tete.pitch": -34}
        keys = [(0, "doux", pose()), (0.8, "doux", up), (1.1, "doux", cry), (3.2, "doux", cry), (3.6, "doux", up), (4.4, "doux", pose())]
        return Clip("hurle", 4.4, keys, events={"hurle": 1.0}, moves=[sway("tete.pitch", 1.2, 0.4)])

    def _menacing(self):
        return pose(ears(-55, 10), corps=dict(z=-0.13, x=-0.04, pitch=3), dos=dict(pitch=-4), cou_1=dict(pitch=self.spec["menace"]), cou_2=dict(pitch=6), tete=dict(pitch=-self.spec["menace"] * 0.9),
                    machoire=dict(pitch=13), queue_1=dict(pitch=22), pied_av_R=dict(x=0.10), pied_av_L=dict(x=-0.06), pied_ar_R=dict(x=-0.10), pied_ar_L=dict(x=0.06))

    # --- Allures -----------------------------------------------------------------------------------
    def walk(self):
        if self.spec.get("bondit"):
            return self._hop("marche", 0.10, 7)
        gait = self.gaits["marche"]
        t = gait.period
        return self._gait_clip("marche", gait, 22, part(corps=dict(z=-0.025)), [
            sway("corps.z", 0.010, t / 2, 0.1), sway("bassin.yaw", 4, t, 0.05), sway("bassin.roll", 3, t, 0.3), sway("dos.yaw", -3, t, 0.05), sway("poitrine.roll", 2.5, t, 0.5),
            sway("cou_1.pitch", 3.5, t / 2, 0.25), sway("cou_2.pitch", 1.5, t / 2, 0.3), sway("tete.pitch", -4, t / 2, 0.3), sway("queue_1.yaw", 6, t), sway("queue_2.yaw", 7, t, 0.15)])

    def trot(self):
        if self.spec.get("bondit"):
            return self._hop("trot", 0.22, 11)
        gait = self.gaits["trot"]
        t = gait.period
        carried = part(corps=dict(z=-0.02), cou_1=dict(pitch=self.spec.get("trot_tete", 8)), tete=dict(pitch=-self.spec.get("trot_tete", 8)), queue_1=dict(pitch=10))
        return self._gait_clip("trot", gait, 30, carried, [
            sway("corps.z", 0.030, t / 2, 0.30), sway("bassin.yaw", 3, t, 0.05), sway("dos.yaw", -2.5, t, 0.05), sway("cou_1.pitch", -2, t / 2, 0.4), sway("tete.pitch", 2, t / 2, 0.4),
            sway("queue_1.pitch", 5, t / 2, 0.1), sway("queue_2.pitch", 6, t / 2, 0.25)])

    def run(self):
        """Le galop : le dos se ramasse quand les quatre pieds quittent le sol, puis s'étire."""
        if self.spec.get("bondit"):
            return self._hop("course", 0.34, 18)
        gait, k = self.gaits["course"], self.spec.get("galop", 1.0)
        t, tail = gait.period, self.spec.get("queue_course", 34)
        carried = {**ears(-34), **part(corps=dict(z=-0.05), cou_1=dict(pitch=self.spec["course_tete"]), cou_2=dict(pitch=5), tete=dict(pitch=-self.spec["course_tete"] * 0.8), queue_1=dict(pitch=tail),
                                      machoire=dict(pitch=self.spec.get("haletant", 0)))}
        return self._gait_clip("course", gait, 38, carried, [
            sway("corps.z", 0.060 * k, t, 0.62), sway("corps.pitch", 6.5 * k, t, 0.22), sway("bassin.pitch", -11 * k, t, 0.62), sway("dos.pitch", 5 * k, t, 0.62), sway("poitrine.pitch", -7 * k, t, 0.62),
            sway("cou_1.pitch", -7 * k, t, 0.24), sway("cou_2.pitch", -3 * k, t, 0.28), sway("tete.pitch", 5 * k, t, 0.30), sway("queue_1.pitch", 10, t, 0.4), sway("queue_2.pitch", 12, t, 0.55),
            sway("oreille_R.pitch", 6, t, 0.4), sway("oreille_L.pitch", 6, t, 0.4)])

    def _hop(self, name, height, arch):
        """Le bond du lapin et de l'écureuil : les deux pieds arrière poussent, les mains reçoivent."""
        gait = self.gaits[name]
        t, tail = gait.period, self.spec.get("queue_bond", 10)
        carried = {**(ears(-arch * 2.2) if name == "course" else {}), **part(corps=dict(z=height * 0.35), cou_1=dict(pitch=arch * 0.4), tete=dict(pitch=-arch * 0.4), queue_1=dict(pitch=tail))}
        return self._gait_clip(name, gait, 34, carried, [
            sway("corps.z", height * 0.55, t, 0.05), sway("corps.pitch", arch, t, 0.22), sway("bassin.pitch", -arch * 1.3, t, 0.60), sway("dos.pitch", arch * 0.7, t, 0.60),
            sway("cou_1.pitch", -arch * 0.6, t, 0.24), sway("tete.pitch", -arch * 0.3, t, 0.26), sway("queue_1.pitch", arch * 0.8, t, 0.35), sway("queue_2.pitch", arch, t, 0.5),
            sway("oreille_R.pitch", arch * 0.7, t, 0.35), sway("oreille_L.pitch", arch * 0.7, t, 0.35)])

    def _gait_clip(self, name, gait, tiptoe, carried, moves):
        return Clip(name, gait.period, [(0, "droit", {**pose(), **carried})], loop=True, speed=gait.speed(self.body.scale), events={"pas": footfalls(gait)}, moves=[feet(gait, tiptoe), *moves])

    # --- Coups et mort -----------------------------------------------------------------------------
    def attack(self):
        return {"morsure": self._bite, "boutoir": self._tusks, "bois": self._antlers, "ruade": self._antlers}[self.spec["attaque"]]()

    def _bite(self):
        crouch = pose(self._menacing(), corps=dict(x=-0.18, z=-0.20, pitch=6), cou_1=dict(pitch=2), tete=dict(pitch=-6), machoire=dict(pitch=22))
        leap = pose(ears(-60), corps=dict(x=0.42, z=0.05, pitch=-9), cou_1=dict(pitch=16), cou_2=dict(pitch=8), tete=dict(pitch=-24), machoire=dict(pitch=34), queue_1=dict(pitch=34),
                    pied_av_R=dict(x=0.60, z=0.48, pli=-30), pied_av_L=dict(x=0.50, z=0.38, pli=-30), pied_ar_R=dict(pitch=34), pied_ar_L=dict(pitch=34, x=0.05))
        snap = pose(leap, corps=dict(x=0.50, z=-0.06, pitch=2), tete=dict(pitch=-6), machoire=dict(pitch=0), pied_av_R=dict(x=0.50), pied_av_L=dict(x=0.38), pied_ar_R=dict(pitch=30), pied_ar_L=dict(pitch=30))
        tear = pose(snap, cou_1=dict(yaw=14, pitch=16), tete=dict(yaw=18, roll=14, pitch=-4))
        keys = [(0, "doux", pose()), (0.26, "doux", crouch), (0.34, "doux", crouch), (0.48, "frappe", leap), (0.56, "droit", snap), (0.68, "doux", tear), (1.05, "doux", pose())]
        return Clip("attaque", 1.05, keys, events={"grogne": 0.05, "coup": 0.54})

    def _tusks(self):
        """Le sanglier fonce tête basse et la relève d'un coup."""
        low = pose(ears(-40), corps=dict(x=-0.10, z=-0.10, pitch=6), cou_1=dict(pitch=16), cou_2=dict(pitch=10), tete=dict(pitch=10), pied_ar_R=dict(x=-0.08))
        push = pose(low, corps=dict(x=0.34, z=-0.12, pitch=5), pied_av_R=dict(x=0.40), pied_av_L=dict(x=0.26), pied_ar_R=dict(pitch=26), pied_ar_L=dict(pitch=26))
        toss = pose(corps=dict(x=0.40, z=0.02, pitch=-9), cou_1=dict(pitch=-16, yaw=10), cou_2=dict(pitch=-14), tete=dict(pitch=-24, roll=14), machoire=dict(pitch=14),
                    pied_av_R=dict(x=0.40), pied_av_L=dict(x=0.26), pied_ar_R=dict(pitch=18), pied_ar_L=dict(pitch=18))
        keys = [(0, "doux", pose()), (0.30, "doux", low), (0.44, "frappe", push), (0.56, "freine", toss), (0.70, "doux", toss), (1.10, "doux", pose())]
        return Clip("attaque", 1.10, keys, events={"grogne": 0.05, "coup": 0.50})

    def _antlers(self):
        """Tête baissée, bois en avant, il pousse puis relève. La biche fait de même du front."""
        low = pose(ears(-40), corps=dict(x=-0.10, z=-0.05, pitch=4), poitrine=dict(pitch=6), cou_1=dict(pitch=46), cou_2=dict(pitch=26), tete=dict(pitch=6))
        push = pose(low, corps=dict(x=0.32, z=-0.07, pitch=4), pied_av_R=dict(x=0.36), pied_av_L=dict(x=0.24), pied_ar_R=dict(pitch=26), pied_ar_L=dict(pitch=26))
        lift = pose(corps=dict(x=0.34, pitch=-4), cou_1=dict(pitch=14), cou_2=dict(pitch=4), tete=dict(pitch=2), pied_av_R=dict(x=0.36), pied_av_L=dict(x=0.24), pied_ar_R=dict(pitch=16), pied_ar_L=dict(pitch=16))
        keys = [(0, "doux", pose()), (0.36, "doux", low), (0.44, "doux", low), (0.60, "frappe", push), (0.78, "freine", lift), (1.25, "doux", pose())]
        return Clip("attaque", 1.25, keys, events={"coup": 0.58})

    def hit(self):
        jolt = pose(ears(-50), corps=dict(z=-0.07, y=0.06, roll=-6), dos=dict(yaw=7), poitrine=dict(yaw=6), cou_1=dict(yaw=12, pitch=-10), tete=dict(yaw=10, pitch=-12), machoire=dict(pitch=16), queue_1=dict(pitch=-14))
        return Clip("touche", 0.5, [(0, "doux", pose()), (0.09, "freine", jolt), (0.5, "doux", pose())], events={"touche": 0.0})

    def death(self):
        """Les pattes cèdent, il bascule sur le flanc et ne bouge plus."""
        flat, head = self.spec["flanc"], self.spec.get("tete_morte", 3)
        limp = {f"pied_{leg}": dict(x=x, z=z, pitch=30) for leg, x, z in (("av_R", 0.10, 0.10), ("av_L", 0.26, 0.16), ("ar_R", -0.14, 0.08), ("ar_L", 0.02, 0.14))}
        stagger = pose(ears(-40), corps=dict(z=-0.14, pitch=9, roll=8, x=0.05), cou_1=dict(pitch=-14), tete=dict(pitch=-10), machoire=dict(pitch=18), pied_av_L=dict(x=0.12))
        tip = pose(ears(-30), corps=dict(z=-0.46, pitch=5, roll=48), cou_1=dict(pitch=10, yaw=10), tete=dict(pitch=6), machoire=dict(pitch=12), pattes=dict(corps=0.8), **limp)
        middle = self.body.middle.z / self.body.scale
        side = pose(ears(-20), corps=dict(z=flat - middle, roll=88), cou_1=dict(pitch=14, yaw=head), cou_2=dict(pitch=8, yaw=head * 0.6), tete=dict(pitch=10, yaw=head * 0.5), machoire=dict(pitch=12),
                    queue_1=dict(pitch=-16), pattes=dict(corps=1), **limp)
        bounce = {**side, "corps.z": flat - middle + 0.035, "corps.roll": 82, "cou_1.yaw": head + 10}
        keys = [(0, "doux", pose()), (0.28, "freine", stagger), (0.62, "doux", tip), (0.86, "frappe", side), (0.98, "freine", bounce), (1.14, "frappe", side), (1.6, "droit", side)]
        return Clip("mort", 1.6, keys, events={"touche": 0.0, "tombe": 0.86})
