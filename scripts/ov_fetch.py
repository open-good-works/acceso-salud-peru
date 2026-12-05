import pyarrow.fs as pf, pyarrow.parquet as pq, pyarrow as pa, pyarrow.compute as pc, os, json, time
from concurrent.futures import ThreadPoolExecutor
px=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
fs=pf.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=px,tls_ca_file_path=os.path.expanduser('~/.ccr/ca-bundle.crt'))
res=json.load(open(os.path.expanduser('~/ov/rg.json')))
W,S,E,N=-81.5,-18.5,-68.5,0.2

cols=['id','subtype','class','connectors','road_surface','geometry','bbox']
def get(arg):
    p,g=arg
    f=pq.ParquetFile(fs.open_input_file(p))
    t=f.read_row_group(g,columns=cols)
    b=t.column('bbox')
    m=pc.and_(pc.and_(pc.less_equal(pc.struct_field(b,'xmin'),E),pc.greater_equal(pc.struct_field(b,'xmax'),W)),
              pc.and_(pc.less_equal(pc.struct_field(b,'ymin'),N),pc.greater_equal(pc.struct_field(b,'ymax'),S)))
    m=pc.and_(m,pc.equal(t.column('subtype'),'road'))
    return t.filter(m)
jobs=[(p,g) for p,h in res for g,_,_ in h]
t0=time.time();out=[]
with ThreadPoolExecutor(12) as ex:
    for i,t in enumerate(ex.map(get,jobs)):
        out.append(t)
        if i%20==0: print(i,len(jobs),round(time.time()-t0),'s',flush=True)
T=pa.concat_tables(out); print(T.num_rows)
pq.write_table(T,os.path.expanduser('~/ov/peru_roads.parquet'))
print('done',time.time()-t0)
