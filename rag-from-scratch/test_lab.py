"""Smoke test the included fixture; run index first (first run downloads MiniLM)."""
import unittest
import rag

class LabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.arr = rag.load_index()
        cls.model = rag.embedder()
    def test_matrix(self):
        self.assertEqual(self.arr.shape, (11,384))
        self.assertEqual(len({r["id"] for r in self.rows}),11)
    def test_overlap(self):
        self.assertEqual(list(rag.split_words("one two three four five",3,1)),
                         ["one two three","three four five"])
    def test_refund_paraphrase(self):
        q, key = rag.EVAL[1]
        hits = rag.retrieve(q,self.model,self.rows,self.arr,mode="dense",top=2)
        self.assertEqual(hits[0][0]["id"],key)
        msgs=rag.make_messages(q,hits)
        self.assertIn("5 to 7 business days",msgs[1]["content"])
        self.assertIn("[returns#2]",msgs[1]["content"])
    def test_exact_code(self):
        hits = rag.retrieve("What does WR-417 mean?",self.model,self.rows,self.arr,mode="keyword")
        self.assertEqual(hits[0][0]["id"],"warranty#2")
    def test_scope(self):
        hits=rag.retrieve(rag.EVAL[1][0],self.model,self.rows,self.arr,scope="shipping.md")
        self.assertTrue(hits)
        self.assertTrue(all(r["file"]=="shipping.md" for r,_ in hits))
    def test_citations(self):
        hits=rag.retrieve(rag.EVAL[1][0],self.model,self.rows,self.arr,mode="dense")
        self.assertEqual(rag.check_citations("Mistake [unknown#2]",hits),"unknown source ID")
        self.assertEqual(rag.check_citations("A claim with no citation",hits),"no source ID returned")

if __name__=="__main__":
    unittest.main()
