"""Fetch only pinned, public HF assets and verify their contents before use."""
import concurrent.futures as cf, hashlib, os, re, sys, json, time, urllib.request, random
from pathlib import Path
BLOCK = 32*1024*1024

def require(ok):
    if not ok: raise ValueError('Asset verification failed')

def download_range(file, asset, start):
    size=asset['size']
    end=min(start+BLOCK,size)-1
    partial=size>BLOCK
    headers={'User-Agent':'PartyOfOne/1.0','Accept-Encoding':'identity'}
    if partial: headers['Range']=f'bytes={start}-{end}'
    for i in range(6):
        try:
            request=urllib.request.Request(asset['url'], headers=headers)
            with urllib.request.urlopen(request,timeout=50) as response:
                require(response.status==(206 if partial else 200))
                if partial: require(response.headers.get('Content-Range')==f'bytes {start}-{end}/{size}')
                require(response.geturl().startswith('https://'))
                remain=end-start+1
                with file.open('r+b',buffering=0) as f:
                    f.seek(start)
                    while remain:
                        chunk=response.read(min(remain,1<<20))
                        require(chunk and f.write(chunk)==len(chunk))
                        remain-=len(chunk)
                    require(not response.read(1))
            return end-start+1
        except Exception as e:
            if i==5:raise RuntimeError(f'Cannot download {file.name}, {type(e).__name__} {getattr(e,"code","")}') from None
            time.sleep((2**i)*0.7+random.random()*0.3)

def verify_file(a,file,name):
    require(file.stat().st_size==a['size'])
    with file.open('rb') as f:
        if 'sha256' in a: require(hashlib.file_digest(f,'sha256').hexdigest()==a['sha256'])
        else:
            require(a['size']<=32<<20)
            require(hashlib.sha1(('blob %d\0'%a['size']).encode()+f.read()).hexdigest()==a['git'])
    if file!=name:os.replace(file,name)

def fetch(rows,root,workers=16,*,file_limit=16<<30):
    pending={};left={};hashes=[];seen=set();total=0;last=time.monotonic()
    with cf.ThreadPoolExecutor(3) as verify, cf.ThreadPoolExecutor(workers) as network:
        for a in rows:
            require(re.fullmatch(r'https://huggingface.co/[\w.-]+/[\w.-]+/resolve/[a-f0-9]{40}/[\w./-]+',a['url']))
            p=Path(a['path'])
            require(p not in seen and not p.is_absolute() and '..' not in p.parts and 0<a['size']<=file_limit)
            seen.add(p)
            name=root/p
            name.parent.mkdir(exist_ok=True,parents=True)
            require(not name.is_symlink() and name.resolve().is_relative_to(root.resolve()))
            if name.exists():
                hashes.append(verify.submit(verify_file,a,name,name)); continue
            file=name.with_name('.'+name.name+'.part')
            require(not file.is_symlink())
            with file.open('wb') as f:f.truncate(a['size'])
            left[name]=a['size']
            for start in range(0,a['size'],BLOCK):
                pending[network.submit(download_range,file,a,start)]=a,file,name
        try:
            for future in cf.as_completed(pending):
                a,file,name=pending[future]
                count=future.result()
                total+=count;left[name]-=count
                if left[name]==0:hashes.append(verify.submit(verify_file,a,file,name))
                if time.monotonic()-last>12:
                    print('Received',total//1000000,'MB',flush=True);last=time.monotonic()
            require(len(hashes)==len(rows))
            for f in hashes:f.result()
        finally:
            for f in pending:f.cancel()
    print('Verified',len(rows),'files',flush=True)
if __name__=='__main__':
    fetch(json.loads(Path(sys.argv[1]).read_bytes()),Path(sys.argv[2]))
