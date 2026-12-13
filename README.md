# 🏛️ Sahabat Try Out CPNS 2026 — Multi-Role UI, Auth & Sistem CAT BKN

Platform simulasi ujian CPNS berbasis **Computer Assisted Test (CAT)** sesuai regulasi **Keputusan Menteri PANRB Nomor 674 Tahun 2026**.

## ✨ Fitur Utama
1. **Multi-Role UI & Autentikasi Persisten:** UI Umum, UI Login & Registrasi Member (SHA-256 Hashing), Member Gratis, Premium SKD, Premium SKB, Member Gold (SKD+SKB), Panel Operator, dan Simulasi CAT BKN.
2. **Standar CAT BKN & Pengacakan Anti-Kerja Sama:** Urutan butir soal dan posisi opsi jawaban A–E diacak unik per sesi peserta.
3. **Database Persisten Lengkap:** Registrasi peserta baru, unggah soal massal Excel/CSV, perubahan data operator, hingga rincian skor & jawaban ujian tersimpan permanen di SQLite (`data_persistent/sahabat_cpns_2026.db`).

## 🚀 Cara Deploy ke Streamlit Cloud (Gratis)
1. Unggah seluruh isi folder `01_Siap_Upload_Github_Streamlit` ke repositori GitHub Anda.
2. Buka [share.streamlit.io](https://share.streamlit.io) dan hubungkan repositori GitHub tersebut.
3. Pilih Main file path: `app.py`, lalu klik **Deploy**.
