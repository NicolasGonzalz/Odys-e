class_name ResourceLooks
## L'apparence d'une ressource récoltable selon sa forme (data/resources.txt) : un modèle quand
## il existe, sinon une forme provisoire aux proportions du client de debug.
##
## `build` renvoie un support posé au sol ; son enfant « Body » est ce que les animations bougent
## (voir ResourceFx).

const TREE_SCALE := 0.7
const TREE_SINK_M := 0.24
const TREE_CUT_M := 0.43 # hauteur de la coupe, entre chene_souche et chene_abattu

## Modèle, échelle et, pour un tronc, enfoncement (m) des racines (le décor et les objets d'inventaire servent aussi de ressources). Les meubles : FurnitureLooks.
const MODELS := {
	"tree": ["vegetation/chene", TREE_SCALE, TREE_SINK_M],
	"rock": ["ressources/rocher_a_miner", 0.9],
	"bush": ["vegetation/buisson", 0.6],
	"vein": ["ressources/filon", 1.0],
	"pebble": ["ressources/pierre", 1.6],
	"log": ["ressources/buche", 2.0],
}

## Ce qui reste d'une ressource épuisée, en attendant qu'elle repousse. Un modèle vide : rien.
const DEPLETED := {
	"tree": ["vegetation/chene_souche", TREE_SCALE, TREE_SINK_M],
	"rock": ["ressources/gravats", 0.9],
	"bush": ["vegetation/buisson", 0.26],
	"vein": ["ressources/filon", 0.4],
	"pebble": ["", 1.0],
	"log": ["", 1.0],
}

## Forme, taille (m) et teinte des formes provisoires.
const SHAPES := {
	"tree": ["cylinder", Vector3(0.65, 4.0, 0.65), Color8(110, 72, 40)],
	"rock": ["box", Vector3(1.4, 1.0, 1.2), Color8(130, 130, 130)],
	"bush": ["sphere", Vector3(1.2, 1.0, 1.2), Color8(70, 140, 60)],
	"vein": ["box", Vector3(1.2, 0.6, 1.2), Color8(90, 60, 50)],
	"pebble": ["box", Vector3(0.35, 0.18, 0.28), Color8(140, 140, 145)],
	"log": ["cylinder", Vector3(0.26, 0.9, 0.26), Color8(120, 80, 45)],
	"crate": ["box", Vector3(1.2, 0.8, 0.8), Color8(125, 95, 55)],
	"cabinet": ["box", Vector3(0.6, 2.0, 0.9), Color8(150, 160, 165)],
	"shelf": ["box", Vector3(0.5, 1.9, 1.2), Color8(140, 135, 120)],
}


static func build(shape: String, depleted := false) -> Node3D:
	var holder := Node3D.new()
	var body := _body(shape, depleted)
	body.name = "Body"
	holder.add_child(body)
	return holder


## Ce qui tombe quand l'arbre est abattu : le tronc au-dessus de la coupe, pivot sur la coupe.
static func build_felled_tree() -> Node3D:
	var model := Models.instantiate("vegetation/chene_abattu")
	if model:
		model.scale *= TREE_SCALE
	return model


static func _body(shape: String, depleted: bool) -> Node3D:
	if FurnitureLooks.has(shape):
		var furniture := FurnitureLooks.build(shape, depleted)
		if furniture:
			return furniture
	var body := Node3D.new()
	var look: Array = (DEPLETED if depleted else MODELS).get(shape, ["", 1.0])
	if depleted and look[0] == "":
		return body
	var model := Models.instantiate(look[0])
	if model == null:
		model = _provisional(shape)
	model.scale *= look[1]
	if look.size() > 2:
		model.position.y = -look[2]
	body.add_child(model)
	return body


static func _provisional(shape: String) -> Node3D:
	var look: Array = SHAPES.get(shape, ["box", Vector3(0.8, 0.8, 0.8), Color8(200, 122, 255)])
	var view := Models.shape(look[0], look[1], look[2])
	if shape == "log":
		view.rotation.z = PI / 2.0 # tronc couché
	return view
