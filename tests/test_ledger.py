import unittest,sys; sys.path.insert(0,"tools")
from ledger import validate,total_tco2e
GOOD={"scope":2,"category":"electricity","activity":1000,"unit":"kWh","factor":0.4,"factor_source":"EPA eGRID 2024","owner":"ops","period":"2026-Q1"}
class T(unittest.TestCase):
 def test_good_row(self): self.assertEqual(validate([GOOD]),[])
 def test_missing_source_flagged(self):
  bad=dict(GOOD,factor_source=""); self.assertTrue(any("factor_source" in e for e in validate([bad])))
 def test_total(self): self.assertEqual(total_tco2e([GOOD]),0.4)
if __name__=="__main__": unittest.main()
