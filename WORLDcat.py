import bpy
import math
import random
from mathutils import Vector

# ============================================================
#  HELPERS
# ============================================================

def reset_scene():
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)


def make_material(name, color, roughness=0.5, metallic=0.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat


def assign_material(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def join_objects(parts, name):
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    return obj


# ============================================================
#  ENVIRONMENT: BEACH + SEA
# ============================================================

def build_beach():
    bpy.ops.mesh.primitive_grid_add(
        x_subdivisions=80, y_subdivisions=80, size=120, location=(0, 0, 0)
    )
    beach = bpy.context.active_object
    beach.name = "Beach"

    tex = bpy.data.textures.new("SandNoise", type='CLOUDS')
    tex.noise_scale = 3.0
    tex.noise_depth = 3

    mod = beach.modifiers.new("SandDisplace", 'DISPLACE')
    mod.texture = tex
    mod.strength = 0.15
    mod.mid_level = 0.5

    assign_material(beach, make_material("Sand", (0.85, 0.75, 0.55), 0.9))
    bpy.ops.object.shade_smooth()
    return beach


def build_sea():
    bpy.ops.mesh.primitive_grid_add(
        x_subdivisions=100, y_subdivisions=100, size=300, location=(0, 0, -0.5)
    )
    sea = bpy.context.active_object
    sea.name = "Sea"

    mod = sea.modifiers.new("Ocean", 'OCEAN')
    mod.geometry_mode = 'DISPLACE'
    mod.spatial_size = 50
    mod.wave_scale = 1.0
    mod.choppiness = 1.5
    mod.resolution = 12

    assign_material(sea, make_material("Water", (0.05, 0.25, 0.45), 0.1))
    bpy.ops.object.shade_smooth()
    return sea


# ============================================================
#  JUNGLE: TREES + ROCKS
# ============================================================

def build_tree(location, height=5.0, seed=0):
    parts = []
    trunk_mat = make_material("Trunk", (0.30, 0.20, 0.10), 0.9)
    leaf_mat = make_material("Leaves", (0.10, 0.40, 0.10), 0.8)

    trunk_h = height * 0.5
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=trunk_h,
                                        location=(0, 0, trunk_h / 2))
    trunk = bpy.context.active_object
    assign_material(trunk, trunk_mat)
    parts.append(trunk)

    for i in range(3):
        z = trunk_h + height * 0.15 + i * height * 0.15
        r = height * 0.25 - i * height * 0.04
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=2,
                                              location=(0, 0, z))
        foliage = bpy.context.active_object
        assign_material(foliage, leaf_mat)
        parts.append(foliage)

    tree = join_objects(parts, f"Tree_{seed}")
    tree.location = location
    bpy.ops.object.shade_smooth()
    return tree


def build_rock(location, size=0.5):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=size, subdivisions=1,
                                          location=location)
    rock = bpy.context.active_object
    rock.scale = (1, 1, 0.6)
    assign_material(rock, make_material("Rock", (0.40, 0.40, 0.42), 0.9))
    return rock


# ============================================================
#  HOUSE WITH INTERIOR
# ============================================================

def build_house(location=(8, 3, 0)):
    W, D, H, T = 6.0, 5.0, 2.5, 0.2
    door_w, door_h = 1.2, 2.0

    wall_mat = make_material("HouseWall", (0.85, 0.80, 0.70), 0.7)
    floor_mat = make_material("HouseFloor", (0.45, 0.30, 0.20), 0.8)
    roof_mat = make_material("HouseRoof", (0.55, 0.20, 0.15), 0.6)
    bed_mat = make_material("Bed", (0.80, 0.30, 0.40), 0.8)
    table_mat = make_material("Table", (0.40, 0.25, 0.15), 0.7)
    rug_mat = make_material("Rug", (0.75, 0.65, 0.30), 0.9)

    parts = []

    # --- Floor ---
    bpy.ops.mesh.primitive_cube_add(size=1, location=(W / 2, D / 2, 0.05))
    floor = bpy.context.active_object
    floor.scale = (W, D, 0.1)
    assign_material(floor, floor_mat)
    parts.append(floor)

    # --- Back wall (y = D) ---
    bpy.ops.mesh.primitive_cube_add(size=1, location=(W / 2, D - T / 2, H / 2))
    b = bpy.context.active_object
    b.scale = (W, T, H)
    assign_material(b, wall_mat)
    parts.append(b)

    # --- Left wall (x = 0) ---
    bpy.ops.mesh.primitive_cube_add(size=1, location=(T / 2, D / 2, H / 2))
    b = bpy.context.active_object
    b.scale = (T, D, H)
    assign_material(b, wall_mat)
    parts.append(b)

    # --- Right wall (x = W) ---
    bpy.ops.mesh.primitive_cube_add(size=1, location=(W - T / 2, D / 2, H / 2))
    b = bpy.context.active_object
    b.scale = (T, D, H)
    assign_material(b, wall_mat)
    parts.append(b)

    # --- Front wall (y = 0) with door gap ---
    left_w = W / 2 - door_w / 2
    bpy.ops.mesh.primitive_cube_add(size=1, location=(left_w / 2, T / 2, H / 2))
    b = bpy.context.active_object
    b.scale = (left_w, T, H)
    assign_material(b, wall_mat)
    parts.append(b)

    right_center = W / 2 + door_w / 2 + left_w / 2
    bpy.ops.mesh.primitive_cube_add(size=1, location=(right_center, T / 2, H / 2))
    b = bpy.context.active_object
    b.scale = (left_w, T, H)
    assign_material(b, wall_mat)
    parts.append(b)

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(W / 2, T / 2, door_h + (H - door_h) / 2)
    )
    b = bpy.context.active_object
    b.scale = (door_w, T, H - door_h)
    assign_material(b, wall_mat)
    parts.append(b)

    # --- Roof ---
    bpy.ops.mesh.primitive_cube_add(size=1, location=(W / 2, D / 2, H + 0.1))
    roof = bpy.context.active_object
    roof.scale = (W + 0.4, D + 0.4, 0.2)
    assign_material(roof, roof_mat)
    parts.append(roof)

    # --- Interior: bed ---
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.2, 3.5, 0.30))
    bed = bpy.context.active_object
    bed.scale = (1.2, 2.0, 0.4)
    assign_material(bed, bed_mat)
    parts.append(bed)

    # --- Interior: table ---
    bpy.ops.mesh.primitive_cube_add(size=1, location=(4.5, 2.0, 0.65))
    table = bpy.context.active_object
    table.scale = (1.2, 0.8, 0.1)
    assign_material(table, table_mat)
    parts.append(table)

    for dx, dy in [(-0.5, -0.3), (0.5, -0.3), (-0.5, 0.3), (0.5, 0.3)]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(4.5 + dx, 2.0 + dy, 0.35))
        leg = bpy.context.active_object
        leg.scale = (0.08, 0.08, 0.5)
        assign_material(leg, table_mat)
        parts.append(leg)

    # --- Interior: stool ---
    bpy.ops.mesh.primitive_cube_add(size=1, location=(4.5, 3.0, 0.30))
    stool = bpy.context.active_object
    stool.scale = (0.5, 0.5, 0.4)
    assign_material(stool, table_mat)
    parts.append(stool)

    # --- Interior: rug ---
    bpy.ops.mesh.primitive_cube_add(size=1, location=(3.0, 2.0, 0.11))
    rug = bpy.context.active_object
    rug.scale = (2.5, 1.8, 0.02)
    assign_material(rug, rug_mat)
    parts.append(rug)

    house = join_objects(parts, "House")
    house.location = location
    return house


# ============================================================
#  CAT CHARACTER + RIG
# ============================================================

def build_cat():
    fur = make_material("CatFur", (0.75, 0.45, 0.20), 0.85)
    eye = make_material("CatEye", (0.05, 0.50, 0.10), 0.2)
    nose = make_material("CatNose", (0.90, 0.40, 0.40), 0.5)

    parts = []

    # Body
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.30, location=(0, 0, 0.50))
    body = bpy.context.active_object
    body.scale = (1.5, 0.8, 0.8)
    assign_material(body, fur)
    parts.append(body)

    # Head
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(0.50, 0, 0.75))
    head = bpy.context.active_object
    assign_material(head, fur)
    parts.append(head)

    # Ears
    for side in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(
            radius1=0.08, depth=0.18, location=(0.50, side * 0.12, 0.98)
        )
        ear = bpy.context.active_object
        assign_material(ear, fur)
        parts.append(ear)

    # Eyes
    for side in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(
            radius=0.04, location=(0.66, side * 0.09, 0.82)
        )
        e = bpy.context.active_object
        assign_material(e, eye)
        parts.append(e)

    # Nose
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=(0.70, 0, 0.72))
    n = bpy.context.active_object
    assign_material(n, nose)
    parts.append(n)

    # Tail
    bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=0.50,
                                        location=(-0.60, 0, 0.75))
    tail = bpy.context.active_object
    tail.rotation_euler = (0, math.radians(45), 0)
    assign_material(tail, fur)
    parts.append(tail)

    # Legs
    for x in (-0.25, 0.25):
        for y in (-0.18, 0.18):
            bpy.ops.mesh.primitive_cylinder_add(
                radius=0.07, depth=0.35, location=(x, y, 0.22)
            )
            leg = bpy.context.active_object
            assign_material(leg, fur)
            parts.append(leg)

    cat = join_objects(parts, "Cat")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.shade_smooth()
    return cat


def rig_cat(cat):
    bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
    arm = bpy.context.active_object
    arm.name = "CatRig"
    eb = arm.data.edit_bones
    eb.remove(eb[0])

    root = eb.new("root")
    root.head = (0, 0, 0.40)
    root.tail = (0.30, 0, 0.50)

    spine = eb.new("spine")
    spine.head = (0.30, 0, 0.50)
    spine.tail = (0.60, 0, 0.60)
    spine.parent = root

    head_b = eb.new("head")
    head_b.head = (0.60, 0, 0.60)
    head_b.tail = (0.90, 0, 0.75)
    head_b.parent = spine

    tail1 = eb.new("tail1")
    tail1.head = (-0.20, 0, 0.50)
    tail1.tail = (-0.50, 0, 0.70)
    tail1.parent = root

    tail2 = eb.new("tail2")
    tail2.head = (-0.50, 0, 0.70)
    tail2.tail = (-0.90, 0, 0.90)
    tail2.parent = tail1

    for i, (x, y) in enumerate(
        [(0.30, 0.18), (0.30, -0.18), (-0.25, 0.18), (-0.25, -0.18)]
    ):
        leg = eb.new(f"leg_{i}")
        leg.head = (x, y, 0.40)
        leg.tail = (x, y, 0.02)
        leg.parent = root

    bpy.ops.object.mode_set(mode='OBJECT')

    # Parent mesh to armature with automatic weights
    bpy.ops.object.select_all(action='DESELECT')
    cat.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    return arm


# ============================================================
#  PEOPLE
# ============================================================

def build_person(location, color=(0.20, 0.30, 0.70)):
    skin = make_material("Skin", (0.90, 0.70, 0.50), 0.7)
    shirt = make_material(f"Shirt_{color}", color, 0.6)
    pants = make_material("Pants", (0.10, 0.10, 0.30), 0.7)

    parts = []

    bpy.ops.mesh.primitive_cylinder_add(radius=0.20, depth=0.60,
                                        location=(0, 0, 1.20))
    torso = bpy.context.active_object
    assign_material(torso, shirt)
    parts.append(torso)

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, location=(0, 0, 1.70))
    head = bpy.context.active_object
    assign_material(head, skin)
    parts.append(head)

    for side in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=0.60,
                                            location=(side * 0.28, 0, 1.20))
        arm = bpy.context.active_object
        arm.rotation_euler = (0, side * math.radians(20), 0)
        assign_material(arm, shirt)
        parts.append(arm)

    for side in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=0.70,
                                            location=(side * 0.10, 0, 0.45))
        leg = bpy.context.active_object
        assign_material(leg, pants)
        parts.append(leg)

    person = join_objects(parts, "Person")
    person.location = location
    bpy.ops.object.shade_smooth()
    return person


# ============================================================
#  ANIMALS
# ============================================================

def build_animal(location, color=(0.50, 0.30, 0.15), kind="dog"):
    fur = make_material(f"Fur_{color}", color, 0.9)

    parts = []

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.30, location=(0, 0, 0.50))
    body = bpy.context.active_object
    body.scale = (1.4, 0.7, 0.7)
    assign_material(body, fur)
    parts.append(body)

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.20, location=(0.45, 0, 0.65))
    head = bpy.context.active_object
    assign_material(head, fur)
    parts.append(head)

    for x in (-0.25, 0.25):
        for y in (-0.15, 0.15):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=0.35,
                                                location=(x, y, 0.20))
            leg = bpy.context.active_object
            assign_material(leg, fur)
            parts.append(leg)

    bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=0.30,
                                        location=(-0.50, 0, 0.65))
    tail = bpy.context.active_object
    tail.rotation_euler = (0, math.radians(-45), 0)
    assign_material(tail, fur)
    parts.append(tail)

    for side in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(radius1=0.06, depth=0.15,
                                        location=(0.45, side * 0.10, 0.85))
        ear = bpy.context.active_object
        assign_material(ear, fur)
        parts.append(ear)

    animal = join_objects(parts, f"Animal_{kind}")
    animal.location = location
    bpy.ops.object.shade_smooth()
    return animal


# ============================================================
#  WORLD / LIGHT / CAMERA
# ============================================================

def setup_world():
    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.50, 0.70, 1.00, 1.0)
        bg.inputs[1].default_value = 1.0


def add_sun():
    bpy.ops.object.light_add(type='SUN', location=(10, -10, 20))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(45), math.radians(20), math.radians(30))
    return sun


def add_camera():
    bpy.ops.object.camera_add(location=(22, -28, 16))
    cam = bpy.context.active_object
    cam.name = "Camera"
    target = Vector((0, 0, 2))
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam
    return cam


# ============================================================
#  MAIN
# ============================================================

def main():
    reset_scene()
    setup_world()

    # ---- Environment ----
    build_beach()
    build_sea()

    # ---- Jungle: trees & rocks ----
    rnd = random.Random(42)
    for i in range(25):
        angle = rnd.uniform(0, math.tau)
        radius = rnd.uniform(15, 35)
        x = math.cos(angle) * radius
        y = math.sin(angle) * radius
        if math.hypot(x - 8, y - 3) < 6:  # keep house area clear
            continue
        build_tree((x, y, 0), height=rnd.uniform(4, 8), seed=i)

    for i in range(10):
        angle = rnd.uniform(0, math.tau)
        radius = rnd.uniform(10, 22)
        x = math.cos(angle) * radius
        y = math.sin(angle) * radius
        build_rock((x, y, 0.30), size=rnd.uniform(0.3, 0.8))

    # ---- House ----
    build_house(location=(8, 3, 0))

    # ---- Cat character (rigged) ----
    cat = build_cat()
    arm = rig_cat(cat)
    arm.location = (0, -6, 0)          # cat is parented to arm → follows
    cat["is_hero"] = True

    # ---- People ----
    build_person(location=(-3, 2, 0), color=(0.20, 0.40, 0.80))
    build_person(location=(4, -4, 0), color=(0.80, 0.30, 0.30))
    build_person(location=(10, -2, 0), color=(0.30, 0.70, 0.30))

    # ---- Animals ----
    build_animal(location=(-8, 5, 0), color=(0.50, 0.30, 0.15), kind="dog")
    build_animal(location=(6, 10, 0), color=(0.70, 0.50, 0.30), kind="fox")
    build_animal(location=(-12, -4, 0), color=(0.40, 0.20, 0.10), kind="bear")

    # ---- Camera & light ----
    add_sun()
    add_camera()

    print("✅ World generated: beach, sea, jungle, house, cat, people, animals.")


if __name__ == "__main__":
    main()