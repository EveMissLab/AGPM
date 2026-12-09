"""These are NOT skipped on the target Windows machine; upstream AGPM is required."""
import copy
import json
from pathlib import Path
import unittest
from eml_t2a.agpm.moser_w0_core import digest
try:
    from eml_t2a.agpm.moser_w0_prover import issue
    from eml_t2a.agpm.moser_w0_checker import verify
    M1_IMPORT_ERROR=None
except ImportError as exc:
    M1_IMPORT_ERROR=str(exc)

SAMPLE=Path(__file__).resolve().parents[1]/"examples/agpm_moser_w0_sample.json"

@unittest.skipIf(M1_IMPORT_ERROR is not None,"upstream AGPM-M1 is not mounted: "+str(M1_IMPORT_ERROR))
class TestMoserW0AGPMIntegration(unittest.TestCase):
    def setUp(self):
        self.source=json.loads(SAMPLE.read_text(encoding="utf-8"))
        self.receipt=issue(self.source)

    def test_all_five_cases_certified_by_agpm_m1(self):
        self.assertTrue(verify(self.receipt).accepted)
        self.assertEqual(self.receipt["polygon_area_exact"],"1")
        self.assertEqual(self.receipt["case_count"],5)

    def mutate(self,callback):
        x=copy.deepcopy(self.receipt)
        callback(x)
        self.assertFalse(verify(x).accepted)

    def test_forge_global_claim_rejected(self):
        self.mutate(lambda x:x.__setitem__("global_moser_proved",True))

    def test_forge_leanscope_rejected(self):
        self.mutate(lambda x:x.__setitem__("lean_machine_checked",True))

    def test_forge_area_rejected(self):
        self.mutate(lambda x:x.__setitem__("polygon_area_exact","1/2"))

    def test_forge_source_hash_rejected(self):
        self.mutate(lambda x:x.__setitem__("source_sha256","0"*64))

    def test_forge_vertex_rejected(self):
        self.mutate(lambda x:x["cases"][0]["transformed_vertices"][0].__setitem__(0,"1/5"))

    def test_forge_m1_witness_rejected(self):
        self.mutate(lambda x:x["cases"][0]["m1_vertex_receipts"][0]["witness"].__setitem__(0,"1/2"))

    def test_forge_predicate_rejected(self):
        self.mutate(lambda x:x["cases"][0]["m1_vertex_receipts"][0].__setitem__("formula",{"tag":"band","axis":0,"lower":"0","upper":"1"}))

    def test_move_source_outside_even_if_hash_recomputed_rejected(self):
        def tamper(x):
            x["source"]["cases"][0]["motion"]["tx"]="1/10"
            x["source_sha256"]=digest(x["source"])
        self.mutate(tamper)

    def test_forge_length_even_if_hash_recomputed_rejected(self):
        def tamper(x):
            x["source"]["cases"][0]["lengths"]=["100"]
            x["source_sha256"]=digest(x["source"])
        self.mutate(tamper)

if __name__=="__main__":unittest.main()
