const textarea = document.getElementById("transText");
const uploadBtn = document.getElementById("uploadF");
const recordBtn = document.getElementById("Record");
const editBtn = document.getElementById("Edit");
const saveBtn = document.getElementById("SavaPDf");
const uploadArea = document.getElementById("UploadMethod");
const downloadbtn = document.getElementById("genPDF");
let mediaRecorder, audioChunks = [];

textarea.setAttribute("readonly", true);

/* ========= UPLOAD AUDIO ========= */
uploadBtn.onclick = () => {
    uploadArea.innerHTML = "";

    const input = document.createElement("input");
    input.type = "file";
    input.accept = "audio/*";

    const btn = document.createElement("button");
    btn.textContent = "Transcribe";

    uploadArea.append(input, btn);

    btn.onclick = async () => {
        textarea.value = "⏳ Processing audio...\n\n";

        const formData = new FormData();
        formData.append("audio_file", input.files[0]);

        const res = await fetch("http://127.0.0.1:5000/upload", {
            method: "POST",
            body: formData
        });

        const reader = res.body.getReader();
        const decoder = new TextDecoder();

        while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            textarea.value += decoder.decode(value).replace("data:", "");
        }
    };
};

/* ========= RECORD AUDIO ========= */
recordBtn.onclick = async () => {
    uploadArea.innerHTML = "";

    const start = document.createElement("button");
    const stop = document.createElement("button");

    start.textContent = "Start";
    stop.textContent = "Stop";

    uploadArea.append(start, stop);

    start.onclick = async () => {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];

        mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
        mediaRecorder.start();
        textarea.value = "🎙 Recording...\n";
    };

    stop.onclick = () => {
        mediaRecorder.stop();

        mediaRecorder.onstop = async () => {
            textarea.value = "⏳ Transcribing...\n";

            const blob = new Blob(audioChunks, { type: "audio/wav" });
            const formData = new FormData();
            formData.append("audio_file", blob, "record.wav");

            const res = await fetch("http://127.0.0.1:5000/upload", {
                method: "POST",
                body: formData
            });

            const reader = res.body.getReader();
            const decoder = new TextDecoder();

            while (true) {
                const { value, done } = await reader.read();
                if (done) break;
                textarea.value += decoder.decode(value).replace("data:", "");
            }
        };
    };
};

/* ========= EDIT MODE ========= */
editBtn.onclick = () => {
   
    textarea.focus();

if(textarea.value){
    textarea.removeAttribute("disabled");
    textarea.removeAttribute("readonly");
}
else{
    textarea.setAttribute("disabled")
}}
/*=======Download PDF===========*/

async function downloadTranscript() {
    alert("Downloading please wait!!!");
    transcript = document.getElementById("transText").value
    if(transcript){
    try{
    const response = await fetch("/download_transcript", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ data: transcript })
    });

    const blob = await response.blob();

    const url = window.URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "transcript.pdf";
    document.body.appendChild(a);
    a.click();
    a.remove();}
    catch(error){
        alert("ERROR! Problem occur while downloading..")
    }
}}


/* ========= SAVE TXT ========= */
saveBtn.onclick = () => {
    if(textarea.value){
    const blob = new Blob([textarea.value], { type: "text/plain" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "transcript.txt";
    link.click();}

};
// log out


async function logout() {
    

    try {
        const response = await fetch("/logout", {method :"POST"});

        // since Flask redirects, we manually redirect
        if (response.redirected) {
            window.location.href = response.url;
        } else {
            window.location.href = "/login";
        }

    } catch (error) {
        console.error("Logout failed:", error);
    }
};
