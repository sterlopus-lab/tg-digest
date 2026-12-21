import sqlite3
import time
from .config import DB_PATH

_conn = sqlite3.connect(DB_PATH, check_same_thread=False)
_conn.row_factory = sqlite3.Row
_conn.execute("""CREATE TABLE IF NOT EXISTS posts(
    channel_id INTEGER, msg_id INTEGER, channel TEXT, text TEXT, url TEXT,
    ts INTEGER, digested INTEGER DEFAULT 0,
    PRIMARY KEY(channel_id, msg_id))""")
_conn.commit()


def add_post(channel_id, msg_id, channel, text, url, ts):
    _conn.execute("INSERT OR IGNORE INTO posts VALUES(?,?,?,?,?,?,0)",
                  (channel_id, msg_id, channel, text, url, ts))
    _conn.commit()


def pending():
    return _conn.execute(
        "SELECT * FROM posts WHERE digested=0 ORDER BY ts").fetchall()


def mark_digested():
    _conn.execute("UPDATE posts SET digested=1 WHERE digested=0")
    _conn.commit()


def cleanup(days):
    _conn.execute("DELETE FROM posts WHERE digested=1 AND ts<?",
                  (int(time.time()) - days * 86400,))
    _conn.commit()


def last_msg_id(channel_id):
    r = _conn.execute("SELECT MAX(msg_id) m FROM posts WHERE channel_id=?",
                      (channel_id,)).fetchone()
    return r["m"] or 0
