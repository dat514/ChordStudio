"""After overlaying 2.5.2, move superseded tracked source out of the checkout.
Default is dry-run. Never touch runtime/model/data folders, Git metadata, or launcher.
"""
from pathlib import Path
from datetime import datetime
import argparse, shutil

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--apply',action='store_true');args=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    if not (root/'app/server.py').is_file():raise SystemExit('Apply the v2.5.2 overlay first.')
    backup=root.parent/(root.name+'-legacy-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    names=[x.name for x in (root/'app').glob('*.py')]+['web']+[x.name for x in (root/'guides').glob('*.md')]
    for name in sorted(set(names)):
        src=root/name
        if not src.exists():continue
        if src.is_symlink():print('SKIP symlink:',src);continue
        dst=backup/name
        print(('MOVE' if args.apply else 'WOULD MOVE'),src,'->',dst)
        if args.apply:
            backup.mkdir(parents=True,exist_ok=True);shutil.move(str(src),str(dst))
    print('Done. Original root compatibility files, launcher, CI, Git metadata and data are preserved.' if args.apply else 'Dry run only; use --apply after reviewing.')
if __name__=='__main__':main()
