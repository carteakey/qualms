import bpy
import bmesh
import math
import os
import random
from mathutils import Vector

OUT_PNG = os.environ.get("OUT_PNG", "/tmp/output.png")
OUT_BLEND = os.environ.get("OUT_BLEND", "/tmp/scene.blend")

def ensure_parent(path):
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)

ensure_parent(OUT_PNG)
ensure_parent(OUT_BLEND)

def set_input(node, name, value):
    try:
        socket = node.inputs[name]
    except Exception:
        return
    expanded = value
    if isinstance(value, tuple) and len(value) == 3:
        expanded = (value[0], value[1], value[2], 1.0)
    try:
        socket.default_value = expanded
        return
    except Exception:
        pass
    try:
        socket.value = expanded
    except Exception:
        pass

def make_material(name, color, roughness=0.85, metallic=0.0, emission_color=None,
                 emission_strength=0.0, transmission=0.0, alpha=1.0,
                 noise=False, noise_scale=5.0, noise_dark_factor=0.55):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    try:
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
    except Exception:
        bsdf = None
    if bsdf is None:
        return mat
    set_input(bsdf, "Base Color", color)
    set_input(bsdf, "Roughness", roughness)
    set_input(bsdf, "Metallic", metallic)
    set_input(bsdf, "Transmission Weight", transmission)
    set_input(bsdf, "Alpha", alpha)
    if emission_color is not None:
        set_input(bsdf, "Emission Color", emission_color)
        set_input(bsdf, "Emission Strength", emission_strength)
    if noise:
        try:
            tex = mat.node_tree.nodes.new(type="ShaderNodeTexNoise")
            set_input(tex, "Scale", noise_scale)
            set_input(tex, "Detail", 2.0)
            set_input(tex, "Roughness", 0.8)
            ramp = mat.node_tree.nodes.new(type="ShaderNodeColorRamp")
            dark = tuple(max(0.0, min(1.0, c * noise_dark_factor)) for c in color)
            light = tuple(min(1.0, c * 1.15 + 0.03) for c in color)
            points = ramp.colorRampPoints
            points[0].location = 0.0
            points[0].color = (dark[0], dark[1], dark[2], 1.0)
            points[1].location = 1.0
            points[1].color = (light[0], light[1], light[2], 1.0)
            mat.node_tree.links.new(tex.outputs["Color"], ramp.inputs["Color"])
            mat.node_tree.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        except Exception:
            pass
    return mat

def assign_material(obj, mat):
    if obj is None or obj.type != "MESH":
        return
    if mat not in obj.data.materials:
        obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.material_index = 0

def set_smooth(obj, smooth=True):
    if obj is not None and obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = smooth

def add_box(name, location, dimensions, rotation=(0.0, 0.0, 0.0), material=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = dimensions
    if material is not None:
        assign_material(obj, material)
    return obj

def add_cylinder(name, radius, depth, location, vertices=32, rotation=(0.0, 0.0, 0.0), material=None, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                        location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    if material is not None:
        assign_material(obj, material)
    set_smooth(obj, smooth)
    return obj

def add_cone(name, radius, depth, location, vertices=32, rotation=(0.0, 0.0, 0.0), material=None, smooth=True):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius=radius, depth=depth,
                                    location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    if material is not None:
        assign_material(obj, material)
    set_smooth(obj, smooth)
    return obj

def add_sphere(name, radius, location, segments=32, ring_count=16, rotation=(0.0, 0.0, 0.0), material=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=ring_count,
                                         radius=radius, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    if material is not None:
        assign_material(obj, material)
    set_smooth(obj, True)
    return obj

def add_torus(name, major_radius, minor_radius, location, rotation=(0.0, 0.0, 0.0), material=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major_radius, minor_radius=minor_radius,
                                     location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    if material is not None:
        assign_material(obj, material)
    set_smooth(obj, True)
    return obj

def create_custom_mesh(name, verts, faces, material=None, smooth=True):
    mesh = bpy.data.meshes.new(name + "Mesh")
    bm = bmesh.new()
    bm_verts = [bm.verts.new(v) for v in verts]
    for f in faces:
        try:
            bm.faces.new([bm_verts[i] for i in f])
        except Exception:
            pass
    bm.to_mesh(mesh)
    try:
        bm.free()
    except Exception:
        pass
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if material is not None:
        assign_material(obj, material)
    set_smooth(obj, smooth)
    return obj

def tapered_cylinder(name, bottom_radius, top_radius, height, location, segments=32, material=None):
    verts = []
    for i in range(segments):
        a = 2.0 * math.pi * i / segments
        verts.append((bottom_radius * math.cos(a), bottom_radius * math.sin(a), 0.0))
    for i in range(segments):
        a = 2.0 * math.pi * i / segments
        verts.append((top_radius * math.cos(a), top_radius * math.sin(a), height))
    bottom_center = 2 * segments
    top_center = 2 * segments + 1
    verts.append((0.0, 0.0, 0.0))
    verts.append((0.0, 0.0, height))
    faces = []
    for i in range(segments):
        nxt = (i + 1) % segments
        faces.append((i, nxt, segments + nxt, segments + i))
        faces.append((top_center, segments + i, segments + nxt))
        faces.append((bottom_center, nxt, i))
    obj = create_custom_mesh(name, verts, faces, material=material, smooth=True)
    obj.location = location
    return obj

def add_modifier(obj, modifier_type, name, **props):
    try:
        mod = obj.modifiers.new(type=modifier_type, name=name)
        for key, value in props.items():
            try:
                setattr(mod, key, value)
            except Exception:
                pass
        return mod
    except Exception:
        return None

def add_light(name, light_type, location, energy, color, angle=None):
    bpy.ops.object.light_add(type=light_type, location=location)
    obj = bpy.context.active_object
    obj.name = name
    try:
        obj.data.energy = energy
    except Exception:
        pass
    try:
        obj.data.color = color
    except Exception:
        pass
    if angle is not None:
        try:
            obj.data.angle = angle
        except Exception:
            pass
    return obj

def look_at(obj, target):
    vec = Vector(target) - Vector(obj.location)
    if vec.length == 0.0:
        return
    q = Vector((0.0, 0.0, -1.0)).rotation_difference(vec.normalized())
    obj.rotation_quaternion = q

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    for data_blocks in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras,
                        bpy.data.lights, bpy.data.curves):
        try:
            for item in list(data_blocks):
                if getattr(item, "users", 1) == 0:
                    try:
                        data_blocks.remove(item)
                    except Exception:
                        pass
        except Exception:
            pass

clear_scene()

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
try:
    scene.cycles.device = 'CPU'
except Exception:
    pass
try:
    scene.cycles.sample_count = 64
except Exception:
    pass
try:
    scene.cycles.samples = 64
except Exception:
    pass
try:
    scene.cycles.use_adaptive_sampling = False
except Exception:
    pass
try:
    scene.cycles.use_denoising = False
except Exception:
    pass
scene.render.resolution_x = 1280
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.filepath = OUT_PNG
try:
    scene.render.image_settings.file_format = 'PNG'
except Exception:
    pass
try:
    scene.render.image_settings.color_mode = 'RGB'
except Exception:
    pass

try:
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg is not None:
        set_input(bg, "Color", (0.07, 0.06, 0.14))
        set_input(bg, "Strength", 1.0)
except Exception:
    pass

# Procedural materials
white_mat = make_material("White Paint", (0.95, 0.94, 0.90), roughness=0.6, noise=True, noise_scale=3.0)
red_mat = make_material("Red Paint", (0.78, 0.12, 0.08), roughness=0.6, noise=True, noise_scale=3.0)
dark_metal = make_material("Dark Metal", (0.15, 0.15, 0.16), roughness=0.45, metallic=0.8)
glass_mat = make_material("Glass", (0.85, 0.92, 1.0), roughness=0.08, transmission=1.0)
window_mat = make_material("Window Glass", (0.12, 0.16, 0.22), roughness=0.1,
                           emission_color=(1.0, 0.65, 0.35), emission_strength=0.6)
stone_mat = make_material("Stone", (0.55, 0.52, 0.48), roughness=0.9, noise=True, noise_scale=6.0)
rock_mat = make_material("Rock", (0.38, 0.36, 0.34), roughness=0.95, noise=True, noise_scale=7.0)
sea_mat = make_material("Sea", (0.08, 0.20, 0.35), roughness=0.18, metallic=0.1, noise=True, noise_scale=1.5)
roof_mat = make_material("Roof", (0.18, 0.14, 0.12), roughness=0.8, noise=True, noise_scale=4.0)
cottage_white = make_material("Cottage White", (0.92, 0.90, 0.85), roughness=0.65, noise=True, noise_scale=3.0)
door_mat = make_material("Door Wood", (0.25, 0.15, 0.08), roughness=0.7)
glow_mat = make_material("Lantern Glow", (1.0, 0.65, 0.35), roughness=0.4,
                        emission_color=(1.0, 0.65, 0.35), emission_strength=6.0)
beam_mat = make_material("Light Beam", (1.0, 0.7, 0.4), roughness=0.8, alpha=0.12,
                        emission_color=(1.0, 0.7, 0.4), emission_strength=2.0)
grass_mat = make_material("Grass", (0.15, 0.25, 0.12), roughness=0.95, noise=True, noise_scale=5.0)
gold_mat = make_material("Gold", (0.8, 0.6, 0.2), roughness=0.3, metallic=0.9)
path_mat = make_material("Path Stone", (0.5, 0.48, 0.44), roughness=0.9, noise=True, noise_scale=5.0)

# Cliff (bmesh grid terrain)
grid = 24
size = 44.0
step = size / grid
verts = []
for iy in range(grid + 1):
    for ix in range(grid + 1):
        x = -size / 2.0 + ix * step
        y = -size / 2.0 + iy * step
        dist = math.hypot(x, y)
        if dist <= 13.0:
            z = 7.2 + 0.12 * math.sin(x * 0.6 + y * 0.4) * math.cos(y * 0.5 - x * 0.3)
        else:
            factor = max(0.0, 1.0 - (dist - 13.0) / 9.0)
            if factor <= 0.0:
                base = -0.5
            else:
                base = 7.2 * (factor ** 1.3)
            z = base + 0.6 * math.sin(x * 0.8 + y * 0.6) * math.cos(y * 0.7 - x * 0.4)
        verts.append((x, y, z))
faces = []
for iy in range(grid):
    for ix in range(grid):
        a = iy * (grid + 1) + ix
        b = a + 1
        c = (iy + 1) * (grid + 1) + ix + 1
        d = (iy + 1) * (grid + 1) + ix
        faces.append((a, b, c, d))
cliff = create_custom_mesh("Cliff", verts, faces, material=rock_mat, smooth=True)
add_modifier(cliff, "SUBSURFACE", "Smooth Cliff", level=1)

# Sea (bmesh grid with waves)
sea_grid = 24
sea_size = 200.0
sea_step = sea_size / sea_grid
sea_verts = []
for iy in range(sea_grid + 1):
    for ix in range(sea_grid + 1):
        x = -sea_size / 2.0 + ix * sea_step
        y = -sea_size / 2.0 + iy * sea_step
        z = 0.12 * math.sin(x * 0.25 + y * 0.18) + 0.08 * math.cos(x * 0.13 - y * 0.22)
        sea_verts.append((x, y, z))
sea_faces = []
for iy in range(sea_grid):
    for ix in range(sea_grid):
        a = iy * (sea_grid + 1) + ix
        b = a + 1
        c = (iy + 1) * (sea_grid + 1) + ix + 1
        d = (iy + 1) * (sea_grid + 1) + ix
        sea_faces.append((a, b, c, d))
sea = create_custom_mesh("Sea", sea_verts, sea_faces, material=sea_mat, smooth=True)
add_modifier(sea, "SUBSURFACE", "Smooth Sea", level=1)

# Lighthouse
base_z = 7.6
lh_height = 10.5
lh_top = base_z + lh_height

add_cylinder("Lighthouse Platform", radius=3.6, depth=0.5, location=(0.0, 0.0, 7.35),
             vertices=32, material=stone_mat)
tower = tapered_cylinder("Lighthouse Tower", 2.3, 1.6, lh_height, (0.0, 0.0, base_z),
                         segments=32, material=white_mat)
add_modifier(tower, "BEVEL", "Tower Edge", width=0.05, segments=3)

for idx, offset in enumerate([2.2, 4.6, 7.0, 9.4]):
    r = 2.3 + (1.6 - 2.3) * (offset / lh_height)
    add_cylinder(f"Red Band {idx + 1}", radius=r + 0.06, depth=0.7,
                 location=(0.0, 0.0, base_z + offset), vertices=32, material=red_mat)

# Gallery with railing
add_cylinder("Gallery Floor", radius=2.0, depth=0.35, location=(0.0, 0.0, lh_top + 0.175),
             vertices=32, material=dark_metal)
for i in range(16):
    a = 2.0 * math.pi * i / 16.0
    add_cylinder(f"Gallery Post {i + 1}", radius=0.06, depth=1.0,
                 location=(1.85 * math.cos(a), 1.85 * math.sin(a), lh_top + 0.85),
                 vertices=8, material=dark_metal)
add_torus("Gallery Top Rail", major_radius=1.85, minor_radius=0.06,
          location=(0.0, 0.0, lh_top + 1.35), material=dark_metal)
add_torus("Gallery Bottom Rail", major_radius=1.85, minor_radius=0.04,
          location=(0.0, 0.0, lh_top + 0.4), material=dark_metal)

# Lantern room
lantern_bottom = lh_top + 0.35
tapered_cylinder("Lantern Room", 1.5, 1.3, 2.0, (0.0, 0.0, lantern_bottom),
                 segments=16, material=glass_mat)
for i in range(8):
    a = 2.0 * math.pi * i / 8.0
    add_cylinder(f"Lantern Mullion {i + 1}", radius=0.05, depth=2.0,
                 location=(1.42 * math.cos(a), 1.42 * math.sin(a), lantern_bottom + 1.0),
                 vertices=8, material=dark_metal)
add_cone("Lantern Roof", radius=1.8, depth=1.2, location=(0.0, 0.0, lantern_bottom + 2.6),
         vertices=16, material=dark_metal)
finial_z = lantern_bottom + 2.0 + 1.2 + 0.25
add_sphere("Lantern Finial", radius=0.25, location=(0.0, 0.0, finial_z), material=gold_mat)
add_cylinder("Lightning Rod", radius=0.03, depth=0.7,
             location=(0.0, 0.0, finial_z + 0.5), vertices=8, material=dark_metal)
add_sphere("Lantern Light Source", radius=0.35, location=(0.0, 0.0, lantern_bottom + 1.0),
           material=glow_mat)
# Visible beam cone, apex at lantern, base toward sea (-Y)
add_cone("Light Beam", radius=2.0, depth=18.0, location=(0.0, -9.0, lantern_bottom + 1.0),
         vertices=24, rotation=(math.radians(-90.0), 0.0, 0.0), material=beam_mat)

# Door, steps and windows (south face)
add_box("Door Frame", location=(0.0, -2.27, base_z + 0.95), dimensions=(1.3, 0.12, 2.0),
        material=dark_metal)
add_box("Lighthouse Door", location=(0.0, -2.35, base_z + 0.9), dimensions=(1.0, 0.1, 1.8),
        material=door_mat)
for i in range(3):
    add_box(f"Step {i + 1}", location=(0.0, -2.9 - i * 0.55, 7.55 - i * 0.25),
            dimensions=(1.4, 0.5, 0.2), material=stone_mat)
for idx, offset in enumerate([2.8, 4.8, 6.8, 8.8]):
    r = 2.3 + (1.6 - 2.3) * (offset / lh_height)
    add_box(f"Window Frame {idx + 1}", location=(0.0, -r - 0.03, base_z + offset),
            dimensions=(0.9, 0.08, 1.2), material=dark_metal)
    add_box(f"Window {idx + 1}", location=(0.0, -r - 0.08, base_z + offset),
            dimensions=(0.7, 0.08, 1.0), material=window_mat)
r_east = 2.3 + (1.6 - 2.3) * (5.4 / lh_height)
add_box("East Window Frame", location=(r_east + 0.03, 0.0, base_z + 5.4),
        dimensions=(0.08, 0.9, 1.2), material=dark_metal)
add_box("East Window", location=(r_east + 0.08, 0.0, base_z + 5.4),
        dimensions=(0.08, 0.7, 1.0), material=window_mat)

# Keeper's cottage
cottage_x = -7.0
cottage_y = 2.0
add_box("Cottage Platform", location=(cottage_x, cottage_y, 7.3),
        dimensions=(6.2, 4.6, 0.3), material=stone_mat)
add_box("Keeper Cottage", location=(cottage_x, cottage_y, 8.5),
        dimensions=(5.0, 3.5, 2.6), material=cottage_white)
roof_verts = [(-2.9, -2.1, 0.0), (2.9, -2.1, 0.0), (2.9, 2.1, 0.0),
              (-2.9, 2.1, 0.0), (0.0, -2.1, 1.8), (0.0, 2.1, 1.8)]
roof_faces = [(3, 2, 1, 0), (0, 1, 4), (2, 3, 5), (3, 0, 4, 5), (1, 2, 5, 4)]
roof = create_custom_mesh("Cottage Roof", roof_verts, roof_faces, material=roof_mat, smooth=False)
roof.location = (cottage_x, cottage_y, 9.8)
add_modifier(roof, "BEVEL", "Roof Edge", width=0.04, segments=2)
add_box("Chimney", location=(cottage_x - 1.2, cottage_y + 1.0, 11.2),
        dimensions=(0.8, 0.8, 1.8), material=stone_mat)
add_box("Cottage Door", location=(cottage_x, cottage_y - 1.8, 8.1),
        dimensions=(0.9, 0.1, 1.8), material=door_mat)
for dx in (-1.6, 1.6):
    add_box("Cottage Window Frame", location=(cottage_x + dx, cottage_y - 1.78, 8.6),
            dimensions=(0.9, 0.08, 1.0), material=dark_metal)
    add_box("Cottage Window", location=(cottage_x + dx, cottage_y - 1.85, 8.6),
            dimensions=(0.7, 0.08, 0.8), material=window_mat)
for i in range(4):
    add_box(f"Path Stone {i + 1}", location=(-4.5 + i * 1.0, 0.5, 7.35),
            dimensions=(0.9, 0.8, 0.12), material=path_mat)

# Rocks and shrubs
random.seed(42)
for i in range(8):
    x = random.uniform(-11.0, 11.0)
    y = random.uniform(-11.0, 11.0)
    if math.hypot(x, y) < 4.5 or math.hypot(x - cottage_x, y - cottage_y) < 4.0:
        continue
    rock = add_sphere(f"Plateau Rock {i + 1}", radius=random.uniform(0.8, 1.4),
                      location=(x, y, 7.15), material=rock_mat)
    rock.scale = (random.uniform(1.2, 1.6), random.uniform(1.0, 1.3), random.uniform(0.7, 0.9))
for i in range(8):
    a = random.uniform(0.0, math.tau)
    radius_pos = random.uniform(15.0, 17.0)
    x = radius_pos * math.cos(a)
    y = radius_pos * math.sin(a)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0, location=(x, y, 4.5),
                                          rotation=(random.uniform(0.0, 3.0), random.uniform(0.0, 3.0), random.uniform(0.0, 3.0)))
    rock = bpy.context.active_object
    rock.name = f"Edge Rock {i + 1}"
    rock.scale = (random.uniform(1.8, 2.6), random.uniform(1.4, 2.0), random.uniform(1.0, 1.4))
    assign_material(rock, rock_mat)
    set_smooth(rock, True)
for i in range(8):
    x = random.uniform(-12.0, 12.0)
    y = random.uniform(-12.0, 12.0)
    if math.hypot(x, y) < 4.5 or math.hypot(x - cottage_x, y - cottage_y) < 4.0:
        continue
    shrub = add_sphere(f"Shrub {i + 1}", radius=random.uniform(0.6, 1.0),
                       location=(x, y, 7.35), material=grass_mat)
    shrub.scale = (1.0, 1.0, 0.8)
for idx, pos in enumerate([(-25.0, -35.0, 0.5), (28.0, -38.0, 0.5), (10.0, -45.0, 0.5)]):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=3.0, location=pos,
                                          rotation=(0.4 * idx, 0.3 * idx, 0.2 * idx))
    rock = bpy.context.active_object
    rock.name = f"Sea Rock {idx + 1}"
    rock.scale = (1.0, 1.0, 0.6)
    assign_material(rock, rock_mat)
    set_smooth(rock, True)

# Dusk lighting
sun = add_light("Dusk Sun", "SUN", (-20.0, -28.0, 12.0), 1.4, (1.0, 0.55, 0.3))
look_at(sun, (0.0, 0.0, 6.0))
lantern_point = add_light("Lantern Point", "POINT", (0.0, 0.0, lantern_bottom + 1.0),
                          120.0, (1.0, 0.7, 0.4))
try:
    lantern_point.data.distance = 25.0
except Exception:
    pass
beam_spot = add_light("Lantern Beam", "SPOT", (0.0, 0.0, lantern_bottom + 1.0),
                      3000.0, (1.0, 0.8, 0.5), angle=math.radians(28.0))
look_at(beam_spot, (0.0, -25.0, lantern_bottom + 1.0))
add_light("Cottage Light", "POINT", (cottage_x, cottage_y, 8.6), 25.0, (1.0, 0.7, 0.4))
fill = add_light("Blue Fill", "SUN", (15.0, 20.0, 18.0), 0.3, (0.4, 0.5, 0.8))
look_at(fill, (0.0, 0.0, 6.0))

# Camera framing the whole scene
bpy.ops.object.camera_add(location=(20.0, -22.0, 13.0))
cam = bpy.context.active_object
cam.name = "Camera"
try:
    cam.data.lens = 35.0
except Exception:
    pass
look_at(cam, (-2.0, 0.0, 10.0))
scene.camera = cam

print("Rendering...", flush=True)
bpy.ops.render.render(write_still=True)
print("Saving scene...", flush=True)
bpy.ops.wm.save_mainfile(filepath=OUT_BLEND)
