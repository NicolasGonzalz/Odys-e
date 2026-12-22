extends Node3D
## Le joueur local en vue à la 1re personne : lit les touches et la souris, les donne à la
## simulation (Game.motion), et place la caméra là où elle le met.

const EYE_HEIGHT := 1.65
const CROUCHED_EYE_HEIGHT := 1.05
const MOUSE_SENSITIVITY := 0.0025
const MAX_PITCH := deg_to_rad(89.0)

## Essais automatiques : avance tout droit sans clavier (`-- --walk`).
var auto_walk := false

var _heading := 0.0
var _pitch := 0.0

@onready var _camera: Camera3D = $Camera


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	Game.motion.spawned.connect(_face)


## Démarre hors ligne à ce point (en ligne, le serveur choisit et `spawned` suit).
func place_at(feet: Vector3, heading: float) -> void:
	Game.motion.teleport(feet)
	_face(heading)


## Oriente la caméra (essais de rendu).
func look(heading: float, pitch: float) -> void:
	_heading = heading
	_pitch = clampf(pitch, -MAX_PITCH, MAX_PITCH)


func _face(heading: float) -> void:
	_heading = heading
	_pitch = 0.0


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_heading -= event.relative.x * MOUSE_SENSITIVITY
		_pitch = clampf(_pitch - event.relative.y * MOUSE_SENSITIVITY, -MAX_PITCH, MAX_PITCH)
	elif event is InputEventMouseButton and event.pressed and not Game.menu_open:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _process(delta: float) -> void:
	var move := Input.get_vector("move_left", "move_right", "move_back", "move_forward")
	if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		move = Vector2.ZERO
	if auto_walk:
		move = Vector2(0.0, 1.0)
	Game.motion.set_input(move, _heading, _pitch, _buttons(), Game.held_slot)
	Game.motion.update(delta)
	_show(delta)


func _show(delta: float) -> void:
	position = Game.motion.get_feet_position()
	rotation.y = _heading
	_camera.rotation.x = _pitch
	var eye := CROUCHED_EYE_HEIGHT if Game.motion.is_crouched() else EYE_HEIGHT
	_camera.position.y = lerpf(_camera.position.y, eye, minf(1.0, delta * 12.0))


func _buttons() -> int:
	if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		return 0 # pas de geste derrière un menu
	var buttons := 0
	if Input.is_action_pressed("jump"):
		buttons |= OdysseeMotion.BUTTON_JUMP
	if Input.is_action_pressed("sprint"):
		buttons |= OdysseeMotion.BUTTON_SPRINT
	if Input.is_action_pressed("crouch"):
		buttons |= OdysseeMotion.BUTTON_CROUCH
	if Input.is_action_pressed("use"):
		buttons |= OdysseeMotion.BUTTON_USE
	if Input.is_action_pressed("primary"):
		buttons |= OdysseeMotion.BUTTON_PRIMARY
	if Input.is_action_pressed("secondary"):
		buttons |= OdysseeMotion.BUTTON_SECONDARY
	return buttons
