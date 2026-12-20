import os
os.environ['LP_NUM_THREADS']='2'
os.environ['OPENBLAS_NUM_THREADS']='1'
from design import *
import sys,time,importlib,subprocess
def model(name,t,w,h):
 return np.ascontiguousarray(importlib.import_module(name).frame(t,w,h))
def frame(t,w,h):
 if t<12:
  from passage import opening
  a=opening(t,w,h)
 elif t<14:
  u=t-12
  a=earth(w,h,(790,2180,1860,-110,-37,-.5,.86,-.15,.94),-30*u,-67+170*u,1.05-u*.09,-10-6*u)
  over(a,model('climb',t,w,h))
 elif t<16:
  a=earth(w,h,(1470,810,448,106,2,-1,.5,.12,1.03),110-154*(t-14),0,1,-7)
  over(a,model('hub',t,w,h))
 elif t<18:
  a=np.zeros((h,w,3),np.uint8)
  brand(a,t-16,False)
 elif t<22:
  a=model('fiber',t,w,h)
  braid_section(a,t-18)
  label(a,t-18,4,'01    /    TETHER','Woven carbon.','Nanotube composite ribbon.')
 elif t<26:
  a=studio(w,h).copy()
  import climb
  markers=[]
  over(a,np.ascontiguousarray(climb.frame(t,w,h,markers)))
  drive_guide(a,t-22,markers)
  label(a,t-22,4,'02    /    CLIMBER','Twin traction.','Independent drive modules.')
 elif t<29:
  a=model('anchor',t,w,h)
  darken(a,.74)
  label(a,t-26,3,'03    /    PORT','Pacific Zero.','A floating equatorial anchor.',647)
 elif t<32:
  a=earth(w,h,(1900,1570,955,61,-7,-1,.45,-.87,.85),-56*(t-29),32,1,7)
  over(a,model('hub',t,w,h))
  label(a,t-29,3,'04    /    TERMINAL','Meridian.','Geostationary transfer hub.')
 elif t<39 or 42<=t<50:
  from graphics import graphics
  a=graphics(t,w,h)
 elif t<42:
  a=studio(w,h).copy()
  over(a,model('climb',t,w,h))
  darken(a,.87)
  u=t-39
  txt(a,'100%',130,538+60*(1-ease(u/.76)),201,510,s(u/.31))
  txt(a,'Electric',137,654+55*(1-ease((u-.18)/.71)),105,320,s((u-.15)/.46),ice)
 elif t<56:
  u=(t-50)/6;z=2.43-1.71*(1-(1-u)**1.62)
  a=earth(w,h,(960,540,474,142,9,-.9,.3,.39,.982),235-135*u,399*(1-u)**3-15,z,-24+17*u)
  over(a,model('cabin',t,w,h))
 elif t<62:
  u=t-56
  if t<60:a=earth(w,h,(365,775,313,29,8,.61,.36,-.42,1.13),200-165*u,80+18*u,1.12,6)
  else:a=earth(w,h,(730,2130,1490,-80,-32,-.68,.6,-.19,.96),190-140*(t-60),0,1,-16+9*(t-60))
  over(a,model('hub',t,w,h))
 elif t<64:
  from graphics import network
  a=network(t-62,w,h)
 elif t<66:
  a=earth(w,h,(135,790,680,37,25,1,.13,.05,1.04),100*(t-64),-110,1.16,-13+14*(t-64))
  over(a,model('climb',t,w,h))
 elif t<68:
  u=t-66
  a=earth(w,h,(1360,2020,1590,-38,-26,-.71,.95,-.45,1.17),100-90*u,120*u,1.21-.18*u,16-7*u)
  over(a,model('hub',t,w,h))
 elif t<70:
  from graphics import system
  a=system(t-68,w,h)
 else:
  a=np.zeros((h,w,3),np.uint8)
  if t>=71:brand(a,t-71,True)
 return a
def final(t,w,h):
 a=frame(t,w,h)
 if t<70:
  small=cv.resize(a,(w//8,h//8),interpolation=cv.INTER_AREA)
  bloom=cv.GaussianBlur(cv.subtract(small,(110,110,110,0)),(13,13),3)
  cv.addWeighted(a,1,cv.resize(bloom,(w,h)),.27,0,a)
 return a
def sheet(times,path='sheet.jpg',W=480,cols=3):
 frames=[]
 for t in times:
  st=time.time();a=final(t,W*2,int(W*1.125))
  print(t,round(time.time()-st,2),flush=True)
  b=cv.resize(a,(W,W*9//16),interpolation=cv.INTER_AREA)
  cv.putText(b,str(t),(4,16),cv.FONT_HERSHEY_SIMPLEX,.43,(155,160,175),1,cv.LINE_AA)
  frames.append(b)
 while len(frames)%cols:frames.append(b*0)
 cv.imwrite(path,np.vstack([np.hstack(frames[i:i+cols]) for i in range(0,len(frames),cols)])[:,:,::-1],[1,94])
def render(start,end,w,fps,path):
 h=w*9//16
 p=subprocess.Popen(f'ffmpeg -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgb24 -s {w}x{h} -r {fps} -i - -vf scale=out_color_matrix=bt709,format=yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -threads 3 -preset veryfast -crf 16 -g {fps*2} {path}'.split(),stdin=subprocess.PIPE)
 st=time.time()
 for i in range(start*fps,end*fps):
  a=final(i/fps,w,h)
  p.stdin.write(a.data)
  if i%fps==fps-1:print(i//fps+1,round(time.time()-st,2),flush=True)
 p.stdin.close()
 assert p.wait()==0
if __name__=='__main__':
 if sys.argv[1]=='sheet':sheet(list(map(float,sys.argv[3:])),sys.argv[2])
 else:render(*map(int,sys.argv[1:5]),sys.argv[5])
