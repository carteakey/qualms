import bpy
import bmesh
import math
import os
import random
from mathutils import Vector


def active_object():
    try:
        return bpy.context.view_layer.objects.active
    except Exception:
        return bpy.context.active_object


def shade_smooth(obj):
    if obj and obj.type == 'MESH':
        for poly in obj.data.polygons:
            poly.use_smooth = True


def assign_material(obj, mat):
    if obj and obj.type == 'MESH' and mat:
        if len(obj.data.materials) == 0:
            obj.data.materials.append(mat)
        else:
            obj.data.materials[0] = mat


def add_subsurf(obj, levels=1):
    if not obj:
        return None
    mod = obj.modifiers.new(name="Subdivision", type='SUBSURF')
    mod.levels = levels
    mod.render_levels = levels
    return mod


def add_array_modifier(obj, offset, count):
    if not obj:
        return None
    mod = obj.modifiers.new(name="Array", type='ARRAY')
    mod.offset_type = 'FIXED'
    try:
        mod.offset = offset
    except Exception:
        pass
    mod.count = count
    return mod


def set_input(node, names, value):
    for name in names:
        if name in node.inputs:
            try:
                node.inputs[name].default_value = value
                return True
            except Exception:
                pass
    return False


def link_nodes(tree, from_node, from_names, to_node, to_names):
    for fn in from_names:
        if fn in from_node.outputs:
            for tn in to_names:
                if tn in to_node.inputs:
                    try:
                        tree.links.new(from_node.outputs[fn], to_node.inputs[tn])
                        return True
                    except Exception:
                        pass
    return False


def new_node(tree, types):
    for t in types:
        try:
            return tree.nodes.new(t)
        except Exception:
            continue
    return None


def make_principled(name, color, roughness=0.7, metallic=0.0,
                    emission_color=None, emission_strength=0.0,
                    transmission=0.0, transmission_roughness=0.05, noise=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes.get("BSDF Principled")
    if not bsdf:
        bsdf = new_node(tree, ['ShaderNodeBsdfPrincipled'])
    if bsdf:
        set_input(bsdf, ["Base Color"], (color[0], color[1], color[2], 1.0))
        set_input(bsdf, ["Roughness"], roughness)
        set_input(bsdf, ["Metallic"], metallic)
        if emission_color is not None:
            set_input(bsdf, ["Emission Color", "Emission"],
                      (emission_color[0], emission_color[1], emission_color[2], 1.0))
            set_input(bsdf, ["Emission Strength", "Emission Power"], emission_strength)
        if transmission > 0.0:
            set_input(bsdf, ["Transmission Weight", "Transmission"], transmission)
            set_input(bsdf, ["Transmission Roughness"], transmission_roughness)
        if noise:
            noise_node = new_node(tree, ['ShaderNodeTexNoise'])
            if noise_node:
                if 'Scale' in noise_node.inputs:
                    try:
                        noise_node.inputs['Scale'].default_value = 2.5
                    except Exception:
                        pass
                bump = new_node(tree, ['ShaderNodeBump'])
                if bump:
                    if 'Strength' in bump.inputs:
                        try:
                            bump.inputs['Strength'].default_value = 0.5
                        except Exception:
                            pass
                    if 'Distance' in bump.inputs:
                        try:
                            bump.inputs['Distance'].default_value = 0.15
                        except Exception:
                            pass
                    link_nodes(tree, noise_node, ["Color", "Fac"], bump, ["Height"])
                    link_nodes(tree, bump, ["Normal"], bsdf, ["Normal"])
    return mat


def make_sky_material():
    mat = bpy.data.materials.new("SkyDusk")
    mat.use_nodes = True
    tree = mat.node_tree
    emission = new_node(tree, ["ShaderNodeBsdfEmission", "ShaderNodeEmission"])
    if not emission:
        return mat
    try:
        emission.inputs[0].default_value = (0.1, 0.1, 0.2, 1.0)
    except Exception:
        pass
    try:
        emission.inputs[1].default_value = 1.0
    except Exception:
        pass
    output = tree.nodes.get("Material Output")
    if output:
        try:
            tree.links.new(emission.outputs[0], output.inputs[0])
        except Exception:
            pass

    coord = new_node(tree, ['ShaderNodeTexCoord'])
    sep = new_node(tree, ['ShaderNodeSeparateXYZ'])
    div = new_node(tree, ['ShaderNodeMath'])
    add = new_node(tree, ['ShaderNodeMath'])
    ramp = new_node(tree, ['ShaderNodeColorRamp'])

    if coord and sep and div and add and ramp:
        try:
            div.operation = 'DIVIDE'
        except Exception:
            pass
        try:
            div.inputs[1].default_value = 240.0
        except Exception:
            pass
        try:
            add.operation = 'ADD'
        except Exception:
            pass
        try:
            add.inputs[1].default_value = 0.5
        except Exception:
            pass
        try:
            ramp.interpolation = 'LINEAR'
        except Exception:
            pass
        try:
            stops = ramp.color_stops
            stops[0].position = 0.0
            stops[0].color = (0.02, 0.03, 0.09, 1.0)
            stops[1].position = 1.0
            stops[1].color = (0.03, 0.05, 0.13, 1.0)
            if len(stops) < 3:
                try:
                    stops.add(1)
                except Exception:
                    stops.add()
                stops[2].position = 0.5
                stops[2].color = (0.92, 0.42, 0.18, 1.0)
        except Exception:
            pass
        try:
            tree.links.new(coord.outputs[1], sep.inputs[0])
        except Exception:
            try:
                tree.links.new(coord.outputs['World'], sep.inputs['Vector'])
            except Exception:
                pass
        try:
            tree.links.new(sep.outputs[2], div.inputs[0])
        except Exception:
            pass
        try:
            tree.links.new(div.outputs[0], add.inputs[0])
        except Exception:
            pass
        try:
            tree.links.new(add.outputs[0], ramp.inputs[0])
        except Exception:
            pass
        try:
            tree.links.new(ramp.outputs[0], emission.inputs[0])
        except Exception:
            pass
    return mat


def make_beam_material():
    mat = bpy.data.materials.new("Beam")
    mat.use_nodes = True
    tree = mat.node_tree
    emission = new_node(tree, ["ShaderNodeBsdfEmission", "ShaderNodeEmission"])
    transparent = new_node(tree, ['ShaderNodeBsdfTransparent'])
    mix = new_node(tree, ['ShaderNodeMixShader'])
    output = tree.nodes.get("Material Output")
    if emission:
        try:
            emission.inputs[0].default_value = (1.0, 0.72, 0.38, 1.0)
        except Exception:
            pass
        try:
            emission.inputs[1].default_value = 2.2
        except Exception:
            pass
    if mix and transparent and emission and output:
        try:
            mix.inputs[0].default_value = 0.35
        except Exception:
            pass
        try:
            tree.links.new(transparent.outputs[0], mix.inputs[1])
        except Exception:
            pass
        try:
            tree.links.new(emission.outputs[0], mix.inputs[2])
        except Exception:
            pass
        try:
            tree.links.new(mix.outputs[0], output.inputs[0])
        except Exception:
            pass
    return mat


def clear_scene():
    bpy.ops.object.select_all(use_test=False)
    bpy.ops.object.delete(use_global=True)
    for attr in ("meshes", "curves", "surfaces", "materials", "lights", "cameras", "textures"):
        coll = getattr(bpy.data, attr, None)
        if coll:
            for item in list(coll):
                try:
                    coll.remove(item)
                except Exception:
                    pass


def aim_at(obj, target):
    loc = Vector(obj.location)
    direction = Vector(target) - loc
    if direction.length == 0.0:
        return
    direction.normalize()
    q = Vector((0.0, 0.0, -1.0)).rotation_difference(direction)
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = q


def orient_z_to(obj, direction):
    dir_vec = Vector(direction)
    if dir_vec.length == 0.0:
        return
    dir_vec.normalize()
    q = Vector((0.0, 0.0, 1.0)).rotation_difference(dir_vec)
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = q


def remove_end_caps(obj, depth):
    if not obj or obj.type != 'MESH':
        return
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    to_delete = []
    for f in bm.faces:
        zs = [v.co.z for v in f.verts]
        if all(abs(z - depth / 2.0) < 0.01 for z in zs) or all(abs(z + depth / 2.0) < 0.01 for z in zs):
            to_delete.append(f)
    if to_delete:
        bmesh.ops.delete(bm, geom=to_delete, target='FACES')
    bm.to_mesh(obj.data)
    bm.free()


def add_box(name, size, location, material=None, rotation=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = active_object()
    obj.name = name
    obj.scale = (size[0], size[1], size[2])
    obj.rotation_euler = rotation
    if material:
        assign_material(obj, material)
    return obj


def add_cylinder(name, radius, depth, location, material=None, vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = active_object()
    obj.name = name
    if material:
        assign_material(obj, material)
    shade_smooth(obj)
    return obj


def add_cone(name, radius1, radius2, depth, location, material=None, vertices=32, rotation=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius1, radius2=radius2,
                                    depth=depth, location=location)
    obj = active_object()
    obj.name = name
    obj.rotation_euler = rotation
    if material:
        assign_material(obj, material)
    shade_smooth(obj)
    return obj


def add_torus(name, major_radius, minor_radius, location, material=None, major_segments=32, minor_segments=16):
    bpy.ops.mesh.primitive_torus_add(major_radius=major_radius, minor_radius=minor_radius,
                                     major_segments=major_segments, minor_segments=minor_segments,
                                     location=location)
    obj = active_object()
    obj.name = name
    if material:
        assign_material(obj, material)
    shade_smooth(obj)
    return obj


def add_sphere(name, radius, location, material=None, segments=32, ring_count=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=ring_count,
                                        radius=radius, location=location)
    obj = active_object()
    obj.name = name
    if material:
        assign_material(obj, material)
    shade_smooth(obj)
    return obj


def add_plane(name, size, location, material=None):
    bpy.ops.mesh.primitive_plane_add(size=size, location=location)
    obj = active_object()
    obj.name = name
    if material:
        assign_material(obj, material)
    return obj


def tower_radius(h):
    return 2.2 + (1.4 - 2.2) * ((h - 10.6) / 14.0)


def create_cliff(material):
    mesh = bpy.data.meshes.new("CliffMesh")
    bm = bmesh.new()
    rings = [(0.0, 20.0), (2.0, 16.0), (4.5, 13.0), (7.0, 10.5), (9.0, 8.5), (10.0, 7.5)]
    n = 28
    rng = random.Random(1234)
    ring_verts = []
    for idx, (z, radius) in enumerate(rings):
        ring = []
        jitter = 0.04 if idx == len(rings) - 1 else 0.12
        for i in range(n):
            angle = 2.0 * math.pi * i / n
            r = radius * (1.0 + rng.uniform(-jitter, jitter))
            zz = z + (rng.uniform(-0.25, 0.25) if 0 < idx < len(rings) - 1 else 0.0)
            ring.append(bm.verts.new((r * math.cos(angle), r * math.sin(angle), zz)))
        ring_verts.append(ring)
    for r_idx in range(len(ring_verts) - 1):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((ring_verts[r_idx][i], ring_verts[r_idx][j],
                          ring_verts[r_idx + 1][j], ring_verts[r_idx + 1][i]))
    center = bm.verts.new((0.0, 0.0, 10.15))
    top = ring_verts[-1]
    for i in range(n):
        bm.faces.new((center, top[i], top[(i + 1) % n]))
    try:
        bm.normal_update()
    except Exception:
        pass
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Cliff", mesh)
    bpy.context.collection.objects.link(obj)
    shade_smooth(obj)
    assign_material(obj, material)
    add_subsurf(obj, 1)
    return obj


def create_rock(location, radius, seed, material):
    bpy.ops.mesh.primitive_icosphere_add(subdivisions=2, radius=radius, location=location)
    obj = active_object()
    obj.name = "Rock"
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    rng = random.Random(seed)
    for v in bm.verts:
        factor = 1.0 + rng.uniform(-0.25, 0.25)
        v.co.x *= factor
        v.co.y *= factor
        v.co.z *= factor * 0.9
    try:
        bm.normal_update()
    except Exception:
        pass
    bm.to_mesh(obj.data)
    bm.free()
    shade_smooth(obj)
    assign_material(obj, material)
    add_subsurf(obj, 1)
    return obj


def main():
    out_png = os.environ.get("OUT_PNG", "/tmp/lighthouse.png")
    out_blend = os.environ.get("OUT_BLEND", "/tmp/lighthouse.blend")
    if os.path.dirname(out_png):
        os.makedirs(os.path.dirname(out_png), exist_ok=True)
    if os.path.dirname(out_blend):
        os.makedirs(os.path.dirname(out_blend), exist_ok=True)

    random.seed(42)
    clear_scene()
    scene = bpy.context.scene

    world = bpy.data.worlds.new("DuskWorld")
    scene.world = world
    world.use_nodes = True
    wtree = world.node_tree
    bg = wtree.nodes.get("Background")
    if bg:
        set_input(bg, ["Color"], (0.06, 0.04, 0.10, 1.0))
        set_input(bg, ["Strength"], 1.0)

    mats = {}
    mats['white'] = make_principled("TowerWhite", (0.92, 0.90, 0.85), roughness=0.65, noise=True)
    mats['red'] = make_principled("RedPaint", (0.65, 0.12, 0.10), roughness=0.60, noise=True)
    mats['metal'] = make_principled("DarkMetal", (0.08, 0.08, 0.09), roughness=0.35, metallic=0.8)
    mats['glass'] = make_principled("LanternGlass", (1.0, 1.0, 1.0), roughness=0.08,
                                    transmission=1.0, transmission_roughness=0.08)
    mats['bulb'] = make_principled("Bulb", (0.0, 0.0, 0.0), roughness=0.3,
                                   emission_color=(1.0, 0.75, 0.45), emission_strength=12.0)
    mats['window'] = make_principled("WindowWarm", (0.2, 0.15, 0.1), roughness=0.2,
                                     emission_color=(1.0, 0.6, 0.3), emission_strength=3.5)
    mats['roof'] = make_principled("RoofDarkRed", (0.18, 0.06, 0.05), roughness=0.75, noise=True)
    mats['wood'] = make_principled("WoodDoor", (0.25, 0.12, 0.06), roughness=0.85, noise=True)
    mats['rock'] = make_principled("CliffRock", (0.22, 0.20, 0.19), roughness=0.95, noise=True)
    mats['rock_dark'] = make_principled("RockDark", (0.14, 0.13, 0.12), roughness=0.95, noise=True)
    mats['grass'] = make_principled("Grass", (0.12, 0.25, 0.10), roughness=0.95, noise=True)
    mats['sea'] = make_principled("Sea", (0.04, 0.15, 0.22), roughness=0.15, metallic=0.05, noise=True)
    mats['cottage'] = make_principled("CottageWhite", (0.88, 0.85, 0.78), roughness=0.85, noise=True)
    mats['stone'] = make_principled("Stone", (0.35, 0.33, 0.30), roughness=0.9, noise=True)
    mats['foam'] = make_principled("Foam", (0.85, 0.85, 0.85), roughness=0.7,
                                   emission_color=(0.7, 0.7, 0.7), emission_strength=0.2)
    mats['beam'] = make_beam_material()
    mats['sky'] = make_sky_material()

    # Sea
    sea = add_plane("Sea", 200.0, (0.0, 0.0, 0.0), mats['sea'])
    add_subsurf(sea, 2)

    # Cliff and grass top
    create_cliff(mats['rock'])
    add_cylinder("GrassTop", 7.4, 0.25, (0.0, 0.0, 10.1), mats['grass'], vertices=32)
    add_cylinder("BasePlatform", 3.3, 0.6, (0.0, 0.0, 10.3), mats['stone'], vertices=32)
    add_torus("FoamRing", 19.0, 0.5, (0.0, 0.0, 0.25), mats['foam'], major_segments=64, minor_segments=12)

    # Lighthouse tower
    tower = add_cone("Tower", 2.2, 1.4, 14.0, (0.0, 0.0, 17.6), mats['white'], vertices=32)
    for h in (13.0, 16.5, 20.0, 22.5):
        add_torus("TowerBand", tower_radius(h) + 0.05, 0.08, (0.0, 0.0, h), mats['red'], major_segments=48, minor_segments=12)
    add_torus("TowerBaseRing", 2.25, 0.12, (0.0, 0.0, 11.0), mats['red'], major_segments=48, minor_segments=12)

    # Door
    add_box("DoorFrame", (1.2, 0.15, 2.0), (0.0, 2.18, 11.0), mats['stone'])
    add_box("Door", (0.9, 0.12, 1.8), (0.0, 2.25, 11.0), mats['wood'])
    add_sphere("DoorKnob", 0.08, (0.35, 2.35, 11.0), mats['metal'])
    add_box("DoorStep", (1.6, 0.8, 0.3), (0.0, 2.5, 10.75), mats['stone'])

    # Windows
    def add_window(height, angle_deg):
        r = tower_radius(height)
        theta = math.radians(angle_deg)
        frame_loc = ((r + 0.03) * math.cos(theta), (r + 0.03) * math.sin(theta), height)
        glass_loc = ((r + 0.09) * math.cos(theta), (r + 0.09) * math.sin(theta), height)
        rot = (0.0, 0.0, math.radians(angle_deg - 90.0))
        add_box("WindowFrame", (0.7, 0.12, 0.9), frame_loc, mats['metal'], rotation=rot)
        add_box("WindowGlass", (0.5, 0.1, 0.7), glass_loc, mats['window'], rotation=rot)

    for h in (12.8, 15.2, 17.6, 20.0, 22.4):
        add_window(h, 90.0)
    add_window(14.0, 0.0)
    add_window(18.8, 0.0)
    add_window(16.4, 180.0)
    add_window(19.4, 270.0)

    # Gallery and railing
    add_cylinder("GalleryPlatform", 1.95, 0.35, (0.0, 0.0, 24.775), mats['metal'], vertices=32)
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        add_cylinder("RailingPost", 0.05, 1.0,
                     (1.85 * math.cos(ang), 1.85 * math.sin(ang), 25.45), mats['metal'], vertices=12)
    add_torus("RailingTop", 1.85, 0.05, (0.0, 0.0, 25.95), mats['metal'], major_segments=48, minor_segments=12)
    add_torus("RailingMid", 1.85, 0.04, (0.0, 0.0, 25.45), mats['metal'], major_segments=48, minor_segments=12)

    # Lantern room
    add_cylinder("LanternBase", 1.45, 0.35, (0.0, 0.0, 25.12), mats['metal'], vertices=32)
    glass_obj = add_cylinder("LanternGlass", 1.25, 2.0, (0.0, 0.0, 26.3), mats['glass'], vertices=32)
    remove_end_caps(glass_obj, 2.0)
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        add_cylinder("LanternBar", 0.05, 2.0,
                     (1.25 * math.cos(ang), 1.25 * math.sin(ang), 26.3), mats['metal'], vertices=12)
    add_torus("LanternTopRing", 1.35, 0.06, (0.0, 0.0, 27.3), mats['metal'], major_segments=48, minor_segments=12)
    add_torus("LanternBottomRing", 1.35, 0.06, (0.0, 0.0, 25.3), mats['metal'], major_segments=48, minor_segments=12)
    add_cone("LanternRoof", 1.65, 0.15, 1.6, (0.0, 0.0, 28.1), mats['roof'], vertices=24)
    add_sphere("Finial", 0.12, (0.0, 0.0, 28.95), mats['metal'])
    add_sphere("Bulb", 0.45, (0.0, 0.0, 26.3), mats['bulb'])

    # Keeper's cottage
    add_box("CottageWalls", (4.2, 3.0, 2.6), (6.5, 3.0, 11.5), mats['cottage'])
    roof = add_cone("CottageRoof", 3.3, 0.2, 2.0, (6.5, 3.0, 13.6), mats['roof'], vertices=4,
                    rotation=(0.0, 0.0, math.radians(45.0)))
    add_cylinder("Chimney", 0.35, 1.4, (7.6, 3.0, 14.1), mats['stone'], vertices=16)
    add_box("CottageDoor", (0.8, 0.12, 1.4), (6.5, 4.56, 11.2), mats['wood'])
    add_box("CottageWindow1", (0.6, 0.1, 0.6), (5.4, 4.56, 11.8), mats['window'])
    add_box("CottageWindow2", (0.6, 0.1, 0.6), (7.6, 4.56, 11.8), mats['window'])
    add_box("CottageStep", (1.6, 1.0, 0.3), (6.5, 4.9, 10.35), mats['stone'])
    add_box("Path", (2.2, 6.0, 0.15), (3.2, 4.0, 10.28), mats['stone'])

    # Fence with Array modifier
    fence_post = add_cylinder("FencePost", 0.06, 0.9, (-4.5, 6.0, 10.6), mats['wood'], vertices=12)
    add_array_modifier(fence_post, (1.2, 0.0, 0.0), 5)
    add_box("FenceRail", (5.4, 0.08, 0.12), (-2.55, 6.0, 10.85), mats['wood'])

    # Bushes and rocks
    add_sphere("Bush1", 0.55, (-5.0, -3.0, 10.4), mats['grass'])
    add_sphere("Bush2", 0.45, (5.0, -5.0, 10.35), mats['grass'])
    add_sphere("Bush3", 0.5, (-4.0, 5.5, 10.35), mats['grass'])
    create_rock((-6.0, 5.0, 10.3), 0.6, 11, mats['rock_dark'])
    create_rock((5.0, -4.0, 10.3), 0.5, 22, mats['rock_dark'])
    create_rock((-3.0, -6.0, 10.3), 0.7, 33, mats['rock_dark'])
    create_rock((7.5, 1.0, 10.3), 0.45, 44, mats['rock_dark'])
    create_rock((-14.0, 10.0, 0.4), 2.5, 55, mats['rock_dark'])
    create_rock((12.0, -10.0, 0.3), 2.0, 66, mats['rock_dark'])
    create_rock((18.0, 14.0, 0.3), 1.5, 77, mats['rock_dark'])
    create_rock((-45.0, -35.0, 1.0), 6.0, 88, mats['rock_dark'])

    # Sky dome
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=120.0, location=(0.0, 0.0, 20.0))
    sky_obj = active_object()
    sky_obj.name = "SkyDome"
    bm = bmesh.new()
    bm.from_mesh(sky_obj.data)
    bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(sky_obj.data)
    bm.free()
    shade_smooth(sky_obj)
    assign_material(sky_obj, mats['sky'])

    # Light beam
    beam_dir = Vector((-0.85, -0.35, -0.12)).normalized()
    beam_loc = (beam_dir.x * 16.0, beam_dir.y * 16.0, 26.3 + beam_dir.z * 16.0)
    beam_obj = add_cone("Beam", 0.5, 3.2, 32.0, beam_loc, mats['beam'], vertices=24)
    orient_z_to(beam_obj, beam_dir)
    remove_end_caps(beam_obj, 32.0)

    # Lights
    bpy.ops.object.light_add(type='SUN', location=(-35.0, -18.0, 18.0))
    sun = active_object()
    sun.name = "DuskSun"
    aim_at(sun, (0.0, 0.0, 12.0))
    sun.data.energy = 2.2
    sun.data.color = (1.0, 0.45, 0.25)
    try:
        sun.data.angle = math.radians(6.0)
    except Exception:
        pass

    bpy.ops.object.light_add(type='SPOT', location=(0.0, 0.0, 26.3))
    spot = active_object()
    spot.name = "BeamSpot"
    aim_at(spot, (beam_dir.x * 20.0, beam_dir.y * 20.0, 26.3 + beam_dir.z * 20.0))
    spot.data.energy = 4000.0
    spot.data.color = (1.0, 0.75, 0.45)
    try:
        spot.data.angle = math.radians(18.0)
    except Exception:
        pass
    try:
        spot.data.shadow = False
    except Exception:
        pass

    bpy.ops.object.light_add(type='POINT', location=(0.0, 0.0, 26.3))
    lantern_light = active_object()
    lantern_light.name = "LanternLight"
    lantern_light.data.energy = 250.0
    lantern_light.data.color = (1.0, 0.75, 0.45)
    try:
        lantern_light.data.shadow = False
    except Exception:
        pass

    bpy.ops.object.light_add(type='POINT', location=(22.0, 22.0, 24.0))
    fill = active_object()
    fill.name = "FillLight"
    fill.data.energy = 60.0
    fill.data.color = (0.3, 0.4, 0.6)
    try:
        fill.data.shadow = False
    except Exception:
        pass

    # Camera
    bpy.ops.object.camera_add(location=(30.0, 34.0, 17.0))
    cam = active_object()
    cam.name = "Camera"
    aim_at(cam, (0.0, 0.0, 14.0))
    cam.data.lens = 30.0
    cam.data.clip_start = 0.1
    cam.data.clip_end = 500.0
    scene.camera = cam

    # Render settings
    scene.render.engine = 'CYCLES'
    try:
        scene.cycles.device = 'CPU'
    except Exception:
        pass
    try:
        scene.cycles.use_gpu = False
    except Exception:
        pass
    scene.cycles.samples = 64
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    try:
        scene.view_settings.view_transform = 'Filmic'
    except Exception:
        pass

    print("Rendering to:", out_png)
    bpy.ops.render.render(write_still=True)
    print("Saving blend to:", out_blend)
    bpy.ops.wm.save_mainfile(filepath=out_blend)
    print("Done.")


main()
