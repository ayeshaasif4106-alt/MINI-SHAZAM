"""
Optional utility to download sample songs for testing.
Requires yt-dlp: pip install yt-dlp

Usage: python download_samples.py
Downloads short clips of popular songs for demo purposes.

Alternatively, just place your own .mp3 or .wav files in the songs/ folder.
"""
import os
import sys
import subprocess

SAMPLES = [
    {"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ", "title": "Never Gonna Give You Up - Rick Astley"},
    {"url": "https://www.youtube.com/watch?v=9bZkp7q19f0", "title": "Gangnam Style - PSY"},
    {"url": "https://www.youtube.com/watch?v=kJQP7kiw5Fk", "title": "Despacito - Luis Fonsi"},
    {"url": "https://www.youtube.com/watch?v=RgKAFK5djSk", "title": "See You Again - Wiz Khalifa"},
    {"url": "https://www.youtube.com/watch?v=JGwWNGJdvx8", "title": "Shape of You - Ed Sheeran"},
    {"url": "https://www.youtube.com/watch?v=OPf0YbXqDm0", "title": "Uptown Funk - Mark Ronson"},
    {"url": "https://www.youtube.com/watch?v=YQHsXMglC9A", "title": "Let Her Go - Passenger"},
    {"url": "https://www.youtube.com/watch?v=lp-EO5I60KA", "title": "Let It Be - The Beatles"},
]

def download_samples():
    songs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "songs")
    os.makedirs(songs_dir, exist_ok=True)

    try:
        subprocess.run(["yt-dlp", "--version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("yt-dlp is not installed.")
        print("Install it: pip install yt-dlp")
        print("Or manually place .mp3/.wav files in the songs/ folder.")
        return

    for sample in SAMPLES:
        filename = f"{sample['title']}.mp3"
        filepath = os.path.join(songs_dir, filename)
        if os.path.exists(filepath):
            print(f"  Skipping (already exists): {filename}")
            continue
        print(f"  Downloading: {sample['title']}...")
        try:
            subprocess.run([
                "yt-dlp", "-x", "--audio-format", "mp3",
                "--output", filepath,
                "--max-filesize", "10M",
                "--playlist-items", "1",
                sample["url"]
            ], check=True, capture_output=True, timeout=60)
            print(f"    Saved: {filename}")
        except Exception as e:
            print(f"    Failed: {e}")

if __name__ == "__main__":
    download_samples()
