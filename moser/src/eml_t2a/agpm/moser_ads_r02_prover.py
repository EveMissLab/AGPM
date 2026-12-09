"""Untrusted ADS-R02 receipt producer, logically distinct from independent Checker."""
from . import moser_ads_r02_core as core


def produce(case_spec: dict) -> dict:
    return core.produce(case_spec)
