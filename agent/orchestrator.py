import json

from agent.prompts import SYSTEM_PROMPT
from agent.memory import get_history, add_message, get_pending, clear_pending
from agent.tools import execute_tool, check_student, create_academic_request
from services.ollama_service import chat_with_tools, extract_tool_calls
from services.knowledge_service import retrieve_knowledge


def chat(conversation_id, student_id, message):
    student = check_student(student_id)
    if not student.get("active"):
        return {
            "reply": "ID mahasiswa tidak ditemukan atau tidak aktif pada data demo.",
            "status": "error",
            "tool_log": []
        }

    history = get_history(conversation_id)
    knowledge = retrieve_knowledge(message)
    context = "\n".join(
        f'- {item["topic"]}: {item["answer"]}' for item in knowledge
    ) or "Tidak ada dokumen knowledge base yang relevan."

    user_prompt = (
        f"Identitas sesi telah diverifikasi oleh backend. "
        f"Student ID aktif: {student_id}.\n"
        f"Konteks knowledge base (gunakan hanya jika relevan):\n{context}\n\n"
        f"Pesan terbaru mahasiswa:\n{message}"
    )

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for item in history:
        role = "assistant" if item["role"] in ("model", "assistant") else "user"
        messages.append({"role": role, "content": item["text"]})
    messages.append({"role": "user", "content": user_prompt})

    try:
        tool_log = []
        response = chat_with_tools(messages)

        # Beri kesempatan Qwen melakukan beberapa langkah tool calling.
        for _ in range(4):
            model_message = response.get("message") or {}
            calls = extract_tool_calls(response)
            if not calls:
                break

            messages.append(model_message)

            for name, args in calls:
                if not isinstance(args, dict):
                    args = {}

                result = execute_tool(name, args, student_id)
                tool_log.append({"tool": name, "result": result})
                messages.append({
                    "role": "tool",
                    "name": name,
                    "content": json.dumps(
                        result, ensure_ascii=False, default=str
                    )
                })

            response = chat_with_tools(messages)

        # Untuk data terstruktur, tampilkan hasil backend secara langsung
        # agar model tidak mengarang atau mengubah nilai.
        verified_reply = format_tool_result(tool_log)
        if verified_reply:
            reply = verified_reply
        else:
            reply = (response.get("message") or {}).get("content", "").strip()

        if not reply:
            reply = (
                "Maaf, saya belum dapat menyusun jawaban. "
                "Boleh dijelaskan kembali kebutuhan Anda?"
            )

        add_message(conversation_id, "user", message)
        add_message(conversation_id, "assistant", reply)

        return {
            "reply": reply,
            "status": "success",
            "tool_log": tool_log
        }

    except Exception as exc:
        return {
            "reply": f"Terjadi kendala saat menghubungi AI lokal: {exc}",
            "status": "error",
            "tool_log": []
        }


def confirm_pending_action(conversation_id, student_id, approved):
    pending = get_pending(conversation_id)
    if not pending:
        return {
            "reply": "Tidak ada pengajuan yang menunggu konfirmasi.",
            "status": "error"
        }

    clear_pending(conversation_id)

    if not approved:
        return {
            "reply": "Baik, pengajuan dibatalkan dan tidak ada tiket yang dibuat.",
            "status": "cancelled"
        }

    # Pastikan student_id sesi masih aktif sebelum membuat pengajuan.
    student = check_student(student_id)
    if not student.get("active"):
        return {
            "reply": "ID mahasiswa tidak ditemukan atau tidak aktif.",
            "status": "error"
        }

    result = create_academic_request(
        student_id,
        pending["old_subject"],
        pending["new_subject"],
        pending["reason"]
    )

    if not result.get("created"):
        return {
            "reply": result.get("message", "Pengajuan gagal dicatat."),
            "status": "error"
        }

    ticket = result["ticket"]
    return {
        "reply": (
            f"Pengajuan berhasil dicatat. Nomor tiket: {ticket['ticket_id']}. "
            "Status: menunggu pemeriksaan staf akademik."
        ),
        "status": "success",
        "tool_log": [{"tool": "create_academic_request", "result": result}]
    }


def reset_conversation(conversation_id):
    from agent.memory import clear_history
    clear_history(conversation_id)


def format_tool_result(tool_log):
    for item in reversed(tool_log):
        name = item["tool"]
        result = item["result"]

        if name == "get_profile":
            if not result.get("found"):
                return result.get("message", "Profil mahasiswa tidak ditemukan.")

            profile = result.get("profile", {})
            return (
                "Berikut profil mahasiswa Anda:\n"
                f"- Nama: {profile.get('name', '-')}\n"
                f"- Program studi: {profile.get('major', '-')}\n"
                f"- Semester: {profile.get('semester', '-')}"
            )

        if name == "check_payment":
            if not result.get("found"):
                return result.get(
                    "message", "Data pembayaran tidak ditemukan."
                )

            payments = result.get("payments", [])
            lines = ["Berikut hasil pemeriksaan pembayaran UKT Anda:"]
            for index, payment in enumerate(payments, 1):
                lines.append(f"\nPembayaran {index}:")
                for key, value in payment.items():
                    if key == "student_id":
                        continue
                    label = key.replace("_", " ").title()
                    lines.append(f"- {label}: {value}")
            return "\n".join(lines)

        if name == "check_schedule":
            if not result.get("found"):
                return "Belum ada jadwal yang ditemukan."

            schedules = result.get("schedules", [])
            lines = ["Berikut jadwal akademik Anda:"]
            for index, schedule in enumerate(schedules, 1):
                lines.append(f"\nJadwal {index}:")
                for key, value in schedule.items():
                    if key == "student_id":
                        continue
                    label = key.replace("_", " ").title()
                    lines.append(f"- {label}: {value}")
            return "\n".join(lines)

        if name == "create_ticket":
            if not result.get("created"):
                return result.get("message", "Tiket bantuan IT gagal dibuat.")

            ticket = result.get("ticket", {})
            return (
                "Tiket bantuan IT berhasil dibuat.\n"
                f"- Nomor tiket: {ticket.get('ticket_id', '-')}\n"
                f"- Kategori: {ticket.get('category', '-')}\n"
                f"- Status: {ticket.get('status', '-')}"
            )

    return None
