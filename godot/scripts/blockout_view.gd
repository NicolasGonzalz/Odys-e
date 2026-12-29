extends Node3D
## Les volumes de collision du blockout (murs, sols, plafonds du bunker…), affichés tels quels
## en attendant les vrais décors : ce sont eux qui arrêtent le joueur. Ceux du décor (troncs,
## rochers, murs des maisons) ne sont pas dessinés : leurs modèles le sont. Dans les grottes, CaveView
## les habille : dress_caves masque ceux qu'elle remplace.

const CAVE_ROCK := preload("res://shaders/cave_rock.gdshader")

var _views: Array = [] # [MeshInstance3D, boîte] pour chaque volume affiché


func _ready() -> void:
	var material := _concrete()
	for box: Dictionary in Game.world.get_boxes():
		if box.decor: # le modèle du décor se montre déjà (DecorView)
			continue
		var view := _view_of(box, material)
		add_child(view)
		_views.append([view, box])


## Grottes (voir CaveView) : l'intérieur et l'encadrement (auvent, rochers, tout ce qui dépasse
## devant la falaise) sont masqués : parois, voûte, arche et rochers les remplacent. Les bouchons
## de roche derrière la face de la falaise (tranches de 1 m au-dessus de la voûte, qui comblent
## le trou du relief) restent visibles en roche moussue.
func dress_caves(caves: Array) -> void:
	var rock := ShaderMaterial.new()
	rock.shader = CAVE_ROCK
	rock.set_shader_parameter("albedo", Color(0.50, 0.48, 0.44))
	rock.set_shader_parameter("moss", 1.0)
	rock.set_shader_parameter("darkest", 1.0) # dehors : pas d'ombre de grotte
	for cave: Dictionary in caves:
		var to_local := CaveView.frame(cave).affine_inverse()
		for entry: Array in _views:
			var local: Vector3 = to_local * (entry[1].center as Vector3)
			if not _inside(cave, local):
				continue
			var size: Vector3 = entry[1].size
			var plug: bool = size.x <= 1.5 and local.y - size.y / 2.0 >= cave.tunnel[2] - 0.4
			var in_chamber: bool = local.x - size.x / 2.0 <= -cave.tunnel[0] + 0.1 # il se verrait de dedans, dans une salle plus haute
			if plug and local.x < 0.0 and not in_chamber:
				entry[0].material_override = rock
			else:
				entry[0].visible = false


## Centre de stase (voir StasisView) : les cylindres provisoires des capsules sont remplacés
## par le vrai modèle.
func dress_stasis(stasis: Dictionary) -> void:
	if stasis.is_empty():
		return
	var center := Vector3(stasis.pos[0], stasis.floor_m, stasis.pos[1])
	for entry: Array in _views:
		var box: Dictionary = entry[1]
		if box.cylinder and (box.center as Vector3).distance_to(center) < 12.0:
			entry[0].visible = false


## Lumières du centre de stase (decor.bin, positions en mètres, z vers le haut) : sans elles,
## la salle des capsules et le couloir ne sont éclairés que par le ciel.
func add_lights(lights: Array) -> void:
	for light: Dictionary in lights:
		var at: Array = light.pos
		var color: Array = light.color
		var lamp := OmniLight3D.new()
		lamp.position = Vector3(at[0], at[2], at[1])
		lamp.light_color = Color(color[0], color[1], color[2])
		lamp.light_energy = 1.6
		lamp.omni_range = light.radius_m
		lamp.omni_attenuation = 1.2
		lamp.shadow_enabled = true
		lamp.distance_fade_enabled = true
		lamp.distance_fade_begin = 80.0
		lamp.distance_fade_length = 20.0
		ShelterPower.watch(lamp)
		add_child(lamp)


## Béton du centre de stase et des ruines : teinte qui varie d'une facette à l'autre, sans mousse
## (il est surtout à l'intérieur) ni l'ombre des grottes.
static func _concrete() -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = CAVE_ROCK
	material.set_shader_parameter("albedo", Color(0.56, 0.55, 0.51))
	material.set_shader_parameter("variation", 0.1)
	material.set_shader_parameter("moss", 0.0)
	material.set_shader_parameter("darkest", 1.0)
	return material


static func _inside(cave: Dictionary, local: Vector3) -> bool:
	var length: float = cave.tunnel[0] + cave.chamber[0] + 2.0 * cave.wall_m + 1.0
	var half: float = maxf(cave.tunnel[1], cave.chamber[1]) / 2.0 + cave.wall_m + 4.0
	return local.x > -length and local.x < 4.0 and absf(local.z) < half


func _view_of(box: Dictionary, material: Material) -> MeshInstance3D:
	var view := MeshInstance3D.new()
	var size: Vector3 = box.size
	if box.cylinder:
		var cylinder := CylinderMesh.new()
		cylinder.top_radius = 0.5
		cylinder.bottom_radius = 0.5
		cylinder.height = 1.0
		view.mesh = cylinder
	else:
		view.mesh = BoxMesh.new()
	view.material_override = material
	view.position = box.center
	view.rotation.y = box.rotation_y
	view.scale = size
	return view
