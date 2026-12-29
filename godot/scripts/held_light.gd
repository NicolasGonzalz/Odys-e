class_name HeldLight
## La lumière d'un objet tenu : la flamme de la torche, le faisceau de la lampe. S'accroche au modèle.

const TORCH_REACH_M := 15.0
const TORCH_WIDTH_M := 0.055
const LAMP_REACH_M := 34.0
const LAMP_ANGLE_DEG := 27.0
const LAMP_ENERGY := 7.0
const LAMP_COLOR := Color(1.0, 0.94, 0.78)


## `holder` : l'objet dans le poing (ToolGrip.hold, GripPose.object), devant -Z.
static func add_to(holder: Node3D, key: String) -> void:
	match key:
		"torch":
			var fire := StationFire.new(TORCH_WIDTH_M, TORCH_REACH_M, false)
			var box := ToolGrip.bounds(holder)
			fire.position = Vector3(box.get_center().x, box.end.y - 0.05, box.get_center().z)
			holder.add_child(fire)


## Le faisceau part de l'œil : dans la main, il éclairerait à côté de ce qu'on regarde.
static func beam() -> SpotLight3D:
	var light := SpotLight3D.new()
	light.spot_range = LAMP_REACH_M
	light.spot_angle = LAMP_ANGLE_DEG
	light.spot_attenuation = 0.8
	light.light_energy = LAMP_ENERGY
	light.light_color = LAMP_COLOR
	light.shadow_enabled = true
	light.position = Vector3(0.18, -0.12, 0.0)
	light.visible = false
	return light
