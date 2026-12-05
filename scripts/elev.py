# fetch terrarium elevation tiles z8 over Peru into a mosaic npy
import numpy as np, math, os, io, urllib.request, ssl, time
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
Z=8; n=2**Z
def tx(lon): return int((lon+180)/360*n)
def ty(lat): r=math.radians(lat); return int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n)
x0,x1=tx(-82),tx(-68); y0,y1=ty(1),ty(-19)
ctx=ssl.create_default_context(cafile=os.path.expanduser('~/.ccr/ca-bundle.crt'))
def get(xy):
    x,y=xy
    for k in range(3):
        try:
            b=urllib.request.urlopen(f'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{Z}/{x}/{y}.png',context=ctx,timeout=30).read()
            a=np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.float32)
            return xy,(a[...,0]*256+a[...,1]+a[...,2]/256)-32768
        except Exception as e: time.sleep(1)
    return xy,None
M=np.full(((y1-y0+1)*256,(x1-x0+1)*256),np.nan,np.float32)
with ThreadPoolExecutor(16) as ex:
    for (x,y),a in ex.map(get,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]):
        if a is not None: M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a
np.save(os.path.expanduser('~/ov/elev_z8.npy'),M); np.save(os.path.expanduser('~/ov/elev_z8_meta.npy'),np.array([Z,x0,y0]))
print(M.shape,np.nanmin(M),np.nanmax(M),np.isnan(M).mean())
