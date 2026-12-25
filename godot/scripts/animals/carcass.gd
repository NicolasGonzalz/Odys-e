class_name Carcass
## L'animal mort devant le joueur, à dépecer à coups d'outil ou de lame (le serveur décide).

const REACH_M := 2.5
const CONE_COS := 0.707
const POINT_BLANK_M := 0.6


## Le nom de celui qu'il regarde, ou "".
static func aimed_name(feet: Vector3, heading: float) -> String:
	var nearest := {}
	for animal: Dictionary in Game.connection.get_animals():
		if animal.move == "mort" and _in_front(animal.position - feet, heading) \
				and (nearest.is_empty() or animal.position.distance_to(feet) < nearest.position.distance_to(feet)):
			nearest = animal
	return "" if nearest.is_empty() else Game.catalog.get_creatures()[nearest.species].name


static func _in_front(toward: Vector3, heading: float) -> bool:
	var flat := Vector2(toward.x, toward.z)
	var ahead := Vector2(-sin(heading), -cos(heading))
	return absf(toward.y) < REACH_M and flat.length() < REACH_M \
			and (flat.length() < POINT_BLANK_M or flat.normalized().dot(ahead) > CONE_COS)
