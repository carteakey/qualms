import bpy
import bmesh
import math
import random
import os
import mathutils

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

def create_material_stone(name):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    
    # Base setup
    node_output = nodes.new(type='ShaderNodeOutputMaterial')
    node_principled = nodes.new(type='ShaderNodeBsdfPrincipled')
    node_noise = nodes.new(type='ShaderNodeTexNoise')
    node_ramp = nodes.new(type='ShaderNodeColorRamp')
    
    node_noise.inputs['Scale'].default_value = 15.0
    node_ramp.color_ramp.elements[0].color = (0.1, 0.1, 0.1, 1.0)
    node_ramp.color_ramp.elements[1].color = (0.4, 0.35, 0.3, 1.0)
    
    node_principled.inputs['Base Color'].default_value = (0.5, 0.5, 0.5, 1.0)
    
    node_ramp.outputs['Color'].connect_to(node_principled.inputs['Base Color'])
    node_noise.outputs['Fac'].connect_to(node_ramp.inputs['Fac'])
    node_principled.outputs['BSDF'].connect_to(node_output.inputs['Surface'])
    
    return mat

def create_material_glass(name):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    node_output = nodes.new(type='ShaderNodeOutputMaterial')
    node_principled = nodes.new(type='ShaderNodeBsdfPrincipled')
    node_principled.inputs['Transmission'].default_value = 1.0
    node_principled.inputs['Roughness'].default_value = 0.05
    node_principled.inputs['IOR'].default_value = 1.45
    node_principled.outputs['BSDF'].connect_to(node_output.inputs['Surface'])
    return mat

def create_material_sea(name):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    node_output = nodes.new(type='ShaderNodeOutputMaterial')
    node_principled = nodes.new(type='ShaderNodeBsdfPrincipled')
    node_noise = nodes.new(type='ShaderNodeTexNoise')
    node_bump = nodes.new(type='ShaderNodeBump')
    
    node_principled.inputs['Base Color'].default_value = (0.01, 0.05, 0.1, 1.0)
    node_noise.inputs['Scale'].default_value = 5.0
    node_bump.inputs['Strength'].default_value = 0.2
    
    node_noise.outputs['Fac'].connect_to(node_bump.inputs['Height'])
    node_bump.outputs['Normal'].connect_to(node_principled.inputs['Normal'])
    node_principled.outputs['BSDF'].connect_to(node_output.inputs['Surface'])
    return mat

def create_material_emission(name, color, strength):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    node_output = nodes.new(type='ShaderNodeOutputMaterial')
    node_emission = nodes.new(type='ShaderNodeEmission')
    node_emission.inputs['Color'].default_value = color
    node_emission.inputs['Strength'].default_value = strength
    node_emission.outputs['Emission'].connect_to(node_output.inputs['Surface'])
    return mat

def create_lighthouse():
    # Main Tapered Tower
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius1=2, radius2=1.2, depth=15, location=(0, 0, 7.5))
    lighthouse = bpy.context.active_object
    lighthouse.name = "Lighthouse_Tower"
    lighthouse.data.materials.append(create_material_stone("StoneMat"))

    # Gallery/Platform
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius1=2.5, radius2=2.5, depth=0.5, location=(0, 0, 14.5))
    gallery = bpy.context.active_object
    gallery.name = "Lighthouse_Gallery"
    gallery.data.materials.append(create_material_stone("StoneMat_Dark"))

    # Railing (Simplified as small cylinders)
    for i in range(24):
        angle = (i / 24) * math.pi * 2
        x = math.cos(angle) * 2.4
        y = math.sin(angle) * 2.4
        bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=1, location=(x, y, 15))
        rail = bpy.context.active_object
        rail.data.materials.append(create_material_stone("StoneMat"))

    # Lantern Room
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius1=1.1, radius2=1.1, depth=1.5, location=(0, 0, 15.5))
    lantern = bpy.context.active_object
    lantern.name = "Lantern_Room"
    lantern.data.materials.append(create_material_glass("GlassMat"))

    # The Light Source (Cone for beam effect)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.1, radius2=4, depth=12, location=(0, 0, 16.5))
    beam = bpy.context.active_object
    beam.name = "Light_Beam"
    beam.rotation_euler[0] = math.radians(-85)
    beam.data.materials.append(create_material_emission("BeamMat", (1, 0.9, 0.5, 1.0), 5.0))

    # Actual Light
    bpy.ops.object.light_add(type='SPOT', location=(0, 0, 15.5))
    spot = bpy.context.active_object
    spot.name = "Lighthouse_Spot"
    spot.rotation_euler[0] = math.radians(-85)
    spot.data.light_use_shadow = True
    spot.spot_size = math.radians(45)
    spot.energy = 5000.0
    
    return (0, 0, 15.5)

def create_cottage():
    # Base
    bpy.ops.mesh.primitive_cube_add(size=4, location=(8, 0, 1.5))
    cottage = bpy.context.active_object
    cottage.name = "Cottage"
    cottage.scale = (1, 1.2, 0.8)
    cottage.data.materials.append(create_material_stone("StoneMat"))

    # Roof
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=3.5, depth=2, location=(8, 0, 4.5))
    roof = bpy.context.active_object
    roof.name = "Cottage_Roof"
    roof.rotation_euler[1] = math.radians(45) # Make it a ridge roof
    roof.scale = (1, 1.5, 1)
    roof.data.materials.append(create_material_stone("StoneMat"))

def create_environment():
    # Cliff
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    cliff = bpy.context.active_object
    cliff.name = "Cliff"
    cliff.scale = (2, 2, 1)
    
    # Subdivide and deform cliff
    bpy.ops.object.modifier_add(type='SUBSURF')
    cliff.modifiers["Subdivision"].levels = 4
    cliff.modifiers["Subdivision"].render_levels = 4
    
    # Manual vertex manipulation for "rocky" look
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(cliff.data)
    for v in bm.verts:
        # Only offset if it's "near" the center to make a cliff edge
        if v.co.z < 5:
            v.co.z += random.uniform(-1.5, 1.5)
            if v.co.x < -5: # Make it a precipice
                v.co.z += abs(v.co.z) * 0.5
    bmesh.update_edit_mesh(cliff.data)
    bpy.ops.object.mode_set(mode='OBJECT')
    cliff.data.materials.append(create_material_stone("StoneMat"))
    
    # Sea
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, -50, -0.5))
    sea = bpy.context.active_object
    sea.name = "Sea"
    sea.rotation_euler[0] = math.radians(90) # Lay flat
    sea.scale = (1, 1, 1)
    
    # Sea Displacement
    disp = sea.modifiers.new(name="Ocean", type='DISPLACE')
    tex = bpy.data.textures.new("OceanNoise", type='STUCCI')
    tex.noise_scale = 1.5
    disp.texture = tex
    disp.strength = 1.5
    sea.data.materials.append(create_material_sea("SeaMat"))

def setup_scene():
    # World Lighting (Dusk)
    world = bpy.data.worlds[0]
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get('Background')
    bg_node.inputs[0].default_value = (0.005, 0.005, 0.02, 1.0) # Deep blue dusk
    bg_node.inputs[1].default_value = 0.1

    # Sun (Sunset)
    bpy.ops.object.light_add(type='SUN', location=(0, 20, 10))
    sun = bpy.context.active_object
    sun.name = "Sunset_Sun"
    sun.data.energy = 0.5
    sun.data.color = (1.0, 0.4, 0.1) # Warm orange
    sun.rotation_euler = (math.radians(10), 0, math.radians(160))

    # Camera
    bpy.ops.object.camera_add(location=(35, -35, 15), rotation=(math.radians(75), 0, math.radians(45)))
    cam = bpy.context.active_object
    bpy.context.scene.camera = cam

def render_scene():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 64
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    
    out_png = os.environ.get('OUT_PNG', 'render.png')
    out_blend = os.environ.get('OUT_BLEND', 'scene.blend')
    
    scene.render.filepath = out_png
    
    print(f"Rendering to {out_png}...")
    bpy.ops.render.render(write_still=True)
    
    print(f"Saving blend to {out_blend}...")
    bpy.ops.wm.save_blend(filepath=out_blend)

if __name__ == "__main__":
    clear_scene()
    create_material_stone("StoneMat")
    create_material_glass("GlassMat")
    create_material_sea("SeaMat")
    
    create_lighthouse()
    create_cottage()
    create_environment()
    setup_scene()
    render_scene()

