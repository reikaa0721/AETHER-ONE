from earth import *
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,pi,exp
cache=functools.lru_cache
def s(x):
 x=min(max(x,0.),1.)
 return x*x*(3-2*x)
def ease(x):return 1-(1-min(max(x,0),1))**4
white=(246,250,255)
ice=(149,204,255)
@cache(80)
def font(n,v):
 f=ImageFont.truetype('assets/inter.ttf',n)
 f.set_variation_by_axes([32,v])
 return f
@cache(300)
def lettering(st,n,v,track):
 f=font(n,v)
 l=int(f.getlength(st) if not track else sum(f.getlength(ch)+track for ch in st)-track)
 im=Image.new('L',(l+n,2*n));d=ImageDraw.Draw(im)
 x=n/2
 for ch in st if track else [st]:
  d.text((x,n),ch,255,font=f,anchor='ls');x+=f.getlength(ch)+track
 return np.array(im),l
def txt(a,st,x,y,n=48,v=460,o=1,c=white,track=0,align=0):
 if o<=0:return
 k=a.shape[1]/1920
 m,l=lettering(st,n,v,track)
 X=(x-align*l-n*.5)*k;Y=(y-n)*k
 ix=max(0,int(X));iy=max(0,int(Y));ex=min(a.shape[1],int(X+m.shape[1]*k+1));ey=min(a.shape[0],int(Y+m.shape[0]*k+1))
 if ex<=ix or ey<=iy:return
 alpha=cv.warpAffine(m,np.array([[k,0,X-ix],[0,k,Y-iy]]),(ex-ix,ey-iy))
 b=a[iy:ey,ix:ex]
 for j in range(3):
  layer=b[:,:,j].copy()
  tmp=cv.multiply(alpha,o/255,dtype=cv.CV_32F)
  b[:,:,j]=cv.add(layer,cv.multiply(cv.subtract(c[j]*1.,layer,dtype=cv.CV_32F),tmp),dtype=cv.CV_8U)
def line(a,pts,c=white,b=1,closed=False):
 cv.polylines(a,[np.int32(np.array(pts)*a.shape[1]/120)],closed,c,max(1,int(b*a.shape[1]/1920)),cv.LINE_AA,4)
def dot(a,x,y,r,c=white):
 k=a.shape[1]/120
 cv.circle(a,(round(x*k),round(y*k)),round(r*k),c,-1,cv.LINE_AA,4)
@cache(32)
def halo(w,h,col):
 y,x=np.mgrid[-1:1:complex(h),-1:1:complex(w)]
 r=np.sqrt(y*y+x*x)
 return np.uint8(np.clip((np.exp(-r*6)*.52+np.exp(-r*20)+np.exp(-r*96)*3)[...,None]*col,0,255))
def flare(a,x,y,p=1,col=(108,178,255),size=340,streak=True):
 if p<.01:return
 k=a.shape[1]/1920
 for w,h in [(size,size)]+([(size*3,26)] if streak else []):
  w=max(4,int(w*k));h=max(4,int(h*k))
  X=round(x*k)-w//2;Y=round(y*k)-h//2
  l=max(0,X);t=max(0,Y);r=min(a.shape[1],X+w);b=min(a.shape[0],Y+h)
  if r<=l or b<=t: continue
  roi=a[t:b,l:r]
  cv.addWeighted(roi,1,halo(w,h,col)[t-Y:b-Y,l-X:r-X],p,0,roi)
@cache(12)
def shade(w,h):
 return np.tile(np.uint8(np.clip(np.linspace(-.08,1.7,w),0,1)**1.3*255)[None,:,None],(h,1,3))
def darken(a,p):
 cv.multiply(a,cv.addWeighted(shade(a.shape[1],a.shape[0]),p,shade(a.shape[1],a.shape[0]),0,255*(1-p)),a,1/255)
def label(a,t,d,num,title,detail,y=535):
 o=s(t/.41)*s((d-t)/.27);x=136
 txt(a,num,x,y-84+18*(1-ease(t/.6)),23,570,o,ice,4)
 txt(a,title,x,y+48*(1-ease((t-.06)/.65)),66,535,o)
 txt(a,detail,x,y+57+36*(1-ease((t-.21)/.61)),32,380,o*s((t-.18)/.38),(214,226,242))
def logo(a,x,y,w,color=white):
 for pts in [[(-.56,.4),(-.08,-.43),(-.08,-.075),(-.348,.4)],[(.56,.4),(.08,-.43),(.08,-.075),(.348,.4)],[(0,.035),(-.205,.4),(.205,.4)]]:
  cv.fillConvexPoly(a,np.int32((np.array(pts)*w+[x,y])*a.shape[1]/120),color,cv.LINE_AA,4)
@cache(6)
def studio(w,h):
 y,x=np.ogrid[-.5625:.5625:complex(h),-1:1:complex(w)]
 return np.uint8(np.exp(-((x-.49)**2+(y+.12)**2)*2.6)[:,:,None]*[23,33,51]+[2,3,6])
def brand(a,t,end):
 o=s(t/.52)
 if end:
  # A final reflection travels across the three titanium brand facets.
  logo(a,960,316-18*ease(t),116+54*(1-ease(t/.82)),tuple(int(q*o) for q in white))
  if t<1.9:
   k=a.shape[1]/1920
   emblem=a[round(201*k):round(402*k),round(821*k):round(1099*k)]
   yy,xx=np.ogrid[201:402:complex(0,emblem.shape[0]),821:1099:complex(0,emblem.shape[1])]
   offset=(xx-960+.41*(yy-300)-168*(t-.81))/35
   roll=.53+.47*s((t-.63)/.88)
   sheen=np.clip(roll+.67*np.exp(-offset**2),0.,1.2)
   emblem[:]=np.minimum(255,emblem*np.stack([sheen,sheen**.87,sheen**.57],2))
   flare(a,960+116*(t-.81),307,.34*exp(-((t-.81)/.30)**2),size=205)

  txt(a,'AETHER ONE',960,548-18*ease(t),113,515,o,white,17,.5)
  txt(a,'Space is now a destination.',960,644-25*ease(t-.55),46,360,s((t-.6)/.72),(198,209,221),0,.5)
  txt(a,'2078     /     A FICTIONAL ENGINEERING CONCEPT',960,969,19,480,s((t-1.3)/.5),(145,159,178),3,.5)
  if t>4.4:cv.convertScaleAbs(a,a,alpha=s((5-t)/.6))
 else:
  txt(a,'AETHER ONE',960,565,134,500,o,white,14+25*(1-ease(t/2.3)),.5)
  txt(a,'THE FIRST COMMERCIAL SPACE ELEVATOR',960,663-18*ease(t-.16),26,440,s((t-.16)/.46),ice,5,.5)
  flare(a,200+1740*ease(t/2.5),562,.51*s((1.6-t)),size=480)
  if t>1.76:cv.convertScaleAbs(a,a,alpha=s((2-t)/.24))

def braid_section(a,t):
 # One core, eight outer yarns; ten wound groups around each center.
 fade=s((t-.55)/.48)*s((3.77-t)/.49)
 if fade<=0:return
 b=np.zeros_like(a)
 center=np.array([349.,781.])
 z=1+.26*(1-ease((t-.51)/1.53))
 angle=(t+s(t/4)*4)*.6375
 radius=76*z
 th=np.linspace(-pi/2,pi*1.5,167)
 for i in range(9):
  if i==8: c=center;r=44.
  else:
   ang=angle+pi*i/4
   c=center+radius*np.array([sin(ang),-cos(ang)])
   r=27.
  m=s((t-.52-.045*i)/.63)
  if m:
   arcs=np.stack([np.cos(th),np.sin(th)],axis=1)
   line(b,(c+r*arcs)[:int(len(th)*m)],(130,173,202),2,False)
   for j in range(11):
    off=j*pi/5-angle*.46+1.14*i
    p=c if j==10 else c+r*.70*np.array([sin(off),-cos(off)])
    dot(b,*p,r*(.27 if j==10 else .168)*m,ice if i==8 else (99,142,180))
 # Two horizontal guides to the projected section.
 d=ease((t-1.37)/.72)
 if d:
  col=(103,157,199)
  x,y=center
  line(b,[(x+130,y),(x+130+115*d,y)],col,2)
  for xo in (-130,130):
   dot(b,x+xo,y,2.4,col)
  line(b,[(x-130,y),(x-130-83*d,y)],col,2)
 cv.addWeighted(a,1,b,fade*.97,0,a)
 txt(a,'8 + 1',618,781,46,445,fade*d,white)
 txt(a,'YARN LAYOUT',620,821,19,550,fade*d,ice,3)

def drive_guide(a,t,points):
 # Draw each leader on the half beat, retract before the shell locks.
 b=np.zeros_like(a)
 q=s((3.38-t)/.34)
 if q<=0:return
 for i,(x,y) in enumerate(points):
  u=t-.72-.52*i
  if u<=0: continue
  grow=ease(u/.58)*q
  cap='TRACTION ROLLER' if not i else 'PRESSURE CABIN'
  elbow=np.array([x-36,74.]) if not i else np.array([x-159,y+134])
  pos=np.array([x,y])
  vec=elbow-pos;length=np.linalg.norm(vec)
  first=pos+vec*17/length
  tip=np.array([485,elbow[1]])
  path=[first,first+min(1.,grow*3)*(elbow-first)]
  if grow>1/3:path.append(elbow+(tip-elbow)*(grow*1.5-.5))
  line(b,path,(156,212,243),2)
  dot(b,x,y,5.4*grow)
  ang=np.linspace(0,2*pi*grow,51)
  line(b,pos+16*np.stack([np.cos(ang),np.sin(ang)],1),ice,2)
  flare(b,x,y,.7*s(1-u/.51),size=195,streak=False)
  txt(a,cap,461,elbow[1]+8,22,530,q*s((u-.18)/.29),white,3,1)
 cv.addWeighted(a,1,b,.87*q,0,a)
