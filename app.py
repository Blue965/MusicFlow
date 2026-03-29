from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import yt_dlp
import os

app = Flask(__name__)

# Autoriser ton site local
CORS(app, resources={r"/*": {"origins": "*"}})

DOWNLOAD_FOLDER = "downloads"

if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

@app.route("/")
def home():
    return jsonify({"status": "API MusicFlow en ligne"})

@app.route("/download", methods=["POST"])
def download_music():
    data = request.json
    url = data.get("url")

    if not url:
        return jsonify({"error": "Lien manquant"}), 400

    ydl_opts = {
        "format": "best[ext=mp4]/best",
        "outtmpl": f"{DOWNLOAD_FOLDER}/%(title)s.%(ext)s",
        "quiet": True,
        "noplaylist": True
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

            # Vérification simple (durée max 15 minutes pour éviter vidéos longues)
            duration = info.get("duration", 0)
            if duration > 900:
                return jsonify({"error": "Vidéo trop longue (max 15 minutes)."}), 403

            filename = ydl.prepare_filename(info)
            ydl.download([url])

            if os.path.exists(filename):
                return send_file(filename, as_attachment=True)

            return jsonify({"error": "Fichier introuvable après téléchargement."}), 500

    except Exception as e:
        print("Erreur:", e)
        return jsonify({"error": "Erreur pendant le téléchargement."}), 500

if __name__ == "__main__":
    app.run(port=5000, debug=True)