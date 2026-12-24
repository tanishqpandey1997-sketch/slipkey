"""Black glass phone for Veil. 1 unit = 1 cm. blender -b -P phone.py -- <scene> w h samples out [step offset]"""
import os,sys
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.join(HERE,'pad.py')
_t=open(SRC).read(); _A=sys.argv[sys.argv.index('--')+1:]; sys.argv=sys.argv[:sys.argv.index('--')+1]+_A[:5]
__file__=SRC; exec(compile(_t[:_t.index("WAYS['sky']=")],SRC,'exec')); A=_A; HERE=os.path.dirname(SRC)
W,H,T=7.2,15.0,.80; R=1.22
def ring(w,h,r,z): return [(x,y,z) for x,y in rr(w,h,r,24)]
def slab(name,w,h,r,prof): return loft(name,[ring(w-2*d,h-2*d,max(r-d,.02),z) for d,z in prof],sharp=30)
def smat(img):
    m=screen_mat(img); p=m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=.04; p.inputs['Emission Strength'].default_value=1.5; p.inputs['Specular IOR Level'].default_value=.3; return m
def phone(tag,img):
    root=bpy.data.objects.new('ph'+tag,None); S.collection.objects.link(root); P={'root':root}
    fr=mat('frame','#3a3b3f',.27,metal=1,bev=0); gl=mat('glass','#030304',.05,coat=1,bev=0,spec=.6); lens=mat('lens','#020308',.02,coat=1,bev=0); band=mat('band','#1b1b1e',.5,bev=0)
    c=.10; pr=[(.16,.0),(.07,.03)]+[(c*(1-math.sin(math.pi*i/14)),.05+(T-.10)*i/14) for i in range(15)]+[(.07,T-.03),(.14,T-.005)]
    P['frame']=slab('frame'+tag,W,H,R,pr); setm(P['frame'],fr)
    g=[(.13,T-.02),(.13,T+.01)]+[(.13+.07*(1-math.cos(math.pi/2*i/7)),T+.01+.05*math.sin(math.pi/2*i/7)) for i in range(1,8)]
    P['glass']=slab('glass'+tag,W,H,R,g); setm(P['glass'],gl)
    P['screen']=slab('screen'+tag,W-.50,H-.50,R-.25,[(0,T+.055),(0,T+.0625)]); P['mat']=smat(img); setm(P['screen'],P['mat'])
    # side buttons, right edge and left edge
    for x,y,l in ((W/2-.02,2.6,1.9),(-W/2+.02,4.0,.62),(-W/2+.02,2.6,1.15),(-W/2+.02,1.1,1.15)):
        b=_block('btn',.10,l,.34,.045,.03,z=T/2-.17); setm(b,fr); b.location=(x,y,0); P['b%s%s'%(x,y)]=b
    for o in list(P.values()):
        if hasattr(o,'type') and o is not root: o.parent=root
    return P
def stand(P,x=0,y=0,z=0,yaw=0,pitch=90,roll=0):
    from mathutils import Matrix
    r=P['root']; M=Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Rotation(math.radians(roll),4,'Y')@Matrix.Rotation(math.radians(pitch),4,'X'); r.matrix_world=Matrix.Translation((x,y,z))@M
def lights(k=1):
    world(.62*k); area((-19,-9,14),(0,0,7),5,1300*k,'#fff4e8',sy=46); area((19,-4,13),(0,0,8),3,900*k,'#e9f1ff',sy=18); area((2,14,24),(0,2,6),16,1300*k,sy=4); area((-9,-26,3),(0,0,6),5,240*k); bpy.data.objects[max((o.name for o in S.objects if o.type=='LIGHT'),key=lambda n:-S.objects[n].location.y)].visible_glossy=False  # it showed as a pale square on the phone glass
PAPER='#f6f5f4'
def img(n): return os.path.join(HERE,'screens',n+'.png')
def scene(n,w,h):
    tall=h>w
    if n in('hero','anim'):
        P=phone('',img('l1' if n=='hero' else 'a0000')); stand(P,0,0,H/2+.02,yaw=-24,pitch=84); floor(PAPER,.5); lights(); cam((0,-52,8.6),(0,0,7.5 if not tall else 9.6),63 if not tall else 150,f=5.6); return P
    if n=='trio':
        for i in range(3): P=phone(str(i),img('t%d'%i)); q=P['mat'].node_tree.nodes['Principled BSDF'].inputs; q['Specular IOR Level'].default_value=0; q['Coat Weight'].default_value=0; stand(P,(i-1)*9.4,abs(i-1)*-.2,H/2+.02,yaw=-12,pitch=86)
        floor(PAPER,.5); lights(); c=cam((0,-60,8.8),(0,0,7.3),66,f=8)
        from bpy_extras.object_utils import world_to_camera_view as w2c; bpy.context.view_layer.update()
        print('LABELS',[round(w2c(S,S.camera,Vector(((i-1)*9.4,-1,0))).x*100,1) for i in range(3)]); return
    if n=='close':
        P=phone('',img('l2')); stand(P,0,0,1.2,yaw=-16,pitch=9); floor(PAPER,.5); lights(.9); cam((5,-19,8.5),(.5,-1.0,1.3),66,f=2.8,focus=(-.6,-3.4,1.8)); return
def anim(w,h,spl,out,step,off):
    """6 s at 24 fps: the keys glide to a new place three times while the phone sways once"""
    setup(w,h,spl); S.cycles.max_bounces=4; S.cycles.denoising_use_gpu=True; S.cycles.denoising_prefilter='FAST'; S.cycles.use_adaptive_sampling=False; os.makedirs(out,exist_ok=True)
    P=scene('anim',w,h); node=[q for q in P['mat'].node_tree.nodes if q.type=='TEX_IMAGE'][0]
    for m in bpy.data.materials:
        nt=m.node_tree
        for q in [q for q in nt.nodes if q.type=='BEVEL']: nt.nodes.remove(q)
    for f in range(off,144,step):
        fp=os.path.join(out,'%04d.png'%f)
        if os.path.exists(fp): continue
        old=node.image; node.image=bpy.data.images.load(img('a%04d'%f)); bpy.data.images.remove(old)
        s=math.sin(2*math.pi*f/144); stand(P,0,0,H/2+.02,yaw=-24+7*s,pitch=84)
        S.render.filepath=fp; bpy.ops.render.render(write_still=True)
n,w,h,spl,out=A[0],int(A[1]),int(A[2]),int(A[3]),os.path.abspath(A[4])
if n=='anim': anim(w,h,spl,out,int(A[5]) if len(A)>5 else 1,int(A[6]) if len(A)>6 else 0)
else: setup(w,h,spl); scene(n,w,h); S.render.filepath=out; bpy.ops.render.render(write_still=True)
