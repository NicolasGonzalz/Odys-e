class_name WallView
extends Node3D
## La muraille de la zone 5 : tous ses pans, et leur chute quand le levier du grand bunker est abaissé. Elle rentre sous
## terre dans un long grondement qu'on entend de partout.

const STEP := "wall_down"
const DEEP_M := 18.0
const SECONDS := 11.0
const SHAKES := 14


func _ready() -> void:
	visible = not Quest.has(STEP)
	Game.session.quest_changed.connect(_on_changed)


func _on_changed(news: String, _player: int) -> void:
	if news == STEP:
		_fall()
	elif news == "":
		visible = not Quest.has(STEP)


func _fall() -> void:
	Sounds.play_self("muraille_tombe")
	var fall := create_tween()
	fall.tween_property(self, "position:y", -DEEP_M, SECONDS).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	fall.tween_callback(hide)
	var quake := create_tween()
	for k in SHAKES:
		quake.tween_callback(func() -> void: Game.shake.emit(Game.motion.get_feet_position(), randf_range(0.4, 0.9)))
		quake.tween_interval(SECONDS / SHAKES)
