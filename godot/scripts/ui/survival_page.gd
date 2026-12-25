extends VBoxContainer
## Onglet Survie : les besoins vitaux en détail. Le carnet de survie viendra ici (T078).

var _gauges := {}


func _ready() -> void:
	add_theme_constant_override("separation", 10)
	for spec: Array in [["health", "sante", Color8(230, 90, 90)], ["hunger", "faim", Color8(230, 170, 80)],
			["thirst", "soif", Color8(90, 170, 230)], ["stamina", "endurance", Color8(200, 230, 120)]]:
		var gauge := Gauge.new(spec[1], spec[2])
		gauge.custom_minimum_size = Vector2(420, 26)
		_gauges[spec[0]] = gauge
		add_child(gauge)
	add_child(UiStyle.label("Carnet de survie : ce que vous apprenez en faisant (à venir).", 14, UiStyle.DIM))


func refresh() -> void:
	pass


func _process(_delta: float) -> void:
	if not is_visible_in_tree():
		return
	var vitals := Game.connection.get_vitals()
	_gauges.health.value = vitals.health
	_gauges.hunger.value = vitals.hunger
	_gauges.thirst.value = vitals.thirst
	_gauges.stamina.value = Game.motion.get_stamina()
