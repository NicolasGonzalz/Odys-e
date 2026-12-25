class_name ToolGrip
## Un objet pris dans un poing : le manche passe par l'origine, vers le haut (+Y), le fer regarde devant (-Z).
## Sert à la vue à la 1re personne (HeldItem) comme aux autres survivants (SurvivorBody).

## Objets longs : [hauteur de la prise (m), tour du manche (°) pour que le fer regarde devant].
const GRIPS := {
	"stone_axe": [0.16, -90.0], "metal_axe": [0.18, -90.0], "stone_pickaxe": [0.18, -90.0], "metal_pickaxe": [0.20, -90.0],
	"hammer": [0.10, -90.0], "crowbar": [0.18, -90.0], "torch": [0.16, 0.0], "spear": [0.70, 0.0], "knife": [0.06, -90.0], "bow": [0.65, 90.0],
}
const GRIP_SLICE_M := 0.08 # tranche du manche mesurée pour le centrer dans le poing
const SMALL_M := 0.24 # les autres objets sont ramenés à cette taille, dans la main


static func has_handle(key: String) -> bool:
	return GRIPS.has(key)


static func hold(key: String, model: Node3D) -> Node3D:
	var holder := Node3D.new()
	holder.add_child(model)
	if GRIPS.has(key):
		model.position = -_grip_center(model, GRIPS[key][0])
		holder.rotation_degrees.y = GRIPS[key][1]
		return holder
	if GripPose.GUNS.has(key): # crosse dans le poing, canon (+X du modèle) devant
		model.position = -GripPose.GUNS[key].grip
		holder.rotation_degrees.y = 90.0
		return holder
	var size := 0.01
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		size = maxf(size, part.mesh.get_aabb().get_longest_axis_size() * part.scale.x)
	model.scale *= minf(1.0, SMALL_M / size)
	holder.position = Vector3(0.0, 0.05, -0.02)
	return holder


## Centre du manche à cette hauteur : le pivot du modèle est au milieu de l'outil, fer compris.
static func _grip_center(model: Node3D, height: float) -> Vector3:
	var box := AABB()
	var found := false
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var to_model := transform_in(part, model)
		for vertex in part.mesh.get_faces():
			var at := to_model * vertex
			if absf(at.y - height) > GRIP_SLICE_M:
				continue
			box = box.expand(at) if found else AABB(at, Vector3.ZERO)
			found = true
	var center := box.get_center() if found else Vector3.ZERO
	return Vector3(center.x, height, center.z)


## Encombrement d'un modèle, dans le repère de son parent.
static func bounds(model: Node3D) -> AABB:
	var box := AABB()
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var here := transform_in(part, model) * part.mesh.get_aabb()
		box = here if box.size == Vector3.ZERO else box.merge(here)
	return box


static func transform_in(node: Node3D, root: Node3D) -> Transform3D:
	var total := Transform3D()
	while node != null and node != root:
		total = node.transform * total
		node = node.get_parent() as Node3D
	return root.transform * total
