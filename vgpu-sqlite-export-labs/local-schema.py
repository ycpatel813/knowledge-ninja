import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

# Keep the synthetic fixture separate from any real exported SQLite databases.
with TemporaryDirectory(prefix='kn-sqlite-demo-') as directory:
    p = Path(directory) / 'support-demo.sqlite'
    with sqlite3.connect(p) as db:
        db.execute('CREATE TABLE messages (id INTEGER PRIMARY KEY, body TEXT NOT NULL)')
        db.execute("INSERT INTO messages VALUES (1, 'Synthetic helpdesk ticket')")
    with sqlite3.connect(p.resolve().as_uri() + '?mode=ro', uri=True) as db:
        cols = [row[1] for row in db.execute('PRAGMA table_info(messages)')]
        print('Columns:', ', '.join(cols))
        print('priority column:', 'PRESENT' if 'priority' in cols else 'MISSING')
        try: db.execute('SELECT priority FROM messages')
        except sqlite3.OperationalError as e: print('Query:', e)
        try: db.execute('ALTER TABLE messages ADD COLUMN priority INTEGER')
        except sqlite3.OperationalError as e: print('Mutation:', e)
