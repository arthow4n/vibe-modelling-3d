"""Blender headless cycles rendering of the independent studies."""
from pathlib import Path
import math
import sys
import bpy
import mathutils

argv = sys.argv[sys.argv.index('--')+1:]
root=Path(argv[0])
res=int(argv[1])
frames=int(argv[2])
samples=int(argv[3])
files = argv[4:] or ['drink','kernel','updraft','turning']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=samples
sc.cycles.use_denoising=False
sc.render.resolution_x=res
sc.render.resolution_y=int(res*.905)
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
world = bpy.data.worlds.new('Studio')
sc.world = world
world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.85,.88,1,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.36

def material(name,color,rough):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    shader=mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Roughness'].default_value=rough
    return mat
clay=material('Buff porcelain',(.54,.32,.182),.51)
floor=material('Lime',(.69,.66,.59),.91)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.00015))
bpy.context.object.data.materials.append(floor)
bpy.ops.object.camera_add()
cam=bpy.context.object
cam.data.type='ORTHO'
cam.data.ortho_scale=1.48
sc.camera=cam

for loc, power, radius, color in [
        ((-1.6,-1.7,3.8),245,2.4,(1,.95,.89)),
        ((1.2,1.5,2.5),185,1.5,(1,.94,.85)),
        ((1.8,-1.7,1.3),45,2,(.8,.89,1))]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    ob=bpy.context.object
    ob.data.energy=power
    ob.data.color=color
    ob.data.shape='DISK'
    ob.data.size=radius
    ob.rotation_euler=(mathutils.Vector((0,0,.4))-ob.location).to_track_quat('-Z','Y').to_euler()

if files[0]=='--gallery':
    floor.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.442,.424,.388,1)
    clay.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.525,.286,.147,1)
    clay.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.445
    studies = {
    'hero':('chosen',-17,12,1.57,(10,0,57)),
    'back':('chosen',133,15,1.55,(9,0,57)),
    'open':('open',-5,6,1.58,(14,0,57)),
    'tuck':('tuck',-5,6,1.58,(14,0,57)),
    'profile':('chosen',-5,6,1.58,(14,0,57)),
    'free':('free',16,16,2.0,(28,0,67)),
    'piloted':('piloted',22,14,1.08,(30,0,37)),
    'seated':('chosen',22,14,1.08,(30,0,37)),
    'eye':('chosen',-18,8,.76,(-15,-4,76)),
    }
    for name in files[1:] or studies:
        filename,yaw,pitch,scale,focus=studies[name]
        bpy.ops.wm.ply_import(filepath=str(root / (filename+'.ply')))
        obj=bpy.context.object
        obj.scale=(.01,)*3
        obj.data.materials.append(clay)
        obj.data.polygons.foreach_set('use_smooth', [True]*len(obj.data.polygons))
        obj.rotation_euler.z=math.radians(-yaw)
        obj.location=-(obj.rotation_euler.to_matrix()@mathutils.Vector((focus[0],focus[1],0)))*.01
        cam.data.ortho_scale=scale
        cam.location=(0,-6*math.cos(math.radians(pitch)),.01*focus[2]+6*math.sin(math.radians(pitch)))
        cam.rotation_euler=(math.radians(90-pitch),0,0)
        sc.render.filepath=str(root/(name+'-art.png'))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(obj,do_unlink=True)
else:
    for filename in files:
        bpy.ops.wm.ply_import(filepath=str(root / (filename+'.ply')))
        obj=bpy.context.object
        obj.scale=(.01,)*3
        obj.data.materials.append(clay)
        obj.data.polygons.foreach_set('use_smooth', [True]*len(obj.data.polygons))
        for f,(yaw,pitch) in enumerate([(0,2),(-90,4),(-48,15),(134,22),(55,12),(-130,54),(-25,7),(180,5)][:frames]):
            obj.rotation_euler.z=math.radians(-yaw)
            cam.location=(0,-6*math.cos(math.radians(pitch)),.55+6*math.sin(math.radians(pitch)))
            cam.rotation_euler=(math.radians(90-pitch),0,0)
            sc.render.filepath=str(root/(filename+str(f)+'.png'))
            bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(obj,do_unlink=True)
