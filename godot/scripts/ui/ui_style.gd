class_name UiStyle
## Couleurs et éléments communs de l'interface : l'hologramme turquoise du bracelet de stase
## (docs/BRACELET.md) et le HUD.

const TEXT := Color8(240, 252, 252)
const DIM := Color8(170, 210, 214, 230)
const ACCENT := Color8(175, 238, 242)
const GLASS := Color(0.03, 0.22, 0.25, 0.9)
const GLASS_EDGE := Color(0.55, 0.95, 0.98, 0.9)
const SLOT := Color(0.02, 0.16, 0.19, 0.7)
const SLOT_EDGE := Color(0.55, 0.95, 0.98, 0.35)

## Le HUD posé sur le paysage : papier clair sur ombre, comme sur l'image de référence de la ville.
const BOLD := preload("res://fonts/NotoSans-CondensedBold.ttf")
const PLAIN := preload("res://fonts/NotoSans-CondensedMedium.ttf")
const PAPER := Color8(243, 242, 232)
const SHADE := Color(0.10, 0.11, 0.10, 0.62)
const GOAL := Color8(236, 190, 64)
const WARNING := Color8(255, 196, 120)

## Couleur de chaque survivant (personnalisable plus tard).
const SURVIVOR_ACCENTS := {
	"mara": Color8(255, 168, 70),
	"ilian": Color8(196, 160, 255),
	"teo": Color8(205, 232, 96),
	"nadia": Color8(255, 128, 150),
}

static var _icons := {}


static func survivor_accent(key: String) -> Color:
	return SURVIVOR_ACCENTS.get(key, ACCENT)


static func label(text: String, size := 16, color := TEXT) -> Label:
	var shown := Label.new()
	shown.text = text
	shown.add_theme_font_size_override("font_size", size)
	shown.add_theme_color_override("font_color", color)
	return shown


## L'icône `nom` (art/exports/icones), ou null.
static func icon(name: String) -> Texture2D:
	if not _icons.has(name):
		var file := "res://assets/icones/%s.png" % name
		_icons[name] = load(file) if name != "" and ResourceLoader.exists(file) else null
	return _icons[name]


static func box(fill: Color, edge: Color, radius := 6, border := 1) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = fill
	style.border_color = edge
	style.set_border_width_all(border)
	style.set_corner_radius_all(radius)
	style.corner_detail = 1 # coins coupés en biseau, comme les facettes du jeu
	style.set_content_margin_all(6)
	return style


## Une icône du HUD (art/ui/icone_<nom>.png : sante, faim, soif, endurance), ou null.
static func hud_icon(name: String) -> Texture2D:
	var key := "ui/" + name
	if not _icons.has(key):
		var file := "res://assets/ui/icone_%s.png" % name
		_icons[key] = load(file) if ResourceLoader.exists(file) else null
	return _icons[key]


## Un bouton à l'allure de l'hologramme.
static func button(text: String) -> Button:
	var shown := Button.new()
	shown.text = text
	shown.add_theme_color_override("font_color", TEXT)
	shown.add_theme_stylebox_override("normal", box(SLOT, SLOT_EDGE))
	shown.add_theme_stylebox_override("hover", box(SLOT, ACCENT))
	shown.add_theme_stylebox_override("pressed", box(GLASS, ACCENT))
	shown.add_theme_stylebox_override("disabled", box(Color(SLOT, 0.3), Color(SLOT_EDGE, 0.15)))
	shown.focus_mode = Control.FOCUS_NONE
	shown.pressed.connect(func() -> void: Sounds.play_ui("clic"))
	return shown


## Une touche du clavier, dessinée comme un capuchon : « Tab », « I »…
static func keycap(key: String, action: String) -> HBoxContainer:
	var row := HBoxContainer.new()
	var cap := PanelContainer.new()
	cap.add_theme_stylebox_override("panel", box(Color(1, 1, 1, 0.08), DIM, 4))
	cap.add_child(label(key, 13))
	row.add_child(cap)
	row.add_child(label(action, 13, DIM))
	return row
