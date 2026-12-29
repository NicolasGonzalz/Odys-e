class_name MeshSmoother
## Adoucit un modèle à facettes : les faces voisines presque alignées partagent leur éclairage,
## les vraies arêtes (planche, toit, lame) restent nettes.

const SHARP_ANGLE_DEG := 50.0 # au-delà, l'arête entre deux faces reste nette
const BULGE := 0.75 # 0 : milieux à plat, 1 : tout le bombé
const SPLIT := [0, 3, 5, 3, 1, 4, 5, 4, 2, 3, 4, 5] # les quatre triangles d'un triangle coupé
const LOD_MERGE_ANGLE := 60.0
const LOD_SPLIT_ANGLE := 25.0
const WELD_M := 0.0005 # deux sommets plus proches que ça sont le même point


## `sharp_angle` : au-delà, une arête reste nette. `rounded` : bombe aussi les formes (quatre fois
## plus de triangles de près, allégés au loin), pour les feuillages et les rochers.
static func smooth(mesh: Mesh, sharp_angle := SHARP_ANGLE_DEG, rounded := false) -> ArrayMesh:
	var builder := ImporterMesh.new() # sait fabriquer les versions allégées vues de loin
	for surface in mesh.get_surface_count():
		var tool := SurfaceTool.new()
		tool.create_from(mesh, surface)
		tool.deindex()
		var arrays := tool.commit_to_arrays()
		arrays[Mesh.ARRAY_TANGENT] = null
		arrays[Mesh.ARRAY_NORMAL] = _soft_normals(arrays[Mesh.ARRAY_VERTEX], sharp_angle)
		if rounded:
			arrays = _rounded(arrays)
		tool.create_from_arrays(arrays)
		tool.index() # les sommets devenus identiques fusionnent
		builder.add_surface(Mesh.PRIMITIVE_TRIANGLES, tool.commit_to_arrays(), [], {},
			mesh.surface_get_material(surface))
	builder.generate_lods(LOD_MERGE_ANGLE, LOD_SPLIT_ANGLE, [])
	return builder.get_mesh()


## Coupe chaque triangle en quatre et pousse les milieux d'arêtes vers la surface courbe que
## décrivent les normales (tessellation de Phong).
static func _rounded(arrays: Array) -> Array:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var out_points := PackedVector3Array()
	var out_normals := PackedVector3Array()
	var out_uvs := PackedVector2Array()
	for i in range(0, points.size(), 3):
		var p: Array[Vector3] = [points[i], points[i + 1], points[i + 2]]
		var n: Array[Vector3] = [normals[i], normals[i + 1], normals[i + 2]]
		for k in 3: # milieux : 3 = entre 0 et 1, 4 = entre 1 et 2, 5 = entre 2 et 0
			var next := (k + 1) % 3
			p.append(_bulged_middle(p[k], p[next], n[k], n[next]))
			n.append((n[k] + n[next]).normalized())
		for corner: int in SPLIT:
			out_points.append(p[corner])
			out_normals.append(n[corner])
			if not uvs.is_empty():
				out_uvs.append(uvs[i]) # une face = une couleur de la palette
	var rounded := []
	rounded.resize(Mesh.ARRAY_MAX)
	rounded[Mesh.ARRAY_VERTEX] = out_points
	rounded[Mesh.ARRAY_NORMAL] = out_normals
	if not uvs.is_empty():
		rounded[Mesh.ARRAY_TEX_UV] = out_uvs
	return rounded


static func _bulged_middle(a: Vector3, b: Vector3, normal_a: Vector3, normal_b: Vector3) -> Vector3:
	var middle := (a + b) / 2.0
	var on_a := middle - normal_a * (middle - a).dot(normal_a)
	var on_b := middle - normal_b * (middle - b).dot(normal_b)
	return middle.lerp((on_a + on_b) / 2.0, BULGE)


## Une normale par coin de triangle : moyenne des faces du même point, pondérée par leur aire,
## sans celles qui tournent de plus de `sharp_angle` degrés.
static func _soft_normals(corners: PackedVector3Array, sharp_angle: float) -> PackedVector3Array:
	var faces := _face_normals(corners)
	var around := _faces_by_point(corners)
	var limit := cos(deg_to_rad(sharp_angle))

	var normals := PackedVector3Array()
	normals.resize(corners.size())
	for i in corners.size():
		var own := faces[i / 3]
		var direction := own.normalized()
		var sum := Vector3.ZERO
		for face: int in around[_key(corners[i])]:
			if faces[face].normalized().dot(direction) >= limit:
				sum += faces[face]
		normals[i] = sum.normalized() if sum.length_squared() > 0.0 else Vector3.UP
	return normals


## Normale de chaque triangle, de longueur proportionnelle à son aire (sens horaire de Godot).
static func _face_normals(corners: PackedVector3Array) -> PackedVector3Array:
	var normals := PackedVector3Array()
	for i in range(0, corners.size(), 3):
		normals.append((corners[i + 2] - corners[i]).cross(corners[i + 1] - corners[i]))
	return normals


static func _faces_by_point(corners: PackedVector3Array) -> Dictionary:
	var around := {}
	for i in corners.size():
		var key := _key(corners[i])
		if not around.has(key):
			around[key] = PackedInt32Array()
		around[key].append(i / 3)
	return around


static func _key(point: Vector3) -> Vector3i:
	return Vector3i((point / WELD_M).round())
