extends Node3D
## Les volumes de collision de la carte (murs, sols, plafonds du bunker…), affichés tels quels
## en attendant les vrais décors : ce sont eux qui arrêtent le joueur.


func _ready() -> void:
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.55, 0.55, 0.52)
	for box: Dictionary in Game.world.get_boxes():
		add_child(_view_of(box, material))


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
