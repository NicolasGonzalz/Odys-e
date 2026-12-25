class_name Places
## Où l'on se trouve, pour l'oreille : sous un toit, dans une grotte ou un bunker, près de l'eau,
## dans quelle région. Les lieux viennent du décor (decor.bin), le reste du relief.

const CAVE_REACH_M := 45.0
const METRO_REACH_M := 70.0
const GRAND_BUNKER_REACH_M := 125.0
const ROOF_M := 1.9 # rien à moins de cette hauteur ne compte comme un toit
const SKY_M := 60.0
const WATER_RINGS := [4.0, 10.0, 20.0, 34.0]
const WOODEN_REGIONS := ["plaine", "foret", "marais", "coeur"] # maisons et pontons ; ailleurs, du béton

static var _hollows: Array[Dictionary] = [] # {at, reach, kind}
static var _ice: Array[Dictionary] = []


## Retient les lieux du décor (voir DecorFile).
static func learn(decor: Dictionary) -> void:
	_hollows.clear()
	for cave: Dictionary in decor.get("caves", []):
		_add_hollow(cave.pos, CAVE_REACH_M, "bunker" if cave.get("bunker", false) else "grotte")
	for metro: Dictionary in decor.get("metros", []):
		_add_hollow(metro.pos, METRO_REACH_M, "grotte")
	for bunker: Dictionary in decor.get("bunkers", []):
		_add_hollow(bunker.pos, GRAND_BUNKER_REACH_M, "bunker")
	if decor.get("stasis", {}).has("pos"):
		_add_hollow(decor.stasis.pos, CAVE_REACH_M, "bunker")
	_ice.assign(decor.get("lakes", []).filter(func(lake: Dictionary) -> bool: return lake.get("frozen", false)))


static func _add_hollow(pos: Array, reach: float, kind: String) -> void:
	_hollows.append({"at": Vector2(pos[0], pos[1]), "reach": reach, "kind": kind})


## Quelque chose (relief ou plafond) au-dessus de la tête.
static func roof_over(feet: Vector3) -> bool:
	return Game.world.ground_below(feet + Vector3.UP * SKY_M) > feet.y + ROOF_M


## « grotte », « bunker », « maison », ou « » dehors.
static func shelter(feet: Vector3) -> String:
	if not roof_over(feet):
		return ""
	return _hollow_near(feet) if _hollow_near(feet) != "" else "maison"


static func is_wooden(feet: Vector3) -> bool:
	if _hollow_near(feet) != "":
		return false
	return region_around(feet) in WOODEN_REGIONS


static func on_ice(feet: Vector3) -> bool:
	for lake: Dictionary in _ice:
		if Vector2(feet.x - lake.center[0], feet.z - lake.center[1]).length() < lake.ice_radius_m:
			return true
	return false


## La région autour (sur un chemin, on regarde à côté) ; « » si rien n'est net.
static func region_around(feet: Vector3) -> String:
	var ground := GroundColors.shared()
	if ground == null:
		return ""
	for step: float in [0.0, 12.0, 25.0, 45.0]:
		for side: Vector2 in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]:
			var region := ground.region(feet.x + side.x * step, feet.z + side.y * step)
			if region != "":
				return region
	return ""


## 1 au bord de l'eau, 0 à plus de 34 m.
static func water_nearness(feet: Vector3) -> float:
	for rank in WATER_RINGS.size():
		for k in 8:
			var reach: float = WATER_RINGS[rank]
			var away := Vector3.FORWARD.rotated(Vector3.UP, TAU * k / 8.0) * reach
			if Game.world.ground_below_without_decor(feet + away + Vector3.UP * SKY_M) < -0.2 and not on_ice(feet + away):
				return 1.0 - float(rank) / WATER_RINGS.size()
	return 0.0


static func _hollow_near(feet: Vector3) -> String:
	for hollow: Dictionary in _hollows:
		if Vector2(feet.x, feet.z).distance_to(hollow.at) < hollow.reach:
			return hollow.kind
	return ""
