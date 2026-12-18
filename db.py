import sqlite3
from .config import DB_PATH

def connect():
    c = sqlite3.connect(DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY, filename TEXT, game TEXT, status TEXT,
            message TEXT, created_at TEXT, result_json TEXT
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY, value TEXT
        )""")

def save_job(job_id, filename, game, status, message="", result_json="{}"):
    with connect() as c:
        c.execute("""INSERT OR REPLACE INTO jobs
        (id,filename,game,status,message,created_at,result_json)
        VALUES(?,?,?,?,?,datetime('now'),?)""",
        (job_id, filename, game, status, message, result_json))

def update_job(job_id, status, message="", result_json=None):
    with connect() as c:
        if result_json is None:
            c.execute("UPDATE jobs SET status=?,message=? WHERE id=?", (status,message,job_id))
        else:
            c.execute("UPDATE jobs SET status=?,message=?,result_json=? WHERE id=?",
                      (status,message,result_json,job_id))

def get_jobs():
    with connect() as c:
        return [dict(x) for x in c.execute("SELECT * FROM jobs ORDER BY created_at DESC").fetchall()]
