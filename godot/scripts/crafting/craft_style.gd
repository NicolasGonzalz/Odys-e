class_name CraftStyle
## Comment on fabrique, selon le poste : le rythme des coups, l'outil, ce qui saute et ce qu'on entend.

## Poste -> réglages. `period` : secondes entre deux coups ; `tool` : objet tenu ; `burst` : éclats (Burst).
const STYLES := {
	"hand": {"period": 0.62, "tool": "", "burst": "scraps", "amount": 1.0, "sound": "fabrique", "db": -3.0},
	"workbench": {"period": 0.72, "tool": "hammer", "burst": "chips", "amount": 1.0, "sound": "fabrique", "db": 0.0},
	"campfire": {"period": 1.05, "tool": "", "burst": "wisp", "amount": 1.6, "sound": "gresille", "db": 0.0},
	"forge": {"period": 0.86, "tool": "hammer", "burst": "spark", "amount": 1.0, "sound": "pioche_minerai", "db": -2.0},
}

## Dépecer un animal, vu chez un autre joueur : penché, sans bruit (il vient de la bête).
const CARVING := {"period": 0.35, "tool": "", "burst": "", "amount": 0.0, "sound": "", "db": 0.0, "low": true}

## Recharger une arme, vu chez un autre joueur : les mêmes mains devant soi, sans éclats.
const RELOADS := {
	"pistol": {"period": 0.70, "sound": "balles_glissent", "db": -2.0}, "shotgun": {"period": 0.62, "sound": "cartouche_poussee", "db": 0.0},
	"crossbow": {"period": 1.05, "sound": "corde_cran", "db": -2.0}, "bow": {"period": 0.60, "sound": "fleche_posee", "db": 0.0},
}


static func for_reload(weapon: String) -> Dictionary:
	var style := {"tool": "", "burst": "", "amount": 0.0, "weapon": weapon}
	return style.merged(RELOADS[weapon])


## Le geste d'une recette ; l'eau frémit au lieu de grésiller.
static func for_recipe(shown: Dictionary) -> Dictionary:
	var style := of(shown.get("station", "hand"))
	if shown.get("key", "") == "canteen_clean":
		style = style.merged({"sound": "bout"}, true)
	return style


static func of(station: String) -> Dictionary:
	return STYLES.get(station, STYLES.hand)


static func recipe(key: String) -> Dictionary:
	for shown: Dictionary in Game.catalog.get_recipes():
		if shown.key == key:
			return shown
	return {}
