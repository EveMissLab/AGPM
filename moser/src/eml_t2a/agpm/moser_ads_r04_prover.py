"""Untrusted ADS-R04 receipt producer, logically distinct from independent Checker."""
from . import moser_ads_r04_core as core


def produce(case_spec: dict) -> dict:
    return core.produce(case_spec)
