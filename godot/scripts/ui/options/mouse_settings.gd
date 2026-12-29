class_name MouseSettings
## La souris : sensibilité (1 = celle de départ) et axe vertical inversé.

const BASE := 0.0025 # radians par pixel

static var _cached := -1.0
static var _upside_down := false


static func sensitivity() -> float:
	return clampf(float(PlayerSettings.get_value("souris_vitesse", "1.0")), 0.2, 3.0)


static func is_inverted() -> bool:
	return PlayerSettings.get_value("souris_inversee", "non") == "oui"


## Radians de rotation (cap, inclinaison) pour ce déplacement de la souris.
static func turn(moved: Vector2) -> Vector2:
	if _cached < 0.0:
		_cached = sensitivity() * BASE
		_upside_down = is_inverted()
	return Vector2(moved.x, -moved.y if _upside_down else moved.y) * _cached


static func choose(speed: float, inverted: bool) -> void:
	PlayerSettings.set_values({"souris_vitesse": str(speed), "souris_inversee": "oui" if inverted else "non"})
	_cached = -1.0
