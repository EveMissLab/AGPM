"""Independently verify JSON-replay certificates from disk (no network)."""
import json
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"src"))
from eml_t2a.agpm.m1_checker import verify_certificate

def main(path):
    record=json.loads(Path(path).read_text(encoding="utf-8"))
    if record.get("project")!="EveMissLab Theory-to-Algorithm / AGPM-M1":
        raise SystemExit("unrecognized evidence schema")
    if len(record.get("cases",{}))!=record.get("count"):
        raise SystemExit("evidence case count mismatch")
    for name,item in sorted(record["cases"].items()):
        cert=item["certificate"]
        result=verify_certificate(cert)
        # Also detect a forged report stored next to a changed certificate.
        if not result.accepted or result.verdict!=item["check"]["verdict"]:
            raise SystemExit(f"FAILED {name}: {result}")
        print(f"{name}: {result.verdict}")
    print(f"ACCEPTED {record['count']} case records; proof status is bounded only")

if __name__=="__main__":main(sys.argv[1] if len(sys.argv)>1 else root/"evidence/AGPM_M1_REFERENCE_REPLAY.json")
