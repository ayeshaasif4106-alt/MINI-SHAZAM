import os
import json
import uuid
import threading
import numpy as np
from flask import Flask, render_template, request, jsonify
from database import db
from fingerprinting.engine import fingerprint_from_array, fingerprint
from matcher.matcher import match_fingerprint
from audio_capture.recorder import record_audio, save_recording
import config

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)
app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, config.UPLOAD_FOLDER)
app.config["SONGS_FOLDER"] = os.path.join(BASE_DIR, config.SONGS_FOLDER)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs(app.config["SONGS_FOLDER"], exist_ok=True)

config.DB_PATH = os.path.join(BASE_DIR, os.path.basename(config.DB_PATH))
db.init_database()

recording_buffer = {"audio": None, "done": False}


@app.route("/")
def index():
    songs = db.get_all_songs()
    return render_template("index.html", songs=songs)


@app.route("/api/songs")
def get_songs():
    songs = db.get_all_songs()
    return jsonify([{"id": s[0], "title": s[1], "artist": s[2]} for s in songs])


@app.route("/api/identify/record", methods=["POST"])
def identify_record():
    global recording_buffer
    recording_buffer = {"audio": None, "done": False}

    def record_thread():
        try:
            audio = record_audio()
            recording_buffer["audio"] = audio
        except Exception as e:
            recording_buffer["error"] = str(e)
        finally:
            recording_buffer["done"] = True

    threading.Thread(target=record_thread, daemon=True).start()
    return jsonify({"status": "recording", "message": "Recording started"})


@app.route("/api/identify/result", methods=["GET"])
def get_result():
    global recording_buffer
    if not recording_buffer["done"]:
        return jsonify({"status": "recording", "progress": "Recording in progress..."})
    if recording_buffer.get("error"):
        return jsonify({"status": "error", "message": recording_buffer["error"]})
    audio = recording_buffer["audio"]
    if audio is None:
        return jsonify({"status": "error", "message": "No audio recorded"})
    try:
        clip_hashes = fingerprint_from_array(audio)
        result, confidence = match_fingerprint(clip_hashes)
        if result:
            return jsonify({
                "status": "success",
                "match": {
                    "title": result["title"],
                    "artist": result["artist"],
                    "confidence": result["confidence"],
                    "match_count": result["match_count"],
                },
            })
        else:
            return jsonify({
                "status": "no_match",
                "message": "No matching song found. Try recording again.",
            })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


@app.route("/api/identify/upload", methods=["POST"])
def identify_upload():
    if "file" not in request.files:
        return jsonify({"status": "error", "message": "No file provided"})
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"status": "error", "message": "Empty filename"})
    ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4()}{ext}"
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)
    try:
        clip_hashes = fingerprint(filepath)
        result, confidence = match_fingerprint(clip_hashes)
        os.remove(filepath)
        if result:
            return jsonify({
                "status": "success",
                "match": {
                    "title": result["title"],
                    "artist": result["artist"],
                    "confidence": result["confidence"],
                    "match_count": result["match_count"],
                },
            })
        else:
            return jsonify({"status": "no_match", "message": "No matching song found."})
    except Exception as e:
        if os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({"status": "error", "message": str(e)})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5002)
