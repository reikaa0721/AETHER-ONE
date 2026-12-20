"""Re-render the site's independent parallax layers with the film's models."""
from design import *
import hub,climb,anchor
from pathlib import Path
def save(n,a,q=94):
 print(n,flush=True)
 Image.fromarray(a).save('public/art/'+n+'.webp',quality=q,method=5)
def body():
 w,h=2880,1620
 # Supersampled projection, steeply raked clouds at daybreak.
 a=earth(w,h,(2210,2990,2450,49,-39,-.02,.75,-.82,1.26))
 glow=np.zeros_like(a)
 flare(glow,1000,866,1.2,(255,201,143),950)
 flare(glow,1000,866,1.4,(245,219,180),280)
 y,x=np.ogrid[-.45:.55:complex(h),-.7:.3:complex(w)]
 b=np.exp(-((x*2)**2+(y*.87)**2)*3)
 a=cv.add(a,np.uint8(b[...,None]*[7,17,33]))
 save('earth',cv.add(a,glow),96)
 save('dawn',earth(2400,1350,(1200,2640,2090,161,-24,.68,.63,-.61,1.12)),93)
def models():
 w,h=4608,2592
 a=hub.frame(30,w,h).copy()
 save('meridian',cv.resize(a,(2880,1620),interpolation=cv.INTER_AREA),97)
 b=climb.frame(12.94,w,h).copy()
 save('car',cv.resize(b,(2560,1440),interpolation=cv.INTER_AREA),96)
 a=anchor.frame(27.34,2400,1350)
 save('zero',a)
def extra():
 import cabin,fiber
 a=earth(1920,1080,(960,540,474,142,9,-.9,.3,.39,.982),165,90,1.18,-16)
 over(a,np.ascontiguousarray(cabin.frame(52,1920,1080)))
 save('window',a)
 save('day',earth(1920,1080,day,-300,10,1.12,-16))
 save('fiber',fiber.frame(20,1600,900))
if __name__=='__main__':
 body();models();extra()

def cabin_layers():
 import cabin
 a=earth(1920,1080,(960,540,490,142,9,-.9,.3,.39,.982))
 save('planet',a,96)
 save('glass',np.ascontiguousarray(cabin.frame(52,1920,1080)),96)

if __name__=='__main__':
 cabin_layers()
