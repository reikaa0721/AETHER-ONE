"""Equatorial port. Real-time rasterization, two-pass planar reflections, directional shadows and spectral waves."""
import os
os.environ.setdefault("LP_NUM_THREADS","2")
import moderngl as gl
import numpy as np
from math import pi,cos,sin,tan,sqrt
from functools import lru_cache
from random import Random
def unit(x):
    return x/np.linalg.norm(x)
def view(p,r):
    f=unit(np.subtract(r,p)); s=unit(np.cross(f,[0,1,0])); u=np.cross(s,f)
    a=np.eye(4); a[:3,:3]=[s,u,-f]; a[:3,3]=-a[:3,:3]@p
    return a
def wave():
    n=1024
    rng=np.random.default_rng(2)
    k=np.fft.fftfreq(n)*n
    x,y=k[None,:],k[:,None]
    q=(x*x+y*y+0.0001)**.5
    s=np.fft.fft2(rng.standard_normal((n,n)))*(0.5+(1.4*x+.6*y)**2/q**2)*np.exp(-1300/q**2-(q/362)**2)/q**2.15
    p=np.stack([np.fft.ifft2(s*f).real for f in (x*1j,y*1j,30,x**2/140)],axis=-1)
    return np.clip(p/p.std(axis=(0,1))*42+128,0,255).astype('u1')

def atmosphere_map():
    """Spherical cylindrical map covering the equatorial flight arc."""
    import cv2
    nx,ny=4096,640
    rng=np.random.default_rng(801)
    def clouds(nx0,ny0,n):
        data=0
        for i in range(n):
            k=2**i
            r=rng.standard_normal((ny0*k,nx0*k),dtype='f4')
            data+=cv2.resize(r,(nx,ny),interpolation=cv2.INTER_CUBIC)*(.62**i)
        return data
    y=np.linspace(0,.37,ny,dtype='f4')[:,None]
    high=clouds(11,36,6)
    high=np.clip((high+.2)*.21,0,.5)*np.clip(7*y,0,1)
    cum=clouds(21,12,7)
    gate=np.minimum((y-.009)*95,2.4-y*46)
    opacity=np.clip((cum*.74+gate-.36)*2.1,0,1)
    shade=np.zeros_like(cum)
    for step in [2,7,17,34,58,100]:
        shade+=np.clip((np.roll(cum,(-step,-step),axis=(0,1))-cum)*.27+.036,0,.23)
    opacity*=np.clip(.36+7*y,0,1)
    return np.clip(np.stack([high,opacity,shade],axis=-1)*255,0,255).astype('u1')
def geometry():
    faces=[]
    dark=(.055,.082,.123); blue=(.042,.108,.195); iron=(.19,.22,.26); steel=(.42,.46,.49); silver=(.72,.755,.79); white=(.9,.92,.94)
    orange=(.93,.295,.05); light=(2.0,1.8,1.45)
    rng=Random(4)
    def quad(a,b,c,d,n,col):
        attr=(*n,*col)
        A=(*a,*attr); B=(*b,*attr); C=(*c,*attr); D=(*d,*attr)
        faces.extend((A,B,C,A,C,D))
    def cylinder(x,z,y,r,h,m,r2=None,N=48):
        if r2 is None:r2=r
        for j in range(N):
            a=j*2*pi/N;b=(j+1)*2*pi/N
            A=(x+r*cos(a),y,z+r*sin(a)); B=(x+r*cos(b),y,z+r*sin(b)); C=(x+r2*cos(b),y+h,z+r2*sin(b)); D=(x+r2*cos(a),y+h,z+r2*sin(a))
            quad(A,B,C,D,(cos((a+b)/2),(r-r2)/h,sin((a+b)/2)),m)
            if r2:faces.extend([(*v,0,1,0,*m) for v in (C,D,(x,y+h,z))])
    def section(y,r,h,col,r2=None):
        cylinder(0,0,y,r,h,col,r2,N=72)
    def beam(a,b,w,col,h=None):
        dx,dy,dz=[b[i]-a[i] for i in range(3)]
        d=sqrt(dx**2+dz**2); L=sqrt(d*d+dy*dy)
        if d==0:dx=1e-8; d=dx
        X=(-dz/d,0,dx/d);Y=(-dx/d*dy/L,d/L,-dz/d*dy/L);Z=(dx/L,dy/L,dz/L)
        pts=[]
        for base in (a,b):
            for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1)):
                pts.append(tuple(base[i]+(sx*X[i]*w+sy*Y[i]*(h or w))*.5 for i in range(3)))
        for j,n in enumerate((Y,tuple(-i for i in X),tuple(-i for i in Y),X)):
            k=(j+1)%4
            quad(pts[j],pts[k],pts[k+4],pts[j+4],n,col)
        quad(*pts[:4],tuple(-i for i in Z),col); quad(*pts[4:],Z,col)
    def axis(a):
        def p(r,y,b=0):return (r*cos(a)-b*sin(a),y,r*sin(a)+b*cos(a))
        return p
    def ring(r,y,w,h,col,N=120,every=1,gap=.0):
        for j in range(0,N,every):
            beam(axis((j+gap)*2*pi/N)(r,y),axis((j+1-gap)*2*pi/N)(r,y),w,col,h)
    # Semisubmersible lower foundation
    section(-.45,1.35,.76,iron,1.3)
    section(.23,1.46,.31,silver,1.61)
    section(.53,1.62,.25,dark)
    section(.68,1.68,.11,silver)
    section(.79,1.68,.015,steel)
    for r,w,h,y,c in [(3.56,.68,.24,.22,iron),(3.56,.85,.14,.38,silver),(3.56,.75,.19,.51,blue),(3.56,.93,.06,.63,white),(3.56,.87,.03,.668,steel),(3.92,.017,.008,.69,white),(3.81,.009,.01,.69,white),(3.25,.016,.01,.69,orange)]:
        ring(r,y,w,h,c)
    ring(3.95,.51,.036,.1,silver,132,2,.41)
    ring(1.57,.71,.045,.17,silver,132,3,.28)
    ring(1.45,.813,.012,.01,white)
    ring(1.2,.818,.018,.012,orange)
    # Moorings, gantries, roadways and distributed secondary service towers
    for j in range(8):
        a=j*pi/4+.18; p=axis(a)
        x,_,z=p(3.62,0)
        cylinder(x,z,-.32,.51,.52,iron,.47,24)
        cylinder(x,z,.1,.47,.07,orange,N=24)
        cylinder(x,z,.18,.47,.21,silver,.42,24)
        cylinder(x,z,.66,.42,.11,silver,.36,24)
        cylinder(x,z,.77,.36,.09,dark,N=24)
        cylinder(x,z,.86,.38,.045,white,N=24)
        cylinder(x,z,.905,.345,.01,steel,N=24)
        beam(p(1.28,.52),p(3.7,.49),.54,steel,.23)
        beam(p(1.58,.641),p(3.7,.599),.43,dark,.03)
        for s in [-1,1]:
            beam(p(1.44,.64,.24*s),p(3.3,.62,.24*s),.042,white,.075)
            beam(p(1.56,.68,.185*s),p(3.2,.64,.185*s),.019,white,.01)
            beam(p(1.4,.29,.155*s),p(3.3,.24,.155*s),.084,iron)
            beam(p(3.5,.81,.245*s),p(3.27,1.08,.21*s),.075,silver)
            beam(p(3.28,1.04,.21*s),p(.51,2.87,.16*s),.013,steel)
            if j%2==0:
                beam(p(3.7,.9,.144*s),p(3.83,1.71,.09*s),.086,white,.055)
                beam(p(3.83,1.7,.09*s),p(3.92,.88,.185*s),.023,silver)
                beam(p(3.83,1.71,.09*s),p(3.08,.67,.18*s),.01,silver)
                beam(p(3.83,1.71,.09*s),p(4.83,.45,.2*s),.01,silver)
        if j%2==0:
            beam(p(3.83,1.71,-.11),p(3.83,1.71,.11),.09,orange)
            beam(p(3.83,1.7),p(3.83,1.94),.018,iron)
            beam(p(3.83,1.94),p(3.83,1.96),.027,light)
            beam(p(3.9,.32),p(5.46,.32),.64,steel,.165)
            for side in [-1,1]:
                beam(p(4.2,.402,.28*side),p(5.46,.402,.28*side),.02,white)
                for m in range(3):
                    x,_,z=p(4.26+.5*m,0,.21*side)
                    cylinder(x,z,-.09,.09,.35,iron,N=8)
            beam(p(4.02,.45),p(4.48,.45),.42,silver,.21)
            beam(p(4.12,.55),p(4.4,.55),.26,iron,.09)
        else:
            cylinder(x,z,.92,.223,.22,silver,.19,20)
            cylinder(x,z,1.14,.198,.08,blue,N=20)
            cylinder(x,z,1.22,.215,.034,white,N=20)
            cylinder(x,z,1.254,.037,.44,steel,.009,8)
        if j%2==0:
            for s in [-1,1]:
                for m in range(4):
                    r=4.64+.22*m
                    beam(p(r,.285,s*.33),p(r,.414,s*.33),.04,dark)
                    beam(p(r,.414,s*.33),p(r,.426,s*.33),.042,orange)
                    beam(p(r,.425,s*.23),p(r+.085,.425,s*.23),.051,silver)
            for s in [-1,1]:
                beam(p(4.47,.41,s*.091),p(5.41,.41,s*.091),.009,white)
                for k in range(6):
                    beam(p(4.48+.16*k,.41,s*.171),p(4.565+.16*k,.41,s*.171),.019,orange)
            if j!=4:
                b=.489
                beam(p(4.58,.053,b),p(5.75,.053,b),.25,iron,.118)
                beam(p(4.61,.127,b),p(5.7,.127,b),.256,silver,.038)
                beam(p(4.69,.176,b),p(5.63,.176,b),.213,blue,.071)
                beam(p(4.74,.216,b),p(5.61,.216,b),.238,white,.023)
                beam(p(4.76,.248,b),p(5.06,.248,b),.146,white,.091)
                beam(p(4.79,.298,b),p(4.93,.298,b),.192,blue,.052)
                beam(p(4.79,.335,b),p(4.93,.335,b),.192,silver,.017)
                beam(p(4.89,.349,b),p(4.89,.5,b),.014,steel)
                for m in range(4):
                    beam(p(5.12+m*.113,.241,b),p(5.21+m*.113,.241,b),.173,steel,.051)
                for s in [-1,1]:
                    beam(p(4.51,.14,b),p(4.65,.14,b+s*.121),.031,silver,.054)
                    beam(p(4.6,.082,b+.094*s),p(5.707,.082,b+.094*s),.087,white,.03)
        for k in range(9):
            q=axis(a+.12+.068*k)
            for b in range(2):
                r=3.31+b*.19
                beam(q(r-.085,.701,-.02),q(r+.085,.701,-.02),.215,blue,.035)
            if k%2==1:
                beam(q(3.32,.746),q(3.6,.746),.038,silver)
                beam(q(3.26,.71),q(3.26,.95),.016,silver)
                beam(q(3.26,.95),q(3.26,.968),.024,light)
        for k in range(12):
            b=.127+k*.048
            q=axis(a+b)
            h=rng.uniform(.04,.23); c=rng.choice([steel,silver,white])
            beam(q(1.24,.815+h*.5),q(1.4,.815+h*.5),.05,c,h)
        # bridge cross-braces
        for i in range(11):
            r=1.44+.158*i
            for s in (-.16,.16):
                beam(p(r,.29 if i%2 else .48,s),p(r+.158,.48 if i%2 else .29,s),.04,silver)
    # Central cable anchor with layered cladding, tension struts and docking collars
    for y,r,h,c,r2 in [
        (.8,1.12,.22,silver,1.065),(1.,1.08,.13,dark,1.08),(1.12,1.14,.055,white,1.14),
        (1.17,1.04,.74,iron,.69),(1.9,.74,.13,silver,.69),(2,.68,1.53,iron,.35),
        (3.42,.41,.25,silver,.38),(3.67,.36,.58,dark,.245),(4.25,.34,.11,silver,.34),
        (4.36,.35,.06,orange,.35),(4.42,.305,.25,white,.18),(4.66,.15,.17,dark,.15),
        (4.83,.177,.06,silver,.17),(4.89,.145,.111,white,.07),(5,.041,15,iron,.041)]:
        section(y,r,h,c,r2)
    for y in np.arange(1.24,1.9,.109):section(y,1.11-(y-1.19)*.48,.031,silver)
    for y in np.arange(2.04,3.58,.12):section(y,.705-(y-2.04)*.21,.026,steel)
    for y in [2.26,2.77,3.24,3.83,3.92,4.01,4.10]:
        section(y,.71-(y-2)*.199,.037,white)
    for j in range(12):
        p=axis(j*pi/6+.18)
        beam(p(1.16,.81),p(.82,1.95),.134,white,.12)
        beam(p(.82,1.95),p(.45,3.55),.131,silver,.12)
        beam(p(.45,3.55),p(.355,4.24),.092,white,.053)
        beam(p(.78,2.37),p(.598,3.13),.084,white,.056)
        if j%3==0:
            beam(p(1.56,.81),p(.44,3.51),.137,white,.136)
            beam(p(1.28,1.73),p(.7,3.06),.084,silver,.117)
            beam(p(.53,3.4),p(.53,4.43),.018,steel)
            beam(p(.53,4.43),p(.53,4.465),.03,light)
            beam(p(.055,4.81),p(.055,20),.015,silver)
    for j in range(20):
        p=axis(j*pi/10)
        for i in [1.11,1.24,1.66,2.12,2.71,3.38]:
            r=1.14-(i-1.1)*.31
            beam(p(r,i),p(r+.024,i),.027,light,.012)
    for j in range(3):
        p=axis(.29+j*2*pi/3)
        for m in range(63):
            beam(p(.059,5.04+m*.131),p(.059,5.061+m*.131),.022,steel)
    return np.array(faces,dtype='f4')
SHARED='''
uniform mat4 sun;
uniform vec3 light;
uniform sampler2DShadow sm;
uniform vec3 eye;
float shadow(vec3 p){
    vec3 v=(sun*vec4(p,1)).xyz*.5+.5;
    return (max(abs(v.x-.5),abs(v.y-.5))<.499 && v.z<1.)?texture(sm,vec3(v.xy,v.z-.00036)):1.;
}
vec3 atmosphere(vec3 d){
    float s=max(0.,dot(d,light));
    return mix(vec3(.095,.265,.5),vec3(.755,.825,.86),exp(-7.*abs(d.y)))+vec3(1.,.69,.4)*(.35*pow(s,9.)+.235*pow(s,75.)+.72*pow(s,340.));
}
'''
VERTEX="""#version 330
uniform mat4 cam;
in vec3 position,normal,color;
out vec3 n,p,c;
void main(){n=normal;p=position;c=color;gl_Position=cam*vec4(p,1);}
"""
MODEL="#version 330\n"+SHARED+"""
in vec3 n,p,c;
out vec4 frag;
void main(){
    if(p.y<0.) discard;
    vec3 d=normalize(p-eye);
    vec3 N=normalize(n);
    float s=shadow(p)*max(0.,dot(N,light));
    vec3 r=reflect(d,N);
    float vfloor=smoothstep(.04,.7,p.y);
    float ao=(.83+.17*vfloor)*(.76+.24*smoothstep(-.2,.4,N.y)+.24*abs(N.x));
    vec3 rgb=c*ao*(vec3(.48,.565,.66)*(.79+.21*N.y)+vec3(1.21,1.1,.93)*s);
    rgb+=vec3(1.,.81,.63)*s*pow(max(0.,dot(r,light)),100.)*2.5;
    rgb+=atmosphere(r)*vec3(.19,.26,.31)*(.3+.7*pow(1.-abs(dot(N,d)),3.))*clamp(.45+r.y,0.,1.);
    if(c.r>1.)rgb=c;
    vec2 coord=floor(vec2(21.*(p.x+p.z),33.*p.y));
    float h=fract(52.982*fract(dot(coord,vec2(.06711056,.00583715))));
    if(c.r<.12 && N.y<.2 && p.y>.37){
        vec2 panel=fract(vec2(21.*(p.x+p.z),33.*p.y));
        rgb+=vec3(1.,.833,.63)*step(.88,h)*(1.-smoothstep(.25,.4,length(panel-.5)));
    }
    rgb*=.92+.08*h;
    rgb=mix(rgb,vec3(.365,.51,.66),smoothstep(13.,30.,length(p-eye))*.5);
    frag=vec4(rgb,1.);
}
"""
PLANE="""#version 330
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(2.*uv-1.,1,1);
}
"""
SEA="#version 330\n"+SHARED+"""
uniform sampler2D waves,reflection,cloudbank,foreground;
uniform mat3 rays;
uniform float u;
in vec2 uv;
out vec4 frag;
void main(){
    vec4 model=texture(foreground,uv);
    if(model.a>.999){ frag=model;return; }
    vec3 d=normalize(rays*vec3(uv*2.-1.,1.));
    vec3 sky=atmosphere(d);
    float hit=-eye.y/min(-.0001,d.y);
    vec3 pp=eye+hit*d;
    vec2 p=pp.xz;
    vec3 col=sky;
    if(d.y>.0001){
        vec3 cloud=texture(cloudbank,vec2(atan(d.x,-d.z)*.40+.41,d.y/.37)).rgb;
        vec3 cumulus=mix(vec3(1.1,1.04,.99),vec3(.58,.674,.74),cloud.b);
        col=mix(mix(sky,vec3(.89,.92,.95),cloud.r),cumulus,cloud.g)+vec3(1.,.74,.36)*pow(max(0.,dot(d,light)),14.)*.12;
    }
    if(d.y<-.003){
        vec4 w=texture(waves,p*.032+u*vec2(-.009,.005));
        vec4 b=texture(waves,p.yx*.112+u*vec2(.008,-.025));
        vec4 g=texture(waves,p*.412+u*vec2(.034,.043));
        vec2 v=(w.xy-.5)*.29+(b.yx-.5)*.21+(g.xy-.5)*.19;
        vec3 n=normalize(vec3(v.x,1.,v.y));
        vec3 r=reflect(d,n);
        float s=shadow(pp);
        float fres=pow(clamp(1.+dot(n,d),0.,1.),4.);
        vec4 refl=texture(reflection,uv+v*vec2(.31,.62)*min(1.,max(0.,(length(p)-.5)*.25)));
        float sunDot=max(0.,dot(light,r));
        float q=w.z+b.z*.5+g.z*.25;
        vec3 deep=mix(vec3(.005,.025,.063),vec3(.013,.19,.321),smoothstep(.1,1.52,q))*(.46+.54*s);
        vec3 waveColor=mix(vec3(.11,.27,.52),sky,1.-smoothstep(.01,.57,abs(r.y)))*(.064+.78*fres);
        col=deep+mix(waveColor,refl.rgb*(.48+.52*fres),refl.a);
        col+=s*(1.-refl.a)*vec3(1.,.83,.58)*(.55*pow(sunDot,65.)+4.*pow(sunDot,520.));
        float foam=abs(length(p)-3.62);
        float froth=max(1.-foam*1.4,1.-abs(length(p)-1.36)*2.);
        col+=vec3(.42,.62,.73)*smoothstep(1.73,2.17,froth+q*.77+w.w*.36)*(.53+.47*s);
        col=mix(col,sky,1.-exp(-max(0.,hit-14.)*.0053));
    }
    frag=vec4(col*(1.-model.a)+model.rgb,1.);
}
"""
@lru_cache(1)
def setup(w,h):
    ctx=gl.create_standalone_context(backend="egl")
    shadow=ctx.depth_texture((2048,2048)); shadow.filter=(gl.LINEAR,gl.LINEAR)
    sf=ctx.framebuffer(depth_attachment=shadow)
    mesh=ctx.buffer(geometry())
    shader=ctx.program(vertex_shader=VERTEX,fragment_shader=MODEL)
    obj=ctx.simple_vertex_array(shader,mesh,'position','normal','color')
    sp=ctx.program(vertex_shader=VERTEX,fragment_shader='#version 330\nvoid main(){}')
    casting=ctx.vertex_array(sp,[(mesh,'3f 24x','position')])
    mirror=ctx.program(vertex_shader=VERTEX,fragment_shader="""#version 330
in vec3 n,p,c;
out vec4 frag;
void main(){
    if(p.y<0.)discard;
    frag=vec4(c*(.18+max(dot(n,vec3(.84,.24,-.56)),0.)*.42),1.);
}
""")
    mirror_obj=ctx.simple_vertex_array(mirror,mesh,'position','normal','color')
    L=unit(np.array([.84,.239,-.56]))
    sun=np.diag([1/7,1/7,-1/28,1])@view(10*L,[0,0,0])
    sf.use()
    sf.clear()
    ctx.enable(gl.DEPTH_TEST)
    sp['cam'].write(sun.T.astype('f4').tobytes())
    casting.render()
    data=wave()
    tex=ctx.texture((1024,1024),4,data)
    tex.build_mipmaps()
    bank=ctx.texture((4096,640),3,atmosphere_map())
    bank.build_mipmaps()
    bank.repeat_y=False
    def fb(size):return ctx.framebuffer(ctx.texture(size,4),ctx.depth_renderbuffer(size))
    refl=fb((w//3,h//3));out=fb((w,h))
    aa=fb((int(w*1.5),int(h*1.5)))

    ocean=ctx.program(vertex_shader=PLANE,fragment_shader=SEA)
    ocean['foreground']=4; ocean['cloudbank']=3; ocean['waves']=1; ocean['reflection']=2
    bg=ctx.vertex_array(ocean,[])
    for p in [shader,ocean]:
        p['light'].value=tuple(L)
        p['sun'].write(sun.T.astype('f4').tobytes())
        p['sm']=0
    def render(u):
        shadow.use(0);tex.use(1); bank.use(3)
        eye=np.array([1.7-9.35*u,5.85-2.24*u,12.64+.9*u-u*u*4.65])
        right=unit(np.cross([0.,1.,0.],eye))
        target=-2.5*right+np.array([0.,1.92,0.])
        ang=.385-.039*u
        f=1/tan(ang)
        cam=view(eye,target)
        m=np.diag([f*h/w,f,-1.,1.]);m[2,3]=-.2;m[3,2]=-1.;m[3,3]=0
        vp=m@cam
        refl.use();refl.clear()
        mirror['cam'].write((vp@np.diag([1,-1,1,1])).T.astype('f4').tobytes())
        mirror_obj.render()
        refl.color_attachments[0].use(2)
        aa.use();aa.clear()
        shader['cam'].write(vp.T.astype('f4').tobytes())
        shader['eye'].value=tuple(eye)
        obj.render()
        ocean['eye'].value=tuple(eye)
        ocean['u'].value=u
        ocean['rays'].write((cam[:3,:3].T@np.diag([w/h/f,1/f,-1])).T.astype('f4').tobytes())
        aa.color_attachments[0].use(4)
        out.use();out.clear()
        ctx.depth_func='<='
        bg.render(vertices=3)
        return np.frombuffer(out.read(components=3),np.uint8).reshape(h,w,3)[::-1].copy()
    return render
def frame(t,w,h):return setup(w,h)((t-26)/3.)
if __name__=='__main__':
    from PIL import Image
    import time
    for i in range(5):
        t=time.process_time()
        a=frame(26+.75*i,1920,1080)
        print(i,time.process_time()-t)
        Image.fromarray(a).resize((960,540)).save('anchor%d.jpg'%i,quality=96)
