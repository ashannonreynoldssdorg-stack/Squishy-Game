
extends Node3D

# ==========================================
# SQUISHY KINGDOM - SNOWFLAKE VILLAGE
# ==========================================

var player: CharacterBody3D
var score := 0
var score_label: Label
var message_label: Label
var camera: Camera3D

var speed := 6.0
var jump_power := 7.0
var gravity := 18.0

var collectibles: Array[Area3D] = []
var game_time := 0.0


func _make_world() -> void:
	var environment_node := WorldEnvironment.new()
	var environment := Environment.new()

	environment.background_mode = Environment.BG_SKY
	environment.sky = Sky.new()

	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color(0.20, 0.38, 0.75)
	sky_material.sky_horizon_color = Color(0.75, 0.85, 1.0)
	sky_material.ground_bottom_color = Color(0.3, 0.4, 0.6)
	sky_material.ground_horizon_color = Color(0.7, 0.8, 1.0)

	environment.sky.sky_material = sky_material
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.65, 0.75, 1.0)
	environment.ambient_light_energy = 0.8

	environment_node.environment = environment
	add_child(environment_node)

	var sunlight := DirectionalLight3D.new()
	sunlight.rotation_degrees = Vector3(-50, -30, 0)
	sunlight.light_energy = 1.4
	add_child(sunlight)

	# PHYSICAL SNOW FLOOR

	var ground := StaticBody3D.new()
	ground.name = "SnowGround"

	var ground_mesh := MeshInstance3D.new()
	var plane := BoxMesh.new()

	plane.size = Vector3(100, 1, 100)
	ground_mesh.mesh = plane

	var snow_material := StandardMaterial3D.new()
	snow_material.albedo_color = Color(0.82, 0.91, 1.0)
	snow_material.roughness = 0.95

	ground_mesh.material_override = snow_material
	ground_mesh.position.y = -0.5

	ground.add_child(ground_mesh)

	var ground_collision := CollisionShape3D.new()
	var ground_shape := BoxShape3D.new()

	ground_shape.size = Vector3(100, 1, 100)
	ground_collision.shape = ground_shape
	ground_collision.position.y = -0.5

	ground.add_child(ground_collision)
	add_child(ground)

	# SNOWY HILLS

	for i in range(12):
		var hill := MeshInstance3D.new()
		var hill_mesh := SphereMesh.new()

		hill_mesh.radius = randf_range(2.0, 5.0)
		hill_mesh.height = hill_mesh.radius * 1.2

		hill.mesh = hill_mesh
		hill.position = Vector3(
			randf_range(-30, 30),
			-1.5,
			randf_range(-30, 30)
		)

		hill.scale.y = 0.5
		hill.material_override = snow_material
		add_child(hill)

	# SNOW TREES

	for i in range(22):
		_make_tree(
			Vector3(
				randf_range(-25, 25),
				0,
				randf_range(-25, 25)
			)
		)





func _make_tree(pos: Vector3) -> void:

	var tree := Node3D.new()
	tree.position = pos

	var trunk := MeshInstance3D.new()
	var trunk_mesh := CylinderMesh.new()

	trunk_mesh.top_radius = 0.18
	trunk_mesh.bottom_radius = 0.3
	trunk_mesh.height = 2.0

	trunk.mesh = trunk_mesh
	trunk.position.y = 1.0

	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.32, 0.19, 0.12)
	trunk.material_override = wood

	tree.add_child(trunk)

	for i in range(3):

		var leaves := MeshInstance3D.new()
		var cone := CylinderMesh.new()

		cone.top_radius = 0.0
		cone.bottom_radius = 1.2 - i * 0.2
		cone.height = 2.0

		leaves.mesh = cone
		leaves.position.y = 2.0 + i * 0.8

		var leaf_material := StandardMaterial3D.new()
		leaf_material.albedo_color = Color(0.65, 0.85, 1.0)

		leaves.material_override = leaf_material
		tree.add_child(leaves)

	add_child(tree)


# ==========================================
# PLAYER
# ==========================================

func _make_player() -> void:

	player = CharacterBody3D.new()
	player.name = "Squishy"

	var collision := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()

	capsule.radius = 0.65
	capsule.height = 1.6

	collision.shape = capsule
	collision.position.y = 0.8

	player.add_child(collision)

	# Squishy body

	var body := MeshInstance3D.new()
	var body_mesh := SphereMesh.new()

	body_mesh.radius = 0.75
	body_mesh.height = 1.5

	body.mesh = body_mesh
	body.position.y = 0.8
	body.scale = Vector3(1.0, 0.85, 0.95)

	var pink := StandardMaterial3D.new()
	pink.albedo_color = Color(1.0, 0.48, 0.72)
	pink.roughness = 0.35

	body.material_override = pink
	player.add_child(body)

	# Cute eyes

	for side in [-1.0, 1.0]:

		var eye := MeshInstance3D.new()
		var eye_mesh := SphereMesh.new()

		eye_mesh.radius = 0.11
		eye.mesh = eye_mesh

		eye.position = Vector3(
			side * 0.24,
			1.02,
			-0.65
		)

		var eye_material := StandardMaterial3D.new()
		eye_material.albedo_color = Color.WHITE

		eye.material_override = eye_material
		player.add_child(eye)

		var pupil := MeshInstance3D.new()
		var pupil_mesh := SphereMesh.new()

		pupil_mesh.radius = 0.055
		pupil.mesh = pupil_mesh

		pupil.position = Vector3(
			side * 0.24,
			1.02,
			-0.745
		)

		var pupil_material := StandardMaterial3D.new()
		pupil_material.albedo_color = Color(0.12, 0.08, 0.16)

		pupil.material_override = pupil_material
		player.add_child(pupil)

	# Cute little mouth

	var mouth := MeshInstance3D.new()
	var mouth_mesh := SphereMesh.new()

	mouth_mesh.radius = 0.045
	mouth.mesh = mouth_mesh
	mouth.scale = Vector3(1.4, 0.5, 0.5)
	mouth.position = Vector3(0, 0.77, -0.72)

	var mouth_material := StandardMaterial3D.new()
	mouth_material.albedo_color = Color(0.45, 0.12, 0.22)

	mouth.material_override = mouth_material
	player.add_child(mouth)

	add_child(player)

	player.position = Vector3(0, 0.1, 0)


# ==========================================
# CAMERA
# ==========================================

func _make_camera() -> void:

	camera = Camera3D.new()

	camera.position = Vector3(0, 5, 9)
	camera.current = true
	camera.fov = 70

	add_child(camera)

	camera.look_at(player.global_position + Vector3(0, 1, 0))


func _process(delta: float) -> void:

	game_time += delta

	if player != null and camera != null:

		var target_position := player.global_position + Vector3(0, 5, 9)

		camera.global_position = camera.global_position.lerp(
			target_position,
			delta * 4.0
		)

		camera.look_at(player.global_position + Vector3(0, 0.8, 0))

	# Animate collectible stars

	for item in collectibles:

		if is_instance_valid(item):

			item.rotate_y(delta * 1.5)

			item.position.y = 1.5 + sin(
				game_time * 2.0 + item.position.x
			) * 0.25


# ==========================================
# PLAYER MOVEMENT
# ==========================================

func _physics_process(delta: float) -> void:

	if player == null:
		return

	var input_direction := Vector2.ZERO

	if Input.is_key_pressed(KEY_W):
		input_direction.y -= 1

	if Input.is_key_pressed(KEY_S):
		input_direction.y += 1

	if Input.is_key_pressed(KEY_A):
		input_direction.x -= 1

	if Input.is_key_pressed(KEY_D):
		input_direction.x += 1

	input_direction = input_direction.normalized()

	var direction := Vector3(
		input_direction.x,
		0,
		input_direction.y
	)

	if direction.length() > 0:

		player.velocity.x = direction.x * speed
		player.velocity.z = direction.z * speed

		player.rotation.y = lerp_angle(
			player.rotation.y,
			atan2(-direction.x, -direction.z),
			delta * 8.0
		)

	else:

		player.velocity.x = move_toward(
			player.velocity.x,
			0,
			speed * delta * 5
		)

		player.velocity.z = move_toward(
			player.velocity.z,
			0,
			speed * delta * 5
		)

	if not player.is_on_floor():
		player.velocity.y -= gravity * delta
	else:
		if Input.is_key_pressed(KEY_SPACE):
			player.velocity.y = jump_power

	player.move_and_slide()


# ==========================================
# COLLECTIBLES
# ==========================================

func _make_collectibles() -> void:

	var positions := [
		Vector3(5, 1.5, 5),
		Vector3(-5, 1.5, 5),
		Vector3(8, 1.5, -6),
		Vector3(-8, 1.5, -7),
		Vector3(0, 1.5, -12),
		Vector3(12, 1.5, 12)
	]

	for pos in positions:

		var star := Area3D.new()
		star.name = "MagicStar"
		star.position = pos

		var collision := CollisionShape3D.new()
		var shape := SphereShape3D.new()

		shape.radius = 1.0
		collision.shape = shape

		star.add_child(collision)

		var visual := MeshInstance3D.new()
		var sphere := SphereMesh.new()

		sphere.radius = 0.35
		visual.mesh = sphere

		var glow := StandardMaterial3D.new()
		glow.albedo_color = Color(1.0, 0.85, 0.15)
		glow.emission_enabled = true
		glow.emission = Color(1.0, 0.7, 0.05)
		glow.emission_energy_multiplier = 2.0

		visual.material_override = glow

		star.add_child(visual)

		star.body_entered.connect(
			_on_collectible_body_entered.bind(star)
		)

		add_child(star)
		collectibles.append(star)


func _on_collectible_body_entered(
	body: Node3D,
	star: Area3D
) -> void:

	if body != player:
		return

	if not is_instance_valid(star):
		return

	score += 1

	score_label.text = "⭐ Stars: %d / 6" % score

	star.queue_free()
	collectibles.erase(star)

	if score >= 6:

		message_label.text = "🎉 AMAZING! You found every star!"

	else:

		message_label.text = "✨ You found a magic star! Keep exploring!"


# ==========================================
# USER INTERFACE
# ==========================================

func _make_ui() -> void:

	var canvas := CanvasLayer.new()
	add_child(canvas)

	score_label = Label.new()

	score_label.text = "⭐ Stars: 0 / 6"
	score_label.position = Vector2(25, 20)

	score_label.add_theme_font_size_override("font_size", 26)
	score_label.add_theme_color_override(
		"font_color",
		Color(1, 1, 1)
	)

	canvas.add_child(score_label)

	message_label = Label.new()

	message_label.text = "Welcome to Snowflake Village!"
	message_label.position = Vector2(25, 65)

	message_label.add_theme_font_size_override("font_size", 18)
	message_label.add_theme_color_override(
		"font_color",
		Color(1, 0.9, 1)
	)

	canvas.add_child(message_label)
