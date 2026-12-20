import numpy as np,cv2 as cv,ctypes as c,os,subprocess,functools
cv.setNumThreads(1)
if not os.path.exists('world.so') or os.path.getmtime('world.so')<os.path.getmtime('planet.cpp'):
 subprocess.check_call('g++ -O3 -march=native -ffast-math -fPIC -shared planet.cpp -o world.so',shell=True)
lib=c.CDLL('./world.so')
def ptr(a):return c.c_void_p(a.ctypes.data)
def over(a,b):
 assert b.shape==(*a.shape[:2],4) and b.flags.c_contiguous and a.flags.c_contiguous
 lib.composite(ptr(a),ptr(b),a.size//3)
 return a
@functools.lru_cache(1)
def maps():
 return [cv.imread('assets/8k_earth_'+m+'.jpg',cv.IMREAD_COLOR_RGB if m!='clouds' else 0) for m in ['daymap','nightmap','clouds']]
@functools.lru_cache(5)
def plate(cx,cy,r,lon,lat,sx,sy,sz,e=1.15):
 W,H=2880,1620
 rng=np.random.default_rng(113)
 a=np.zeros((H,W,3),np.uint8);a[:]=[1,2,5]
 for x,y,v in zip(rng.integers(0,W,4900),rng.integers(0,H,4900),rng.power(.38,4900)*145):
  a[y,x]=[v*.86,v*.94,v+5]
  if v>140:cv.circle(a,(int(x),int(y)),1,(v,v,v+25),-1,cv.LINE_AA)
 a=cv.GaussianBlur(a,(3,3),.53)
 lib.world(ptr(a),*map(ptr,maps()),W,H,*map(c.c_float,[cx+480,cy+270,r,np.radians(lon),np.radians(lat),sx,sy,sz,e]))
 return a
def earth(w,h,key,dx=0,dy=0,z=1,roll=0):
 a=plate(*key)
 M=cv.getRotationMatrix2D((1440,810),roll,z);M[:,2]+=[dx-480,dy-270]
 return cv.warpAffine(a,M*(w/1920),(w,h))
intro=(960,3950,3270,85,-53,.09,.137,-1,1.4)
day=(1480,615,551,113,12,-.9,.45,.14,1.25)
night=(1180,1950,1710,21,-34,.92,.27,-1,1.15)
if __name__=='__main__':
 a=[earth(800,450,k) for k in [intro,day,night]]
 cv.imwrite('globes.jpg',np.vstack(a)[:,:,::-1])
