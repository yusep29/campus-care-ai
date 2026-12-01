# Matriks Izin Tindakan

| Tindakan | Level kontrol | Implementasi prototype |
|---|---|---|
| Baca FAQ/kalender akademik | Otomatis | Retrieval knowledge base |
| Cek jadwal mahasiswa | Setelah identitas sesi demo | Tool `check_schedule` |
| Cek pembayaran | Setelah identitas sesi demo | Tool `check_payment` |
| Buat tiket IT | Setelah detail cukup dan persetujuan dalam alur demo | Tool `create_ticket` |
| Ajukan perubahan KRS | Konfirmasi mahasiswa | Konsep alur; belum terintegrasi penuh |
| Menyetujui perubahan KRS | Staf manusia | Di luar kewenangan AI |

Prinsip: least privilege, data minimization, backend authorization, explicit confirmation, auditability. Dropdown ID mahasiswa adalah simulasi identitas, bukan autentikasi aman.
