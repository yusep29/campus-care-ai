# Diagram Arsitektur

```mermaid
flowchart TD
  U[Mahasiswa] --> UI[Web Chat: HTML/CSS/JS]
  UI --> API[Flask API]
  API --> AO[Agent Orchestrator]
  AO <--> LLM[Gemini LLM + Function Calling]
  AO --> RAG[Knowledge Retrieval: TF-IDF]
  RAG --> KB[(knowledge_base.json)]
  AO --> T[Python Tools]
  T --> DB[(JSON Data: students, schedules, payments, tickets)]
  AO --> LOG[Tool Activity Log]
  API --> UI
  STAFF[Staf Akademik / IT] -. tindak lanjut manual .-> DB
```

# Agent Workflow

```mermaid
flowchart TD
  A[Mahasiswa mengirim pesan] --> B[Backend memeriksa ID demo]
  B --> C[Agent menerima pesan + konteks knowledge]
  C --> D[Gemini memahami intent]
  D --> E{Perlu tool?}
  E -->|Tidak| F[Susun jawaban berbasis knowledge]
  E -->|Ya| G[Pilih function]
  G --> H[Backend validasi dan eksekusi tool]
  H --> I[Kirim hasil tool ke Gemini]
  I --> J[Verifikasi dan susun jawaban]
  F --> K[Respons ke mahasiswa]
  J --> K
```

# Sequence Diagram

```mermaid
sequenceDiagram
  participant S as Student
  participant UI as Web UI
  participant API as Flask
  participant A as Agent
  participant G as Gemini
  participant T as Tool
  participant D as JSON Data
  S->>UI: Kirim pertanyaan
  UI->>API: POST /api/chat
  API->>A: message + student_id
  A->>G: Prompt + function declarations
  G-->>A: Function call (mis. check_payment)
  A->>T: Eksekusi tool
  T->>D: Baca payments.json
  D-->>T: Status pembayaran
  T-->>A: Hasil tool
  A->>G: Function response
  G-->>A: Jawaban akhir
  A-->>API: reply + tool_log
  API-->>UI: JSON response
  UI-->>S: Tampilkan jawaban
```

# Conversation Flow: IT Helpdesk

```mermaid
flowchart TD
  A[Mahasiswa melaporkan kendala] --> B[AI meminta detail yang kurang]
  B --> C[AI merangkum masalah]
  C --> D{Mahasiswa setuju membuat tiket?}
  D -->|Tidak| E[Batalkan]
  D -->|Ya| F[Backend membuat tiket]
  F --> G[Tampilkan nomor tiket]
  G --> H[Staf IT menindaklanjuti]
```
