import bpy
import bmesh
import math
import os
import random
import mathutils


# ---------- helpers ----------

def set_input(node, name, value):
    try:
        node.inputs[name].default_value = value
        return True
    except Exception:
        return False


def link_nodes(tree, from_node, out_name, to_node, in_name):
    try:
        tree.links.new(from_node.outputs[out_name], to_node.inputs[in_name])
    except Exception:
        pass


def new_material(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    return mat


def get_bsdf(mat):
    try:
        return mat.node_tree.nodes.get("Principled BSDF")
    except Exception:
        return None


def make_paint_material(name, color, roughness=0.6, metallic=0.0):
    mat = new_material(name)
    bsdf = get_bsdf(mat)
    if bsdf:
        set_input(bsdf, "Base Color", (color[0], color[1], color[2], 1.0))
        set_input(bsdf, "Roughness", roughness)
        set_input(bsdf, "Metallic", metallic)
    return mat


def make_textured_material(name, dark_color, light_color, noise_scale=2.0,
                           roughness=0.9, bump_strength=0.5):
    mat = new_material(name)
    tree = mat.node_tree
    bsdf = get_bsdf(mat)
    noise = tree.nodes.new("ShaderNodeTexNoise")
    set_input(noise, "Scale", noise_scale)
    set_input(noise, "Detail", 4.0)
    set_input(noise, "Roughness", 0.85)

    ramp = tree.nodes.new("ShaderNodeColorRamp")
    try:
        if len(ramp.color_stops) >= 2:
            ramp.color_stops[0].position = 0.0
            ramp.color_stops[0].color = (dark_color[0], dark_color[1], dark_color[2], 1.0)
            ramp.color_stops[1].position = 1.0
            ramp.color_stops[1].color = (light_color[0], light_color[1], light_color[2], 1.0)
    except Exception:
        pass

    bump = tree.nodes.new("ShaderNodeBump")
    set_input(bump, "Strength", bump_strength)
    set_input(bump, "Distance", 0.4)

    if bsdf:
        set_input(bsdf, "Roughness", roughness)
        set_input(bsdf, "Metallic", 0.0)
        link_nodes(tree, noise, "Color", ramp, "Color")
        link_nodes(tree, ramp, "Color", bsdf, "Base Color")
        link_nodes(tree, noise, "Color", bump, "Height")
        link_nodes(tree, bump, "Normal", bsdf, "Normal")
    return mat


def make_emissive_material(name, color, strength):
    mat = new_material(name)
    bsdf = get_bsdf(mat)
    if bsdf:
        set_input(bsdf, "Base Color", (0.0, 0.0, 0.0, 1.0))
        set_input(bsdf, "Emission Color", (color[0], color[1], color[2], 1.0))
        set_input(bsdf, "Emission", (color[0], color[1], color[2], 1.0))
        set_input(bsdf, "Emission Strength", strength)
        set_input(bsdf, "Roughness", 1.0)
    return mat


def make_glass_material():
    mat = new_material("LanternGlassMat")
    bsdf = get_bsdf(mat)
    if bsdf:
        set_input(bsdf, "Base Color", (0.75, 0.88, 0.95, 1.0))
        set_input(bsdf, "Roughness", 0.08)
        set_input(bsdf, "Metallic", 0.0)
        set_input(bsdf, "Transmission Weight", 1.0)
        set_input(bsdf, "Transmission", 1.0)
        set_input(bsdf, "IOR", 1.5)
        set_input(bsdf, "Alpha", 1.0)
    return mat


def make_beam_material():
    mat = new_material("LightBeamMat")
    tree = mat.node_tree
    mix = tree.nodes.new("ShaderNodeMixShader")
    try:
        mix.inputs["Factor"].default_value = 0.85
    except Exception:
        pass
    transparent = tree.nodes.new("ShaderNodeBsdfTransparent")
    set_input(transparent, "Color", (1.0, 1.0, 1.0, 1.0))
    emission = tree.nodes.new("ShaderNodeEmission")
    set_input(emission, "Color", (1.0, 0.75, 0.35, 1.0))
    set_input(emission, "Strength", 2.5)
    output = tree.nodes.get("Material Output")
    try:
        tree.links.new(transparent.outputs[0], mix.inputs[1])
        tree.links.new(emission.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], output.inputs[0])
    except Exception:
        pass
    return mat


def clear_scene():
    for obj in list(bpy.data.objects):
        try:
            bpy.data.objects.remove(obj)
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
    for tex in list(bpy.data.textures):
        try:
            bpy.data.textures.remove(tex)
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
    try:
        bpy.context.scene.camera = None
    except Exception:
        pass


def assign_material(obj, mat):
    if obj is None or mat is None:
        return
    try:
        if obj.type == 'MESH' and obj.data:
            if len(obj.data.materials) == 0:
                obj.data.materials.append(mat)
            else:
                obj.data.materials[0] = mat
    except Exception:
        pass


def shade_smooth(obj):
    try:
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.shade_smooth()
    except Exception:
        pass


def add_cube(name, location, dimensions, mat=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.active_object
    if obj:
        obj.name = name
        obj.dimensions = dimensions
        assign_material(obj, mat)
    return obj


def add_cylinder(name, location, radius, depth, vertices=32, mat=None):
    bpy.ops.mesh.primitive_cylinder_add(
        radius=radius, depth=depth, vertices=vertices, location=location)
    obj = bpy.context.active_object
    if obj:
        obj.name = name
        assign_material(obj, mat)
        shade_smooth(obj)
    return obj


def add_cone(name, location, radius1, radius2, depth, vertices=32, mat=None):
    bpy.ops.mesh.primitive_cone_add(
        radius1=radius1, radius2=radius2, depth=depth,
        vertices=vertices, location=location)
    obj = bpy.context.active_object
    if obj:
        obj.name = name
        assign_material(obj, mat)
        shade_smooth(obj)
    return obj


def add_sphere(name, location, radius, mat=None):
    bpy.ops.mesh.primitive_sphere_add(radius=radius, location=location)
    obj = bpy.context.active_object
    if obj:
        obj.name = name
        assign_material(obj, mat)
        shade_smooth(obj)
    return obj


def add_torus(name, location, major_radius, minor_radius, mat=None):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_radius, minor_radius=minor_radius,
        major_segments=48, minor_segments=12, location=location)
    obj = bpy.context.active_object
    if obj:
        obj.name = name
        assign_material(obj, mat)
        shade_smooth(obj)
    return obj


def look_at(obj, target):
    try:
        direction = mathutils.Vector(target) - mathutils.Vector(obj.location)
        if direction.length > 1e-6:
            obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    except Exception:
        pass


def align_plus_z(obj, start, end):
    try:
        direction = mathutils.Vector(end) - mathutils.Vector(start)
        if direction.length > 1e-6:
            obj.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()
    except Exception:
        pass


def disable_shadow(light_obj):
    try:
        data = light_obj.data
        for attr in ("shadow", "use_shadow"):
            try:
                setattr(data, attr, False)
            except Exception:
                pass
    except Exception:
        pass


def make_rock(name, location, size, mat):
    bpy.ops.mesh.primitive_ico_sphere_add(
        radius=1.0, subdivisions=2, location=location)
    obj = bpy.context.active_object
    if not obj:
        return None
    obj.name = name
    bm = bmesh.from_mesh(obj.data)
    for v in bm.verts:
        v.co.x += random.uniform(-0.18, 0.18)
        v.co.y += random.uniform(-0.18, 0.18)
        v.co.z += random.uniform(-0.15, 0.15)
    bm.to_mesh(obj.data)
    bm.free()
    obj.dimensions = size
    shade_smooth(obj)
    assign_material(obj, mat)
    try:
        mod = obj.modifiers.new(name="RockSmooth", type='SUBSURF')
        mod.levels = 1
        mod.render_levels = 1
    except Exception:
        pass
    return obj


def make_bush(name, location, size, mat):
    bpy.ops.mesh.primitive_ico_sphere_add(
        radius=1.0, subdivisions=2, location=location)
    obj = bpy.context.active_object
    if not obj:
        return None
    obj.name = name
    bm = bmesh.from_mesh(obj.data)
    for v in bm.verts:
        v.co.x += random.uniform(-0.12, 0.12)
        v.co.y += random.uniform(-0.12, 0.12)
        v.co.z += random.uniform(-0.10, 0.10)
    bm.to_mesh(obj.data)
    bm.free()
    obj.dimensions = size
    shade_smooth(obj)
    assign_material(obj, mat)
    try:
        mod = obj.modifiers.new(name="BushSmooth", type='SUBSURF')
        mod.levels = 1
        mod.render_levels = 1
    except Exception:
        pass
    return obj


def make_dusk_world():
    try:
        world = bpy.data.worlds.get("World")
        if world is None:
            world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
        world.use_nodes = True
        tree = world.node_tree
        bg = tree.nodes.get("Background")
        if bg is None:
            return
        try:
            sky = tree.nodes.new("ShaderNodeTexSky")
            set_input(sky, "Sun Elevation", 0.12)
            set_input(sky, "Sun Size", 0.5)
            tree.links.new(sky.outputs["Color"], bg.inputs["Color"])
            set_input(bg, "Strength", 1.2)
            return
        except Exception:
            pass
        set_input(bg, "Color", (0.25, 0.16, 0.30, 1.0))
        set_input(bg, "Strength", 1.0)
    except Exception:
        pass


# ---------- main ----------

def main():
    random.seed(42)
    clear_scene()
    print("Scene cleared")

    # Procedural materials
    white_mat = make_paint_material("WhitePaint", (0.92, 0.90, 0.88), 0.55, 0.0)
    red_mat = make_paint_material("RedPaint", (0.62, 0.07, 0.07), 0.55, 0.0)
    iron_mat = make_paint_material("IronDark", (0.07, 0.07, 0.08), 0.45, 0.85)
    wood_mat = make_paint_material("WoodDark", (0.28, 0.16, 0.09), 0.8, 0.0)
    roof_mat = make_paint_material("RoofDark", (0.15, 0.10, 0.10), 0.7, 0.2)
    window_dark_mat = make_paint_material("WindowDark", (0.04, 0.06, 0.09), 0.15, 0.2)
    rock_mat = make_textured_material(
        "Rock", (0.16, 0.14, 0.12), (0.48, 0.42, 0.35), 2.5, 0.95, 0.7)
    brick_mat = make_textured_material(
        "Brick", (0.32, 0.16, 0.10), (0.55, 0.30, 0.20), 3.0, 0.9, 0.4)
    stone_mat = make_textured_material(
        "Stone", (0.32, 0.32, 0.33), (0.55, 0.55, 0.55), 2.0, 0.9, 0.4)
    bush_mat = make_textured_material(
        "BushGreen", (0.10, 0.22, 0.08), (0.22, 0.42, 0.15), 1.5, 1.0, 0.3)
    sea_mat = make_textured_material(
        "Sea", (0.03, 0.15, 0.20), (0.12, 0.35, 0.42), 1.2, 0.28, 0.35)
    glass_mat = make_glass_material()
    lamp_mat = make_emissive_material("LampCoreMat", (1.0, 0.75, 0.35), 12.0)
    lit_mat = make_emissive_material("LitWindowMat", (1.0, 0.65, 0.35), 3.0)
    beam_mat = make_beam_material()

    make_dusk_world()

    # Cliff: subdivided cube, bmesh-displaced sides, flat top
    bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0, -6, 4))
    cliff = bpy.context.active_object
    cliff.name = "Cliff"
    cliff.dimensions = (36, 26, 9)
    bpy.context.view_layer.objects.active = cliff
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(use=True)
    bpy.ops.mesh.subdivide(number_of_cuts=4)
    bpy.ops.object.mode_set(mode='OBJECT')

    bm = bmesh.from_mesh(cliff.data)
    for v in bm.verts:
        if v.co.z < 4.0:  # keep plateau top intact
            nz = math.sin(v.co.x * 0.35 + v.co.y * 0.45) * math.cos(v.co.z * 0.55)
            v.co.x += nz * 1.3
            v.co.y += math.sin(v.co.x * 0.28 + v.co.z * 0.4) * 1.1
            v.co.z += math.sin(v.co.x * 0.22 + v.co.y * 0.18) * 0.35
    bm.to_mesh(cliff.data)
    bm.free()
    shade_smooth(cliff)
    assign_material(cliff, rock_mat)
    try:
        bevel = cliff.modifiers.new(name="CliffBevel", type='BEVEL')
        bevel.width = 0.15
        bevel.segments = 2
    except Exception:
        pass

    # Sea: subdivided plane, bmesh waves + Displace modifier
    bpy.ops.mesh.primitive_plane_add(size=240, location=(0, 60, 0))
    sea = bpy.context.active_object
    sea.name = "Sea"
    bpy.context.view_layer.objects.active = sea
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(use=True)
    bpy.ops.mesh.subdivide(number_of_cuts=24)
    bpy.ops.object.mode_set(mode='OBJECT')

    bm = bmesh.from_mesh(sea.data)
    for v in bm.verts:
        v.co.z = (0.22 * math.sin(v.co.x * 0.12 + v.co.y * 0.09)
                  + 0.15 * math.sin(v.co.x * 0.35) * math.cos(v.co.y * 0.22)
                  + 0.08 * math.sin((v.co.x + v.co.y) * 0.5))
    bm.to_mesh(sea.data)
    bm.free()
    shade_smooth(sea)
    assign_material(sea, sea_mat)
    try:
        tex = bpy.data.textures.new(name="SeaNoiseTex", type='CLOUDS')
        try:
            tex.noise_scale = 3.0
        except Exception:
            pass
        mod = sea.modifiers.new(name="SeaWaves", type='DISPLACE')
        mod.texture = tex
        mod.strength = 0.18
        try:
            mod.texture_coordinate = 'UV'
        except Exception:
            try:
                mod.texture_coordinate = 'OBJECT'
            except Exception:
                pass
    except Exception:
        pass

    # Lighthouse tapered tower in bands
    add_cylinder("TowerPlinth", (0, 0, 9.1), 3.2, 1.2, 32, stone_mat)
    bands = [
        (9.7, 4.0, 2.3, 2.15, white_mat),
        (13.7, 4.0, 2.15, 2.0, red_mat),
        (17.7, 4.0, 2.0, 1.85, white_mat),
        (21.7, 3.0, 1.85, 1.7, red_mat),
    ]
    for i, (z_bottom, height, r_bottom, r_top, mat) in enumerate(bands):
        add_cone(f"TowerBand_{i}", (0, 0, z_bottom + height / 2.0),
                 r_bottom, r_top, height, 32, mat)

    # Gallery + railing
    add_cylinder("Gallery", (0, 0, 24.9), 2.5, 0.4, 32, iron_mat)
    add_torus("RailingTop", (0, 0, 25.95), 2.35, 0.06, iron_mat)
    add_torus("RailingLower", (0, 0, 25.35), 2.35, 0.04, iron_mat)
    for i in range(16):
        ang = i * 2.0 * math.pi / 16.0
        add_cylinder(f"Post_{i}", (2.35 * math.sin(ang), 2.35 * math.cos(ang), 25.55),
                     0.05, 0.9, 8, iron_mat)

    # Lantern room
    add_cylinder("LanternBase", (0, 0, 25.3), 1.55, 0.35, 24, iron_mat)
    add_cylinder("LanternGlass", (0, 0, 26.65), 1.35, 2.0, 16, glass_mat)
    add_sphere("LampCore", (0, 0, 26.65), 0.65, lamp_mat)
    for i in range(8):
        ang = i * 2.0 * math.pi / 8.0
        add_cylinder(f"LanternBar_{i}",
                     (1.35 * math.sin(ang), 1.35 * math.cos(ang), 26.65),
                     0.04, 2.0, 8, iron_mat)
    add_cone("LanternRoof", (0, 0, 28.3), 1.8, 0.12, 1.3, 24, roof_mat)
    add_cylinder("FinialRod", (0, 0, 28.95), 0.05, 0.7, 8, iron_mat)
    add_sphere("FinialBall", (0, 0, 29.4), 0.18, iron_mat)

    # Door
    door = add_cube("TowerDoor", (0, 2.38, 10.7), (1.0, 0.18, 1.9), wood_mat)
    if door:
        try:
            bev = door.modifiers.new(name="DoorBevel", type='BEVEL')
            bev.width = 0.04
            bev.segments = 2
        except Exception:
            pass
    add_cube("DoorFrame", (0, 2.28, 10.7), (1.3, 0.12, 2.2), white_mat)
    add_cube("DoorStep", (0, 2.7, 8.65), (1.4, 0.8, 0.3), stone_mat)
    add_sphere("DoorHandle", (0.35, 2.5, 10.7), 0.07, iron_mat)

    # Tower windows
    window_defs = [
        (11.5, math.radians(0)),
        (14.5, math.radians(55)),
        (17.5, math.radians(125)),
        (20.5, math.radians(205)),
        (23.0, math.radians(315)),
    ]
    for idx, (z, angle) in enumerate(window_defs):
        r = 2.3 - (z - 9.7) * 0.045
        sx, cy = math.sin(angle), math.cos(angle)
        x, y = r * sx, r * cy
        frame = add_cube(f"WindowFrame_{idx}", (x, y, z), (0.85, 0.08, 1.15), white_mat)
        if frame:
            frame.rotation_euler.z = angle
        glass = add_cube(f"WindowGlass_{idx}", (x + 0.08 * sx, y + 0.08 * cy, z),
                         (0.65, 0.10, 0.95), lit_mat)
        if glass:
            glass.rotation_euler.z = angle
        vbar = add_cube(f"WindowVBar_{idx}", (x + 0.13 * sx, y + 0.13 * cy, z),
                        (0.07, 0.06, 0.95), white_mat)
        if vbar:
            vbar.rotation_euler.z = angle
        hbar = add_cube(f"WindowHBar_{idx}", (x + 0.13 * sx, y + 0.13 * cy, z),
                        (0.65, 0.06, 0.07), white_mat)
        if hbar:
            hbar.rotation_euler.z = angle

    # Keeper's cottage
    add_cube("CottageWalls", (-7.5, -4, 9.8), (6, 4.5, 2.6), white_mat)
    bpy.ops.mesh.primitive_cone_add(
        radius1=4.6, radius2=0.1, depth=2.4, vertices=4, location=(-7.5, -4, 12.5))
    roof = bpy.context.active_object
    if roof:
        roof.name = "CottageRoof"
        roof.rotation_euler = (0, 0, math.radians(45))
        roof.scale = (1.4, 1.05, 1.0)
        bpy.context.view_layer.objects.active = roof
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        assign_material(roof, roof_mat)
        shade_smooth(roof)
    add_cylinder("Chimney", (-8.8, -5.2, 12.9), 0.35, 1.4, 12, brick_mat)
    add_cube("CottageDoor", (-7.5, -1.68, 9.35), (0.9, 0.15, 1.6), wood_mat)
    add_cube("CottageFrame1", (-9.2, -1.68, 10.2), (0.9, 0.08, 1.05), white_mat)
    add_cube("CottageWindow1", (-9.2, -1.62, 10.2), (0.7, 0.12, 0.85), lit_mat)
    add_cube("CottageFrame2", (-5.8, -1.68, 10.2), (0.9, 0.08, 1.05), white_mat)
    add_cube("CottageWindow2", (-5.8, -1.62, 10.2), (0.7, 0.12, 0.85), lit_mat)
    add_cube("CottageSideWindow", (-10.55, -4, 10.2), (0.12, 0.7, 0.85), lit_mat)
    add_cube("Path", (-3.8, -1.5, 8.58), (2.2, 7.0, 0.16), stone_mat)

    # Rocks and bushes (bmesh-displaced)
    make_rock("Rock1", (5, 5, 8.0), (2.0, 1.5, 1.2), rock_mat)
    make_rock("Rock2", (-12, 3, 8.0), (1.8, 1.4, 1.1), rock_mat)
    make_rock("Rock3", (10, -8, 8.0), (1.6, 1.3, 1.0), rock_mat)
    make_rock("Rock4", (-14, -10, 8.2), (1.9, 1.5, 1.2), rock_mat)
    make_rock("Rock5", (16, 2, 7.8), (2.2, 1.6, 1.3), rock_mat)
    make_rock("Rock6", (-5, 5, 8.0), (1.4, 1.1, 0.9), rock_mat)
    make_rock("ShoreRock1", (8, 9, 0.3), (2.0, 1.6, 1.2), rock_mat)
    make_rock("ShoreRock2", (-6, 9, 0.3), (1.8, 1.4, 1.1), rock_mat)
    make_rock("ShoreRock3", (12, 11, 0.2), (2.4, 1.8, 1.3), rock_mat)
    make_rock("ShoreRock4", (-12, 10, 0.3), (2.0, 1.6, 1.2), rock_mat)

    make_bush("Bush1", (-13, -12, 8.6), (1.4, 1.0, 0.9), bush_mat)
    make_bush("Bush2", (-11, 2, 8.6), (1.2, 0.9, 0.8), bush_mat)
    make_bush("Bush3", (9, -11, 8.6), (1.5, 1.1, 0.9), bush_mat)
    make_bush("Bush4", (13, -5, 8.6), (1.3, 1.0, 0.8), bush_mat)
    make_bush("Bush5", (-3, -11, 8.6), (1.2, 0.9, 0.8), bush_mat)
    make_bush("Bush6", (12, 4, 8.6), (1.1, 0.85, 0.75), bush_mat)
    make_bush("Bush7", (-15, -6, 8.6), (1.4, 1.0, 0.9), bush_mat)
    make_bush("Bush8", (6, -10, 8.6), (1.2, 0.9, 0.8), bush_mat)

    # Lights for dusk
    bpy.ops.object.light_add(type='SUN', location=(20, -10, 15))
    sun = bpy.context.active_object
    sun.name = "DuskSun"
    try:
        sun.data.energy = 2.2
        sun.data.color = (1.0, 0.55, 0.35)
    except Exception:
        pass
    sun.rotation_euler = (math.radians(82), math.radians(5), math.radians(-35))

    bpy.ops.object.light_add(type='SUN', location=(-20, 10, 12))
    fill = bpy.context.active_object
    fill.name = "FillLight"
    try:
        fill.data.energy = 0.35
        fill.data.color = (0.35, 0.45, 0.8)
    except Exception:
        pass
    fill.rotation_euler = (math.radians(60), 0, math.radians(120))

    bpy.ops.object.light_add(type='POINT', location=(0, 0, 26.65))
    point = bpy.context.active_object
    point.name = "LanternPoint"
    try:
        point.data.energy = 300.0
        point.data.color = (1.0, 0.8, 0.5)
    except Exception:
        pass
    disable_shadow(point)

    bpy.ops.object.light_add(type='SPOT', location=(0, 0, 26.6))
    spot = bpy.context.active_object
    spot.name = "LanternSpot"
    try:
        spot.data.energy = 6000.0
        spot.data.color = (1.0, 0.85, 0.55)
        spot.data.angle = math.radians(18)
    except Exception:
        pass
    look_at(spot, (0, 38, 14))
    disable_shadow(spot)

    # Visible volumetric-style beam (translucent emissive cone)
    start = (0, 0, 26.6)
    end = (0, 38, 14)
    mid = ((start[0] + end[0]) / 2.0, (start[1] + end[1]) / 2.0,
           (start[2] + end[2]) / 2.0)
    bpy.ops.mesh.primitive_cone_add(
        radius1=0.45, radius2=7.0, depth=38.0, vertices=32, location=mid)
    beam = bpy.context.active_object
    beam.name = "LightBeam"
    align_plus_z(beam, start, end)
    assign_material(beam, beam_mat)
    shade_smooth(beam)

    # Camera framing the whole scene
    bpy.ops.object.camera_add(location=(14, 30, 8))
    cam = bpy.context.active_object
    cam.name = "Camera"
    try:
        cam.data.lens = 38
        cam.data.clip_start = 0.1
        cam.data.clip_end = 200
    except Exception:
        pass
    look_at(cam, (0, 0, 16))
    bpy.context.scene.camera = cam

    # Render settings: Cycles CPU, 64 samples, 1280x800
    out_png = os.environ.get("OUT_PNG", "/tmp/lighthouse_dusk.png")
    out_blend = os.environ.get("OUT_BLEND", "/tmp/lighthouse_dusk.blend")
    if os.path.dirname(out_png):
        os.makedirs(os.path.dirname(out_png), exist_ok=True)
    if os.path.dirname(out_blend):
        os.makedirs(os.path.dirname(out_blend), exist_ok=True)

    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    try:
        scene.cycles.device = 'CPU'
    except Exception:
        pass
    scene.cycles.samples = 64
    try:
        scene.cycles.use_denoising = False
    except Exception:
        pass
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    try:
        scene.render.image_settings.file_format = 'PNG'
    except Exception:
        try:
            scene.render.file_format = 'PNG'
        except Exception:
            pass
    scene.render.filepath = out_png

    print("Rendering to:", out_png)
    bpy.ops.render.render(write_still=True)
    print("Saving scene to:", out_blend)
    bpy.ops.wm.save_mainfile(filepath=out_blend)
    print("Done")


main()
