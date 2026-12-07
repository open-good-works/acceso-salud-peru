import shapefile, csv, json, collections, numpy as np, sys
from scipy.spatial import cKDTree
from common import *
OUT=sys.argv[1]
R=6371.0
def xyz(lat,lon):
    la,lo=np.radians(lat),np.radians(lon)
    return np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]
def km(chord): return 2*R*np.arcsin(np.clip(chord/2,0,1))
inpe=lambda lat,lon: -18.6<lat<0.2 and -81.5<lon<-68.5
import unicodedata, re
def norm(t):
    t=unicodedata.normalize('NFD',(t or '').upper()); t=''.join(ch for ch in t if unicodedata.category(ch)!='Mn')
    return re.sub(r'\s+',' ',re.sub(r'[^A-Z0-9 ]',' ',t)).strip()
STRIP=re.compile(r'^(PUESTO DE SALUD|PUESTO SALUD|CENTRO DE SALUD|CENTRO SALUD|P S|C S|PS|CS|HOSPITAL|POSTA MEDICA|POSTA|ESTABLECIMIENTO DE SALUD|E S)\s+|\b(I|II|III) [1-4E]\b|\bI[1-4]\b')
def nk(t):
    t=unicodedata.normalize('NFD',(t or '').upper().strip()); t=t.replace('\u0301','').replace('\u0308','').replace('\u0300','')
    t=unicodedata.normalize('NFC',t)
    # clean place names: footnote marks ("PUTUMAYO 1/"), line breaks, stray characters and a typo in the IGN layer
    t=re.sub(r'\s*\d+/\s*$','',t).replace('`','').replace('RECOD0','RECODO')
    return re.sub(r'\s+',' ',t).strip()
def core(n):
    n=norm(n)
    for _ in range(3): n=STRIP.sub('',n).strip()
    return n
# ---- villages (dedupe same name within 500 m, unnamed within 50 m)
r=shapefile.Reader(CCPP,encoding='utf-8')
raw=[]
for rec,sh in zip(r.iterRecords(),r.iterShapes()):
    if not sh.points: continue
    lon,lat=sh.points[0]
    if not inpe(lat,lon): continue
    raw.append((lat,lon,rec['NOM_POBLAD'] or '',rec['DIST'] or '',rec['PROV'] or '',rec['DEP'] or '',rec['CATEGORIA'] or '',rec['CÓDIGO'] or '',rec['FUENTE'] or ''))
A=np.array([[p[0],p[1]] for p in raw]); tr=cKDTree(xyz(A[:,0],A[:,1]))
pairs=tr.query_pairs(0.5/R)
drop=set()
for i,j in sorted(pairs):
    if i in drop or j in drop: continue
    ni,nj=norm(raw[i][2]),norm(raw[j][2])
    d=km(np.linalg.norm(xyz(*A[i])-xyz(*A[j])))
    if ni==nj and (ni or d<0.05):
        # keep the one with a category / INEI source
        keep_i=(raw[i][6]!='')>=(raw[j][6]!='')
        drop.add(j if keep_i else i)
pts=[p for k,p in enumerate(raw) if k not in drop]
print('villages raw',len(raw),'duplicates removed',len(drop),'kept',len(pts))
bydist=collections.defaultdict(list)
for k,p in enumerate(pts): bydist[p[7][:6]].append(k)
# ---- facilities
rows=list(csv.DictReader(open(RENIPRESS,encoding='utf-8-sig'),delimiter=';'))
PUB={'MINSA','GOBIERNO REGIONAL','MUNICIPALIDAD PROVINCIAL','MUNICIPALIDAD DISTRITAL'}
cl=[];fixc=collections.Counter()
def locate(x):
    u=x['UBIGEO'].zfill(6); ks=bydist.get(u,[])
    if not ks: return None
    c=core(x['NOMBRE'])
    m=[k for k in ks if norm(pts[k][2])==c and c]
    if len(m)==1: return pts[m[0]][0],pts[m[0]][1],1
    cap=[k for k in ks if pts[k][6]=='Capital de Distrito']
    if cap: return pts[cap[0]][0],pts[cap[0]][1],2
    return None
for x in rows:
    if x['ESTADO']!='ACTIVO': continue
    cat=x['CATEGORIA']; tipo=x['TIPO_ESTABLECIMIENTO']
    pub = x['INSTITUCION'] in PUB
    general = tipo in('ESTABLECIMIENTO DE SALUD SIN INTERNAMIENTO','ESTABLECIMIENTO DE SALUD CON INTERNAMIENTO')
    # specialised institutes (cancer, eye, mental health, children's...) are often registered as III-2, not III-E: not general care
    if re.match(r'(INSTITUTO|IRO\b)',x['NOMBRE'].strip().upper()): general=False
    lvl = 2 if cat in('II-1','II-2','III-1','III-2') else (1 if cat.startswith('I-') else 0)
    try: lat,lon=float(x['NORTE']),float(x['ESTE']); ok=inpe(lat,lon)
    except: ok=False
    fx=0
    if (pub or x['INSTITUCION']=='ESSALUD') and general and lvl>=1:   # relocate public and EsSalud care facilities with bad coordinates
        far=True
        if ok:
            ks=bydist.get(x['UBIGEO'].zfill(6),[])
            if ks:
                a=np.array([[pts[k][0],pts[k][1]] for k in ks]); far=np.min(np.hypot(a[:,0]-lat,(a[:,1]-lon)*np.cos(np.radians(lat))))*111>15
            else: far=False
        if not ok or far:
            loc=locate(x)
            if loc: lat,lon,fx=loc; ok=True; fixc[('missing' if fx and not x['NORTE'] else 'moved',fx)]+=1
            elif not ok: fixc['dropped_no_coords']+=1
            else: fixc['far_kept']+=1
    if not ok: continue
    cl.append(dict(lat=round(lat,5),lon=round(lon,5),n=x['NOMBRE'].strip(),c=cat,i=x['INSTITUCION'],k=x['CLASIFICACION'],
        d=x['DEPARTAMENTO'],p=x['PROVINCIA'],di=x['DISTRITO'],t=x['TELEFONO'].strip(),h=x['HORARIO'].strip(),cod=x['COD_IPRESS'],
        pub=pub,lvl=lvl,gen=general,fx=fx))
print('facilities',len(cl),dict(fixc))
prim=[c for c in cl if c['pub'] and c['gen'] and c['lvl']>=1]
hos=[c for c in cl if c['pub'] and c['gen'] and c['lvl']==2]
print('public posta set',len(prim),'public hospitals',len(hos))
P=np.array([[p[0],p[1]] for p in pts]); Px=xyz(P[:,0],P[:,1])
def nearest(ref):
    A=np.array([[c['lat'],c['lon']] for c in ref]); t=cKDTree(xyz(A[:,0],A[:,1]))
    d,i=t.query(Px); return km(d),i
d1,i1=nearest(prim); d2,i2=nearest(hos)
for th in (5,10,20,50): print(f'>{th}km posta',(d1>th).mean().round(3),'hosp',(d2>th).mean().round(3))
# compact columnar output
tabs={}
def T(name,v):
    t=tabs.setdefault(name,{}); 
    if v not in t: t[v]=len(t)
    return t[v]
idx={id(c):j for j,c in enumerate(cl)}
C=dict(lat=[],lon=[],n=[],c=[],i=[],k=[],u=[],t=[],h=[],cod=[],f=[])
for c in cl:
    C['lat'].append(round(c['lat']*1e4));C['lon'].append(round(c['lon']*1e4));C['n'].append(c['n']);C['c'].append(T('cat',c['c']))
    C['i'].append(T('inst',c['i']));C['k'].append(T('clas',c['k']));C['u'].append(T('place',(nk(c['di']),nk(c['p']),nk(c['d']))))
    C['t'].append(c['t']);C['h'].append(c['h']);C['cod'].append(c['cod'])
    C['f'].append(c['lvl']*4+c['pub']*2+c['gen']);C.setdefault('fx',[]).append(c['fx'])
pi=[idx[id(prim[j])] for j in i1]; hi=[idx[id(hos[j])] for j in i2]
V=dict(lat=[round(p[0]*1e4) for p in pts],lon=[round(p[1]*1e4) for p in pts],n=[p[2] for p in pts],
  u=[T('place',(nk(p[3]),nk(p[4]),nk(p[5]))) for p in pts],d1=[int(round(float(x)*10)) for x in d1],c1=pi,d2=[int(round(float(x)*10)) for x in d2],c2=hi)
tab={k:[list(x) if isinstance(x,tuple) else x for x in v] for k,v in tabs.items()}
json.dump(dict(C=C,tab=tab),open(OUT+'/clinics.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(V,open(OUT+'/ccpp.json','w'),ensure_ascii=False,separators=(',',':'))
DEPS={'AMAZONAS','ANCASH','APURIMAC','AREQUIPA','AYACUCHO','CAJAMARCA','CALLAO','CUSCO','HUANCAVELICA','HUANUCO','ICA','JUNÍN','LA LIBERTAD','LAMBAYEQUE','LIMA','LORETO','MADRE DE DIOS','MOQUEGUA','PASCO','PIURA','PUNO','SAN MARTÍN','TACNA','TUMBES','UCAYALI'}
# dept stats
st=collections.defaultdict(lambda:[0,0,0,0.0])
for p,a,b in zip(pts,d1,d2):
    s=st[p[5]]; s[0]+=1; s[1]+= int(a>10); s[2]+= int(b>50); s[3]+=float(a)
stats=[[k,v[0],v[1],v[2],round(v[3]/v[0],1)] for k,v in st.items() if k in DEPS]
stats.sort(key=lambda s:-s[2]/s[1])
print('max posta',float(d1.max()),'max hosp',float(d2.max()))
json.dump(dict(nClin=len(cl),nPub=len(prim),nHosp=len(hos),nCP=len(pts),over10=int((d1>10).sum()),over50h=int((d2>50).sum()),
  medPosta=round(float(np.median(d1)),1),medHosp=round(float(np.median(d2)),1),dep=stats),open(OUT+'/stats.json','w'),ensure_ascii=False)
print(json.dumps(json.load(open(OUT+'/stats.json')),ensure_ascii=False)[:1500])
