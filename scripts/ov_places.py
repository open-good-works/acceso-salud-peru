# Named health facilities from Overture Maps "places", used to locate facilities whose
# official coordinates are missing or wrong.
import pyarrow.fs as pf, pyarrow.parquet as pq, pyarrow as pa, pyarrow.compute as pc, json, os, shapely
from concurrent.futures import ThreadPoolExecutor
from common import *
from locate import norm, HEALTH, HCAT
fs=s3(); W,S,E,N=-81.5,-18.6,-68.5,0.2
fl=[f.path for f in fs.get_file_info(pf.FileSelector(f'overturemaps-us-west-2/release/{OVERTURE}/theme=places/type=place/')) if f.path.endswith('.parquet')]
COL=['names','basic_category','geometry','confidence','operating_status','bbox']
def job(p):
    f=pq.ParquetFile(fs.open_input_file(p)); md=f.metadata; nm=[md.schema.column(i).path for i in range(md.num_columns)]
    ix={k:nm.index('bbox.'+k) for k in ('xmin','xmax','ymin','ymax')}; out=[]
    for g in range(md.num_row_groups):
        st={k:md.row_group(g).column(i).statistics for k,i in ix.items()}
        if st['xmin'].min>E or st['xmax'].max<W or st['ymin'].min>N or st['ymax'].max<S: continue
        t=f.read_row_group(g,columns=COL); x=pc.struct_field(t.column('bbox'),'xmin'); y=pc.struct_field(t.column('bbox'),'ymin')
        t=t.filter(pc.and_(pc.and_(pc.less(x,E),pc.greater(x,W)),pc.and_(pc.less(y,N),pc.greater(y,S))))
        xy=shapely.get_coordinates(shapely.from_wkb(t.column('geometry').to_numpy(zero_copy_only=False)))
        for n,c,q,o in zip(t.column('names').to_pylist(),t.column('basic_category').to_pylist(),xy,t.column('operating_status').to_pylist()):
            n=norm((n or {}).get('primary'))
            if o=='permanently_closed' or not HEALTH.search(n): continue
            if c in HCAT or 'SALUD' in n or 'POSTA' in n or 'HOSPITAL' in n: out.append((n,round(q[1],6),round(q[0],6)))
    return out
with ThreadPoolExecutor(12) as ex: R=sorted({x for o in ex.map(job,fl) for x in o})
print('named health places',len(R)); json.dump(R,open(os.path.join(CACHE,'places_salud.json'),'w'),ensure_ascii=False)
