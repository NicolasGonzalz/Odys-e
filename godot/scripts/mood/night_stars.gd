class_name NightStars
## Le ciel étoilé : une image panoramique posée sur le ciel, qui n'apparaît que la nuit par temps clair.

const SIZE := Vector2i(2048, 1024)
const STARS := 2600
const SEED := 2201


static func build() -> Texture2D:
	var image := Image.create(SIZE.x, SIZE.y, false, Image.FORMAT_RGB8)
	var dice := RandomNumberGenerator.new()
	dice.seed = SEED
	for i in STARS:
		var height := asin(dice.randf()) # autant d'étoiles partout sur la voûte
		var at := Vector2i(dice.randi_range(1, SIZE.x - 2), int((0.5 - height / PI) * SIZE.y))
		if at.y < 2 or at.y > SIZE.y - 3:
			continue
		var bright := pow(dice.randf(), 3.0) * 0.85 + 0.15
		var tint := Color(0.75, 0.84, 1.0).lerp(Color(1.0, 0.88, 0.74), dice.randf())
		image.set_pixelv(at, tint * bright)
		if bright > 0.7:
			for side: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				image.set_pixelv(at + side, tint * bright * 0.35)
	return ImageTexture.create_from_image(image)


## 0 à 1 : la part des étoiles qu'on voit.
static func seen(sky: WorldSky) -> float:
	return sky.darkness() * (1.0 - sky.clouds) * (1.0 - sky.fog)
