class_name HarvestSounds
## Le bruit de la récolte et de la fouille, à l'endroit du coup : les joueurs proches l'entendent.

const STRIKE_REACH_M := 75.0
const SEARCH_REACH_M := 30.0
const FALL_REACH_M := 190.0
const PICK_UP_DELAY := 0.42 # l'objet vole jusqu'à la main (ResourceFx.fly_to)


static func strike(world: Node, shape: String, tool: String, at: Vector3) -> void:
	match shape:
		"tree":
			var axe := tool.ends_with("_axe")
			Sounds.play_at(world, "hache_bois" if axe else "coup_mat", at, STRIKE_REACH_M)
		"rock", "vein":
			var pickaxe := tool.ends_with("_pickaxe")
			Sounds.play_at(world, ("pioche_minerai" if shape == "vein" else "pioche_pierre") if pickaxe else "coup_mat", at, STRIKE_REACH_M)
		"bush":
			Sounds.play_at(world, "feuilles", at, SEARCH_REACH_M)
		"crate":
			Sounds.play_at(world, "caisse", at, SEARCH_REACH_M)
		"cabinet":
			Sounds.play_at(world, "armoire", at, SEARCH_REACH_M)
		"shelf":
			Sounds.play_at(world, "rayon", at, SEARCH_REACH_M)


## La ressource est épuisée.
static func finish(world: Node, shape: String, at: Vector3) -> void:
	match shape:
		"tree":
			Sounds.play_at(world, "arbre_craque", at + Vector3.UP * 2.0, FALL_REACH_M)
		"rock", "vein":
			Sounds.play_at(world, "rocher_casse", at, STRIKE_REACH_M)


static func trunk_lands(world: Node, at: Vector3) -> void:
	Sounds.play_at(world, "arbre_tombe", at, FALL_REACH_M, 2.0)


## L'objet récolté arrive dans la main du joueur.
static func pick_up() -> void:
	Game.get_tree().create_timer(PICK_UP_DELAY).timeout.connect(func() -> void: Sounds.play_self("ramasse", -3.0))
