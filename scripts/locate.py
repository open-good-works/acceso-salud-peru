# Decides where each public / EsSalud facility is, when the RENIPRESS coordinates are missing or doubtful (v1.5).
# The registry coordinate is kept when it falls in (or within 2 km of) the facility's own district, or when a village or mapped
# facility with the same name is within 3 km of it. Otherwise other sources are tried in this order, always inside the same district:
#   other registry record with the same name > named health facility on open maps > IGN village with the same name (or named in the
#   address) > district capital. A coordinate 5-15 km outside the district with no alternative is kept and marked as doubtful.
import re, json, os, zipfile, collections, unicodedata, numpy as np, shapely
from shapely.strtree import STRtree
from difflib import SequenceMatcher
from common import *
def norm(t):
    t=unicodedata.normalize('NFD',(t or '').upper()); t=''.join(c for c in t if unicodedata.category(c)!='Mn')
    return re.sub(r'\s+',' ',re.sub(r'[^A-Z0-9 ]',' ',t)).strip()
HEALTH=re.compile(r'\b(POSTA|PUESTO|CENTRO DE SALUD|CENTRO SALUD|HOSPITAL|P S|C S|PS|CS|CSMC|MENTAL|ESSALUD|CLAS|MINSA|CENTRO MEDICO|POLICLINICO|CAP|MATERNO)\b')
HCAT={'hospital','health_care','medical_service','primary_care_or_general_clinic','behavioral_or_mental_health_clinic'}
_S=re.compile(r'\b(PUESTO DE SALUD|PUESTO SALUD|CENTRO DE SALUD MENTAL COMUNITARIO|CENTRO DE SALUD|CENTRO SALUD|CENTRO MEDICO|POSTA MEDICA|POSTA DE SALUD|POSTA|HOSPITAL|ESTABLECIMIENTO DE SALUD|IPRESS|CLAS|P S|C S|PS|CS|E S|MINSA|ESSALUD|RED ASISTENCIAL \w+|TIPO|I [1-4]|I[1-4]|II [12E]|CC NN|CCNN|COMUNIDAD NATIVA|COMUNIDAD CAMPESINA|COMUNIDAD|CENTRO POBLADO MENOR|CENTRO POBLADO|CASERIO|ANEXO|LOCALIDAD|DEL?|LA|EL|LOS|LAS)\b')
core=lambda s: re.sub(r'\s+',' ',_S.sub(' ',_S.sub(' ',norm(s)))).strip()
sim=lambda a,b: 1.0 if a==b else SequenceMatcher(None,a,b).ratio()
SIM=.88
def km(a,b,c,d): return 111.19*np.hypot(np.asarray(c)-a,(np.asarray(d)-b)*np.cos(np.radians(a)))
_ADDR=re.compile(r'(?:CENTRO POBLADO(?: MENOR)?(?: DE)?|C P M?|CPM|CP|CASERIO(?: DE)?|COMUNIDAD(?: NATIVA| CAMPESINA)?(?: DE)?|CC NN|CCNN|ANEXO(?: DE)?|LOCALIDAD(?: DE)?|POBLADO(?: DE)?|PRINCIPAL(?: DEL?)?(?: ANEXO)?) ([A-Z ]{4,40})')
def addr_names(r):
    o=[core(re.split(r'\b(?:S N|KM|JR|AV|CALLE|MZ|RIO|PLAZA|DISTRITO|SECTOR|COSTADO)\b',m.group(1))[0]) for m in _ADDR.finditer(norm(r['DIRECCION']))]
    return [x for x in o if len(x)>3]
def coord(r):
    try: a,b=float(r['NORTE']),float(r['ESTE'])
    except (ValueError,TypeError): return None
    if not(-18.6<a<.2 and -81.5<b<-68.5): return None
    if abs(a+12.046374)<1e-4 and abs(b+77.0427934)<1e-4: return None   # the default point web maps give for "Lima"
    return a,b
mental=lambda t:'MENTAL' in t or 'CSMC' in t
class Locator:
    def __init__(self,rows,villages):   # villages: (lat,lon,name,category,ubigeo)
        g=json.loads(zipfile.ZipFile(os.path.join(ENTRADAS,'DISTRITOS.zip')).read('distritos.geojson')); self.D={}
        for f in g['features']:
            s=shapely.make_valid(shapely.from_geojson(json.dumps(f['geometry']))); u=f['properties']['IDDIST']; self.D[u]=self.D[u].union(s) if u in self.D else s
        self.V=[(a,b,core(n),c,u) for a,b,n,c,u in villages]; self.by=collections.defaultdict(list)
        for v in self.V: self.by[v[4]].append(v)
        self.vt=STRtree([shapely.Point(v[1],v[0]) for v in self.V])
        f=os.path.join(CACHE,'places_salud.json'); P=json.load(open(f)) if os.path.exists(f) else []
        self.H=[(core(n),mental(n),a,b) for n,a,b in P]; self.ht=STRtree([shapely.Point(h[3],h[2]) for h in self.H])
        self.sib=collections.defaultdict(list)
        for r in rows:
            p=coord(r)
            if p and (self.out(r,p) or 0)<1: self.sib[(r['UBIGEO'],core(r['NOMBRE']))].append((p,r['COD_IPRESS']))
    def out(self,r,p):   # km outside the facility's own district (0 = inside, None = district not in the boundary layer)
        s=self.D.get(r['UBIGEO'].zfill(6)); return None if s is None else 110*shapely.distance(s,shapely.Point(p[1],p[0]))
    def sibling(self,r):
        c=core(r['NOMBRE']); s=[p for p,k in self.sib[(r['UBIGEO'],c)] if k!=r['COD_IPRESS']] if len(c)>3 else []
        return s[0] if s and max(float(km(*s[0],*p)) for p in s)<1.5 else None
    def place(self,r):
        s=self.D.get(r['UBIGEO'].zfill(6)); c=core(r['NOMBRE']); m=mental(norm(r['NOMBRE']))
        if s is None or len(c)<4: return None
        b=[(sim(c,self.H[i][0]),self.H[i][2],self.H[i][3]) for i in self.ht.query(s.buffer(.02),predicate='intersects') if self.H[i][1]==m]
        b=sorted((x for x in b if x[0]>=SIM),reverse=True); t=[x for x in b if x[0]>=b[0][0]-.03]
        return t[0][1:] if t and max(float(km(t[0][1],t[0][2],x[1],x[2])) for x in t)<=1.5 else None   # None when ambiguous
    def village(self,r,names):
        for c in names:
            if len(c)<4: continue
            m=[(sim(c,v[2]),v) for v in self.by.get(r['UBIGEO'].zfill(6),[]) if v[2]]; m=[x for x in m if x[0]>=SIM]
            if not m: continue
            b=max(x[0] for x in m); t=[x[1] for x in m if x[0]>=b-.001]
            if max(float(km(t[0][0],t[0][1],v[0],v[1])) for v in t)<=3: return t[0][:2]
    def named_near(self,r,p):
        q=shapely.Point(p[1],p[0]).buffer(3/111)
        for c in [core(r['NOMBRE'])]+addr_names(r):
            if len(c)<4: continue
            if any(sim(c,self.V[i][2])>=SIM for i in self.vt.query(q,predicate='intersects')): return True
            if any(sim(c,self.H[i][0])>=SIM for i in self.ht.query(q,predicate='intersects')): return True
        return False
    def __call__(self,r):
        """returns (lat,lon,fx) or None. fx: 0 registry, 1 village by name, 2 district capital, 3 other open source, 4 registry but doubtful"""
        p=coord(r); d=None
        if p:
            d=self.out(r,p)
            if d is None:
                k=self.by.get(r['UBIGEO'].zfill(6),[]); d=0 if not k or km(*p,[v[0] for v in k],[v[1] for v in k]).min()<=15 else 99
            if d<=2:
                h=self.place(r); v=self.village(r,[core(r['NOMBRE'])]) if h else None   # two independent sources against the registry
                if h and v and float(km(*p,*h))>5 and float(km(*h,*v))<2: return (*h,3)
                return (*p,0)
            if self.named_near(r,p) or d<=5: return (*p,0)
        e=self.sibling(r) or self.place(r)
        if e: return (*e,3)
        e=self.village(r,[core(r['NOMBRE'])]) or self.village(r,addr_names(r))
        if e: return (*e,1)
        if p and d<=15: return (*p,4)
        c=[v for v in self.by.get(r['UBIGEO'].zfill(6),[]) if v[3]=='Capital de Distrito']
        return (*c[0][:2],2) if c else (*p,4) if p else None
