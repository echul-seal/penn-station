"""Original commuter meshes, Penn, 1910. Blender 4.2. Import person, then
person(x,y,z,heading,speed,seed,action='walk') returns the animated parent.
Metres, Z up, heading radians CCW from Y, speed in m/s (best .6-1.65),
frames 1..145 @24. Actions walk, stand, read, chat. Seed integer: residues
0,1 mod 5 are women; 2,3,4 men. No external assets or drivers required.
"""
import bpy,random
from math import sin,cos,tau,pi,atan2,acos,hypot
from mathutils import Vector

def material(code):
    name='PRR / '+code
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True
    rgb=tuple((int(code[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
    m.diffuse_color=rgb;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=rgb
    b.inputs['Roughness'].default_value=.78 if code not in ('251b18','503124','c09b56') else .36
    if code=='c09b56':b.inputs['Metallic'].default_value=.72
    return m

def obj(name,mesh,parent,loc):
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.parent=parent;o.location=loc
    if not mesh:o.empty_display_size=.05
    return o

class Cut:
    def __init__(self):self.v=[];self.f=[];self.c=[];self.s=[]
    def face(self,c,f,s=False):self.f.append(f);self.c.append(c);self.s.append(s)
    def panel(self,c,*pts):
        k=len(self.v);self.v.extend(pts);self.face(c,tuple(range(k,k+len(pts))))
    def form(self,c,rows,n=14,x=0,y=0,power=1,pleat=0):
        # ascending z, ellipse radii, optional center shift y then x
        k=len(self.v);self.face(c,tuple(reversed(range(k,k+n))))
        for j,row in enumerate(rows):
            z,a,b,*d=row;dy,dx=(d+[0,0])[:2];i=len(self.v)
            for l in range(n):
                t=tau*l/n;r=1+pleat*cos(12*t);u,v=cos(t),sin(t)
                self.v.append((x+dx+a*r*u*max(abs(u),1e-8)**(power-1),y+dy+b*r*v*max(abs(v),1e-8)**(power-1),z))
                if j:
                    h=i+(l+1)%n;self.face(c,(i+l-n,h-n,h,i+l),True)
        self.face(c,tuple(range(i,i+n)))
    def oval(self,c,x,y,z,a,b,h,n=10):
        self.form(c,[(z+h*sin(t),a*cos(t),b*cos(t)) for t in (-1.49,-.83,0,.83,1.49)],n,x,y)
    def block(self,c,x,y,z,a,b,h):self.form(c,[(z-h,a,b),(z+h,a,b)],8,x,y,.11)
    def finish(self,name,parent,loc=(0,0,0)):
        me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update();cols=list(dict.fromkeys(self.c))
        for c in cols:me.materials.append(material(c))
        me.polygons.foreach_set('material_index',[cols.index(c) for c in self.c]);me.polygons.foreach_set('use_smooth',self.s)
        return obj(name,me,parent,loc)

def key(o,f,rot=None,loc=None):
    if rot is not None:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=f)
    if loc is not None:o.location=loc;o.keyframe_insert('location',frame=f)

def person(x,y,z,heading,speed,seed,action='walk'):
    R=random.Random(seed);pick=R.choice;u=R.uniform;woman=seed%5<2;read=action in ('read','reading','paper');chat=action in ('chat','chatting','talk');walk=action=='walk' and speed>0
    name=('Miss ' if woman else 'Mr ')+str(seed);root=obj(name,None,None,(x,y,z));root.rotation_euler.z=heading
    H=u(.90,.973) if woman else u(.95,1.055);W=H*u(.92,1.1);root.scale=(W,H,H)
    skin=pick(('bf8969','ce9b79','d8a885','9a6147','ca9370','e0af88','784939'));hair=pick(('2d201b','443227','291d18','684a31','60554a'));ink='181719';boot='251b18';gold='c09b56';linen='ded6c1'
    wool=pick(('302f33','403e39','373c40','242932','443429','51483e','282626','393834'))
    coat=pick(('5e3334','364942','3e3846','544238','2e3845','63533e','49393c')) if woman else wool
    shirt=pick((linen,'bcae96','d8c6a4',coat)) if woman else linen;trim=pick(('482125','25313c','2a2324','67513a','3d473c'));pants=pick((wool,wool,'4e4b46','333435'))
    cap=pick((ink,wool,'38312e','bfa984'));bag=not read and R.random()<.58;side=pick((-1,1));sleeve=shirt if woman else coat
    body=Cut();B=body.form
    B(skin,[(.465,.064,.065),(.595,.051,.054,.016),(.655,.049,.048,.026)])
    if woman:
        B(shirt,[(-.03,.151,.113),(.12,.125,.093),(.17,.123,.094),(.245,.158,.125,.01),(.323,.175,.139,.023),(.38,.183,.13,.016),(.436,.193,.099),(.472,.171,.081),(.498,.075,.067)],22)
        B(coat,[(-.095,.18,.127),(.028,.157,.111),(.119,.126,.098),(.15,.126,.1)],28)
        B(trim,[(.099,.133,.104),(.14,.13,.102),(.15,.127,.102)],24);body.block(gold,0,.104,.124,.021,.004,.013)
        B(linen,[(.481,.09,.08),(.493,.072,.068),(.554,.064,.064,.012)],22)
        for i in range(6):body.oval(gold,0,[.112,.134,.157,.164,.146,.117][i],.19+i*.047,.005,.005,.005,6)
        for s in (-1,1):body.oval(trim,.027*s,.088,.484,.032,.012,.016)
        body.oval(gold,0,.098,.484,.01,.008,.012)
    else:
        hem=pick((-.16,-.115,-.27));B(coat,[(hem,.202,.15,-.01),(hem+.01,.203,.15,-.01),(-.015,.187,.141),(.135,.155,.114),(.28,.186,.13,.004),(.405,.21,.119),(.451,.212,.099),(.474,.181,.078),(.49,.08,.064)],24,power=.87)
        B(linen,[(.453,.093,.076),(.523,.069,.068,.014)],20)
        body.panel(linen,(-.079,.102,.478),(0,.142,.286),(.079,.102,.478))
        body.panel(trim,(-.016,.111,.463),(-.022,.14,.332),(0,.143,.287),(.022,.14,.332),(.016,.111,.463))
        body.oval(trim,0,.111,.46,.022,.012,.022)
        for s in (-1,1):
            body.panel(linen,(0,.115,.483),(.048*s,.128,.418),(.078*s,.103,.481),(.05*s,.079,.519))
            body.panel('514b44' if coat=='282626' else trim,(.085*s,.093,.488),(.146*s,.102,.417),(.107*s,.12,.415),(.142*s,.118,.392),(.008*s,.14,.21),(.06*s,.133,.385))
            body.panel(coat,(.075*s,.141,.029),(.079*s,.14,-.004),(.165*s,.099,-.014),(.17*s,.095,.019))
        for i in range(3):body.oval(boot,.009,[.14,.121,.126][i],.029+i*.083,.01,.005,.01,8)
        body.panel(linen,(-.15,.106,.324),(-.131,.124,.338),(-.116,.127,.33),(-.091,.132,.34),(-.087,.134,.323))
    torso=body.finish('Tailoring',root)
    head=Cut();F=head.form
    F(skin,[(-.005,.029,.038,.046),(.008,.047,.058,.03),(.037,.064,.073,.014),(.076,.073,.084,.005),(.104,.074,.084),(.15,.076,.087,-.004),(.193,.066,.074,-.009),(.22,.037,.04,-.01)],22,power=.88)
    F(skin,[(.048,.011,.011,.086),(.057,.017,.016,.092),(.067,.012,.016,.094),(.103,.009,.008,.08)],10)
    head.oval('884f40',0,.089,.03,.02,.004,.004)
    for s in (-1,1):
        head.oval(skin,s*.074,-.005,.069,.011,.014,.025)
        head.oval(hair,s*.031,.081,.102,.019,.004,.004)
        head.oval('47342c',s*.031,.082,.09,.013,.003,.0035)
        if not woman and seed%3:head.oval(hair,s*.014,.091,.043,.019,.008,.006)
    F(hair,[(.031,.055,.041,-.051),(.085,.077,.064,-.034),(.132,.081,.09,-.006),(.173,.078,.089),(.213,.056,.059)],20)
    if woman:
        head.oval(hair,0,-.098,.092,.068,.065,.06,16)
        for i in range(10):head.oval(hair,.069*cos(i*tau/10),.075*sin(i*tau/10),.139,.034,.031,.037)
        wide=u(.158,.21);F(cap,[(.151,.093,.11),(.168,wide,wide*.96),(.175,wide,wide*.96),(.161+.018,.113,.113),(.229,.106,.107),(.247,.083,.084)],32)
        F(trim,[(.179,.116,.116),(.214,.113,.114)],24)
        for i in range(6):head.oval(pick((trim,linen,coat)),.101+.021*sin(i*3),.046+.03*cos(i),.211+.02*sin(i),.025,.025,.023)
        for i in range(3):
            a=.084+i*.018;head.panel(trim,(a,0,.205),(a+.021,-.092,.288),(a+.042,-.165,.312+i*.013),(a+.039,-.064,.247))
    else:
        style=seed%4
        if style==0:F(wool,[(.135,.078,.104,.021),(.14,.081,.108,.021),(.152,.101,.113,.004),(.177,.1,.098,-.012),(.205,.064,.074,-.022),(.211,.03,.042,-.02)],22)
        else:
            if style==1:cap=ink
            brim=.113 if style==1 else .13
            F(cap,[(.134,.081,.099),(.136,brim,.143),(.143,brim,.143),(.145,.089,.102),(.204,.087,.1),(.236,.071 if style==1 else .086,.095),(.245,.046 if style==1 else .084,.09)],28)
            F(trim if cap!=ink else '302b29',[(.147,.091,.104),(.174,.09,.103)],24)
    skull=head.finish('Portrait',torso,(0,.018,.536))
    legs=[];arms=[]
    for s in (-1,1):
        a=Cut();a.form(pants if not woman else ink,[(-.459,.055,.059),(-.416,.073,.077),(-.36,.074,.084),(-.29,.077,.087),(-.127,.092,.109),(.008,.091,.111),(.04,.077,.089)],14)
        thigh=a.finish('Thigh',root)
        a=Cut();a.form(pants if not woman else ink,[(-.395,.073,.081),(-.38,.075,.087),(-.346,.068,.074),(-.319,.071,.081),(-.294,.065,.075),(-.148,.067,.078,-.014),(-.047,.069,.073),(.016,.072,.074),(.048,.058,.06)],14)
        shin=a.finish('Cuff',thigh,(0,0,-.43))
        a=Cut();a.form(boot,[(-.081,.054,.13,.055),(-.068,.056,.134,.055),(-.043,.054,.128,.055),(-.03,.05,.109,.039),(.013,.046,.069,.003),(.1,.045,.055)],16,power=.77)
        a.form(ink,[(-.085,.056,.135,.055),(-.076,.057,.135,.055)],16,power=.77)
        foot=a.finish('Oxfords',shin,(0,0,-.43));legs.append((s,thigh,shin,foot))
        a=Cut();r=.083 if woman else .071
        a.form(sleeve,[(-.33,.046,.05),(-.296,.055,.06),(-.248,.052,.059),(-.13,.063,.067),(-.063,r,r+.008),(-.014,r,r),(.026,.058,.059),(.041,.028,.031)],16)
        upper=a.finish('Sleeve',torso,(s*(.18 if woman else .194),0,.419))
        a=Cut();a.form(sleeve,[(-.262,.045,.049),(-.244,.046,.05),(-.145,.047,.055),(-.065,.052,.058),(.008,.054,.056),(.038,.038,.042)],14)
        a.form(linen,[(-.276,.039,.04),(-.25,.041,.043)],12)
        for j in range(3):a.oval(boot,s*.045,-.01,-.244+j*.017,.004,.006,.006,6)
        a.form(linen if woman else skin,[(-.391,.016,.026,.008),(-.373,.024,.038),(-.315,.027,.043),(-.269,.022,.03)],12);a.oval(linen if woman else skin,-s*.021,.027,-.329,.013,.021,.033)
        lower=a.finish('Glove',upper,(0,0,-.30));case=None
        if bag and s==side:
            a=Cut();c=pick(('503124','64422c','392722'));L=.154 if woman else .248;h=.15 if woman else .24
            a.block(c,0,0,-.078-h/2,.086,L,h/2);a.block(boot,0,0,-.094,.09,L+.004,.016)
            a.block(boot,0,0,-.006,.013,.069,.011)
            for d in (-1,1):
                a.block(boot,0,d*.059,-.042,.011,.01,.04);a.block(gold,0,d*.059,-.078,.017,.016,.005)
                a.block(boot,0,d*L*.68,-.078-h/2,.092,.012,h/2+.004);a.block(gold,s*.093,d*L*.68,-.13,.005,.017,.013)
                for t in (-1,1):a.block(boot,0,d*(L-.015),-.078-h/2+t*(h/2-.016),.089,.019,.019)
            case=a.finish('Valise',lower,(s*.015,0,-.35))
        arms.append((s,upper,lower,case))
    if read:
        a=Cut()
        for s in (-1,1):
            def rect(c,l,r,b,t,d):a.panel(c,*[(s*w,.37-.38*w+.39*v+d,.2+v) for w,v in [(l,b),(r,b),(r,t),(l,t)]])
            rect('c9bea5',0,.239,-.164,.195,0);rect('433d35',.013,.216,.133,.169,.001)
            for i in range(4):
                for j in range(26):rect('695f52',.012+i*.054,.012+i*.054+u(.036,.05),.113-j*.01,.116-j*.01,.001)
        a.finish('Morning edition',torso)
    if woman:
        a=Cut();a.form(coat,[(-.81,.256,.358,-.025),(-.788,.255,.355,-.025),(-.742,.244,.345,-.025),(-.58,.211,.29,-.013),(-.374,.184,.232),(-.19,.179,.18),(-.07,.18,.14),(.02,.149,.11)],48,pleat=.042)
        a.form(trim,[(-.792,.258,.36,-.025),(-.764,.254,.357,-.025)],48,pleat=.042);skirt=a.finish('Gored skirt',root)
    phase=R.random();stride=min(1.42,.78+.48*speed/H) if walk else 1;freq=speed/H/stride if walk else 0
    for f in range(1,146,2):
        t=(f-1)/24;cycle=t*freq+phase;p=tau*cycle;wave=t*1.62+phase*tau;sw=sin(p);amp=min(1,speed/H) if walk else 0
        h=.899-.032*cos(2*p-.27)*amp+.003*sin(wave);shift=.02*sw if walk else .019*sin(wave*.53)
        key(torso,f,(.022*sin(wave)-.04*amp,.021*sw*amp,-.099*cos(p)*amp+.045*sin(wave)),(shift,0,h))
        key(skull,f,((-.34 if read else -.024)+(.061 if chat else .019)*sin(wave*3),.037*cos(wave),(.054 if read else .205)*sin(wave*.81)+.07*cos(p)*amp))
        if woman:key(skirt,f,(.05*amp*sin(2*p),.022*sw*amp,.078*cos(p)*amp),(shift,0,h))
        for s,A,B,C in legs:
            q=(cycle+(0 if s==1 else .5))%1;rise=toe=0
            if walk:
                if q<.55:dy=(.275-q)*stride;toe=.105*max(0,1-q/.094)
                else:
                    w=(q-.55)/.45;dy=stride*(-.275*cos(pi*w)-.053*sin(tau*w));rise=.114*sin(pi*w)**1.4;toe=-.55*sin(pi*w)*(1-w)+.105*w
                rise=max(rise,.18*max(0,-sin(toe)),.078*max(0,sin(toe)))
            else:dy=s*.072
            dz=h-.085-rise;d=hypot(dy,dz);bend=acos(min(1,d/.86));ang=atan2(dy,dz)
            A.scale.z=max(1,d/.86);A.keyframe_insert('scale',index=2,frame=f)
            key(A,f,(ang+bend,0,0),(s*.087+shift*.4,0,h));key(B,f,(-2*bend,0,0));key(C,f,(toe-ang+bend,0,-s*.085))
        for s,A,B,C in arms:
            swing=-s*cos(p)*amp;pitch=-.148+swing*(.12 if C else .33);elbow=.24+.086*sin(wave)+.087*swing;out=.215 if C else .103
            if read:pitch=.13;elbow=1.51;out=.006
            elif chat and not C:pitch=.05+.125*sin(wave*1.7+s);elbow=.78+.48*sin(wave*1.7+s*1.4)
            key(A,f,(pitch,-s*out,0));key(B,f,(elbow,s*out*.73,0))
            if C:key(C,f,(-pitch-elbow+.052*sin(p+.5)*amp,s*out*.27,0))
    for f in (1,145):key(root,f,loc=(x-sin(heading)*speed*(f-1)/24,y+cos(heading)*speed*(f-1)/24,z) if walk else (x,y,z))
    for curve in root.animation_data.action.fcurves:
        for pt in curve.keyframe_points:pt.interpolation='LINEAR'
    return root
