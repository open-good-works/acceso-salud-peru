# Downloads the newest RENIPRESS CSV from Peru's open data portal (CKAN API) into entradas/.
# If the portal can't be reached, the existing entradas/RENIPRESS.csv is kept.
import json, re, sys, urllib.request, os
from common import ENTRADAS
API='https://www.datosabiertos.gob.pe/api/3/action/package_show?id=registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress'
try:
    req=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'acceso-salud-peru-bot'}),timeout=120)
    r0=json.load(req(API))['result']
    if isinstance(r0,list): r0=r0[0]
    res=r0['resources']
    csvs=[]
    for r in res:
        m=re.search(r'RENIPRESS_(\d{2})-(\d{2})-(\d{4})\.csv',r.get('url',''))
        if m: csvs.append((m.group(3)+m.group(2)+m.group(1),r['url'],m.group(0)))
    _,url,name=max(csvs)
    cur=open(os.path.join(ENTRADAS,'RENIPRESS_FECHA.txt')).read().strip() if os.path.exists(os.path.join(ENTRADAS,'RENIPRESS_FECHA.txt')) else ''
    if name==cur: print('RENIPRESS already up to date:',name); sys.exit(0)
    data=req(url).read()
    if len(data)<1_000_000 or b'COD_IPRESS' not in data[:2000]: raise ValueError('unexpected file')
    open(os.path.join(ENTRADAS,'RENIPRESS.csv'),'wb').write(data); open(os.path.join(ENTRADAS,'RENIPRESS_FECHA.txt'),'w').write(name+'\n')
    print('downloaded',name,len(data))
except Exception as e:
    print('::warning::Could not download RENIPRESS automatically, keeping the current file:',e)
