"""Fail-closed original-W15-parent validation in its installed AGPM worktree.

This gate is intentionally separate from the W16 standalone certificate.
"""
from __future__ import annotations
from pathlib import Path
import json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT/'scripts'))
from verify_agpm_moser_w15 import run as replay_parent
from eml_t2a.agpm.moser_w16_checker import digest

W15_SHA='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
W15_COMMIT='9e64fad1888f9cbed5219621ba77566cb9970314'


def parent_gate():
    p=ROOT/'evidence/AGPM_MOSER_W15_REFERENCE_REPLAY.json'
    if not p.is_file():raise RuntimeError('original W15 receipt missing')
    record=json.loads(p.read_text('utf-8'))
    if (digest(record)!=W15_SHA or record.get('schema')!='agpm-moser-w15-reference-replay-v1' or
        record.get('remaining_paths')!=677 or
        record.get('pairwise_excluded')!=364 or
        record.get('joint_additional_excluded')!=48):
        raise RuntimeError('original W15 parent receipt SHA/scope changed')
    # Independently reruns W14 original parent and W15 both whole receipt profiles.
    validated=replay_parent(str(p))
    if digest(validated)!=W15_SHA:
        raise RuntimeError('W15 proof changed during verification')
    main=validated['profiles'][0]['certificate']
    if (main.get('outcome')!='CERTIFIED_W15_JOINT_NECESSITY_AND_SE2_FINITE_NET'
        or main.get('examined_retained_paths')!=677
        or main.get('all_retained_paths_certified') is not True):
        raise RuntimeError('W15 complete parent claim mismatch')
    cmd=['git','-C',str(ROOT),'merge-base','--is-ancestor',W15_COMMIT,'HEAD']
    git=subprocess.run(cmd,capture_output=True,text=True,check=False)
    if git.returncode!=0:
        raise RuntimeError('original W15 Git commit is not an ancestor of this W16 worktree')
    print('PARENT: PASS | pinned W15 SHA, W14/W15 independent replay and Git ancestor')
    return validated

if __name__=='__main__':
    parent_gate()
