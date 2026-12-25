"""Read-only inventory of managed data. No disk-wide scan or arbitrary deletion."""
from pathlib import Path
import os, re, shutil, time
import engine_storage as es

# Planning ranges (decimal MB), including isolated CPU dependencies; not measured
# download sizes. GPU variants and pre-existing caches can differ substantially.
ESTIMATES = {
    'btc': {'downloadMB':[200,900], 'installedMB':[800,2500]},
    'chordnet': {'downloadMB':[300,1000], 'installedMB':[1000,3000]},
    'lv-chordia': {'downloadMB':[400,1500], 'installedMB':[1200,4000]},
    'beat-this': {'downloadMB':[300,1000], 'installedMB':[1000,3000]},
    'basic-pitch': {'downloadMB':[140,300], 'installedMB':[450,1100]},
    'crepe': {'downloadMB':[300,1000], 'installedMB':[1000,3000]},
    'vamp': {'downloadMB':[20,150], 'installedMB':[50,400]},
}
GROUPS = ('models','tools','music','runtime','app','profiles','logs','other')


def inventory(home, data, root, launcher=None):
    home, data, root = map(Path, (home,data,root))
    totals = dict.fromkeys(GROUPS,0); complete = True; seen=set()
    def scan(path, exclude=()):
        """Logical bytes, skip links/junctions and previously counted paths."""
        nonlocal complete
        count=0; files=0; ok=True
        pending=[Path(path)]; skip={os.path.normcase(str(x.absolute())) for x in exclude}
        while pending:
            p=pending.pop(); key=os.path.normcase(str(p.absolute()))
            if key in seen or key in skip:continue
            try:
                if es.linked(p):ok=False;continue
                if not p.exists():continue
                seen.add(key)
                if p.is_dir():
                    with os.scandir(p) as it:pending.extend(Path(x.path) for x in it)
                elif p.is_file():count+=p.stat().st_size;files+=1
            except OSError:ok=False
        complete=complete and ok
        return {'bytes':count,'files':files,'complete':ok,'present':files>0}
    models=[]
    def add_model(key, paths, group):
        nonlocal complete
        stats=[scan(p) for p in paths]; n=sum(s['bytes'] for s in stats); f=sum(s['files'] for s in stats)
        totals[group]+=n
        models.append({'id':key,'bytes':n,'files':f,'complete':all(s['complete'] for s in stats),'present':f>0,'paths':[str(p) for p in paths], 'deletionAllowed':es.deletion_allowed(root) and all(s['complete'] for s in stats), 'estimate':ESTIMATES.get(key)})
    for key in ('btc','chordnet','lv-chordia','beat-this','basic-pitch','crepe'):
        add_model(key,[es.engine_dir(root,key)],'models')
    add_model('vamp',[es.engine_dir(root,k) for k in ('qm-vamp','sonic-annotator','vamp-pack')],'tools')
    add_model('retired-ultra',[root/'ultra'],'models')
    # Count extra content in the default managed engine directory; do not traverse
    # unrelated files in a user-selected external directory.
    totals['other']+=scan(home/'engines')['bytes']
    totals['runtime']+=scan(home/'runtime')['bytes']
    totals['app']+=scan(home/'apps')['bytes']
    if launcher:totals['app']+=scan(Path(launcher))['bytes']
    totals['logs']+=scan(data/'logs')['bytes']
    for name in ('desktop-profile','webview-profile'):
        totals['profiles']+=scan(data/name)['bytes']
    totals['music']+=scan(data/'library')['bytes']
    if data.is_dir() and not es.linked(data):
        try:
            for p in data.iterdir():
                if re.fullmatch('[a-f0-9]{32}',p.name):totals['music']+=scan(p)['bytes']
        except OSError:complete=False
    totals['other']+=scan(data)['bytes']
    drives=[]; seen_drives=set()
    for p in (home,data,root):
        try:
            q=p
            while not q.exists() and q!=q.parent:q=q.parent
            disk=shutil.disk_usage(q); device=os.stat(q).st_dev; key=(str(q.anchor).lower(),device)
            if key not in seen_drives:
                seen_drives.add(key); drives.append({'path':str(q.anchor or q),'total':disk.total,'free':disk.free})
        except OSError:pass
    return {'totalBytes':sum(totals.values()),'groups':totals,'models':models,'complete':complete,'home':str(home),'engineRoot':str(root),'drives':drives,'checkedAt':time.time()}
