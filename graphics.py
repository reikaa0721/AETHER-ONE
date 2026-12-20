from design import *
def system(u,w,h):
 # 100,000 km tip height. Fixed radial ratios, markers enlarged.
 z=1.46-.46*ease(u/2.35)
 a=earth(w,h,(212,836,96,-62,3,.75,.6,.12,1.16),0,0,z,3*u)
 m=cv.getRotationMatrix2D((960,540),3*u,z)
 def xy(q):
  return m@np.array([212+q*.935,836-q*.354,1])
 origin=xy(96);tip=xy(1601);orb=xy(635)
 line(a,[origin,tip],(165,201,240),2)
 for v in [96,635,1601]:
  dot(a,*xy(v),5 if v==635 else 3)
  flare(a,*xy(v),.9,size=125)
 for v,caption in [(635,'GEO  /  35,786 KM'),(1601,'COUNTERWEIGHT')]:
  x,y=xy(v)
  txt(a,caption,x-28,y-26,26,485,s((u-.29)/.31),ice,3,1)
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
def ticket(t,w,h):
 a=earth(w,h,(1100,2430,1660,84,-34,-.56,.4,-.67,.94),-36*t,50-51*t,1,8-3*t)
 a=cv.GaussianBlur(cv.resize(a,(w//4,h//4)),(11,11),2.5)
 a=cv.resize(a,(w,h))
 s0=ease(t/1.28);z=.63+.018*t+.66*(1-s0)-.06*s((t-3.43)/.55)
 ax=.62*(1-s0)-.081+sin(t*1.3)*.07
 ay=-.77*(1-s0)+.21-.088*t
 card=pass_art()
 src=np.float32([[0,0],[1920,0],[1920,1080],[0,1080]])
 x,y=(src-[960,540]).T
 f=2600/(2600+sin(ay)*x+sin(ax)*y)
 p=np.stack([(x*cos(ay)-y*ax*.09)*z*f+960,(y*cos(ax)+x*ay*.21)*z*f+531+850*(1-s0)+1250*s((t-3.43)/.60)],1)
 m=cv.getPerspectiveTransform(src,np.float32(p*w/1920))
 b=cv.warpPerspective(card,m,(w,h))
 if t>3.49:
  b=cv.blur(b,(1,1+int(38*s((t-3.49)/.44))))
 if t>3.48:
  from cabin import frame
  c=earth(w,h,(960,540,474,142,9,-.9,.3,.39,.982),235,384,2.43,-24)
  over(c,frame(50,w,h))
  q=s((t-3.48)/.52)
  cv.addWeighted(a,1-q,c,q,0,a)
 over(a,b)
 flare(a,*p[1],.7,size=640)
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
  a=studio(w,h).copy()
  for j in range(3):
   R=[450,476,502][j]*(1+.55*(1-ease(u/1.41))-.25*s((u-2.56)/.65))
   for i in range(144):
    th=pi*(i/72+.125*u*(-1)**j)
    amp=.5+.5*cos(th-u*2.7+j*.57)
    col=tuple(int(v*(.21+amp**3*.75)) for v in ice)
    line(a,[(960+r*sin(th),540+r*cos(th)) for r in [R,R-(44 if i%6==0 and j==0 else 14)]],col,3)
   flare(a,960+R*sin(2.7*u-j*.57),540+R*cos(2.7*u-j*.57),.7,size=210)
  txt(a,'24/7',960,586+72*(1-ease(u/.79)),242,475,s(u/.32),white,0,.5)
  txt(a,'ROUND-THE-CLOCK SERVICE',960,691,28,450,s((u-.28)/.46),ice,4,.5)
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
