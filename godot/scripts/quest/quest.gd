class_name Quest
## La trame principale vue du joueur (docs/ZONES.md) : ce que le groupe a franchi, ce qu'il peut faire ici. L'état vient
## du serveur (OdysseeSession.get_mechanisms), les places des interrupteurs de la carte.

const REACH_M := 2.5 # comme quest::kUseReach
const CONE_COS := 0.5
const POINT_BLANK_M := 0.8
const MARKERS := [4, 6] # MarkerKind::Boss, Mechanism

## Étape -> son nom, son icône, ce qu'on annonce au groupe quand elle est franchie.
const STEPS := {
	"shelter_power": ["Groupe de secours", "armoire_electrique", "Le courant est revenu dans l'Abri"],
	"city_shard": ["Morceau de la ville", "fragment_ville", "Morceau de la Grande Clé : la ville"],
	"marsh_shard": ["Morceau du marais", "fragment_marais", "Morceau de la Grande Clé : le marais"],
	"snow_shard": ["Morceau du plateau", "fragment_plateau", "Morceau de la Grande Clé : le plateau"],
	"gate_key": ["Grande Clé", "grande_cle", "La Grande Clé est refondue"],
	"gate_open": ["Socle de la Grande Porte", "grande_cle", "La Grande Porte s'ouvre"],
	"barracks_power": ["Disjoncteur des casernes", "armoire_electrique", "Courant rétabli : casernes"],
	"generators_power": ["Disjoncteur des générateurs", "armoire_electrique", "Courant rétabli : générateurs"],
	"stasis_power": ["Disjoncteur de la stase", "armoire_electrique", "Courant rétabli : salles de stase"],
	"wall_down": ["Grand levier", "", "La muraille tombe"],
	"vault_plain": ["Refuge n°2", "", "Le refuge n°2 est ouvert"],
	"vault_heart": ["Refuge n°5", "", "Le refuge n°5 est ouvert"],
	"vault_slope": ["Refuge n°3", "", "Le refuge n°3 est ouvert"],
	"vault_snow": ["Refuge n°4", "", "Le refuge n°4 est ouvert"],
	"vault_city": ["Refuge n°1", "", "Le refuge n°1 est ouvert"],
}
const SHARDS := ["city_shard", "marsh_shard", "snow_shard"]

static var _places := {} # identifiant du marqueur -> position


static func name_of(step: String) -> String:
	return STEPS[step][0]


static func icon_of(step: String) -> String:
	return STEPS[step][1]


static func has(step: String) -> bool:
	return Game.session.get_milestones().has(step)


## Le titre d'un mécanisme devant soi.
static func title_of(mechanism: Dictionary) -> String:
	return "Wagon" if mechanism.ride else name_of(mechanism.grants)


## Ce qu'il manque dans le sac pour l'actionner : « Corde 0/1, Bûche 2/4 », ou « ».
static func lacking(mechanism: Dictionary) -> String:
	var owned := {}
	for slot: Dictionary in Game.session.get_inventory():
		if slot.get("count", 0) > 0:
			owned[slot.key] = owned.get(slot.key, 0) + slot.count
	var short := PackedStringArray()
	for key: String in mechanism.costs:
		if owned.get(key, 0) < mechanism.costs[key]:
			short.append("%s %d/%d" % [item_name(key), owned.get(key, 0), mechanism.costs[key]])
	return ", ".join(short)


static func item_name(key: String) -> String:
	for item: Dictionary in Game.catalog.get_items():
		if item.key == key:
			return item.name
	return key


## Où est ce mécanisme, ou Vector3.INF : morceau au sol, ou interrupteur de la carte.
static func place_of(mechanism: Dictionary) -> Vector3:
	return mechanism.get("position", marker_place(mechanism.id))


static func marker_place(id: String) -> Vector3:
	if _places.is_empty():
		for marker: Dictionary in Game.world.get_markers():
			if marker.kind in MARKERS:
				_places[marker.id] = marker.position
	return _places.get(id, Vector3.INF)


## Le mécanisme pas encore actionné le plus proche devant soi, ou {}.
static func aimed(feet: Vector3, heading: float) -> Dictionary:
	if Game.traveling:
		return {}
	var ahead := Vector2(-sin(heading), -cos(heading))
	var best := {}
	var nearest := REACH_M
	for mechanism: Dictionary in Game.session.get_mechanisms():
		var away := place_of(mechanism) - feet
		if (mechanism.done and not mechanism.ride) or not away.is_finite() or absf(away.y) > REACH_M:
			continue
		var toward := Vector2(away.x, away.z)
		var in_front: bool = mechanism.ride or toward.length() < POINT_BLANK_M or toward.normalized().dot(ahead) > CONE_COS
		if toward.length() < nearest and in_front:
			nearest = toward.length()
			best = mechanism
	return best


## Ce que fait E sur ce mécanisme ; s'il refuse, ce qu'il manque.
static func use_of(mechanism: Dictionary) -> String:
	if not mechanism.missing.is_empty():
		return "Il manque : %s" % name_of(mechanism.missing[0])
	var short := lacking(mechanism)
	if short != "":
		return "Il faut : %s" % short
	if mechanism.ride:
		return "Partir"
	if mechanism.keypad:
		return "Taper le code"
	match mechanism.grants:
		"gate_open": return "Poser la Grande Clé"
		"wall_down": return "Abaisser"
	return "Remettre le courant" if mechanism.switch else "Ramasser"
