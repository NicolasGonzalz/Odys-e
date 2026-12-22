class_name ResourceLooks
## L'apparence d'une ressource récoltable selon sa forme (data/resources.txt) : un modèle quand
## il existe, sinon une forme provisoire aux proportions du client de debug.

const MODELS := {
	"tree": "vegetation/sapin",
}

## Forme, taille (m) et teinte des formes provisoires.
const SHAPES := {
	"tree": ["cylinder", Vector3(0.65, 4.0, 0.65), Color8(110, 72, 40)],
	"rock": ["box", Vector3(1.4, 1.0, 1.2), Color8(130, 130, 130)],
	"bush": ["sphere", Vector3(1.2, 1.0, 1.2), Color8(70, 140, 60)],
	"vein": ["box", Vector3(1.2, 0.6, 1.2), Color8(90, 60, 50)],
	"pebble": ["box", Vector3(0.35, 0.18, 0.28), Color8(140, 140, 145)],
	"log": ["cylinder", Vector3(0.26, 0.9, 0.26), Color8(120, 80, 45)],
}

const DEPLETED_SCALE := 0.6


static func build(shape: String) -> Node3D:
	if MODELS.has(shape):
		var model := Models.instantiate(MODELS[shape])
		if model:
			return model
	var look: Array = SHAPES.get(shape, ["box", Vector3(0.8, 0.8, 0.8), Color8(200, 122, 255)])
	var view := Models.shape(look[0], look[1], look[2])
	if shape == "log":
		view.rotation.z = PI / 2.0 # tronc couché
	return view
