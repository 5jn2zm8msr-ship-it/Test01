"""Vorschau: Meshy-Textur als Graustufen (kontinuierlich), posterisiert (N Stufen) oder Original. python gray_preview.py <glb> <modus: farbe|grau|stufen4|stufen2|stufen3> <ausgabe.png>"""
import bpy, sys, math, os
from mathutils import Vector
glb, mode, out = sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=glb); o = [x for x in bpy.data.objects if x.type == 'MESH'][0]
bpy.context.view_layer.objects.active = o; o.select_set(True)
d = o.dimensions; f = 202.0 / min(d.x, d.y); o.scale = (f, f, f); bpy.ops.object.transform_apply(scale=True)
bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
o.location = (-(min(b.x for b in bb)+max(b.x for b in bb))/2, -(min(b.y for b in bb)+max(b.y for b in bb))/2, -min(b.z for b in bb)); bpy.ops.object.transform_apply(location=True)
m = o.modifiers.new('d', 'DECIMATE'); m.ratio = 0.3; bpy.ops.object.modifier_apply(modifier='d')
mat = o.data.materials[0]; nt = mat.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
bsdf.inputs['Roughness'].default_value = 0.75; bsdf.inputs['Metallic'].default_value = 0.0; bsdf.inputs['Specular IOR Level'].default_value = 0.15
for l in list(nt.links):
    if l.to_node == bsdf and l.to_socket.name == 'Roughness': nt.links.remove(l)
if mode != 'farbe':
    bl = next(l for l in nt.links if l.to_node == bsdf and l.to_socket.name == 'Base Color'); src = bl.from_socket
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(src, bw.inputs['Color']); last = bw.outputs['Val']
    if mode == 'stufen4a':      # Schwellen nach sRGB-Helligkeit der Textur (Median 0,30), Filament-Grautoene schwarz/dunkelgrau/hellgrau/weiss
        gm = nt.nodes.new('ShaderNodeMath'); gm.operation = 'POWER'; gm.inputs[1].default_value = 1/2.2; nt.links.new(last, gm.inputs[0])
        cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'; els = cr.color_ramp.elements
        while len(els) < 4: els.new(0.5)
        lin = lambda v: v**2.2
        for e, (pos, disp) in zip(els, ((0.0, 0.10), (0.27, 0.30), (0.40, 0.55), (0.62, 0.92))):
            e.position = pos; e.color = (lin(disp), lin(disp), lin(disp), 1)
        nt.links.new(gm.outputs['Value'], cr.inputs['Fac']); last = cr.outputs['Color']
    elif mode.startswith('stufen'):
        n = int(mode[-1]); cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
        els = cr.color_ramp.elements
        while len(els) < n: els.new(0.5)
        for i, e in enumerate(els):
            e.position = i/n if i > 0 else 0.0; v = i/(n-1); e.color = (v, v, v, 1)
        # Schwellen: dunkle Textur ist sehr dunkel -> Verteilung auf Perzentile mildern
        nt.links.new(last, cr.inputs['Fac']); last = cr.outputs['Color']
    nt.links.new(last, bsdf.inputs['Base Color'])
bpy.ops.mesh.primitive_plane_add(size=20000, location=(0, 0, -0.3)); fl = bpy.context.object
fm = bpy.data.materials.new('fl'); fm.use_nodes = True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.93, 0.93, 0.94, 1); fl.data.materials.append(fm)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.95, 0.95, 0.96, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
ld = bpy.data.lights.new('k', 'AREA'); ld.energy = 5e5; ld.size = 600; lo = bpy.data.objects.new('k', ld); sc.collection.objects.link(lo); lo.location = (-300, -420, 650); lo.rotation_euler = (math.radians(35), 0, math.radians(-25))
cd = bpy.data.cameras.new('c'); cd.lens = 60; cd.sensor_width = 36; cd.clip_end = 100000; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co; co.location = (-560, -500, 270)
t = bpy.data.objects.new('t', None); sc.collection.objects.link(t); t.location = (-5, 0, 85)
tr = co.constraints.new('TRACK_TO'); tr.target = t; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 40; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x = 1200; sc.render.resolution_y = 900; sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('fertig', mode)
