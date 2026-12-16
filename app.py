
extends Node3D

var player: CharacterBody3D
var camera: Camera3D
var score := 0
var level := 1
var speed := 6.0
var jump_power := 7.0
var gravity := 18.0

var score_label: Label
var message_label: Label
var level_label: Label

var collectibles: Array[Area3D] = []
var tunnel: Area3D
var level_complete := false


func _ready() -> void:
	randomize()
	_make_world()
	_make_player()
	_make_camera()
	_make_ui()
	_make_collectibles()
	message_label.text = "Welcome to Snowflake Village! Collect 6 stars!"


func _make_world() -> void:
	var env_node := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY

	var sky := Sky.new()
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.12, 0.22, 0.48)
	sky_mat.sky_horizon_color = Color(0.65, 0.82, 1.0)
	sky.sky_material = sky_mat
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env_node.environment = env
	add_child(env_node)

	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-50, -30, 0)
	light.light_energy = 1.3
	add_child(light)

	var ground := StaticBody3D.new()
	ground.name = "Ground"
	add_child(ground)

	var ground_mesh := MeshInstance3D.new()
	var ground_box := BoxMesh.new()
	ground_box.size = Vector3(50, 0.5, 50)
	ground_mesh.mesh = ground_box

	var snow := StandardMaterial3D.new()
	snow.albedo_color = Color(0.88, 0.94, 1.0)
	ground_mesh.material_override = snow
	ground.add_child(ground_mesh)

	var ground_collision := CollisionShape3D.new()
	var ground_shape := BoxShape3D.new()
	ground_shape.size = Vector3(50, 0.5, 50)
	ground_collision.shape = ground_shape
	ground.add_child(ground_collision)

	_make_boundary(Vector3(0, 2, -24.5), Vector3(50, 4, 1))
	_make_boundary(Vector3(0, 2, 24.5), Vector3(50, 4, 1))
	_make_boundary(Vector3(-24.5, 2, 0), Vector3(1, 4, 50))
	_make_boundary(Vector3(24.5, 2, 0), Vector3(1, 4, 50))

	for i in range(12):
		var hill := MeshInstance3D.new()
		var mesh := SphereMesh.new()
		mesh.radius = randf_range(2.0, 4.0)
		mesh.height = mesh.radius * 1.5
		hill.mesh = mesh
		hill.position = Vector3(randf_range(-20, 20), -0.7, randf_range(-20, 20))
		hill.scale = Vector3(1.5, 0.7, 1.5)

		var material := StandardMaterial3D.new()
		material.albedo_color = Color(0.75, 0.86, 1.0)
		hill.material_override = material
		add_child(hill)

	for i in range(22):
		var pos := Vector3(randf_range(-21, 21), 0, randf_range(-21, 21))
		if Vector2(pos.x, pos.z).length() > 9:
			_make_tree(pos)


func _make_boundary(pos: Vector3, dimensions: Vector3) -> void:
	var wall := StaticBody3D.new()
	wall.position = pos
	add_child(wall)

	var shape := BoxShape3D.new()
	shape.size = dimensions

	var collision := CollisionShape3D.new()
	collision.shape = shape
	wall.add_child(collision)


func _make_tree(pos: Vector3) -> void:
	var tree := Node3D.new()
	tree.position = pos
	add_child(tree)

	var trunk := MeshInstance3D.new()
	var trunk_mesh := CylinderMesh.new()
	trunk_mesh.top_radius = 0.2
	trunk_mesh.bottom_radius = 0.35
	trunk_mesh.height = 1.5
	trunk.mesh = trunk_mesh
	trunk.position.y = 0.75

	var brown := StandardMaterial3D.new()
	brown.albedo_color = Color(0.35, 0.2, 0.15)
	trunk.material_override = brown
	tree.add_child(trunk)

	for i in range(3):
		var leaves := MeshInstance3D.new()
		var cone := CylinderMesh.new()
		cone.top_radius = 0.0
		cone.bottom_radius = 1.2 - i * 0.2
		cone.height = 2.0
		leaves.mesh = cone
		leaves.position.y = 1.5 + i * 0.9

		var green := StandardMaterial3D.new()
		green.albedo_color = Color(0.75, 0.9, 1.0)
		leaves.material_override = green
		tree.add_child(leaves)


func _make_player() -> void:
	player = CharacterBody3D.new()
	player.name = "Squishy"
	player.position = Vector3(0, 0.1, 0)
	add_child(player)

	var collision := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.65
	capsule.height = 1.6
	collision.shape = capsule
	collision.position.y = 0.8
	player.add_child(collision)

	var body := MeshInstance3D.new()
	var body_mesh := SphereMesh.new()
	body_mesh.radius = 0.7
	body_mesh.height = 1.4
	body.mesh = body_mesh

	var pink := StandardMaterial3D.new()
	pink.albedo_color = Color(1.0, 0.48, 0.72)
	pink.roughness = 0.35
	body.material_override = pink
	body.position.y = 0.8
	player.add_child(body)

	var face_material := StandardMaterial3D.new()
	face_material.albedo_color = Color(0.12, 0.07, 0.12)

	for x in [-0.23, 0.23]:
		var eye := MeshInstance3D.new()
		var eye_mesh := SphereMesh.new()
		eye_mesh.radius = 0.065
		eye.mesh = eye_mesh
		eye.material_override = face_material
		eye.position = Vector3(x, 0.95, 0.61)
		player.add_child(eye)

	var mouth := MeshInstance3D.new()
	var mouth_mesh := SphereMesh.new()
	mouth_mesh.radius = 0.045
	mouth_mesh.height = 0.035
	mouth.mesh = mouth_mesh
	mouth.position = Vector3(0, 0.72, 0.68)
	mouth.material_override = face_material
	player.add_child(mouth)


func _make_camera() -> void:
	camera = Camera3D.new()
	camera.position = Vector3(0, 6, 10)
	camera.current = true
	add_child(camera)
	camera.look_at(player.global_position + Vector3(0, 0.5, 0))


func _process(delta: float) -> void:
	if camera and player:
		var target := player.global_position + Vector3(0, 6, 10)
		camera.global_position = camera.global_position.lerp(target, delta * 4.0)
		camera.look_at(player.global_position + Vector3(0, 0.5, 0))

	for star in collectibles:
		if is_instance_valid(star):
			star.rotate_y(delta * 2.0)


func _physics_process(delta: float) -> void:
	if not is_instance_valid(player):
		return

	var direction := Vector3.ZERO
	direction.x = Input.get_action_strength("ui_right") - Input.get_action_strength("ui_left")
	direction.z = Input.get_action_strength("ui_down") - Input.get_action_strength("ui_up")
	direction = direction.normalized()

	if direction.length() > 0:
		player.rotation.y = atan2(direction.x, direction.z)

	player.velocity.x = direction.x * speed
	player.velocity.z = direction.z * speed

	if not player.is_on_floor():
		player.velocity.y -= gravity * delta
	elif Input.is_action_just_pressed("ui_accept"):
		player.velocity.y = jump_power

	player.move_and_slide()
func _make_collectibles() -> void:
	collectibles.clear()

	for i in range(6):
		var star := Area3D.new()
		star.position = Vector3(
			randf_range(-16, 16),
			1.2,
			randf_range(-16, 16)
		)

		var mesh_instance := MeshInstance3D.new()
		var sphere := SphereMesh.new()
		sphere.radius = 0.35
		mesh_instance.mesh = sphere

		var gold := StandardMaterial3D.new()
		gold.albedo_color = Color(1.0, 0.85, 0.15)
		gold.emission_enabled = true
		gold.emission = Color(1.0, 0.65, 0.05)
		mesh_instance.material_override = gold
		star.add_child(mesh_instance)

		var shape := CollisionShape3D.new()
		var sphere_shape := SphereShape3D.new()
		sphere_shape.radius = 0.8
		shape.shape = sphere_shape
		star.add_child(shape)

		star.body_entered.connect(_on_collectible_body_entered.bind(star))
		add_child(star)
		collectibles.append(star)


func _on_collectible_body_entered(body: Node3D, star: Area3D) -> void:
	if body != player or not is_instance_valid(star):
		return

	collectibles.erase(star)
	star.queue_free()

	score += 1
	score_label.text = "Stars: " + str(score) + " / 6"

	if score >= 6 and not level_complete:
		level_complete = true
		message_label.text = "Amazing! You found every star! Enter the magic portal!"
		_make_tunnel()


func _make_tunnel() -> void:
	tunnel = Area3D.new()
	tunnel.position = Vector3(0, 1.5, -15)
	add_child(tunnel)

	var ring := MeshInstance3D.new()
	var torus := TorusMesh.new()
	torus.inner_radius = 1.0
	torus.outer_radius = 1.35
	ring.mesh = torus

	var magic := StandardMaterial3D.new()
	magic.albedo_color = Color(0.5, 0.25, 1.0)
	magic.emission_enabled = true
	magic.emission = Color(0.45, 0.15, 1.0)
	ring.material_override = magic
	tunnel.add_child(ring)

	var shape := CollisionShape3D.new()
	var sphere := SphereShape3D.new()
	sphere.radius = 1.6
	shape.shape = sphere
	tunnel.add_child(shape)

	tunnel.body_entered.connect(_on_tunnel_entered)


func _on_tunnel_entered(body: Node3D) -> void:
	if body != player or not level_complete:
		return

	level += 1
	score = 0
	level_complete = false
	score_label.text = "Stars: 0 / 6"
	level_label.text = "Level: " + str(level)
	message_label.text = "Welcome to the next Snowflake Kingdom!"

	if is_instance_valid(tunnel):
		tunnel.queue_free()
	tunnel = null

	for star in collectibles:
		if is_instance_valid(star):
			star.queue_free()
	collectibles.clear()

	player.position = Vector3(0, 0.1, 0)
	player.velocity = Vector3.ZERO

	_make_collectibles()


func _make_ui() -> void:
	var ui := CanvasLayer.new()
	add_child(ui)

	score_label = Label.new()
	score_label.position = Vector2(20, 20)
	score_label.add_theme_font_size_override("font_size", 26)
	ui.add_child(score_label)
	score_label.text = "Stars: 0 / 6"

	level_label = Label.new()
	level_label.position = Vector2(20, 55)
	level_label.add_theme_font_size_override("font_size", 22)
	ui.add_child(level_label)
	level_label.text = "Level: 1"

	message_label = Label.new()
	message_label.position = Vector2(20, 95)
	message_label.add_theme_font_size_override("font_size", 20)
	ui.add_child(message_label)

	var reset_button := Button.new()
	reset_button.text = "RESET GAME"
	reset_button.position = Vector2(20, 140)
	reset_button.size = Vector2(150, 45)
	ui.add_child(reset_button)
	reset_button.pressed.connect(_reset_level)


func _reset_level() -> void:
	score = 0
	level = 1
	level_complete = false

	score_label.text = "Stars: 0 / 6"
	level_label.text = "Level: 1"
	message_label.text = "Let's try again! Collect all 6 stars!"

	if is_instance_valid(tunnel):
		tunnel.queue_free()
	tunnel = null

	for star in collectibles:
		if is_instance_valid(star):
			star.queue_free()
	collectibles.clear()

	player.position = Vector3(0, 0.1, 0)
	player.velocity = Vector3.ZERO

	_make_collectibles()
