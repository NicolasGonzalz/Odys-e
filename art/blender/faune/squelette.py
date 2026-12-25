"""Pose d'un animal, décrite par quelques réglages, puis posée sur son squelette.

Repère du modèle : x devant, y à gauche, z en haut. Angles en degrés, par rapport au repos et à l'os parent : `pitch` > 0
baisse l'avant, `yaw` > 0 tourne à gauche, `roll` > 0 penche à droite. Les longueurs sont en hauteurs de hanche : les
mêmes mouvements vont à un lapin et à un cerf.

Réglages communs : « corps.x/y/z » et « corps.pitch/yaw/roll » (autour du milieu du corps), « os.pitch/yaw/roll ».
"""
from math import acos, atan2, cos, radians, sin

from mathutils import Matrix, Quaternion, Vector

AXES = {"yaw": Vector((0, 0, 1)), "pitch": Vector((0, 1, 0)), "roll": Vector((1, 0, 0))}


def turn(values, name):
    result = Quaternion()
    for kind in ("yaw", "pitch", "roll"):
        result = result @ Quaternion(AXES[kind], radians(values.get(f"{name}.{kind}", 0)))
    return result


class Skeleton:
    """Les articulations au repos ; `solve` donne à chaque os sa rotation, `place` calcule où elles vont."""

    def __init__(self, rig, hip, middle):
        self.rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}
        self.tail = {b.name: b.tail_local.copy() for b in rig.data.bones}
        self.parent = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
        self.order = [b.name for b in rig.data.bones]
        self.scale = self.head(hip).z
        self.middle = Vector((self.head(middle).x, 0, self.head(middle).z))

    def head(self, bone):
        return self.rest[bone].translation

    def place(self, values):
        """(rotation, position de la tête) de chaque os, dans le repère du modèle."""
        body = turn(values, "corps")
        shift = Vector([values.get("corps." + axis, 0) for axis in "xyz"]) * self.scale
        self.turns = {"racine": body}
        self.at = {"racine": self.middle + shift - body @ self.middle}
        for bone in self.order[1:]:
            self._hang(bone, Quaternion() if bone == "corps" else turn(values, bone))  # « corps.* » a déjà tourné la racine
        self.bend(values)
        return self.turns, self.at

    def bend(self, values):
        """Les membres, une fois le tronc placé."""

    def tip(self, bone):
        return self.at[bone] + self.turns[bone] @ (self.tail[bone] - self.head(bone))

    def solve(self, values):
        turns, at = self.place(values)
        solved = {}
        for bone in self.order:
            above = turns[self.parent[bone]] if self.parent[bone] else Quaternion()
            rest = self.rest[bone].to_quaternion()
            solved[bone] = {"rotation_quaternion": rest.inverted() @ above.inverted() @ turns[bone] @ rest}
        solved["racine"]["location"] = self.rest["racine"].to_quaternion().inverted() @ at["racine"]
        return solved

    def _hang(self, bone, local):
        parent = self.parent[bone]
        self.turns[bone] = self.turns[parent] @ local
        self.at[bone] = self.at[parent] + self.turns[parent] @ (self.head(bone) - self.head(parent))

    def _set(self, bone, world):
        """Donne à un os sa rotation dans le modèle, sans regarder son parent."""
        parent = self.parent[bone]
        self.turns[bone] = world
        self.at[bone] = self.at[parent] + self.turns[parent] @ (self.head(bone) - self.head(parent))


class Plane:
    """Le plan où plie une patte : de la hanche au pied (`down`), vers l'avant (`front`), et sa normale."""

    def __init__(self, hip, foot, side):
        self.reach = (foot - hip).length
        self.down = (foot - hip).normalized()
        self.normal = (side - self.down * side.dot(self.down)).normalized()
        self.front = self.down.cross(self.normal)

    def angle(self, link):
        return atan2(link.dot(self.front), link.dot(self.down))

    def length(self, link):
        return (link - self.normal * link.dot(self.normal)).length

    def along(self, angle):
        return self.down * cos(angle) + self.front * sin(angle)

    def frame(self, angle):
        x = self.along(angle)
        return Matrix((x, self.normal, x.cross(self.normal))).transposed()


def rotation_between(rest, rest_angle, now, angle):
    return (now.frame(angle) @ rest.frame(rest_angle).transposed()).to_quaternion()


class Quadruped(Skeleton):
    """Quatre pattes à trois segments. Pour chacune « pied_av_R.x/y/z » (le bout du pied se déplace), « .pitch » (talon
    levé > 0), « .pli » (degrés de plus au canon). « pattes.corps » (0 à 1) : les pieds suivent le corps, pas le sol."""

    LEGS = ("av_R", "av_L", "ar_R", "ar_L")
    FOLD = {"av": -190, "ar": 120}  # degrés de pli du canon quand la patte se raccourcit entièrement

    def __init__(self, rig):
        super().__init__(rig, "haut_ar_R", "poitrine")
        self.middle.x = (self.head("bassin").x + self.head("poitrine").x) / 2
        self.muzzle = self.tail["machoire"] - self.head("tete")

    def place(self, values):
        """Quand les pattes suivent le corps, il est porté assez haut pour qu'aucune ne passe sous le sol."""
        placed = super().place(values)
        if values.get("pattes.corps", 0) == 0:
            return placed
        sunk = min(self.tip(bone).z for leg in self.LEGS for bone in ("bas_" + leg, "canon_" + leg, "pied_" + leg))
        if sunk >= 0:
            return placed
        return super().place({**values, "corps.z": values["corps.z"] - sunk / self.scale})

    def bend(self, values):
        for leg in self.LEGS:
            self._leg(leg, values)

    def lowest_head(self, values):
        """Hauteur du museau dans cette pose (en hauteurs de hanche)."""
        self.place(values)
        return (self.at["tete"] + self.turns["tete"] @ self.muzzle).z / self.scale

    def _leg(self, leg, values):
        upper, lower, cannon, foot = (f"{part}_{leg}" for part in ("haut", "bas", "canon", "pied"))
        for bone in (upper, lower, cannon, foot):
            self._hang(bone, Quaternion())
        target, foot_turn = self._foot(leg, foot, values)
        rest = Plane(self.head(upper), self.head(foot), Vector((0, 1, 0)))
        now = Plane(self.at[upper], target, self.turns["racine"] @ Vector((0, 1, 0)))
        links = [self.head(lower) - self.head(upper), self.head(cannon) - self.head(lower), self.head(foot) - self.head(cannon)]
        angles, sizes = [rest.angle(link) for link in links], [rest.length(link) for link in links]
        side = 1 if angles[0] > angles[1] else -1
        fold = self.FOLD[leg[:2]] * max(0.0, 1 - now.reach / rest.reach) + values.get(f"{'pied_' + leg}.pli", 0)
        bent = self._three_links(now, sizes, angles[2] + radians(fold), side)
        for bone, before, after in zip((upper, lower, cannon), angles, bent):
            self._set(bone, rotation_between(rest, before, now, after))
        self._set(foot, foot_turn)

    def _foot(self, leg, foot, values):
        """Où va l'articulation du pied, et l'orientation du pied."""
        name = "pied_" + leg
        move = Vector([values.get(f"{name}.{axis}", 0) for axis in "xyz"]) * self.scale
        toe, joint = self.tail[foot] + move, self.head(foot) - self.tail[foot]
        flat = Quaternion(AXES["pitch"], radians(values.get(name + ".pitch", 0)))
        ground = toe + flat @ joint
        tied = max(0.0, min(1.0, values.get("pattes.corps", 0)))
        if tied == 0:
            return ground, flat
        body = self.turns["racine"]
        carried = self.at["racine"] + body @ ground
        return ground.lerp(carried, tied), flat.slerp(body @ flat, tied)

    @staticmethod
    def _three_links(plane, sizes, cannon, side):
        """Angles des trois segments ; le canon se redresse tant que le pied est hors d'atteinte."""
        first, second, third = sizes
        for _ in range(24):
            knee = plane.down * plane.reach - plane.along(cannon) * third
            far = knee.length
            if far <= (first + second) * 0.999:
                break
            cannon *= 0.85
        far = max(abs(first - second) * 1.02 + 1e-5, min(far, (first + second) * 0.999))
        line = plane.angle(knee)
        opening = acos(max(-1, min(1, (first ** 2 + far ** 2 - second ** 2) / (2 * first * far))))
        upper = line + side * opening
        elbow = plane.along(upper) * first
        return upper, plane.angle(plane.along(line) * far - elbow), cannon


class Bird(Skeleton):
    """Deux pattes et deux ailes. « ailes.haut_1/2/3 » lève chaque segment des deux ailes, « ailes.arriere » les ramène ;
    « pied_R.x/z » déplace un pied, « pattes.corps » (0 à 1) les replie avec le corps, selon « pattes.repli » (degrés)."""

    def __init__(self, rig):
        super().__init__(rig, "cuisse_R", "corps")
        self.middle = Vector((self.head("cuisse_R").x, 0, self.head("cuisse_R").z * 1.15))

    def bend(self, values):
        for side, sign in (("R", -1), ("L", 1)):
            for rank in (1, 2, 3):
                lift = Quaternion(AXES["roll"], radians(sign * values.get(f"ailes.haut_{rank}", 0)))
                sweep = Quaternion(AXES["yaw"], radians(sign * values.get("ailes.arriere", 0) * (1, 0.6, 0.8)[rank - 1]))
                self._hang(f"aile_{rank}_{side}", sweep @ lift)
            self._leg(side, values)

    def lowest_beak(self, values):
        """Hauteur du bout du bec dans cette pose (en hauteurs de hanche)."""
        self.place(values)
        return self.tip("bec_bas").z / self.scale

    def _leg(self, side, values):
        thigh, shin = "cuisse_" + side, "patte_" + side
        tied = values.get("pattes.corps", 0)
        move = Vector((values.get(f"pied_{side}.x", 0), 0, values.get(f"pied_{side}.z", 0))) * self.scale
        self._hang(thigh, Quaternion())
        target = self.tail[shin] + move
        rest = Plane(self.head(thigh), self.tail[shin], Vector((0, 1, 0)))
        now = Plane(self.at[thigh], target, self.turns["racine"] @ Vector((0, 1, 0)))
        links = [self.head(shin) - self.head(thigh), self.tail[shin] - self.head(shin)]
        angles, sizes = [rest.angle(link) for link in links], [rest.length(link) for link in links]
        far = min(now.reach, sum(sizes) * 0.999)
        opening = acos(max(-1, min(1, (sizes[0] ** 2 + far ** 2 - sizes[1] ** 2) / (2 * sizes[0] * far))))
        lower = now.angle(now.down * far - now.along(opening) * sizes[0])
        folded = values.get("pattes.repli", 0)
        for bone, before, after, tuck in ((thigh, angles[0], opening, folded), (shin, angles[1], lower, folded * 1.15)):
            standing = rotation_between(rest, before, now, after)
            tucked = self.turns["corps"] @ Quaternion(AXES["pitch"], radians(tuck))
            self._set(bone, standing.slerp(tucked, tied) if tied else standing)
