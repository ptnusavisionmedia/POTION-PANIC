extends TextureRect
## Efek sprite beranimasi: assets/sprites/fx_<nama>_01.png, _02, ...

var frames: Array = []
var fps := 14.0
var loop := false
var t := 0.0


static func load_frames(prefix: String) -> Array:
	var out: Array = []
	var i := 1
	while ResourceLoader.exists("res://assets/sprites/%s_%02d.png" % [prefix, i]):
		out.append(load("res://assets/sprites/%s_%02d.png" % [prefix, i]))
		i += 1
	return out


func setup(list: Array, center: Vector2, side: float, rate := 14.0, repeat := false) -> void:
	frames = list
	fps = rate
	loop = repeat
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	mouse_filter = MOUSE_FILTER_IGNORE
	size = Vector2(side, side)
	position = center - size / 2.0
	if not frames.is_empty():
		texture = frames[0]


func _process(delta: float) -> void:
	t += delta * fps
	if frames.is_empty() or (not loop and t >= frames.size()):
		queue_free()
		return
	texture = frames[int(t) % frames.size()]
