class_name ResourceLooks
## L'apparence d'une ressource récoltable selon sa forme (data/resources.txt) : un modèle quand
## il existe, sinon une forme provisoire aux proportions du client de debug.

## Modèle, échelle et, s'il a une façade, l'angle (°) qui la tourne vers l'avant (le décor et les objets d'inventaire servent aussi de ressources).
const MODELS := {
	"tree": ["vegetation/chene", 0.7],
	"rock": ["vegetation/rocher_mousse", 0.55],
	"bush": ["vegetation/buisson", 0.6],
	"vein": ["ressources/filon", 1.0],
	"pebble": ["ressources/pierre", 1.6],
	"log": ["ressources/buche", 2.0],
	"crate": ["ressources/caisse_survivant", 1.0],
	"cabinet": ["ressources/armoire", 1.0, 90.0],
	"shelf": ["ressources/rayon", 1.0, 90.0],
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

const DEPLETED_SCALE := 0.6


static func build(shape: String) -> Node3D:
	if MODELS.has(shape):
		var model := Models.instantiate(MODELS[shape][0])
		if model:
			model.scale = Vector3.ONE * MODELS[shape][1]
			if MODELS[shape].size() > 2:
				model.rotation_degrees.y = MODELS[shape][2]
			var holder := Node3D.new() # l'échelle « épuisée » s'applique au-dessus de celle du modèle
			holder.add_child(model)
			return holder
	var look: Array = SHAPES.get(shape, ["box", Vector3(0.8, 0.8, 0.8), Color8(200, 122, 255)])
	var view := Models.shape(look[0], look[1], look[2])
	if shape == "log":
		view.rotation.z = PI / 2.0 # tronc couché
	return view
