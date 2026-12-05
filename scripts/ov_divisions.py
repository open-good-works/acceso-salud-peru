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
json.dump(dict(cty=cty),open(os.path.join(CACHE,'overture_pe_pop.json'),'w'))
print('provinces',len(cty))
