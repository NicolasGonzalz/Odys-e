class_name PoweredLight
## Ce qui s'allume quand le groupe rétablit un courant : le néon hésite, puis tient. À l'arrivée dans la partie, tout est
## tout de suite dans l'état du moment.

const FLICKER := [0.12, 0.07, 0.25, 0.05, 0.4] # allumé, éteint, allumé… (secondes)


static func watch(light: Light3D, step: String) -> void:
	light.visible = Quest.has(step)
	Game.session.quest_changed.connect(func(news: String, _player: int) -> void:
		if news == step:
			_flicker(light)
		elif news == "":
			light.visible = Quest.has(step))


## Le tube éteint d'un néon : il recouvre celui du modèle (lowpoly/grand_bunker/shell.py, fixture), qui brille toujours.
static func dead_tube(at: Vector3, step: String) -> Node3D:
	var tube := Models.shape("box", Vector3(0.37, 0.14, 2.22), Color(0.30, 0.32, 0.34))
	tube.position = at
	tube.visible = not Quest.has(step)
	Game.session.quest_changed.connect(func(news: String, _player: int) -> void:
		if news == step or news == "":
			tube.visible = not Quest.has(step))
	return tube


## La pénombre d'une salle : plus noire sans courant.
static func watch_gloom(probe: ReflectionProbe, step: String, dark: float) -> void:
	var full := probe.ambient_color_energy
	var follow := func(_news: String, _player: int) -> void: probe.ambient_color_energy = full if Quest.has(step) else dark
	follow.call("", 0)
	Game.session.quest_changed.connect(follow)


static func _flicker(light: Light3D) -> void:
	var tween := light.create_tween()
	tween.tween_interval(randf_range(0.1, 1.4))
	for k in FLICKER.size():
		tween.tween_callback(light.set_visible.bind(k % 2 == 0))
		tween.tween_interval(FLICKER[k])
	tween.tween_callback(light.show)
