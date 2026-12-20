from design import *
@cache(3)
def fog(seed):
 rng=np.random.default_rng(seed)
 W,H=1920,1080
 y,x=np.mgrid[-.5625:.5625:complex(H),-1:1:complex(W)].astype('f')
 r=np.sqrt(x*x+(y+.13)**2)
 n=x*0
 for k in range(9):
  freq=5*(2**k)
  n+=cv.resize(rng.standard_normal((int(.5625*freq),freq),dtype='f'),(W,H),interpolation=cv.INTER_CUBIC)*(.625**k)
 n=n*.19+r*.84-.21
 n-=np.exp(-r*r*11)*.42
 # Integrate cloud layers, illuminate the sunward rim of each density band.
 density=np.clip(1-np.exp(-n*5),0,1)
 light=n*0
 for sigma in (2,8,24,66,128):
  q=cv.blur(n,(sigma,sigma))
  light+=np.clip(q-np.roll(q,(sigma,-sigma),(0,1)),-.2,.2)
 light=cv.GaussianBlur(light,(3,3),.66)
 silver=np.exp(-np.maximum(n,0)*5)
 rgb=np.clip([79,111,153]+np.clip((light*.67+silver*.58+.25),0,1.1)[:,:,None]*[159,139,114],0,255)
 return np.uint8(np.dstack([rgb,density*255]))
@cache(3)
def sky(w,h):
 y,x=np.ogrid[0:1:complex(h),0:1:complex(w)]
 g=np.exp(-((x-.66)**2+(y-.25)**2*.47)*10)
 return np.uint8(np.minimum(255,g[:,:,None]*[64,89,107]+(y[:,:,None]**1.6)*[104,151,141]+[9,49,108]))
def ascent(u,w,h):
 k=w/1920
 a=cv.addWeighted(sky(w,h),1-s((u-1.23)/2.68),studio(w,h),.19,0)
 p=s(u/4)
 vx=960-118*p;vy=371-455*p
 base=960+230*p
 def ribbon(width):
  for i in range(30):
   value=99+61*cos(i*1.3+u)+35*sin(i*19)
   if i in [0,29,3]:value=233
   if i in [5,24,2]:value=25
   color=(value*.76,value*.87,min(255,value*1.08))
   x=base+(i/30-.5)*width
   cv.fillConvexPoly(a,np.int32(np.array([(vx,vy),(x,1081),(x+width/30+1,1081)])*k*16),color,cv.LINE_AA,4)
  for j in range(18):
   t=1/(0.96+(j-u*5.6)%18)
   y=vy+(1081-vy)*t
   x=vx+(base-vx)*t
   line(a,[(x-t*width/2,y),(x+t*width/2,y)],(61,85,121),max(1,6*t*t))
   if j%3==1:line(a,[(x-t*width/2,y+4*t),(x+t*width/2,y+4*t)],ice,2)
 ribbon(75+230*p)
 for j in [2,1,0]:
  t=u-j*.78
  if t>1.83:continue
  scale=1+.17*(t+2)+.28*exp(t*1.83)
  m=cv.getRotationMatrix2D((960,413),t*7,scale);m[:,2]+=[vx-960,vy-413]
  b=cv.warpAffine(fog(j+15),m*k,(w,h),borderMode=cv.BORDER_REPLICATE)
  b[:,:,3]=cv.convertScaleAbs(b[:,:,3],alpha=s((1.83-t)/.86)*s((t+1.7)/1.25))
  over(a,b)
 flare(a,vx,vy,.54*(1-p),size=377)
 flare(a,vx+241,vy+30,1.16*s((2.8-u)/2),col=(255,231,205),size=1360)
 if u<.49:cv.add(a,(237*s(1-u/.49),252*s(1-u/.49),255*s(1-u/.49),0),a)
 return a
def opening(t,w,h):
 if t>=8:return ascent(t-8,w,h)
 y=732-13*t
 a=earth(w,h,intro,0,y-680,1+.017*t,0)
 # lock the trajectory to the curved limb while its perspective changes
 y+=140*.017*t
 cv.convertScaleAbs(a,a,alpha=s(t/3.35)*.91)
 txt(a,'For centuries, we fought gravity.',960,417-27*ease((t-.56)/3.82),62,375,s((t-.62)/1.3)*s((4.76-t)/.87),white,0,.5)
 if t>=3.6:
  u=t-4;f=s((t-5.25)/1.95)
  p=np.linspace(0,min(1,max(0,u*.57)),160)
  height=420+f*315
  X=960+(1-f)*519*p**2
  Y=y-height*p+(1-f)*167*p**3
  col=tuple(int(x) for x in (1-f)*np.array([255,179,110])+f*np.array(ice))
  line(a,list(zip(X,Y)),col,2+f*2)
  flare(a,960,y,s((t-3.6)/.44)*.95,col,518)
  flare(a,X[-1],Y[-1],s((t-3.6)/.48)*1.45,col,420)
  if t>7.14:
   yy=y*s((t-7.14)/.87)
   flare(a,960,yy,2.3,size=1000)
   cv.add(a,tuple(q*s((t-7.68)/.32) for q in [241,249,255,0]),a)
 return a
