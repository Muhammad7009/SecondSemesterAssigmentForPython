# 🎧 Speech to Text Application (STTA)

A modern **Speech-to-Text web application** built with **Flask**, **OpenAI Whisper**, and **JavaScript**, supporting:

- Audio file upload
- Microphone recording
- Chunk-based transcription (for long audio)
- Live streaming transcription (SSE)
- Grammar & punctuation correction
- Editable transcript
- Download transcript as text

This project is **CPU-optimized** and does not require a GPU.

---

## 🚀 Features

- 🎙️ Record audio directly from browser
- ⬆ Upload audio files (`.wav`, `.mp3`, etc.)
- 🧩 Automatic audio chunking for long files
- ⚡ Live transcription streaming (no waiting till end)
- ✨ Grammar & punctuation correction (LanguageTool)
- ✍ Editable transcript area
- 💾 Save transcript as `.txt`
- 🌐 Cross-Origin support (CORS)

---

## 🛠 Tech Stack

### Backend
- Python
- Flask
- OpenAI Whisper
- Pydub
- LanguageTool
- Server-Sent Events (SSE)

### Frontend
- HTML5
- CSS3
- JavaScript (Vanilla)
- MediaRecorder API

---

## 📁 Project Structure

speech-to-text-app/
├── app.py
├── README.md   
├── requirements.txt
├── templates/ index.html
|
└── static/


