extends VBoxContainer
## Rejoindre : les serveurs favoris, ou une adresse et son code d'invitation.

signal joined(address: String, invite: String)

const LIST_HEIGHT := 150.0

var _list := VBoxContainer.new()
var _address: LineEdit
var _invite: LineEdit
var _title: LineEdit


func _ready() -> void:
	add_theme_constant_override("separation", 8)
	add_child(UiStyle.label("Serveurs favoris", 18, UiStyle.ACCENT))
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size.y = LIST_HEIGHT
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_list.size_flags_horizontal = SIZE_EXPAND_FILL
	scroll.add_child(_list)
	add_child(scroll)
	_address = MenuParts.field(self, "Adresse (ip ou ip:port)", PlayerSettings.get_value("address"))
	_invite = MenuParts.field(self, "Code d'invitation (s'il y en a un)", PlayerSettings.get_value("invite"))
	_title = MenuParts.field(self, "Nom à lui donner dans les favoris", "")
	var row := HBoxContainer.new()
	row.add_child(MenuParts.action("Se connecter", _join, 180.0))
	row.add_child(MenuParts.action("Ajouter aux favoris", _keep, 200.0))
	add_child(row)
	_show_favorites()


func _show_favorites() -> void:
	for child in _list.get_children():
		child.queue_free()
	var servers := FavoriteServers.list()
	if servers.is_empty():
		_list.add_child(UiStyle.label("Aucun favori.", 15, UiStyle.DIM))
	for server: Dictionary in servers:
		var row := HBoxContainer.new()
		var name := UiStyle.label(server.name, 18)
		name.size_flags_horizontal = SIZE_EXPAND_FILL
		row.add_child(name)
		row.add_child(MenuParts.action("Rejoindre", func() -> void: joined.emit(server.address, server.invite), 110.0))
		row.add_child(MenuParts.action("Retirer", func() -> void: _forget(server.address), 100.0))
		_list.add_child(row)


func _join() -> void:
	var address := _address.text.strip_edges()
	PlayerSettings.set_values({"address": address, "invite": _invite.text.strip_edges()})
	joined.emit(address, _invite.text.strip_edges())


func _keep() -> void:
	if _address.text.strip_edges() != "":
		FavoriteServers.keep(_title.text.strip_edges(), _address.text.strip_edges(), _invite.text.strip_edges())
		_show_favorites()


func _forget(address: String) -> void:
	FavoriteServers.forget(address)
	_show_favorites()
