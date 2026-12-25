"""La Sentinelle des Portes : os ajoutés, couleurs et mouvements.

Lourde et lente : chaque attaque s'annonce longtemps, frappe vite, puis laisse une ouverture.
Les instants (`events`) sont la référence du combat et des sons ; ils partent dans sentinelle.json.
"""
from math import pi, sin

from clip import Clip

SOURCE, RIG = "sentinelle_des_portes", "SN_squelette"

# Les lames de la grille du réacteur, qui s'ouvrent en deux volets : os -> (charnière, pièces).
EXTRA_BONES = {
    "volet_bas": ((1.80, 0.0, 6.02), "torse", ["SN_grille_0", "SN_grille_1", "SN_grille_2", "SN_grille_3"]),
    "volet_haut": ((2.05, 0.0, 6.64), "torse", ["SN_grille_4", "SN_grille_5", "SN_grille_6"]),
    "coeur": ((1.66, 0.0, 6.38), "torse", ["SN_reacteur_coeur"]),
}

# Matière -> (couleur, usure 0 à 1, rugosité, métal, lumière).
COLORS = {
    "SN_blindage": ((0.115, 0.145, 0.140), 0.9, 0.75, 0.0, 0.0),
    "SN_blindage_sombre": ((0.055, 0.066, 0.076), 0.6, 0.7, 0.0, 0.0),
    "SN_danger_jaune": ((0.70, 0.43, 0.07), 0.9, 0.8, 0.0, 0.0),
    "SN_acier": ((0.20, 0.21, 0.22), 0.5, 0.45, 0.35, 0.0),
    "SN_cable": ((0.030, 0.030, 0.034), 0.0, 0.8, 0.0, 0.0),
    "SN_drapeau": ((0.06, 0.12, 0.25), 0.4, 0.95, 0.0, 0.0),
    "SN_glace": ((0.60, 0.76, 0.88), 0.0, 0.25, 0.0, 0.0),
    "SN_neige": ((0.78, 0.83, 0.90), 0.0, 0.95, 0.0, 0.0),
    "SN_oeil": ((0.75, 0.90, 1.0), 0.0, 0.5, 0.0, 6.0),
    "SN_reacteur": ((1.0, 0.24, 0.03), 0.0, 0.5, 0.0, 4.0),
}

# --- Poses -------------------------------------------------------------------------------------------
NEUTRAL = {
    "corps.x": 0, "corps.y": 0, "corps.z": -0.12, "bassin.pitch": 0, "bassin.yaw": 0, "bassin.roll": 0,
    "torse.pitch": 2, "torse.yaw": 0, "torse.roll": 0, "tete.pitch": 0, "tete.yaw": 0,
    "bras_R.pitch": 0, "bras_R.yaw": 0, "bras_R.roll": 0, "avantbras_R.pitch": 0, "avantbras_R.yaw": 0,
    "bras_L.pitch": 0, "bras_L.yaw": 0, "bras_L.roll": 0, "avantbras_L.pitch": 0, "avantbras_L.yaw": 0,
    "bouclier.pitch": 0, "bouclier.yaw": 0, "bouclier.roll": 0, "epauliere_R.roll": 0, "epauliere_L.roll": 0,
    "vise.poids": 0, "vise.pitch": 12, "vise.yaw": 0, "canon.tour": 0, "volet_bas.pitch": 0, "volet_haut.pitch": 0, "coeur.taille": 1.0,
    "pied_R.x": 0, "pied_R.y": 0, "pied_R.z": 0, "pied_R.pitch": 0, "pied_R.yaw": 0,
    "pied_L.x": 0, "pied_L.y": 0, "pied_L.z": 0, "pied_L.pitch": 0, "pied_L.yaw": 0,
}


def pose(**groups):
    """pose(torse=dict(pitch=10)) -> {"torse.pitch": 10}, le reste comme au repos."""
    return {**NEUTRAL, **part(**groups)}


def part(**groups):
    """La même chose, sans toucher aux autres réglages."""
    return {f"{bone}.{name}": value for bone, values in groups.items() for name, value in values.items()}


# Éteinte : un genou plié, le torse effondré, le bouclier posé devant, le canon pendant.
ASLEEP = pose(corps=dict(x=-0.35, z=-1.15), bassin=dict(pitch=10), torse=dict(pitch=24), tete=dict(pitch=26),
              bras_R=dict(pitch=-14), avantbras_R=dict(pitch=26), bras_L=dict(pitch=-38), avantbras_L=dict(pitch=2),
              bouclier=dict(pitch=-4), pied_R=dict(x=-0.9, pitch=24), pied_L=dict(x=0.55), epauliere_R=dict(roll=-8), epauliere_L=dict(roll=8))
GUARD = pose(corps=dict(z=-0.30), torse=dict(pitch=5, yaw=-8), bras_L=dict(pitch=-14), avantbras_L=dict(yaw=-16), tete=dict(yaw=8),
             pied_R=dict(x=-0.45, yaw=-10), pied_L=dict(x=0.35))
AIM = pose(corps=dict(z=-0.45, x=-0.10), torse=dict(pitch=0, yaw=10), tete=dict(pitch=8, yaw=-8), bras_R=dict(pitch=-16, yaw=-4), vise=dict(poids=1),
           bras_L=dict(pitch=16, yaw=22), avantbras_L=dict(yaw=10), pied_R=dict(x=-0.65, yaw=-14), pied_L=dict(x=0.55, yaw=4))
SHIELD_FRONT = pose(corps=dict(x=0.35, z=-0.75), bassin=dict(pitch=8), torse=dict(pitch=16, yaw=-22), tete=dict(pitch=-14, yaw=20),
                    bras_L=dict(pitch=-24, yaw=-14), avantbras_L=dict(pitch=-4, yaw=-22), bouclier=dict(pitch=-18, yaw=20),
                    bras_R=dict(pitch=30), avantbras_R=dict(pitch=-10), pied_R=dict(x=-0.9, pitch=8), pied_L=dict(x=0.6))
SPENT = pose(corps=dict(x=-0.15, z=-0.95), bassin=dict(pitch=6), torse=dict(pitch=-5), tete=dict(pitch=-14),
             bras_R=dict(pitch=8, yaw=-14, roll=-8), avantbras_R=dict(pitch=20), bras_L=dict(pitch=-14, yaw=30, roll=8), avantbras_L=dict(pitch=6, yaw=18),
             volet_bas=dict(pitch=112), volet_haut=dict(pitch=-112), epauliere_R=dict(roll=-12), epauliere_L=dict(roll=12),
             pied_R=dict(x=-0.5, yaw=-10), pied_L=dict(x=0.5, yaw=10))


# --- Mouvements réguliers ----------------------------------------------------------------------------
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


def spin(up, full, down, end, turns_per_second):
    """Les tubes prennent leur élan de `up` à `full`, ralentissent de `down` à `end` ; tours entiers au total."""
    def turned(t):
        if t < up:
            return 0.0
        if t < full:
            return (t - up) ** 2 / (2 * (full - up))
        gone = (full - up) / 2
        if t < down:
            return gone + t - full
        left = min(t, end) - down
        return gone + down - full + left - left ** 2 / (2 * (end - down))
    whole = round(turned(end) * turns_per_second)
    return lambda t: {"canon.tour": 360 * whole * turned(t) / turned(end)}


def stride(period, reach, lift, contact, kick):
    """Une foulée sur place : le pied posé recule à vitesse constante, l'autre repasse devant."""
    def foot(phase):
        if phase < contact:
            k = phase / contact
            leaving = max(0.0, (k - 0.75) / 0.25)
            return reach * (0.5 - k), 0.0, leaving ** 2 * kick
        k = (phase - contact) / (1 - contact)
        eased = k * k * (3 - 2 * k)
        return reach * (eased - 0.5), lift * sin(pi * k) ** 1.2, kick * (1 - k) ** 2 - 9 * sin(pi * k) * k

    def move(t):
        values = {}
        for side, late in (("R", 0.0), ("L", 0.5)):
            x, z, pitch = foot((t / period + late) % 1.0)
            values.update({f"pied_{side}.x": x, f"pied_{side}.z": z, f"pied_{side}.pitch": pitch})
        return values
    return move


# --- Les mouvements ----------------------------------------------------------------------------------
def _idle():
    return Clip("repos", 4.0, [(0, "doux", NEUTRAL)], loop=True, moves=[
        sway("corps.z", 0.05, 4), sway("torse.pitch", 1.2, 4, 0.12), sway("tete.yaw", 9, 4, 0.3), sway("tete.pitch", 2, 2, 0.1),
        sway("bras_R.pitch", 1.8, 4, 0.2), sway("bras_L.pitch", 1.2, 4, 0.25), sway("coeur.taille", 0.05, 2)])


def _asleep():
    return Clip("eteinte", 4.0, [(0, "doux", ASLEEP)], loop=True, moves=[sway("coeur.taille", 0.03, 4)])


def _wake():
    """Un soubresaut, l'œil s'allume, la tête se lève, puis tout le corps ; elle montre son bouclier."""
    jolt = {**ASLEEP, **part(torse=dict(pitch=20), tete=dict(pitch=14))}
    looks = {**ASLEEP, **part(tete=dict(pitch=-16), torse=dict(pitch=20))}
    rises = {**NEUTRAL, **part(corps=dict(z=-0.55, x=0.1), torse=dict(pitch=16), tete=dict(pitch=-8), bras_L=dict(pitch=-12), pied_R=dict(x=-0.3), pied_L=dict(x=0.55))}
    roars = pose(corps=dict(z=-0.28, x=-0.15), torse=dict(pitch=-13), tete=dict(pitch=-12), bras_R=dict(pitch=-16, yaw=-24, roll=-16), avantbras_R=dict(pitch=-22),
                 bras_L=dict(pitch=-10, yaw=24, roll=10), avantbras_L=dict(yaw=12), epauliere_R=dict(roll=12), epauliere_L=dict(roll=-12), pied_L=dict(x=0.1))
    return Clip("reveil", 6.0, [
        (0, "doux", ASLEEP), (0.8, "doux", ASLEEP), (0.95, "freine", jolt), (1.5, "doux", ASLEEP), (2.3, "doux", looks), (2.7, "doux", looks),
        (3.7, "doux", rises), (4.0, "doux", part(pied_R=dict(x=-0.15, z=0.35, pitch=4), pied_L=dict(x=0.35))), (4.35, "frappe", part(pied_R=dict(x=0, z=0, pitch=0), pied_L=dict(x=0.1))),
        (4.6, "freine", roars), (5.3, "doux", roars), (6.0, "doux", NEUTRAL)],
        moves=[shake("torse.roll", 1.2, 9, 4.6, 5.4), shake("tete.yaw", 2.5, 11, 0.9, 1.4)],
        events={"oeil": 0.95, "verins": 2.7, "pas": [4.35], "rugit": 4.6})


def _walk():
    period, reach, contact = 2.0, 2.6, 0.60
    return Clip("marche", period, [(0, "doux", {**NEUTRAL, "corps.z": -0.36, "torse.pitch": 5})], loop=True, speed=round(reach / (contact * period), 3), moves=[
        stride(period, reach, 0.55, contact, 16), sway("corps.z", 0.09, period / 2, 0.10), sway("corps.y", -0.24, period, 0.06), sway("bassin.roll", -2.2, period, 0.06),
        sway("bassin.yaw", 4, period, 0.25), sway("torse.yaw", -7, period, 0.25), sway("torse.roll", 2.6, period, 0.10), sway("torse.pitch", 1.6, period / 2, 0.3),
        sway("tete.yaw", 3.5, period, 0.25), sway("bras_R.pitch", 9, period, 0.27), sway("avantbras_R.pitch", 4, period, 0.33), sway("bras_L.pitch", -3.5, period, 0.27),
        sway("epauliere_R.roll", 3, period / 2, 0.2), sway("epauliere_L.roll", -3, period / 2, 0.2)],
        events={"pas": [0.0, 1.0]})


def _burst():
    """Le canon se lève et tourne à vide (1,3 s), puis tire en balayant de droite à gauche."""
    right = {**AIM, **part(torse=dict(yaw=-4), tete=dict(yaw=-14), vise=dict(yaw=-24))}
    left = {**AIM, **part(torse=dict(yaw=22), tete=dict(yaw=4), vise=dict(yaw=24))}
    return Clip("rafale", 5.8, [
        (0, "doux", NEUTRAL), (0.30, "doux", part(pied_R=dict(x=-0.35, z=0.25), pied_L=dict(x=0.3))), (0.8, "doux", right), (1.3, "doux", right), (4.3, "droit", left), (4.7, "doux", left), (5.8, "doux", NEUTRAL)],
        moves=[spin(0.35, 1.3, 4.3, 5.4, 5.0), shake("avantbras_R.pitch", 1.3, 13, 1.3, 4.35), shake("corps.x", 0.025, 10, 1.3, 4.35), shake("epauliere_R.roll", 1.6, 13, 1.3, 4.35), shake("torse.pitch", 0.5, 7, 1.3, 4.35)],
        events={"canon_elan": 0.35, "tir_debut": 1.3, "tir_fin": 4.3})


def _charge():
    back = {**SHIELD_FRONT, **part(corps=dict(x=-1.0, z=-1.05), bassin=dict(pitch=-4), torse=dict(pitch=-4, yaw=-10), bras_L=dict(pitch=-6))}
    scrape = part(pied_R=dict(x=0.1, z=0.1, pitch=10))
    windup = Clip("charge_elan", 1.5, [(0, "doux", NEUTRAL), (0.45, "doux", back), (0.7, "doux", scrape), (0.95, "frappe", part(pied_R=dict(x=-1.1, z=0, pitch=12))), (1.2, "doux", back), (1.5, "frappe", SHIELD_FRONT)],
                  events={"alarme": 0.1, "racle": 0.8})
    period, reach, contact = 1.0, 3.0, 0.40
    lean = {k: v for k, v in SHIELD_FRONT.items() if not k.startswith("pied")}
    run = Clip("charge", period, [(0, "doux", lean)], loop=True, speed=round(reach / (contact * period), 3), moves=[
        stride(period, reach, 0.75, contact, 26), sway("corps.z", 0.14, period / 2, 0.55), sway("corps.y", -0.14, period), sway("bassin.yaw", 6, period, 0.25),
        sway("torse.yaw", -6, period, 0.25), sway("torse.pitch", 2, period / 2, 0.2), sway("bras_R.pitch", 16, period, 0.25), sway("bouclier.roll", 1.5, period / 2)],
        events={"pas": [0.0, 0.5]})
    hit = {**SHIELD_FRONT, **part(corps=dict(x=0.75, z=-0.95), torse=dict(pitch=22), bras_L=dict(pitch=-40), pied_R=dict(x=-1.0, pitch=16), pied_L=dict(x=1.1))}
    stop = Clip("charge_choc", 1.9, [(0, "doux", SHIELD_FRONT), (0.14, "freine", hit), (0.6, "doux", hit), (1.2, "doux", GUARD), (1.9, "doux", NEUTRAL)],
                moves=[shake("torse.pitch", 1.8, 12, 0.12, 0.6)], events={"choc": 0.1})
    return [windup, run, stop]


def _slam():
    """Le bouclier monte au-dessus de l'épaule (1,3 s), s'écrase au sol : onde de choc. Il reste planté 0,8 s."""
    high = pose(corps=dict(x=-0.30, z=-0.18), torse=dict(pitch=-13, yaw=12), tete=dict(pitch=12, yaw=-8), bras_L=dict(pitch=-92, yaw=-6), avantbras_L=dict(pitch=-24, yaw=-8), bouclier=dict(pitch=34),
                bras_R=dict(pitch=16, roll=-8), pied_R=dict(x=-0.6, yaw=-12), pied_L=dict(x=0.4))
    down = pose(corps=dict(x=0.65, z=-1.35), bassin=dict(pitch=14), torse=dict(pitch=30, yaw=-14), tete=dict(pitch=-22, yaw=8), bras_L=dict(pitch=-63, yaw=-6), avantbras_L=dict(pitch=2, yaw=-8), bouclier=dict(pitch=16),
                bras_R=dict(pitch=40, roll=-14), avantbras_R=dict(pitch=-20), pied_R=dict(x=-1.0, pitch=22, yaw=-8), pied_L=dict(x=1.1))
    return Clip("coup_bouclier", 3.6, [
        (0, "doux", NEUTRAL), (0.95, "doux", high), (1.3, "doux", {**high, "torse.pitch": -16, "corps.x": -0.4}), (1.52, "frappe", down), (2.3, "doux", down), (3.0, "doux", GUARD), (3.6, "doux", NEUTRAL)],
        moves=[shake("torse.pitch", 1.5, 11, 1.5, 2.0), shake("bras_L.pitch", 0.8, 9, 0.95, 1.32)], events={"leve": 0.2, "impact": 1.52, "libere": 2.3})


def _search():
    """Le projecteur balaie devant elle, de droite à gauche puis au centre."""
    look = lambda yaw, pitch: {**GUARD, **part(tete=dict(yaw=yaw * 0.55, pitch=pitch), torse=dict(yaw=yaw * 0.45, pitch=6), corps=dict(y=-0.004 * yaw))}
    return Clip("balayage", 6.0, [(0, "doux", NEUTRAL), (1.0, "doux", look(-62, 16)), (1.4, "doux", look(-62, 18)), (4.0, "doux", look(62, 16)), (4.5, "doux", look(62, 10)), (6.0, "doux", NEUTRAL)],
                events={"faisceau_debut": 1.0, "faisceau_fin": 4.5})


def _overheat():
    vent = {k: v for k, v in SPENT.items()}
    closed = {**SPENT, "volet_bas.pitch": 0, "volet_haut.pitch": 0}
    start = Clip("surchauffe_debut", 1.6, [(0, "doux", NEUTRAL), (0.35, "doux", {**NEUTRAL, "torse.pitch": -8, "tete.pitch": -14}), (0.95, "frappe", closed), (1.15, "freine", vent), (1.6, "doux", vent)],
                 moves=[shake("torse.roll", 1.6, 10, 0.05, 0.9)], events={"alarme": 0.05, "ouvre": 1.0})
    loop = Clip("surchauffe", 2.0, [(0, "doux", vent)], loop=True, moves=[sway("torse.pitch", 2.2, 2), sway("corps.z", 0.05, 2, 0.1), sway("bras_R.pitch", 2, 2, 0.2), sway("tete.pitch", 4, 2, 0.3), sway("coeur.taille", 0.16, 1)],
                events={"vapeur": [0.0, 1.0]})
    end = Clip("surchauffe_fin", 1.5, [(0, "doux", vent), (0.35, "frappe", closed), (1.0, "doux", GUARD), (1.5, "doux", NEUTRAL)], events={"ferme": 0.35})
    return [start, loop, end]


def _hit():
    back = pose(corps=dict(x=-0.30, z=-0.35), torse=dict(pitch=-9, yaw=14), tete=dict(pitch=10, yaw=-12), bras_R=dict(pitch=14), bras_L=dict(pitch=10), pied_R=dict(x=-0.5))
    return Clip("touchee", 0.9, [(0, "doux", NEUTRAL), (0.14, "freine", back), (0.9, "doux", NEUTRAL)], events={"pas": [0.14]})


def _death():
    """Elle chancelle, tombe à genoux, le bouclier s'abat ; un dernier regard, puis l'œil s'éteint."""
    reels = pose(corps=dict(x=-0.35, y=-0.25, z=-0.35), torse=dict(pitch=-12, roll=8, yaw=12), tete=dict(pitch=-18), bras_R=dict(pitch=-22, yaw=-18), bras_L=dict(pitch=14, yaw=20), pied_R=dict(x=-0.8))
    knees = pose(corps=dict(x=0.35, z=-2.0), bassin=dict(pitch=8), torse=dict(pitch=12, roll=-3), tete=dict(pitch=4), bras_R=dict(pitch=6, yaw=-10), avantbras_R=dict(pitch=-6), bras_L=dict(pitch=-52, yaw=12), avantbras_L=dict(pitch=6),
                 bouclier=dict(pitch=20), pied_R=dict(x=-1.55, pitch=50), pied_L=dict(x=-1.35, pitch=50), volet_bas=dict(pitch=60), volet_haut=dict(pitch=-40))
    slumps = {**knees, **part(corps=dict(z=-2.12), torse=dict(pitch=36, roll=-7), tete=dict(pitch=30, yaw=-14), bras_R=dict(pitch=-4, roll=5, yaw=-20), avantbras_R=dict(pitch=-22), bras_L=dict(pitch=-33, yaw=16), avantbras_L=dict(pitch=-4), bouclier=dict(pitch=80), epauliere_R=dict(roll=-20), epauliere_L=dict(roll=14))}
    looks = {**knees, **part(torse=dict(pitch=16), tete=dict(pitch=-14))}
    return Clip("mort", 7.0, [(0, "doux", NEUTRAL), (0.4, "freine", reels), (1.3, "doux", {**reels, **part(torse=dict(pitch=6, roll=-9), corps=dict(y=0.2, z=-0.45))}), (2.0, "frappe", knees), (2.2, "freine", {**knees, "corps.z": -1.92}), (2.5, "doux", knees),
                              (3.4, "doux", looks), (4.2, "doux", looks), (5.1, "frappe", slumps), (5.35, "freine", {**slumps, "torse.pitch": 33}), (5.7, "doux", slumps), (7.0, "doux", slumps)],
                moves=[shake("torse.yaw", 2.0, 8, 0.3, 1.9)], events={"explose": 0.1, "genoux": 2.0, "s_effondre": 5.1, "oeil_eteint": 5.1})


CLIPS = [_asleep(), _wake(), _idle(), _walk(), _burst(), *_charge(), _slam(), _search(), *_overheat(), _hit(), _death()]
