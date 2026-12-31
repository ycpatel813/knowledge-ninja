"""Custom local-only OpenJarvis tool (original Knowledge Ninja example)."""
from pathlib import Path
import json, re, sqlite3
from openjarvis.core.registry import ToolRegistry
from openjarvis.core.types import ToolResult
from openjarvis.tools._stubs import BaseTool, ToolSpec

@ToolRegistry.register("notepad")
class NotepadTool(BaseTool):
    tool_id = "notepad"

    def __init__(self, db_path: Path):
        # The host chooses the database path. Model arguments cannot choose a file.
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS notes(title TEXT PRIMARY KEY, body TEXT NOT NULL)")

    @property
    def spec(self):
        return ToolSpec(
            name="notepad",
            description="Save a NEW note, read a note by title, or search note contents. Use operation save/read/search. Only synthetic notes, no external data.",
            parameters={
                "type": "object",
                "properties": {
                    "operation": {"type":"string","enum":["save","read","search"]},
                    "title": {"type":"string","description":"Short note title for save/read"},
                    "body": {"type":"string","description":"Text to save, required for save"},
                    "query":{"type":"string","description":"Text to find, required for search"},
                },
                "required":["operation"],
                "additionalProperties": False
            },
            category="storage"
        )

    def execute(self, **params):
        def result(data, success=True):
            return ToolResult(tool_name=self.tool_id, content=json.dumps(data, ensure_ascii=False), success=success)
        if set(params)-{"operation","title","body","query"}:
            return result({"error":"unknown parameter"}, False)
        op = params.get("operation")
        title = params.get("title","")
        body = params.get("body","")
        query = params.get("query","")
        if op not in ("save","read","search"):
            return result({"error":"unsupported operation"},False)
        if op in ("save","read") and (not isinstance(title,str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9 _-]{0,47}",title)):
            return result({"error":"invalid title"}, False)
        if op=="save" and (not isinstance(body,str) or not 1<=len(body)<=500):
            return result({"error":"invalid note body"},False)
        if op=="search" and (not isinstance(query,str) or not 1<=len(query)<=80):
            return result({"error":"invalid search query"},False)
        with sqlite3.connect(self.db_path, timeout=5) as db:
            if op=="save":
                try:
                    db.execute("INSERT INTO notes(title,body) VALUES (?,?)",(title,body))
                except sqlite3.IntegrityError:
                    return result({"error":"note already exists; not overwritten"}, False)
                return result({"saved":title,"body":body})
            if op=="read":
                row=db.execute("SELECT title,body FROM notes WHERE title=?",(title,)).fetchone()
                return result({"title":row[0],"body":row[1]} if row else {"error":"note not found"},bool(row))
            rows=db.execute("SELECT title,body FROM notes WHERE instr(lower(title),lower(?))>0 OR instr(lower(body),lower(?))>0 ORDER BY title LIMIT 10",(query,query)).fetchall()
            return result({"matches":[{"title":r[0],"body":r[1]} for r in rows]})
