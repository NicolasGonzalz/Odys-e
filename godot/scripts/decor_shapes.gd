class_name DecorShapes
## Les formes provisoires d'un élément du décor sans modèle Blender (« parts » de elements.json) :
## cubes, cylindres, cônes et sphères à peu de faces, couleur unie, éclairage doux.

const FLAT := preload("res://shaders/flat.gdshader")


## Un maillage avec une surface par forme. `emission` : intensité lumineuse des couleurs.
static func build(parts: Array, emission: float) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	for part: Dictionary in parts:
		var tool := SurfaceTool.new()
		tool.append_from(_primitive(part.shape), 0, _placement(part))
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tool.commit_to_arrays())
		mesh.surface_set_material(mesh.get_surface_count() - 1, _material(part.color, emission))
	return mesh


## Forme de 1 m, centrée sur l'origine, axe vertical selon Y.
static func _primitive(shape: String) -> PrimitiveMesh:
	match shape:
		"cylinder", "cone":
			var cylinder := CylinderMesh.new()
			cylinder.radial_segments = 14
			cylinder.rings = 1
			cylinder.height = 1.0
			cylinder.bottom_radius = 0.5
			cylinder.top_radius = 0.0 if shape == "cone" else 0.5
			return cylinder
		"sphere":
			var sphere := SphereMesh.new()
			sphere.radial_segments = 14
			sphere.rings = 7
			sphere.radius = 0.5
			sphere.height = 1.0
			return sphere
	var box := BoxMesh.new()
	box.size = Vector3.ONE
	return box


## Taille et décalage de la forme (repère de la carte : x est, y sud, z haut) en repère Godot.
static func _placement(part: Dictionary) -> Transform3D:
	var size: Array = part.size
	var offset: Array = part.get("offset", [0, 0, 0])
	var scale := Vector3(size[0], size[2], size[1])
	return Transform3D(Basis.from_scale(scale), Vector3(offset[0], offset[2], offset[1]))


static func _material(color: Array, emission: float) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = FLAT
	material.set_shader_parameter("albedo", Color(color[0], color[1], color[2]))
	material.set_shader_parameter("emission", emission)
	material.set_shader_parameter("faceted", false)
	return material
