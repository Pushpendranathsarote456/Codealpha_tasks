import sqlite3

DB_PATH = "records.db"


def get_connection(path=DB_PATH):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS records (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        name        TEXT NOT NULL,
        email       TEXT NOT NULL,
        phone       TEXT NOT NULL,
        city        TEXT,
        name_norm   TEXT NOT NULL,
        email_norm  TEXT NOT NULL,
        phone_norm  TEXT NOT NULL,
        fingerprint TEXT NOT NULL UNIQUE,
        created_at  TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE INDEX IF NOT EXISTS idx_records_email ON records(email_norm);
    CREATE INDEX IF NOT EXISTS idx_records_phone ON records(phone_norm);

    CREATE TABLE IF NOT EXISTS review_log (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        raw_name   TEXT,
        raw_email  TEXT,
        raw_phone  TEXT,
        raw_city   TEXT,
        status     TEXT NOT NULL,
        reason     TEXT,
        matched_id INTEGER,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)
    conn.commit()


if __name__ == "__main__":
    conn = get_connection()
    init_db(conn)
    print("Database ready")