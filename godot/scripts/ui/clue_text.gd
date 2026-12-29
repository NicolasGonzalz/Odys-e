class_name ClueText
## Le texte d'un indice tel que le bracelet l'affiche : la version abîmée quand il est chiffré
## pour un autre survivant, sinon le texte complet, suivi du souvenir s'il est le sien.


static func of(clue: Dictionary, entry: Dictionary) -> String:
	if clue.is_empty():
		return ""
	if entry.get("generic", false):
		return clue.get("generic", "")
	var text: String = clue.get("text", "")
	var mine: bool = clue.get("owner", -1) >= 0 and clue.owner == Game.session.get_my_survivor()
	if mine and clue.get("memory", "") != "":
		text += "\n\nSouvenir : " + clue.memory
	return text
