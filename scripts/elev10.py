# fetch terrarium elevation tiles z8 over Peru into a mosaic npy
import numpy as np, math, os, io, urllib.request, ssl, time
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
from common import *
Z=10; n=2**Z
def tx(lon): return int((lon+180)/360*n)
def ty(lat): r=math.radians(lat); return int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n)
x0,x1=tx(-82),tx(-68); y0,y1=ty(1),ty(-19)
ctx=ssl.create_default_context(cafile=os.environ.get('CURL_CA_BUNDLE') or None)
def get(xy):
    x,y=xy
    for k in range(3):
        try:
            b=urllib.request.urlopen(f'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{Z}/{x}/{y}.png',context=ctx,timeout=30).read()
            a=np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.float32)
            return xy,(a[...,0]*256+a[...,1]+a[...,2]/256)-32768
        except Exception as e: time.sleep(1)
    return xy,None
M=np.full(((y1-y0+1)*256,(x1-x0+1)*256),-32768,np.int16)
with ThreadPoolExecutor(32) as ex:
    for (x,y),a in ex.map(get,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]):
        if a is not None: M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a
np.save(os.path.join(CACHE,'elev_z10.npy'),M); np.save(os.path.join(CACHE,'elev_z10_meta.npy'),np.array([Z,x0,y0]))
print(M.shape,M.min(),M.max(),(M==-32768).mean())
