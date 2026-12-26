from design import *
def system(u,w,h):
 # 100,000 km tip height. Fixed radial ratios, markers enlarged.
 z=1.46-.46*ease(u/2.35)
 a=earth(w,h,(212,836,96,-62,3,.75,.6,.12,1.16),0,0,z,3*u)
 m=cv.getRotationMatrix2D((960,540),3*u,z)
 def xy(q):
  return m@np.array([212+q*.935,836-q*.354,1])
 origin=xy(96);tip=xy(1601);orb=xy(635)
 # Geostationary radius projected in the plane of the equator.
 theta=np.linspace(-pi,pi,811)
 orbit=np.stack([212+635*np.cos(theta),836+635*np.sin(theta),theta*0+1],1)@m.T
 line(a,orbit,(52,91,126),2)
 for phase in (-1.21,-.94,.08):
  x,y=m@np.array([212+635*cos(phase),836+635*sin(phase),1])
  dot(a,x,y,2.5,(129,183,215))
  flare(a,x,y,.5,size=88,streak=False)
 for value,col,spacing in [(635,ice,11),(1601,(191,217,246),6)]:
  center=xy(value)
  th=np.linspace(0,2*pi,145)
  for d in (-1,1):
   curve=center+np.stack([np.cos(th)*3,np.sin(th)*spacing*2.45],1)@np.array([[.935,-.354],[.354,.935]])@m[:,:2].T + d*(xy(3)-xy(0))
   line(a,curve,col,1,True)
 line(a,[origin,tip],(165,201,240),2)
 for v in [96,635,1601]:
  dot(a,*xy(v),5 if v==635 else 3)
  flare(a,*xy(v),.9,size=125)
 for v,caption in [(635,'GEO  /  35,786 KM'),(1601,'COUNTERWEIGHT')]:
  x,y=xy(v)
  txt(a,caption,x-36,y-29,26,485,s((u-.29)/.31),ice,3,1)
 for i in range(4):
  pos=xy(96+539*((u*.49*(-1)**i+i*.25)%1))
  dot(a,*pos,2.4);flare(a,*pos,.94,size=75,streak=False)
 return a
def network(u,w,h):
 a=earth(w,h,night,165-205*u,65-75*u,1.32-.14*u,-12+7*u)
 # Draw a fan of transfer trajectories in the same animated projection.
 m=cv.getRotationMatrix2D((960,540),-12+7*u,1.32-.14*u);m[:,2]+=[165-205*u,65-75*u]
 paths=np.zeros_like(a)
 for i in range(10):
  x0=944;y0=498
  x1=1035+808*cos(i*2.38);y1=648+200*sin(2.38*i)+50*cos(3*i)
  t=np.linspace(0,1,180)
  yy=y0+(y1-y0)*t-np.sin(t*pi)*(230+114*sin(i*1.62))
  pp=np.stack([x0+(x1-x0)*t,yy,t*0+1],1)@m.T
  line(paths,pp,(61,113,164),2)
  j=round(178*((u*.61+i*.19)%1))
  line(paths,pp[max(0,j-18):j+1],(167,202,246),3)
  dot(paths,*pp[j],4)
  dot(paths,*pp[-1],4,ice)
  flare(paths,*pp[j],.92,size=106,streak=False)
 flare(paths,*pp[0],1.1,size=360)
 cv.add(a,paths,a)
 return a
@cache(1)
def pass_art():
 a=np.empty((1080,1920,3),np.uint8)
 yy,xx=np.ogrid[0:1080,0:1920]
 a[:]=np.uint8(np.minimum(255,((xx/1920-.3)**2+yy/1300)[...,None]*[-48,-34,-24]+[253,255,255]))
 ink=(10,20,36);blue=(42,82,145)
 # Fine security-print ellipses and a satin titanium stub.
 for i in range(42):
  cv.ellipse(a,(1520,540),(300+8*i,430+6*i),-26,97,263,(207,219,229),1,cv.LINE_AA)
 a[:,1480:]=cv.multiply(a[:,1480:],(.84,.89,.94,1))
 for i in range(9):
  line(a,[(1525+i*6,1000),(1675+i*6,1000)],(141,165,184),1)
 logo(a,139,134,91,ink)
 txt(a,'AETHER ONE',222,158,59,640,1,ink,8)
 txt(a,'BOARDING PASS',1810,156,38,540,1,ink,6,1)
 line(a,[(95,239),(1815,239)],(128,153,171),2)
 txt(a,'PZ0',89,529,234,510,1,ink)
 txt(a,'GEO',895,529,234,510,1,ink)
 txt(a,'Pacific Zero',104,618,54,410,1,ink)
 txt(a,'Meridian',905,618,54,410,1,ink)
 line(a,[(604,449),(795,449)],blue,7)
 line(a,[(735,389),(795,449),(735,509)],blue,7)
 for i in range(18):
  line(a,[(1480,288+40*i),(1480,306+40*i)],(132,157,177),3)
 for y,st,v in [(355,'SERVICE','AE 01'),(588,'SEAT','04A'),(821,'GATE','07')]:
  txt(a,st,1570,y,32,540,1,blue,5)
  txt(a,v,1568,y+112,85,510,1,ink)
 line(a,[(95,741),(1377,741)],(128,153,171),2)
 for x,st,v in [(103,'DEPARTURE','21 JUN 2078'),(668,'TIME','08:00 UTC')]:
  txt(a,st,x,838,31,540,1,blue,5)
  txt(a,v,x-2,938,61,500,1,ink)
 rng=np.random.default_rng(4)
 for j in range(56):
  x=1140+j*4
  if rng.random()>.46:line(a,[(x,812),(x,941)],ink,int(rng.integers(2,6)))
 m=np.zeros(a.shape[:2],np.uint8)
 cv.rectangle(m,(66,0),(1853,1079),255,-1);cv.rectangle(m,(0,66),(1919,1013),255,-1)
 for x in (66,1853):
  for y in (66,1013):cv.circle(m,(x,y),66,255,-1,cv.LINE_AA)
 for y in (0,1080):cv.circle(m,(1480,y),37,0,-1,cv.LINE_AA)
 return np.dstack([a,m])
@cache(1)
def boarding_view(w,h):
 from passenger import window
 return window(50,w,h)
@cache(1)
def brushed_metal():
 return np.arange(1920,dtype=np.int32)[None,:]+np.int32(np.arange(1080)[:,None]*.32)
def ticket(t,w,h):
 a=earth(w,h,(1100,2430,1660,84,-34,-.56,.4,-.67,.94),-36*t,50-51*t,1,8-3*t)
 a=cv.GaussianBlur(cv.resize(a,(w//4,h//4)),(11,11),2.5)
 a=cv.resize(a,(w,h))
 s0=s(t/1.04);z=.604+.089*s(t/3.4)+.57*(1-s0)-.06*s((t-3.43)/.55)
 ax=.62*(1-s0)-.081+sin(t*1.3)*.07
 ay=-.77*(1-s0)+.21-.088*t
 card=pass_art().copy()
 # A narrow moving specular band follows the changing yaw of the card.
 if .3<t<3.4:
  spec=np.exp(-((np.arange(2300)-(t-.72)*1000)/155)**2)
  band=np.uint8(spec[:,None]*[16,20,24,0])
  cv.add(card,band[brushed_metal()],card)
 src=np.float32([[0,0],[1920,0],[1920,1080],[0,1080]])
 x,y=(src-[960,540]).T
 f=2600/(2600+sin(ay)*x+sin(ax)*y)
 p=np.stack([(x*cos(ay)-y*ax*.09)*z*f+960,(y*cos(ax)+x*ay*.21)*z*f+531+1330*(1-s0)+1250*s((t-3.43)/.60)],1)
 m=cv.getPerspectiveTransform(src,np.float32(p*w/1920))
 b=cv.warpPerspective(card,m,(w,h))
 if t>3.49:
  b=cv.blur(b,(1,1+int(38*s((t-3.49)/.44))))
 if t>3.48:
  c=boarding_view(w,h)
  q=s((t-3.48)/.52)
  cv.addWeighted(a,1-q,c,q,0,a)
 over(a,b)
 flare(a,*p[1],.13+.52*exp(-((t-2.69)/.31)**2),size=580)
 return a
def graphics(t,w,h):
 if t<36:
  u=t-32
  a=earth(w,h,day,299-43*u,0,1.54-.14*u,10-3*u)
  darken(a,.56)
  alt=min(35786,int(35786*(1-max(0,1-u/2)**2.3)))
  txt(a,f'{alt:,}',121,582,223,500,s(u/.34))
  txt(a,'km',863,578,97,320,s((u-1.03)/.36),ice)
  txt(a,'TO GEOSTATIONARY ORBIT',138,676,29,485,s((u-.36)/.43),white,4)
  for i in range(12):
   x=138+i*51
   line(a,[(x,366),(x+34,366)],ice if alt>i*2982 else (38,48,58),3)
 elif t<39:
  u=t-36
  # Condense a complete service day into one solar revolution.
  extent=1+.65*(1-ease(u/1.53))-.29*s((u-2.55)/.58)
  angle=2*pi*(u/3)
  globe=plate(960,540,391,84,32,0,1,-.96,1.17)
  rot=cv.getRotationMatrix2D((1440,810),-u*120,extent)
  rot[:,2]-=[480,270]
  a=cv.warpAffine(globe,rot*(w/1920),(w,h),borderMode=cv.BORDER_REFLECT_101)
  cv.convertScaleAbs(a,a,alpha=.83)
  polar=lambda th,r:[960+r*extent*sin(th),540-r*extent*cos(th)]
  for i in range(144):
   theta=2*pi*i/144
   power=.5+.5*cos(theta-angle)
   bright=.28+.72*power**5
   col=tuple(int(x*bright) for x in ice)
   long=i%6==0
   line(a,[polar(theta,432),polar(theta,466 if long else 447)],col,4 if long else 2)
  for delta in [0,pi]:
   phi=angle+delta
   end=polar(phi,417)
   trail=np.linspace(phi-1.75,phi,145)
   for i,t0 in enumerate(trail[:-1]):
    col=tuple(int(x*(i/144)**2) for x in (white if delta==0 else ice))
    line(a,[polar(t0,417),polar(trail[i+1],417)],col,3)
   dot(a,*end,5)
   flare(a,*end,.97,size=265)
  for i in range(0,24,6):
   x,y=polar(pi*i/12,498)
   txt(a,'%02d'%i,x,y+9,26,420,s((u-.28)/.32)*s((3.-u)/.28),ice,2,.5)
  txt(a,'24/7',960,586+72*(1-ease(u/.79)),242,475,s(u/.32),white,0,.5)
  txt(a,'ROUND-THE-CLOCK SERVICE',960,691,27,470,s((u-.28)/.46),ice,4,.5)
 elif t<46:
  u=t-42
  a=earth(w,h,(465,1120,795,-100,-39,.4,.4,-.8,1.32),0,0,1,0)
  o=s((u-.3)/.52)
  txt(a,'From launches',1130,486,86,405,s(u/.37))
  txt(a,'to a timetable.',1130,593,86,490,s((u-1.45)/.42))
  p=np.linspace(0,min(1,u*.98),135)
  x=465+422*p**2;y=325-290*p+109*p**3
  line(a,list(zip(x,y)),(218,167,117),2)
  for i in range(4):
   dot(a,465-15,325-73*i,1.7,(104,170,221))
  flare(a,465,325,.62,size=280)
  flare(a,x[-1],y[-1],s((1.46-u)/.5),(255,148,68),180)
  h0=325-292*ease((u-1.08)/1.08)
  line(a,[(465,325),(465,h0)],white,2)
  if u>1.08:
   for i in range(4):
    y=325-(325-h0)*((u*.53+i*.25)%1)
    dot(a,465,y,4);flare(a,465,y,.73,size=86)
  txt(a,'ROCKET',917,156,22,540,s((u-.82)/.25),(255,186,122),4)
  txt(a,'AETHER ONE',412,87,22,540,s((u-1.62)/.35),ice,4,1)
 else:a=ticket(t-46,w,h)
 return a
