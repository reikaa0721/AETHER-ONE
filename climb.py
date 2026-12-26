"""Procedural AETHER twin-drive climber. Y is radial, +Z points outboard."""
import os
os.environ.setdefault('LP_NUM_THREADS','2')
import math
from functools import lru_cache
import numpy as np
import moderngl as gl

vs="""#version 330
uniform mat4 VP;
uniform mat4 lightVP;
uniform float travel;
uniform float blast;
in vec3 point;
in vec3 normal;
in vec3 part;
in vec3 spin;
in float material;
out vec3 N,P,L,UV;
flat out int mat;
void main() {
    mat=int(material);
    vec3 p=point, n=normal;
    if (spin.z!=0.) {
        float a=spin.z*travel;
        float c=cos(a), s=sin(a);
        mat2 r=mat2(c,s,-s,c);
        p.xy=r*(p.xy-spin.xy)+spin.xy;
        n.xy=r*n.xy;
    }
    UV=point;
    UV.y+=mat==8?travel*.32:0.;
    P=p+blast*part;
    N=n;
    L=(lightVP*vec4(P,1.)).xyz*.5+.5;
    gl_Position=VP*vec4(P,1.);
}"""
fs="""#version 330
in vec3 N,P,L,UV;
flat in int mat;
uniform vec3 eye;
uniform vec3 sun;
uniform sampler2DShadow shadows;
uniform float charge;
uniform float travel;
out vec4 color;
const vec3 cyan=vec3(.48,.81,1.);
const vec3 gold=vec3(1.,.72,.38);
const vec3 pearl=vec3(.92,.94,.97);
const vec3 moon=vec3(.59,.74,1.);
const vec3 body[12] = vec3[](pearl,vec3(.51,.55,.61),vec3(.13,.155,.2),
 vec3(.058,.076,.11),vec3(.008,.028,.07),vec3(.9,.49,.18),
 cyan,gold,vec3(.26,.32,.41),vec3(1.),vec3(.24,.43,.57),vec3(.006,.02,.05));
const float gloss[12] = float[](.31,.8,.45,.14,.86,.62,.0,.0,.52,.0,.57,.44);
float sq(float x){return x*x;}
void main(){
    vec3 n=normalize(N);
    vec3 v=normalize(eye-P);
    vec3 r=reflect(-v,n);
    float F=pow(max(0.,1.-abs(dot(v,n))),3.);
    float light=max(0.,dot(n,sun));
    float vis=1.;
    if(all(greaterThan(L.xy,vec2(0)))&&all(lessThan(L.xy,vec2(1)))){
      vis=texture(shadows,L-vec3(0,0,.00037+.00068*(1.-light)));
    }
    float ao=.63+.37*smoothstep(.3,1.8,abs(P.x)+abs(P.z)*.55);
    vec3 albedo=body[mat];
    vec3 shade=vec3(.095,.119,.146)+moon*(.06+.125*max(0.,-n.y))+
      vec3(.37,.44,.55)*max(0.,dot(n,vec3(.8,.32,-.5)));
    vec3 dif=shade*ao+light*vis*vec3(.95,.93,.90);
    float spec=max(0.,dot(sun,r));
    float strip=dot(r,vec3(.34,.1,.935));
    float strip2=dot(r,vec3(-.88,.43,.12));
    vec3 studio=moon*(.14+.11*r.y+.47*smoothstep(.12,.18,-r.y)+.36*exp(-sq((r.y+.15)*12.)));
    studio+=vec3(.9,.94,1.)*(.97*exp(-sq((strip-.62)*11.))+.74*exp(-sq((strip2-.52)*18.)));
    studio+=vec3(.86,.97,1.)*(.38*exp(-sq((strip-.32)*58.))+.32*exp(-sq((strip-.27)*40.)));
    studio+=vec3(1.,.96,.91)*(1.56*pow(spec,36.)+1.2*pow(spec,170.))*vis;
    float shiny=gloss[mat];
    float reflectivity=shiny*(.26+.56*F);
    if(mat==1||mat==5)reflectivity*=1.7;
    vec3 col=albedo*dif+studio*reflectivity*(.62+.38*vis);
    if(mat==4||mat==11) {
      col+=vec3(.02,.03,.05)*smoothstep(.1,.6,n.x);
    }
    if(mat==8) {
      float mark=abs(fract(UV.y*1.8)-.5);
      col*=1.-.52*smoothstep(.435,.472,mark);
      if(abs(UV.z)<.185)col+=cyan*.37*smoothstep(.44,.465,mark);
    }
    if(mat==6||mat==7||mat==9)col=albedo*1.11;
    if(mat==10) {
        float wave=exp(-sq((fract(.216*P.y-travel*.116)-.5)*6.));
        col+=cyan*(.1+charge*(.50+.86*wave));
    }
    if(mat==1 || mat==5){
        float sweep=smoothstep(.34,.79,sin(-P.x*1.36+P.y*.96-.93*P.z+1.4));
        float polish=.018*sin(UV.y*403.+UV.x*2.11)+.028*sin(UV.y*293.-UV.x*71.1);
        col=col*(.71+.21*sweep+polish)+(.11+.22*sweep)*studio;
    }
    col+=moon*F*.16;
    color=vec4(col/(.93+.045*col),1.);
}"""
def unit(p):
    return p/np.linalg.norm(p)

def model(macro=False):
    vertices,faces=[],[]
    count=0
    drift=np.zeros(3)
    spin=np.zeros(3)
    def add(v,n,f,mat):
        nonlocal count
        v=v.reshape(-1,3)
        data=np.empty((len(v),13),dtype='f4')
        data[:,:3]=v
        data[:,3:6]=n.reshape(-1,3)
        data[:,6:9]=drift
        data[:,9:12]=spin
        data[:,12]=mat
        vertices.append(data)
        faces.append(f.reshape(-1)+count)
        count+=len(v)
    def lathe(pos,profile,mat=1,axis=1,k=48):
        a=np.arange(k)[:,None]*2*np.pi/k
        radial=np.zeros((k,3))
        radial[:,(axis+1)%3]=np.cos(a[:,0])
        radial[:,(axis+2)%3]=np.sin(a[:,0])
        along=np.eye(3)[axis]
        pp=np.asarray(profile)
        center=np.asarray(pos)
        p=center+pp[None,:,0,None]*along+pp[None,:,1,None]*radial[:,None,:]
        dy,dr=np.diff(pp,axis=0).T
        lens=np.sqrt(dy**2+dr**2)
        n=radial[:,None,:]*(dy/lens)[None,:,None]-along*(dr/lens)[None,:,None]
        # independent hard edges on each profile ring
        pts=np.stack([p[:,:-1],p[:,1:]],axis=-2)
        normals=np.repeat(n[:,:,None,:],2,axis=2)
        left=np.arange(0,k*len(dy)*2,2)
        right=np.roll(left,-len(dy))
        inds=np.stack((left,right,left+1,left+1,right,right+1),axis=1)
        if len(profile)>=6:
            for j in range(1,len(profile)-1):
                d1,d2=normals[:,j-1,1],normals[:,j,0]
                if np.dot(d1[0],d2[0])>.79:
                    smoothed=(d1+d2)*.5
                    normals[:,j-1,1]=smoothed
                    normals[:,j,0]=smoothed
        add(pts,normals,inds,mat)
    def cyl(pos,h,r,mat=1,axis=1,k=32,cap=False):
        a=h*.5
        shape=[(-a,r),(a,r)]
        if cap: shape=[(-a,0)]+shape+[(a,0)]
        lathe(pos,shape,mat,axis,k)
    def box(pos,size,mat=1,rot=0,axis=1):
        signs=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
        center=np.asarray(pos)
        verts,norms=[],[]
        for d in range(3):
            for s in (-1,1):
                n=np.eye(3)[d]*s
                verts.extend(n+signs@np.roll(np.eye(3),-d-1,axis=0)[:2])
                norms.extend([n]*4)
        vs=np.array(verts)*np.array(size)*.5
        ns=np.array(norms)
        if rot:
            c,s=math.cos(rot),math.sin(rot)
            ids=[(axis+1)%3,(axis+2)%3]
            R=np.array([[c,s],[-s,c]])
            vs[:,ids]=vs[:,ids]@R
            ns[:,ids]=ns[:,ids]@R
        faces=np.arange(0,24,4)[:,None]+[0,1,2,0,2,3]
        faces[::2]=faces[::2,::-1]
        add(vs+center,ns,faces,mat)
    box((0,0,0),(.084,260,.45),8)
    for z in (-.235,.235):
        cyl((0,0,z),260,.041,1,k=10)
        cyl((0,0,z*1.24),260,.012,2,k=6)
    for s in (-1,1):
        x=s*1.20
        drift=np.array([s*1.1,0,0])
        if not macro:
            # pressure cylinder and observation decks
            cyl((x,0,0),3.85,.512,2,k=60,cap=True)
            for yy in (-1.40,-.70,0,.70,1.40):
                lathe((x,yy,0),[(-.341,.517),(-.322,.545),(-.278,.553),(-.048,.553),(-.03,.538)],0,k=60)
                cyl((x,yy+.142,0),.333,.529,4,k=60)
                for h,r,m in [(-.015,.544,1),(.009,.537,2),(.294,.543,2),(.32,.551,1)]:
                    cyl((x,yy+h,0),.024,r,m,k=60)
                for j in range(24):
                    a=j*math.pi/12
                    dx,dz=math.sin(a),math.cos(a)
                    box((x+.531*dx,yy+.137,.531*dz),(.036,.286,.013),2,a)
                    if (j*7+int(yy*10))%11<5:
                        box((x+.53*dx,yy+.046,.53*dz),(.071,.016,.009),7,a)
                for j in range(8):
                    a=j*math.pi/4
                    box((x+.551*math.sin(a),yy-.16,.551*math.cos(a)),(.009,.231,.006),1,a)
            for q in (-1,1):
                drift=np.array([s*1.1,q*.68,0])
                def shell(profile,mat):
                    lathe((x,0,0),[(q*y,r) for y,r in profile[::q]],mat,k=60)
                shell([(1.75,0),(1.75,.527),(1.795,.555),(1.907,.555),(1.933,.537)],1)
                shell([(1.929,.547),(1.96,.558),(1.991,.558)],5)
                shell([(1.991,.549),(2.05,.546),(2.225,.508),(2.39,.438),(2.504,.332),(2.575,.198),(2.601,.082),(2.603,0)],0)
                cyl((x,q*2.042,0),.02,.55,2,k=60)
                cyl((x,q*2.59,0),.03,.143,2,k=36,cap=True)
                cyl((x,q*2.609,0),.012,.081,6,k=24,cap=True)
                drift=np.array([s*1.1,0,0])
                for zsign in (-1,1):
                    z=.555*zsign
                    box((x,q*.918,z),(.115,1.83,.07),1)
                    box((x,q*1.108,z*1.06),(.062,1.35,.015),2)
                    box((x,q*1.247,z*1.073),(.018,.537,.009),6)
                    for y in (.38,1.789):
                        box((x,q*y,z),(.186,.088,.116),1)
            # Structural beam and cooling fins
            drift=np.array([s*.51,0,0])
            box((s*.701,0,0),(.181,4.194,.604),2)
            for z in (-.327,.327):
                box((s*.67,0,z),(.082,4.368,.068),1)
            for j in range(-16,17):
                box((s*.70,j*.124,0),(.216,.048,.694),1 if j%6==0 else 3)
            for q in (-1,1):
                for y in (.407,1.795):
                    cyl((s*.936,q*y,0),.588,.196,1,0,k=16,cap=True)
                box((s*.611,q*2.08,0),(.41,.229,.62),1)
        if macro:
            drift=np.array([s*.45,0,0])
            for zsign in (-1,1):
                cyl((s*.664,0,zsign*.41),4.14,.054,1,k=12)
                box((s*.667,0,zsign*.369),(.125,4.18,.083),2)
            for y in (-1.943,1.943,0):
                cyl((s*.663,y,0),.919,.041,1,2,12)
                cyl((s*.666,y,0),.611,.069,2,2,12)
        # Regenerative traction wheels
        for y in (-1.667,-.953,-.357,.357,.953,1.667):
            if abs(y)==.953: continue
            X=.366*s
            drift=np.array([s*.241,0,0])
            spin=np.array([X,y,s])
            cyl((X,y,0),.51,.324,3,2,32,True)
            for q in (-1,1):
                def disc(z,h,r,m,cap=True,k=32):
                    cyl((X,y,q*z),h,r,m,2,k,cap)
                disc(.255,.043,.313,1)
                disc(.292,.062,.290,2)
                disc(.309,.027,.275,5)
                disc(.333,.031,.252,2)
                for j in range(16):
                    a=j*math.pi/8
                    box((X+math.cos(a)*.203,y+math.sin(a)*.203,q*.355),(.093,.024,.044),5 if j%2 else 1,a+.219,2)
                if macro:
                    disc(.373,.019,.286,1,False,56)
                    disc(.383,.007,.284,5,False,56)
                    disc(.371,.009,.252,10,False,56)
                    for j in range(16):
                        a=j*math.pi/8
                        box((X+math.cos(a)*.206,y+math.sin(a)*.206,q*.381),(.058,.012,.009),2,a+.219,2)
                disc(.359,.032,.176,1)
                disc(.381,.022,.156,10)
                drift=np.array([s*.241,0,q*.42])
                disc(.405,.037,.132,2)
                disc(.437,.036,.089,1)
                if macro:
                    disc(.416,.013,.13,1)
                    disc(.429,.015,.091,5)
                    disc(.439,.012,.082,2)
                for j in range(6):
                    a=j*math.pi/3
                    cyl((X+math.cos(a)*.11,y+math.sin(a)*.11,q*.433),.024,.012,1,2,6,True)
                drift=np.array([s*.241,0,0])
            spin=np.zeros(3)
        for zsign in (-1,1):
            drift=np.array([s*.45,0,zsign*.62])
            for q in (-1,1):
                z=zsign*.47
                for y in (.357,1.667):
                    box((s*.537,q*y,z),(.312,.075,.081),1)
                    cyl((s*.366,q*y,z),.079,.08,2,2,20,True)
                    cyl((s*.366,q*y,z*1.09),.018,.051,1,2,8,True)
                    if macro:
                        cyl((s*.366,q*y,zsign*.521),.012,.041,3,2,8,True)
                        cyl((s*.366,q*y,zsign*.527),.016,.026,1,2,6,True)
                        cyl((s*.366,q*y,zsign*.537),.008,.014,2,2,6,True)
                        box((s*.537,q*y,zsign*.512),(.133,.039,.01),2)
                        box((s*.537,q*y,zsign*.518),(.104,.011,.01),5)
                # V-braces sandwich the roller bank
                for side in (-1,1):
                    box((s*.495,q*(1.012+side*.32),z),(.054,.716,.063),1,q*s*side*.37,2)
                    if macro:
                        box((s*.495,q*(1.012+side*.32),zsign*.501),(.027,.489,.008),2,q*s*side*.37,2)
                        box((s*.495,q*(1.012+side*.32),zsign*.507),(.013,.393,.005),5,q*s*side*.37,2)
                box((s*.661,q*.998,z),(.079,1.996,.097),2)
                box((s*.661,q*1.189,z*1.106),(.038,1.103,.01),10)
                for y in (.362,1.018,1.667):
                    box((s*.666,q*y,z*.859),(.136,.092,.259),1)
                    if macro:
                        cyl((s*.666,q*y,zsign*.539),.012,.041,2,2,16,True)
                        cyl((s*.666,q*y,zsign*.546),.012,.027,1,2,8,True)
                        cyl((s*.666,q*y,zsign*.553),.006,.015,2,2,6,True)
            drift=np.array([s*.16,0,zsign*.048])
            box((s*.35,0,zsign*.201),(.436,2.92,.078),3)
            for q in (-1,1):
                for j in range(11):
                    box((s*.361,q*(.744+j*.051),zsign*.353),(.358,.027,.114),1)
                box((s*.357,q*2.029,zsign*.31),(.54,.181,.27),0)
                box((s*.357,q*2.028,zsign*.45),(.432,.064,.017),2)
                box((s*.343,q*2.028,zsign*.462),(.301,.023,.012),6)
    return np.vstack(vertices),np.concatenate(faces).astype('u4')
def camera(target,yaw,elev,distance,tilt):
    a,e,r=np.deg2rad([yaw,elev,tilt])
    v=np.array([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)])
    pos=target+distance*v
    right=unit(np.cross(np.array([0,1,0]),v))
    up=unit(np.cross(v,right))
    x=right*math.cos(r)+up*math.sin(r)
    y=up*math.cos(r)-right*math.sin(r)
    view=np.eye(4)
    view[:3,:3]=[x,y,v]
    view[:3,3]=-view[:3,:3]@pos
    return pos,view

def smooth(t):
    x=max(0.,min(1.,t))
    return x*x*(3.-2.*x)

@lru_cache(1)
def init(w,h):
    ctx=gl.create_standalone_context(backend='egl')
    prog=ctx.program(vertex_shader=vs,fragment_shader=fs)
    mask=ctx.program(vertex_shader=vs,fragment_shader='#version 330\nvoid main(){}')
    v,i=model()
    vb,ib=ctx.buffer(v),ctx.buffer(i)
    main=ctx.vertex_array(prog,[(vb,'3f 3f 3f 3f 1f','point','normal','part','spin','material')],ib)
    depth=ctx.vertex_array(mask,[(vb,'3f 12x 3f 3f 4x','point','part','spin')],ib)
    v,i=model(True)
    vb,ib=ctx.buffer(v),ctx.buffer(i)
    drive=ctx.vertex_array(prog,[(vb,'3f 3f 3f 3f 1f','point','normal','part','spin','material')],ib)
    drivedepth=ctx.vertex_array(mask,[(vb,'3f 12x 3f 3f 4x','point','part','spin')],ib)
    dim=896
    shadow=ctx.depth_texture((dim,dim))
    shadow.repeat_x=shadow.repeat_y=False
    fbo=ctx.framebuffer(depth_attachment=shadow)
    img=ctx.simple_framebuffer((w,h),components=4)
    ctx.enable(gl.DEPTH_TEST|gl.CULL_FACE)
    return ctx,prog,mask,main,depth,drive,drivedepth,shadow,fbo,img

def frame(t,w,h,anchors=None):
    ctx,prog,mask,main,depth,drive,drivedepth,shadow,fbo,img=init(w,h)
    ctx.__enter__()
    blast=0
    target=np.zeros(3)
    xcenter=.5
    focal=2.28
    sunangle=-42
    sunslope=38
    if t<18:
        u=(t-12)*.5
        # Carry the cable velocity into the shot and ease into a parallel track.
        u=1-(1-u)**1.47
        yaw=69-53*u
        elev=-40+58*u
        dist=4.9+4.65*u
        tilt=-22+13*u
        target[1]=2.3-2.88*u
        travel=t*12.
        xcenter=.56-.13*u
    elif t<29:
        u=(t-22)/4
        yaw=42-66*u
        elev=15-30*u
        dist=7.45+3.1*smooth(u*2.5)
        tilt=18-7*u
        xcenter=.634
        blast=smooth((u-.09)*2.05)*(1-smooth((u-.788)*4.7))
        travel=t*2.1
        sunangle=-55
    elif t<48:
        u=(t-39)/3
        main,depth=drive,drivedepth
        target[:]=[0,.85-1.52*u,.38]
        yaw=-17+45*u
        elev=21-48*u
        dist=3.37+.42*u
        tilt=-12+18*u
        xcenter=.745
        blast=.04
        travel=t*4.
        sunangle=-48
        sunslope=27
    else:
        u=(t-64)/2
        target[1]=1.62-2.24*u
        yaw=-63+34*u
        elev=54-21*u
        dist=19-8.55*u
        tilt=38+7*u
        xcenter=.39+.21*u
        travel=t*17.
        sunangle=59
        sunslope=29
    eye,view=camera(target,yaw,elev,dist,tilt)
    near,far=.1,140
    proj=np.array([[focal*h/w,0,1-2*xcenter,0],[0,focal,0,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1,0]])
    if anchors is not None:
        # Use the animated vertices of the exploded capsule, not static image positions.
        for base,offset in [((-.366,1.667,.437),(-.241,0,.42)),((-1.20,-1.26,.53),(-1.10,0.,0.))]:
            p=np.r_[np.array(base)+blast*np.array(offset),1]
            q=proj@view@p
            anchors.append((960*(1+q[0]/q[3]),540*(1-q[1]/q[3])))
    sun,light=camera(np.zeros(3),sunangle,sunslope,8.,0)
    lightvp=np.diag([.238,.238,-.0833333,1.])@light
    lightvp[2,3]-=8*.0833333
    for p in [mask,prog]:
        p['travel'].value=travel
        p['blast'].value=blast
    mask['VP'].write(lightvp.T.astype('f4').tobytes())
    fbo.use()
    fbo.clear()
    depth.render()
    img.use()
    img.clear()
    prog['VP'].write((proj@view).T.astype('f4').tobytes())
    prog['lightVP'].write(lightvp.T.astype('f4').tobytes())
    prog['eye'].value=tuple(eye)
    prog['sun'].value=tuple(unit(sun))
    prog['charge'].value=.23+1.12*smooth((t-39)*1.52)*(1.-smooth((t-41.6)*2.5))+.12*math.sin(t*8.)
    shadow.use(0)
    main.render()
    return np.frombuffer(img.read(components=4),np.uint8).reshape(h,w,4)[::-1]

if __name__=='__main__':
    from PIL import Image
    import sys,time
    w,h=768,432
    if len(sys.argv)>1: w=int(sys.argv[1]);h=w*9//16
    samples=[12.1,13,13.98,22,23,24,25,25.9,39,40.5,41.95,64.1,65.98]
    for t in samples:
        start=time.process_time()
        data=frame(t,w,h)
        print(t,'cpu ms:',round(1000*(time.process_time()-start),2))
        im=Image.fromarray(data)
        bg=Image.new('RGB',im.size,(4,7,12))
        bg.paste(im,mask=im.split()[3])
        bg.save('climb%s.jpg'%t,quality=92)
