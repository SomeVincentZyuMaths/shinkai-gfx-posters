from pathlib import Path
import os,sys,json,subprocess,hashlib
from PIL import Image
def hash_of(p):
    with p.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
def check(x):
    path=Path(os.environ['GFX_SCRIPTS']).resolve()
    y=x.with_suffix('.png')
    def test(args):
        return json.loads(subprocess.check_output(args,encoding='utf8'))
    with Image.open(y) as preview:
        assert preview.size==(1800,1800) and preview.convert('RGBA').getchannel('A').getextrema()==(255,255)
    metadata=test([sys.executable,path/'psd_info.py','--summary',x])[0]
    assert metadata['width']==metadata['height']==1800 and not metadata['warnings']
    assert metadata['groups']==6 and metadata['types']['smart']>=2 and metadata['types']['mask_record']>=1
    compare=test([sys.executable,path/'proof.py',x,'--preview',y])
    assert compare['preview']['match']
    proof=test(['node',path/'verify.cjs',x,'1'])
    assert proof['max']==0 and proof['pixels']==1800*1800 and proof['nonIdenticalChannels']==0
    print(x.stem,'layers',metadata['layers'],'masks',metadata['types']['mask_record'],'smart',metadata['types']['smart'],'RGB differences',proof['nonIdenticalChannels'],flush=True)
    report={'metadata':metadata,'preview':compare,'allPixels':proof,'sha256':{p.name:hash_of(p) for p in [x,y]}}
    (x.parent/(x.stem+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(check,sorted(Path(sys.argv[1]).glob('*.psd'))))
