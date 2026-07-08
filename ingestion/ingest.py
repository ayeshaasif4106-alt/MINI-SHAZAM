import os
import config
from fingerprinting.engine import fingerprint
from database import db


def ingest_song(file_path, title=None, artist=None):
    if title is None:
        title = os.path.splitext(os.path.basename(file_path))[0]
    if artist is None:
        artist = "Unknown"
    song_id = db.add_song(title, artist, file_path)
    hashes = fingerprint(file_path, max_duration=config.MAX_SONG_DURATION)
    db.add_fingerprints(song_id, hashes)
    return song_id, len(hashes)


def ingest_song_library(songs_folder=None):
    if songs_folder is None:
        songs_folder = config.SONGS_FOLDER
    if not os.path.exists(songs_folder):
        print(f"Folder '{songs_folder}' not found.")
        return
    files = [f for f in os.listdir(songs_folder) if f.endswith((".mp3", ".wav", ".m4a", ".flac", ".ogg"))]
    if not files:
        print(f"No audio files found in '{songs_folder}'.")
        return
    print(f"Found {len(files)} song(s). Starting ingestion...")
    total_hashes = 0
    for filename in files:
        file_path = os.path.join(songs_folder, filename)
        name = os.path.splitext(filename)[0]
        parts = name.split(" - ", 1)
        if len(parts) == 2:
            artist, title = parts
        else:
            title = name
            artist = "Unknown"
        print(f"  Ingesting: {title} by {artist}...")
        song_id, count = ingest_song(file_path, title, artist)
        total_hashes += count
        print(f"    Added {count} hashes (song_id={song_id})")
    print(f"\nDone! {len(files)} songs ingested, {total_hashes} total hashes.")
