# Pennsylvania Station | New York, c.1911. Units m. Look +Y toward Thirty-third St.
import os,sys,bpy,random,time
from math import *
from mathutils import Vector,Matrix
sys.path.insert(0,os.getcwd());from cast import person
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene; r=s.render; link=s.collection.objects.link
rng=random.Random(28);u=rng.uniform;pick=rng.choice
M=[]
def material(name,rgb,rough=.6,metal=0,texture=0,glow=0):
 m=bpy.data.materials.new(name);M.append(m);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links.new;p=N.get('Principled BSDF');p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Base Color'].default_value=(*rgb,1)
 if glow:p.inputs['Emission Color'].default_value=(*rgb,1);p.inputs['Emission Strength'].default_value=glow;m.cycles.emission_sampling='NONE'
 if texture:
  def node(n):return N.new('ShaderNode'+n)
  pos=node('NewGeometry').outputs['Position'];scale=node('VectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(1,2,8) if texture==1 else (4,1,2);L(pos,scale.inputs[0]);n=node('TexNoise');L(scale.outputs[0],n.inputs[0]);n.inputs['Scale'].default_value=1.8;n.inputs['Detail'].default_value=5;n.inputs['Roughness'].default_value=.68
  ramp=node('ValToRGB');L(n.outputs[0],ramp.inputs[0]);a,b=ramp.color_ramp.elements;a.position=.28;b.position=.68;a.color=(*(c*.48 for c in rgb),1);b.color=(*(c*1.18 for c in rgb),1);L(ramp.outputs[0],p.inputs['Base Color'])
  bump=node('Bump');bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=.007 if texture==1 else .003;L(n.outputs[0],bump.inputs['Height']);L(bump.outputs[0],p.inputs['Normal'])
 return len(M)-1
stone=[material('Tivoli %02d'%i,(.52*v,.39*v,.265*v),.56,0,1) for i,v in enumerate([.84,.91,1,1.08,1.14,.97])];T=stone[2];P=stone[-2];D=stone[0]
plaster=material('Caisson',(.58,.5,.395));recess=material('Warm shadow',(.27,.196,.12));joint=material('Pointing',(.18,.14,.112));dark=material('Manganese',(.019,.016,.012),.53,.54);iron=material('Black bronze',(.066,.048,.024),.31,.67);wood=material('Walnut',(.08,.032,.014),.36,0,2);gold=material('Brass',(.53,.275,.072),.28,.71);cream=material('Lettering',(.92,.74,.48),.32,.17,0,.3);milk=material('Pearl lamps',(1,.61,.27),.39,0,0,16);glass=material('Window to light',(.59,.75,1),.4,0,0,5)
floor=[material('Flags %i'%i,(.46*v,.412*v,.34*v),.24+i*.015,0,2) for i,v in enumerate([.82,.94,1,1.12,.92,1.03,1.05])];border=material('Inlaid stone',(.14,.116,.08),.32,0,2)
V=[];F=[];I=[];S=[];origin=Vector((0,0,0));rot=Matrix.Identity(3)
def frame(x=0,y=0,a=0):
 global origin,rot
 origin=Vector((x,y,0));rot=Matrix.Rotation(a,3,'Z')
def flush(name,bevel=0):
 if not V:return
 m=bpy.data.meshes.new(name);m.from_pydata(V,[],F);m.update();o=bpy.data.objects.new(name,m);link(o)
 for ma in M:m.materials.append(ma)
 m.polygons.foreach_set('material_index',I);m.polygons.foreach_set('use_smooth',S)
 if bevel:
  b=o.modifiers.new('Worn arris','BEVEL');b.width=bevel;b.segments=1;b.limit_method='ANGLE';b.harden_normals=True
 V.clear();F.clear();I.clear();S.clear();return o
def pts(q):
 k=len(V);V.extend(tuple(origin+rot@Vector(v)) for v in q);return k
def face(k,index,m,smooth=False):F.append(tuple(k+i for i in index));I.append(m);S.append(smooth)
def panel(v,m):face(pts(v),range(len(v)),m)
def bridge(k,n,m,sm=False):
 for i in range(n):j=(i+1)%n;face(k,(i,j,j+n,i+n),m,sm)
def solid(v,m):
 k=pts(v);face(k,(3,2,1,0),m);bridge(k,4,m);face(k,(4,5,6,7),m)
def box(x,y,z,w,l,h,m=T):solid([(x+dx*w*.5,y+dy*l*.5,z+dz*h*.5) for dz in (-1,1) for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))],m)
def lathe(x,y,profile,m,n=24,flute=0):
 k=pts([(x+rr*cos(t),y+rr*sin(t),z) for z,r in profile for j in range(n) for t in [j*tau/n] for rr in [r*(1-flute*abs(sin(12*t)))]])
 face(k,range(n-1,-1,-1),m)
 for i in range(len(profile)-1):bridge(k+n*i,n,m,True)
 face(k+(len(profile)-1)*n,range(n),m)
def ball(x,y,z,w,m,h=None,n=12):lathe(x,y,[(z+(h or w)*sin(a),w*cos(a)) for i in range(9) for a in [i*pi/8-pi/2]],m,n)
def bar(A,B,r,m,n=8):
 a=Vector(A);b=Vector(B);v=(b-a).normalized();p=v.orthogonal().normalized()*r;q=v.cross(p);k=pts([o+p*cos(j*tau/n)+q*sin(j*tau/n) for o in (a,b) for j in range(n)]);bridge(k,n,m,True)
font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf')
def label(x,y,z,txt,size,m=cream):
 a=bpy.data.curves.new('Enamel','FONT');a.body=txt;a.size=size;a.font=font;a.align_x=a.align_y='CENTER';a.materials.append(M[m]);ob=bpy.data.objects.new(txt,a);link(ob);ob.location=origin+rot@Vector((x,y,z));ob.rotation_euler=(rot@Matrix.Rotation(pi/2,3,'X')).to_euler()
# All elevations are drawn facing local -Y, the interior. Positive Y is outside.
def ring(x,y,z,R,W,L,m,n=56):
 for i in range(n):solid([(x+cos(a)*r,b,z+sin(a)*r) for a in (i*pi/n,(i+1)*pi/n) for r,b in [(R,y-L/2),(R+W,y-L/2),(R+W,y+L/2),(R,y+L/2)]],m)
def spandrel(x,y,z,R,top,depth,m=T):
 for i in range(64):
  a=i*pi/64;b=(i+1)*pi/64;solid([(x+cos(t)*R,d,h) for d in (y+depth/2,y-depth/2) for t,h in [(a,z+sin(a)*R),(a,top),(b,top),(b,z+sin(b)*R)]],m)
def ash(x,y,lo,hi,w,depth):
 box(x,y+.025,(lo+hi)/2,w,depth,hi-lo,joint);n=ceil((hi-lo)/.76);dh=(hi-lo)/n
 for j in range(n):
  p=-w/2
  while p<w/2-.01:
   ww=min(w/2-p,u(1.35,2.55) if p>-w/2 else u(.65,1.9));ww=w/2-p if w/2-p-ww<.5 else ww;box(x+p+ww/2,y+u(-.004,.004),lo+dh*(j+.5),ww-.013,depth,dh-.012,pick(stone));p+=ww

def mould(x,y,z,w,depth=1):
 for dz,b,h,m in [(-.36,.1,.19,T),(-.21,.19,.08,P),(-.11,.14,.13,D),(0,.32,.12,P),(.14,.41,.16,T),(.29,.49,.14,P)]:box(x,y-b/2,z+dz,w,depth+b,h,m)
def window(R,z,x=0,y=0,base=None,lit=False):
 base=z if base==None else base
 ring(x,y-.2,z,R,.28,1.4,P);ring(x,y-.56,z,R+.28,.11,.8,D);ring(x,y-.45,z,R+.39,.48,.78,T);ring(x,y-.58,z,R+.87,.13,.96,P)
 if lit:
  panel([(x-R,y+.7,base),(x+R,y+.7,base)]+[(x+R*cos(pi*i/64),y+.7,z+R*sin(pi*i/64)) for i in range(65)],glass)
 for j in range(-24,25):
  dx=R*j/25;h=z-base+sqrt(R**2-dx**2);b=abs(j) in (5,15);w=R*.085 if b else .085 if j%5==0 else .026;box(x+dx,y-.18 if b else y,base+h/2,w,1.35 if b else .13,h,T if b else dark)
  if b:
   for e in (-1,1):box(x+dx+e*w*.48,y-.865,base+h/2,.065,.09,h,P)
 for j in range(1,ceil((z+R-base)/.64)):
  h=base+j*.64;w=2*sqrt(R**2-max(0,h-z)**2);box(x,y,h,w,.14,.072 if j%4==0 else .028,dark)

def column(x,y):
 for z,w,h,m in [(.15,4.45,.3,D),(.45,4.27,.3,T),(.72,4.09,.24,P),(2.32,3.95,2.96,T),(3.85,4.12,.16,D),(4.06,4.45,.27,P),(4.26,4.6,.13,T),(4.5,3.66,.35,T)]:box(x,y,z,w,w,h,m)
 lathe(x,y,[(4.65,1.86),(4.81,1.9),(4.86,1.78),(4.95,1.61),(5.02,1.73),(5.17,1.72),(5.29,1.54),(5.42,1.48)],P,72)
 for j in range(13):
  a=5.42+j*1.29;f=lambda t:1.47-.22*t+.044*sin(t*pi);lathe(x,y,[(a,f(j/13)),(a+1.281,f((j+1)/13))],pick([T,T,stone[5],stone[3]]),144,.043)
 lathe(x,y,[(22.16,1.28),(22.26,1.4),(22.4,1.41),(22.5,1.27),(23.7,1.44),(24.3,1.84),(24.47,1.93),(24.6,1.83)],T,64)
 for j in range(16):
  for tier in range(2):
   a=(j+.5*tier)*tau/16;v=Vector((cos(a),sin(a),0));w=Vector((-sin(a),cos(a),0));c=Vector((x,y,22.42+.72*tier));k=pts([c+v*(radius+tier*.23+.095*cos(t*3*pi))+w*width*t+Vector((0,0,h-.065*abs(t))) for radius,width,h in [(1.27,.13,0),(1.43,.26,.35),(1.54,.31,.76),(1.77,.23,.89),(1.82,.15,.71)] for t in [-1,-.65,-.33,0,.33,.65,1]])
   for i in range(4):
    for t in range(6):face(k+7*i+t,(0,1,8,7),P,True)
 for dz,w,h in [(24.71,4.01,.24),(24.98,4.24,.3),(25.31,4.5,.36),(25.64,4.75,.3),(26.29,4.52,1.0),(26.9,4.84,.23),(27.19,5.12,.34),(27.76,5.44,.28),(28.12,5.73,.44),(28.48,5.98,.28),(29.27,5.02,1.32)]:box(x,y,dz,w,w,h,P if h<.4 else T)
 for side in (-1,1):
  for j in range(-5,6):
   box(x+side*2.48,y+j*.44,27.49,.54,.26,.36,T);box(x+j*.44,y+side*2.48,27.49,.26,.54,.36,T)
# floor flags and inset borders
box(0,0,-.12,90,121,.21,joint)
for i in range(-22,22):
 for j in range(-53,53):
  x=(i+.5)*.91;y=(j+.5)*.91;box(x,y,-.055,.904,.904,.11,border if abs(i+.5)==16.5 or abs(j+.5)==46.5 else pick(floor))
flush('Paving',.0025)
for sign in (-1,1):
 for y in (-42.3,-14.1,14.1,42.3):column(sign*14.38,y)
flush('Giant order')
# stairs and skirtings

def stair(width,count,run,rise):
 for j in range(count):
  t=(j+1)/count;box(0,-run+(j+.5)*run/count,rise*t/2,width,run/count+.003,rise*t,pick(stone));box(0,-run+j*run/count,rise*t-.026,width,.077,.052,P)
 for e in (-1,1):
  x=e*(width/2+.32);solid([(x+i,y,z) for i in [-.32,.32] for y,z in [(-run,0),(0,0),(0,rise+.63),(-run,.63)]],T);solid([(x+i,y,z) for i in [-.39,.39] for y,z in [(-run,.56),(0,rise+.56),(0,rise+.71),(-run,.71)]],P)
def grille(x,y,z,w,h,n):
 box(x,y,z,w,.12,h,dark)
 for a in (-1,1):box(x+a*(w/2+.055),y-.02,z,.11,.19,h+.2,iron);box(x,y-.02,z+a*(h/2+.048),w,.19,.096,iron)
 for j in range(n+1):box(x-w/2+w*j/n,y-.076,z,.032,.046,h,iron)
 for j in range(1,6):box(x,y-.077,z-h/2+j*h/6,w,.047,.025,iron)
for side in (-1,1):
 frame(0,45*side,0 if side==1 else pi);stair(6.15,23,7.85,3.77);box(0,.6,1.875,34,1.22,3.75);mould(0,.38,3.78,34);mould(0,.2,15.1,34);ash(0,.85,15.35,29,34,1.68)
 for i in [-1,1]:
  for j in (3.8,7.35,10.9,14.45):
   x=i*j;lathe(x,0,[(4,.86),(4.31,.88),(4.44,.75),(4.57,.81),(4.69,.67),(13.61,.57),(13.8,.66),(14.12,.69),(14.51,.91)],P,40);box(x,0,14.64,1.93,1.94,.35);box(x,0,4.1,1.86,1.86,.22)
  for j in (5.45,8.85,12.25):grille(i*j,-.072,1.42,2.12,2.86,3)
  box(i*10.5,5,9,15,1,12);box(i*16.5,3,22,3,7,44)
 box(0,4.2,3.72,32,8,.51);box(0,4,14.84,32,8,.48);spandrel(0,5,9.6,3,15,1);window(3,9.6,0,5,3.9,True)
 box(0,-.15,21.79,25,.17,10.56,D)
 for i in (-1,1):box(i*12.56,-.28,21.79,.24,.3,10.94,P);box(0,-.28,21.79+5.36*i,25.31,.32,.22,P)
 mould(0,0,28.52,34);window(10.16,29);spandrel(0,.1,29,10.16,46,1.4)
 for i in (-1,1):box(i*13.68,0,37,7.04,1.3,16)
flush('Thirty-first and Thirty-third Streets',.015)
def ticket(x,idx):
 box(x,-.77,1.73,2.23,1.55,3.46,T);grille(x,-1.62,1.95,1.42,1.84,12);box(x,-1.72,1.65,.61,.06,.82,dark);box(x,-1.71,1.12,2.23,.56,.12,iron);box(x,-1.75,3.22,1.91,.15,.46,dark);label(x,-1.832,3.22,'T I C K E T S   '+str(idx),.235);box(x,-1.67,.23,2.23,.22,.45,D)
 for h,w in [(3.56,3.61),(3.76,3.91),(3.92,4.25)]:box(x,0,h,2.23,w,.15,P)
def lamp(x,y):
 for h,w,t,m in [(.074,1.78,.148,D),(.205,1.63,.12,P),(.92,1.49,1.31,T),(1.61,1.62,.13,P),(1.76,1.75,.16,T),(1.88,1.29,.1,iron)]:box(x,y,h,w,w,t,m)
 for j in (-1,1):
  box(x+.748*j,y,.91,.024,1,1.04,dark);box(x,y+.748*j,.91,1,.024,1.04,dark)
  for i in range(-4,5):
   for k in (-1,1):box(x+i*.114,y+.769*j,.911+k*.45,.018,.03,.09,gold);box(x+.769*j,y+i*.114,.911+k*.45,.03,.018,.09,gold)
   box(x+i*.114,y+.768*j,.91,.016,.023,1.02,iron);box(x+.768*j,y+i*.114,.91,.023,.016,1.02,iron);box(x+.768*j,y,.91+i*.114,.023,1,.016,iron);box(x,y+.768*j,.91+i*.114,1,.023,.016,iron)
 lathe(x,y,[(1.92,.54),(2,.53),(2.06,.39),(2.2,.276),(2.38,.23),(2.52,.34),(2.6,.35),(2.67,.24),(2.96,.15),(3,.19),(3.13,.14),(5.49,.088),(5.57,.14),(5.67,.111),(6.22,.1),(6.32,.17),(6.46,.11)],iron)
 for i in range(8):
  a=i*tau/8;v=Vector((cos(a),sin(a),0));o=Vector((x,y,5.7));l=[o+v*t+Vector((0,0,h)) for t,h in [(.04,0),(.34,.057),(.573,.22),(.61,.38)]]
  for p,q in zip(l,l[1:]):bar(p,q,.038,iron)
  xx,yy,zz=l[-1];lathe(xx,yy,[(zz-.06,.075),(zz,.14),(zz+.08,.17)],iron,12);ball(xx,yy,zz+.234,.187,milk,.237)
 ball(x,y,6.63,.241,milk,.293)
for side in (-1,1):
 for cy in [-28.2,0,28.2]:
  frame(16.55*side,cy,-side*pi/2);window(10.16,29);spandrel(0,.24,29,10.16,46,1.3);mould(0,.23,28.53,28.2)
  for e in (-1,1):box(12.13*e,.23,37.5,3.94,1.34,17)
  if cy:
   ash(0,.61,0,28.4,28.2,1.22);mould(0,0,15.1,24.2);mould(0,0,4.19,24.2)
   for e in (-1,1):
    for j in range(3):
     x=e*(1.89+3.8*j);box(x,-.21,9.7,.87,.59,9.4,T);mould(x,-.23,14.27,1.37,.53);mould(x,-.23,5.12,1.38,.53)
    box(10.01*e,-.06,21.75,.26,.41,10.4,P);box(0,-.06,21.75+5.08*e,20.2,.41,.29,P)
   for j in range(-4,5):ticket(j*2.22,j+5+(9 if cy>0 else 0))
  else:
   for e in (-1,1):
    ash(10.15*e,.68,0,28.45,7.9,1.36);mould(10.15*e,0,15.1,7.9);mould(10.15*e,0,4.19,7.9);ash(6.72*e,6,0,15,1.05,12);grille(8.29*e,-.16,1.61,1.64,3.19,2);box(8.29*e,-.24,3.46,1.88,.11,.46,dark);label(8.29*e,-.302,3.46,'TELEGRAPH',.244)
   spandrel(0,.72,15.1,6.2,28.47,1.4);ring(0,5.9,15.1,6.2,.31,12,T);ring(0,-.24,15.1,6.25,.21,.59,P);ring(0,-.21,15.1,6.46,.84,.42,T);ring(0,-.24,15.1,7.27,.21,.59,P)
   for k in range(6):ring(0,1.99*k+.54,15.1,6.12,.14,.18,P)
   for j in range(21):
    a=j*pi/20;box(6.135*cos(a),5.85,15.1+6.135*sin(a),.15,11.94,.15,P)
   if side==1:
    stair(12.04,24,7.25,4.17);box(0,18,4.04,14,36,.28);box(0,22,14.41,16,25,.8);window(6.08,8.13,0,32,4.22,True)
    for i in (-1,1):
     box(i*6.59,22.8,9,1,23,11)
     for j in range(7):lathe(4.82*i,10.8+j*3.21,[(4.18,.66),(4.45,.63),(4.57,.49),(12.7,.411),(13.09,.6),(13.37,.65)],T)
    mould(0,10.8,13.54,14)
   else:
    box(0,9.4,4.6,13,9,.52);box(0,7.8,3.94,13,.42,.72,dark);label(0,7.56,3.94,'T O   T R A I N S',.67);window(4.82,9.2,0,10,4.9,True);spandrel(0,10,9.2,4.82,16,1.54)
    for i in range(-3,4):box(i*1.93,7.6,1.84,.16,.35,3.7,iron)
    for i in (-1,1):box(i*5.54,10,9.74,1.42,1,10)
    box(0,13,-.12,16,24,.222,T);box(0,17,2.13,17,.26,4.3,glass)
flush('Ticket halls and Loggia',.012)
frame()
for x in [-6.46,6.46]:
 for y in [-34,-24,-14,-8,8,14,24,34]:lamp(x,y)
flush('Sixteen standards')
# Groined bays with octagonal coffering projected onto developable barrel surfaces.
for c in [-28.2,0,28.2]:
 for d in range(4):
  frame(0,c,d*pi/2);a,b=(14.1,16.55) if d%2 else (16.55,14.1)
  def arch(t,l,r=0):return ((a-r)*sin(t),l,29+(16.72-r)*cos(t))
  for i in range(-40,40):
   t=i*pi/80;q=(i+1)*pi/80;panel([arch(t,b*abs(sin(t))),arch(t,b),arch(q,b),arch(q,b*abs(sin(q)))],plaster)
  for j in range(-8,9):
   th=j*.157
   for k in range(6):
    yy=b-(k+.5)*2.36
    if yy-1.07<b*sin(abs(th)+.064):continue
    v=pts([arch(th+radius*cos(f)/16,yy+radius*sin(f),dep) for radius,dep in [(1.15,-.01),(1.08,.13),(.94,.13),(.89,.07),(.8,.07),(.73,.005)] for i in range(8) for f in [tau*(i+.5)/8]])
    for i,m in enumerate([plaster,P,recess,T,recess]):bridge(v+i*8,8,m)
    face(v+40,range(8),D);ball(*arch(th,yy,.05),.21,P,.18,8)
  for e in (-1,1):
   for i in range(32):
    t=e*i*pi/64;q=e*(i+1)*pi/64;bar(arch(t,b*abs(sin(t)),.025),arch(q,b*abs(sin(q)),.025),.12,P)
flush('Roman vaults');frame()
# Select features of the opening-year furniture
for x in (-6.46,6.46):
 for y in (-29,-19,19,29):
  for i in range(-5,6):box(x+i*.105,y,.454,.1,8.1,.055,wood)
  for i in range(-37,38):box(x,y+i*.106,.82,.075,.078,.75,wood)
  box(x,y,1.23,.14,8.16,.11,wood)
  for i in range(-5,6):
   box(x,y+i*.795,.275,1.12,.095,.45,wood);box(x,y+i*.795,.675,1.14,.087,.094,wood)
   for e in (-1,1):lathe(x+e*.476,y+i*.795,[(.01,.052),(.12,.046),(.38,.042),(.58,.032),(.68,.05)],wood,10)
flush('Benches',.009)
if os.getenv('CAST','1')=='1':
 for x,y,d,v,i,act in [(-10.3,-10.8,-.54,1.17,3,'walk'),(-9.12,-11,-.58,1.11,11,'walk'),(-2.6,-3.7,1.69,1.29,2,'walk'),(-5.81,-2.1,0,0,17,'read'),(-5.5,5.2,-1.75,0,21,'chat'),(-4.57,5.12,1.15,0,18,'chat'),(4.21,1.3,.97,1.41,12,'walk'),(2.31,-8.36,.24,1.28,22,'walk'),(3,10,pi,1.29,5,'walk'),(-3,12,-.42,1.03,6,'walk'),(9.1,12,pi,1.28,28,'walk'),(1.5,19,.64,1.55,19,'walk')]:person(x,y,0,d,v,i,act)
 for i in range(20):
  e=(-1)**i;person(e*u(10,12.9),u(17,35),0,-e*1.57,0,39+i,'stand')
 for i in range(9):person(u(-4,4),u(19,31),0,pick((0,pi)),u(.9,1.25),80+i)
world=bpy.data.worlds.new('Clear sky');s.world=world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.55,.74,1,1);bg.inputs[1].default_value=1.45
def light(kind,loc,target,power,col,size):
 a=bpy.data.lights.new(kind,kind);a.energy=power;a.color=col;ob=bpy.data.objects.new(kind,a);link(ob);ob.location=loc;ob.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 if kind=='SUN':a.angle=size
 else:a.shape='DISK';a.size=size
light('SUN',(16,-8,34),(0,0,0),32,(1,.804,.565),.022)
for y in [-28.2,0,28.2]:
 for x in (-15.71,15.71):light('AREA',(x,y,32.9),(0,y,3),2950,(.62,.78,1),9.5)
for y in [-44,44]:light('AREA',(0,y,33),(0,0,1),5400,(.65,.8,1),9.5);light('AREA',(0,y,8),(0,0,3),1650,(1,.83,.64),5)
cam=bpy.data.cameras.new('Traveler');o=bpy.data.objects.new('Traveler',cam);link(o);s.camera=o;cam.clip_end=240;cam.lens=17;cam.shift_y=.046
for f in range(1,146):
 t=(f-1)/144;ang=1.64*tau*6*t;o.location=(-12.47+4.16*t+.017*sin(ang/2),-18.77+5.41*t,1.615+.009*sin(ang));o.rotation_euler=(Vector((.81-.68*t,1,.046+.25*t*t+.0008*sin(ang))).to_track_quat('-Z','Y')@Matrix.Rotation(.002*sin(ang/2),3,'Z').to_quaternion()).to_euler();o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
s.frame_start=1;s.frame_end=144;s.frame_set(1);r.fps=24;r.engine='CYCLES';r.use_persistent_data=True;r.resolution_x=960;r.resolution_y=540;r.resolution_percentage=100;r.image_settings.file_format='PNG';r.filepath='//frame/';s.cycles.samples=6;s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.sample_clamp_indirect=7;s.cycles.use_animated_seed=False
s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.93
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('noon.blend'))
