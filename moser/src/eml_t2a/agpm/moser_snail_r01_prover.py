"""Untrusted SNAIL-R01 receipt producer, logically distinct from independent Checker."""
from . import moser_snail_r01_core as core


def produce() -> dict:
    return core.produce()
