from flask import Flask, jsonify, request, render_template, redirect, session, url_for, Response,send_file
from fpdf import FPDF
import io,os,whisper,language_tool_python as tl
from flask_cors import CORS
from supabase_db import get_supabase
from pydub import AudioSegment
from pydub.utils import make_chunks

app = Flask(__name__)
CORS(app)
app.secret_key = "CHANGE_THIS_SECRET"

Supabase = get_supabase()

model = whisper.load_model("base")
tool = tl.LanguageTool("en-US")


# ---------------- HOME ----------------
@app.route("/")
def home():
    print("home working")
    if "token" not in session:
        return redirect(url_for("login"))
    return render_template("index.html")


# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":
        data = request.get_json()

        email = data.get("email")
        username = data.get("username")
        password = data.get("password")

        try:
            auth = Supabase.auth.sign_up({
                "email": email,
                "password": password
            })

            Supabase.table("profiles").insert({
                "id": auth.user.id,
                "email": email,
                "username": username
            }).execute()

            return jsonify({"message": "Signup successful. Check email to verify."})

        except Exception as e:
            return jsonify({"message": str(e)}), 400

    return render_template("signup.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        data = request.get_json()

        identifier = data.get("identifier")
        password = data.get("password")

        email_to_login = identifier

        try:
            # If username used → convert to email
            if "@" not in identifier:
                session["username"] = identifier
                user = Supabase.table("profiles") \
                    .select("email") \
                    .eq("username", identifier) \
                    .execute()

                if not user.data:
                    return jsonify({"message": "Username not found"}), 400

                email_to_login = user.data[0]["email"]

            res = Supabase.auth.sign_in_with_password({
                "email": email_to_login,
                "password": password
            })

            session["token"] = res.session.access_token

            return redirect(url_for("index"))

        except Exception:
            return jsonify({"message": "Invalid login credentials"}), 400

    return render_template("login.html")


# ---------------- UPLOAD ----------------
@app.route("/upload", methods=["POST"])
def upload_audio():

    if "token" not in session:
        return redirect(url_for("login"))

    if "audio_file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    audio_file = request.files["audio_file"]

    audio = AudioSegment.from_file(audio_file)
    chunks = make_chunks(audio, 60000)

    def stream():
        for i, chunk in enumerate(chunks):
            name = f"chunk_{i}.wav"
            chunk.export(name, format="wav")

            result = model.transcribe(name, fp16=False)

            text = result["text"]

            os.remove(name)

            yield text + " "
    return Response(stream(), mimetype="text/plain")
@app.route("/index")
def index():
    if "token" not in session:
        return redirect(url_for("login"))
    username = session.get("username")
    return render_template("index.html",username = username)

#---------------Download PDF------------
@app.route("/download_transcript", methods=["POST"])
def download_transcript():
    data = request.get_json()
    user_transcript = data["data"]
    user_transcript = user_transcript.replace("⏳ Processing audio...","")
    user_transcript =  tool.correct(user_transcript)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    for line in user_transcript.split("\n"):
        pdf.multi_cell(0, 10, line)

    import io
    pdf_buffer = io.BytesIO()
    pdf_output = pdf.output(dest='S').encode('latin1')
    pdf_buffer.write(pdf_output)
    pdf_buffer.seek(0)

    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name="transcript.pdf",
        mimetype="application/pdf"
    )
# ---------------- LOGOUT ----------------
@app.route("/logout" ,methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
