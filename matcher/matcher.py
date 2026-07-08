from collections import defaultdict
from database import db


def match_fingerprint(clip_hashes):
    if not clip_hashes:
        return None, 0.0
    hash_list = [h for h, _ in clip_hashes]
    results = db.query_hashes(hash_list)
    if not results:
        return None, 0.0
    clip_hash_map = defaultdict(list)
    for h, t in clip_hashes:
        clip_hash_map[h].append(t)
    song_matches = defaultdict(list)
    for db_hash, song_id, db_time in results:
        for clip_time in clip_hash_map[db_hash]:
            offset = clip_time - db_time
            song_matches[(song_id, offset)].append(1)
    song_scores = defaultdict(int)
    for (song_id, offset), matches in song_matches.items():
        song_scores[song_id] += len(matches)
    if not song_scores:
        return None, 0.0
    best_song_id = max(song_scores, key=song_scores.get)
    best_score = song_scores[best_song_id]
    total_hashes = max(len(clip_hashes), 1)
    confidence = min(best_score / total_hashes, 1.0)
    songs = db.get_all_songs()
    song_map = {s[0]: {"id": s[0], "title": s[1], "artist": s[2]} for s in songs}
    result = song_map.get(best_song_id)
    if result:
        result["confidence"] = round(confidence * 100, 1)
        result["match_count"] = best_score
        return result, confidence
    return None, 0.0
