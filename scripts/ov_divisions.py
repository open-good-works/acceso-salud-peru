# Province populations + polygons and locality populations for Peru from Overture Maps divisions.
import pyarrow.fs as pf, pyarrow.parquet as pq, pyarrow as pa, os, json, shapely
from common import CACHE, OVERTURE, s3
fs=s3(); B=f'overturemaps-us-west-2/release/{OVERTURE}/theme=divisions/'
def get(t,cols,flt):
    out=[pq.read_table(f.path,columns=cols,filesystem=fs,filters=flt) for f in fs.get_file_info(pf.FileSelector(B+t))]
    return pa.concat_tables([x for x in out if x.num_rows])
D=get('type=division/',['id','subtype','names','population'],[('country','=','PE'),('subtype','=','county')])
A=get('type=division_area/',['division_id','geometry'],[('country','=','PE'),('subtype','=','county')])
geo=dict(zip(A.column('division_id').to_pylist(),A.column('geometry').to_pylist()))
cty=[((n or {}).get('primary'),p,shapely.to_geojson(shapely.from_wkb(geo[i]))) for i,n,p in zip(D.column('id').to_pylist(),D.column('names').to_pylist(),D.column('population').to_pylist()) if i in geo]
# v1.5.1: Overture's figures for the nine provinces of the Lima region are wrong (e.g. Canta 270,011 and Barranca 6,398 people),
# so they are replaced by the 2017 census (INEI); together they add up to INEI's total for the region, 910,431.
CENSO_LIMA={'Barranca':144381,'Cajatambo':6559,'Canta':11548,'Cañete':240013,'Huaral':183898,'Huarochirí':58145,'Huaura':227685,'Oyón':17739,'Yauyos':20463}
assert all(sum(n==k for n,_,_ in cty)==1 for k in CENSO_LIMA),'province names changed in Overture'
cty=[(n,CENSO_LIMA.get(n,p),g) for n,p,g in cty]
json.dump(dict(cty=cty),open(os.path.join(CACHE,'overture_pe_pop.json'),'w'))
print('provinces',len(cty))
