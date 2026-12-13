"""List the exact files used by a native workflow. Download only with --download."""
from pathlib import Path
import argparse,json,hashlib
from urllib.parse import urlsplit
import re
import sys

# Only the reviewed Edit 2511 file exceeds the default limit.
LARGE={
    'c9fdc158e46d3b61ef75f21ae866ca2fe808bf4a53643120d1c1e87c19280a4e':20533762817,
}
def max_size(rows):
    for row in rows:
        size=row['size']
        if size<=0 or (size>16<<30 and LARGE.get(row['sha256'])!=size):
            raise ValueError('Unexpected model size')
    return max([16<<30,*(r['size'] for r in rows)])

def weights(workflow):
    doc=json.loads(workflow.read_bytes())
    sources=[doc,*(doc.get('definitions') or {}).get('subgraphs',[])]
    files=set()
    for group in sources:
        for node in group['nodes']:
            if node['type'] not in ['CheckpointLoaderSimple','UNETLoader','VAELoader','CLIPLoader','LoraLoaderModelOnly','LoraLoader']:continue
            values=node.get('widgets_values',[])
            if not values:continue
            file=values[0]
            if not isinstance(file,str) or Path(file).name!=file or not file.endswith('.safetensors'):raise ValueError('Unexpected model node')
            files.add(file)
    if not files:raise ValueError('No supported model files in workflow')
    return files

def lookup(names,metadata):
    matches={}
    for row in metadata:
        path=Path(row['path'])
        if path.name not in names:continue
        assert path.parent.as_posix() in ['diffusion_models','text_encoders','vae','loras','checkpoints']
        assert path.name not in matches
        assert re.fullmatch(r'[0-9a-f]{64}',row['sha256'])
        url=urlsplit(row['url'])
        if url.scheme!='https' or url.netloc!='huggingface.co' or re.match(r'/[\w.-]+/[\w.-]+/resolve/[\da-f]{40}/',url.path) is None:
            raise ValueError('Only pinned Hugging Face files are supported')
        matches[path.name]=row
    rows=list(matches.values())
    max_size(rows)
    return rows,sorted(names-set(matches))

def verify(rows,local,root,kit):
    """Check installed files without network access or deserializing model tensors."""
    expected={r['path']:r['sha256'] for r in rows}
    if local:
        if local!=['cast-0600.safetensors']:raise ValueError('Unrecognized adapter')
        expected['loras/cast-0600.safetensors']='0cc0d27e12709f2954b96a51b0527abed0ad0644681840d452fbc512855ccd41'
    ok=True
    for path,digest in sorted(expected.items()):
        target=root/path
        if not target.resolve().is_relative_to(root.resolve()) or target.is_symlink():status='Outside model folder'
        elif not digest:status='Unknown hash'
        elif not target.is_file():status='Missing'
        else:
            with target.open('rb') as f:
                status='OK' if hashlib.file_digest(f,'sha256').hexdigest()==digest else 'Different file'
        print(status,path,sep='  ')
        if status!='OK':ok=False
    return ok

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('workflow',type=Path)
    p.add_argument('--comfy',type=Path,help='ComfyUI directory with an existing models folder')
    p.add_argument('--download',action='store_true',help='Fetch the pinned public weights into ComfyUI')
    p.add_argument('--verify',action='store_true',help='Check all required models and adapters against the supplied hashes')
    a=p.parse_args()
    rows,local=lookup(weights(a.workflow),json.loads(Path(__file__).with_name('weights.json').read_bytes()))
    for x in rows:print(x['path'],f"({x['size']/1e9:.2f} GB)",x['url'],sep='\n  ')
    print(f"Total public weights {sum(x['size'] for x in rows)/1e9:.2f} GB")
    for f in local:
        print('Install this file separately. See klein/README.md. Destination: models/loras/'+f)
    if a.download or a.verify:
        if not a.comfy or not (a.comfy/'models').is_dir():p.error('Supply --comfy with your ComfyUI installation')
        root=(a.comfy/'models').resolve()
    if a.download:
        for row in rows:
            dst=root/row['path']
            if not dst.resolve().is_relative_to(root) or dst.is_symlink():raise ValueError(f'Unsafe destination {dst.name}')
            if dst.exists():
                with dst.open('rb') as stream:
                    if hashlib.file_digest(stream,'sha256').hexdigest()!=row['sha256']:
                        raise ValueError(f'Existing file differs. It was left untouched. {dst.name}')
            if dst.with_name('.'+dst.name+'.part').exists():raise FileExistsError(f'Partial download exists for {dst.name}')
        from fetch import fetch
        fetch(rows,root,workers=5,file_limit=max_size(rows))
    if a.verify and not verify(rows,local,root,Path(__file__).resolve().parent.parent):
        sys.exit('Some files need attention. Use the exact version and filename listed in the kit.')
if __name__=='__main__':main()
