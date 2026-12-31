#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
binary="$1"
model="$2"
mkdir -p state data
printf '[analytics]\nenabled = false\nchoice_recorded = true\n' > state/config.toml
export OPENJARVIS_HOME="$root/state" OPENJARVIS_ANALYTICS=0 PYTHONUNBUFFERED=1
db="$root/data/notepad-$(date +%s)-$$.sqlite"
"$binary" --model "$model" --alias qwen2.5-0.5b --host 127.0.0.1 --port 18993 --ctx-size 4096 --threads 3 --jinja > data/local-model.log 2>&1 &
server=$!
trap 'kill "$server" 2>/dev/null || true' EXIT
for i in $(seq 1 60); do
  if curl --noproxy '*' -fsS http://127.0.0.1:18993/health >/dev/null 2>&1; then break; fi
  sleep 1
done
python="$root/upstream/.venv/bin/python"
"$python" demo.py --db "$db" 'Save a note titled release with body Deploy Friday at 4 PM.'
"$python" demo.py --db "$db" 'Read the note titled release.'
"$python" demo.py --db "$db" 'Search my notes for Friday.'
"$python" - "$db" <<'PY'
import sqlite3,sys
with sqlite3.connect(sys.argv[1]) as db:
    print("Persisted rows:",db.execute("SELECT title,body FROM notes ORDER BY title").fetchall())
PY
"$python" -m unittest -v test_notepad.py
