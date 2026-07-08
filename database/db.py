import sqlite3
import config


def get_connection():
    conn = sqlite3.connect(config.DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_database():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            artist TEXT NOT NULL,
            file_path TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fingerprints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            song_id INTEGER NOT NULL,
            hash TEXT NOT NULL,
            offset_time INTEGER NOT NULL,
            FOREIGN KEY (song_id) REFERENCES songs(id)
        )
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_hash ON fingerprints(hash)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_song_id ON fingerprints(song_id)
    """)
    conn.commit()
    conn.close()


def add_song(title, artist, file_path):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO songs (title, artist, file_path) VALUES (?, ?, ?)",
        (title, artist, file_path),
    )
    song_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return song_id


def add_fingerprints(song_id, hashes):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executemany(
        "INSERT INTO fingerprints (song_id, hash, offset_time) VALUES (?, ?, ?)",
        [(song_id, h, t) for h, t in hashes],
    )
    conn.commit()
    conn.close()


def get_all_songs():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, artist FROM songs")
    rows = cursor.fetchall()
    conn.close()
    return rows


def query_hashes(hash_list):
    conn = get_connection()
    cursor = conn.cursor()
    placeholders = ",".join("?" * len(hash_list))
    cursor.execute(
        f"SELECT hash, song_id, offset_time FROM fingerprints WHERE hash IN ({placeholders})",
        hash_list,
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_song_count():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM songs")
    count = cursor.fetchone()[0]
    conn.close()
    return count


def clear_database():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM fingerprints")
    cursor.execute("DELETE FROM songs")
    conn.commit()
    conn.close()
