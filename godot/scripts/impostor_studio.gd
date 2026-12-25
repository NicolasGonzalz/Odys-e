class_name ImpostorStudio
extends Node
## Photographie les grands modèles du décor sous plusieurs angles, une fois au chargement : au loin, le jeu dessine
## une image plate (deux triangles) au lieu de l'arbre ou de l'immeuble entier (shaders/impostor.gdshader).

const VIEWS := 8
const TILE_PX := 192.0 # plus grand côté d'une photo
const MARGIN := 1.05
const FACE := preload("res://shaders/impostor.gdshader")
const NORMALS := preload("res://shaders/impostor_normals.gdshader")


## Vrai si l'image coûte vraiment moins cher que le modèle. `looks` : [[Mesh, Transform3D]…], voir Models.meshes.
static func is_worth_it(looks: Array) -> bool:
	var triangles := 0
	for look: Array in looks:
		for surface in look[0].get_surface_count():
			triangles += look[0].surface_get_arrays(surface)[Mesh.ARRAY_INDEX].size() / 3
	return triangles > 1200 and bounds(looks).size.y > 5.0


static func bounds(looks: Array) -> AABB:
	var box: AABB = looks[0][1] * looks[0][0].get_aabb()
	for look: Array in looks:
		box = box.merge(look[1] * look[0].get_aabb())
	return box


## L'image plate du modèle, prête à dessiner ; à attendre (`await`), quelques images de jeu.
func shoot(looks: Array) -> Mesh:
	var box := bounds(looks)
	var reach := maxf(Vector2(box.position.x, box.position.z).length(), Vector2(box.end.x, box.end.z).length())
	reach = maxf(reach, maxf(Vector2(box.end.x, box.position.z).length(), Vector2(box.position.x, box.end.z).length()))
	var frame := Vector2(reach * 2.0, box.size.y) * MARGIN

	var colors := _stage(looks, frame, box.get_center().y, null)
	var normal_paint := ShaderMaterial.new()
	normal_paint.shader = NORMALS
	var normals := _stage(looks, frame, box.get_center().y, normal_paint)
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var paint := ShaderMaterial.new()
	paint.shader = FACE
	paint.set_shader_parameter("views", float(VIEWS))
	paint.set_shader_parameter("colors", _develop(colors))
	paint.set_shader_parameter("normals", _develop(normals))
	return _card(frame, box.get_center().y, paint)


## Une scène à part : le modèle en VIEWS exemplaires côte à côte, chacun tourné d'un cran de plus, sans lumière.
func _stage(looks: Array, frame: Vector2, middle: float, paint: Material) -> SubViewport:
	var stage := SubViewport.new()
	stage.own_world_3d = true
	stage.transparent_bg = true
	stage.debug_draw = Viewport.DEBUG_DRAW_UNSHADED
	stage.render_target_update_mode = SubViewport.UPDATE_ONCE
	stage.size = Vector2i((Vector2(frame.x * VIEWS, frame.y) * TILE_PX / maxf(frame.x, frame.y)).ceil())
	for k in VIEWS:
		var pose := Transform3D(Basis(Vector3.UP, -TAU * k / VIEWS), Vector3((k - (VIEWS - 1) / 2.0) * frame.x, 0.0, 0.0))
		for look: Array in looks:
			var model := MeshInstance3D.new()
			model.mesh = look[0]
			model.transform = pose * look[1]
			model.material_override = paint
			model.lod_bias = 100.0
			stage.add_child(model)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = frame.y
	camera.position = Vector3(0.0, middle, 300.0)
	camera.far = 600.0
	stage.add_child(camera)
	add_child(stage)
	return stage


func _develop(stage: SubViewport) -> ImageTexture:
	var photo := stage.get_texture().get_image()
	stage.queue_free()
	photo.convert(Image.FORMAT_RGBA8)
	photo.fix_alpha_edges()
	photo.generate_mipmaps()
	return ImageTexture.create_from_image(photo)


static func _card(frame: Vector2, middle: float, paint: Material) -> Mesh:
	var card := QuadMesh.new()
	card.size = frame
	card.center_offset = Vector3(0.0, middle, 0.0)
	card.material = paint
	return card
