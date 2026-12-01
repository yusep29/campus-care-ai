from datetime import datetime
from utils.json_storage import read_json, write_json


def check_student(student_id):
    students = read_json("students.json")
    for student in students:
        if student["student_id"] == student_id:
            return {
                key: student[key]
                for key in ("student_id", "name", "major", "semester", "active")
            }
    return {"found": False, "message": "Data mahasiswa tidak ditemukan."}


def get_profile(student_id):
    """Ambil profil mahasiswa yang sedang terautentikasi pada sesi ini."""
    student = check_student(student_id)
    if not student.get("active"):
        return {
            "found": False,
            "message": "Profil mahasiswa tidak ditemukan atau tidak aktif."
        }

    # Hanya kembalikan informasi profil yang memang dibutuhkan chatbot.
    return {
        "found": True,
        "profile": {
            "student_id": student["student_id"],
            "name": student["name"],
            "major": student["major"],
            "semester": student["semester"]
        }
    }


def check_payment(student_id):
    if not check_student(student_id).get("active"):
        return {"found": False, "message": "Mahasiswa tidak ditemukan atau tidak aktif."}

    rows = [
        payment for payment in read_json("payments.json")
        if payment["student_id"] == student_id
    ]
    if not rows:
        return {"found": False, "message": "Data pembayaran tidak ditemukan."}
    return {"found": True, "payments": rows}


def check_schedule(student_id, subject=""):
    if not check_student(student_id).get("active"):
        return {"found": False, "message": "Mahasiswa tidak ditemukan atau tidak aktif."}

    subject = (subject or "").strip().lower()
    rows = [
        schedule for schedule in read_json("schedules.json")
        if schedule["student_id"] == student_id
        and (not subject or subject in schedule["subject"].lower())
    ]
    return {"found": bool(rows), "schedules": rows}


def create_ticket(student_id, category, description):
    if not check_student(student_id).get("active"):
        return {
            "created": False,
            "message": "Mahasiswa tidak ditemukan atau tidak aktif."
        }

    tickets = read_json("tickets.json")
    ticket_id = f"CC-{datetime.now().strftime('%y%m%d')}-{len(tickets) + 1:03d}"
    item = {
        "ticket_id": ticket_id,
        "student_id": student_id,
        "category": category,
        "description": description,
        "status": "OPEN",
        "created_at": datetime.now().isoformat(timespec="seconds")
    }
    tickets.append(item)
    write_json("tickets.json", tickets)
    return {"created": True, "ticket": item}


def create_academic_request(student_id, old_subject, new_subject, reason):
    description = (
        f"Permintaan perubahan KRS: {old_subject} menjadi {new_subject}. "
        f"Alasan: {reason}. Menunggu pemeriksaan staf akademik."
    )
    return create_ticket(student_id, "ACADEMIC_REQUEST", description)


def tool_definitions():
    """Definisi fungsi yang dapat dipilih Qwen melalui native tool calling."""
    return [
        {
            "name": "get_profile",
            "description": (
                "Gunakan saat mahasiswa meminta informasi tentang dirinya, "
                "profil, identitas akademik, nama, program studi, atau semester. "
                "Tool hanya mengambil profil mahasiswa pada sesi yang sedang aktif."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        },
        {
            "name": "check_payment",
            "description": (
                "Gunakan saat mahasiswa menanyakan UKT, tagihan kuliah, "
                "pembayaran, tunggakan, atau status lunas/belum lunas. "
                "Mengambil data pembayaran mahasiswa pada sesi aktif."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        },
        {
            "name": "check_schedule",
            "description": (
                "Gunakan saat mahasiswa menanyakan jadwal kuliah, ujian, UTS, "
                "UAS, waktu, tanggal, ruang, atau jadwal mata kuliah. "
                "Isi subject jika mahasiswa menyebut mata kuliah tertentu."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "subject": {
                        "type": "string",
                        "description": "Nama mata kuliah tertentu; kosongkan jika semua jadwal."
                    }
                },
                "required": []
            }
        },
        {
            "name": "create_ticket",
            "description": (
                "Buat tiket bantuan IT hanya setelah mahasiswa menjelaskan "
                "masalah yang cukup spesifik. Jangan membuat tiket hanya dari "
                "sapaan atau keluhan yang belum jelas. category berisi kategori "
                "masalah dan description berisi ringkasan gejala serta informasi "
                "yang diberikan mahasiswa."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Kategori kendala, misalnya PORTAL_LOGIN, NETWORK, atau ACADEMIC_SYSTEM."
                    },
                    "description": {
                        "type": "string",
                        "description": "Ringkasan masalah berdasarkan informasi yang benar-benar diberikan mahasiswa."
                    }
                },
                "required": ["category", "description"]
            }
        }
    ]


def execute_tool(name, args, student_id):
    """Eksekusi tool dengan student_id yang ditentukan backend, bukan oleh LLM."""
    args = args if isinstance(args, dict) else {}

    if name == "get_profile":
        return get_profile(student_id)

    if name == "check_payment":
        return check_payment(student_id)

    if name == "check_schedule":
        return check_schedule(student_id, args.get("subject", ""))

    if name == "create_ticket":
        category = (args.get("category") or "").strip()
        description = (args.get("description") or "").strip()
        if not category or not description:
            return {
                "created": False,
                "message": "Kategori dan deskripsi tiket wajib diisi."
            }
        return create_ticket(student_id, category, description)

    return {"error": f"Tool tidak dikenal: {name}"}
