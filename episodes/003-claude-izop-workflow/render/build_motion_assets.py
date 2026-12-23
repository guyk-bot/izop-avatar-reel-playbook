import bpy
import math
import json
import os
import re
from mathutils import Vector
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'motion3d'
OUT.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.cycles.use_denoising=True
try:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX'
    prefs.get_devices()
    for dev in prefs.devices:dev.use=dev.type=='OPTIX'
    if any(dev.use for dev in prefs.devices):scene.cycles.device='GPU'
except Exception as exc:
    print('GPU detection:',exc)
scene.render.resolution_x=384
scene.render.resolution_y=384
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=True
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world=bpy.data.worlds.new('Studio ambient')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.24,.25,.36,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.40

def aim(obj,point=(0,0,0)):
    obj.rotation_euler=(Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()

def area(name,pos,power,color,size):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power;data.shape='DISK';data.size=size;data.color=color
    ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob);ob.location=pos;aim(ob)

area('Broad softbox',(-3.4,4,5),480,(1,.91,.83),4)
area('Cool rim',(4,1,2.8),320,(.47,.56,1),3)
area('Fill',(-1,-4,4),220,(.68,.8,1),3)
area('Warm kicker',(2,-3,2),180,(1,.67,.35),2.3)
camdata=bpy.data.cameras.new('Icon Camera')
camdata.type='ORTHO';camdata.ortho_scale=3.5
camera=bpy.data.objects.new('Icon Camera',camdata);scene.collection.objects.link(camera)
camera.location=(0,0,8);aim(camera);scene.camera=camera
collection=bpy.data.collections.new('Objects');scene.collection.children.link(collection)
materials={}
def material(name,color,rough=.25,metal=.12,coat=.35):
    if name in materials:return materials[name]
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal;p.inputs['Coat Weight'].default_value=coat
    p.inputs['Coat Roughness'].default_value=.18
    materials[name]=m;return m

ivory=material('Porcelain',(.92,.93,.88),.22,.05,.3)
yellow=material('Sun yellow',(.97,.68,.015),.21,.12,.32)
orange=material('Claude clay',(.82,.23,.105),.24,.10,.35)
purple=material('Amethyst',(.22,.095,.75),.23,.16,.38)
lightpurple=material('Electric violet',(.48,.31,.95),.20,.16,.4)
dark=material('Graphite',(.025,.035,.065),.23,.45,.3)
gray=material('Satin grey',(.33,.38,.49),.28,.35,.2)
pink=material('Warm pink',(.94,.04,.23),.21,.12,.4)
green=material('Mint',(.045,.68,.39),.20,.1,.3)
white=material('White mark',(.96,.97,.99),.19,.05,.35)

def reset():
    for ob in list(collection.objects):bpy.data.objects.remove(ob,do_unlink=True)

def attach(obj,mat):
    if obj.name not in collection.objects:collection.objects.link(obj)
    for c in list(obj.users_collection):
        if c!=collection:c.objects.unlink(obj)
    obj.data.materials.append(mat)
    return obj

def box(name,dim,loc,mat,bevel=.10):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object;o.name=name;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    m=o.modifiers.new('Soft machined bevel','BEVEL');m.width=bevel;m.segments=6
    m=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return attach(o,mat)

def sphere(name,loc,radius,mat,scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=radius,location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale
    for p in o.data.polygons:p.use_smooth=True
    return attach(o,mat)

def curve(name,points,mat,r=.048,cyclic=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=5
    s=c.splines.new('POLY');s.points.add(len(points)-1)
    for p,xyz in zip(s.points,points):p.co=(*xyz,1)
    s.use_cyclic_u=cyclic
    o=bpy.data.objects.new(name,c);collection.objects.link(o);o.data.materials.append(mat)
    return o

def rounded_path(cx,cy,half,r,z):
    pts=[]
    for ox,oy,theta in [(cx+half-r,cy+half-r,0),(cx-half+r,cy+half-r,90),(cx-half+r,cy-half+r,180),(cx+half-r,cy-half+r,270)]:
        for k in range(12):
            a=math.radians(theta+k*90/11);pts.append((ox+r*math.cos(a),oy+r*math.sin(a),z))
    return pts

def circle(cx,cy,r,z):
    return [(cx+r*math.cos(i*math.tau/64),cy+r*math.sin(i*math.tau/64),z) for i in range(64)]

def shape(name,points,mat,z=.12,depth=.09,bevel=.018):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=depth;c.bevel_depth=bevel;c.bevel_resolution=4
    s=c.splines.new('POLY');s.points.add(len(points)-1)
    for p,(x,y) in zip(s.points,points):p.co=(x,y,0,1)
    s.use_cyclic_u=True
    ob=bpy.data.objects.new(name,c);collection.objects.link(ob);ob.location.z=z;ob.data.materials.append(mat)
    return ob

def triangle(name,center,w,h,mat,z=.15):
    x,y=center
    return shape(name,[(x-w*.47,y-h/2),(x-w*.47,y+h/2),(x+w*.55,y)],mat,z,.035,.016)

# Official Claude mark path from the published Claude sign-in logo.
CLAUDE="""M11.376 24L10.776 23.544L10.44 22.8L10.776 21.312L11.16 19.392L11.472 17.856L11.76 15.96L11.928 15.336L11.904 15.288L11.784 15.312L10.344 17.28L8.16 20.232L6.432 22.056L6.024 22.224L5.304 21.864L5.376 21.192L5.784 20.616L8.16 17.568L9.6 15.672L10.536 14.592L10.512 14.448H10.464L4.128 18.576L3 18.72L2.496 18.264L2.568 17.52L2.808 17.28L4.704 15.96L9.432 13.32L9.504 13.08L9.432 12.96H9.192L8.4 12.912L5.712 12.84L3.384 12.744L1.104 12.624L0.528 12.504L0 11.784L0.048 11.424L0.528 11.112L1.224 11.16L2.736 11.28L5.016 11.424L6.672 11.52L9.12 11.784H9.504L9.552 11.616L9.432 11.52L9.336 11.424L6.96 9.84L4.416 8.16L3.072 7.176L2.352 6.672L1.992 6.216L1.848 5.208L2.496 4.488L3.384 4.56L3.6 4.608L4.488 5.304L6.384 6.768L8.88 8.616L9.24 8.904L9.408 8.808V8.736L9.24 8.472L7.896 6.024L6.456 3.528L5.808 2.496L5.64 1.872L5.544 1.152L6.288 0.144L6.696 0L7.704 0.144L8.112 0.504L8.736 1.92L9.72 4.152L11.28 7.176L11.736 8.088L11.976 8.904L12.072 9.168H12.24V9.024L12.36 7.296L12.6 5.208L12.84 2.52L12.912 1.752L13.296 0.84L14.04 0.36L14.616 0.624L15.096 1.32L15.024 1.752L14.76 3.6L14.184 6.504L13.824 8.472H14.04L14.28 8.208L15.264 6.912L16.92 4.848L17.64 4.032L18.504 3.12L19.056 2.688H20.088L20.832 3.816L20.496 4.992L19.44 6.336L18.552 7.464L17.28 9.168L16.512 10.536L16.584 10.632H16.752L19.608 10.008L21.168 9.744L22.992 9.432L23.832 9.816L23.928 10.2L23.592 11.016L21.624 11.496L19.32 11.952L15.888 12.768L15.84 12.792L15.888 12.864L17.424 13.008L18.096 13.056H19.728L22.752 13.272L23.544 13.8L24 14.424L23.928 14.928L22.704 15.528L21.072 15.144L17.232 14.232L15.936 13.92H15.744V14.016L16.848 15.096L18.84 16.896L21.36 19.224L21.48 19.8L21.168 20.28L20.832 20.232L18.552 18.504L17.64 17.808L15.84 16.2H15.72V16.368L16.152 17.016L18.504 20.544L18.624 21.624L18.456 21.96L17.832 22.176L17.184 22.056L15.792 20.136L14.376 17.952L13.224 16.008L13.104 16.104L12.408 23.352L12.096 23.712L11.376 24Z"""
def claude():
    chunks=re.findall(r'([MLHVZ])([^MLHVZ]*)',CLAUDE)
    pts=[];x=y=0
    for cmd,vals in chunks:
        n=[float(v) for v in vals.split()]
        if cmd in ('M','L'):x,y=n
        elif cmd=='H':x=n[0]
        elif cmd=='V':y=n[0]
        else:continue
        pts.append(((x-12)/12*1.10,(12-y)/12*1.10))
    shape('Official Claude starburst',pts,orange,z=0,depth=.13,bevel=.021)

def ig_mat():
    mat=material('Instagram spectrum',(.9,.03,.26),.20,.12,.42)
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    tex=nodes.new('ShaderNodeTexCoord');vm=nodes.new('ShaderNodeVectorMath');vm.operation='DOT_PRODUCT';vm.inputs[1].default_value=(.30,.70,0)
    links.new(tex.outputs['Generated'],vm.inputs[0])
    ramp=nodes.new('ShaderNodeValToRGB');links.new(vm.outputs['Value'],ramp.inputs[0])
    cr=ramp.color_ramp;cr.elements.remove(cr.elements[1]);cr.elements[0].position=0;cr.elements[0].color=(1,.54,.012,1)
    for p,col in [(0.24,(1,.16,.015,1)),(.5,(.96,.015,.30,1)),(.73,(.62,.012,.70,1)),(1,(.20,.025,1,1))]:
        e=cr.elements.new(p);e.color=col
    links.new(ramp.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    return mat

def instagram():
    box('Gradient enamel tile',(2.14,2.14,.35),(0,0,0),ig_mat(),.24)
    curve('Camera body',rounded_path(0,0,.70,.22,.24),white,.079,True)
    curve('Camera lens',circle(0,0,.32,.245),white,.071,True)
    sphere('Viewfinder dot',(.47,.47,.25),.085,white,scale=(1,1,.45))

def izop():
    box('Graphite tile',(2.10,2.10,.32),(0,0,0),dark,.23)
    for i,pts in enumerate(json.loads((OUT/'izop-contours.json').read_text())):
        shape('iZop white mark '+str(i),pts,white,.20,.035,.014)

def bars():
    box('Smoked glass back',(2.4,1.9,.23),(0,0,0),dark,.14)
    for i,(h,m) in enumerate([(.54,lightpurple),(.94,purple),(1.33,yellow)]):
        x=-.76+i*.76
        box('Chart bar '+str(i),(.45,h,.25),(x,-.69+h/2,.23),m,.085)
    points=[(-.87,-.22,.56),(-.25,.10,.56),(.31,.04,.56),(.88,.64,.56)]
    curve('Rising line',points,ivory,.055)
    curve('Arrow head',[(.52,.62,.56),(.88,.64,.56),(.84,.26,.56)],ivory,.055)

def calendar():
    box('Calendar cover',(2.11,2.10,.35),(0,0,0),dark,.15)
    box('Soft paper',(1.91,1.89,.14),(0,-.02,.22),ivory,.10)
    box('Violet month band',(1.9,.47,.16),(0,.67,.31),purple,.08)
    for x in (-.61,.61):
        curve('Binding',[(x,.78,.42),(x,.96,.48),(x,1.02,.35),(x,.83,.26)],gray,.065)
    for j in range(3):
        for i in range(4):
            x=-.64+i*.43;y=.24-j*.42
            box('Date',(.24,.24,.07),(x,y,.34),yellow if (i,j)==(2,1) else material('Date grey',(.61,.63,.68),.4,.02,.05),.045)
    curve('Check',[(.11,-.20,.41),(.22,-.29,.41),(.40,-.09,.41)],dark,.035)

def document():
    box('Document',(1.65,2.12,.24),(-.13,0,0),ivory,.10)
    box('Title bar',(.96,.17,.075),(-.26,.67,.16),purple,.045)
    for i,w in enumerate([1.19,.90,1.12,.72]):
        box('Writing line',(w,.075,.05),(-.83+w/2,.28-i*.31,.15),gray,.032)
    pen=box('Gold pen',(.17,1.62,.20),(.78,-.12,.28),yellow,.08)
    pen.rotation_euler.z=-.48
    shape('Pen nib',[(.44,-.92),(.71,-.65),(.78,-.83)],gray,.26,.04,.015)

def imagevideo():
    photo=box('Photo card',(1.47,1.60,.27),(-.48,.26,-.03),purple,.13);photo.rotation_euler.z=.12
    box('Photo face',(1.24,1.33,.09),(-.48,.27,.16),lightpurple,.08)
    sphere('Sun',(-.82,.60,.24),.15,yellow,scale=(1,1,.3))
    shape('Mountain', [(-1.02,-.20),(-.59,.29),(-.27,-.01),(.06,.31),(.10,-.20)],ivory,.22,.035,.016)
    tile=box('Video tile',(1.23,1.22,.31),(.67,-.48,.32),dark,.14);tile.rotation_euler.z=-.12
    triangle('Playback',(.68,-.48),.56,.65,yellow,.56)

def edit():
    box('Edit slate',(2.34,1.55,.25),(0,-.12,0),dark,.13)
    for x in [-.83,-.42,0,.42,.83]:
        for y in [-.66,.41]:
            box('Film perforation',(.22,.12,.065),(x,y,.16),gray,.03)
    box('Video frame',(1.60,.70,.09),(0,-.10,.19),purple,.075)
    triangle('Play',(0,-.10),.46,.42,ivory,.26)
    for x in [-.30,.30]:
        curve('Scissor finger loop',circle(x,.78,.22,.44),yellow,.095,True)
    curve('Blade A',[(-.12,.61,.44),(.47,-.34,.44)],ivory,.075)
    curve('Blade B',[(.12,.61,.50),(-.47,-.34,.50)],ivory,.075)
    sphere('Pivot',(0,.26,.55),.10,yellow,(1,1,.45))

def bubble(name,x,y,w,h,z,mat):
    box(name,(w,h,.29),(x,y,z),mat,.16)
    shape(name+' tail',[(x-w*.25,y-h*.46),(x-w*.45,y-h*.78),(x-w*.02,y-h*.34)],mat,z+.04,.075,.04)
def engagement():
    bubble('Violet chat',-.42,.35,1.66,1.1,.03,purple)
    for x in [-.78,-.43,-.08]:sphere('Message dot',(x,.35,.23),.085,white,(1,1,.47))
    bubble('Ivory chat',.58,-.40,1.52,1.04,.34,ivory)
    heart=[]
    for i in range(64):
        t=math.tau*i/64
        heart.append((.58+16*math.sin(t)**3*.025,-.37+(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))*.025))
    shape('Heart',heart,pink,.56,.045,.023)

def messages():
    bubble('Dark chat',-.48,.38,1.66,1.10,.0,dark)
    for x in [-.84,-.48,-.12]:sphere('Chat dot',(x,.38,.20),.09,white,(1,1,.43))
    bubble('Purple chat',.42,-.42,1.65,1.10,.31,purple)
    curve('Reply check',[(.12,-.45,.55),(.34,-.65,.55),(.76,-.22,.55)],yellow,.071)

def workflow():
    for i,(x,y,z,mat) in enumerate([(-.64,.55,0,purple),(.64,.55,.03,dark),(0,-.62,.15,ivory)]):
        box('Workflow node '+str(i),(.99,.83,.27),(x,y,z),mat,.12)
    curve('Top connector',[(-.28,.55,.23),(.28,.55,.23)],yellow,.06)
    curve('Left connector',[(-.64,.13,.23),(-.64,-.27,.23),(-.30,-.47,.23)],lightpurple,.055)
    curve('Right connector',[(.64,.13,.23),(.64,-.27,.23),(.30,-.47,.23)],yellow,.055)
    triangle('Create',(-.64,.55),.45,.47,white,.24)
    for i in range(2):box('Write line',(.46,.075,.05),(.64,.68-i*.24,.22),ivory,.03)
    curve('Complete',[(-.23,-.63,.34),(-.04,-.79,.34),(.30,-.42,.34)],purple,.065)

def link():
    for cx,cy,angle,mat in [(-.45,.36,.65,yellow),(.45,-.36,.65,lightpurple)]:
        pts=[]
        for i in range(80):
            t=math.tau*i/80;x=.67*math.cos(t);y=.32*math.sin(t)
            pts.append((cx+x*math.cos(angle)-y*math.sin(angle),cy+x*math.sin(angle)+y*math.cos(angle),.10))
        curve('Interlocking link',pts,mat,.12,True)

assets={'claude':claude,'instagram':instagram,'izop':izop,'workflow':workflow,'analytics':bars,'calendar':calendar,'document':document,'media':imagevideo,'edit':edit,'engagement':engagement,'messages':messages,'link':link}
# Three-dimensional rotations are rendered at several angles, then
# interpolated/composited in the edit. Each object is modeled in true depth.
angles=[(-5,-22,-8),(-12,-12,-5),(-16,0,-2),(-13,13,3),(-5,22,7),(5,13,5),(11,0,1),(5,-13,-4)]
for name,builder in assets.items():
    assets_dir=OUT/name;assets_dir.mkdir(exist_ok=True)
    if all((assets_dir/f'{i:02}.png').exists() for i in range(len(angles))):continue
    reset();builder()
    parent=bpy.data.objects.new('Icon pivot',None);collection.objects.link(parent)
    for ob in list(collection.objects):
        if ob!=parent:ob.parent=parent
    for i,(pitch,yaw,roll) in enumerate(angles):
        path=assets_dir/f'{i:02}.png'
        if path.exists():continue
        parent.rotation_euler=tuple(math.radians(v) for v in (pitch,yaw,roll))
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
    print('RENDERED',name,flush=True)
print('DONE',flush=True)

# Render distinct object-level animations to complement the spatial
# entrances. Each icon's internal shapes move according to its meaning.
def easing(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

def envelope(u,a,b):
    return easing((u-a)/max(.001,b-a))

def anim_objects(name,u,objects,states):
    for o in objects:
        loc,scale,rot=states[o.name]
        o.location=loc;o.scale=scale;o.rotation_euler=rot
        if o.type=='CURVE':o.data.bevel_factor_end=1.0
    def grow(o,k):
        o.scale=states[o.name][1]*max(.001,k)
    def draw(o,k):
        if o.type=='CURVE':o.data.bevel_factor_end=max(.001,k)
        else:grow(o,k)
    if name=='workflow':
        for o in objects:
            n=o.name
            if n.startswith('Workflow node 0') or n.startswith('Create'):
                grow(o,envelope(u,.0,.27))
            elif n.startswith('Workflow node 1') or n.startswith('Write line'):
                grow(o,envelope(u,.14,.46))
            elif n.startswith('Workflow node 2'):
                grow(o,envelope(u,.42,.74))
            elif n.startswith('Top connector'):draw(o,envelope(u,.25,.58))
            elif 'connector' in n.lower():draw(o,envelope(u,.48,.84))
            elif n.startswith('Complete'):draw(o,envelope(u,.73,.98))
    elif name=='analytics':
        for o in objects:
            n=o.name
            if n.startswith('Chart bar'):
                idx=int(n[-1]);k=envelope(u,.05+idx*.12,.47+idx*.14)
                loc,scale,_=states[n]
                o.scale.y=scale.y*max(.001,k)
                o.location.y=-.69+(loc.y+.69)*k
            elif n.startswith('Rising line'):draw(o,envelope(u,.36,.84))
            elif n.startswith('Arrow head'):draw(o,envelope(u,.77,.98))
    elif name=='calendar':
        for i,o in enumerate([x for x in objects if x.name.startswith('Date')]):
            grow(o,envelope(u,.08+i*.038,.36+i*.038))
        for o in objects:
            if o.name.startswith('Check'):draw(o,envelope(u,.68,.94))
    elif name=='document':
        for i,o in enumerate([x for x in objects if x.name.startswith('Writing line')]):
            k=envelope(u,.08+i*.12,.30+i*.12)
            left=states[o.name][0].x-o.dimensions.x/2
            o.scale.x=states[o.name][1].x*max(.001,k)
            o.location.x=left+(states[o.name][0].x-left)*k
        for o in objects:
            if o.name.startswith('Gold pen') or o.name.startswith('Pen nib'):
                k=envelope(u,.0,.28)
                o.location.x+=.42*(1-k)+.075*math.sin(u*math.pi*4)*(1-envelope(u,.7,1))
                o.location.y+=.28*(1-k)
    elif name=='media':
        for o in objects:
            if o.name.startswith(('Photo','Mountain','Sun')):
                k=envelope(u,0,.51);o.location.x-=.65*(1-k);grow(o,.77+.23*k)
            else:
                k=envelope(u,.28,.83);o.location.x+=.76*(1-k);o.location.y-=.27*(1-k);grow(o,.5+.5*k)
    elif name=='edit':
        for o in objects:
            if o.name.startswith(('Scissor','Blade','Pivot')):
                k=envelope(u,.15,.59);grow(o,k)
                if o.name.startswith('Blade A'):o.rotation_euler.z+=.28*math.sin(math.pi*u)
                if o.name.startswith('Blade B'):o.rotation_euler.z-=.28*math.sin(math.pi*u)
    elif name in ('engagement','messages'):
        for o in objects:
            n=o.name
            first=n.startswith(('Violet chat','Dark chat','Message dot','Chat dot'))
            k=envelope(u,.03 if first else .29,.38 if first else .72)
            if n.startswith(('Heart','Reply check')):k=envelope(u,.65,.98)
            grow(o,k)
            if not first:o.location.y-=.30*(1-k)

scene.cycles.samples=20
for name in ['workflow','analytics','calendar','document','media','edit','engagement','messages']:
    out=OUT/(name+'_action');out.mkdir(exist_ok=True)
    if all((out/f'{i:02}.png').exists() for i in range(14)):continue
    reset();assets[name]()
    objects=list(collection.objects)
    states={o.name:(o.location.copy(),o.scale.copy(),o.rotation_euler.copy()) for o in objects}
    pivot=bpy.data.objects.new('Action pivot',None);collection.objects.link(pivot)
    for o in objects:o.parent=pivot
    for i in range(14):
        dest=out/f'{i:02}.png'
        if dest.exists():continue
        u=i/13
        anim_objects(name,u,objects,states)
        pivot.rotation_euler=(math.radians(-9+4*math.sin(math.pi*u)),math.radians(-22+32*easing(u)),math.radians(-7+8*easing(u)))
        scene.render.filepath=str(dest)
        bpy.ops.render.render(write_still=True)
    print('ACTION RENDERED',name,flush=True)
