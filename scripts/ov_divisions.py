# Province outlines from Overture Maps + province populations from INEI (entradas/POBLACION_PROVINCIAS.csv).
# v1.6: Overture's own population figures are no longer used. They were wrong or missing for several provinces
# (Callao had none, Canta had 270,011 people, Barranca 6,398, Caylloma and Condorcanqui were about 60 % too high).
# Every build now stops if a province is missing or a total does not match INEI's.
import pyarrow.fs as pf, pyarrow.parquet as pq, pyarrow as pa, os, json, csv, shapely
from common import CACHE, ENTRADAS, OVERTURE, s3
CENSO_2017,PROY_2022=31237385,33396698      # INEI national totals: 2017 census (with omission) and 30 June 2022 projection
R=list(csv.DictReader(open(os.path.join(ENTRADAS,'POBLACION_PROVINCIAS.csv'),encoding='utf-8')))
INEI={r['provincia']:int(r['proyeccion_2022']) for r in R}
assert len(R)==len(INEI)==196,'POBLACION_PROVINCIAS.csv must have the 196 provinces'
assert sum(int(r['censo_2017']) for r in R)==CENSO_2017 and sum(INEI.values())==PROY_2022,'province totals do not add up to the INEI national total'
# second, independent check: 2025 census counts, published so far only for the 27 provinces above 200,000 people (4.25 % not counted)
C25={r['provincia']:int(r['censo_2025_contada'])/(1-.0425) for r in R if r['censo_2025_contada']}
bad=[n for n,c in C25.items() if not 0.8<INEI[n]/c<1.2]; assert len(C25)>=27 and not bad,f'more than 20 % away from the 2025 census: {bad}'
fs=s3(); B=f'overturemaps-us-west-2/release/{OVERTURE}/theme=divisions/'
def get(t,cols,flt):
    out=[pq.read_table(f.path,columns=cols,filesystem=fs,filters=flt) for f in fs.get_file_info(pf.FileSelector(B+t))]
    return pa.concat_tables([x for x in out if x.num_rows])
D=get('type=division/',['id','subtype','names','population'],[('country','=','PE'),('subtype','=','county')])
A=get('type=division_area/',['division_id','geometry'],[('country','=','PE'),('subtype','=','county')])
geo=dict(zip(A.column('division_id').to_pylist(),A.column('geometry').to_pylist()))
ov=[((n or {}).get('primary'),p,geo[i]) for i,n,p in zip(D.column('id').to_pylist(),D.column('names').to_pylist(),D.column('population').to_pylist()) if i in geo]
names=[n for n,_,_ in ov]
assert sorted(names)==sorted(INEI),f'provinces differ between Overture and INEI: {set(names)^set(INEI)}'
cty=[(n,INEI[n],shapely.to_geojson(shapely.from_wkb(g))) for n,_,g in ov]
json.dump(dict(cty=cty),open(os.path.join(CACHE,'overture_pe_pop.json'),'w'))
off=[n for n,p,_ in ov if not p or not 0.75<p/INEI[n]<1.33]
print('provinces',len(cty),'| people',sum(INEI.values()),'| Overture figure missing or more than a third off (not used):',len(off),', '.join(sorted(off)))
