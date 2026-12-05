import pyarrow.fs as pf, pyarrow.parquet as pq, pyarrow as pa, pyarrow.compute as pc, os, json, time
from concurrent.futures import ThreadPoolExecutor
px=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
fs=pf.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=px,tls_ca_file_path=os.path.expanduser('~/.ccr/ca-bundle.crt'))
res=json.load(open(os.path.expanduser('~/ov/rg_water.json')))
W,S,E,N=-81.5,-18.5,-68.5,0.2
def get(a):
    p,g=a; t=pq.ParquetFile(fs.open_input_file(p)).read_row_group(g,columns=['subtype','class','names','geometry','bbox','is_intermittent'])
    b=t.column('bbox')
    m=pc.and_(pc.and_(pc.less_equal(pc.struct_field(b,'xmin'),E),pc.greater_equal(pc.struct_field(b,'xmax'),W)),pc.and_(pc.less_equal(pc.struct_field(b,'ymin'),N),pc.greater_equal(pc.struct_field(b,'ymax'),S)))
    m=pc.and_(m,pc.is_in(t.column('class'),value_set=pa.array(['river','canal'])))
    return t.filter(m)
jobs=[(p,g) for p,h in res for g,_,_ in h]
with ThreadPoolExecutor(12) as ex: T=pa.concat_tables(list(ex.map(get,jobs)))
print(T.num_rows, pc.value_counts(T.column('subtype')).to_pylist())
pq.write_table(T,os.path.expanduser('~/ov/peru_rivers.parquet'))
