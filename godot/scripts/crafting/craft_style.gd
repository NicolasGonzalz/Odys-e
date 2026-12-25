class_name CraftStyle
## Comment on fabrique, selon le poste : le rythme des coups, l'outil, ce qui saute et ce qu'on entend.

## Poste -> réglages. `period` : secondes entre deux coups ; `tool` : objet tenu ; `burst` : éclats (Burst).
const STYLES := {
	"hand": {"period": 0.62, "tool": "", "burst": "scraps", "amount": 1.0, "sound": "fabrique", "db": -3.0},
	"workbench": {"period": 0.72, "tool": "hammer", "burst": "chips", "amount": 1.0, "sound": "fabrique", "db": 0.0},
	"forge": {"period": 0.86, "tool": "hammer", "burst": "spark", "amount": 1.0, "sound": "pioche_minerai", "db": -2.0},
}


static func of(station: String) -> Dictionary:
	return STYLES.get(station, STYLES.hand)


static func recipe(key: String) -> Dictionary:
	for shown: Dictionary in Game.catalog.get_recipes():
		if shown.key == key:
			return shown
	return {}
