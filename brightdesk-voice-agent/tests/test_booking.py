import tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from booking_service import Store
class BookingTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.s=Store(Path(self.temp.name)/"test.db")
        self.slot=self.s.valid_slots()[0]
        self.payload={"action":"book","slot":self.slot,"alias":"Demo Guest","idempotency_key":"demo-23232323232323","confirmed":True}
    def tearDown(self):self.temp.cleanup()
    def test_availability(self):
        code,r=self.s.dispatch({"action":"availability","date":self.s.days()[0]})
        self.assertEqual(code,200);self.assertIn(self.slot,r["slots"])
    def test_no_confirmation(self):
        status,r=self.s.dispatch(dict(self.payload,confirmed=False))
        self.assertEqual(r["code"],"CONFIRMATION_REQUIRED")
        with self.s.connect() as c:self.assertEqual(c.execute("SELECT count(*) FROM bookings").fetchone()[0],0)
    def test_idempotency_and_collision(self):
        _,a=self.s.dispatch(self.payload);_,b=self.s.dispatch(self.payload)
        self.assertTrue(a["ok"]);self.assertEqual(a["booking_id"],b["booking_id"]);self.assertTrue(b["replayed"])
        _,c=self.s.dispatch(dict(self.payload,idempotency_key="different-key-1234"))
        self.assertEqual(c["code"],"SLOT_TAKEN")
        _,d=self.s.dispatch(dict(self.payload,slot=self.s.valid_slots()[1]))
        self.assertEqual(d["code"],"IDEMPOTENCY_CONFLICT")
        with self.s.connect() as db: self.assertEqual(db.execute("SELECT count(*) FROM bookings").fetchone()[0],1)
    def test_transient_retry(self):
        self.s.fault="once";self.assertEqual(self.s.dispatch(self.payload)[0],503)
        self.assertTrue(self.s.dispatch(self.payload)[1]["ok"])
    def test_persistent_fault(self):
        self.s.fault="always"
        for _ in range(3):self.assertEqual(self.s.dispatch(self.payload)[0],503)
        with self.s.connect() as c:self.assertEqual(c.execute("SELECT count(*) FROM bookings").fetchone()[0],0)
if __name__=="__main__":unittest.main(verbosity=2)
