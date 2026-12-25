extends VBoxContainer
## Les notifications (docs/GAMEPLAY.md § 6), en haut à droite : trois à la fois, les suivantes attendent ; ce qui se
## répète est regroupé (« +3 Bûche »).

const SHOWN_MAX := 3
const TOP := 112.0
const RIGHT := 30.0

var _waiting: Array[Array] = [] # [texte, icône]
var _gains := {} # clé d'objet -> {toast, count}


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_TOP_RIGHT)
	grow_horizontal = GROW_DIRECTION_BEGIN
	offset_top = TOP
	offset_right = -RIGHT
	mouse_filter = MOUSE_FILTER_IGNORE
	add_theme_constant_override("separation", 6)
	Game.notice.connect(_tell)
	var gains := ItemGains.new()
	gains.gained.connect(_gain)
	add_child(gains)


func _process(_delta: float) -> void:
	if not _waiting.is_empty() and _toasts().size() < SHOWN_MAX:
		var next: Array = _waiting.pop_front()
		_show(next[0], next[1])


func _tell(text: String, icon: String) -> void:
	for toast in _toasts():
		if toast.text == text:
			toast.repeat()
			return
	if _toasts().size() < SHOWN_MAX:
		_show(text, icon)
	elif not _waiting.has([text, icon]):
		_waiting.append([text, icon])


## « +2 Bûche » : tant que la ligne est là, les suivantes s'y ajoutent.
func _gain(item: Dictionary, count: int) -> void:
	var kept: Dictionary = _gains.get(item.key, {})
	if not kept.is_empty() and is_instance_valid(kept.toast) and not kept.toast.is_queued_for_deletion():
		kept.count += count
		kept.toast.retell("+%d %s" % [kept.count, item.name])
		return
	if _toasts().size() >= SHOWN_MAX:
		_waiting.append(["+%d %s" % [count, item.name], item.get("icon", "")])
		return
	_gains[item.key] = {"toast": _show("+%d %s" % [count, item.name], item.get("icon", "")), "count": count}


func _show(text: String, icon: String) -> Toast:
	var toast := Toast.new(text, icon)
	add_child(toast)
	return toast


func _toasts() -> Array[Toast]:
	var found: Array[Toast] = []
	for child in get_children():
		if child is Toast and not child.is_queued_for_deletion():
			found.append(child)
	return found
