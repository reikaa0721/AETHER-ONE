"""AETHER ONE · geostationary interchange, axial tether and power wings.

Lengths in 10 m units. World Y is local zenith. Angles use radians.
"""
import os
os.environ.setdefault("LP_NUM_THREADS","2")
import numpy as np, moderngl as gl
from math import sin,cos,pi

def unit(v):
    return v/np.linalg.norm(v,axis=-1,keepdims=True)

def build():
    meshes=[]
    rng=np.random.default_rng(2078)

    def surface(P,N,M,U,V):
        a=np.stack(np.broadcast_arrays(*np.moveaxis(P,-1,0),*np.moveaxis(N,-1,0),M,U,V),-1)
        meshes.append(a[..., (0,1,2,2,3,0),:].reshape(-1,9).astype('f4'))

    def ring(profile,n=144,count=1,gap=0):
        # closed swept shell. Each profile key specifies coating on next band.
        a=np.arange(count)[:,None]*2*pi/count+np.linspace(gap,2*pi/count-gap,n+1)
        ao=a[:,:-1].ravel()
        an=a[:,1:].ravel()
        t=np.stack([ao,an,an,ao],1)[:,None,:]
        co,si=np.cos(t),np.sin(t)
        r,y,m=np.array(profile).T
        r=r[None,:,None]
        y=y[None,:,None]
        r1,y1=[np.roll(x,-1,axis=1) for x in (r,y)]
        dr=r1-r
        dy=y1-y
        sel=np.array([0,0,1,1])
        R=r+dr*sel
        xyz=lambda r,y:np.stack(np.broadcast_arrays(r*co,y,r*si),-1)
        p=xyz(R,y+sel*dy)
        normal=unit(xyz(dy,-dr))
        if count>1:
            # Average neighbouring skin normals to soften rolled edges.
            grow=np.broadcast_to(normal,p.shape).copy()
            for i in (range(6,11) if y[0,0,0]>0 else range(2,7)):
                blend=unit(normal[:,i-1,0]+normal[:,i,0])
                grow[:,i-1,2:]=blend[:,None]
                grow[:,i,:2]=blend[:,None]
            normal=grow
        surface(p,normal,m[None,:,None],t*R,y+sel*dy)

    def band(r,y,h,m,n=48,ch=.01):
        c=min(ch,h*.38,r*.2)
        ring([[.018,y-h/2,m],[r-c,y-h/2,m],[r,y-h/2+c,m],[r,y+h/2-c,m],[r-c,y+h/2,m],[.018,y+h/2,m]],n)

    def rod(A,B,r,m,n=6):
        p=np.array(A)
        d=unit(np.subtract(B,A))
        e=unit(np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]))
        f=np.cross(e,d)
        a=np.arange(n)[:,None]*2*pi/n+np.array([0,1,1,0])*2*pi/n
        N=np.sin(a)[...,None]*e+np.cos(a)[...,None]*f
        P=p+np.array([0,0,1,1])[:,None]*np.subtract(B,A)+r*N
        surface(P,N,m,a*r,P[...,1])

    boxv=np.array([[-1,-1,-1],[-1,-1,1],[-1,1,1],[-1,1,-1],[1,-1,-1],[1,-1,1],[1,1,1],[1,1,-1]])
    faces=np.array([[0,1,2,3],[4,5,6,7],[0,1,5,4],[3,2,6,7],[0,3,7,4],[1,2,6,5]])
    P=boxv[faces]
    N=P.mean(axis=1)[:,None,:]
    def box(p,size,m,rot=0,tilt=0):
        c,s=cos(rot),sin(rot)
        a,b=cos(tilt),sin(tilt)
        mat=np.array([[c,0,s],[b*s,a,-b*c],[-a*s,b,a*c]])
        surface((P*size*.5)@mat+p,N@mat,m,[0.,1.,1.,0.],[0.,0.,1.,1.])

    # Axial carbon ribbons and the stepped elevator terminal.
    for x in (-.045,.045):
        box((x,0,0),(.068,300,.056),10)

    band(.331,0,13.6,0)
    for k in [-1,1]:
        for y,h,r,m in [
                (0.62,1.22,1.37,2),(1.39,.29,1.43,5),(1.70,.29,1.48,1),
                (2.15,.52,1.15,0),(2.52,.31,1.22,2),(2.64,.061,1.23,3),(2.88,.24,.91,5),
                (3.3,.53,.98,2),(3.65,.072,1,3),(3.79,.18,.93,1),
                (4.54,1.29,.72,2),(5.3,.18,.81,1),(5.48,.11,.8,3),
                (5.84,.6,.57,1),(6.46,.55,.48,2),(6.91,.31,.3,0),
                (7.12,.09,.36,6),(7.24,.13,.29,1)]:
            band(r,y*k,h,m,ch=.041)
        for t in np.arange(12)*pi/6:
            pt=lambda r,y,z=0:(cos(t)*r-z*sin(t),k*y,sin(t)*r+z*cos(t))
            box(pt(1.39,.65),(.13,1.06,.36),1,t)
            box(pt(.755,4.58),(.1,1.05,.14),0,t)
            box(pt(.84,2.14),(.97,.32,.12),1,t)
            rod(pt(1.03,3.18),pt(.83,5.32),.041,1)
            if cos(t*3)>.8:
                rod(pt(.8,5.23),pt(.8,7.35),.016,1)
                box(pt(.8,7.35),(.035,.043,.038),7,t)

    # Twin transfer decks and single panoramic habitat.
    for y,r in ((-.89,5.05),(0,7.25)):
        if y<0:
            ring([(r-.5,y-.18,1),(r,y-.18,1),(r+.05,y-.13,5),(r+.05,y+.11,2),
                  (r-.03,y+.2,2),(r-.49,y+.2,1)])
            continue
        ring([(6.57,-.39,0),(7.43,-.39,1),(7.63,-.19,5),(7.63,.16,1),
              (7.53,.32,0),(6.72,.32,1),(6.53,.14,5),(6.53,-.16,1)],240)
        for k in [-1,1]:
            y0=.29*k
            # Shell module split lines
            profile=[(6.35,.14,1),(6.51,.125,0),(6.64,.245,0),
                     (7.51,.245,2),(7.72,.147,3),(7.75,.21,9),(7.66,.37,9),
                     (7.48,.52,9),(7.32,.575,9),(6.78,.55,2),
                     (6.54,.46,1),(6.38,.32,1)]
            if k<0:
                profile=[(r,-y,profile[i-1][2]) for i,(r,y,m) in reversed(list(enumerate(profile)))]
            ring(profile,7,36,.0018)
            # Pinstripe lights, maintenance rails
            for r,h,rr,m in [(7.64,.14,.014,6),(6.52,.135,.016,7),(7,.57,.05,1),(6.9,.58,.018,1)]:
                ring([(r-rr,k*h-rr/2,m),(r+rr,k*h-rr/2,m),(r+rr,k*h+rr/2,m),(r-rr,k*h+rr/2,m)],240)
        for t in np.arange(72)*pi/36:
            loc=lambda r,y,z=0:(cos(t)*r-z*sin(t),y,sin(t)*r+z*cos(t))
            box(loc(7.66,0),(.1,.35,.046),1,t)
            if cos(6*t)>.99:
                box(loc(7.63,0),(.32,.74,.42),0,t)
                box(loc(7.825,0),(.08,.69,.36),3,t)
                for dk in (-1,1):
                    box(loc(7.874,.26*dk),(.05,.114,.296),1,t)
                    box(loc(7.899,.26*dk),(.05,.094,.247),2,t)
                    for dc in (-1,1):
                        box(loc(7.906,.245*dk,.13*dc),(.024,.252,.018),1,t)
                        box(loc(7.928,.26*dk,.088*dc),(.009,.082,.021),0,t)
                        box(loc(7.935,.26*dk,.088*dc),(.008,.054,.01),6,t)
                    box(loc(7.928,.26*dk),(.007,.042,.074),4,t)
                    for j in range(4):
                        box(loc(7.89,(.116+.019*j)*dk),(.048,.009,.214),1,t)
                box(loc(7.88,0),(.04,.17,.22),4,t)
                box(loc(7.9,0),(.03,.165,.219),1,t)
                box(loc(7.92,0),(.03,.142,.197),4,t)
                box(loc(7.94,-.042),(.01,.007,.114),7,t)
                # Paired grab rails with stanchions and recessed fasteners.
                for side in [-1,1]:
                    z=.165*side
                    rod(loc(7.93,-.158,z),loc(7.93,.158,z),.006,2)
                    for y in [-.15,0,.15]:
                        rod(loc(7.86,y,z),loc(7.93,y,z),.009,1)
                    for y in [-.29,-.215,.215,.29]:
                        rod(loc(7.90,y,.103*side),loc(7.934,y,.103*side),.007,0)
                # Luminous station insignia on the six docking locks.
                for d in (-1,1):
                    box(loc(7.941,.012,.026*d),(.008,.083,.018),6,t,d*.53)
                box(loc(7.943,-.009),(.008,.019,.017),6,t)
            if cos(t*12)>.99:
                for dk in (-1,1):
                    box(loc(7.775,.366*dk),(.044,.078,.577),0,t)
                    box(loc(7.802,.366*dk),(.012,.039,.49),1,t)
                    box(loc(7.812,.366*dk,.207),(.017,.032,.063),6,t)
                    rod(loc(7.729,.244*dk),loc(7.769,.354*dk),.045,1)
            for k in (1,-1):
                box(loc(7.21,.564*k),(.175,.024,.53),1 if rng.random()<.3 else 2,t)
                box(loc(6.735,.55*k),(.12,.044,.45),0,t)
                if rng.random()>.67:
                    box(loc(6.735,.593*k),(.085,.043,.24),2,t)
    # Six pressurized spokes with cable stays and diagonal cross bracing
    for t in np.arange(6)*pi/3:
        loc=lambda r,y,z=0:(cos(t)*r-z*sin(t),y,sin(t)*r+z*cos(t))
        box(loc(3.75,0),(5.35,.42,.59),0,t)
        box(loc(3.87,.226),(5.44,.08,.38),1,t)
        for i in range(10):
            box(loc(1.64+i*.5,.292),(.46,.065,.3),2,t)
        for k in (-1,1):
            rod(loc(1.27,0,.29*k),loc(6.59,0,.29*k),.14,2,10)
            rod(loc(1.22,1.65*k),loc(6.54,.37*k,-.23),.052,1)
            rod(loc(1.22,1.65*k),loc(6.54,.37*k,.23),.052,1)
            rod(loc(.9,3.51*k),loc(6.58,.38*k),.023,1)
            for i in range(8):
                rod(loc(1.4+i*.55,.11*(-1)**i,.426*k),loc(1.95+i*.55,-.11*(-1)**i,.426*k),.024,1)
        rod(loc(1.37,-.93),loc(4.6,-.93),.092,1)
        box(loc(4.82,-.52),(.57,1.23,.43),1,t)
        box(loc(4.82,-.6),(.62,.36,.53),2,t)
        box(loc(3.36,0),(.75,.76,1.01),1,t)
        for k in (-1,1):
            box(loc(3.36,0,k*.52),(.69,.7,.061),2,t)
            box(loc(3.36,0,k*.57),(.44,.415,.056),4,t)
            box(loc(3.36,0,k*.61),(.38,.355,.031),1,t)
            box(loc(3.36,.071,k*.64),(.21,.049,.037),6,t)
            box(loc(3.36,-.236,k*.581),(.4,.031,.038),3,t)
        box(loc(3.36,.41),(.62,.1,.86),2,t)
        box(loc(3.36,.49),(.48,.08,.42),0,t)
        box(loc(3.36,.55),(.33,.073,.31),5,t)
        box(loc(3.36,.61),(.33,.049,.31),2,t)

    # Power wings. Double faces and structural grid.
    for k in (-1,1):
        for y in (-2.13,):
            rod((k*.9,y,0),(k*15.97,y,0),.107,1,10)
            for i in range(28):
                x=k*(1.1+i*.52)
                rod((x,y,.19*(-1)**i),(x+.52*k,y,-.19*(-1)**i),.033,2)
            for z in (-.19,.19):
                rod((k*1.18,y,z),(k*15.94,y,z),.05,2)
            for b in range(4):
                x=(9.13+b*1.86)*k
                box((x,y,0),(1.67,.27,.48),1)
                for d in (-1,1):
                    tilt=-1.24
                    tile=lambda z,dy=0:(x,y+d*sin(tilt)*z+dy,d*cos(tilt)*z)
                    for j in range(4):
                        box(tile(.902+j*1.2),(1.746,.041,1.172),8,0,tilt)
                    for dx in (-.885,0,.885):
                        p0=np.add(tile(.24),[dx,0,0])
                        p1=np.add(tile(5.08),[dx,0,0])
                        rod(p0,p1,.019,1)
                    box(tile(5.1),(1.795,.054,.048),1,0,tilt)
                    box(tile(5.1,.03),(.089,.048,.047),6,0,tilt)
    # Consistent front-face winding to cull interior geometry.
    tris=np.concatenate(meshes).reshape(-1,3,9)
    tri=tris[:,:,:3]
    face=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    rev=(face*tris[:,0,3:6]).sum(-1)<0.
    tris[rev]=tris[rev,::-1]
    return tris.reshape(-1,9)


VERT='''#version 330
in vec3 p,n,params;
uniform mat4 VP,shadowVP;
out vec3 position,normal,uvw,ls;
void main(){
    gl_Position=VP*vec4(p,1.);
    position=p;
    normal=n;
    uvw=params;
    ls=(shadowVP*vec4(p+n*.007,1.)).xyz*.5+.5;
}
'''

FRAG='''#version 330
in vec3 position,normal,uvw,ls;
out vec4 frag;
uniform vec3 light,eye;
uniform sampler2DShadow shadows;
float hash(vec2 p){
    vec3 x=fract(p.xyx*vec3(.1031,.1030,.0973));
    x+=dot(x,x.yzx+33.33);
    return fract((x.x+x.y)*x.z);
}
float grid(vec2 p,float width){
    vec2 fw=max(fwidth(p),vec2(.0001));
    vec2 d=.5-abs(fract(p)-.5);
    vec2 a=smoothstep(vec2(width)-fw*.5,vec2(width)+fw*.5,d);
    a=mix(a,vec2(1.-width*2.),smoothstep(.38,.90,fw));
    return min(a.x,a.y);
}
void main(){
    int m=int(uvw.x+.5);
    vec3 N=normalize(normal),V=normalize(eye-position),R=reflect(-V,N);
    vec2 uv=uvw.yz;
    vec3 base=vec3(.041,.048,.066);
    vec3 glow=vec3(0.);
    float gloss=.44;
    float env=.95;
    if(m==1){
        base=vec3(.26,.29,.36);
        gloss=.85;
    } else if(m==2){
        base=vec3(.61,.66,.74);
        gloss=.34;
        env=.66;
    } else if(m==9){
        vec2 tile=vec2(uv.x*17.18873/length(position.xz),uv.y*5.);
        float a=hash(floor(tile));
        base=vec3(.59,.65,.72)*(.7+.19*grid(tile,.009)+.11*a);
        gloss=.24+.45*a;
        env=.9;
    } else if(m==10){
        base=vec3(.32,.38,.46);
        glow=vec3(.12,.18,.23);
    } else if(m==3){
        base=vec3(.7,.23,.053);
        glow=vec3(.057,.01,0.);
        gloss=.57;
    } else if(m==4||m==5){
        base=vec3(.015,.035,.052);
        gloss=1.;
        env=1.3;
        vec2 st=uv*vec2(12.,17.5)+vec2(.3,.52);
        float h=hash(floor(st));
        float window=grid(st,.176);
        float inset=grid(st,.08);
        vec2 detail=fract(st);
        base*=mix(3.4,1.,inset);
        float shade=mix(.51,1.,detail.y)+.09*smoothstep(.2,.3,detail.x);
        glow=mix(vec3(1.,.465,.14),vec3(.6,.78,1.),smoothstep(.57,.76,h))*step(.19,h)*h*h*window*1.55*shade;
        if(m==4)glow=vec3(0.);
    } else if(m==6){
        glow=vec3(.71,1.,1.6)*3.;
    } else if(m==7){
        glow=vec3(1.,.42,.086)*2.;
    } else if(m==8){
        vec2 cell=uv*vec2(6.,4.);
        float h=hash(floor(cell));
        float seam=grid(cell,.019);
        float gap=grid(cell*5.,.028);
        float grain=.41*h+.59*gap;
        base=mix(vec3(.23,.25,.29),vec3(.006,.025,.091)*grain,seam);
        env=.57;
        gloss=.19+.07*h;
    }
    float occlusion=texture(shadows,vec3(ls.xy,ls.z-.00025));
    float key=max(0.,dot(N,light));
    float bounce=.021+.058*max(0.,-N.y);
    float fres=pow(max(0.,1.-abs(dot(N,V))),3.);
    float reflection=max(dot(R,light),0.);
    vec3 blue=vec3(.335,.58,1.);
    vec3 sun=vec3(1.,.966,.942);
    vec3 col=base*(sun*occlusion*key*.85+blue*bounce);
    col+=gloss*sun*occlusion*((m==8?2.2:6.)*pow(reflection,m==8?125.:70.)+pow(reflection,12.)*.3);
    col+=env*(.016+fres*.29)*blue*(.15+smoothstep(.03,.16,-R.y));
    col+=env*pow(max(0.,dot(R,normalize(vec3(.9,.08,-.7)))),23.)*blue*.28;
    // Reflected Earth limb on glass, anodised panels and the cell covers.
    float arc=dot(R,normalize(vec3(-.44,-.75,.5)));
    float horizon=exp(-abs(arc-.67)*64.);
    vec3 ocean=vec3(.016,.065,.16)*smoothstep(.66,.74,arc);
    col+=(ocean+vec3(.24,.47,.85)*horizon)*(gloss*.45+fres*.34);
    if(m==5){
        vec2 pane=uv*vec2(12.,17.5)+vec2(.3,.52);
        float rail=grid(pane*vec2(3.,1.),.055);
        float sill=smoothstep(.50,.80,fract(pane.y));
        glow*=.68+.28*rail+.42*sill;
        col+=vec3(.024,.05,.085)*(1.-rail);
    }
    col+=glow;
    col=clamp((col*(2.54*col+.03))/(col*(2.43*col+.59)+.14),0.,1.);
    frag=vec4(pow(col,vec3(.4545)),1.);
}
'''

def camera(eye,focus,roll):
    direction=unit(np.subtract(eye,focus))
    side=unit(np.cross([0,1,0],direction))
    up=np.cross(direction,side)
    rot=np.array([side*cos(roll)+up*sin(roll),up*cos(roll)-side*sin(roll),direction])
    out=np.eye(4)
    out[:3,:3]=rot
    out[:3,3]=-rot@eye
    return out

class Hub:
    screen=None
    def __init__(self):
        c=self.c=gl.create_standalone_context(backend='egl')
        c.enable(gl.DEPTH_TEST)
        self.buf=c.buffer(build().tobytes())
        p=self.p=c.program(vertex_shader=VERT,fragment_shader=FRAG)
        self.vao=c.vertex_array(p,[(self.buf,'3f 3f 3f','p','n','params')])
        light=unit(np.array([-.89,.49,.48]))
        vp=np.diag([1/15.,1/15.,-1./26.,1.])@camera(light*18,[0,0,0],0)
        self.shadow=c.depth_texture((3072,3072))
        self.shadow.repeat_x=self.shadow.repeat_y=False
        depth=c.framebuffer(depth_attachment=self.shadow)
        depth.use()
        depth.clear()
        shader=c.program(vertex_shader='''#version 330
        in vec3 p;
        uniform mat4 VP;
        void main(){gl_Position=VP*vec4(p,1.);}
        ''',fragment_shader='''#version 330
        void main(){}
        ''')
        shader['VP'].write(vp.T.astype('f4').tobytes())
        mesh=c.vertex_array(shader,[(self.buf,'3f 24x','p')])
        mesh.render()
        c.enable(gl.CULL_FACE)
        p['light'].value=tuple(light)
        p['shadowVP'].write(vp.T.astype('f4').tobytes())
        self.shadow.use(0)

    def draw(self,t,w,h):
        c=self.c
        c.__enter__()
        if self.screen is None or self.screen.size!=(w,h):
            if self.screen:
                self.screen.release()
            self.screen=c.simple_framebuffer((w,h),components=4)
        self.screen.use()
        self.screen.clear(0,0,0,0)
        # Each plate uses its own travel direction and lens
        tx=ty=0.
        if t<16:
            u=(t-14)/2
            u=1-(1-u)**1.75
            az=1.94-.69*u
            dist=12.8+5.95*u
            elev=.395+.16*u
            roll=-.28+.25*u
            focus=(.5,0.,3.9-3.*u)
            focal=1.78
        elif t<32:
            u=(t-29)/3
            az=.93+.36*u
            dist=32.8+4.4*u
            elev=.41+.12*u
            roll=.155-.075*u
            focus=(0,-.23,0)
            tx=.32
            focal=1.94
        elif t<60:
            u=(t-56)/4
            # Approach the forward lock on a tangent, braking before the insignia.
            u=.24*u+.76*u*u*(3.-2.*u)
            az=1.56-.515*u
            dist=26.-16.05*(1.-(1.-u)**1.6)
            elev=-.225+.234*u
            roll=-.102+.148*u
            focus=(3.95*u,-.41+.41*u,1.42+5.43*u)
            focal=2.26
        elif t<62:
            u=(t-60)/2
            u=.58*u+.42*u*u*(3.-2.*u)
            az=.92-.64*u
            dist=11.-1.7*u
            elev=-.26+.2*u
            roll=-.27+.21*u
            focus=(11.36-2.2*u,-1.6,0)
            focal=1.75
        else:
            u=(t-66)/2
            az=2.65-.43*u
            dist=15+12*u
            elev=.828-.29*u
            roll=.32-.35*u
            focus=(-1.6+1.6*u,0.,.48)
            focal=1.72
        eye=np.array([dist*cos(az)*cos(elev),dist*sin(elev),dist*sin(az)*cos(elev)])
        if 60<=t<62:
            eye+=focus
        near=.12
        far=230
        proj=np.array([[focal*h/w,0,-tx,0],[0,focal,-ty,0],
                       [0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1,0]])
        vp=proj@camera(eye,focus,roll)
        self.p['VP'].write(vp.T.astype('f4').tobytes())
        self.p['eye'].value=tuple(eye)
        self.vao.render()
        return np.frombuffer(self.screen.read(components=4),dtype=np.uint8).reshape(h,w,4)[::-1]

_hub=None
def frame(t,w,h):
    global _hub
    if _hub is None:
        _hub=Hub()
    return _hub.draw(t,w,h)

if __name__=='__main__':
    from PIL import Image
    import time
    for t in [14,15.95,29,31.95,56,58,59.9,60,61,61.96,66,67.95]:
        st=time.perf_counter()
        f=frame(t,960,540)
        print(t, time.perf_counter()-st)
        Image.fromarray(f[:,:,:3]).save('hub%.2f.jpg'%t,quality=95)
    print('1080:')
    ts=time.perf_counter()
    for t in np.arange(14,14.3,.1):
        f=frame(t,1920,1080)
    print((time.perf_counter()-ts)*250)
