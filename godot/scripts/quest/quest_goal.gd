class_name QuestGoal
## Le but du moment (docs/ZONES.md) : une phrase. La boussole n'y mène que si le groupe a déjà découvert l'endroit : le
## reste se cherche, avec les indices et les panneaux. Rien de ce qui est dans l'Abri ou le bunker n'est montré.

## Morceau de clé -> [la zone où il se trouve, ce qu'on y cherche, le nom court, le boss qui le garde].
const GUARDS := {
	"city_shard": ["ville", "Trouver ce que garde le Gardien, en ville", "Le Gardien", "gardien_recrutement"],
	"marsh_shard": ["centrale", "Trouver ce que garde la Mère des marais", "La Mère des marais", "mere_des_marais"],
	"snow_shard": ["portes", "Trouver ce que garde la Sentinelle, au Site des Portes", "La Sentinelle", "sentinelle_portes"],
}
const POWERS := ["barracks_power", "generators_power", "stasis_power"]
const HEART_M := 170.0 # autour du levier : on est dans le cœur de la montagne
const HEART_TOP := 62.0


## {text, name (court), place (Vector3.INF : rien à montrer)}
static func now(feet: Vector3, zone: String) -> Dictionary:
	if not Quest.has("gate_key"):
		return _before_key(zone)
	if not Quest.has("gate_open"):
		return _goal("Poser la Grande Clé dans la Grande Porte", "La Grande Porte", _discovered(Quest.marker_place("grande_porte_socle")))
	if not Quest.has("wall_down"):
		return _in_mountain(feet)
	return _goal("Atteindre l'Arbre-Cœur", "L'Arbre-Cœur", _discovered(PlacesKnown.position_of("arbre_coeur")))


static func _before_key(zone: String) -> Dictionary:
	if not Quest.has("shelter_power"):
		return _goal("Rétablir le courant de l'Abri")
	var missing := Quest.SHARDS.filter(func(shard: String) -> bool: return not Quest.has(shard))
	if missing.is_empty():
		return _recast()
	var here := missing.filter(func(shard: String) -> bool: return GUARDS[shard][0] == zone)
	return _shard(missing[0] if here.is_empty() else here[0])


## Le boss, puis le morceau qu'il a laissé au sol.
static func _shard(shard: String) -> Dictionary:
	for mechanism: Dictionary in Game.session.get_mechanisms():
		if mechanism.grants == shard and mechanism.has("position"):
			return _goal("Ramasser le %s" % Quest.name_of(shard).to_lower(), "Morceau de la Grande Clé", mechanism.position)
	return _goal(GUARDS[shard][1], GUARDS[shard][2], _discovered(Quest.marker_place(GUARDS[shard][3])))


static func _recast() -> Dictionary:
	var mold := Game.session.get_inventory().any(func(slot: Dictionary) -> bool: return slot.get("key", "") == "key_mold")
	return _goal("Refondre la Grande Clé à la forge" if mold else "Tailler le moule de la Grande Clé à l'établi")


static func _in_mountain(feet: Vector3) -> Dictionary:
	var lever := Quest.marker_place("bunker_levier")
	var inside := feet.y < HEART_TOP and Vector2(feet.x - lever.x, feet.z - lever.z).length() < HEART_M
	if not inside:
		return _goal("Descendre au cœur de la montagne")
	var lit := POWERS.filter(Quest.has).size()
	if lit < POWERS.size():
		return _goal("Remettre le courant dans les trois ailes (%d/%d)" % [lit, POWERS.size()])
	return _goal("Trouver ce que commande la salle de contrôle")


## Cet endroit s'il est sur la carte du groupe, sinon rien.
static func _discovered(place: Vector3) -> Vector3:
	return place if PlacesKnown.is_seen(place) else Vector3.INF


static func _goal(text: String, name := "", place := Vector3.INF) -> Dictionary:
	return {"text": text, "name": name, "place": place}
