CAMPUSCARE AI - PATCH MIGRASI OLLAMA

Salin file sesuai lokasi:
- config.py -> folder utama (timpa)
- requirements.txt -> folder utama (timpa)
- agent/orchestrator.py -> folder agent (timpa)
- agent/tools.py -> folder agent (timpa)
- services/ollama_service.py -> folder services (file baru)
- Salin isi .env.ollama.example ke file .env di folder utama.

Jangan hapus file lain. Folder data/, utils/, templates/, static/, dan
services/knowledge_service.py tetap diperlukan.

Setelah menyalin:
1. Pastikan Ollama berjalan dan `ollama list` menampilkan qwen2.5:3b.
2. Aktifkan virtual environment project.
3. Jalankan `pip install -r requirements.txt`.
4. Jalankan `python app.py`.

Gemini tidak lagi dipakai oleh orchestrator baru. File gemini_service.py
boleh dibiarkan dulu, tetapi tidak akan di-import.
