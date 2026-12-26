"""Seat 04A. Interpolate a changing light direction on the Earth separately
from the camera, so the sunlit limb continues past the glazing."""
from design import *
import cabin

def window(t,w,h):
 u=(t-50)/6
 travel=.42*u+.58*s(u)
 z=.72+1.71*(1-travel)**1.65
 # Constant geography under the tether. Condense the final sunset into the dolly.
 phase=s((u-.15)/.84)*12
 index=min(11,int(phase))
 def view(i):
  a=.41-1.39*i/12
  return earth(w,h,(960,540,474,142,9,-.98*cos(a),.28,sin(a),1.045),
    235+84*travel,399*(1-travel)**3-15,z,-24+16*travel)
 a=cv.addWeighted(view(index),1-phase+index,view(index+1),phase-index,0)
 shell=np.ascontiguousarray(cabin.frame(t,w,h))
 # A second weak image from the inner pressure pane.
 ghost=cv.resize(a,(w//5,h//5))
 ghost=cv.GaussianBlur(ghost,(7,7),1.5)
 ghost=cv.warpAffine(ghost,np.float32([[5.1,0,-.006*w],[0,5.1,-.016*h]]),(w,h))
 cv.addWeighted(a,.967,ghost,.062,0,a)
 over(a,shell)
 flare(a,330+260*travel,385-116*travel,.145*sin(pi*u)**2,(139,186,255),980,False)
 o=s((u-.43)/.135)*s((.985-u)/.105)
 if o>0:
  darken(a,.68*o)
  y=551+25*(1-ease((u-.43)/.23))
  txt(a,'AETHER ONE     /     04A',143,y-79,22,510,o,ice,4)
  txt(a,'Six days to orbit.',137,y+18,76,465,o)
 return a
