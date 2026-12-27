"""Small editable Blender 4.3 example. Use a fresh output directory."""
import bpy, bmesh, json, math, sys, struct
from math import sin, cos, pi, tau, radians
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tt_clips import inventory, sheet
from tt_motion import read_glb, validate, floats, DEFAULT

def make(out,mode):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=24
    parts=[]
    colors={}
    for name,color in dict(ocean=(.018,.16,.21),honey=(.98,.42,.045),ivory=(.93,.77,.44),ink=(.011,.019,.042)).items():
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=(*color,1)
        mat.metallic=0
        mat.roughness=.65
        colors[name]=mat
    def shape(group,color,pos,radii,tilt=0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=pos)
        ob=bpy.context.object
        ob.scale=radii
        ob.rotation_euler.y=radians(tilt)
        ob.data.materials.append(colors[color])
        ob.vertex_groups.new(name=group).add(list(range(len(ob.data.vertices))),1,'REPLACE')
        for face in ob.data.polygons:face.use_smooth=True
        parts.append(ob)
    shape('chest','ocean',(0,0,16),(13,10,14))
    shape('chest','ivory',(0,-6,15),(9,5,10))
    shape('head','ocean',(0,0,29),(15,11,11))
    for side in (-1,1):
        shape('root','honey',(side*5,0,2),(5,7,3.8))
        shape('wing'+str(side),'ocean',(side*12,0,16),(4.5,7,10),-side*20)
        shape('head','ivory',(side*6,-8,30),(6.7,4.2,6.7))
        shape('head','ink',(side*6,-11,30),(4,2.4,4))
        shape('head','ivory',(side*6-1,-13,31.5),(1,1,1))
        shape('head','ocean',(side*10,0,35),(3.8,4,5),side*27)
    shape('head','honey',(0,-11,25),(2.5,3.5,3))
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.join()
    owl=bpy.context.object
    owl.name='owl'
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    for vertex in owl.data.vertices:
        vertex.co.z=max(vertex.co.z,0)
    if mode=='print':
        # Fuse overlapping solids in mm, then trim the sole and cap its boundaries.
        owl.data.remesh_voxel_size=.22
        bpy.ops.object.voxel_remesh()
        bm=bmesh.new()
        bm.from_mesh(owl.data)
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
            plane_co=(0,0,.32),plane_no=(0,0,1),clear_inner=True,dist=1e-5)
        bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary])
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        top=max(v.co.z for v in bm.verts)
        for v in bm.verts:
            v.co.z-=.32
            v.co*=80/(top-.32)
        bm.to_mesh(owl.data)
        bm.free()
        bpy.ops.wm.stl_export(filepath=str(out/'owl-80mm.stl'))
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.wm.stl_import(filepath=str(out/'owl-80mm.stl'))
        ob=bpy.context.object
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        seen=set()
        todo=[bm.verts[:][0]]
        while todo:
            v=todo.pop()
            if v in seen:continue
            seen.add(v)
            todo.extend(e.other_vert(v) for e in v.link_edges)
        assert len(seen)==len(bm.verts) and abs(ob.dimensions.z-80)<.01 and bm.calc_volume(signed=True)>0
        bm.free()
        print('STL: 80 mm, one connected closed shell. Check supports and slice before printing.')
        return
    for v in owl.data.vertices:v.co*=.001
    owl.data.update()
    opts=dict(export_format='GLB',export_yup=True,export_cameras=False,export_lights=False)
    bpy.ops.export_scene.gltf(filepath=str(out/'owl-static.glb'),export_animations=False,**opts)
    arm=bpy.data.armatures.new('skeleton')
    rig=bpy.data.objects.new('rig',arm)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    def joint(name,xyz,parent=None):
        bone=arm.edit_bones.new(name)
        bone.head=Vector(xyz)*.001
        bone.tail=bone.head+Vector((0,.004,0))
        if parent:bone.parent=arm.edit_bones[parent]
    joint('root',(0,0,0))
    joint('chest',(0,0,5),'root')
    joint('head',(0,0,24),'chest')
    for s in (-1,1):joint('wing'+str(s),(s*10,0,22),'chest')
    bpy.ops.object.mode_set(mode='OBJECT')
    owl.modifiers.new('skin','ARMATURE').object=rig
    owl.parent=rig
    rig.animation_data_create()
    actions={'idle-loop':(96,'Breathes and scans the table.'),'held-loop':(48,'Wobbles and flaps both wings.'),
             'click-once':(36,'Raises one wing in greeting.'),'hover-loop':(72,'Looks up and tilts its head.'),
             'parcel-delivered-once':(54,'Bows and spreads both wings after delivery.')}
    for name,(frames,_) in actions.items():
        act=bpy.data.actions.new(name)
        act.use_fake_user=True
        rig.animation_data.action=act
        for frame in range(frames+1):
            u=tau*frame/frames
            wave=sin(u)
            env=(1-cos(u))/2
            def turn(key,x=0,y=0,z=0):
                bone=rig.pose.bones[key]
                bone.rotation_mode='XYZ'
                bone.rotation_euler=tuple(map(radians,(x,y,z))) if frame not in (0,frames) else (0,0,0)
                bone.keyframe_insert('rotation_euler',frame=frame,group=key)
            held=name=='held-loop'
            hover=name=='hover-loop'
            click=name=='click-once'
            delivery=name=='parcel-delivered-once'
            turn('chest',delivery*21*env+2*wave+held*15*env,held*22*wave-click*9*env)
            turn('head',-hover*24*env+click*12*wave,hover*15*wave,6*wave)
            for s in (-1,1):
                reach=click*(s==1)*env*(115+23*sin(4*u))
                turn('wing'+str(s),0,-s*(delivery*85*env+reach+held*53*(1-cos(3*u))))
    rig.animation_data.action=bpy.data.actions['idle-loop']
    scene.frame_start=0
    scene.frame_end=96
    scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'owl.blend'),compress=True)
    path=out/'owl.glb'
    bpy.ops.export_scene.gltf(filepath=str(path),export_animations=True,export_animation_mode='ACTIONS',
        export_force_sampling=True,export_frame_range=False,export_skins=True,**opts)
    # This rig has only rotations. Discard Blender's constant TRS channels,
    # check neutral endpoints before snapping float roundoff to exact values.
    g,data=read_glb(path)
    buf=bytearray(data)
    for a in g['animations']:
        a['name']=next(n for n in actions if a['name'].endswith(n))
        channels,samplers=[],[]
        for c in a['channels']:
            target=c['target']
            k=target['path']
            sampler=a['samplers'][c['sampler']]
            acc=sampler['output']
            rows=floats(g,data,acc,'VEC4' if k=='rotation' else 'VEC3')
            rest=g['nodes'][target['node']].get(k,DEFAULT[k])
            if all(math.dist(v,rest)<1e-6 for v in rows):continue
            assert k=='rotation' and sampler['interpolation']=='LINEAR'
            av=g['accessors'][acc]
            bv=g['bufferViews'][av['bufferView']]
            for i in (0,len(rows)-1):
                assert math.dist(rows[i],rest)<1e-6
                struct.pack_into('<4f',buf,bv.get('byteOffset',0)+av.get('byteOffset',0)+i*bv.get('byteStride',16),*rest)
            c['sampler']=len(samplers)
            channels.append(c)
            samplers.append(sampler)
        a.update(channels=channels,samplers=samplers)
    g['animations'].sort(key=lambda a:list(actions).index(a['name']))
    header=json.dumps(g,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(buf),len(header),b'JSON')+header+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    report=validate(path)
    assert set(report['clips'])==set(actions)
    for name,clip in report['clips'].items():clip['description']=actions[name][1]
    (out/'clips.json').write_text(json.dumps(report,indent=2))
    events=[('idle','At rest'),('held','While carried'),('click','On click'),
            ('hover','Pointer over figure'),('delivery','When a parcel arrives')]
    plan=dict(required_events=['idle','held','click','hover','delivery'],actions={
        k:dict(event=e,trigger=t,target='owl',description=actions[k][1])
        for k,(e,t) in zip(actions,events)})
    info=inventory(path,plan)
    for filename,obj in [('plan.json',plan),('Events.json',info)]:
        (out/filename).write_text(json.dumps(obj,indent=2),encoding='utf-8')
    (out/'Clips.md').write_text(sheet(info),encoding='utf-8')
    print(report)

if __name__=='__main__':
    dest,mode=sys.argv[sys.argv.index('--')+1:]
    if mode not in ('game','print'):raise ValueError('Choose game or print')
    out=Path(dest).resolve()
    out.mkdir(parents=True,exist_ok=False)
    make(out,mode)
