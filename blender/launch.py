"""3D shots of the Slipkey launch video, 24 fps. blender -b -P launch.py -- <s1|s23|s4|s5> w h samples outdir <first> <last+1> [step]
Also writes <outdir>/track-<shot>.json: where the pupil / cursor sits on screen, so the page can open the next shot inside it."""
import os,sys,json
D0=os.path.dirname(os.path.abspath(__file__)); _p=open(os.path.join(D0,'props.py')).read(); __file__=os.path.join(D0,'props.py')
exec(compile(_p[:_p.index("def main(n,w,h")],'props.py','exec'))
from mathutils import Matrix,Vector,Quaternion
from bpy_extras.object_utils import world_to_camera_view as w2c
FPS=24
FI='/System/Library/Fonts/HelveticaNeue.ttc'
def strip():
    for m in bpy.data.materials:
        if m.node_tree:
            for q in [q for q in m.node_tree.nodes if q.type=='BEVEL']: m.node_tree.nodes.remove(q)
def cl(x,a=0,b=1): return max(a,min(b,x))
def p01(t,a,b): return cl((t-a)/(b-a))
def io(x): return x*x*x*(x*(6*x-15)+10)
def out(x): return 1-(1-x)**4
def inn(x): return x**3
def lerp(a,b,k): return a+(b-a)*k
def aim(pos,to,up=(0,0,1)): return Vector(pos),Vector(to),Vector(up).normalized()
def mix(a,b,k): return a[0].lerp(b[0],k),a[1].lerp(b[1],k),a[2].lerp(b[2],k).normalized()
def dive(a,b,e):
    # an even zoom: the distance shrinks by the same share every frame, so nothing lurches at the end
    d0=(a[0]-b[1]).length; r=(b[0]-b[1]).length/d0; k=(1-r**e)/(1-r); m=mix(a,b,k); q=io(min(1,e*1.6)); return m[0],a[1].lerp(b[1],q),a[2].lerp(b[2],q).normalized()
def quat(p):
    z=(p[0]-p[1]).normalized(); x=p[2].cross(z).normalized(); y=z.cross(x); return Matrix((x,y,z)).transposed().to_quaternion()
C=None
def shoot(pose,lens=72,focus=None,f=5.6):
    C.location=pose[0]; C.rotation_mode='QUATERNION'; C.rotation_quaternion=quat(pose); C.data.lens=lens; d=C.data.dof; d.use_dof=bool(focus is not None)
    if focus is not None: d.aperture_fstop=f; d.focus_distance=max(.2,(Vector(focus)-pose[0]).length)
def upd(): bpy.context.view_layer.update()
def kid(r,n): return [o for o in r.children_recursive if o.name.split('.')[0]==n]
def mcol(m,c): m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=c
def mixc(a,b,k): A,B_=hexc(a),hexc(b); return tuple(lerp(x,y,k) for x,y in zip(A,B_))
def base():
    global C
    lights(); fl=floor(PAPER,.85); fl.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.06; cam((0,-52,10),(0,0,6),72); C=S.camera; C.data.clip_start=.02
TRACK={}
def scr(p): q=w2c(S,C,Vector(p)); return q.x,1-q.y
# ---- shot 1: the eye finds us, then we go through its pupil
def s1():
    r=camera(); base(); iris=[(o,o.location.copy()) for o in kid(r,'iris')+kid(r,'pup')]; pup=kid(r,'pup')[0]
    def at_(t):
        at(r,0,0,5.6+.12*math.sin(t*1.6),78,0,lerp(-46,-20,io(p01(t,0,3)))); lx=[(-.9,.35),(.8,.5),(0,0)]; k1=io(p01(t,.35,.7)); k2=io(p01(t,1.15,1.5)); x=lerp(lerp(lx[0][0],lx[1][0],k1),0,k2); y=lerp(lerp(lx[0][1],lx[1][1],k1),0,k2)
        for o,l in iris: o.location=l+Vector((x*.62,y*.62,0))
        s=1+.35*math.exp(-((t-1.6)/.12)**2)-.12*math.sin(t*3); pup.scale=(s,s,1); upd(); M=r.matrix_world; eye=M@Vector((0,0,7.66)); up=M.to_3x3()@Vector((0,1,0))
        A=aim(M@Vector((.3,-.2,14.0)),eye,up); H=aim((-3.5,-48,8.5),(-.6,0,4.9)); Z=aim(M@Vector((0,0,7.66+1.95)),eye,up)
        a=mix(A,H,out(p01(t,-.1,2.5))); po=dive(a,Z,p01(t,1.72,3.0)**1.7); shoot(po,72,eye,4.5 if t<2.2 else 11); upd()
        c=scr(M@Vector((0,0,7.66))); e=scr(M@Vector((.70*s,0,7.66))); g=scr(M@Vector((0,.70*s,7.66))); asp=S.render.resolution_y/S.render.resolution_x
        TRACK[round(t*FPS)]=[c[0],c[1],math.hypot(e[0]-c[0],(e[1]-c[1])*asp),math.hypot(g[0]-c[0],(g[1]-c[1])*asp)]
    return at_
# ---- shots 2 and 3: wheels stop, the lock opens, we fly through its loop to the handset
def s23():
    L=lock(); ink=None
    for o in [o for o in L.children if o.type=='FONT']: ink=o.data.materials[0]; bpy.data.objects.remove(o)
    ws=kid(L,'w'); W4=[]
    for i,w in enumerate(ws):
        e=bpy.data.objects.new('wh%d'%i,None); S.collection.objects.link(e); e.parent=L; e.location=((i-1.5)*1.92,-.4,1.05); w.parent=e; w.location=(0,0,0)
        for d in range(10):
            q=math.radians(36*d); t=text(str(d),1.2,ink,.012,.0,FB); t.parent=e; at(t,0,-1.76*math.sin(q),1.76*math.cos(q),36*d)
        W4.append(e)
    sh=kid(L,'sh')[0]; Hs=handset(); Hs.scale=(.76,)*3; base(); cups=[o for o in Hs.children if o.name.startswith('cup')]; cup=max(cups,key=lambda o:o.location.x); face=[o for o in cup.children if o.name.startswith('cupd')][0]
    ho=[o for o in cup.children if o.name.startswith('ho')]; row=sorted([o for o in ho if abs(o.location.y)<.02 and abs(o.location.x)<.7],key=lambda o:o.location.x); rest=[o for o in Hs.children_recursive if o.name.startswith('ho') and o not in row]
    rc=[]
    for o,c in zip(row,(RED,GOLD,'#e9edff')): m=mat('row',GOLD,.3,coat=1,bev=0); setm(o,m); rc.append((m,c))
    fm=mat('face','#17181d',.45,bev=0); setm(face,fm); code=[1,5,6,8]; stop=[3.75,4.05,4.35,4.65]
    def at_(t):
        for q in L.children_recursive: q.hide_render=t>5.8
        o_=io(p01(t,4.8,5.15)); at(L,0,-20,4.9+.1*math.sin(t*2),lerp(80,90,io(p01(t,4.6,5.6))),0,lerp(26,0,io(p01(t,2.6,5.5)))); sh.location.y=.8*o_
        for e,d,s in zip(W4,code,stop):
            u=p01(t,s-1.6,s); e.rotation_euler.x=math.radians(-36*d-360*3.2*(1-u)**2.4) if u>0 else math.radians(-36*d-360*3.2-(s-1.6-t)*900)
        talk=p01(t,6.6,6.8)*(1-p01(t,7.75,7.95)); q=.5+.5*math.sin(t*19)*math.sin(t*7.3); at(Hs,-.4,13,7.2+.15*math.sin(t*1.7),lerp(-20,-50,io(p01(t,5.4,7.4))),lerp(-34,-14,io(p01(t,5.4,8))),lerp(-34,-8,io(p01(t,5.4,8))))
        k3=io(p01(t,8.25,8.95))
        for o in rest: d=math.hypot(o.location.x,o.location.y); s=1+talk*.55*q*math.exp(-((d-.55*(1+q))/.7)**2); s*=1-k3; o.scale=(max(s,.001),)*2+(1,)
        for o,(m,c) in zip(row,rc): s=lerp(1+talk*.5*q,1.425,k3); o.scale=(s,s,1); mcol(m,mixc(GOLD,c,k3))
        mcol(fm,mixc('#17181d','#17237a',k3)); upd(); ML=L.matrix_world; hole=ML@Vector((0,6.9,0)); MH=cup.matrix_world
        ctr=MH@Vector((0,0,-1.45)); up=MH.to_3x3()@Vector((0,-1,0)); 
        if up.z<0: up=-up
        A=aim((-7,-98,11),(0,-20,6.0)); B1=aim((0,-84,9.0),(0,-20,6.3)); thr=aim(hole+Vector((0,-1.2,0)),(0,13,7.6)); G=aim((-2.2,-19.4,9.0),(.2,13,5.9)); G2=aim((1.8,-17.4,7.4),(.3,13,5.7)); Z=aim(MH@Vector((0,0,-1.45-2.6)),ctr,up)
        po=mix(A,B1,out(p01(t,2.4,5.4))*.999); k=p01(t,4.75,5.8); po=mix(po,thr,inn(k)*1.0 if k<1 else 1)
        if t>5.8: po=mix(thr,mix(G,G2,p01(t,5.8,8.9)),out(p01(t,5.8,7.4)))
        z=io(p01(t,7.7,9.0)); po=mix(po,Z,z); foc=lerp(0,1,p01(t,5.3,5.8)); fo=Vector((0,-22,6)).lerp(Vector((0,12,7)),foc); fo=fo.lerp(ctr,z); shoot(po,72,fo,lerp(4.5,16,z))
    return at_
# ---- shot 4: the three dots are the window's buttons; it types; we go into the cursor
def s4():
    r=shell(); base(); gm=[o for o in r.children if o.name.split('.')[0]=='u'][0]; bpy.data.objects.remove(gm); g=bpy.data.materials['sg']; 
    cu=_block('cur',1.9,.56,.5,.27,.16,z=1.28); setm(cu,g); cu.parent=r; ch=[]
    for i,c in enumerate('run'): x=text(c,3.3,g,.16,.05,FM); x.parent=r; at(x,-.95+i*1.78,.1,1.45); ch.append(x)
    X=[-.95,.83,2.61,4.4]; ty=[10.15,10.42,10.69]
    def at_(t):
        at(r,0,0,5.8+.1*math.sin(t*1.7),lerp(76,70,io(p01(t,9,12))),0,lerp(34,-12,io(p01(t,9,12)))); i=sum(t>=q for q in ty); k=0
        for q,o in zip(ty,ch): s=out(p01(t,q,q+.16)); o.scale=(max(s,.001),)*3
        x=X[0]+sum((X[j+1]-X[j])*out(p01(t,q-.02,q+.14)) for j,q in enumerate(ty)); x=min(x,4.75); on=1 if (9.95<t<11.1 or int(t*4.2)%2==0 or t>11.1) else 0; cu.location=(x,-1.9,0); cu.scale=(1,1,1 if on else .02); upd(); M=r.matrix_world; up=M.to_3x3()@Vector((0,1,0))
        b=M@Vector((-4.35,3.45,1.6)); A=aim(M@Vector((-4.35,3.45,1.6+2.6*.95/.55)),b,up); H=aim((-2.4,-50,9.0),(0,0,4.9)); H2=aim((1.2,-46,7.6),(.2,0,4.8)); c=M@Vector((x,-1.9,1.78)); Z=aim(M@Vector((x,-1.9,1.78+1.5)),c,up)
        po=mix(A,mix(H,H2,p01(t,9,12)),io(p01(t,8.95,10.25))**.8); po=dive(po,Z,p01(t,11.02,12.0)**1.65); shoot(po,72,b.lerp(c,p01(t,9.3,10.4)),lerp(14,5,p01(t,9,9.8)) if t<11 else 14); upd()
        q=[scr(M@Vector((x+a,-1.9+e,1.78))) for a,e in((-.95,0),(.95,0),(0,-.28),(0,.28))]; TRACK[round(t*FPS)]=[(q[0][0]+q[1][0])/2,(q[0][1]+q[1][1])/2,q[0],q[1],q[2],q[3]]
    return at_
# ---- shot 5: everything crowds the phone, the keys slip, everything is thrown back, we go into the screen
def s5():
    P=phone('',img('a0000')); P['screen'].location.z+=.012; base(); node=[q for q in P['mat'].node_tree.nodes if q.type=='TEX_IMAGE'][0]; it=[]; SP=[(-15.6,2.5,11.6,.80,10),(-10.6,-5,4.6,.80,12),(14.6,1.5,12.6,.80,-6),(12.4,-5,5.0,.74,-46)]
    for i,(k,(x,y,z,q,rz)) in enumerate(zip(('camera','lock','handset','shell'),SP)): o=show(k); o.scale=(q,)*3; o.rotation_euler.z+=math.radians(rz); it.append((o,Vector((x,y,z)),o.rotation_euler.copy(),i))
    strip(); last=[None]
    def at_(t):
        n=0 if t<13.95 else min(48,round(19+(t-13.95)/1.1*29)); n=48 if t>15.05 else n
        if last[0]!=n: old=node.image; node.image=bpy.data.images.load(img('a%04d'%n)); bpy.data.images.remove(old); last[0]=n
        st=io(p01(t,14.2,15.7)); stand(P,0,0,H/2+.02,yaw=lerp(-14+7*p01(t,11.5,14.5),0,st),pitch=lerp(85,90,st))
        for o,b,e,i in it:
            c=io(p01(t,11.6+i*.12,13.75)); th=1-(1-p01(t,14.0+i*.03,15.5))**2.6; m=lerp(1.45,.70 if i in(0,2) else .74,c); m=lerp(m,3.4,th); w=math.sin(t*2+i*1.7); jit=(1-th)*c*.09*math.sin(t*31+i*2)
            o.location=(b.x*m+jit,b.y-th*9,b.z+.25*w+(3.2*th if i in(0,2) else -.5*th)); s=(1 if b.x>0 else -1); o.rotation_euler=(e.x+math.radians(2)*w-th*.8,e.y+s*th*1.1,e.z+math.radians(6)*w+s*th*1.4)
        upd(); M=P['root'].matrix_world; c=M@Vector((0,.041,T+.06)); E_=4.6*50/36; Z=aim(M@Vector((0,.041,T+.06+E_)),c,(0,0,1)); A=aim((0,-68,12.2),(0,0,7.4)); B_=aim((0,-58,10.6),(0,0,6.6))
        po=mix(mix(A,B_,p01(t,11.4,14.6)),Z,io(p01(t,14.35,16.3))); shoot(po,50,(0,-1,8) if t<15 else c,7 if t<15.2 else 22)
    return at_
# ---- shot 6: each scare comes back, one at a time, and loses. The props slide past; the light and camera stay put
def s6():
    global C
    L=lock(); ink=None
    for o in [o for o in L.children if o.type=='FONT']: ink=o.data.materials[0]; bpy.data.objects.remove(o)
    W4=[]
    for i,w in enumerate(kid(L,'w')):
        e=bpy.data.objects.new('wh%d'%i,None); S.collection.objects.link(e); e.parent=L; e.location=((i-1.5)*1.92,-.4,1.05); w.parent=e; w.location=(0,0,0)
        for d in range(10): q=math.radians(36*d); x=text(str(d),1.2,ink,.012,.0,FB); x.parent=e; at(x,0,-1.76*math.sin(q),1.76*math.cos(q),36*d)
        W4.append(e)
    sh=kid(L,'sh')[0]; Hs=handset(); Hs.scale=(.6,)*3; L.scale=(.68,)*3; base()
    wht=mat('bw','#ffffff',.3,coat=.5,bev=0); blu=mat('bb',BLUE,.26,coat=.8,bev=0); redm=mat('br',RED,.26,coat=.8,bev=0); tw=mat('tw','#ffffff',.4,bev=0); tk=mat('tk','#111111',.5,bev=0)
    def chip(s,w,h,m,tm,size): b=_block('chip',w,h,.8,h/2-.02,.2); setm(b,m); x=text(s,size,tm,.03,.0,FB); x.parent=b; at(x,0,-.04,.83); return b
    q1=chip("What's our word?",11.2,2.5,wht,tk,1.12); q2=chip('Marigold',7.4,2.5,blu,tw,1.12); R=shell()
    gm=[o for o in R.children if o.name.split('.')[0]=='u'][0]; bpy.data.objects.remove(gm); g=bpy.data.materials['sg']
    for i,c in enumerate('run'): x=text(c,3.3,g,.16,.05,FM); x.parent=R; at(x,-.95+i*1.78,.1,1.45)
    no=chip("Don't run this",12.6,3.4,redm,tw,1.5); code=[1,5,6,8]; to=[4,10,9,12]; GAP=27
    def at_(t):
        cx=GAP*(io(p01(t,19.3,20.1))+io(p01(t,21.05,21.8))); fl=.12*math.sin(t*2)
        for q in L.children_recursive: q.hide_render=cx>24
        k=io(p01(t,18.95,19.12)); hit=math.exp(-((t-19.14)/.07)**2); at(L,-cx,-20*0,4.6+fl-.18*hit,90-8*io(p01(t,18.0,19.2)),0,lerp(0,20,io(p01(t,18.0,19.3)))); sh.location.y=1.5*(1-k)
        for i,(e,a,b) in enumerate(zip(W4,code,to)): u=1-(1-p01(t,18.35+.07*i,18.78+.07*i))**2.6; e.rotation_euler.x=math.radians(-36*lerp(a,b+10,u))
        hx=GAP-cx; ring=math.sin(t*44)*math.exp(-((t-19.75)/.22)**2); at(Hs,hx,1,9.5+fl,-28+5*ring,-7+4*ring,-10+6*io(p01(t,19.4,21.6)))
        for o,x,z,a in((q1,-1.7,6.3,19.85),(q2,3.0,3.75,20.4)): s=1-(1-p01(t,a,a+.42))**4; at(o,hx+x,-5,z+.6*fl-(1-s)*1.6,lerp(40,86,s),0,0); o.scale=(max(.001,s*.82),)*3; o.hide_render=s<=.002
        for c in q1.children: c.hide_render=q1.hide_render
        for c in q2.children: c.hide_render=q2.hide_render
        sx=2*GAP-cx; v=p01(t,21.95,22.15)**2; hit=math.exp(-((t-22.17)/.09)**2); z=1-(1-p01(t,22.15,22.8))**3; dr=p01(t,22.85,23.35)**2; at(R,sx,1+1.2*hit+6*dr,6.6+fl*(1-v)-17*dr,76+7*hit-40*dr,0,lerp(26,8,io(p01(t,21.2,22.3)))); R.scale=(.86,)*3; no.scale=(.86,)*3
        at(no,sx,lerp(-34,-4.2,v),lerp(9,6.2,v),86,lerp(-14,0,v),0); no.hide_render=t<21.95 or t>=22.84
        for c in no.children: c.hide_render=no.hide_render
        upd(); M=L.matrix_world; d=M@Vector((-.96,-.4,2.81)); up=M.to_3x3()@Vector((0,1,0)); A=aim(M@Vector((-.96,-.4,2.81+12.5)),d,up); H=aim((0,-50,7.6),(0,0,5.7)); H2=aim((0,-46.5,7.2),(0,0,5.7)); H=mix(H,H2,p01(t,18,22.9))
        po=mix(A,H,1-(1-p01(t,18.1,19.25))**2.4 if t<19.25 else 1); shoot(po,72,(0,lerp(-3,-5,p01(t,19.3,20)),5.5),5.6); upd()
        M=no.matrix_world; q=[scr(M@Vector((x,y,.8))) for x,y in((-6.3,0),(6.3,0),(0,-1.7),(0,1.7))]; TRACK[round(t*FPS)]=[(q[0][0]+q[1][0])/2,(q[2][1]+q[3][1])/2,abs(q[1][0]-q[0][0]),abs(q[2][1]-q[3][1])]
    return at_
n,w,h,spl,od,a,b=A[0],int(A[1]),int(A[2]),int(A[3]),os.path.abspath(A[4]),int(A[5]),int(A[6]); st=int(A[7]) if len(A)>7 else 1
setup(w,h,spl); f_={'s1':s1,'s23':s23,'s4':s4,'s5':s5,'s6':s6}[n](); strip(); os.makedirs(od,exist_ok=True)
if os.environ.get('CY'): S.cycles.max_bounces=4; S.cycles.denoising_use_gpu=True; S.cycles.use_adaptive_sampling=False
else:
    S.render.engine='BLENDER_EEVEE'; e=S.eevee; e.taa_render_samples=spl; e.use_raytracing=True; e.ray_tracing_options.resolution_scale='1'
S.render.use_motion_blur=False
for f in range(a,b,st):
    f_(f/FPS); fp=os.path.join(od,'%s-%04d.png'%(n,f))
    if not os.path.exists(fp): S.render.filepath=fp; bpy.ops.render.render(write_still=True)
for f in range(a,b): f_(f/FPS)
json.dump(TRACK,open(os.path.join(od,'track-%s.json'%n),'w'))
