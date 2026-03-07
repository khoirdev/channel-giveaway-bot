import sqlite3
import threading
from contextlib import contextmanager
from config import DATABASE_FILE

_local = threading.local()

@contextmanager
def get_db():
    """Mendapatkan koneksi database thread-safe."""
    if not hasattr(_local, "conn"):
        _local.conn = sqlite3.connect(DATABASE_FILE, check_same_thread=False)
    try:
        yield _local.conn
    finally:
        _local.conn.commit()

def init_db():
    """Inisialisasi tabel database."""
    with get_db() as conn:
        c = conn.cursor()
        # Giveaway aktif
        c.execute('''
            CREATE TABLE IF NOT EXISTS giveaways (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                channel_id TEXT,
                message_id INTEGER,
                prize TEXT,
                winners INTEGER,
                end_time REAL,
                created_by INTEGER,
                created_at REAL DEFAULT (strftime('%s', 'now'))
            )
        ''')
        # Peserta
        c.execute('''
            CREATE TABLE IF NOT EXISTS participants (
                giveaway_id INTEGER,
                user_id INTEGER,
                username TEXT,
                joined_at REAL DEFAULT (strftime('%s', 'now')),
                UNIQUE(giveaway_id, user_id)
            )
        ''')
        # Log aktivitas
        c.execute('''
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT,
                timestamp REAL DEFAULT (strftime('%s', 'now'))
            )
        ''')
