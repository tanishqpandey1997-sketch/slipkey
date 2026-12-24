"""100 keys, some of them lit: one key per PIN. blender -b -P hundred.py -- <soft|people> w h samples out"""
import os,sys,random
D0=os.path.dirname(os.path.abspath(__file__)); _p=open(os.path.join(D0,'phone.py')).read(); __file__=os.path.join(D0,'phone.py')
exec(compile(_p[:_p.index("n,w,h,spl,out=A[0]")],'phone.py','exec'))
who,w,h,spl,out=A[0],int(A[1]),int(A[2]),int(A[3]),os.path.abspath(A[4]); setup(w,h,spl)
n,col,em=(30,'#ff3d1f','#ff2a08') if who=='soft' else (8,'#ffb110','#ff9d00')
tray=mat('tray','#0b0d18',.4,coat=.3,bev=0); off=mat('off','#1b2a78',.3,coat=.6,bev=0); on=mat('on',col,.3,coat=.8,bev=0,emit=em)
on.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.35
P=1.9; t=_block('tray',10*P+1.5,10*P+1.5,1.1,1.6,.3); setm(t,tray)
cells=[(x,y) for x in range(10) for y in range(10)]
def even(l):   # spread out: fewest touching neighbours, similar count in each quarter
    q=[sum((x<5)==a and (y<5)==b for x,y in l) for a in(0,1) for b in(0,1)]; return sum(abs(a[0]-b[0])+abs(a[1]-b[1])==1 for a in l for b in l)/2+3*(max(q)-min(q))
random.seed(5 if who=='soft' else 8); lit=min((set(random.sample(cells,n)) for _ in range(4000)),key=even); assert len(lit)==n
a=_block('k0',1.56,1.56,1.1,.42,.2,z=.9,steps=8); setm(a,off); b=a.copy(); b.data=a.data.copy(); b.data.materials.clear(); b.data.materials.append(on)
for c in cells:
    o=(b if c in lit else a).copy(); S.collection.objects.link(o); o.location=((c[0]-4.5)*P,(c[1]-4.5)*P,.62 if c in lit else 0)
bpy.data.objects.remove(a); bpy.data.objects.remove(b)
floor(PAPER,.5); lights(1.0); cam((0,-37,38),(0,-.4,.4),70,f=16); S.render.filepath=out; bpy.ops.render.render(write_still=True)
