# Shared paths and settings for the pipeline.
import os, re, urllib.request, ssl
ENTRADAS=os.environ.get('ENTRADAS','entradas')     # inputs kept in the repo (RENIPRESS csv, IGN CCPP zip)
CACHE=os.environ.get('CACHE','cache')              # downloaded / derived intermediates (not committed)
os.makedirs(CACHE,exist_ok=True)
RENIPRESS=os.path.join(ENTRADAS,'RENIPRESS.csv')
CCPP_DIR=os.path.join(CACHE,'ccpp'); CCPP=os.path.join(CCPP_DIR,'CCPP_IGN100K')
def _latest_overture():
    ctx=ssl.create_default_context(cafile=os.environ.get('CURL_CA_BUNDLE') or None)
    x=urllib.request.urlopen('https://overturemaps-us-west-2.s3.amazonaws.com/?list-type=2&prefix=release/&delimiter=/',context=ctx,timeout=60).read().decode()
    return sorted(re.findall(r'release/(\d{4}-\d{2}-\d{2}\.\d+)/',x))[-1]
OVERTURE=os.environ.get('OVERTURE_RELEASE') or _latest_overture()
def s3():
    import pyarrow.fs as pf
    px=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    kw=dict(anonymous=True,region='us-west-2')
    if px: kw['proxy_options']=px
    if os.environ.get('CURL_CA_BUNDLE'): kw['tls_ca_file_path']=os.environ['CURL_CA_BUNDLE']
    return pf.S3FileSystem(**kw)
