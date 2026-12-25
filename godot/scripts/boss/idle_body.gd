class_name IdleBody
extends Node3D
## Un boss déjà à sa place mais qui ne se bat pas encore (server/src/boss/WaitingBoss.hpp) : son corps, qui
## respire s'il a un squelette.

## Lumières portées par le modèle : [position (m, devant x, haut y, droite z), couleur, force, portée, cône (0 : partout)].
const GAIA := Color(0.35, 1.0, 0.5)
const SPORE := Color(1.0, 0.72, 0.3)
const HEADLIGHT := Color(1.0, 0.9, 0.68)
const LIGHTS := {
	"mere_des_marais": [[Vector3(4.2, 7.2, -0.5), GAIA, 1.6, 8.0, 0.0], [Vector3(3.2, 2.4, 0.6), GAIA, 1.0, 5.0, 0.0], [Vector3(3.0, 10.5, 2.5), SPORE, 3.0, 8.0, 0.0]],
	"decontamineur": [[Vector3(1.3, 4.0, 0.0), SPORE, 1.2, 3.0, 0.0]],
	"foreur": [[Vector3(-1.9, 2.2, 0.0), Color(1.0, 0.36, 0.08), 3.0, 6.0, 0.0], [Vector3(2.0, 3.3, 0.0), Color(1.0, 0.25, 0.10), 6.0, 16.0, 26.0]],
	"fourgon": [[Vector3(3.7, 1.55, 0.88), HEADLIGHT, 14.0, 30.0, 24.0], [Vector3(3.7, 1.55, -0.88), HEADLIGHT, 14.0, 30.0, 24.0], [Vector3(3.3, 2.5, 0.0), GAIA, 0.5, 2.5, 0.0]],
}

## Échelle à l'affichage, quand le modèle est trop grand pour le jeu (la Mère : 12,5 m au lieu de 15,6).
const SIZES := {"mere_des_marais": 0.8}

var moves: SheetMoves


func _init(model_name: String) -> void:
	name = model_name
	var model: Node3D = load("res://assets/boss/%s.glb" % model_name).instantiate()
	model.rotation.y = PI / 2.0 # le modèle regarde vers +X
	model.scale = Vector3.ONE * SIZES.get(model_name, 1.0)
	add_child(model)
	for light: Array in LIGHTS[model_name]:
		model.add_child(_lamp(light))
	var players := model.find_children("*", "AnimationPlayer", true, false)
	if not players.is_empty():
		moves = SheetMoves.new("boss/" + model_name, players[0])
		moves.play("repos")


func _process(delta: float) -> void:
	if moves:
		moves.advance(delta)


func _lamp(spec: Array) -> Light3D:
	var lamp: Light3D
	if spec[4] > 0.0:
		lamp = SpotLight3D.new()
		lamp.spot_range = spec[3]
		lamp.spot_angle = spec[4]
		lamp.rotation = Vector3(-0.08, -PI / 2.0, 0.0) # un projecteur éclaire vers -Z, le modèle regarde vers +X
	else:
		lamp = OmniLight3D.new()
		lamp.omni_range = spec[3]
	lamp.position = spec[0]
	lamp.light_color = spec[1]
	lamp.light_energy = spec[2]
	return lamp
