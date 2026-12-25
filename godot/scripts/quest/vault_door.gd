class_name VaultDoor
extends Node3D
## La porte blindée d'un bunker à code : fermée, voyant rouge ; elle rentre dans le mur quand quelqu'un a tapé le bon code.

const OPEN_SECONDS := 3.0
const JAMB := 0.25 # ce qui dépasse encore du mur, une fois ouverte
const GREEN := Color(0.35, 1.0, 0.45)
const REACH := 60.0

var _cave: String
var _step := "" # l'étape qui l'ouvre
var _door: Node3D
var _width: float
var _keypad: Node3D


static func build(cave: String, door: Node3D, keypad: Node3D) -> VaultDoor:
	var vault := VaultDoor.new()
	vault._cave = cave
	vault._door = door
	vault._keypad = keypad
	vault._width = 2.0 * keypad.position.z
	vault.add_child(door)
	vault.add_child(keypad)
	return vault


func _ready() -> void:
	for mechanism: Dictionary in Game.session.get_mechanisms():
		if mechanism.id == _cave:
			_step = mechanism.grants
	Game.session.quest_changed.connect(_on_changed)
	_settle()


func _settle() -> void:
	if Quest.has(_step):
		_door.position.z = -_width - JAMB
		_turn_green()


func _on_changed(news: String, _player: int) -> void:
	if news == "":
		_settle()
	elif news == _step:
		_open()


func _open() -> void:
	_turn_green()
	Sounds.play_at(self, "disjoncteur", _keypad.global_position, REACH)
	var tween := create_tween()
	tween.tween_interval(0.5)
	tween.tween_callback(func() -> void: Sounds.play_at(self, "arene_grille", _door.global_position, REACH))
	tween.tween_property(_door, "position:z", -_width - JAMB, OPEN_SECONDS).set_trans(Tween.TRANS_SINE)


func _turn_green() -> void:
	(_keypad.get_node("Led") as MeshInstance3D).material_override = CaveView.flat_material(GREEN, 0.0, 4.0)
	(_keypad.get_node("Glow") as Light3D).light_color = GREEN
