"""Untrusted M26 graph version builder and differential edit helpers.

Uses the M26 builder to preserve all formal sequent rule applications.
Independent verification never relies on this implementation.
"""
from __future__ import annotations
from agpm_m26.producer import Builder
from agpm_m26 import independent_checker as m26
from copy import deepcopy

def rebuild(prior,replace_native=None,append_alias=0,append_side_native=None,
            change_root=None,extra_assume=None,drop_ids=None):
    """Create a valid new M26 receipt from prior, with explicit local edits.

    This is a test/fixture authoring interface, not a proof checker. The root is
    preserved by default. Edits to M25-native contents cascade via Builder.
    """
    replace_native=replace_native or {}
    drop_ids=set(drop_ids or ())
    name=prior['graph_id'];b=Builder(name)
    for row in prior['nodes']:
        nid=row['id'];kind=row['rule'];deps=row['deps'];params=row['params']
        if nid in drop_ids:continue
        if kind=='M25_NATIVE':b.native(nid,replace_native.get(nid,row['payload']))
        elif kind=='ASSUME_LITERAL':b.assume(nid,row['payload'])
        elif kind=='ALIAS':b.alias(nid,deps[0])
        elif kind=='AND_INTRO':b.conj(nid,deps)
        elif kind=='AND_ELIM':b.select(nid,deps[0],params['index'])
        elif kind=='IMPLIES_INTRO':b.implies(nid,deps[0],params['assumption_id'])
        elif kind=='MODUS_PONENS':b.mp(nid,*deps)
        elif kind=='CONCORDANCE':b.concord(nid,*deps)
        else:raise ValueError('UNSUPPORTED_M26_VERSION_EDIT:'+kind)
    root=prior['root'] if change_root is None else change_root
    if append_side_native is not None:
        b.native('M27SIDE',append_side_native)
    if extra_assume is not None:
        b.assume('M27H',extra_assume)
    for i in range(append_alias):
        ident='M27ALIAS'+str(i)
        b.alias(ident,root)
        root=ident
    return b.finish(root)


def native_replace_candidate(prior,new_native):
    for row in prior['nodes']:
        if row['rule']=='M25_NATIVE':return rebuild(prior,replace_native={row['id']:new_native})
    raise ValueError('NO_NATIVE_LEAF')
