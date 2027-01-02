import unittest
from speculative import target_only, speculative

class TestGreedySpeculative(unittest.TestCase):
    def test_exact_match_many_cases(self):
        for start in [0,2,17,63]:
            for n in [0,1,3,4,5,32,65]:
                for k in [1,2,4,8]:
                    for quality in ['perfect','mixed','poor']:
                        r=speculative([start],n,k,quality)
                        self.assertEqual(r.output,target_only([start],n).output)
                        self.assertEqual(r.accepted+r.corrections+r.bonus,n)
    def test_perfect_accepts_and_emits_bonus(self):
        r=speculative([0],32,4,'perfect')
        self.assertLess(r.calls,32)
        self.assertEqual(r.accepted,r.proposed)
        self.assertGreater(r.bonus,0)
    def test_poor_rejects_every_round(self):
        r=speculative([0],32,4,'poor')
        self.assertEqual(r.calls,32)
        self.assertEqual(r.accepted,0)
        self.assertEqual(r.corrections,32)

if __name__=='__main__': unittest.main()
