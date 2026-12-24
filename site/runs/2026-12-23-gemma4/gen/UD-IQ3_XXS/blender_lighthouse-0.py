import bpy
import bmesh
import math
import os
import mathutils

def clear_scene():
    """Clears all objects, meshes, and materials from the scene."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    for mesh in bpy.data.meshes:
        bpy.data.meshes.remove(mesh)
    for mat in bpy.data.materials:
        bpy.data.materials.remove(mat)
    for img in bpy.data.images:
        bpy.data.images.remove(img)

def create_material(name, color, metallic=0.0, roughness=0.5, emission=0.0, transmission=0.0):
    """Creates a procedural Principled BSDF material."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    
    node_pbr = nodes.new(type='ShaderNodeBsdfPrincipled')
    node_pbr.inputs['Base Color'].default_value = color
    node_pbr.inputs['Metallic'].default_value = metallic
    node_pbr.inputs['Roughness'].default_value = roughness
    node_pbr.inputs['Emission Color'].default_value = color
    node_pbr.inputs['Emission Strength'].default_value = emission
    node_pbr.inputs['Transmission Weight'].default_value = transmission
    
    node_output = nodes.new(type='ShaderNodeOutputMaterial')
    mat.node_tree.links.new(node_pbr.outputs['BSDF'], node_output.inputs['Surface'])
    return mat

def add_noise_texture_to_material(mat, scale=10.0, strength=0.2):
    """Adds a procedural noise bump map to a material."""
    if not mat.use_nodes: return
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    
    tex = nodes.new(type='ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = scale
    
    bump = nodes.new(type='ShaderNodeBump')
    bump.inputs['Strength'].default_value = strength
    
    # Find the Principled BSDF node
    pbr = next(n for n in nodes if n.type == 'ShaderNodeBsdfPrincipled')
    
    links.new(tex.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], pbr.inputs['Normal'])

def create_lighthouse():
    # 1. Tower (Tapered Cylinder)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1.0, depth=6.0, location=(0, 0, 3))
    tower = bpy.context.active_object
    tower.name = "Lighthouse_Tower"
    
    # Tapering logic using BMesh
    bm = bmesh.new()
    bm.from_mesh(tower.data)
    for v in bm.verts:
        if v.co.z > 2.9: # Top vertices
            v.co.x *= 0.7
            v.co.y *= 0.7
    bm.to_mesh(tower.data)
    bm.free()
    
    # 2. Gallery/Railing
    bpy.ops.mesh.primitive_torus_add(align='WORLD', location=(0, 0, 6.0), major_radius=1.05, minor_radius=0.05)
    gallery = bpy.context.active_object
    gallery.name = "Gallery_Railing"
    
    # 3. Lantern Room (Glass Cylinder)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.7, depth=1.0, location=(0, 0, 6.5))
    lantern = bpy.context.active_object
    lantern.name = "Lantern_Room"
    
    # 4. Windows & Door (Visual Placeholders)
    # Door
    bpy.ops.mesh.primitive_cube_add(size=0.5, location=(0, -0.9, 0.5))
    door = bpy.context.active_object
    door.scale[2] = 2.0
    door.name = "Door"
    
    # Windows
    for i in range(3):
        z_pos = 1.5 + (i * 1.5)
        bpy.ops.mesh.primitive_plane_add(size=0.3, location=(0, -0.91, z_pos))
        win = bpy.context.active_object
        win.rotation_euler[0] = math.radians(90)
        win.name = f"Window_{i}"

    # Materials
    stone_mat = create_material("Stone", (0.2, 0.2, 0.2, 1.0), roughness=0.8)
    add_noise_texture_to_material(stone_mat, scale=5, strength=0.4)
    tower.data.materials.append(stone_mat)
    
    glass_mat = create_material("Glass", (0.8, 0.9, 1.0, 1.0), roughness=0.05, transmission=1.0)
    lantern.data.materials.append(glass_mat)
    
    door_mat = create_material("Wood", (0.1, 0.05, 0.0, 1.0), roughness=0.7)
    door.data.materials.append(door_mat)
    
    win_mat = create_material("Void", (0, 0, 0, 1.0), roughness=0.0)
    for i in range(3):
        getattr(bpy.data.objects, f"Window_{i}").data.materials.append(win_mat)
    
    # Lantern Light
    bpy.ops.light.primitive_spot_add(location=(0, 0, 6.6), rotation=(0, 0, 0))
    spot = bpy.context.active_object
    spot.name = "Lighthouse_Beam"
    spot.data.energy = 1000
    spot.data.spot_size = math.radians(45)
    spot.data.shadow_soft_type = 'SMOOTH'
    
    emissive_mat = create_material("Lantern_Glow", (1.0, 0.8, 0.5, 1.0), emission=10.0)
    lantern.data.materials.append(emissive_mat)

def create_cottage():
    # Main Body
    bpy.ops.mesh.primitive_cube_add(size=2, location=(-5, -5, 1))
    cottage = bpy.context.active_object
    cottage.name = "Cottage"
    
    # Roof
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.5, depth=1.5, location=(-5, -5, 2.75))
    roof = bpy.context.active_object
    roof.rotation_euler[0] = math.radians(45) # Adjusting for 4-sided cone orientation
    roof.rotation_euler[2] = math.radians(45)
    
    # Materials
    wall_mat = create_material("CottageWall", (0.5, 0.4, 0.3, 1.0), roughness=0.9)
    cottage.data.materials.append(wall_mat)
    
    roof_mat = create_material("RoofMat", (0.2, 0.05, 0.05, 1.0), roughness=0.6)
    roof.data.materials.append(roof_mat)

def create_environment():
    # 1. The Cliff
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    cliff = bpy.context.active_object
    cliff.name = "Cliff"
    cliff.scale[0] = 5
    cliff.scale[1] = 5
    
    # Subdivide for detail
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.subdivide(number_cuts=50)
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # Displacement for rocky look
    tex = bpy.data.textures.new("CliffNoise", type='CLOUDS')
    tex.noise_scale = 2.0
    
    mod = cliff.modifiers.new(name="Displace", type='DISPLACE')
    mod.texture = tex
    mod.strength = 3.0
    
    # Force height on one side to make it a cliff
    # We'll use a vertex group or just a gradient
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(cliff.data)
    for v in bm.verts:
        # If y is positive, pull it up (making it a cliff edge)
        if v.co.y > 0:
            v.co.z += (v.co.y * 2.0)
    bmesh.update_edit_mesh(cliff.data)
    bpy.ops.object.mode_set(mode='OBJECT')
    
    cliff_mat = create_material("CliffMat", (0.1, 0.08, 0.07, 1.0), roughness=0.9)
    add_noise_texture_to_material(cliff_mat, scale=10, strength=0.5)
    cliff.data.materials.append(cliff_mat)

    # 2. The Sea
    bpy.ops.mesh.primitive_plane_add(size=100, location=(0, 20, -0.5))
    sea = bpy.context.active_object
    sea.name = "Sea"
    sea_mat = create_material("SeaMat", (0.01, 0.05, 0.1, 1.0), metallic=0.2, roughness=0.1)
    sea.data.materials.append(sea_mat)

def setup_lighting_and_camera():
    # World (Dusk Sky)
    world = bpy.context.scene.world
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get('Background')
    bg_node.inputs[0].default_value = (0.02, 0.01, 0.05, 1.0) # Deep purple/navy
    
    # Sun (Setting sun)
    bpy.ops.light.primitive_sun_add(location=(10, 10, 5), rotation=(0.5, 0, 0.5))
    sun = bpy.context.active_object
    sun.data.energy = 0.5
    sun.data.color = (1.0, 0.4, 0.2) # Orange tint

    # Camera
    bpy.ops.object.camera_add(location=(25, -25, 15), rotation=(math.radians(70), 0, math.radians(45)))
    cam = bpy.context.active_object
    bpy.context.scene.camera = cam

def render_scene():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 64
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    
    # Paths
    out_png = os.environ.get('OUT_PNG', '/tmp/lighthouse.png')
    out_blend = os.environ.get('OUT_BLEND', '/tmp/lighthouse.blend')
    
    scene.render.filepath = out_png
    
    print(f"Starting render to {out_png}...")
    bpy.ops.render.render(write_still=True)
    
    print(f"Saving blend file to {out_blend}...")
    bpy.ops.wm.save_as(filepath=out_blend)

def main():
    clear_scene()
    create_environment()
    create_lighthouse()
    create_cottage()
    setup_lighting_and_camera()
    render_scene()

if __name__ == "__main__":
    main()
