# maths_brain/novelty.py
import hashlib, json, os, sqlite3
from typing import Dict

DB_PATH = os.path.join(os.path.dirname(__file__), "novelty.sqlite3")

def _init():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS seen (
          hash TEXT PRIMARY KEY,
          topic TEXT,
          board TEXT,
          season TEXT,     -- free-form scope key, we'll pass "G{grade}"
          created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
_init()

def make_hash(topic: str, template_id: str, params: Dict, grade: int) -> str:
    # include grade to force distinct sets per difficulty, even if params overlap
    payload = json.dumps({"t":topic, "tid":template_id, "p":params, "g":int(grade)}, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

def is_seen(h: str, board: str, season: str) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("SELECT 1 FROM seen WHERE hash=? AND board=? AND season=?", (h, board, season))
        return cur.fetchone() is not None

def mark_seen(h: str, topic: str, board: str, season: str):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("INSERT OR IGNORE INTO seen (hash, topic, board, season) VALUES (?,?,?,?)",
                     (h, topic, board, season))
