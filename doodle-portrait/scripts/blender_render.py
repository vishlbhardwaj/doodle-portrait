"""Same drawing, real Blender Grease Pencil. blender -b --factory-startup --python-exit-code 1 --python blender_render.py -- portrait.json outdir frames:<part>/<parts> | still:<t> | blend"""
import bpy, math, os, sys
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from draw import *
U=.01
def rgb(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def flush(B,d,m,sc):
        assert len(d.strokes)==0; d.add_strokes([len(b[0]) for b in B])
        def put(name,typ,dom,key,arr):
            a=d.attributes.get(name) or d.attributes.new(name,typ,dom); a.data.foreach_set(key,arr)
        P=np.array([p for b in B for p in b[0]],np.float32); V=np.zeros((len(P),3),np.float32)
        V[:,0]=((P[:,0]-100)*sc)*U; V[:,2]=(-(P[:,1]-100)*sc)*U
        put('position','FLOAT_VECTOR','POINT','vector',V.ravel())
        put('radius','FLOAT','POINT','value',np.array([r for b in B for r in b[2]],np.float32)*sc*U)
        put('opacity','FLOAT','POINT','value',np.array([o for b in B for o in b[3]],np.float32))
        F=[b[1][0]=='F' or b[1]=='paper#' for b in B]
        put('material_index','INT','CURVE','value',np.array([m[b[1]] for b in B],np.int32))
        put('cyclic','BOOLEAN','CURVE','value',np.array([b[4] for b in B],bool))
        put('fill_id','INT','CURVE','value',np.array([n+1 if f else 0 for n,f in enumerate(F)],np.int32))
        put('fill_opacity','FLOAT','CURVE','value',np.ones(len(B),np.float32)); put('hide_stroke','BOOLEAN','CURVE','value',np.array(F,bool))
        d.tag_positions_changed()
# ---------- scene
def grain(name,cover,seed,w=1024,h=128):
    """wax on toothy paper: alpha noise, denser in the core of the line, dry at the edges"""
    g=np.random.default_rng(seed); n=np.zeros((h,w))
    for f,a in ((8,.3),(16,.5),(32,.2)):
        z=g.random((h//f+2,w//f+2)); n+=a*np.kron(z,np.ones((f,f)))[:h,:w]
    n=(n-n.mean())/n.std(); y=np.abs(np.linspace(-1,1,h))[:,None]
    al=np.clip((cover-1.5*y**2.6-n*.85)*3.2+.5,0,1); px=np.ones((h,w,4),np.float32); px[...,3]=al
    im=bpy.data.images.new(name,w,h,alpha=True); im.pixels.foreach_set(px.ravel()); im.pack(); return im
def scene(res,cols,ortho,bg='#FFFFFF',wax=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
    S.render.engine='BLENDER_EEVEE'; S.view_settings.view_transform='Standard'
    S.render.resolution_x,S.render.resolution_y=res; S.render.film_transparent=False
    w=bpy.data.worlds.new('paper'); S.world=w
    w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=rgb(bg)
    c=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',c); S.collection.objects.link(co); S.camera=co
    c.type='ORTHO'; c.ortho_scale=ortho*U; co.location=(0,-10,0); co.rotation_euler=(math.pi/2,0,0)
    gp=bpy.data.grease_pencils.new('tools'); ob=bpy.data.objects.new('tools',gp); S.collection.objects.link(ob)
    gI,gS=grain('wax',1.75,3),grain('wax soft',.8,9); mats={}
    gT=grain('tooth',-1.45,21) if wax else None
    def mk(k,**a):
        m=bpy.data.materials.new(k); bpy.data.materials.create_gpencil_data(m); g=m.grease_pencil
        for x,v in a.items(): setattr(g,x,v)
        gp.materials.append(m); mats[k]=len(gp.materials)-1
    mk('paper#',show_stroke=False,show_fill=True,fill_color=(1,1,1,1))
    for k,h in cols.items():
        soft=not wax and k not in('ink','white')
        mk('L'+k,color=rgb(h),stroke_style='TEXTURE',stroke_image=gS if soft else gI,mix_stroke_factor=1.0,pixel_size=130)
        mk('F'+k,show_stroke=False,show_fill=True,fill_color=rgb(h))
    if wax: mk('tooth',color=rgb(bg),stroke_style='TEXTURE',stroke_image=gT,mix_stroke_factor=1.0,pixel_size=130)
    L=gp.layers.new('drawing'); L.use_lights=False
    return S,gp,L,mats

# ---------- run
a=sys.argv[sys.argv.index('--')+1:]; out,size,what=a[0],int(a[1]),a[2]; Js=[json.load(open(p)) for p in a[3:]]
def stage():
    B,units=sheet(Js,0); cols={}
    for f in range(0,N,4): cols.update({m[1:]:m[1:] for _,m,*_ in sheet(Js,f/N,f)[0] if m not in('tooth','paper#')})
    return scene((size,size),cols,units,'#FFFFFF',True)
def put(gp,L,m,f):
    B,_=sheet(Js,f/N,f); flush([([(x,y+DY) for x,y in b[0]],*b[1:]) for b in B],L.frames.new(1+2*f).drawing,m,SCALE)
S,gp,L,m=stage(); S.render.image_settings.color_mode='RGB'
if what.startswith('frames:'):
    p,q=map(int,what[7:].split('/'))
    for f in range(p,N,q): put(gp,L,m,f)
    for f in range(p,N,q): S.frame_set(1+2*f); S.render.filepath=f'{out}/{f:02d}.png'; bpy.ops.render.render(write_still=True)
else:
    S.render.fps=24; S.frame_start=1; S.frame_end=N*2; S.sync_mode='FRAME_DROP'
    for f in range(N): put(gp,L,m,f)
    bpy.ops.wm.save_as_mainfile(filepath=what[6:])
