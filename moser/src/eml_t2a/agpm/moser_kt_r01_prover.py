"""Untrusted KT-R01 receipt producer, logically distinct from independent Checker."""
from . import moser_kt_r01_core as core


def produce(case_spec: dict) -> dict:
    return core.produce(case_spec)
