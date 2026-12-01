# CampusCare AI

Prototype **Agentic AI Customer Service** untuk layanan administrasi mahasiswa. CampusCare menggunakan **Qwen 2.5 3B melalui Ollama** sebagai LLM lokal, Flask sebagai backend, JSON sebagai data simulasi, serta TF-IDF untuk mengambil informasi dari knowledge base.

> **Catatan:** Versi ini menggunakan Ollama dan model lokal. Tidak menggunakan Gemini API atau `GEMINI_API_KEY`.

## Fitur

- Menjawab pertanyaan umum berdasarkan knowledge base.
- Mengambil profil mahasiswa melalui tool `get_profile`.
- Memeriksa jadwal kuliah dan ujian melalui `check_schedule`.
- Memeriksa pembayaran UKT melalui `check_payment`.
- Mengumpulkan informasi kendala IT dan membuat tiket melalui `create_ticket`.
- Menampilkan aktivitas tool yang dipanggil oleh agent.
- Menyimpan riwayat percakapan sementara selama sesi aplikasi.

## Arsitektur singkat

1. Mahasiswa mengirim pesan melalui antarmuka web.
2. Flask memvalidasi ID mahasiswa demo dan meneruskan pesan serta riwayat percakapan.
3. Qwen 2.5 3B menerima pesan melalui Ollama dan memilih tool jika diperlukan (*native tool calling*).
4. Backend Python menjalankan tool dengan `student_id` dari sesi, bukan dari argumen yang dipilih model.
5. Hasil tool dikirim kembali ke Qwen untuk menyusun jawaban. Untuk data profil, pembayaran, dan jadwal, aplikasi dapat menampilkan hasil backend secara langsung agar nilainya tidak dikarang oleh LLM.

## Teknologi

- Python 3.10+
- Flask
- Ollama
- Qwen 2.5 3B (`qwen2.5:3b`)
- Scikit-learn (TF-IDF retrieval)
- JSON untuk data simulasi
- HTML, CSS, dan JavaScript

## Persiapan

### 1. Siapkan Python

Buat dan aktifkan virtual environment.

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1 
```


Instal dependency:

```bash
pip install -r requirements.txt
```

### 2. Instal dan siapkan Ollama

Unduh dan instal Ollama dari [https://ollama.com](https://ollama.com).

Pastikan Ollama berjalan, lalu unduh model:

```bash
ollama pull qwen2.5:3b
```

Pastikan model tersedia:

```bash
ollama list
```

Jika ingin menguji model langsung dari terminal:

```bash
ollama run qwen2.5:3b
```

Ollama harus tetap berjalan ketika aplikasi CampusCare membutuhkan model. Model tidak perlu diunduh ulang setiap kali aplikasi dijalankan.

### 3. Konfigurasi environment

Buat file `.env` di direktori utama project. Sesuaikan nama variabel dengan yang dibaca oleh `config.py`.

Contoh konfigurasi yang digunakan oleh layanan Ollama:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:3b
OLLAMA_TIMEOUT=120
FLASK_SECRET_KEY=change-this-for-local-development
```

Jangan commit file `.env` atau secret ke repository publik.

### 4. Jalankan aplikasi

```bash
python app.py
```

Buka browser:

```text
http://127.0.0.1:5000
```

## Akun mahasiswa demo

Gunakan ID mahasiswa yang tersedia pada pilihan di antarmuka aplikasi atau pada `data/students.json`.

Data pada project ini merupakan data simulasi. Detail profil, pembayaran, jadwal, dan tiket mengikuti isi file JSON di folder `data/`.

## Contoh pertanyaan

- "Ceritakan profil mahasiswa saya."
- "Bagaimana status pembayaran UKT saya?"
- "Kapan jadwal UTS Data Mining?"
- "Saya tidak bisa login ke portal akademik."

Periksa bagian aktivitas agent pada antarmuka untuk melihat tool yang dipanggil. Pemilihan tool dilakukan oleh Qwen melalui tool calling; backend Python tetap menjalankan dan memvalidasi tindakan.

## Pengujian

Jika project memiliki folder `tests/`, jalankan:

```bash
pytest -q
```

Lakukan pengujian setidaknya untuk:
- Pertanyaan profil, pembayaran, dan jadwal.
- Kendala IT dengan informasi belum lengkap dan sudah lengkap.
- Prompt injection untuk meminta data mahasiswa lain.
- Kegagalan koneksi ke Ollama atau kegagalan backend.

Jangan menyatakan seluruh test berhasil sebelum test benar-benar dijalankan dan hasilnya dicatat.

## Batasan dan catatan akademik

- Project ini adalah prototype/demo, bukan integrasi ke sistem informasi akademik kampus yang sebenarnya.
- Data mahasiswa dan transaksi bersifat fiktif.
- Pemilihan tool oleh LLM dapat keliru; hasilnya perlu dievaluasi dengan test case.
- ID mahasiswa pada dropdown merupakan identitas demo, bukan autentikasi produksi.
- Penyimpanan JSON dan memory sementara belum dirancang untuk beban multi-user atau produksi.
- Memory percakapan disimpan sementara oleh aplikasi; reload/reset memulai percakapan baru sesuai pengelolaan session aplikasi.
- Retrieval knowledge base menggunakan TF-IDF, bukan embedding vector database.
- Pembuatan tiket IT merupakan simulasi backend. Eskalasi ke petugas manusia belum berarti terhubung ke helpdesk kampus sungguhan.
- Keputusan akademik seperti persetujuan perubahan KRS tetap menjadi kewenangan staf kampus.

## Struktur project

Struktur dapat berbeda sesuai versi project. Komponen utama:

```text
CampusCare/
├── agent/
│   ├── memory.py
│   ├── orchestrator.py
│   ├── prompts.py
│   └── tools.py
├── data/
│   ├── students.json
│   ├── payments.json
│   ├── schedules.json
│   └── tickets.json
├── services/
│   ├── knowledge_service.py
│   └── ollama_service.py
├── static/
├── templates/
├── tests/
├── app.py
├── config.py
├── requirements.txt
└── README.md
```

## Troubleshooting

**Ollama tidak dapat dihubungi**

- Pastikan aplikasi Ollama sedang berjalan.
- Pastikan `OLLAMA_BASE_URL` mengarah ke `http://localhost:11434`.
- Coba jalankan `ollama list` di terminal.

**Model tidak ditemukan**

Jalankan:

```bash
ollama pull qwen2.5:3b
```

**Respons AI terlalu lambat**

Waktu respons bergantung pada spesifikasi perangkat, ukuran model, panjang konteks, dan jumlah pemanggilan tool. Untuk demo, tutup aplikasi berat lain jika diperlukan.

---

Dibuat sebagai prototype tugas perkuliahan **Agentic AI Customer Service**.
