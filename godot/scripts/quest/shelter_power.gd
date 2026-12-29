class_name ShelterPower
## Les lumières de l'Abri : la veilleuse rouge des secours, puis la lumière blanche une fois le groupe réparé.

const STEP := "shelter_power"
const EMERGENCY := Color(1.0, 0.30, 0.18)
const DIM := 0.45 # part de la lumière que donnent les secours
const PANEL_DIM := 0.05


## Une lampe : rouge et faible, puis sa vraie couleur.
static func watch(lamp: OmniLight3D) -> void:
	var color := lamp.light_color
	var energy := lamp.light_energy
	_follow(func(on: bool) -> void:
		lamp.light_color = color if on else EMERGENCY
		lamp.light_energy = energy if on else energy * DIM)


## Un plafonnier : éteint sans courant.
static func watch_panel(material: ShaderMaterial, emission: float) -> void:
	_follow(func(on: bool) -> void: material.set_shader_parameter("emission", emission if on else emission * PANEL_DIM))


static func _follow(set_on: Callable) -> void:
	set_on.call(Quest.has(STEP))
	Game.session.quest_changed.connect(func(news: String, _player: int) -> void:
		if news == STEP or news == "":
			set_on.call(Quest.has(STEP)))
