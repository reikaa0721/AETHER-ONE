"""Carbon preform macro shot. A scanline bundle renderer + variable lens blur."""
from pathlib import Path
import ctypes,subprocess,os
import numpy as np
import cv2
_source=Path(__file__).resolve().with_suffix('.cpp')
_bin=_source.with_suffix('.native.so')
if not _bin.is_file() or _bin.stat().st_mtime<_source.stat().st_mtime:
    tmp=_bin.with_suffix('.'+str(os.getpid())+'.so')
    subprocess.run(['g++','-shared','-fPIC','-O3','-march=native','-ffast-math',str(_source),'-o',str(tmp)],check=True)
    tmp.replace(_bin)
_mod=ctypes.CDLL(str(_bin))
_mod.fibers.restype=_mod.lens.restype=None
def ptr(q):
    return ctypes.c_void_p(q.ctypes.data)

def frame(t,w,h):
    p=(t-18)*.25
    samp=.81 if h>900 else 1.2
    u=max(64,(int(h*1.32*samp)//32)*32)
    rgb=np.empty((u,u,3),np.uint8)
    depth=np.empty((u,u),np.uint8)
    _mod.fibers(ptr(rgb),ptr(depth),u,ctypes.c_float(p))
    depth=cv2.GaussianBlur(depth,(9,9),1.7)
    pyramid=[rgb]
    for i in range(5): pyramid.append(cv2.pyrDown(pyramid[-1]))
    out=np.empty((h,w,3),np.uint8)
    _mod.lens(*map(ptr,pyramid),ptr(depth),u,ptr(out),w,h,ctypes.c_float(p))
    return out
if __name__=='__main__':
    import time
    cv2.setNumThreads(1)
    for t in (18,19,20,21,21.98):
        begin=time.time()
        rgb=frame(t,1920,1080)
        print(t,time.time()-begin)
        cv2.imwrite(f'fiber{t}.jpg',cv2.resize(rgb,(960,540),interpolation=cv2.INTER_AREA)[:,:,::-1])
