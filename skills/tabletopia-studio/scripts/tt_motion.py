"""Standalone preflight for baked, uncompressed GLB 2.0 animation. Python 3.9+."""
import argparse, json, math, re, struct, sys
from pathlib import Path

DEFAULT = {'translation': (0,0,0), 'rotation': (0,0,0,1), 'scale': (1,1,1)}
ROLES = {'idle':'idle-loop','held':'held-loop','carry':'held-loop','click':'click-once',
         'tap':'click-once','hover':'hover-loop'}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def read_glb(path):
    path = Path(path)
    require(path.stat().st_size <= 40000000, 'File exceeds 40 MB')
    raw = path.read_bytes()
    magic, ver, length, size, kind = struct.unpack_from('<4sIII4s', raw)
    require((magic, ver, length, kind) == (b'glTF', 2, len(raw), b'JSON'), 'Invalid GLB header')
    doc = json.loads(raw[20:20+size])
    count, kind = struct.unpack_from('<I4s',raw,20+size)
    data = raw[28+size:]
    require(kind == b'BIN\0' and count == len(data), 'Invalid BIN chunk')
    require(len(doc['buffers']) == 1 and 'uri' not in doc['buffers'][0]
            and 0 <= count-doc['buffers'][0]['byteLength'] <= 3, 'Expected one embedded buffer')
    return doc, data

def segment(g, data, idx):
    view = g['bufferViews'][idx]
    start, size = view.get('byteOffset', 0), view['byteLength']
    require(view['buffer']==0 and 0 <= start < start+size <= len(data), 'Invalid bufferView')
    return memoryview(data)[start:start+size]

def floats(g, data, index, kind):
    a = g['accessors'][index]
    require(a['componentType']==5126 and a['type']==kind and 'sparse' not in a,
            'Expected dense FLOAT '+kind)
    view = g['bufferViews'][a['bufferView']]
    blob = segment(g,data,a['bufferView'])
    fmt = struct.Struct('<'+'f'*dict(SCALAR=1,VEC3=3,VEC4=4)[kind])
    stride, off = view.get('byteStride',fmt.size), a.get('byteOffset',0)
    require(1 <= a['count'] <= 301 and off>=0 and stride>=fmt.size, 'Invalid key count or stride')
    result = [fmt.unpack_from(blob,off+i*stride) for i in range(a['count'])]
    require(all(math.isfinite(x) for v in result for x in v), 'Non-finite sample')
    return result

def image_size(blob):
    if blob[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack_from('>II',blob,16)
    if blob[:2] == b'\xff\xd8':
        i = 2
        while i+4 <= len(blob) and blob[i]==255:
            if blob[i+1] in (192,193,194,195):
                return struct.unpack_from('>HH',blob,i+5)[::-1]
            i += 2+struct.unpack_from('>H',blob,i+2)[0]
    raise ValueError('Use embedded PNG or JPEG for this profile')

def world_position(nodes, parents, joint, xyz):
    seen={joint}
    while joint in parents:
        joint=parents[joint]
        require(joint not in seen,'Cycle in node hierarchy')
        seen.add(joint)
        node=nodes[joint]
        if 'matrix' in node:
            m=node['matrix']
            xyz=tuple(m[i+12]+sum(m[i+4*j]*xyz[j] for j in range(3)) for i in range(3))
        else:
            x,y,z=(a*b for a,b in zip(xyz,node.get('scale',DEFAULT['scale'])))
            a,b,c,w=node.get('rotation',DEFAULT['rotation'])
            u,v,t=2*(b*z-c*y),2*(c*x-a*z),2*(a*y-b*x)
            rotated=(x+w*u+b*t-c*v,y+w*v+c*u-a*t,z+w*t+a*v-b*u)
            xyz=tuple(a+b for a,b in zip(rotated,node.get('translation',DEFAULT['translation'])))
    return xyz

def validate(path,figure=True):
    g,b = read_glb(path)
    size=Path(path).stat().st_size
    warnings = ['Above 4 MB target'] if size>4000000 else []
    require(len(g.get('skins',[]))==1, 'Expected one skin')
    joints = set(g['skins'][0]['joints'])
    require(1<=len(joints)<=64 and len(joints)==len(g['skins'][0]['joints']), 'Invalid joint count')
    nodes=g['nodes']
    require(all(0<=j<len(nodes) for j in joints), 'Invalid joint')
    roots = joints-{c for j in joints for c in nodes[j].get('children',[])}
    require(len(roots)==1, 'Expected one connected joint hierarchy')
    root = next(iter(roots))
    parents={c:j for j,n in enumerate(nodes) for c in n.get('children',[])}
    for j in joints:
        seen=set()
        while j!=root:
            require(j in parents and j not in seen,'Disconnected skeleton')
            seen.add(j)
            j=parents[j]
    def over_origin(v):
        x,y,z=world_position(nodes,parents,root,v)
        return abs(x)+abs(z)<1e-6
    require(over_origin(nodes[root].get('translation',DEFAULT['translation'])), 'Root off origin')
    require(any(n.get('skin')==0 and 'mesh' in n for n in nodes), 'No skinned mesh')
    tri=0
    for m in g['meshes']:
        for p in m['primitives']:
            require(not p.get('targets') and p.get('mode',4)==4, 'Expected triangles without morphs')
            count=g['accessors'][p.get('indices',p['attributes']['POSITION'])]['count']
            require(count>0 and count%3==0, 'Invalid triangle list')
            tri += count//3
    require(0<tri<=100000,'Triangle count outside limit')
    images=[]
    for im in g.get('images',[]):
        require('uri' not in im, 'External image')
        wh=image_size(segment(g,b,im['bufferView']))
        require(min(wh)>0 and max(wh)<=4096, 'Texture size outside limit')
        if max(wh)>1024: warnings.append('Texture above 1024 px target')
        images.append(wh)
    clips, roles, channels = {}, set(), 0
    require(1<=len(g.get('animations',[]))<=16, 'Expected 1 to 16 clips')
    for anim in g['animations']:
        name=anim['name']
        require(name not in clips and re.fullmatch('[a-z][a-z0-9-]*-(?:loop|once)',name), 'Invalid or duplicate clip '+name)
        word,mode=name.rsplit('-',1)
        require(word not in ('holding','clicked','hovering'), 'Unrecognised role '+name)
        if word in ROLES:
            role=ROLES[word]
            require(role.endswith('-'+mode) and role not in roles, 'Wrong suffix or duplicate role '+name)
            roles.add(role)
        targets=set()
        duration=0
        require(anim['channels'], 'Empty clip '+name)
        for channel in anim['channels']:
            channels+=1
            require(channels<=3072,'Channel budget exceeded')
            t=channel['target']
            j,k=t.get('node'),t['path']
            require(j in joints and k in DEFAULT and 'extensions' not in t, name+' must animate joint TRS only')
            require((j,k) not in targets, 'Duplicate channel '+name)
            targets.add((j,k))
            s=anim['samplers'][channel['sampler']]
            require(s.get('interpolation','LINEAR')=='LINEAR',name+' must use LINEAR')
            times=[x[0] for x in floats(g,b,s['input'],'SCALAR')]
            values=floats(g,b,s['output'],'VEC4' if k=='rotation' else 'VEC3')
            require(len(times)==len(values) and times[0]==0 and times[-1]<=5 and
                    all(y-x>=1/60-1e-6 for x,y in zip(times,times[1:])),name+' invalid timing')
            duration=max(duration,times[-1])
            rest=nodes[j].get(k,DEFAULT[k])
            require('matrix' not in nodes[j], 'Animated nodes must use TRS')
            require(values[0]==values[-1], name+' seam or non-neutral end')
            if mode=='once' or name=='idle-loop':
                require(math.dist(values[0],rest)<1e-6 or
                        (k=='rotation' and math.dist(values[0],[-x for x in rest])<1e-6),name+' wrong first pose')
            if k=='rotation':
                require(all(abs(math.hypot(*v)-1)<1e-4 for v in values),name+' invalid quaternion')
            if j==root and k=='translation':
                require(all(over_origin(v) for v in values),name+' horizontal root motion')
        require(duration>0 and (word not in ('click','tap') or 1<=duration<=2),name+' invalid duration')
        clips[name]=dict(seconds=round(duration,6),mode=mode,channels=len(targets))
    require('idle-loop' in roles,'Missing idle-loop')
    for role in ('held-loop','click-once'):
        if figure and role not in roles: warnings.append('Missing standard interaction '+role)
    return dict(bytes=size,joints=len(joints),triangles=tri,textures=images,channels=channels,clips=clips,warnings=warnings)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files',nargs='+',type=Path)
    parser.add_argument('--prop',action='store_true',help='No pickup or click expected for scenery')
    args=parser.parse_args()
    failures=0
    for path in args.files:
        try:
            print(json.dumps(dict(file=path.name,**validate(path,not args.prop)),ensure_ascii=False,indent=2))
        except (ValueError,TypeError,KeyError,IndexError,struct.error,OSError) as exc:
            print(f'{path}: {exc}',file=sys.stderr)
            failures+=1
    sys.exit(int(bool(failures)))
