extends Node3D
## Le décor dispersé sur la carte (arbres, herbes, rochers, immeubles…), lu dans decor.bin.
## Seulement de l'affichage : rien ici ne bloque le joueur (les collisions sont celles du fichier
## monde). Dessiné par carrés (voir FAR_CELL), un MultiMesh par élément et par carré, masqué au-delà
## de sa distance d'affichage.

## Taille des carrés (m). Godot choisit le niveau de détail et mesure la distance d'affichage par
## carré entier : trop grands, tous les arbres autour du joueur sont dessinés en plein détail et les
## fleurs proches disparaissent quand le centre du carré est loin.
const FAR_CELL := 96.0
const NEAR_CELL := 48.0 # éléments masqués avant NO_SHADOW_BELOW
const FAR := 1500.0 # distance d'affichage des éléments sans limite (cull_m = 0)
const NO_SHADOW_BELOW := 150.0 # les petits éléments (herbe, fleurs) ne projettent pas d'ombre

## Au-delà (m, mesuré au centre du carré), les grands modèles deviennent des images plates (ImpostorStudio).
const IMPOSTOR_FROM := 125.0

const WALL := "muraille_racines" # l'élément qui s'effondre avec la trame (WallView)

var _built := false
var _wall := WallView.new()
var _to_shoot: Array[Dictionary] = [] # {looks, near, cells, cull, home}


func _process(_delta: float) -> void:
	if _built or not Game.world.is_loaded():
		return
	_built = true
	var decor := DecorFile.read(GamePaths.decor_file())
	Places.learn(decor)
	Zones.learn(decor)
	PlacesKnown.learn(decor)
	add_child(_wall)
	for element: Dictionary in decor.get("elements", []):
		_add_element(element)
	add_child(WaterView.build(Game.world.get_size(), decor.get("lakes", [])))
	add_child(TrackView.build(decor.get("tracks", [])))
	add_child(CaveView.build(decor.get("caves", [])))
	add_child(StasisView.build(decor.get("stasis", {})))
	for flood: Dictionary in decor.get("floods", []):
		add_child(FloodView.build(flood))
	add_child(MarshAir.build(decor.get("clouds", [])))
	add_child(MetroView.build(decor.get("metros", [])))
	add_child(CellarView.build(decor.get("cellars", [])))
	add_child(GrandBunkerView.build(decor.get("bunkers", [])))
	add_child(QuestProps.build(decor.get("story", {})))
	add_child(RideView.build(decor.get("story", {})))
	add_child(SnowAir.build(decor.get("storms", [])))
	var blockout := get_node_or_null("../Blockout")
	if blockout:
		blockout.dress_caves(decor.get("caves", []))
		blockout.dress_stasis(decor.get("stasis", {}))
		blockout.add_lights(decor.get("lights", []))
	if DisplayServer.get_name() != "headless":
		_shoot_impostors()


func _add_element(element: Dictionary) -> void:
	var variants: Array = element.get("variants", [])
	if variants.size() > 1: # une instance sur n pour chaque modèle (couleurs des voitures…)
		for k in variants.size():
			var part := element.duplicate()
			part.mesh = variants[k]
			part.variants = []
			part.instances = _every_nth(element.instances, k, variants.size())
			_add_element(part)
		return
	var looks := _looks(element)
	var cull: float = element.cull_m if element.cull_m > 0 else FAR
	var cell_size := NEAR_CELL if cull < NO_SHADOW_BELOW else FAR_CELL
	var cells := _transforms_by_cell(element.instances, cell_size, element.get("sink_m", 0.0),
		element.get("footprint_m", 0.0), not element.get("collision", false))
	var home: Node3D = _wall if element.get("name", "") == WALL else self
	var near := {} # carré -> ses vues en plein détail
	for cell: Vector2i in cells:
		near[cell] = []
		for look: Array in looks:
			var view := _cell_view(look[0], look[1], cells[cell], cull, cell_size)
			view.lod_bias = element.get("lod_bias", 1.0) # grand lieu où l'on entre : gardé en plein détail
			home.add_child(view)
			near[cell].append(view)
	if cull > IMPOSTOR_FROM * 2.0 and element.get("lod_bias", 1.0) <= 1.0 and element.get("emissive", 0) == 0 and ImpostorStudio.is_worth_it(looks):
		_to_shoot.append({"looks": looks, "near": near, "cells": cells, "cull": cull, "home": home})


## Un modèle après l'autre ; tant que son image n'est pas prête, il reste dessiné en entier jusqu'au bout.
func _shoot_impostors() -> void:
	var studio := ImpostorStudio.new()
	add_child(studio)
	for job in _to_shoot:
		var card := await studio.shoot(job.looks)
		for cell: Vector2i in job.cells:
			_swap_far(card, job.cells[cell], job.near[cell], job.cull, job.home)
	_to_shoot.clear()
	studio.queue_free()


## Au loin, l'image prend la place du modèle : même boîte pour les deux, donc même distance mesurée, sans trou.
func _swap_far(card: Mesh, transforms: Array, near: Array, cull: float, home: Node3D) -> void:
	var box: AABB = near[0].multimesh.get_aabb()
	for view: MultiMeshInstance3D in near:
		box = box.merge(view.multimesh.get_aabb())
	var far := _cell_view(card, Transform3D.IDENTITY, transforms, cull, FAR_CELL)
	far.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	far.visibility_range_begin = IMPOSTOR_FROM
	far.custom_aabb = box.grow(1.0)
	home.add_child(far)
	for view: MultiMeshInstance3D in near:
		view.custom_aabb = far.custom_aabb
		view.visibility_range_end = IMPOSTOR_FROM


## Les instances n° k, k + n, k + 2n… (7 valeurs chacune, voir DecorFile).
func _every_nth(values: PackedFloat32Array, k: int, n: int) -> PackedFloat32Array:
	var kept := PackedFloat32Array()
	for i in range(k * 7, values.size(), n * 7):
		kept.append_array(values.slice(i, i + 7))
	return kept


## [[Mesh, Transform3D dans l'élément]…] : le modèle Blender, sinon les formes provisoires.
func _looks(element: Dictionary) -> Array:
	var looks := Models.meshes(element.mesh) if element.mesh != "" else []
	if looks.is_empty():
		looks = [[DecorShapes.build(element.parts, element.get("emissive", 0.0)), Transform3D.IDENTITY]]
	return looks


## Carré (Vector2i) -> [Transform3D…] des instances, ancrées dans le sol.
## `plant` : élément traversable (herbe, fleurs, fougères…), qu'on ne pose pas sous un volume du
## décor (pas d'herbe qui traverse le toit d'une voiture ou le plancher d'une maison).
func _transforms_by_cell(values: PackedFloat32Array, cell_size: float, sink: float, footprint: float,
		plant: bool) -> Dictionary:
	var cells := {}
	for i in range(0, values.size(), 7):
		if plant and Game.world.is_under_decor(Vector3(values[i], 0.0, values[i + 1])):
			continue
		var at := _on_ground(values[i], values[i + 1], values[i + 2], footprint)
		at.y -= sink
		var basis := Basis(Vector3.UP, -deg_to_rad(values[i + 3]))
		basis = basis * Basis.from_scale(Vector3(values[i + 4], values[i + 6], values[i + 5]))
		var cell := Vector2i(floori(at.x / cell_size), floori(at.z / cell_size))
		if not cells.has(cell):
			cells[cell] = []
		cells[cell].append(Transform3D(basis, at))
	return cells


## Le plan pose les éléments sur un relief à 4 m près : on les recale sur le vrai sol, au plus bas
## de leur appui (rayon `footprint` autour du pied), pour qu'aucun bord ne flotte sur une pente.
func _on_ground(x: float, y: float, z: float, footprint: float) -> Vector3:
	var lowest := _ground_at(x, y, z)
	if footprint > 0.0:
		for offset: Vector2 in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
			lowest = minf(lowest, _ground_at(x + offset.x * footprint, y + offset.y * footprint, z))
	return Vector3(x, lowest, y)


func _ground_at(x: float, y: float, z: float) -> float:
	var ground := Game.world.ground_below_without_decor(Vector3(x, z + 2.0, y))
	return ground if ground > z - 3.0 else z


func _cell_view(mesh: Mesh, inside: Transform3D, transforms: Array, cull: float,
		cell_size: float) -> MultiMeshInstance3D:
	var multimesh := MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = mesh
	multimesh.instance_count = transforms.size()
	for i in transforms.size():
		multimesh.set_instance_transform(i, transforms[i] * inside)
	var view := MultiMeshInstance3D.new()
	view.multimesh = multimesh
	view.visibility_range_end = cull + cell_size * 0.7 # mesuré au centre du carré : on ajoute sa demi-diagonale
	if cull < NO_SHADOW_BELOW:
		view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return view
