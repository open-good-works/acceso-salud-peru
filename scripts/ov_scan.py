import pyarrow.fs as pf, pyarrow.parquet as pq, os, json, time
from concurrent.futures import ThreadPoolExecutor
px=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
fs=pf.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=px,tls_ca_file_path=os.path.expanduser('~/.ccr/ca-bundle.crt'))
base='overturemaps-us-west-2/release/2026-11-18.0/theme=transportation/type=segment/'
fl=[f.path for f in fs.get_file_info(pf.FileSelector(base))]
W,S,E,N=-81.5,-18.5,-68.5,0.2
def scan(p):
    md=pq.ParquetFile(fs.open_input_file(p)).metadata
    names=[md.schema.column(i).path for i in range(md.num_columns)]
    ix={n:names.index(n) for n in ['bbox.xmin','bbox.xmax','bbox.ymin','bbox.ymax']}
    hits=[]
    for g in range(md.num_row_groups):
        rg=md.row_group(g); st={k:rg.column(i).statistics for k,i in ix.items()}
        if st['bbox.xmin'].min>E or st['bbox.xmax'].max<W or st['bbox.ymin'].min>N or st['bbox.ymax'].max<S: continue
        hits.append((g,rg.total_byte_size,rg.num_rows))
    return p,hits
t=time.time()
with ThreadPoolExecutor(16) as ex: res=list(ex.map(scan,fl))
res=[(p,h) for p,h in res if h]
print(len(res),'files', sum(len(h) for p,h in res),'rowgroups', sum(b for p,h in res for g,b,n in h)/1e9,'GB', sum(n for p,h in res for g,b,n in h),'rows', time.time()-t)
json.dump(res,open(os.path.expanduser('~/ov/rg.json'),'w'))
