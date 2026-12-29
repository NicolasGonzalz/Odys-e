extends Node
## Ce qu'on entend de l'air qu'on respire : le souffle dans le masque, la toux, les dents qui claquent, l'alerte du bracelet.

const BREATH_SECONDS := 3.4 # comme AirOverlay
const COUGH_FROM := 0.25
const SHIVER_FROM := 0.5
const GAS_IN_AIR := 0.02

var _masked := false
var _started := false
var _in_gas := false
var _until_breath := 0.0
var _until_cough := 0.0
var _until_shiver := 0.0


func _process(delta: float) -> void:
	if Game.connection.get_state() != OdysseeConnection.CONNECTED:
		return
	var vitals := Game.connection.get_vitals()
	_wear(vitals.masked)
	_smell(vitals.gas > GAS_IN_AIR)
	_until_breath -= delta
	if _masked and _until_breath <= 0.0:
		_until_breath = BREATH_SECONDS
		Sounds.play_self("respire_masque")
	_until_cough -= delta
	if vitals.toxin > COUGH_FROM and vitals.health > 0.0 and _until_cough <= 0.0:
		_until_cough = lerpf(11.0, 3.5, vitals.toxin) * randf_range(0.8, 1.2)
		Sounds.play_self("toux", lerpf(-8.0, 0.0, vitals.toxin))
	_until_shiver -= delta
	if vitals.warmth < SHIVER_FROM and vitals.health > 0.0 and _until_shiver <= 0.0:
		_until_shiver = lerpf(4.0, 10.0, vitals.warmth / SHIVER_FROM) * randf_range(0.8, 1.2)
		Sounds.play_self("frisson")


func _wear(masked: bool) -> void:
	if masked != _masked and _started:
		Sounds.play_self("masque_met")
		_until_breath = 0.7
	_masked = masked
	_started = true


func _smell(in_gas: bool) -> void:
	if in_gas and not _in_gas:
		Sounds.play_ui("alerte_gaz")
	_in_gas = in_gas
