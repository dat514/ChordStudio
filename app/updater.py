"""Read-only release checker. No downloading, staging, installing or replacing files."""
import json, re, urllib.request, urllib.error
from pathlib import Path
from urllib.parse import quote
ROOT=Path(__file__).resolve().parent
REPO='dat514/ChordStudio'
RELEASES='https://github.com/'+REPO+'/releases'
API='https://api.github.com/repos/'+REPO+'/releases/latest'

def current():
    return json.loads((ROOT/'version.json').read_text(encoding='utf-8'))

def ver(text):
    m=re.fullmatch(r'[vV]?(0|[1-9]\d*)\.(0|[1-9]\d*)(?:\.(0|[1-9]\d*))?',str(text).strip())
    if not m: raise ValueError('Release tag must use vMAJOR.MINOR.PATCH, e.g. v2.1.0.')
    return tuple(int(x or 0) for x in m.groups())

def check():
    info=current(); old=info['version']; channel=info.get('channel','stable'); base={'current':old,'channel':channel,'latest':None,'available':False,'url':RELEASES,'notes':''}
    try:
        req=urllib.request.Request(API,headers={'User-Agent':'ChordStudio/'+old,'Accept':'application/vnd.github+json'})
        with urllib.request.urlopen(req,timeout=8) as r:
            raw=r.read(1024*1024+1)
        if len(raw)>1024*1024: raise ValueError('GitHub response is too large.')
        release=json.loads(raw)
        if not isinstance(release,dict):raise ValueError('Unexpected GitHub release response.')
        if release.get('draft') or release.get('prerelease'): raise ValueError('Not a stable published release.')
        tag=str(release['tag_name']).strip(); latest='.'.join(map(str,ver(tag)))
        return {**base,'state':'ok','latest':latest,'available':ver(tag)>ver(old) or (channel=='test' and ver(tag)==ver(old)),'relation':'newer' if ver(tag)>ver(old) else 'older' if ver(tag)<ver(old) else 'equal','url':RELEASES+'/tag/'+quote(tag,safe=''),'notes':str(release.get('body') or '')[:4000]}
    except urllib.error.HTTPError as e:
        if e.code==404:return {**base,'state':'unavailable','error':'Chua co Release cong khai hoac repo khong truy cap duoc.'}
        if e.code in (403,429):return {**base,'state':'error','error':'GitHub gioi han truy cap. Thu lai sau.'}
        return {**base,'state':'error','error':'GitHub HTTP '+str(e.code)}
    except (OSError,ValueError,TypeError,KeyError) as e:
        return {**base,'state':'error','error':str(e)[:300]}
