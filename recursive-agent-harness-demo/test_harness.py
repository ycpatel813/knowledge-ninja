import tempfile, unittest
from pathlib import Path
from harness import Supervisor

class Lifecycle(unittest.TestCase):
    def test_video_retry_and_cleanup(self):
        with tempfile.TemporaryDirectory() as d:
            s=Supervisor(Path(d))
            result=s.make("video","Agent Harness",True)
            self.assertTrue(result["quality"]["passed"])
            self.assertEqual(s.total,7)
            self.assertFalse(s.active)
            self.assertTrue(any(e["event"]=="RETRY" for e in s.events))
            self.assertEqual(sum(e["event"]=="CREATED" for e in s.events),sum(e["event"]=="DESTROYED" for e in s.events))
            self.assertEqual(max(e.get("depth",0) for e in s.events),3)
    def test_image_only(self):
        with tempfile.TemporaryDirectory() as d:
            s=Supervisor(Path(d))
            r=s.make("image","Agent Harness")
            self.assertTrue(Path(r["path"]).exists())
            self.assertFalse(any(e.get("agent","").startswith("video_renderer") for e in s.events))
            self.assertFalse(s.active)
    def test_depth_limit(self):
        with tempfile.TemporaryDirectory() as d:
            s=Supervisor(Path(d),max_depth=2)
            with self.assertRaises(RuntimeError):
                s.make("video","Agent Harness")
            self.assertFalse(s.active)
            self.assertTrue(any(e["event"]=="BLOCKED" for e in s.events))
    def test_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            s=Supervisor(Path(d),timeout=.3)
            with self.assertRaises(TimeoutError):
                s.run("slow",{})
            self.assertFalse(s.active)
            self.assertTrue(any(e["event"]=="TERMINATE" for e in s.events))

class PlanValidation(unittest.TestCase):
    def test_allowlisted_video(self):
        from planner import validate
        self.assertEqual(validate('{"deliverable":"video"}')["steps"],["facts","image","video","quality_report"])
    def test_reject_arbitrary_command(self):
        from planner import validate
        with self.assertRaises(ValueError):
            validate('{"deliverable":"video","shell":"arbitrary"}')

if __name__ == "__main__":
    unittest.main()
