class_name GroundColors
extends RefCounted
## La carte de couleurs du sol, lue au pixel : l'herbe y prend sa teinte, les pas leur matière, les
## ambiances leur région.

## Sol nu de chaque région (tools/worldgen/colormap.py, ZONE_COLORS).
const REGIONS := {
	"plaine": Color8(118, 140, 84), "foret": Color8(96, 124, 72), "ville": Color8(100, 120, 82),
	"marais": Color8(98, 106, 82), "montagne": Color8(208, 219, 234), "coeur": Color8(64, 98, 72),
}
const REGION_TOLERANCE := 0.045 # au-delà, c'est un chemin ou une berge : on ne sait pas dire la région

static var _shared: GroundColors

var _image: Image
var _pixels_per_meter := 1.0


## La carte, partagée ; null tant que le relief n'est pas chargé.
static func shared() -> GroundColors:
	if _shared == null and Game.world.is_loaded() and Game.colormap != null:
		_shared = GroundColors.new()
		_shared._image = Game.colormap.get_image()
		_shared._image.clear_mipmaps()
		_shared._pixels_per_meter = _shared._image.get_width() / Game.world.get_size().x
	return _shared


func at(x: float, z: float) -> Color:
	return _image.get_pixel(clampi(int(x * _pixels_per_meter), 0, _image.get_width() - 1),
		clampi(int(z * _pixels_per_meter), 0, _image.get_height() - 1))


const SNOW_FROM := 0.62 # plus clair et plus bleu : de la neige

## « neige », « herbe », « terre » ou « pierre » (route, trottoir, roche).
func matter(x: float, z: float) -> String:
	var color := at(x, z)
	if color.b > color.r and color.b > SNOW_FROM:
		return "neige"
	if color.g >= color.r:
		return "herbe"
	var spread := maxf(color.r, maxf(color.g, color.b)) - minf(color.r, minf(color.g, color.b))
	return "pierre" if spread < 0.105 else "terre"


## La région dont c'est la couleur, ou « » (chemin, berge, place).
func region(x: float, z: float) -> String:
	var color := at(x, z)
	var found := ""
	var best := REGION_TOLERANCE
	for name: String in REGIONS:
		var tint: Color = REGIONS[name]
		var gap := Vector3(color.r - tint.r, color.g - tint.g, color.b - tint.b).length()
		if gap < best:
			best = gap
			found = name
	return found
