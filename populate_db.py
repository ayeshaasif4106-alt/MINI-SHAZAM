import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)
sys.path.insert(0, BASE_DIR)

from database import db
from ingestion import ingest

if __name__ == "__main__":
    force = "--force" in sys.argv or "-f" in sys.argv
    db.init_database()
    count = db.get_song_count()
    if count > 0 and force:
        db.clear_database()
        db.init_database()
        ingest.ingest_song_library()
    elif count > 0:
        print(f"Database already contains {count} song(s).")
        print("Use --force to clear and re-ingest.")
    else:
        ingest.ingest_song_library()
