import uuid

from flask import Flask, render_template, request, jsonify, session
from config import FLASK_SECRET_KEY
from agent.orchestrator import chat, confirm_pending_action, reset_conversation

app = Flask(__name__)
app.secret_key = FLASK_SECRET_KEY


def start_new_conversation():
    """Buat conversation ID baru dan kosongkan memory sesi sebelumnya."""
    old_conversation_id = session.get("conversation_id")
    if old_conversation_id:
        reset_conversation(old_conversation_id)

    new_conversation_id = str(uuid.uuid4())
    session["conversation_id"] = new_conversation_id
    session.pop("student_id", None)
    return new_conversation_id


@app.get("/")
def index():
    # Setiap page load/reload memulai percakapan baru.
    start_new_conversation()
    return render_template("index.html")


@app.post("/api/chat")
def api_chat():
    payload = request.get_json(silent=True) or {}
    message = (payload.get("message") or "").strip()
    student_id = (payload.get("student_id") or "").strip()

    if not message:
        return jsonify({"error": "Pesan tidak boleh kosong."}), 400
    if not student_id:
        return jsonify({"error": "Pilih/masukkan ID mahasiswa demo terlebih dahulu."}), 400

    # Jika identitas mahasiswa berubah, jangan gunakan memory mahasiswa sebelumnya.
    previous_student_id = session.get("student_id")
    if previous_student_id and previous_student_id != student_id:
        start_new_conversation()

    session["student_id"] = student_id
    conversation_id = session.setdefault("conversation_id", str(uuid.uuid4()))

    result = chat(conversation_id, student_id, message)
    return jsonify(result)


@app.post("/api/confirm")
def api_confirm():
    payload = request.get_json(silent=True) or {}
    student_id = (payload.get("student_id") or "").strip()
    approved = bool(payload.get("approved"))

    if not student_id:
        return jsonify({"error": "Student ID tidak ditemukan."}), 400

    # Konfirmasi hanya boleh dilakukan oleh identitas yang memulai sesi.
    if session.get("student_id") != student_id:
        return jsonify({
            "error": "Sesi mahasiswa berubah. Silakan mulai percakapan baru."
        }), 409

    conversation_id = session.get("conversation_id")
    if not conversation_id:
        return jsonify({"error": "Tidak ada percakapan aktif."}), 400

    result = confirm_pending_action(conversation_id, student_id, approved)
    return jsonify(result)


@app.post("/api/reset")
def api_reset():
    start_new_conversation()
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
