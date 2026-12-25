class_name CellarView
## La cave de décontamination (arène du Décontamineur) : la pénombre, les lampes encore allumées, la lueur du produit et une
## vapeur basse. Les murs sont un modèle du décor (art/blender/modeles/ruines/cave_decontamination.py).
##
## Repère local : x selon la longueur, y vers le haut depuis le sol de la cave, z sur le côté.

const ROOM := Vector3(26.0, 6.0, 18.0)
const GLOOM := Color(0.34, 0.32, 0.36)
const LAMP := Color(1.0, 0.76, 0.40)
const OOZE := Color(0.50, 1.0, 0.32)
const VAPOR := Color(0.62, 0.80, 0.42)
const SKYLIGHT := Color(0.78, 0.66, 1.0)


## `cellars` : voir DecorFile (en-tête « cellars »).
static func build(cellars: Array) -> Node3D:
	var root := Node3D.new()
	root.name = "Cellars"
	for cellar: Dictionary in cellars:
		root.add_child(_cellar(cellar))
	return root


static func _cellar(cellar: Dictionary) -> Node3D:
	var node := Node3D.new()
	node.position = Vector3(cellar.pos[0], cellar.floor_m, cellar.pos[1])
	node.rotation.y = -deg_to_rad(cellar.yaw_deg)
	node.add_child(_gloom())
	node.add_child(_vapor())
	node.add_child(_skylight())
	for x: float in [-6.0, 6.0]:
		for z: float in [-5.0, 5.0]:
			node.add_child(_lamp(Vector3(x, 3.6, z), LAMP, 1.5, 9.0))
	for z: float in [-6.0, 6.0]:
		node.add_child(_lamp(Vector3(-9.2, 1.9, z * 0.9), OOZE, 1.1, 6.0))
		node.add_child(_lamp(Vector3(0.0, 1.9, z), OOZE, 1.1, 6.0))
	node.add_child(_lamp(Vector3(12.4, 3.4, 0.0), LAMP, 1.2, 7.0))
	return node


## Le ciel n'entre que par le trou : cette sonde remplace sa lumière ailleurs.
static func _gloom() -> ReflectionProbe:
	var probe := ReflectionProbe.new()
	probe.size = ROOM + Vector3(1.0, 0.0, 1.0)
	probe.position.y = ROOM.y / 2.0
	probe.interior = true
	probe.ambient_mode = ReflectionProbe.AMBIENT_COLOR
	probe.ambient_color = GLOOM
	probe.ambient_color_energy = 0.7
	probe.blend_distance = 0.8
	probe.update_mode = ReflectionProbe.UPDATE_ONCE
	return probe


## Une nappe de vapeur aux genoux.
static func _vapor() -> FogVolume:
	var fog := FogMaterial.new()
	fog.density = 0.10
	fog.albedo = VAPOR
	fog.emission = VAPOR * 0.05
	fog.edge_fade = 0.4
	fog.height_falloff = 1.6
	var volume := FogVolume.new()
	volume.shape = RenderingServer.FOG_VOLUME_SHAPE_BOX
	volume.size = Vector3(ROOM.x, 2.2, ROOM.z)
	volume.position.y = 1.0
	volume.material = fog
	return volume


## Le jour violet qui tombe par le plancher crevé.
static func _skylight() -> SpotLight3D:
	var light := SpotLight3D.new()
	light.position.y = 11.0
	light.rotation.x = -PI / 2.0
	light.spot_range = 13.0
	light.spot_angle = 24.0
	light.light_color = SKYLIGHT
	light.light_energy = 5.0
	light.light_volumetric_fog_energy = 2.5
	light.shadow_enabled = true
	light.distance_fade_enabled = true
	light.distance_fade_begin = 60.0
	light.distance_fade_length = 20.0
	return light


static func _lamp(at: Vector3, color: Color, energy: float, reach: float) -> OmniLight3D:
	var light := CaveView.lamp(at, energy, reach)
	light.light_color = color
	return light
