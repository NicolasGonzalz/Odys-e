extends Node3D
## Les boss tels que le serveur les fait vivre : leur corps suit la position reçue (interpolée) et joue
## le mouvement annoncé ; étincelles et sons des coups qu'ils reçoivent.

const DEATH := "mort"
## BossHitKind -> [son, portée (m), volume (dB)].
const HIT_SOUNDS := {1: ["pioche_minerai", 60.0, 0.0], 2: ["robot_choc", 90.0, -4.0], 3: ["robot_bouclier", 70.0, -10.0]}
const WEAK := 2

var _bodies := {} # id -> SentinelBody


func _ready() -> void:
	Game.session.boss_hit.connect(_on_hit)
	Game.session.weapon_fired.connect(_on_fired)


func _process(_delta: float) -> void:
	var seen := {}
	for boss: Dictionary in Game.connection.get_bosses():
		seen[boss.id] = true
		_follow(boss)
	for id: int in _bodies.keys():
		if not seen.has(id):
			_bodies[id].queue_free() # trop loin, ou sa carcasse a disparu
			_bodies.erase(id)


func _follow(boss: Dictionary) -> void:
	var body: SentinelBody = _bodies.get(boss.id)
	var fresh := body == null
	if fresh:
		body = SentinelBody.new()
		add_child(body)
		_bodies[boss.id] = body
	body.position = boss.position
	body.rotation.y = boss.heading
	var move: String = body.moves.at_rank(boss.move)
	if fresh and move == DEATH:
		body.lie_dead()
	elif body.moves.current != move:
		body.play(move)


func _on_hit(boss: int, player: int, kind: int, _damage: int) -> void:
	var body: SentinelBody = _bodies.get(boss)
	if body == null:
		return
	var from := _eyes_of(player)
	var goal := body.core() if kind == WEAK else Vector3(body.position.x, from.y, body.position.z)
	var toward := (from - goal).normalized()
	var at := goal if kind == WEAK else goal + toward * 1.5
	Burst.spawn(self, "metal", at, toward, 0.15, 3.0 if kind == WEAK else 1.0)
	var sound: Array = HIT_SOUNDS[kind]
	Sounds.play_at(self, sound[0], at, sound[1], sound[2])


## Un tir : le trait part du canon du tireur vers là où il regarde (soi-même) ou devant lui.
func _on_fired(player: int, item: String) -> void:
	var from := _eyes_of(player)
	var toward := _aim_of(player)
	var gun := item in ["pistol", "shotgun"]
	if gun:
		var right := toward.cross(Vector3.UP).normalized()
		BossFx.small_shot(self, from + toward * 0.9 + right * 0.28 + Vector3.DOWN * 0.08, toward)
	Sounds.play_at(self, "robot_tir" if gun else "souffle_outil", from + toward, 120.0 if gun else 25.0)


func _eyes_of(player: int) -> Vector3:
	return _feet_of(player) + Vector3.UP * 1.5


func _feet_of(player: int) -> Vector3:
	var other := _remote(player)
	return Game.motion.get_feet_position() if other.is_empty() else other.position


func _aim_of(player: int) -> Vector3:
	var other := _remote(player)
	if other.is_empty():
		return -get_viewport().get_camera_3d().global_basis.z
	return Vector3.FORWARD.rotated(Vector3.UP, other.heading)


func _remote(player: int) -> Dictionary:
	for other: Dictionary in Game.connection.get_remote_players():
		if other.id == player:
			return other
	return {}
