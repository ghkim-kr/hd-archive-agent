import sqlite3
from pathlib import Path

DB_PATH = Path("data/archive.db")


def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        message_id TEXT PRIMARY KEY,
        channel_id TEXT,
        channel_name TEXT,
        thread_id TEXT,
        thread_name TEXT,
        author_id TEXT,
        author_name TEXT,
        content TEXT,
        created_at TEXT,
        edited_at TEXT,
        jump_url TEXT
    )
    """)

    conn.commit()
    conn.close()


def test_database():
    if DB_PATH.exists():
        print("✅ Archive database ready.")
    else:
        print("❌ Archive database not found.")


def save_message(message):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    thread_id = None
    thread_name = None

    if hasattr(message.channel, "parent") and message.channel.parent is not None:
        thread_id = str(message.channel.id)
        thread_name = message.channel.name
        channel_id = str(message.channel.parent.id)
        channel_name = message.channel.parent.name
    else:
        channel_id = str(message.channel.id)
        channel_name = message.channel.name

    cur.execute("""
    INSERT OR REPLACE INTO messages (
        message_id,
        channel_id,
        channel_name,
        thread_id,
        thread_name,
        author_id,
        author_name,
        content,
        created_at,
        edited_at,
        jump_url
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        str(message.id),
        channel_id,
        channel_name,
        thread_id,
        thread_name,
        str(message.author.id),
        str(message.author),
        message.content,
        str(message.created_at),
        str(message.edited_at) if message.edited_at else None,
        message.jump_url
    ))

    conn.commit()
    conn.close()

def get_message_count():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM messages")
    count = cur.fetchone()[0]

    conn.close()
    return count