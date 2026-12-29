"""Blender 4.3 batch entry. Millimetre JSON plans are data, never executed."""
from pathlib import Path
import bpy, bmesh, argparse, sys, math, json, re
from mathutils import Vector
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import camera_mesh

def args():
    p=argparse.ArgumentParser()
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--example',choices=['camera'])
    group.add_argument('--plan',type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--height',type=float)
    p.add_argument('--grip',default='EFEADB')
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])

def vec(x,n=3):
    if len(x)!=n or any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>1e6 for v in x):
        raise ValueError('invalid vector')
    return list(x)

def mat(code):
    code=code.lstrip('#').upper()
    if not re.fullmatch('[0-9A-F]{6}',code): raise ValueError('invalid RGB')
    name='Finish '+code
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    rgb=[(int(code[i:i+2],16)/255)**2.2 for i in (0,2,4)]
    m.diffuse_color=(*rgb,1)
    m.roughness=.33
    m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=m.diffuse_color
    shader.inputs['Roughness'].default_value=m.roughness
    return m

def mesh(name,verts,faces,color):
    bm=bmesh.new()
    vs=[bm.verts.new(Vector(v)*.001) for v in verts]
    for face in faces:bm.faces.new([vs[i] for i in face])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if not all(e.is_manifold for e in bm.edges):raise ValueError('open mesh '+name)
    data=bpy.data.meshes.new(name)
    bm.to_mesh(data);bm.free();data.update()
    if data.validate(): raise ValueError('invalid mesh '+name)
    ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob)
    ob.data.materials.append(mat(color))
    return ob

def part(rec):
    name=rec['name']; kind=rec['type']; color=rec['color']
    if kind=='box':
        x,y,z=[v/2 for v in vec(rec['size'])]
        if min(x,y,z)<=0:raise ValueError(name)
        xy=[(-x,-y),(x,-y),(x,y),(-x,y)]
    elif kind=='cylinder':
        r,z=vec([rec['radius'],rec['depth']/2],2)
        if min(r,z)<=0:raise ValueError(name)
        xy=[(r*math.cos(i*math.tau/64),r*math.sin(i*math.tau/64)) for i in range(64)]
    elif kind=='extrude':
        xy=[vec(v,2) for v in rec['outline']]
        z=vec([rec['depth']],1)[0]/2
        if z<=0 or len(xy)<3: raise ValueError(name)
    else:raise ValueError(kind)
    n=len(xy); vv=[(x,y,h) for h in (-z,z) for x,y in xy]
    ff=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    ff.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
    ob=mesh(name,vv,ff,color)
    ob.location=Vector(vec(rec['at']))*.001
    ob.rotation_euler=tuple(math.radians(a) for a in vec(rec.get('rotate',[0,0,0])))
    b=vec([rec.get('bevel',0)],1)[0]
    if b>0:
        md=ob.modifiers.new('Edge radius','BEVEL')
        md.width=b*.001;md.segments=4;md.limit_method='ANGLE'
    return ob

a=args()
if not bpy.app.background: raise RuntimeError('Use a separate Blender background process')
out=a.out.resolve()
out.mkdir(parents=True,exist_ok=True)
for fname in ['model.blend','preview.png','result.json']:
    if (out/fname).exists():raise FileExistsError(str(out/fname))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='MILLIMETERS'
parts=[]
if a.example:
    palette={'Grip':a.grip,'Camera':'485363','Battery':'324F55','Pad':'2D333F','Lens':'222938','LCD':'303640'}
    for obj in camera_mesh.build(27):
        ob=mesh(obj.name,obj.v,obj.f,palette.get(obj.name.split('.')[0],'1F2531'))
        if obj.name.startswith('LCD'):
            ob.data.materials.append(mat('102438'))
            ob.data.polygons[-1].material_index=1
        if obj.name.startswith('Lens'):
            ob.data.materials.append(mat('174167'));ob.data.polygons[-1].material_index=1
        parts.append(ob)
else:
    data=json.loads(a.plan.read_text(encoding='utf-8-sig'))
    if not 1<=len(data['parts'])<=500:raise ValueError('expected 1 to 500 parts')
    parts=[part(d) for d in data['parts']]
def bounds():
    bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(c) for o in parts for c in o.bound_box]
    return [Vector(fn(p[i] for p in pts) for i in range(3)) for fn in (min,max)]
lo,hi=bounds()
if a.height is not None:
    if not .1<=a.height<=1e6:raise ValueError('invalid height')
    factor=a.height*.001/(hi.z-lo.z)
    for o in parts:
        o.scale*=factor;o.location*=factor
    lo,hi=bounds()
center=(lo+hi)*.5
span=max(hi-lo)
ca=bpy.data.cameras.new('Product view');ca.type='ORTHO'
co=bpy.data.objects.new('Product view',ca);scene.collection.objects.link(co);scene.camera=co
co.location=center+Vector((.44,-1,.40)).normalized()*span*3.5
co.rotation_euler=(center-co.location).to_track_quat('-Z','Y').to_euler()
ca.clip_start=span*.001;ca.clip_end=span*30
bpy.context.view_layer.update()
inv=co.matrix_world.inverted()
ca.ortho_scale=2.21*max(abs((inv@(o.matrix_world@Vector(c)))[i]) for o in parts for c in o.bound_box for i in [0,1])
scene.render.engine='BLENDER_WORKBENCH'
scene.render.resolution_x=scene.render.resolution_y=1024
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=True
scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='BOTH'
scene.render.filepath='//preview.png'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
        sp.region_3d.view_location=center;sp.region_3d.view_distance=span*1.9
        sp.region_3d.view_rotation=co.rotation_euler.to_quaternion()
        sp.overlay.show_cursor=False;sp.overlay.grid_scale=span*.08
        sp.clip_start=span*.001;sp.clip_end=span*50
bpy.ops.wm.save_as_mainfile(filepath=str(out/'model.blend'),compress=True)
scene.render.filepath=str(out/'preview.png')
bpy.ops.render.render(write_still=True)
for f in ['model.blend','preview.png']:
    if (out/f).stat().st_size<500: raise RuntimeError(f)
metrics={'dimensions_mm':[round(d*1000,3) for d in hi-lo],'objects':[p.name for p in parts],'mesh_count':len(parts)}
(out/'result.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf8')
print('MODEL_READY',metrics)
