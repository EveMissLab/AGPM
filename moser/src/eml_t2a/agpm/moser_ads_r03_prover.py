"""Untrusted ADS-R03 receipt producer, logically distinct from independent Checker."""
from . import moser_ads_r03_core as core


def produce(case_spec: dict) -> dict:
    return core.produce(case_spec)
