"""Read-only M20 original byte pin/ancestor check, never reads changed history from ZIP."""
from __future__ import annotations
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--repo-root',default='');args=ap.parse_args()
    d=json.loads((ROOT/'references/M20_UPSTREAM_PIN.json').read_text(encoding='utf-8'))
    if d['parent_commit']!='0114f9eb0c19f9a332abdef1fe053c4a4c042740' or d['repo']!='kakon77777-commits/AGPM' or len(d['files'])<30:
        raise SystemExit('M21_PARENT_PIN_CHANGED')
    code=ROOT/'src/agpm_m20'; originals={x['original_path']:x for x in d['files']}
    for path in sorted(code.glob('*.py'),key=lambda p:p.name):
        k='M20_DELTA_ONLY/src/agpm_m20/'+path.name
        if k not in originals:raise SystemExit('M21_M20_VENDOR_UNPINNED')
        row=originals[k];raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=row['sha256'] or len(raw)!=row['bytes']:raise SystemExit('M21_M20_VENDOR_DIFFERS: '+path.name)
    for path in sorted((ROOT/'fixtures/m20_baseline').glob('*.json'),key=lambda p:p.name):
        k='M20_DELTA_ONLY/fixtures/'+path.name
        if k not in originals or hashlib.sha256(path.read_bytes()).hexdigest()!=originals[k]['sha256'] or len(path.read_bytes())!=originals[k]['bytes']:
            raise SystemExit('M21_M20_FIXTURE_CHANGED: '+path.name)
    if args.repo_root:
        repo=Path(args.repo_root).resolve()
        if not repo.is_dir():raise SystemExit('M21_REPO_ROOT_MISSING')
        test=subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',d['parent_commit'],'HEAD'],capture_output=True)
        if test.returncode!=0:raise SystemExit('M21_NOT_DESCENDANT_OF_M20')
        base=repo/d['parent_subdir'];
        for row in d['files']:
            raw=(base/row['original_path']).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=row['sha256'] or len(raw)!=row['bytes']:
                raise SystemExit('M21_M20_PARENT_SOURCE_CHANGED: '+row['original_path'])
        x=subprocess.check_output(['git','-C',str(repo),'rev-parse','--short=12','HEAD'],text=True).strip()
        print(f'M21_PARENT: PASS | M20_ANCESTRY=PASS | ORIGINAL_FILES={len(d["files"])} | vendor_source=BYTE_IDENTICAL | repo_head={x}')
    else:
        print(f'M21_PARENT: PRELOCAL_PASS | pinned_m20_source_files={len(d["files"])} | vendor_source=BYTE_IDENTICAL | Windows_ancestry=NOT_CHECKED')
