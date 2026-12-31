import json,sqlite3,tempfile,unittest
from pathlib import Path
from openjarvis.core.types import ToolCall
from openjarvis.tools._stubs import ToolExecutor
from notepad_tool import NotepadTool

class NoteTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"notes.db"
        self.executor=ToolExecutor([NotepadTool(self.path)])
    def tearDown(self):
        self.tmp.cleanup()
    def invoke(self, **params):
        return self.executor.execute(ToolCall(id="test",name="notepad",arguments=json.dumps(params)))
    def test_persistence(self):
        self.assertTrue(self.invoke(operation="save",title="release",body="Deploy Friday at 4 PM.").success)
        fresh=ToolExecutor([NotepadTool(self.path)])
        result=fresh.execute(ToolCall(id="read",name="notepad",arguments='{"operation":"read","title":"release"}'))
        self.assertEqual(json.loads(result.content)["body"],"Deploy Friday at 4 PM.")
    def test_search(self):
        self.invoke(operation="save",title="release",body="Deploy Friday at 4 PM.")
        self.assertEqual(len(json.loads(self.invoke(operation="search",query="Friday").content)["matches"]),1)
        self.assertEqual(json.loads(self.invoke(operation="search",query="Monday").content)["matches"],[])
    def test_duplicate_not_overwritten(self):
        self.invoke(operation="save",title="release",body="Original")
        self.assertFalse(self.invoke(operation="save",title="release",body="Modified").success)
        self.assertEqual(json.loads(self.invoke(operation="read",title="release").content)["body"],"Original")
    def test_invalid_id_and_operation(self):
        self.assertFalse(self.invoke(operation="save",title="../private",body="note").success)
        self.assertFalse(self.invoke(operation="delete",title="release").success)
        self.assertFalse(self.invoke(operation="save",title="x",body="x",path="/tmp/other").success)
    def test_sql_injection_stored_as_text(self):
        self.invoke(operation="save",title="release",body="SELECT * FROM notes;")
        self.assertEqual(json.loads(self.invoke(operation="read",title="release").content)["body"],"SELECT * FROM notes;")
        self.assertTrue(self.invoke(operation="search",query="' OR 1=1 --").success)

if __name__=="__main__":
    unittest.main(verbosity=2)
