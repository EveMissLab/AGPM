"""Untrusted FBE-R04 receipt producer, logically distinct from independent Checker."""
from . import moser_fbe_r04_core as core


def produce(delta_str: str = '1/16', rho_str: str = '1/8', samples_per_segment: int = 4) -> dict:
    return core.produce(delta_str=delta_str, rho_str=rho_str, samples_per_segment=samples_per_segment)
