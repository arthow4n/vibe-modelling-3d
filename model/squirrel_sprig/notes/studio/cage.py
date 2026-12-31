"""Redistribute the sketch surface as a coarse all-quad layout in Blender."""
import json
import sys
from pathlib import Path
import bpy

root, count, seed = sys.argv[sys.argv.index('--')+1:]
root=Path(root)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.ply_import(filepath=str(root / 'blank.ply'))
obj=bpy.context.object
mod=obj.modifiers.new(name='Sampling', type='DECIMATE')
mod.ratio=min(1.,50000/len(obj.data.polygons))
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.ops.object.quadriflow_remesh(target_faces=int(count), seed=int(seed),
    use_mesh_symmetry=False, use_preserve_sharp=False, use_preserve_boundary=False,
    mode='FACES',smooth_normals=True)
faces=[list(p.vertices) for p in obj.data.polygons]
vertices=[[round(float(x),6) for x in v.co] for v in obj.data.vertices]
print('Layout',len(vertices),len(faces))
assert all(len(p)==4 for p in faces)
assert len(vertices)==len(faces)+2
(root / 'layout.json').write_text(json.dumps(dict(vertices=vertices, faces=faces),
                                             separators=(',',':'))+'\n')
