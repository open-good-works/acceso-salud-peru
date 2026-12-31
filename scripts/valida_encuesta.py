# Compares the model with INEI's household survey ENAHO (question 407G: "how long does it usually take you to reach the health facility
# you went to?"). Not part of run_all.sh. Usage, after process3.py:
#   python3 scripts/valida_encuesta.py WORK OUT.csv 2019.zip 2024.zip
# with https://www.inei.gob.pe/media/DATOS_ABIERTOS/ENAHO/DATA/2024.zip and .../DATA/2019/Anual.zip
# Only 2019 and 2024 are used: in 2017, 2018, 2022 and 2023 the published coordinates do not match the reported times in rural areas.
# Writes group totals only, never single households.
import sys,os,re,io,csv,zipfile,numpy as np
W_,OUT_,ZIPS_=sys.argv[1],sys.argv[2],sys.argv[3:]
OBS=[]   # year, stratum, facility type, minutes, weight, lat, lon
def files(path):
    z=zipfile.ZipFile(path)
    for n in z.namelist():
        if re.search(r'Modulo0?[14]\.zip$',n):
            q=zipfile.ZipFile(io.BytesIO(z.read(n)))
            for m in q.namelist():
                if re.search(r'-(100|400)\.csv$',m.lower()): yield m,q.open(m)
        elif re.search(r'-(100|400)\.csv$',n.lower()): yield n,z.open(n)
num=lambda t:0. if t.strip() in('','99') else float(t)
for path in ZIPS_:
    home={}
    for n,f in sorted(files(path),key=lambda t:'400' in t[0]):
        yr=int(re.search(r'-(20\d\d)-',n).group(1)); t=io.TextIOWrapper(f,encoding='latin-1',newline=''); h=t.readline(); d=max(',;|',key=h.count)
        r=csv.reader(t,delimiter=d); ix={c.strip('ï»¿"\r\n ').upper():i for i,c in enumerate(h.split(d))}; key=lambda p:tuple(p[ix[c]].strip() for c in('CONGLOME','VIVIENDA','HOGAR'))
        if '100' in n.rsplit('-',1)[1]:
            for p in r:
                try: home[key(p)]=(float(p[ix['LATITUD']]),float(p[ix['LONGITUD']]))
                except ValueError: pass
        else:
            for p in r:
                m=num(p[ix['P407G1']])*1440+num(p[ix['P407G2']])*60+num(p[ix['P407G3']]); g=[c for c in range(1,8) if p[ix[f'P403{c}']].strip() not in('','0')]
                if m>0 and len(g)==1 and key(p) in home: OBS.append((yr,int(p[ix['ESTRATO']]),g[0],m,num(p[ix['FACTOR07']]),*home[key(p)]))
OBS=np.array(OBS); print('answers',len(OBS))
SRC_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'travel3.py')).read(); I_=SRC_.index('VP=pts(vlat,vlon)'); J_=SRC_.index('def run('); K_=SRC_.index('out={}\n',J_)
sys.argv=['travel3',W_,'run']; exec(SRC_[:I_],globals())
U_,INV_=np.unique(OBS[:,5:],axis=0,return_inverse=True); INV_=INV_.ravel(); VP=pts(U_[:,0],U_[:,1]); exec(SRC_[J_:K_],globals())
es_=np.array([CJ['tab']['inst'][x]=='ESSALUD' for x in C['i']]); yr,est,typ,m,w=OBS[:,:5].T
best=lambda ref:np.minimum(run(ref,tdrive,True)[0][0],run(ref,twalk,False)[0][0])[INV_]
P_,H_,X_=np.isin(typ,(1,2,3)),typ==5,typ==6
mod=np.where(H_,best(hosp),np.where(X_,best(np.where(es_&gen&(lvl==2))[0]),best(prim)))
o_=csv.writer(open(OUT_,'w',newline='',encoding='utf-8'),lineterminator='\n')
o_.writerow('anio destino zona respuestas mediana_reportada mediana_modelo pct_dentro_x1.5 pct_dentro_x2 pct_reportado_mas_30_min pct_modelo_mas_30_min pct_reportado_mas_60_min pct_modelo_mas_60_min'.split())
for y_ in (2019,2024):
    for dn,D_ in (('posta o centro de salud publico',P_),('hospital publico o de EsSalud',H_|X_)):
        for zn,E_ in (('ciudad',est<=3),('pueblo',(est>3)&(est<=6)),('campo',est>=7),('todas',est>0)):
            s_=D_&E_&(yr==y_); L_=np.abs(np.log(np.maximum(mod[s_],1)/m[s_])); pc_=lambda t,h:round(100*np.average(t[s_]>h,weights=w[s_]),1)
            o_.writerow([y_,dn,zn,s_.sum(),round(np.median(m[s_])),round(np.median(mod[s_])),round(100*(L_<=np.log(1.5)+1e-9).mean()),round(100*(L_<=np.log(2)+1e-9).mean()),pc_(m,30),pc_(mod,30),pc_(m,60),pc_(mod,60)])
