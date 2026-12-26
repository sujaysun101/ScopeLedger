
import unittest,sys; sys.path.insert(0,"tools")
from period_compare import compare, direction
class T(unittest.TestCase):
 def test_compare(self):
  c=compare(110.0,100.0); self.assertEqual(c["delta"],10.0); self.assertEqual(c["pct_change"],10.0); self.assertEqual(direction(c),"up")
 def test_zero_prior(self): self.assertIsNone(compare(5.0,0.0)["pct_change"])
if __name__=="__main__": unittest.main()
