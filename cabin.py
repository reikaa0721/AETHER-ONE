"""Observation deck. Parametric section profiles, layered dolly and lens reflections."""
from functools import lru_cache
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

def sat(x):
    return np.clip(x,0,1)
def grid(w,h,k):
    return np.meshgrid(np.arange(w,dtype='f')/k,np.arange(h,dtype='f')/k)
def blur(a,s):
    return cv2.GaussianBlur(a,(0,0),s)
def remap(src,x,y):
    return cv2.remap(src,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def box(x,y,w,h,r):
    p=np.abs(x)-w+r; q=np.abs(y)-h+r
    return np.hypot(np.maximum(0,p),np.maximum(0,q))+np.minimum(0,np.maximum(p,q))-r
def color(c):
    return np.array(c,dtype='f')
def paint(a,b,t):
    a+=(b-a)*t[:,:,None]
def shine(a,b,t):
    a+=color(b)*t[:,:,None]
def byte(a):
    return np.clip(a+.5,0,255).astype(np.uint8)

# Each profile key defines a signed distance along the cross section,
# cold ambient reflection and variable Earth light reflection.
PROFILE=[
(-6,(11,18,29),(10,17,25)),(-3,(7,10,13),(3,7,12)),(-1,(2,4,5),(3,3,5)),
(0,(26,39,59),(66,96,143)),(1,(55,79,117),(142,182,241)),
(2,(14,21,36),(49,69,106)),(3,(5,9,13),(5,12,23)),(5,(1,2,6),(6,10,15)),
(7,(5,9,15),(13,19,27)),(9,(2,3,6),(5,7,12)),(12,(7,10,18),(14,23,38)),
(13,(32,44,61),(79,109,153)),(15,(20,34,49),(78,104,150)),
(17,(8,12,19),(28,44,65)),(18,(2,4,7),(7,11,16)),
(19,(8,14,22),(18,27,39)),(24,(4,7,12),(17,22,31)),
(25,(22,28,38),(38,55,69)),(26,(1,2,3),(0,0,0)),(29,(1,2,4),(0,0,0)),
(31,(23,29,40),(31,57,80)),(33,(47,62,77),(124,151,181)),
(35,(40,53,71),(174,194,226)),(39,(27,40,51),(140,166,205)),
(50,(21,32,45),(108,140,181)),(68,(16,22,33),(101,135,172)),
(80,(16,21,29),(88,116,148)),(85,(13,18,26),(82,108,133)),
(88,(12,15,21),(66,89,112)),(91,(9,13,19),(32,47,62)),
(94,(7,10,15),(14,22,30)),(96,(7,8,13),(6,9,12)),
(97,(29,37,45),(48,61,79)),(98,(3,4,5),(3,3,3)),
(101,(1,2,3),(0,0,0)),(102,(17,21,29),(33,44,59)),
(103,(7,9,13),(5,11,15)),(113,(6,8,11),(4,7,13)),
(114,(25,32,40),(78,89,103)),(115,(2,3,6),(2,2,4)),
(119,(1,2,4),(0,0,0)),(122,(10,13,20),(7,10,14)),
(126,(25,31,39),(22,36,46)),(135,(19,25,33),(32,45,62)),
(142,(12,16,20),(23,30,41)),(162,(9,13,18),(12,19,28)),
(191,(12,16,21),(14,21,30)),(211,(10,14,18),(9,14,21)),
(220,(6,9,13),(4,7,12)),(222,(2,3,4),(0,0,0)),
(226,(3,4,6),(0,0,0)),(228,(21,25,32),(11,15,22)),
(233,(9,11,14),(7,10,15)),(350,(6,8,11),(3,5,9)),(700,(3,4,6),(0,0,0))]
def rim(k,w,h):
    x,y=grid(w,h,k)
    x-=w/(2*k); y-=h/(2*k)
    u=x-39+.014*y
    v=y+40-.018*x
    d=box(u,v,627,362,212)
    d+=.000045*u*u+.000091*v*v
    dy,dx=np.gradient(d)
    # Brightest bounce along the sill and the right reveal.
    L=sat(.39+.48*k*dy+.16*k*dx+.20*np.sin(x*.005+y*.002)+.08*np.cos(y*.017-x*.012))
    L+=.3*np.exp(-((x-400)**2+(y-290)**2)/54000)
    profile=np.array([[v[0],*v[1],*v[2]] for v in PROFILE],dtype='f')
    lut=np.array([np.interp(np.arange(-10,720,.2),profile[:,0],profile[:,i]) for i in range(1,7)],dtype='f').T
    indexes=np.clip(((d+10)*5).astype(np.int32),0,len(lut)-1)
    a=lut[indexes,:3]+L[:,:,None]*lut[indexes,3:]
    # Panel seams and recessed pins.
    c=(u-.023*v+110)%356
    a*= (1-sat(1.6-np.abs(c-178))*sat(d-113)*.8)[:,:,None]
    shine(a,[18,23,29],sat(1-np.abs(c-180))*sat(d-113))
    pin=np.hypot((u+110+50)%100-50,d-107)
    pin=np.minimum(pin,np.hypot((v+40+50)%100-50,d-107)+sat(400-np.abs(u))*30)
    pin+=sat(np.abs(u)-450)*sat(np.abs(v)-150)*50
    a*= (1-.9*sat(3.1-pin))[:,:,None]
    shine(a,[83,97,119],sat(1.8-abs(pin-2))*sat((d-106)*.35))
    # Curved recessed incandescent practicals.
    dist=np.hypot(d-108,np.maximum(np.abs(v)-199,0))
    glow=208/(20+dist*dist)+.16*np.exp(-dist/80)
    lamp=sat(4.8-dist)
    shine(a,(73,40,17),glow)
    shine(a,(125,137,153),lamp)
    # Secondary glints on the interior metal.
    glow=(.19*np.exp(-((d-83)/18)**2)+.61*np.exp(-((d-37)/3)**2)+.63*np.exp(-((d-14)/.93)**2)+.24*np.exp(-((d-130)/4)**2))*np.exp(-(v/242)**6)
    shine(a,(155,94,43),glow)
    # Reflected glass and slight haze near edges.
    alpha=sat((d+1)*k+.5)
    edge=np.exp(np.minimum(0,d)/27)
    paint(a,color([52,84,117])+edge[:,:,None]*color([40,60,81]),1-alpha)
    alpha=np.maximum(.01+.16*edge,alpha)
    rnd=np.random.default_rng(194)
    a+=rnd.standard_normal((h,w,1),dtype='f')*(.88+a*.018)
    return np.dstack((byte(a),byte(255*alpha)))

def seat(k,w,h):
    x,y=grid(w,h,k)
    x-=301;y-=579
    u=x+.097*y
    v=y-.088*x+.00017*x*x
    rng=np.random.default_rng(99)
    n=rng.standard_normal((h,w),dtype='f')
    a=np.zeros((h,w,3),dtype='f')
    alpha=np.zeros((h,w),dtype='f')
    def draw(d,rgb):
        alpha[:]=np.maximum(alpha,sat(.5-d*k))
        paint(a,rgb,sat(.5-d*k))
    def line(d,center,r):
        return np.exp(-((d-center)/r)**2)
    # Seat frame, two metal supports.
    for j in (-123,120):
        d=box(u-j,v,20,134,8)
        l=(u-j+20)/40
        arm=color([13,20,28])+color([83,109,143])*(.07*sat(l)+.42*line(l,.18,.11)+.82*line(l,.78,.18)+.95*line(l,.955,.035))[:,:,None]
        draw(d,arm)
    def leather(d,bright,stitch=True):
        dy,dx=np.gradient(d)
        l=sat((dx*.85-dy*.4)*k+.04)
        grain=n+blur(n,.9*k)
        z=2.1*line(d,-2,1.8)+line(d,-6,9)*.9+line(d,-24,30)*.16+.09
        rgb=color([11,16,22])+color([66,96,125])*(z*l*(.85+.09*grain))[:,:,None]+grain[:,:,None]*1.4
        rgb+=color([117,74,41])*(z*sat(.41-.004*u)*sat(-k*dy)*.6)[:,:,None]
        if stitch:
            s=u-v
            stitch_mask=sat(1.22-np.abs(d+18))*sat(5.77-(s%8))
            shine(rgb,[31,38,46],stitch_mask)
            rgb*=(1-.64*line(d,-14,1.4))[:,:,None]
        return rgb
    # Backrest.
    d=box(u,v-460,360,381,147)
    draw(d,leather(d,1))
    d=box(u,v-491,329,373,133)
    shine(a,[31,44,55],line(d,-3,3)*sat(.5+.002*u))
    draw(d,leather(d,1,False)*.53)
    # Inner shell of brushed material.
    d=box(u,v-534,309,397,128)
    z=(.3+.35*np.cos(u*.009)+.2*np.sin(u*.023)+1.7*line(d,-3,2)+.62*line(d,-13,17))*.69
    draw(d,color([14,20,28])+color([34,46,59])*z[:,:,None]+n[:,:,None])
    d=box(u,v-578,284,403,116)
    draw(d,color([7,9,12]))
    # Folding surface, latch and release indicator.
    d=box(u,v-585,279,403,115)
    mat=color([15,19,25])+(n[:,:,None]*.43+color([14,20,25])*(.24*np.sin(u*.012)+.5*line(d,-3,3)+.21*line(d,-11,12))[:,:,None])
    draw(d,mat)
    pocket=box(u,v-227,92,35,24)
    draw(pocket,color([3,5,8])+color([48,68,85])*line(pocket,-2,1.7)[:,:,None]*sat((v-203)/60)[:,:,None])
    latch=box(u,v-214,80,19,15)
    refl=(.2+.12*np.sin(u*.03)+.49*line(v,227,4)+.9*line(v,229,1.7)+.48*line(latch,-3,2))
    draw(latch,color([15,20,28])+color([71,89,101])*refl[:,:,None])
    shine(a,[100,93,81],sat(1.2-box(u,v-215,17,1,1)))
    slit=box(u-210,v-332,1.2,24,1)
    shine(a,[37,49,65],sat(1.-slit))
    # Reflected overhead strips.
    beam=v-358+.24*u+u*u*.0008
    shine(a,[31,42,58],line(beam,0,9)*sat(-d/9)*sat((u+10)/380))
    # Head cushion.
    d=box(u,v+76,251,131,71)
    draw(d,leather(d,1))
    d=box(u,v+74,219,101,48)
    draw(d,leather(d,1,False)*.61)
    # Diffuse reflections off ceramic inlay.
    d=box(u,v+75,209,94,43)
    gloss=(.22+.34*np.sin(.014*u+.013*v)+.16*np.sin(.024*u-.011*v)+1.4*line(d,-3,1.4)+.56*line(d,-6,4))*.67
    draw(d,color([15,21,29])+color([28,36,47])*gloss[:,:,None]+n[:,:,None]*.75)
    # Row and seat inlay.
    img=Image.new('L',(300,120))
    drawer=ImageDraw.Draw(img)
    try:
        font=ImageFont.truetype('DejaVuSans.ttf',72)
    except OSError:
        font=ImageFont.load_default(size=72)
    drawer.text((150,60),'04 A',font=font,anchor='mm',fill=255)
    mask=remap(np.asarray(img),2.3*(u-108)+150,2.3*(v+81)+60)/255.
    shine(a,[129,151,177],mask)
    light=box(u-108,v+48,10,1.7,1.7)
    shine(a,[249,208,163],sat(.6-light)+.33*np.exp(-np.abs(light)/6))
    return blur(np.dstack((byte(a),byte(alpha*255))),k*.93)

@lru_cache(maxsize=1)
def layers(w,h):
    k=max(.6,w/1920*1.25)
    shell=rim(k,round(2050*k),round(1160*k))
    chair=seat(k,round(750*k),round(1170*k))
    # Out-of-focus light ribbons from the aisle, reflected in the
    # pressure window. Their virtual images lie behind the glass.
    x,y=grid(1280,720,2/3)
    x-=960; y-=540
    u=x-y*.174-.000095*y*y
    v=y+.09*x+.00015*x*x
    wall=box(u-19,v-131,484,397,115)
    rail=np.exp(-((wall-32)/7)**2)*.65+np.exp(-((wall-10)/15)**2)*.49
    rail*=sat((-v-62)/244)*sat((((x+146)%323)-30)/30)*sat((323-((x+146)%323))/30)
    side=box(u-468,v-31,3,76,2)
    beam=np.exp(-(np.maximum(side,0)/6)**2)*.52+np.exp(-abs(side)/36)*.25
    reflection=blur(byte(52*(beam+rail)),4)
    return shell,chair,blur(chair,4.7*k),reflection,k

def frame(t,w,h):
    shell,chair,soft,reflection,k=layers(w,h)
    p=np.clip((t-50)/6,0.,1.)
    p=.42*p+.58*p*p*(3-2*p)
    # A slow travelling camera. The foreground follows an inverse
    # depth trajectory. Shift focus away from the seat as it passes.
    s=(w/1920)*(.99+.355*p+.047*p*(1-p))
    roll=.011*np.sin((p-.24)*np.pi)
    sn,cs=np.sin(roll),np.cos(roll)
    def project(z,x,y,u,v):
        return np.array([[z*cs,-z*sn,x-z*(cs*u-sn*v)],
                         [z*sn, z*cs,y-z*(sn*u+cs*v)]])
    z=s/k
    dx=w*(.485-.05*p)
    dy=h*(.52+.013*p)
    mat=project(z,dx,dy,shell.shape[1]/2,shell.shape[0]/2)
    a=cv2.warpAffine(shell,mat,(w,h),borderMode=cv2.BORDER_REPLICATE)
    rs=(w/1280)*(1+.15*p)
    refl=cv2.warpAffine(reflection,np.array([[rs,0,w*.5-rs*640+w*p*.05],[0,rs,h*.5-rs*360-h*.022*p]]),(w,h))
    # Preserve straight alpha for the optical overlay.
    m=cv2.extractChannel(a,3)
    r=cv2.min(refl,cv2.bitwise_not(m))
    cv2.insertChannel(cv2.add(m,r),a,3)
    cv2.insertChannel(cv2.add(cv2.extractChannel(a,0),cv2.multiply(r,4.4)),a,0)
    cv2.insertChannel(cv2.add(cv2.extractChannel(a,1),cv2.multiply(r,2.7)),a,1)
    cv2.insertChannel(cv2.add(cv2.extractChannel(a,2),cv2.multiply(r,.36)),a,2)
    # The passenger moves closer to the window, and the off-axis
    # illumination on the metal drops as the apparent disk recedes.
    lut=np.arange(256,dtype="f")
    grey=byte(lut*(1-.21*p))
    a=cv2.LUT(a,np.column_stack((grey,grey,grey,byte(lut))).reshape(1,256,4))
    z=(w/1920)/(1-.491*p)/k
    x=w*(.11-.39*p+.099*p*(1.-p))
    y=h*(.56+.097*p)
    mat=project(z,x,y,301*k,579*k)
    right=min(w,round(x+396*z*k))
    if right>0:
        focus=sat((p-.22)*1.9)
        if focus>0:
            chair=cv2.addWeighted(chair,1-focus,soft,focus,0)
        b=cv2.warpAffine(chair,mat,(right,h),borderMode=cv2.BORDER_REPLICATE)
        m=cv2.cvtColor(b[:,:,3],cv2.COLOR_GRAY2RGBA)
        m[:,:,3]=b[:,:,3]
        b[:,:,3]=255
        a[:,:right]=cv2.add(cv2.multiply(a[:,:right],cv2.bitwise_not(m),scale=1/255),cv2.multiply(b,m,scale=1/255))
    return a
if __name__=='__main__':
    import time
    cv2.setNumThreads(1)
    for t in (50,53,55.8):
        st=time.time()
        a=frame(t,1280,720)
        print(t,time.time()-st)
        im=Image.fromarray(a)
        out=Image.new("RGB",im.size,(3,6,15))
        out.paste(im,(0,0),im.getchannel('A'))
        out.save('cabin'+str(t)+'.jpg',quality=94)
