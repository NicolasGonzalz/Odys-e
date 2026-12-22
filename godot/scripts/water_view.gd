class_name WaterView
## L'eau : un seul plan au niveau 0 m (rivière, lacs, étangs, marais), en grandes facettes qui
## ondulent doucement ; de la glace posée sur les lacs gelés.

const WATER := preload("res://shaders/water.gdshader")
const FACET_M := 24.0
const ICE_COLOR := Color(0.82, 0.90, 0.95)


## `world_size` : taille de la carte en mètres (x, z) ; `lakes` : voir DecorFile.
static func build(world_size: Vector2, lakes: Array) -> Node3D:
	var root := Node3D.new()
	root.name = "Water"
	root.add_child(_surface(world_size))
	for lake: Dictionary in lakes:
		if lake.get("frozen", false):
			root.add_child(_ice(lake))
	return root


static func _surface(world_size: Vector2) -> MeshInstance3D:
	var plane := PlaneMesh.new()
	plane.size = world_size
	plane.subdivide_width = int(world_size.x / FACET_M)
	plane.subdivide_depth = int(world_size.y / FACET_M)
	var material := ShaderMaterial.new()
	material.shader = WATER
	var view := MeshInstance3D.new()
	view.mesh = plane
	view.material_override = material
	view.position = Vector3(world_size.x / 2.0, 0.0, world_size.y / 2.0)
	view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return view


static func _ice(lake: Dictionary) -> MeshInstance3D:
	var disc := CylinderMesh.new()
	disc.top_radius = lake.radius_m * 1.05
	disc.bottom_radius = lake.radius_m * 1.05
	disc.height = 0.3
	disc.radial_segments = 14
	disc.rings = 1
	var material := ShaderMaterial.new()
	material.shader = preload("res://shaders/flat.gdshader")
	material.set_shader_parameter("albedo", ICE_COLOR)
	var view := MeshInstance3D.new()
	view.mesh = disc
	view.material_override = material
	view.position = Vector3(lake.center[0], 0.1, lake.center[1])
	return view
