import bpy
import bmesh
import math
import os
import random
from mathutils import Vector

random.seed(42)

# ---------- helpers ----------

def _get_input(node, name):
    try:
        return node.inputs[name]
    except Exception:
        return None

def set_float_input(node, name, value):
    sock = _get_input(node, name)
    if sock is None:
        return
    try:
        sock.value = value
    except Exception:
        pass

def set_color_input(node, name, color):
    sock = _get_input(node, name)
    if sock is None:
        return
    try:
        sock.color = tuple(color)
    except Exception:
        pass

def make_material(name, base_color=(0.8, 0.8, 0.8), roughness=0.8, metallic=0.0,
                  emission_color=None, emission_strength=0.0, alpha=1.0,
                  transmission=0.0, use_noise=False, noise_scale=3.0, bump_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    set_color_input(bsdf, "Base Color", base_color)
    set_float_input(bsdf, "Roughness", roughness)
    set_float_input(bsdf, "Metallic", metallic)
    set_float_input(bsdf, "Alpha", alpha)
    if transmission:
        set_float_input(bsdf, "Transmission Weight", transmission)
        set_float_input(bsdf, "Transmission", transmission)
    if emission_color is not None:
        set_color_input(bsdf, "Emission Color", emission_color)
        set_float_input(bsdf, "Emission Strength", emission_strength)
    if use_noise:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        try:
            noise.inputs["Scale"].value = noise_scale
        except Exception:
            pass
        try:
            noise.inputs["Detail"].value = 2.0
        except Exception:
            pass
        bump = nt.nodes.new("ShaderNodeBump")
        try:
            bump.inputs["Strength"].value = bump_strength if bump_strength else 0.5
        except Exception:
            pass
        try:
            nt.links.new(noise.outputs["Color"], bump.inputs["Height"])
        except Exception:
            pass
        try:
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        except Exception:
            pass
    return mat

def add_modifier(obj, type_name, name=None, **attrs):
    try:
        mod = obj.modifiers.new(type_name, name if name else type_name)
        for k, v in attrs.items():
            try:
                setattr(mod, k, v)
            except Exception:
                pass
        return mod
    except Exception:
        return None

def create_mesh_object(name, verts, faces, material=None, location=(0.0, 0.0, 0.0),
                       rotation=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    obj.scale = scale
    if material is not None:
        mesh.materials.append(material)
    return obj

def tapered_cylinder(name, r_bottom, r_top, height, segments=16, material=None,
                     location=(0.0, 0.0, 0.0), rotation=(0.0, 0.0, 0.0)):
    verts = []
    for i in range(segments):
        a = 2.0 * math.pi * i / segments
        verts.append((r_bottom * math.cos(a), r_bottom * math.sin(a), 0.0))
    for i in range(segments):
        a = 2.0 * math.pi * i / segments
        verts.append((r_top * math.cos(a), r_top * math.sin(a), height))
    faces = []
    faces.append(tuple(reversed(range(segments))))
    faces.append(tuple(range(segments, 2 * segments)))
    for i in range(segments):
        nxt = (i + 1) % segments
        faces.append((i, nxt, segments + nxt, segments + i))
    return create_mesh_object(name, verts, faces, material, location, rotation)

def cone_mesh(name, radius, height, segments=16, material=None,
              location=(0.0, 0.0, 0.0), rotation=(0.0, 0.0, 0.0)):
    verts = [(0.0, 0.0, height)]
    for i in range(segments):
        a = 2.0 * math.pi * i / segments
        verts.append((radius * math.cos(a), radius * math.sin(a), 0.0))
    faces = []
    for i in range(segments):
        nxt = (i + 1) % segments
        faces.append((0, 1 + i, 1 + nxt))
    faces.append(tuple(reversed(range(1, 1 + segments))))
    return create_mesh_object(name, verts, faces, material, location, rotation)

def create_box(name, sx, sy, sz, location, rotation=(0.0, 0.0, 0.0), material=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.scale = (sx, sy, sz)
    if material is not None:
        obj.data.materials.append(material)
    return obj

def create_torus(name, major_radius, minor_radius, location, material=None,
                 major_segments=32, minor_segments=8):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_radius, minor_radius=minor_radius,
        major_segments=major_segments, minor_segments=minor_segments,
        location=location)
    obj = bpy.context.object
    obj.name = name
    if material is not None:
        obj.data.materials.append(material)
    return obj

def create_sphere(name, radius, location, material=None):
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=radius, segments=32, ring_count=16, location=location)
    obj = bpy.context.object
    obj.name = name
    if material is not None:
        obj.data.materials.append(material)
    return obj

def create_ico_rock(name, location, scale_xyz, material=None):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1.0, subdivisions=2, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale_xyz
    try:
        for i, v in enumerate(obj.data.vertices):
            v.co.x += math.sin(i * 1.37) * 0.18
            v.co.y += math.cos(i * 1.91) * 0.18
            v.co.z += math.sin(i * 2.23) * 0.12
        obj.data.update()
    except Exception:
        pass
    if material is not None:
        obj.data.materials.append(material)
    return obj

def create_cliff(material):
    mesh = bpy.data.meshes.new("Cliff")
    bm = bmesh.new()
    n = 24
    size = 32.0
    step = size / n
    for iy in range(n + 1):
        for ix in range(n + 1):
            x = -size / 2.0 + ix * step
            y = -size / 2.0 + iy * step
            bm.verts.new((x, y, 0.0))
    for iy in range(n):
        for ix in range(n):
            a = iy * (n + 1) + ix
            b = a + 1
            c = b + n + 1
            d = a + n + 1
            bm.faces.new((bm.verts[a], bm.verts[b], bm.verts[c], bm.verts[d]))
    for v in bm.verts:
        x = v.co.x
        y = v.co.y
        d = math.hypot(x, y)
        noise = math.sin(x * 0.9 + y * 0.7) * 0.12 + math.cos(x * 0.6 - y * 0.8) * 0.10
        if d < 9.0:
            h = 4.55 + noise * 0.3
        elif d < 14.0:
            h = 4.55 - (d - 9.0) * 0.28 + noise
        elif d < 20.0:
            h = 2.2 - (d - 14.0) * 0.18 + noise
        else:
            h = -0.6 - (d - 20.0) * 0.05 + noise * 0.5
        v.co.z = h
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Cliff", mesh)
    bpy.context.scene.collection.objects.link(obj)
    if material is not None:
        mesh.materials.append(material)
    add_modifier(obj, "SUBSURFACE", "Subdivision", levels=1)
    return obj

def create_beam(name, origin, direction, length, radius, material, segments=20):
    origin_v = Vector(origin)
    dir_v = Vector(direction).normalized()
    up = Vector((0.0, 0.0, 1.0))
    if abs(dir_v.dot(up)) > 0.9:
        up = Vector((0.0, 1.0, 0.0))
    u = dir_v.cross(up).normalized()
    v = dir_v.cross(u).normalized()
    centre = origin_v + dir_v * length
    verts = [tuple(origin_v)]
    for i in range(segments):
        a = 2.0 * math.pi * i / segments
        p = centre + (u * math.cos(a) + v * math.sin(a)) * radius
        verts.append(tuple(p))
    faces = []
    for i in range(segments):
        nxt = (i + 1) % segments
        faces.append((0, 1 + nxt, 1 + i))
    return create_mesh_object(name, verts, faces, material, location=(0.0, 0.0, 0.0))

def add_light(name, light_type, location, energy=1.0, color=(1.0, 1.0, 1.0),
              angle=None, distance=None):
    try:
        light_data = bpy.data.lights.new(name, light_type)
    except Exception:
        bpy.ops.object.light_add(location=location)
        obj = bpy.context.object
        obj.name = name
        try:
            obj.data.type = light_type
        except Exception:
            pass
        try:
            obj.data.energy = energy
        except Exception:
            pass
        try:
            obj.data.color = tuple(color)
        except Exception:
            pass
        return obj
    obj = bpy.data.objects.new(name, light_data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    try:
        light_data.energy = energy
    except Exception:
        pass
    try:
        light_data.color = tuple(color)
    except Exception:
        pass
    if angle is not None:
        try:
            light_data.angle = angle
        except Exception:
            pass
    if distance is not None:
        try:
            light_data.distance = distance
        except Exception:
            pass
    return obj

def look_at(obj, target):
    direction = Vector(target) - Vector(obj.location)
    if direction.length == 0.0:
        return
    obj.rotation_quaternion = direction.to_track_quat('-Z', 'Y')

def clear_scene():
    for obj in list(bpy.context.scene.objects):
        try:
            bpy.context.scene.collection.objects.remove(obj)
        except Exception:
            pass
    for mesh in list(bpy.data.meshes):
        try:
            bpy.data.meshes.remove(mesh)
        except Exception:
            pass
    for mat in list(bpy.data.materials):
        try:
            bpy.data.materials.remove(mat)
        except Exception:
            pass
    for light in list(bpy.data.lights):
        try:
            bpy.data.lights.remove(light)
        except Exception:
            pass
    for cam in list(bpy.data.cameras):
        try:
            bpy.data.cameras.remove(cam)
        except Exception:
            pass

# ---------- clear and setup ----------

clear_scene()
scene = bpy.context.scene
BASE_Z = 4.55
TOWER_H = 11.0
R_BOTTOM = 2.2
R_TOP = 1.55

def r_at(h):
    return R_BOTTOM + (R_TOP - R_BOTTOM) * (h / TOWER_H)

# ---------- procedural materials ----------

mat_tower_white = make_material("TowerWhite", (0.92, 0.90, 0.88), roughness=0.55,
                                use_noise=True, noise_scale=2.0, bump_strength=0.15)
mat_red = make_material("RedBand", (0.65, 0.12, 0.10), roughness=0.6,
                       use_noise=True, noise_scale=2.5, bump_strength=0.1)
mat_black = make_material("BlackMetal", (0.08, 0.08, 0.08), roughness=0.4, metallic=0.6)
mat_glass = make_material("LanternGlass", (0.8, 0.9, 1.0), roughness=0.08,
                          transmission=1.0)
mat_window_glass = make_material("WindowGlass", (0.10, 0.14, 0.18), roughness=0.1, metallic=0.3)
mat_wood = make_material("Wood", (0.35, 0.22, 0.12), roughness=0.85,
                         use_noise=True, noise_scale=3.0, bump_strength=0.2)
mat_rock = make_material("Rock", (0.36, 0.33, 0.30), roughness=0.95,
                         use_noise=True, noise_scale=4.0, bump_strength=0.6)
mat_water = make_material("Water", (0.04, 0.13, 0.22), roughness=0.18, metallic=0.1,
                          use_noise=True, noise_scale=1.5, bump_strength=0.1)
mat_cottage_white = make_material("CottageWhite", (0.90, 0.89, 0.85), roughness=0.7,
                                  use_noise=True, noise_scale=2.0, bump_strength=0.1)
mat_roof = make_material("RoofSlate", (0.18, 0.18, 0.20), roughness=0.75,
                         use_noise=True, noise_scale=3.0, bump_strength=0.2)
mat_lamp = make_material("LanternLamp", (1.0, 0.85, 0.5), roughness=0.3,
                         emission_color=(1.0, 0.85, 0.5), emission_strength=6.0)
mat_beam_outer = make_material("BeamOuter", (1.0, 0.8, 0.45), roughness=1.0,
                               emission_color=(1.0, 0.8, 0.45), emission_strength=1.5, alpha=0.12)
mat_beam_inner = make_material("BeamInner", (1.0, 0.85, 0.55), roughness=1.0,
                               emission_color=(1.0, 0.85, 0.55), emission_strength=2.5, alpha=0.28)
mat_grass = make_material("Grass", (0.15, 0.35, 0.12), roughness=0.9,
                          use_noise=True, noise_scale=3.0, bump_strength=0.2)
mat_foam = make_material("Foam", (0.9, 0.92, 0.95), roughness=0.5)
mat_moon = make_material("Moon", (0.9, 0.9, 0.95), roughness=0.3,
                         emission_color=(0.9, 0.9, 1.0), emission_strength=2.0)

# ---------- sea and cliff ----------

create_mesh_object("Sea", [(-100.0, -100.0, 0.0), (100.0, -100.0, 0.0),
                           (100.0, 100.0, 0.0), (-100.0, 100.0, 0.0)],
                   [(0, 1, 2, 3)], mat_water, location=(0.0, 0.0, 0.0))

create_cliff(mat_rock)
create_torus("FoamRing", 16.0, 0.35, (0.0, 0.0, 0.15), mat_foam, major_segments=48)

for i in range(12):
    ang = random.uniform(0.0, 2.0 * math.pi)
    dist = random.uniform(11.0, 17.0)
    loc = (math.cos(ang) * dist, math.sin(ang) * dist, 1.2)
    scl = (random.uniform(1.2, 2.4), random.uniform(1.0, 2.0), random.uniform(1.0, 1.8))
    create_ico_rock("Rock%d" % i, loc, scl, mat_rock)

for i in range(15):
    ang = random.uniform(0.0, 2.0 * math.pi)
    dist = random.uniform(2.0, 8.0)
    cone_mesh("Grass%d" % i, 0.3, 0.6, segments=8, material=mat_grass,
               location=(math.cos(ang) * dist, math.sin(ang) * dist, BASE_Z + 0.3))

create_sphere("Moon", 2.0, (-28.0, -18.0, 26.0), mat_moon)

# ---------- lighthouse ----------

tapered_cylinder("TowerBase", 2.8, 2.6, 0.5, segments=20, material=mat_tower_white,
                 location=(0.0, 0.0, BASE_Z))
tapered_cylinder("LighthouseTower", R_BOTTOM, R_TOP, TOWER_H, segments=20,
                 material=mat_tower_white, location=(0.0, 0.0, BASE_Z))

for h in [1.5, 3.0, 4.5, 6.0, 7.5, 9.0, 10.5]:
    tapered_cylinder("Band%.1f" % h, r_at(h) + 0.08, r_at(h) + 0.08, 0.28,
                     segments=20, material=mat_red, location=(0.0, 0.0, BASE_Z + h))

# door and steps
door_r = r_at(1.1)
create_box("DoorFrame", 0.18, 1.4, 2.4, (0.0, -(door_r - 0.02), BASE_Z + 1.1),
           (0.0, 0.0, -math.pi / 2.0), mat_black)
create_box("Door", 0.25, 1.2, 2.2, (0.0, -(door_r + 0.05), BASE_Z + 1.1),
           (0.0, 0.0, -math.pi / 2.0), mat_wood)
for idx, yy in enumerate([-2.6, -3.1, -3.6]):
    create_box("Step%d" % idx, 1.4, 0.5, 0.18,
               (0.0, yy, BASE_Z + 0.09 - idx * 0.04), (0.0, 0.0, 0.0), mat_rock)

# windows spiralling around tower
for wi, (height, angle_deg) in enumerate([(3.0, 30.0), (5.0, 110.0), (7.0, 200.0),
                                          (9.0, 290.0), (10.5, 160.0)]):
    th = math.radians(angle_deg)
    rr = r_at(height)
    create_box("WinFrame%d" % wi, 0.18, 0.85, 0.85,
               (rr * math.cos(th) - 0.02 * math.cos(th), rr * math.sin(th) - 0.02 * math.sin(th),
                BASE_Z + height), (0.0, 0.0, th), mat_black)
    create_box("WinGlass%d" % wi, 0.22, 0.65, 0.65,
               ((rr + 0.04) * math.cos(th), (rr + 0.04) * math.sin(th), BASE_Z + height),
               (0.0, 0.0, th), mat_window_glass)

# gallery and railing
gallery_top = BASE_Z + TOWER_H + 0.35
tapered_cylinder("Gallery", 2.15, 2.15, 0.35, segments=24, material=mat_tower_white,
                 location=(0.0, 0.0, BASE_Z + TOWER_H))
create_torus("RailBottom", 1.95, 0.05, (0.0, 0.0, gallery_top + 0.05), mat_black, major_segments=48)
create_torus("RailTop", 1.95, 0.05, (0.0, 0.0, gallery_top + 1.05), mat_black, major_segments=48)
for i in range(12):
    a = 2.0 * math.pi * i / 12.0
    tapered_cylinder("RailPost%d" % i, 0.06, 0.06, 1.05, segments=8, material=mat_black,
                     location=(1.95 * math.cos(a), 1.95 * math.sin(a), gallery_top + 0.525))

# lantern room
tapered_cylinder("LanternBase", 1.4, 1.4, 0.3, segments=20, material=mat_red,
                 location=(0.0, 0.0, gallery_top))
glass_bottom = gallery_top + 0.3
tapered_cylinder("LanternGlass", 1.25, 1.25, 2.0, segments=20, material=mat_glass,
                 location=(0.0, 0.0, glass_bottom))
for i in range(8):
    a = 2.0 * math.pi * i / 8.0
    tapered_cylinder("Mullion%d" % i, 0.07, 0.07, 2.0, segments=8, material=mat_black,
                     location=(1.3 * math.cos(a), 1.3 * math.sin(a), glass_bottom))
create_torus("LanternTopRing", 1.35, 0.07, (0.0, 0.0, glass_bottom + 2.0), mat_black, major_segments=32)
cone_mesh("LanternRoof", 1.7, 1.3, segments=20, material=mat_red,
          location=(0.0, 0.0, glass_bottom + 2.0))
tapered_cylinder("FinialStem", 0.12, 0.12, 0.6, segments=8, material=mat_black,
                 location=(0.0, 0.0, glass_bottom + 2.0 + 1.3 + 0.3))
lamp_z = glass_bottom + 1.0
lamp_obj = create_sphere("LanternLamp", 0.45, (0.0, 0.0, lamp_z), mat_lamp)
add_modifier(lamp_obj, "SUBSURFACE", "Subdivision", levels=1)
create_sphere("FinialBall", 0.28, (0.0, 0.0, glass_bottom + 2.0 + 1.3 + 0.6), mat_black)

# light beam cones
beam_dir = Vector((1.0, -1.2, -0.15))
create_beam("BeamOuter", (0.0, 0.0, lamp_z), beam_dir, 16.0, 2.4, mat_beam_outer)
create_beam("BeamInner", (0.0, 0.0, lamp_z), beam_dir, 12.0, 1.1, mat_beam_inner)

# ---------- keeper's cottage ----------

cottage_x = 6.5
cottage_y = -3.5
wall = create_box("CottageWalls", 6.0, 4.0, 3.0,
                  (cottage_x, cottage_y, BASE_Z + 1.5), (0.0, 0.0, 0.0), mat_cottage_white)
add_modifier(wall, "BEVEL", "Bevel", width=0.04, segments=2)
create_box("RoofFront", 6.6, 3.2, 0.18,
           (cottage_x, cottage_y - 1.15, BASE_Z + 4.1), (0.76, 0.0, 0.0), mat_roof)
create_box("RoofBack", 6.6, 3.2, 0.18,
           (cottage_x, cottage_y + 1.15, BASE_Z + 4.1), (-0.76, 0.0, 0.0), mat_roof)
gable_verts = [(-3.0, -2.3, 0.0), (3.0, -2.3, 0.0), (3.0, 2.3, 0.0),
               (-3.0, 2.3, 0.0), (-3.0, 0.0, 2.2), (3.0, 0.0, 2.2)]
create_mesh_object("CottageGables", gable_verts, [(0, 4, 3), (1, 2, 5)],
                   mat_cottage_white, location=(cottage_x, cottage_y, BASE_Z + 3.0))
create_box("Chimney", 0.8, 0.8, 1.6,
           (cottage_x + 1.5, cottage_y, BASE_Z + 5.6), (0.0, 0.0, 0.0), mat_rock)
create_box("CottageDoor", 0.25, 1.0, 2.0,
           (cottage_x, cottage_y - 2.05, BASE_Z + 1.0), (0.0, 0.0, -math.pi / 2.0), mat_wood)
for off in [-1.8, 1.8]:
    create_box("CottageWinFrame", 0.18, 0.8, 0.8,
               (cottage_x + off, cottage_y - 2.03, BASE_Z + 1.6),
               (0.0, 0.0, -math.pi / 2.0), mat_black)
    create_box("CottageWinGlass", 0.22, 0.6, 0.6,
               (cottage_x + off, cottage_y - 2.07, BASE_Z + 1.6),
               (0.0, 0.0, -math.pi / 2.0), mat_window_glass)
create_box("CottageSideFrame", 0.18, 0.8, 0.8,
           (cottage_x + 3.03, cottage_y, BASE_Z + 1.6), (0.0, 0.0, 0.0), mat_black)
create_box("CottageSideGlass", 0.22, 0.6, 0.6,
           (cottage_x + 3.07, cottage_y, BASE_Z + 1.6), (0.0, 0.0, 0.0), mat_window_glass)

for i in range(6):
    t = i / 5.0
    tapered_cylinder("PathStone%d" % i, 0.45, 0.45, 0.15, segments=12, material=mat_rock,
                     location=(0.0 + t * 6.5, -3.2 - t * 0.3, BASE_Z + 0.07))

# ---------- dusk lighting ----------

world = scene.world
if world is not None:
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg is not None:
        try:
            bg.inputs[0].color = (0.04, 0.07, 0.14)
        except Exception:
            pass
        try:
            bg.inputs[1].value = 1.0
        except Exception:
            pass

sun = add_light("Sun", "SUN", (-15.0, -10.0, 18.0), energy=1.2, color=(1.0, 0.55, 0.3))
sun.rotation_euler = (math.radians(52.0), math.radians(12.0), math.radians(35.0))

add_light("LanternPoint", "POINT", (0.0, 0.0, lamp_z), energy=600.0,
          color=(1.0, 0.85, 0.55), distance=0.0)
spot = add_light("BeamSpot", "SPOT", (0.0, 0.0, lamp_z), energy=4000.0,
                 color=(1.0, 0.85, 0.55), angle=0.35, distance=45.0)
look_at(spot, (beam_dir.x * 20.0, beam_dir.y * 20.0, lamp_z + beam_dir.z * 20.0))
add_light("CottageLight", "POINT", (cottage_x, cottage_y, BASE_Z + 1.5), energy=25.0,
          color=(1.0, 0.7, 0.45), distance=10.0)
add_light("FillLight", "POINT", (10.0, -10.0, 10.0), energy=20.0,
          color=(0.5, 0.6, 0.8), distance=0.0)

# ---------- camera ----------

bpy.ops.object.camera_add(location=(20.0, -20.0, 10.0))
camera = bpy.context.object
camera.name = "Camera"
try:
    camera.data.lens = 35.0
except Exception:
    pass
look_at(camera, (0.0, 0.0, 8.0))
scene.camera = camera

# ---------- render settings ----------

scene.render.engine = 'CYCLES'
scene.render.resolution_x = 1280
scene.render.resolution_y = 800
scene.render.image_format = 'PNG'
scene.render.film_transparent = False
try:
    scene.cycles.samples = 64
except Exception:
    pass
try:
    scene.cycles.device = 'CPU'
except Exception:
    try:
        scene.cycles.compute_device = 'CPU'
    except Exception:
        pass
try:
    scene.cycles.use_adaptive_sampling = False
except Exception:
    pass
try:
    scene.cycles.max_bounces = 8
except Exception:
    pass
try:
    scene.cycles.use_denoising = False
except Exception:
    pass

OUT_PNG = os.environ.get("OUT_PNG", "/tmp/lighthouse.png")
OUT_BLEND = os.environ.get("OUT_BLEND", "/tmp/lighthouse.blend")
for _path in (OUT_PNG, OUT_BLEND):
    _dir = os.path.dirname(_path)
    if _dir and not os.path.exists(_dir):
        os.makedirs(_dir, exist_ok=True)

scene.render.filepath = OUT_PNG
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_mainfile(filepath=OUT_BLEND)
print("Rendered:", OUT_PNG)
print("Saved:", OUT_BLEND)
