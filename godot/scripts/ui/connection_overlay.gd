extends Control
## État de la connexion pendant la partie : « Connexion… » en attendant le serveur, et si elle
## échoue ou se perd, pourquoi, avec le retour au menu. Rien hors ligne (essais sans serveur).

var _column: VBoxContainer
var _message: Label
var _shown_state := -1


func _ready() -> void:
	_column = OverlayPanel.build(self, 480.0)
	_message = OverlayPanel.paragraph("", 18)
	_column.add_child(_message)
	var back := UiStyle.button("Retour au menu")
	back.pressed.connect(func() -> void: Game.leave_game())
	_column.add_child(back)
	visible = false


func _process(_delta: float) -> void:
	var state := Game.connection.get_state()
	if state == _shown_state:
		return
	_shown_state = state
	visible = state == OdysseeConnection.CONNECTING or state == OdysseeConnection.FAILED
	_message.text = Game.connection.get_status()
	if state == OdysseeConnection.FAILED:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		Game.menu_open = true
