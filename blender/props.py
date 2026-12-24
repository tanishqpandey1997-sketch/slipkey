"""Four props for Slipkey, one per layer. blender -b -P props.py -- <camera|lock|handset|shell|group> w h samples out [frames]"""
import os,sys
D0=os.path.dirname(os.path.abspath(__file__)); _p=open(os.path.join(D0,'phone.py')).read(); __file__=os.path.join(D0,'phone.py')
exec(compile(_p[:_p.index("n,w,h,spl,out=A[0]")],'phone.py','exec'))
from mathutils import Matrix
N='#02093a'; BLUE='#0075de'; GOLD='#ffb110'; RED='#e8472b'
def lathe(name,prof,n=128): return loft(name,[[(max(r,.001)*math.cos(2*math.pi*i/n),max(r,.001)*math.sin(2*math.pi*i/n),z) for i in range(n)] for r,z in prof],sharp=32)
def rnd(r,z0,z1,f=.12,k=7):
    """rounded cylinder outline"""
    return [(r-f*(1-math.sin(math.pi/2*i/k)),z0+f*(1-math.cos(math.pi/2*i/k))) for i in range(k+1)]+[(r-f*(1-math.cos(math.pi/2*i/k)),z1-f+f*math.sin(math.pi/2*i/k)) for i in range(k+1)]
def tube(name,pts,r,m,cyc=False,rad=None):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=14; c.resolution_u=20; c.use_fill_caps=True
    s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=4; s.use_cyclic_u=cyc
    for i,(q,p) in enumerate(zip(s.points,pts)): q.co=(*p,1); q.radius=rad[i] if rad else 1
    o=bpy.data.objects.new(name,c); S.collection.objects.link(o); c.materials.append(m); return o
def text(t,size,m,ext=.03,bev=.012,font=None):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=3
    if font: c.font=bpy.data.fonts.load(font)
    o=bpy.data.objects.new('t',c); S.collection.objects.link(o); c.materials.append(m); return o
def root(n,obs):
    r=bpy.data.objects.new(n,None); S.collection.objects.link(r)
    for o in obs: o.parent=r
    return r
def at(o,x=0,y=0,z=0,rx=0,ry=0,rz=0): o.location=(x,y,z); o.rotation_euler=[math.radians(a) for a in(rx,ry,rz)]; return o
FB='/System/Library/Fonts/Supplemental/Arial Bold.ttf'; FM='/System/Library/Fonts/Menlo.ttc'
def camera():
    k=mat('camb','#121318',.34,coat=.3,bev=0,grain=.05); rim=mat('rim','#24262c',.22,metal=1,bev=0); g=mat('gold',GOLD,.25,metal=.0,coat=1,bev=0); gl=mat('lens','#05071c',.02,coat=1,bev=0,spec=.9); gl2=mat('lens2','#1a2a9c',.05,coat=1,bev=0,emit='#1233d8'); bl=mat('blk','#020203',.5,bev=0); red=mat('rec',RED,.3,bev=0,emit='#ff3a1a')
    o=[]; b=_block('cb',11,8,4.6,1.5,.45); setm(b,k); o.append(b)
    for r0,z0,z1,m in((3.35,4.5,5.3,rim),(3.15,5.2,6.6,k),(3.25,6.5,6.95,g)): c=lathe('r',rnd(r0,z0,z1)); setm(c,m); o.append(c)
    c=lathe('hood',[(3.1,6.9),(3.1,8.15),(3.02,8.22),(2.86,8.22),(2.8,8.15),(2.35,7.1),(2.3,7.0)]); setm(c,bl); o.append(c)
    R=5.2; c=lathe('front',[(2.36*math.sin(math.pi/2*i/12),7.32+.10*math.cos(math.pi/2*i/12)) for i in range(12,-1,-1)]); setm(c,gl); o.append(c)
    c=lathe('iris',rnd(1.5,7.38,7.56,.06)); setm(c,gl2); o.append(c); c=lathe('pup',rnd(.72,7.5,7.66,.05)); setm(c,bl); o.append(c)
    c=lathe('led',rnd(.24,4.5,4.72,.08)); setm(c,red); o.append(at(c,4.5,3.0)); c=lathe('btn',rnd(.75,0,.6,.1)); setm(c,g); o.append(at(c,-3.5,4.4,2.3,-90))
    return root('camera',o)
def lock():
    b=mat('lb',BLUE,.24,coat=.8,bev=0); st=mat('steel','#d5d8de',.16,metal=1,bev=0); wh=mat('wheel','#f4f2ee',.35,coat=.4,bev=0); ink=mat('ink','#0b0d1f',.5,bev=0); bl=mat('slot','#020a2c',.6,bev=0); o=[]
    c=_block('b',9.4,8.6,4.4,1.9,.55,z=-2.2,steps=10); setm(c,b); o.append(c)
    s=_block('slot',7.9,2.9,.12,.6,.04,z=2.16); setm(s,bl); o.append(at(s,0,-.4))
    for i,d in enumerate('1568'):
        x=(i-1.5)*1.92; w=lathe('w',rnd(1.75,-.80,.80,.14)); setm(w,wh); o.append(at(w,x,-.4,1.05,0,90))
        for j,a in((0,0),(1,40),(-1,-40)):
            t=text(str((int(d)+j)%10),1.35,ink,.012,.0,FB); r=1.76; an=math.radians(a); o.append(at(t,x,-.4-r*math.sin(an),1.05+r*math.cos(an),a,0,0))
    p=[(-2.75,3.4,0),(-2.75,5.0,0),(-2.75,6.6,0)]+[(2.75*math.cos(math.pi*(1-i/8)),6.8+2.75*math.sin(math.pi*i/8),0) for i in range(9)]+[(2.75,6.6,0),(2.75,5.0,0),(2.75,3.4,0)]
    o.append(tube('sh',p,.72,st)); return root('lock',o)
def handset():
    r=mat('hs',RED,.26,coat=.8,bev=0); dk=mat('hd','#17181d',.5,bev=0); g=mat('hg',GOLD,.25,coat=1,bev=0); o=[]
    P=[(-5.6,0,.4),(-5.5,0,1.7),(-4.4,0,2.9),(-2.4,0,3.5),(0,0,3.7),(2.4,0,3.5),(4.4,0,2.9),(5.5,0,1.7),(5.6,0,.4)]; h=tube('h',P,1.12,r,rad=[1.25,1.25,1.15,1,.95,1,1.15,1.25,1.25]); o.append(h)
    for sx in(-1,1):
        c=lathe('cup',rnd(2.25,-1.35,.75,.55,10)); setm(c,r); o.append(at(c,sx*5.5,0,0,0,sx*-10)); d=lathe('cupd',rnd(1.72,-1.44,-1.2,.08)); setm(d,dk); d.parent=c
        for q,n in((0,1),(.55,6),(1.12,12)):
            for i in range(n):
                a=2*math.pi*i/n; e=lathe('ho',rnd(.13,-1.49,-1.4,.03),64); setm(e,g); e.parent=c; e.location=(q*math.cos(a),q*math.sin(a),0)
    n=150; turns=12; p=[]
    for i in range(n*2):
        t=i/(n*2-1); a=2*math.pi*turns*t; bx=6.9+4.4*t; bz=.2-3.0*math.sin(math.pi*t*.9)*.9; p.append((bx,.62*math.cos(a),bz+.62*math.sin(a)))
    o.append(tube('cord',[(5.9,0,1.0),(6.5,0,.6)]+p,.17,dk)); return root('handset',o)
def shell():
    n=mat('sh',N,.22,coat=.7,bev=0); tp=mat('tp','#17237a',.3,coat=.6,bev=0); g=mat('sg',GOLD,.25,coat=1,bev=0); w=mat('sw','#e9edff',.35,bev=0); r=mat('sr',RED,.3,coat=1,bev=0); o=[]
    b=_block('b',13,9.2,1.3,1.3,.32); setm(b,n); o.append(b); t=_block('bar',12.2,1.35,.16,.62,.06,z=1.26); setm(t,tp); o.append(at(t,0,3.45))
    for i,m in enumerate((r,g,w)): c=lathe('d',rnd(.32,1.36,1.62,.1)); setm(c,m); o.append(at(c,-5.3+i*.95,3.45))
    c=tube('gt',[(-4.7,1.3,1.75),(-4.7,1.3,1.75),(-2.6,-.4,1.75),(-2.6,-.4,1.75),(-2.6,-.4,1.75),(-4.7,-2.1,1.75),(-4.7,-2.1,1.75)],.48,g); o.append(c)
    c=_block('u',4.0,.92,.92,.44,.3,z=1.28); setm(c,g); o.append(at(c,.7,-2.05)); return root('shell',o)
B={'camera':camera,'lock':lock,'handset':handset,'shell':shell}
POSE={'camera':dict(z=5.6,rx=78,rz=-32),'lock':dict(z=4.9,rx=80,rz=22,y=0),'handset':dict(z=6.4,rx=-48,ry=-20,rz=-12),'shell':dict(z=5.6,rx=66,rz=28)}
def show(n,a=0):
    r=B[n](); p=dict(POSE[n]); p['rz']+=a; at(r,**p); return r
def main(n,w,h,spl,out,fr):
    setup(w,h,spl); S.cycles.max_bounces=5; S.cycles.denoising_use_gpu=True
    if n=='group':
        P=phone('',img('l1')); stand(P,0,0,H/2+.02,yaw=-10,pitch=85); lights(); floor(PAPER,.5)
        for k,x,y,z,s,rz in(('camera',-12.6,2,9.6,.62,14),('lock',-9.2,-4,3.2,.62,16),('handset',12.0,1,10.6,.60,-10),('shell',10.6,-4,3.9,.55,-46)):
            r=show(k); r.scale=(s,)*3; r.location=(x,y,z); r.rotation_euler.z+=math.radians(rz if k!='shell' else rz)
        cam((0,-60,9.5),(0,0,7.4),58,f=6.3); S.render.filepath=out; bpy.ops.render.render(write_still=True); return
    r=show(n)
    if n=='lock': r.scale=(.68,)*3; r.location.z=4.3
    if n=='handset': r.scale=(.76,)*3; r.location.x=-.2; r.location.z=5.6
    lights(); floor(PAPER,.5); cam((0,-52,10),(0 if n!='handset' else 1.2,0,6.0),88,f=5.6)
    if not fr: S.render.filepath=out; bpy.ops.render.render(write_still=True); return
    for m in bpy.data.materials:
        for q in [q for q in m.node_tree.nodes if q.type=='BEVEL']: m.node_tree.nodes.remove(q)
    os.makedirs(out,exist_ok=True); z0,a0=r.location.z,r.rotation_euler.z
    for f in range(fr):
        t=2*math.pi*f/fr; r.location.z=z0+.22*math.sin(t); r.rotation_euler.z=a0+math.radians(13)*math.sin(t); fp=os.path.join(out,'%04d.png'%f)
        if not os.path.exists(fp): S.render.filepath=fp; bpy.ops.render.render(write_still=True)
def strip():
    for m in bpy.data.materials:
        for q in [q for q in m.node_tree.nodes if q.type=='BEVEL']: m.node_tree.nodes.remove(q)
SETS={'wide':dict(phone=(0,0,-10),cam=((0,-60,12.6),(0,0,12.2),44),items=(('camera',-15.6,2.5,11.2,.80,10),('lock',-10.2,-4,4.4,.80,12),('handset',14.2,1.5,12.0,.80,-6),('shell',12.4,-4,4.9,.74,-46))),
 'tall':dict(phone=(0,0,-10),cam=((0,-60,18.0),(0,0,17.6),108),items=(('camera',-5.3,4,17.4,.52,12),('lock',-5.9,-5,2.6,.50,14),('handset',5.0,4,18.4,.50,-8),('shell',5.6,-5,2.9,.46,-46)))}
def film(w,h,spl,out,step,off,end):
    """6 s at 24 fps: phone shuffles its keys, props float round it. Loops."""
    setup(w,h,spl); S.cycles.max_bounces=4; S.cycles.denoising_use_gpu=True; S.cycles.denoising_prefilter='FAST'; S.cycles.use_adaptive_sampling=False; os.makedirs(out,exist_ok=True)
    c=SETS['tall' if h>w else 'wide']; P=phone('',img('a0000')); lights(); floor(PAPER,.5); cam(*c['cam'],f=9); node=[q for q in P['mat'].node_tree.nodes if q.type=='TEX_IMAGE'][0]; it=[]
    for i,(k,x,y,z,q,rz) in enumerate(c['items']): o=show(k); o.scale=(q,)*3; o.rotation_euler.z+=math.radians(rz); it.append((o,x,y,z,o.rotation_euler.copy(),i*1.7))
    strip()
    for f in range(off,end,step):
        fp=os.path.join(out,'%04d.png'%f)
        if os.path.exists(fp): continue
        old=node.image; node.image=bpy.data.images.load(img('a%04d'%f)); bpy.data.images.remove(old); t=2*math.pi*f/144
        stand(P,0,0,H/2+.02,yaw=c['phone'][2]+6*math.sin(t),pitch=85)
        for o,x,y,z,e,ph in it: o.location=(x,y,z+.38*math.sin(t+ph)); o.rotation_euler=(e.x+math.radians(3)*math.sin(t+ph+1),e.y,e.z+math.radians(9)*math.sin(t+ph))
        S.render.filepath=fp; bpy.ops.render.render(write_still=True)
if A[0]=='film': film(int(A[1]),int(A[2]),int(A[3]),os.path.abspath(A[4]),int(A[5]),int(A[6]),int(A[7]))
else: main(A[0],int(A[1]),int(A[2]),int(A[3]),os.path.abspath(A[4]),int(A[5]) if len(A)>5 else 0)
