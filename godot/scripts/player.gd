extends Node3D
## Le joueur local en vue à la 1re personne : lit les touches et la souris, les donne à la
## simulation (Game.motion), et place la caméra là où elle le met.

const EYE_HEIGHT := 1.65
const CROUCHED_EYE_HEIGHT := 1.05
const MAX_PITCH := deg_to_rad(89.0)

## Essais automatiques : avance tout droit sans clavier (`-- --walk`).
var auto_walk := false
## Frappe sans arrêt (`-- --strike`).
var auto_strike := false
## Regarde toujours le boss ou l'animal le plus proche (`-- --aim`).
var auto_aim := false
## Boutons tenus (`-- --sprint`, `--crouch`, `--jump`).
var auto_buttons := 0

var _heading := 0.0
var _pitch := 0.0
var _shake := 0.0
var _held := HeldItem.new()
var _craft := CraftHands.new()
var _beam := HeldLight.beam()

@onready var _camera: Camera3D = $Camera


func _ready() -> void:
	if not LaunchOptions.all().has("screenshot"): # une capture automatique laisse la souris tranquille
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	Game.motion.spawned.connect(_face)
	Game.shake.connect(_feel)
	_camera.add_child(_held)
	_camera.add_child(_craft)
	_camera.add_child(_beam)


## Démarre hors ligne à ce point (en ligne, le serveur choisit et `spawned` suit).
func place_at(feet: Vector3, heading: float) -> void:
	Game.motion.teleport(feet)
	_face(heading)


## Oriente la caméra (essais de rendu).
func look(heading: float, pitch: float) -> void:
	_heading = heading
	_pitch = clampf(pitch, -MAX_PITCH, MAX_PITCH)


func heading() -> float:
	return _heading


## Porte à la bouche ce qu'il tient (ou sa main).
func bring_to_mouth() -> void:
	_held.bring_to_mouth()


func _face(heading: float) -> void:
	_heading = heading
	_pitch = 0.0


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var turn := MouseSettings.turn(event.relative)
		_heading -= turn.x
		_pitch = clampf(_pitch - turn.y, -MAX_PITCH, MAX_PITCH)
	elif event is InputEventMouseButton and event.pressed and not Game.menu_open:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _process(delta: float) -> void:
	var move := Input.get_vector("move_left", "move_right", "move_back", "move_forward")
	if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED or Game.traveling:
		move = Vector2.ZERO
	if auto_walk:
		move = Vector2(0.0, 1.0)
	if auto_aim:
		_aim_at_nearest()
	var buttons := _buttons()
	Game.motion.set_input(move, _heading, _pitch, buttons, Game.held_slot)
	var before := position
	Game.motion.update(delta)
	_show(delta)
	_beam.visible = Game.held_key() == "lamp"
	var speed := Vector2(position.x - before.x, position.z - before.z).length() / maxf(delta, 0.001)
	var striking := buttons & OdysseeMotion.BUTTON_PRIMARY != 0
	_craft.animate(delta, striking)
	Game.crafting = _craft.is_busy()
	_held.animate(delta, striking, minf(speed, 8.0), Game.crafting and not striking)


func is_carving() -> bool:
	return _held.stoop() > 0.0


func _aim_at_nearest() -> void:
	var nearest := Vector3.INF
	for boss: Dictionary in Game.connection.get_bosses():
		nearest = _nearer(nearest, boss.position + Vector3.UP * 3.5)
	for animal: Dictionary in Game.connection.get_animals():
		nearest = _nearer(nearest, animal.position + Vector3.UP * 0.5)
	if nearest != Vector3.INF:
		var toward := nearest - position - Vector3.UP * EYE_HEIGHT
		look(atan2(-toward.x, -toward.z), atan2(toward.y, Vector2(toward.x, toward.z).length()))


func _nearer(a: Vector3, b: Vector3) -> Vector3:
	return a if a.distance_squared_to(position) <= b.distance_squared_to(position) else b


func _show(delta: float) -> void:
	position = Game.motion.get_feet_position()
	rotation.y = _heading
	_camera.rotation.x = _pitch
	_camera.fov = ImageSettings.field_of_view()
	var eye := CROUCHED_EYE_HEIGHT if Game.motion.is_crouched() else lerpf(EYE_HEIGHT, CROUCHED_EYE_HEIGHT, _held.stoop())
	_camera.position.y = lerpf(_camera.position.y, eye, minf(1.0, delta * 12.0))
	_shake = move_toward(_shake, 0.0, delta * 1.6)
	_camera.h_offset = randf_range(-1.0, 1.0) * _shake * 0.05
	_camera.v_offset = randf_range(-1.0, 1.0) * _shake * 0.05


## Le wagon change de cap sans qu'on le sente : le regard tourne avec lui.
func turn(by: float) -> void:
	_heading += by


## Un choc à proximité secoue la vue, de moins en moins jusqu'à 25 m.
func _feel(at: Vector3, strength: float) -> void:
	_shake = maxf(_shake, strength * clampf(1.0 - at.distance_to(position) / 25.0, 0.0, 1.0))


func _buttons() -> int:
	if auto_strike or auto_buttons != 0:
		return auto_buttons | (OdysseeMotion.BUTTON_PRIMARY if auto_strike else 0)
	if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED or Game.traveling:
		return 0 # pas de geste derrière un menu
	var buttons := 0
	if Input.is_action_pressed("jump"):
		buttons |= OdysseeMotion.BUTTON_JUMP
	if Input.is_action_pressed("sprint"):
		buttons |= OdysseeMotion.BUTTON_SPRINT
	if Input.is_action_pressed("crouch"):
		buttons |= OdysseeMotion.BUTTON_CROUCH
	if Input.is_action_pressed("use") and Game.aimed_station.is_empty(): # sinon E sert au poste
		buttons |= OdysseeMotion.BUTTON_USE
	if Input.is_action_pressed("primary"):
		buttons |= OdysseeMotion.BUTTON_PRIMARY
	if Input.is_action_pressed("secondary"):
		buttons |= OdysseeMotion.BUTTON_SECONDARY
	if Input.is_action_pressed("reload"):
		buttons |= OdysseeMotion.BUTTON_RELOAD
	if Input.is_action_pressed("mask"):
		buttons |= OdysseeMotion.BUTTON_MASK
	return buttons
