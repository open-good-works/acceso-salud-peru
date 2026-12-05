import shapefile, csv, json, collections, numpy as np, sys
from scipy.spatial import cKDTree
OUT=sys.argv[1]
R=6371.0
def xyz(lat,lon):
    la,lo=np.radians(lat),np.radians(lon)
    return np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]
def km(chord): return 2*R*np.arcsin(np.clip(chord/2,0,1))
inpe=lambda lat,lon: -18.6<lat<0.2 and -81.5<lon<-68.5
rows=list(csv.DictReader(open('/mnt/user-data/uploads/44960537-RENIPRESS_30-11-2026.csv',encoding='utf-8-sig'),delimiter=';'))
cl=[];bad=0
for x in rows:
    if x['ESTADO']!='ACTIVO': continue
    try: lat,lon=float(x['NORTE']),float(x['ESTE'])
    except: continue
    if not inpe(lat,lon): bad+=1; continue
    cat=x['CATEGORIA']; tipo=x['TIPO_ESTABLECIMIENTO']
    pub = x['INSTITUCION']!='PRIVADO'
    hosp = cat.startswith('II') or tipo=='ESTABLECIMIENTO DE SALUD CON INTERNAMIENTO'
    general = tipo in('ESTABLECIMIENTO DE SALUD SIN INTERNAMIENTO','ESTABLECIMIENTO DE SALUD CON INTERNAMIENTO')
    # nivel: 0 apoyo/otro, 1 primer nivel, 2 hospital
    lvl = 2 if (cat[:2] in('II','III') or cat.startswith('III')) else (1 if cat.startswith('I-') else 0)
    cl.append(dict(lat=round(lat,5),lon=round(lon,5),n=x['NOMBRE'].strip(),c=cat,i=x['INSTITUCION'],k=x['CLASIFICACION'],
        d=x['DEPARTAMENTO'],p=x['PROVINCIA'],di=x['DISTRITO'],t=x['TELEFONO'].strip(),h=x['HORARIO'].strip(),cod=x['COD_IPRESS'],
        pub=pub,lvl=lvl,gen=general))
print('active w/ coords',len(cl),'outside bbox',bad)
# reference sets
prim=[c for c in cl if c['pub'] and c['gen'] and c['lvl']>=1]   # public establishment, cat I-1+
hos=[c for c in cl if c['lvl']==2 and c['gen']]                   # any hospital cat II/III
print('public care',len(prim),'hospitals',len(hos))
r=shapefile.Reader('/tmp/ccpp/CCPP_IGN100K',encoding='utf-8')
pts=[];seen=set()
for rec,sh in zip(r.iterRecords(),r.iterShapes()):
    if not sh.points: continue
    lon,lat=sh.points[0]
    if not inpe(lat,lon): continue
    key=(round(lat,4),round(lon,4),rec['NOM_POBLAD'])
    if key in seen: continue
    seen.add(key)
    pts.append((lat,lon,rec['NOM_POBLAD'] or '',rec['DIST'] or '',rec['PROV'] or '',rec['DEP'] or '',rec['CATEGORIA'] or ''))
print('ccpp',len(pts), collections.Counter(p[6] for p in pts).most_common(12))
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
    C['i'].append(T('inst',c['i']));C['k'].append(T('clas',c['k']));C['u'].append(T('place',(c['di'],c['p'],c['d'])))
    C['t'].append(c['t']);C['h'].append(c['h']);C['cod'].append(c['cod'])
    C['f'].append(c['lvl']*4+c['pub']*2+c['gen'])
pi=[idx[id(prim[j])] for j in i1]; hi=[idx[id(hos[j])] for j in i2]
V=dict(lat=[round(p[0]*1e4) for p in pts],lon=[round(p[1]*1e4) for p in pts],n=[p[2] for p in pts],
  u=[T('place',(p[3],p[4],p[5])) for p in pts],d1=[int(round(float(x)*10)) for x in d1],c1=pi,d2=[int(round(float(x)*10)) for x in d2],c2=hi)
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
