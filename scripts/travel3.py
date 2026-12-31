# Travel time v3: roads (Overture/OSM) + lowland rivers + terrain (Mapzen terrarium z10)
import pyarrow.parquet as pq, pyarrow.compute as pc, numpy as np, shapely, json, os, sys, time
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from common import *
SITE=sys.argv[1]; MODE=sys.argv[2] if len(sys.argv)>2 else 'run'
K=float(os.environ.get('K','2.0')); MINOR=float(os.environ.get('MINOR','0.75')); SCALE=float(os.environ.get('SCALE','1.0'))
# v1.7: minutes added once to every trip by vehicle or boat (getting out, waiting for or finding a ride); fitted to the INEI household
# survey ENAHO 2019 and checked with the 2024 answers and the reported trips (see VALIDACION.md). Walking trips do not get it.
WAIT=float(os.environ.get('WAIT','9'))
t0=time.time(); R=6371.0088
# ---------- terrain
M=np.load(os.path.join(CACHE,'elev_z10.npy')).astype(np.float32); Z,x0,y0=np.load(os.path.join(CACHE,'elev_z10_meta.npy')); n2=2**Z
M=np.clip(M,-100,6800)
from scipy.ndimage import uniform_filter
MS=uniform_filter(M,size=3)   # ~450 m smoothing so single noisy pixels don't create cliffs
def pix(lon,lat):
    px=((lon+180)/360*n2-x0)*256; r=np.radians(lat); py=((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*n2-y0)*256
    return np.clip(px.astype(int),1,M.shape[1]-2),np.clip(py.astype(int),1,M.shape[0]-2)
def grad(lon,lat):
    px,py=pix(lon,lat); res=156543.03*np.cos(np.radians(lat))/n2   # m per pixel
    gx=(MS[py,px+1]-MS[py,px-1])/(2*res); gy=(MS[py+1,px]-MS[py-1,px])/(2*res)
    return np.sqrt(gx*gx+gy*gy)
tobler=lambda g:6*np.exp(-3.5*(g+0.05))
# ---------- roads
T=pq.read_table(os.path.join(CACHE,'peru_roads.parquet'),columns=['class','connectors','road_surface','geometry'])
n=T.num_rows
geoms=shapely.from_wkb(T.column('geometry').to_numpy(zero_copy_only=False))
coords,gi=shapely.get_coordinates(geoms,return_index=True)
la=np.radians(coords[:,1]);lo=np.radians(coords[:,0]); same=gi[1:]==gi[:-1]
h=np.sin((la[1:]-la[:-1])/2)**2+np.cos(la[1:])*np.cos(la[:-1])*np.sin((lo[1:]-lo[:-1])/2)**2
L=np.bincount(gi[:-1],weights=2*R*np.arcsin(np.sqrt(np.clip(h,0,1)))*same,minlength=n)
cls=np.array(T.column('class').to_pylist(),dtype=object)
surf=np.array([(r[0]['value'] if r else None) for r in T.column('road_surface').to_pylist()],dtype=object)
PAVED={'paved','paving_stones','metal'}; UNP={'unpaved','dirt','gravel'}
SP={'motorway':(90,50,90),'trunk':(70,40,65),'primary':(60,35,55),'secondary':(50,30,40),'tertiary':(40,25,30),'unclassified':(30,20,25),
    'residential':(25,20,25),'living_street':(15,15,15),'service':(20,15,20),'track':(20,15,15),'unknown':(25,15,20)}
v=np.zeros(n); isroad=np.zeros(n,bool)
for i in range(n):
    c=cls[i]
    if c in SP:
        a_,b_,u_=SP[c]; s=surf[i]; v[i]=a_ if s in PAVED else b_ if s in UNP else u_; isroad[i]=True
        # v1.5: unpaved roads, and minor roads of unknown surface, are slower than the class suggests (see VALIDACION.md)
        if s in UNP or (s not in PAVED and c not in ('motorway','trunk','primary')): v[i]*=MINOR
con=T.column('connectors').combine_chunks()
off=con.offsets.to_numpy(); ids=pc.struct_field(con.values,'connector_id').to_numpy(zero_copy_only=False); at=pc.struct_field(con.values,'at').to_numpy(zero_copy_only=False)
uid,nid=np.unique(ids,return_inverse=True); NN=len(uid)
segid=np.repeat(np.arange(n),np.diff(off))
k=np.arange(len(ids)-1); ok=segid[k]==segid[k+1]
a=nid[k[ok]]; b=nid[k[ok]+1]; s=segid[k[ok]]; km=np.abs(at[k[ok]+1]-at[k[ok]])*L[s]
xy=shapely.get_coordinates(shapely.line_interpolate_point(geoms[segid],at,normalized=True))
nodexy=np.zeros((NN,2)); nodexy[nid]=xy
# v1.5: long stretches between junctions are cut into pieces of at most STEP km, so that a village beside a road joins it at the
# nearest point of the road and not at the next junction (which could be kilometres away).
STEP=float(os.environ.get('STEP','0.25'))
if STEP>0:
    sg=s; f0=at[k[ok]]; f1=at[k[ok]+1]; m_=np.maximum(np.ceil(km/STEP).astype(int),1); big_=m_>1; q=np.where(big_)[0]; mq=m_[q]
    e_=np.repeat(q,mq); st=np.r_[0,np.cumsum(mq)[:-1]]; j_=np.arange(mq.sum())-np.repeat(st,mq); M_=np.repeat(mq,mq)
    inner=j_<M_-1   # the new node at the end of each piece except the last one
    newid=np.full(len(e_),-1); newid[inner]=NN+np.arange(inner.sum())
    fr=f0[e_]+(f1[e_]-f0[e_])*(j_+1)/M_
    nxy=shapely.get_coordinates(shapely.line_interpolate_point(geoms[sg[e_[inner]]],fr[inner],normalized=True))
    ea=np.where(j_==0,a[e_],np.r_[-1,newid[:-1]]); eb=np.where(j_==M_-1,b[e_],newid)
    a=np.r_[a[~big_],ea]; b=np.r_[b[~big_],eb]; s=np.r_[sg[~big_],sg[e_]]; km=np.r_[km[~big_],km[e_]/M_]
    nodexy=np.r_[nodexy,nxy]; NN=len(nodexy)
# v1.5: roads detected by Microsoft in aerial images that OpenStreetMap does not have (see ms_roads.py)
MSF=os.path.join(ENTRADAS,'CAMINOS_MS.parquet')
if os.path.exists(MSF) and os.environ.get('MS','1')=='1':
    mg=shapely.from_wkb(pq.read_table(MSF).column(0).to_numpy(zero_copy_only=False)); wgs=lambda q:np.c_[q[:,0]*np.pi/180*R*np.cos(np.radians(-9.5)),q[:,1]*np.pi/180*R]
    c_=shapely.get_coordinates(mg); dk_=lambda p,q:np.hypot((p[:,0]-q[:,0])*np.cos(np.radians(p[:,1])),p[:,1]-q[:,1])*np.pi/180*R
    # drop what has been added to OpenStreetMap since (middle of the line within 40 m of a mapped node or short piece)
    old=cKDTree(wgs(nodexy)); md=shapely.get_coordinates(shapely.line_interpolate_point(mg,.5,normalized=True))
    near_=shapely.STRtree(geoms).query_nearest(shapely.points(md),max_distance=40/111000,all_matches=False)[0]; kp=np.ones(len(mg),bool); kp[near_]=False; mg=mg[kp]
    Lm=shapely.length(mg); pc_=np.maximum(np.ceil(Lm*111/0.25).astype(int),1); st=np.r_[0,np.cumsum(pc_+1)[:-1]]; tot=(pc_+1).sum()
    li=np.repeat(np.arange(len(mg)),pc_+1); jj=np.arange(tot)-st[li]; pxy=shapely.get_coordinates(shapely.line_interpolate_point(mg[li],jj/pc_[li],normalized=True))
    f_=np.where(jj<pc_[li])[0]; lk=np.zeros(len(mg)); cc,ci_=shapely.get_coordinates(mg,return_index=True); sm=ci_[1:]==ci_[:-1]; lk=np.bincount(ci_[:-1],weights=dk_(cc[:-1],cc[1:])*sm,minlength=len(mg))
    ma,mb,mk=f_+NN,f_+1+NN,(lk/pc_)[li[f_]]
    ends=np.where((jj==0)|(jj==pc_[li]))[0]; tp=cKDTree(wgs(pxy)); q_=cKDTree(wgs(pxy[ends])).query_pairs(0.03,output_type='ndarray')   # ends of detected roads that touch
    la1,lb1=ends[q_[:,0]]+NN,ends[q_[:,1]]+NN
    de,ie=old.query(wgs(pxy),distance_upper_bound=0.15); isend=np.zeros(tot,bool); isend[ends]=True; lnk=np.where(np.isfinite(de)&(isend|(de<0.06)))[0]   # joins to mapped roads
    la1=np.r_[la1,lnk+NN]; lb1=np.r_[lb1,ie[lnk]]; nodexy=np.r_[nodexy,pxy]; NN=len(nodexy)
    RV=pq.read_table(os.path.join(CACHE,'peru_rivers.parquet'),columns=['class','geometry']); rv=shapely.from_wkb(RV.column('geometry').to_numpy(zero_copy_only=False))[np.array(RV.column('class').to_pylist())=='river']
    ls_=shapely.linestrings(np.stack([nodexy[la1],nodexy[lb1]],1)); bad=np.zeros(len(ls_),bool); bad[np.unique(shapely.STRtree(rv).query(ls_,predicate='intersects')[0])]=True   # never join across a river
    la1,lb1=la1[~bad],lb1[~bad]
    v=np.r_[v,20*MINOR,10]; isroad=np.r_[isroad,True,True]
    a=np.r_[a,ma,la1]; b=np.r_[b,mb,lb1]; km=np.r_[km,mk,dk_(nodexy[la1],nodexy[lb1])*1.3]; s=np.r_[s,np.full(len(ma),len(v)-2),np.full(len(la1),len(v)-1)]
    print('detected roads added',len(mg),'km',lk.sum().round(),'joins',len(la1),'river joins avoided',bad.sum())
mid=(nodexy[a]+nodexy[b])/2; g=grad(mid[:,0],mid[:,1])
vcar=v[s]*SCALE/(1+K*g)
tdrive=np.where(isroad[s],km/np.maximum(vcar,1e-3)*60,km/tobler(np.minimum(g,0.30))*60)
twalk=km/tobler(np.where(isroad[s],np.minimum(g,0.10),np.minimum(g,0.30)))*60
print('graph',NN,len(a),round(time.time()-t0))
def unit(lat,lon):
    la,lo=np.radians(lat),np.radians(lon); return np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]
ch2km=lambda d:2*R*np.arcsin(np.clip(d/2,0,1))
tree=cKDTree(unit(nodexy[:,1],nodexy[:,0]))
DET=1.3
def offroad_min(lat,lon,dkm):   # walking off-path from a point to the network
    return dkm*DET/(0.8*tobler(np.minimum(grad(lon,lat),0.35)))*60
# ---------- bridge road islands: OSM often has short road/path pieces not joined to the main network.
# Each island gets one off-road walking link (same speed rule as village access) to the nearest node of the main network.
from scipy.sparse.csgraph import connected_components
_,lab=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(NN,NN)),directed=False)
big=np.bincount(lab).argmax(); isl=np.where(lab!=big)[0]; main=np.where(lab==big)[0]
dm,jm=cKDTree(unit(nodexy[main,1],nodexy[main,0])).query(unit(nodexy[isl,1],nodexy[isl,0])); dk=ch2km(dm)
o=np.lexsort((dk,lab[isl])); first=np.r_[True,lab[isl][o][1:]!=lab[isl][o][:-1]]; sel=o[first]
ba=isl[sel]; bb=main[jm[sel]]; mid=(nodexy[ba]+nodexy[bb])/2
bt=dk[sel]*DET/(0.8*tobler(np.minimum(grad(mid[:,0],mid[:,1]),0.35)))*60
a=np.r_[a,ba]; b=np.r_[b,bb]; tdrive=np.r_[tdrive,bt]; twalk=np.r_[twalk,bt]
print('islands bridged',len(ba),'median km',np.median(dk[sel]).round(2))
if MODE=='calib':
    # (from, to, typical driving hours from route planners)
    TR=[('Lima','Huancayo',-12.046,-77.043,-12.068,-75.210,6.5),('Lima','Trujillo',-12.046,-77.043,-8.112,-79.029,8.5),('Cusco','Puno',-13.517,-71.979,-15.840,-70.022,6.5),
        ('Cusco','Puerto Maldonado',-13.517,-71.979,-12.593,-69.189,9.0),('Arequipa','Puno',-16.409,-71.537,-15.840,-70.022,5.0),('Lima','Huaraz',-12.046,-77.043,-9.527,-77.528,7.5),
        ('Chiclayo','Chachapoyas',-6.771,-79.841,-6.231,-77.869,8.5),('Cajamarca','Trujillo',-7.164,-78.513,-8.112,-79.029,6.0),('Huancayo','Huancavelica',-12.068,-75.210,-12.787,-74.976,3.0),
        ('Cusco','Abancay',-13.517,-71.979,-13.634,-72.881,4.5),('Ayacucho','Lima',-13.163,-74.224,-12.046,-77.043,9.5),('Tarapoto','Yurimaguas',-6.482,-76.373,-5.902,-76.124,2.5)]
    G=coo_matrix((np.r_[tdrive,tdrive]+1e-6,(np.r_[a,b],np.r_[b,a])),shape=(NN,NN)).tocsr()
    errs=[]
    for nm1,nm2,la1,lo1,la2,lo2,hrs in TR:
        _,i1=tree.query(unit(np.array([la1]),np.array([lo1]))); _,i2=tree.query(unit(np.array([la2]),np.array([lo2])))
        d=dijkstra(G,indices=i1[0],limit=60*30)[i2[0]]/60
        errs.append(np.log(d/hrs)); print(f'{nm1}-{nm2}: model {d:.1f} h vs typical {hrs} h')
    print('K',K,'SCALE',SCALE,'mean log ratio',np.mean(errs).round(3),'rmse',np.sqrt(np.mean(np.square(errs))).round(3)); sys.exit()
# ---------- rivers
RG=np.load(os.path.join(CACHE,'rivers_graph.npz')); rxy=RG['xy']; NR=len(rxy)
ra=RG['a']+NN; rb=RG['b']+NN; rt=RG['km']/np.where(RG['named'],16.0,8.0)*60
rd,ri=tree.query(unit(rxy[:,1],rxy[:,0])); rkm=ch2km(rd); link=rkm<1.0
la_=np.arange(NR)[link]+NN; lb_=ri[link]; lt_=offroad_min(rxy[link,1],rxy[link,0],rkm[link])+10
allxy=np.r_[nodexy,rxy]; tree2=cKDTree(unit(allxy[:,1],allxy[:,0]))
if MODE=='viajes':
    # compares the model with travel times reported by health offices and published studies (entradas/viajes_reportados.csv)
    import csv
    W=list(csv.DictReader(open(sys.argv[3],encoding='utf-8'))); out_=csv.writer(open(sys.argv[4],'w',newline='',encoding='utf-8'))
    out_.writerow(list(W[0])+['minutos_modelo'])
    for md in ('vehiculo','a_pie','bote'):
        w_=[x for x in W if (x['modo'] if x['modo']!='lancha_rapida' else 'bote')==md]
        if not w_: continue
        bt=md=='bote'; te=twalk if md=='a_pie' else tdrive; N_=NN+NR if bt else NN; tr=tree2 if bt else tree
        ea,eb,et=(np.r_[a,ra,la_],np.r_[b,rb,lb_],np.r_[te,rt,lt_]) if bt else (a,b,te)
        G=coo_matrix((np.r_[et,et]+1e-6,(np.r_[ea,eb],np.r_[eb,ea])),shape=(N_,N_)).tocsr()
        o_=np.array([[float(x['lat_o']),float(x['lon_o'])] for x in w_]); d_=np.array([[float(x['lat_d']),float(x['lon_d'])] for x in w_])
        do,io=tr.query(unit(o_[:,0],o_[:,1])); dd_,id_=tr.query(unit(d_[:,0],d_[:,1]))
        ex=offroad_min(o_[:,0],o_[:,1],ch2km(do))+offroad_min(d_[:,0],d_[:,1],ch2km(dd_))
        ud,inv=np.unique(id_,return_inverse=True); D=dijkstra(G,directed=True,indices=ud,limit=60*48)
        for x,z in zip(w_,D[inv,io]+ex): out_.writerow(list(x.values())+[round(float(z)+(0 if md=='a_pie' else WAIT),1)])
    print('trips done',round(time.time()-t0)); sys.exit()
CJ=json.load(open(SITE+'/clinics.json')); C=CJ['C']; V=json.load(open(SITE+'/ccpp.json'))
clat=np.array(C['lat'])/1e4; clon=np.array(C['lon'])/1e4; f=np.array(C['f'])
lvl=f>>2; pub=(f&2)>0; gen=(f&1)>0
prim=np.where(pub&gen&(lvl>=1))[0]; hosp=np.where(pub&gen&(lvl==2))[0]
vlat=np.array(V['lat'])/1e4; vlon=np.array(V['lon'])/1e4
dv,iv=tree.query(unit(vlat,vlon)); wv=ch2km(dv)
dc,ic=tree.query(unit(clat,clon)); wc=ch2km(dc)
dc2,ic2=tree2.query(unit(clat,clon)); wc2=ch2km(dc2)
oc=offroad_min(clat,clon,wc); oc2=offroad_min(clat,clon,wc2)
def pts(lat,lon):   # how a set of points joins the network: nearest node (roads only / roads+rivers) and walking minutes to it
    d1_,i1_=tree.query(unit(lat,lon)); d2_,i2_=tree2.query(unit(lat,lon))
    return dict(lat=lat,lon=lon,iv=i1_,ov=offroad_min(lat,lon,ch2km(d1_)),iv2=i2_,ov2=offroad_min(lat,lon,ch2km(d2_)),sp=0.8*tobler(np.minimum(grad(lon,lat),0.35)))
VP=pts(vlat,vlon)
# HRSL population cells (~1 km): their own travel times are used to give each cell to a nearby village with similar access (population3.py)
HG=np.load(os.path.join(CACHE,'hrsl_001.npy')); hy,hx=np.nonzero(HG>0); CP=pts(-19.0+(hy+.5)*0.01,-82.0+(hx+.5)*0.01)
def run(ref,tedge,boat,PS=(VP,)):
    wait=0 if tedge is twalk else WAIT
    m=len(ref); base=NN+NR if boat else NN; src=base+np.arange(m)
    ic_,oc_=(ic2,oc2) if boat else (ic,oc)
    ea,eb,et=(np.r_[a,ra,la_],np.r_[b,rb,lb_],np.r_[tedge,rt,lt_]) if boat else (a,b,tedge)
    G=coo_matrix((np.r_[et,et,oc_[ref],oc_[ref]]+1e-6,(np.r_[ea,eb,src,ic_[ref]],np.r_[eb,ea,ic_[ref],src])),shape=(base+m,base+m)).tocsr()
    D,P,S=dijkstra(G,directed=True,indices=src,min_only=True,return_predecessors=True)
    ct=cKDTree(unit(clat[ref],clon[ref])); res=[]
    for Q in PS:
        iv_,ov_=(Q['iv2'],Q['ov2']) if boat else (Q['iv'],Q['ov'])
        tt=D[iv_]+ov_+wait; who=S[iv_]-base
        dd,jj=ct.query(unit(Q['lat'],Q['lon'])); tw=ch2km(dd)*DET/Q['sp']*60
        use=~np.isfinite(tt)|(tw<tt); res.append((np.where(use,tw,tt),ref[np.where(use,jj,who).astype(int)]))
    return res
out={}
for nm,ref in (('p',prim),('h',hosp)):
    for md,te,bt in (('car',tdrive,True),('walk',twalk,False),('road',tdrive,False)):
        r_=run(ref,te,bt,(VP,CP) if md!='road' else (VP,)); out[nm+md]=r_[0]; tt=out[nm+md][0]
        if md!='road': out['cell'+nm+md]=r_[1][0]
        print(nm,md,'median',np.median(tt).round(1),'>60',(tt>60).mean().round(3),'>120',(tt>120).mean().round(3))
    # walking is always an option, so "vehicle or boat" is never slower than walking
    (tc,cc),(tw_,cw)=out[nm+'car'],out[nm+'walk']; w_=tw_<tc
    out[nm+'car']=(np.where(w_,tw_,tc),np.where(w_,cw,cc)); print(nm,'car replaced by walk',w_.sum())
# ---------- service levels and EsSalud (v1.4): same model, other destination sets, villages only
# levels: p = I-1 or higher (posta), c = I-3 or higher (centro de salud), h = II-1..III-2 (hospital), x = III-1/III-2 (alta complejidad); plus reviewed II-E/III-E
# networks: '' = public (MINSA, regional governments, municipalities); 'e' = public + EsSalud
crank=np.array(C['r'])   # 1-8 = I-1..III-2; II-E and III-E hospitals as decided in entradas/HOSPITALES_E.csv (process3.py)
ess=np.array([CJ['tab']['inst'][x]=='ESSALUD' for x in C['i']])
LV={'p':1,'c':3,'h':5,'x':7}
for L,lo in LV.items():
    for N,net in (('',pub),('e',pub|ess)):
        nm=L+N
        if nm in ('p','h'): continue   # already done above (with population cells)
        ref=np.where(net&gen&(crank>=lo))[0]
        (tc,cc),=run(ref,tdrive,True); (tw_,cw),=run(ref,twalk,False); w_=tw_<tc
        out[nm+'car']=(np.where(w_,tw_,tc),np.where(w_,cw,cc)); out[nm+'walk']=(tw_,cw)
        print(nm,len(ref),'car median',np.median(out[nm+'car'][0]).round(1),'>120',(out[nm+'car'][0]>120).mean().round(3))
cap=lambda arr:[int(min(round(x),65000)) for x in arr]
for L in LV:
    for N in ('','e'):
        if L+N in ('p','h'): continue
        for mk,md in (('c','car'),('w','walk')):
            V['t'+L+N+mk]=cap(out[L+N+md][0]); V['c'+L+N+mk]=[int(x) for x in out[L+N+md][1]]
V['tpc']=cap(out['pcar'][0]);V['cpc']=[int(x) for x in out['pcar'][1]];V['tpw']=cap(out['pwalk'][0]);V['cpw']=[int(x) for x in out['pwalk'][1]]
V['thc']=cap(out['hcar'][0]);V['chc']=[int(x) for x in out['hcar'][1]];V['thw']=cap(out['hwalk'][0]);V['chw']=[int(x) for x in out['hwalk'][1]]
V['off']=[int(round(x*10)) for x in wv]
V['boat']=[int(p<0.9*q)+2*int(h_<0.9*r_) for p,q,h_,r_ in zip(out['pcar'][0],out['proad'][0],out['hcar'][0],out['hroad'][0])]
# confidence flag per village: 0 high, 1 medium, 2 low (see README "Confianza")
fx=np.array(C['fx']); tp=out['pcar'][0]; d1=np.array(V['d1'])/10
tp=np.maximum(tp-WAIT,0); spd=np.where(tp>0,d1/np.maximum(tp,1e-6)*60,99); far=d1>3
low=(wv>5)|(far&(spd<1)); med=(wv>2)|(far&(spd<2))|(lab[iv]!=big)|np.isin(fx[out['pcar'][1]],(1,2,4))
V['q']=[int(x) for x in np.where(low,2,np.where(med,1,0))]
print('confianza alta/media/baja',np.bincount(V['q'],minlength=3))
px,py=pix(vlon,vlat); V['elev']=[int(x) for x in M[py,px]]
cellt={k:np.minimum(out['cell'+k+'car'],out['cell'+k+'walk']).astype(np.float32) for k in 'ph'}
np.savez_compressed(os.path.join(CACHE,'cell_times.npz'),hy=hy,hx=hx,p=cellt['p'],h=cellt['h'])
json.dump(V,open(SITE+'/ccpp.json','w'),ensure_ascii=False,separators=(',',':'))
print('total',round(time.time()-t0))
