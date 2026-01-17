from pydub import AudioSegment
from pydub.utils import make_chunks
import whisper
import os
from flask import Flask, jsonify, request, render_template, Response
from flask_cors import CORS
import language_tool_python as tl

app = Flask(__name__)
CORS(app)

model = whisper.load_model("base")
tool = tl.LanguageTool("en-US")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload_audio():
    if "audio_file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    audio_file = request.files["audio_file"]
    audio = AudioSegment.from_file(audio_file)
    chunks = make_chunks(audio, 60000)

    def stream():
        total = len(chunks)
        for i, chunk in enumerate(chunks):
            filename = f"chunk_{i}.wav"
            chunk.export(filename, format="wav")

            result = model.transcribe(filename, fp16=False)
            text = tool.correct(result["text"].strip())

            os.remove(filename)

            yield f"data:🧩 Chunk {i+1}/{total}: {text}\n\n"

    return Response(stream(), mimetype="text/event-stream")

if __name__ == "__main__":
    app.run(debug=True)
