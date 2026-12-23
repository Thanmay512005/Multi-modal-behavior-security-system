import json, os, sqlite3
from pathlib import Path
DB = os.getenv('SENTINEL_DB_PATH', '/data/sentinel.db')

def connect():
    Path(DB).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB, timeout=10)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.executescript('''CREATE TABLE IF NOT EXISTS users(user_id TEXT PRIMARY KEY, display_name TEXT NOT NULL, totp_secret TEXT);
        CREATE TABLE IF NOT EXISTS samples(id INTEGER PRIMARY KEY, user_id TEXT NOT NULL, features TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, user_id TEXT NOT NULL, risk REAL NOT NULL, verdict TEXT NOT NULL, details TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);''')

def user(uid):
    with connect() as db:
        row=db.execute('SELECT * FROM users WHERE user_id=?',(uid,)).fetchone()
        return dict(row) if row else None

def users():
    with connect() as db: return [dict(r) for r in db.execute('SELECT user_id,display_name FROM users')]

def create_user(uid,name):
    with connect() as db: db.execute('INSERT INTO users(user_id,display_name) VALUES(?,?)',(uid,name))

def add_sample(uid,features):
    with connect() as db: db.execute('INSERT INTO samples(user_id,features) VALUES(?,?)',(uid,json.dumps(features)))

def samples(uid):
    with connect() as db: return [json.loads(r['features']) for r in db.execute('SELECT features FROM samples WHERE user_id=?',(uid,))]

def save_secret(uid,secret):
    with connect() as db: db.execute('UPDATE users SET totp_secret=? WHERE user_id=?',(secret,uid))

def add_event(uid,risk,verdict,details):
    with connect() as db: db.execute('INSERT INTO events(user_id,risk,verdict,details) VALUES(?,?,?,?)',(uid,risk,verdict,json.dumps(details)))

def events(uid):
    with connect() as db: return [dict(r) for r in db.execute('SELECT id,risk,verdict,details,created_at FROM events WHERE user_id=? ORDER BY id DESC LIMIT 30',(uid,))]
