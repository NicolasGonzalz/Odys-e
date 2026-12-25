class_name SurvivalNotes
## Les pages du carnet de survie (docs/BRACELET.md § 5), écrites à partir des données : le serveur ne dit que « une
## première fois », de quelle sorte, et de quoi.

const TITLES := {
	OdysseeSession.NOTE_HARVESTED: "Récolté", OdysseeSession.NOTE_CRAFTED: "Fabriqué",
	OdysseeSession.NOTE_CONSUMED: "Goûté", OdysseeSession.NOTE_HUNTED: "Chassé",
}


## {title, text, icon}
static func page(kind: int, subject: int) -> Dictionary:
	match kind:
		OdysseeSession.NOTE_HARVESTED:
			return _harvested(_at(Game.catalog.get_resource_types(), subject))
		OdysseeSession.NOTE_CRAFTED:
			return _crafted(_at(Game.catalog.get_recipes(), subject))
		OdysseeSession.NOTE_CONSUMED:
			return _consumed(_at(Game.catalog.get_items(), subject))
		OdysseeSession.NOTE_HUNTED:
			var creature := _at(Game.catalog.get_creatures(), subject)
			return {"title": creature.get("name", ""), "text": "Se dépèce une fois à terre", "icon": "viande"}
	return {"title": "", "text": "", "icon": ""}


static func _harvested(type: Dictionary) -> Dictionary:
	var model: String = type.get("item_model", "")
	var given := ""
	for item: Dictionary in Game.catalog.get_items():
		if item.model == model and model != "":
			given = item.name
	return {"title": type.get("name", ""), "text": "Donne : %s" % given if given != "" else "", "icon": model.get_file()}


static func _crafted(recipe: Dictionary) -> Dictionary:
	return {"title": recipe.get("name", ""), "text": recipe.get("ingredients", ""), "icon": recipe.get("output", {}).get("icon", "")}


static func _consumed(item: Dictionary) -> Dictionary:
	var effects := PackedStringArray()
	for effect: Array in [["eat", "+%d faim"], ["drink", "+%d soif"], ["heal", "+%d santé"], ["hurt", "−%d santé"]]:
		if item.get(effect[0], 0) > 0:
			effects.append(effect[1] % item[effect[0]])
	return {"title": item.get("name", ""), "text": ", ".join(effects), "icon": item.get("icon", "")}


static func _at(all: Array, rank: int) -> Dictionary:
	return all[rank] if rank >= 0 and rank < all.size() else {}
