"""Pose d'un colosse à deux jambes, décrite par quelques réglages, puis posée sur son squelette.

Repère du modèle : x devant, y à gauche, z en haut, en mètres. Angles en degrés, par rapport à la pose de
repos : `pitch` > 0 penche vers l'avant, `yaw` > 0 tourne à gauche, `roll` > 0 penche à droite.
Réglages : « os.pitch », « os.yaw », « os.roll » ; « corps.x/y/z » (le bassin se déplace) ; pour chaque pied
« pied_R.x/y/z » (déplacement), « pied_R.pitch » (talon levé > 0) et « pied_R.yaw ».
Les jambes suivent toutes seules : les pieds restent où on les met. « vise.poids » (0 à 1) tourne l'avant-bras droit
pour que le canon pointe vers « vise.yaw » et « vise.pitch », quoi que fassent le torse et l'épaule.
"""
from math import acos, radians

from mathutils import Matrix, Quaternion, Vector

AXES = {"roll": Vector((1, 0, 0)), "pitch": Vector((0, 1, 0)), "yaw": Vector((0, 0, 1))}


class Body:
    """Les articulations au repos, et de quoi poser le squelette."""

    TOE_M, HEEL_M = 1.75, -0.85  # bouts du pied, depuis la cheville

    def __init__(self, rig):
        self.rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}
        self.parent = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
        self.axis = {b.name: (b.tail_local - b.head_local).normalized() for b in rig.data.bones}
        self.order = [b.name for b in rig.data.bones]

    def head(self, bone):
        return self.rest[bone].translation

    def solve(self, values):
        """{os: {"rotation_quaternion": …, "location": …, "scale": …}} pour ces réglages."""
        turns = {bone: _turn(values, bone) for bone in self.order}
        shift = Vector([values.get("corps." + axis, 0) for axis in "xyz"])
        for side in "RL":
            self._leg(side, values, turns, shift)
        self._aim_gun(values, turns)
        solved = {bone: {"rotation_quaternion": self._local(bone, turns[bone], values)} for bone in self.order}
        solved["bassin"]["location"] = self.rest["bassin"].to_quaternion().inverted() @ shift
        for name in values:
            if name.endswith(".taille"):
                solved[name.removesuffix(".taille")]["scale"] = Vector([values[name]] * 3)
        return solved

    def _aim_gun(self, values, turns):
        weight = values.get("vise.poids", 0)
        if weight <= 0:
            return
        carried = turns["bassin"] @ turns["torse"] @ turns["bras_R"]
        toward = _turn(values, "vise") @ Vector((1, 0, 0))
        barrel = self.axis["canon"]
        aimed = turns["avantbras_R"] @ _aim(barrel, carried.inverted() @ toward)
        turns["avantbras_R"] = turns["avantbras_R"].slerp(aimed, weight)

    def _local(self, name, turn, values):
        """La rotation dans le repère de l'os, plus son tour sur lui-même (« os.tour »)."""
        rest = self.rest[name].to_quaternion()
        spin = Quaternion((0, 1, 0), radians(values.get(name + ".tour", 0)))
        return rest.inverted() @ turn @ rest @ spin

    def _leg(self, side, values, turns, shift):
        """Cuisse et tibia pour que la cheville arrive à sa place, genou devant."""
        thigh, shin, foot = f"cuisse_{side}", f"tibia_{side}", f"pied_{side}"
        pelvis = turns["bassin"]
        hip = self.head("bassin") + shift + pelvis @ (self.head(thigh) - self.head("bassin"))
        ankle, sole = self._ankle(foot, values)
        to_ankle = pelvis.inverted() @ (ankle - hip)
        upper, lower = self.head(shin) - self.head(thigh), self.head(foot) - self.head(shin)
        a, b = upper.length, lower.length
        reach = min(to_ankle.length, (a + b) * 0.998)
        along = to_ankle.normalized()
        ahead = (Vector((1, 0, 0)) - along * along.x).normalized()
        bend = acos(max(-1, min(1, (a * a + reach * reach - b * b) / (2 * a * reach))))
        side_axis = along.cross(ahead)
        knee = (Quaternion(side_axis, bend) @ along) * a
        turns[thigh] = _aim(upper, knee)
        turns[shin] = _aim(lower, turns[thigh].inverted() @ (along * reach - knee))
        turns[foot] = (pelvis @ turns[thigh] @ turns[shin]).inverted() @ sole

    def _ankle(self, foot, values):
        """La cheville et l'orientation du pied, qui roule sur sa pointe ou sur son talon."""
        rest = self.head(foot)
        pitch, yaw = values.get(foot + ".pitch", 0), values.get(foot + ".yaw", 0)
        turn = Quaternion(AXES["yaw"], radians(yaw)) @ Quaternion(AXES["pitch"], radians(pitch))
        pivot = Vector((self.TOE_M if pitch > 0 else self.HEEL_M, 0, -rest.z))
        moved = Vector([values.get(f"{foot}.{axis}", 0) for axis in "xyz"])
        flat = Quaternion(AXES["yaw"], radians(yaw)) @ pivot
        return rest + moved + flat - turn @ pivot, turn


class RootedBody:
    """Un corps sans jambes à calculer : chaque os tourne comme on le lui dit, sur lui-même aussi (« os.tour »), et peut enfler
    (« os.taille »)."""

    def __init__(self, rig):
        self.rest = {b.name: b.matrix_local.to_quaternion() for b in rig.data.bones}

    def solve(self, values):
        solved = {bone: {"rotation_quaternion": rest.inverted() @ _turn(values, bone) @ rest @ Quaternion((0, 1, 0), radians(values.get(bone + ".tour", 0)))} for bone, rest in self.rest.items()}
        for name in values:
            if name.endswith(".taille"):
                solved[name.removesuffix(".taille")]["scale"] = Vector([values[name]] * 3)
        return solved


class CrawlerBody(RootedBody):
    """Une machine à quatre pattes : le châssis (« corps ») bouge, les pieds restent où on les met (« pied_av_R.x/y/z »), les
    genoux montent."""

    LEGS = ("av_R", "av_L", "ar_R", "ar_L")

    def __init__(self, rig):
        super().__init__(rig)
        self.head = {b.name: b.head_local.copy() for b in rig.data.bones}

    def solve(self, values):
        solved = super().solve(values)
        shift = Vector([values.get("corps." + axis, 0) for axis in "xyz"])
        solved["corps"]["location"] = self.rest["corps"].inverted() @ shift
        for leg in self.LEGS:
            for bone, turn in self._leg(leg, values, shift).items():
                rest = self.rest[bone]
                solved[bone]["rotation_quaternion"] = rest.inverted() @ turn @ rest
        return solved

    def _leg(self, leg, values, shift):
        """Cuisse, tibia et pied pour que la pointe arrive à sa place."""
        thigh, shin, foot = f"cuisse_{leg}", f"tibia_{leg}", f"pied_{leg}"
        frame = _turn(values, "corps")
        hip = self.head["corps"] + shift + frame @ (self.head[thigh] - self.head["corps"])
        ankle = self.head[foot] + Vector([values.get(f"{foot}.{axis}", 0) for axis in "xyz"])
        to_ankle = frame.inverted() @ (ankle - hip)
        upper, lower = self.head[shin] - self.head[thigh], self.head[foot] - self.head[shin]
        a, b = upper.length, lower.length
        reach = max(abs(a - b) * 1.02, min(to_ankle.length, (a + b) * 0.998))
        along = to_ankle.normalized()
        above = (Vector((0, 0, 1)) - along * along.z).normalized()
        bend = acos(max(-1, min(1, (a * a + reach * reach - b * b) / (2 * a * reach))))
        knee = (Quaternion(along.cross(above), bend) @ along) * a
        turns = {thigh: _aim(upper, knee)}
        turns[shin] = _aim(lower, turns[thigh].inverted() @ (along * reach - knee))
        turns[foot] = (frame @ turns[thigh] @ turns[shin]).inverted()
        return turns


def _turn(values, bone):
    turn = Quaternion()
    for name in ("yaw", "pitch", "roll"):
        turn = turn @ Quaternion(AXES[name], radians(values.get(f"{bone}.{name}", 0)))
    return turn


def _aim(rest, wanted):
    """Rotation du membre dans son plan : l'écart le plus court entre deux directions."""
    return rest.rotation_difference(wanted)
