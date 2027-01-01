"""Offline HITL approval lab. No LLM, API, real message, or network access."""
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

REVIEWERS = {"reviewer-1"}  # simulated trusted server identity

class Harness:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS requests (
            id TEXT PRIMARY KEY, version INTEGER, body TEXT,
            status TEXT, expires INTEGER);
        CREATE TABLE IF NOT EXISTS outbox (
            request_id TEXT PRIMARY KEY, body TEXT);
        CREATE TABLE IF NOT EXISTS audit (
            id INTEGER PRIMARY KEY, request_id TEXT, event TEXT);
        """)

    def close(self):
        self.db.close()

    def audit(self, request_id, event):
        self.db.execute(
            "INSERT INTO audit(request_id,event) VALUES (?,?)",
            (request_id, event))

    def propose(self, request_id, body, now, ttl=60):
        if not body.strip() or len(body) > 160:
            raise ValueError("Invalid status text")
        with self.db:
            self.db.execute(
                "INSERT INTO requests VALUES (?,1,?,'PENDING',?)",
                (request_id, body, now + ttl))
            self.audit(request_id, "PROPOSED")

    def get(self, request_id):
        r = self.db.execute(
            "SELECT * FROM requests WHERE id=?", (request_id,)
        ).fetchone()
        if r is None:
            raise KeyError(request_id)
        return r

    def expire(self, request_id, r, now):
        if r["status"] in ("PENDING", "APPROVED") and now >= r["expires"]:
            self.db.execute("UPDATE requests SET status='EXPIRED' WHERE id=?",
                            (request_id,))
            self.audit(request_id, "EXPIRED")
            return True
        return False

    def decide(self, request_id, version, reviewer, decision, now, edited=None):
        if reviewer not in REVIEWERS:
            return "UNAUTHORIZED"
        with self.db:
            # Serialize decision writers; the reviewed request is version-bound.
            self.db.execute("BEGIN IMMEDIATE")
            r = self.get(request_id)
            if self.expire(request_id, r, now):
                return "EXPIRED"
            if r["status"] != "PENDING":
                return r["status"]
            if r["version"] != version:
                return "STALE_VERSION"
            if decision == "edit":
                if not isinstance(edited, str) or not edited.strip() or len(edited) > 160:
                    return "INVALID_EDIT"
                self.db.execute(
                    "UPDATE requests SET body=?,version=version+1 WHERE id=?",
                    (edited, request_id))
                self.audit(request_id, "EDITED_REVIEW_REQUIRED")
                return "PENDING"
            if decision not in ("approve", "reject"):
                return "INVALID_DECISION"
            status = {"approve": "APPROVED", "reject": "REJECTED"}[decision]
            self.db.execute("UPDATE requests SET status=? WHERE id=?",
                            (status, request_id))
            self.audit(request_id, status)
            return status

    def resume(self, request_id, now):
        with self.db:
            # Same DB transaction covers mock effect and completion.
            self.db.execute("BEGIN IMMEDIATE")
            r = self.get(request_id)
            if r["status"] == "EXECUTED":
                return "ALREADY_EXECUTED"
            if self.expire(request_id, r, now):
                return "EXPIRED"
            if r["status"] != "APPROVED":
                return "BLOCKED:" + r["status"]
            self.db.execute("INSERT INTO outbox VALUES (?,?)",
                            (request_id, r["body"]))
            self.db.execute(
                "UPDATE requests SET status='EXECUTED' WHERE id=?",
                (request_id,))
            self.audit(request_id, "EXECUTED")
            return "EXECUTED"

    def count(self, request_id):
        return self.db.execute(
            "SELECT COUNT(*) FROM outbox WHERE request_id=?",
            (request_id,)).fetchone()[0]

    def body(self, request_id):
        row = self.db.execute(
            "SELECT body FROM outbox WHERE request_id=?",
            (request_id,)).fetchone()
        return row[0] if row else None

    def trace(self, request_id):
        return [r[0] for r in self.db.execute(
            "SELECT event FROM audit WHERE request_id=? ORDER BY id",
            (request_id,))]


def main():
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "hitl.db"
        h = Harness(path)
        base = "Service restored"
        h.propose("A", base, 100)
        before = h.resume("A", 101)
        assert before == "BLOCKED:PENDING" and h.count("A") == 0
        print("PASS pause:          BLOCKED:PENDING | outbox=0")
        h.close()
        h = Harness(path)
        approval = h.decide("A", 1, "reviewer-1", "approve", 102)
        result = h.resume("A", 103)
        assert approval == "APPROVED" and result == "EXECUTED" and h.count("A") == 1
        print("PASS restart/resume: APPROVED -> EXECUTED | outbox=1")
        again = h.resume("A", 104)
        assert again == "ALREADY_EXECUTED" and h.count("A") == 1
        print("PASS duplicate:      ALREADY_EXECUTED | outbox=1")

        h.propose("B", base, 100)
        reject = h.decide("B", 1, "reviewer-1", "reject", 101)
        assert reject == "REJECTED" and h.resume("B", 102) == "BLOCKED:REJECTED" and h.count("B") == 0
        print("PASS reject:         REJECTED | outbox=0")

        h.propose("C", base, 100)
        edit = h.decide("C", 1, "reviewer-1", "edit", 101, "Recovery ongoing")
        stale = h.decide("C", 1, "reviewer-1", "approve", 102)
        assert edit == "PENDING" and stale == "STALE_VERSION"
        assert h.get("C")["version"] == 2 and h.count("C") == 0
        assert h.resume("C", 103) == "BLOCKED:PENDING"
        print("PASS edit:           v2 PENDING | v1 approval rejected")
        assert h.decide("C", 2, "reviewer-1", "approve", 104) == "APPROVED"
        assert h.resume("C", 105) == "EXECUTED" and h.body("C") == "Recovery ongoing"
        print("PASS edited approval: EXECUTED | body=Recovery ongoing")

        h.propose("D", base, 100, ttl=2)
        timed = h.decide("D", 1, "reviewer-1", "approve", 103)
        assert timed == "EXPIRED" and h.count("D") == 0
        print("PASS timeout:        EXPIRED | outbox=0")

        h.propose("E", base, 100)
        unauthorized = h.decide("E", 1, "agent-1", "approve", 101)
        assert unauthorized == "UNAUTHORIZED" and h.resume("E", 102) == "BLOCKED:PENDING"
        print("PASS untrusted:      UNAUTHORIZED | outbox=0")

        h.propose("F", base, 100, ttl=2)
        assert h.decide("F", 1, "reviewer-1", "approve", 101) == "APPROVED"
        assert h.resume("F", 102) == "EXPIRED" and h.count("F") == 0
        print("PASS late resume:    EXPIRED | outbox=0")
        print("Audit A:", " -> ".join(h.trace("A")))
        print("9 checks passed. No real external actions.")
        h.close()

if __name__ == "__main__":
    main()

