"""Untrusted W20 receipt producer, logically distinct from independent Checker."""
from . import moser_w20_core as core

def produce(source,full_w19,w16):
    return core.produce(source,full_w19,w16)
