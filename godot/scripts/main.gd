# Scène de démarrage provisoire : vérifie que l'extension C++ (shared/) répond.
extends Node


func _ready() -> void:
	print("Odyssée %s, protocole %d, %d ticks/s" % [
		OdysseeShared.version(), OdysseeShared.protocol_version(), OdysseeShared.tick_rate()])
