class_name FaceMask
## Le masque à gaz porté par un survivant : accroché à l'os de la tête, il en suit les mouvements.

const MODEL := "objets/masque_gaz"
const EYES_M := 0.150 # hauteur des hublots dans le modèle
## Survivant -> hauteur des yeux (m), avancée du visage (m), taille du masque.
const FACES := {
	"teo": [1.640, -0.022, 1.16], "mara": [1.553, -0.020, 1.08], "ilian": [1.655, -0.022, 1.10], "nadia": [1.582, -0.022, 1.02],
}


static func put_on(skeleton: Skeleton3D, look: String) -> Node3D:
	var model := Models.instantiate(MODEL)
	if model == null:
		return null
	var bone := BoneAttachment3D.new()
	skeleton.add_child(bone)
	bone.bone_name = "head"
	var rest := skeleton.get_bone_global_rest(skeleton.find_bone("head"))
	var place := Node3D.new()
	var face: Array = FACES.get(look, FACES["teo"])
	var turned := Basis(Vector3.UP, PI).scaled(Vector3.ONE * face[2]) # le modèle regarde derrière lui
	place.transform = rest.affine_inverse() * Transform3D(turned, Vector3(0.0, face[0] - EYES_M * face[2], face[1]))
	place.add_child(model)
	bone.add_child(place)
	return bone
