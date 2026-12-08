import os  # Mengelola sistem berkas dan jalur direktori aplikasi web
import re  # Melakukan validasi format alamat email menggunakan ekspresi reguler
import hmac  # Melakukan perbandingan kata sandi aman tahan timing-attack
import html  # Menyediakan sanitasi HTML untuk mencegah injeksi skrip XSS
import json  # Mengurai kamus bobot skor opsi A-E dari string JSON
import time  # Mengatur pengukuran waktu eksekusi sesi ujian
import uuid  # Membangkitkan identitas unik setiap transaksi notifikasi pendaftaran
import fcntl  # Mengelola penguncian berkas (file-locking) multi-user bersamaan pada Linux/Cloud
import random  # Menyediakan pengacakan butir soal dan opsi jawaban secara terisolasi
import hashlib  # Menghasilkan seed deterministik SHA-256 berbasis email peserta
import smtplib  # Mengirimkan notifikasi email otomatis ke administrator sistem
from datetime import datetime, timedelta  # Menghitung durasi hitung mundur ruang ujian CAT BKN
from email.mime.text import MIMEText  # Menyusun isi teks pesan notifikasi email
from email.mime.multipart import MIMEMultipart  # Menyusun amplop standar email MIME
from io import BytesIO  # Menyediakan buffer memori untuk ekspor unduhan Excel templat soal

import numpy as np  # Mengelola array numerik untuk grafik visualisasi hasil ujian
import pandas as pd  # Mengelola pembacaan, penyaringan, dan penyimpanan data CSV
import matplotlib.pyplot as plt  # Merender grafik analisis dashboard & hasil ujian
import streamlit as st  # Kerangka kerja utama antarmuka aplikasi web interaktif

st.set_page_config(  # Mengatur konfigurasi halaman web Streamlit pada pemuatan awal
    page_title="SAHABAT TRY OUT CPNS (SKD) — Standar Resmi CAT BKN",  # Judul pada tab peramban
    page_icon="🏛️",  # Ikon resmi aplikasi pada tab peramban
    layout="wide",  # Menggunakan tata letak layar lebar responsif
    initial_sidebar_state="collapsed"  # Melipat bilah samping secara bawaan agar layar fokus
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # Menentukan direktori akar tempat app.py berada
IMG_DIR = os.path.join(BASE_DIR, "gambar_soal")  # Menentukan folder gambar pendukung soal figural
os.makedirs(IMG_DIR, exist_ok=True)  # Membuat folder gambar soal apabila belum tersedia

FILE_USERS = os.path.join(BASE_DIR, "db_peserta_cpns.csv")  # Jalur berkas database akun peserta
FILE_SOAL = os.path.join(BASE_DIR, "db_bank_soal_skd.csv")  # Jalur berkas database bank soal 330 butir
FILE_HASIL = os.path.join(BASE_DIR, "db_hasil_tryout.csv")  # Jalur berkas database riwayat skor ujian
FILE_INFO = os.path.join(BASE_DIR, "db_pengumuman_materi.csv")  # Jalur berkas database pengumuman & materi
FILE_NOTIF = os.path.join(BASE_DIR, "db_notifikasi_admin.csv")  # Jalur berkas database log notifikasi admin
FILE_AUDIT_SEC = os.path.join(BASE_DIR, "db_security_audit.csv")  # Jalur berkas database log audit keamanan
FILE_SESI_AKTIF = os.path.join(BASE_DIR, "db_sesi_aktif_user.csv")  # Jalur berkas pengunci 1 User = 1 Sesi Aktif

ADMIN_EMAIL_UTAMA = "idihermansyah@lembahdempo.ac.id"  # Alamat email resmi Administrator utama
KODE_AKSES_ADMIN = "Ped2nncdba"  # Kata sandi otorisasi masuk Workspace Pengelola Admin & Operator
KUNCI_INTEGRITAS_SKOR = "SAHABAT_CPNS_BKN_INTEGRITY_2026"  # Kunci rahasia tanda tangan digital SHA-256 skor ujian
SKOR_MAKS_BKN = {"TWK": 150, "TIU": 175, "TKP": 225, "TOTAL": 550}  # Skor maksimum teoritis SKD BKN

KONFIG_PAKET = {  # Kamus konfigurasi 10 pilihan paket Try Out (4 Gratis & 6 Premium)
    "Gratis_1_Gabungan_10": {  # Pilihan 1 akun gratis: 10 soal campuran tiga subtes
        "Label": "Gratis — Pilihan 1: 10 Soal Gabungan (TWK, TIU, & TKP)",  # Label tampilan antarmuka
        "Tier": "Gratis",  # Tier akun gratis
        "Komposisi": {"TWK": 3, "TIU": 3, "TKP": 4},  # Proporsi 3 TWK + 3 TIU + 4 TKP
        "Total_Soal": 10,  # Jumlah butir soal
        "Biaya": "Rp 0 (Gratis)"  # Biaya gratis
    },
    "Gratis_2_TWK_10": {  # Pilihan 2 akun gratis: 10 soal khusus TWK
        "Label": "Gratis — Pilihan 2: 10 Soal Khusus TWK",  # Label tampilan antarmuka
        "Tier": "Gratis",  # Tier akun gratis
        "Komposisi": {"TWK": 10, "TIU": 0, "TKP": 0},  # 10 soal TWK
        "Total_Soal": 10,  # Jumlah butir soal
        "Biaya": "Rp 0 (Gratis)"  # Biaya gratis
    },
    "Gratis_3_TIU_10": {  # Pilihan 3 akun gratis: 10 soal khusus TIU
        "Label": "Gratis — Pilihan 3: 10 Soal Khusus TIU",  # Label tampilan antarmuka
        "Tier": "Gratis",  # Tier akun gratis
        "Komposisi": {"TWK": 0, "TIU": 10, "TKP": 0},  # 10 soal TIU
        "Total_Soal": 10,  # Jumlah butir soal
        "Biaya": "Rp 0 (Gratis)"  # Biaya gratis
    },
    "Gratis_4_TKP_10": {  # Pilihan 4 akun gratis: 10 soal khusus TKP
        "Label": "Gratis — Pilihan 4: 10 Soal Khusus TKP",  # Label tampilan antarmuka
        "Tier": "Gratis",  # Tier akun gratis
        "Komposisi": {"TWK": 0, "TIU": 0, "TKP": 10},  # 10 soal TKP
        "Total_Soal": 10,  # Jumlah butir soal
        "Biaya": "Rp 0 (Gratis)"  # Biaya gratis
    },
    "Premium_1_Mudah_110": {  # Pilihan 1 akun premium: 110 soal tingkat Mudah (TWK, TIU, dan TKP)
        "Label": "Premium — Pilihan 1: 110 Soal TINGKAT MUDAH (TWK, TIU, dan TKP)",  # Label antarmuka
        "Tier": "Premium",  # Tier premium
        "Komposisi": {"TWK": 30, "TIU": 35, "TKP": 45},  # Komposisi resmi 110 soal BKN
        "Filter_Kesulitan": "Mudah",  # Filter tingkat kesulitan Mudah
        "Total_Soal": 110,  # Total 110 soal
        "Biaya": "Rp 20.000"  # Biaya kontribusi
    },
    "Premium_2_Sedang_110": {  # Pilihan 2 akun premium: 110 soal tingkat Sedang (TWK, TIU, dan TKP)
        "Label": "Premium — Pilihan 2: 110 Soal TINGKAT SEDANG (TWK, TIU, dan TKP)",  # Label antarmuka
        "Tier": "Premium",  # Tier premium
        "Komposisi": {"TWK": 30, "TIU": 35, "TKP": 45},  # Komposisi resmi 110 soal BKN
        "Filter_Kesulitan": "Sedang",  # Filter tingkat kesulitan Sedang
        "Total_Soal": 110,  # Total 110 soal
        "Biaya": "Rp 20.000"  # Biaya kontribusi
    },
    "Premium_3_HOTS_110": {  # Pilihan 3 akun premium: 110 soal tingkat HOTS (TWK, TIU, dan TKP)
        "Label": "Premium — Pilihan 3: 110 Soal TINGKAT HOTS (TWK, TIU, dan TKP)",  # Label antarmuka
        "Tier": "Premium",  # Tier premium
        "Komposisi": {"TWK": 30, "TIU": 35, "TKP": 45},  # Komposisi resmi 110 soal BKN
        "Filter_Kesulitan": "HOTS",  # Filter tingkat kesulitan HOTS
        "Total_Soal": 110,  # Total 110 soal
        "Biaya": "Rp 20.000"  # Biaya kontribusi
    },
    "Premium_4_TWK_110": {  # Pilihan 4 akun premium: 110 soal khusus TWK
        "Label": "Premium — Pilihan 4: 110 Soal TWK",  # Label antarmuka
        "Tier": "Premium",  # Tier premium
        "Komposisi": {"TWK": 110, "TIU": 0, "TKP": 0},  # 110 soal TWK
        "Total_Soal": 110,  # Total 110 soal
        "Biaya": "Rp 20.000"  # Biaya kontribusi
    },
    "Premium_5_TIU_110": {  # Pilihan 5 akun premium: 110 soal khusus TIU
        "Label": "Premium — Pilihan 5: 110 Soal TIU",  # Label antarmuka
        "Tier": "Premium",  # Tier premium
        "Komposisi": {"TWK": 0, "TIU": 110, "TKP": 0},  # 110 soal TIU
        "Total_Soal": 110,  # Total 110 soal
        "Biaya": "Rp 20.000"  # Biaya kontribusi
    },
    "Premium_6_TKP_110": {  # Pilihan 6 akun premium: 110 soal khusus TKP
        "Label": "Premium — Pilihan 6: 110 Soal TKP",  # Label antarmuka
        "Tier": "Premium",  # Tier premium
        "Komposisi": {"TWK": 0, "TIU": 0, "TKP": 110},  # 110 soal TKP
        "Total_Soal": 110,  # Total 110 soal
        "Biaya": "Rp 20.000"  # Biaya kontribusi
    }
}

def samarkan_email(email_str):  # Fungsi penyamaran alamat email pada tampilan publik
    teks = str(email_str).strip()  # Membersihkan spasi berlebih
    if "@" not in teks:  # Validasi keberadaan karakter pemisah domain
        return "***"  # Mengembalikan tanda samaran
    nama, domain = teks.split("@", 1)  # Memisahkan nama pengguna dan domain
    prefix = nama[:2] if len(nama) >= 2 else nama[:1]  # Mengambil dua huruf awal
    return f"{prefix}***@{domain}"  # Mengembalikan alamat email yang sudah disamarkan

def sanitasi_teks_aman(teks_in, max_len=2000):  # Fungsi sanitasi Anti-XSS & Anti-CSV Formula Injection
    bersih = str(teks_in or "").strip()[:max_len]  # Potong panjang maksimum & bersihkan spasi
    bersih = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", bersih)  # Hapus karakter kontrol berbahaya
    if bersih.startswith(("=", "+", "-", "@", "\t", "\r")):  # Cegah CSV Formula Injection pada Excel
        bersih = "'" + bersih  # Tambahkan tanda kutip tunggal pelindung rumus
    return bersih

def buat_tanda_tangan_skor(email, paket, twk, tiu, tkp, total):  # Fungsi hash SHA-256 integritas nilai ujian
    payload = f"{str(email).lower()}|{paket}|{int(twk)}|{int(tiu)}|{int(tkp)}|{int(total)}|{KUNCI_INTEGRITAS_SKOR}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16].upper()

def simpan_csv_multiuser_aman(df_target, path_file):  # Penulisan CSV atomik + file lock agar aman saat banyak user bersamaan
    lock_path = f"{path_file}.lock"  # Berkas pengunci sementara per tabel
    tmp_path = f"{path_file}.{uuid.uuid4().hex[:8]}.tmp"  # Berkas sementara unik per sesi pengguna
    with open(lock_path, "w", encoding="utf-8") as f_lock:  # Membuka kunci eksklusif lintas sesi
        fcntl.flock(f_lock.fileno(), fcntl.LOCK_EX)  # Mengunci antrean tulis agar tidak saling menimpa
        try:
            df_target.to_csv(tmp_path, index=False)  # Menulis data ke berkas sementara terlebih dahulu
            os.replace(tmp_path, path_file)  # Mengganti berkas utama secara atomik dalam satu operasi OS
        finally:
            if os.path.exists(tmp_path):  # Membersihkan sisa berkas sementara jika terjadi gangguan
                os.remove(tmp_path)
            fcntl.flock(f_lock.fileno(), fcntl.LOCK_UN)  # Melepaskan kunci agar user berikutnya segera diproses

@st.cache_data(ttl=2, show_spinner=False)  # Cache singkat 2 detik agar sinkronisasi real-time antar-user tetap responsif
def muat_csv_cached(path_file, mtime_val, kolom_default):  # Fungsi pembaca CSV berbasis timestamp modifikasi
    if os.path.exists(path_file):  # Mengecek keberadaan berkas di disk
        try:  # Blok pembacaan aman dengan paksa kolom teks sebagai string
            df_tmp = pd.read_csv(
                path_file,
                dtype={"No_HP": str, "User_ID": str, "Kode_Soal": str, "ID_Notif": str, "ID_Info": str, "ID_Hasil": str}
            )
            if "No_HP" in df_tmp.columns:  # Membersihkan sufiks .0 bila CSV lama pernah tersimpan sebagai float
                df_tmp["No_HP"] = df_tmp["No_HP"].fillna("").astype(str).str.replace(r"\.0$", "", regex=True)
            return df_tmp
        except Exception:  # Menangkap error pembacaan sementara
            pass  # Lanjut ke fallback DataFrame kosong
    return pd.DataFrame(columns=kolom_default)  # Mengembalikan DataFrame kosong berstruktur jika berkas belum ada

def muat_csv_aman(path_file, kolom_default):  # Fungsi pembungkus pembacaan CSV yang aman dan cepat
    mtime_val = os.path.getmtime(path_file) if os.path.exists(path_file) else 0.0  # Mengambil waktu modifikasi file
    return muat_csv_cached(path_file, mtime_val, kolom_default).copy()  # Mengembalikan salinan DataFrame dari cache

def catat_audit_keamanan(kategori_event, aktor, detail_aktivitas, status="INFO"):  # Pencatat jejak audit keamanan
    df_sec = muat_csv_aman(FILE_AUDIT_SEC, ["ID_Audit", "Waktu", "Kategori_Event", "Aktor", "Detail_Aktivitas", "Status"])
    baris_sec = pd.DataFrame([{
        "ID_Audit": f"SEC-{uuid.uuid4().hex[:6].upper()}",
        "Waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Kategori_Event": sanitasi_teks_aman(kategori_event, 80),
        "Aktor": sanitasi_teks_aman(aktor, 120),
        "Detail_Aktivitas": sanitasi_teks_aman(detail_aktivitas, 300),
        "Status": sanitasi_teks_aman(status, 40)
    }])
    simpan_csv_multiuser_aman(pd.concat([df_sec, baris_sec], ignore_index=True).tail(500), FILE_AUDIT_SEC)

def kelola_kunci_sesi_tunggal(email_user, token_sesi, aksi="klaim", paksa=False):  # Mengunci 1 akun user hanya boleh aktif di 1 sesi/perangkat
    email_k = str(email_user).strip().lower()  # Normalisasi alamat email sebagai kunci akun
    skrg = datetime.now()  # Stempel waktu saat ini
    df_s = muat_csv_aman(FILE_SESI_AKTIF, ["Email", "Session_Token", "Heartbeat_Terakhir"])  # Muat tabel sesi aktif
    if len(df_s) > 0:  # Bersihkan sesi lama yang sudah tidak mengirim heartbeat lebih dari 2 menit (kedaluwarsa)
        df_s["Heartbeat_DT"] = pd.to_datetime(df_s["Heartbeat_Terakhir"], errors="coerce")
        df_s = df_s[(skrg - df_s["Heartbeat_DT"]).dt.total_seconds().fillna(999) < 120].drop(columns=["Heartbeat_DT"])

    if aksi == "lepas":  # Melepaskan kunci sesi saat user menekan tombol Keluar Sesi
        df_s = df_s[df_s["Email"].astype(str).str.lower() != email_k].copy()
        simpan_csv_multiuser_aman(df_s, FILE_SESI_AKTIF)
        return True, "Sesi dilepaskan"

    ada = df_s[df_s["Email"].astype(str).str.lower() == email_k]  # Periksa apakah akun sedang aktif di perangkat/tab lain
    if len(ada) > 0:
        token_lama = str(ada.iloc[0]["Session_Token"])
        if token_lama != str(token_sesi) and not paksa:  # Tolak jika sedang dipakai sesi lain & tidak dipaksa ambil alih
            return False, "Akun email ini sedang aktif digunakan pada perangkat atau tab lain (Kebijakan 1 User = 1 Sesi Aktif)."

    df_s = df_s[df_s["Email"].astype(str).str.lower() != email_k].copy()  # Perbarui atau klaim sesi tunggal
    baris_sesi = pd.DataFrame([{
        "Email": email_k,
        "Session_Token": str(token_sesi),
        "Heartbeat_Terakhir": skrg.strftime("%Y-%m-%d %H:%M:%S")
    }])
    simpan_csv_multiuser_aman(pd.concat([df_s, baris_sesi], ignore_index=True), FILE_SESI_AKTIF)
    return True, "Sesi tunggal aktif"

def pastikan_data_awal():  # Fungsi menjamin seluruh 7 basis data CSV tersedia saat aplikasi dijalankan mandiri
    if not os.path.exists(FILE_USERS):  # Membuat akun contoh awal jika db_peserta_cpns.csv belum ada
        pd.DataFrame([  # Data 2 peserta bawaan awal
            {"User_ID": "USR-001", "Nama": "Andi Pratama, S.Kom.", "Email": "andi.pratama@gmail.com", "No_HP": "081278901122",
             "Instansi_Tujuan": "Kementerian Keuangan", "Kategori_Pelamar": "Umum (100 Menit)", "Durasi_Menit": 100,
             "Tier_Akun": "Premium", "Paket_Aktif": "Premium_1_Mudah_110", "Status_Verifikasi": "Terverifikasi", "Waktu_Daftar": "2026-12-01 08:15:00"},
            {"User_ID": "USR-002", "Nama": "Siti Rahmawati, S.Pd.", "Email": "siti.rahma@gmail.com", "No_HP": "085267112233",
             "Instansi_Tujuan": "Kementerian Pendidikan", "Kategori_Pelamar": "Umum (100 Menit)", "Durasi_Menit": 100,
             "Tier_Akun": "Gratis", "Paket_Aktif": "Gratis_1_Gabungan_10", "Status_Verifikasi": "Terverifikasi", "Waktu_Daftar": "2026-12-01 09:20:00"}
        ]).to_csv(FILE_USERS, index=False)  # Menyimpan ke CSV

    if not os.path.exists(FILE_SOAL):  # Membuat 330 butir bank soal awal apabila dijalankan mandiri di Streamlit Cloud
        templates = {  # Kamus templat soal cadangan
            "TWK": ("Nasionalisme & Integritas", "Makna persatuan bangsa Indonesia sesuai sila ke-3 Pancasila adalah...",
                    {"A": "Mengutamakan persatuan bangsa di atas golongan", "B": "Membatasi kerja sama antar daerah", "C": "Menyeragamkan adat istiadat", "D": "Mengutamakan kelompok pribadi", "E": "Menolak budaya luar"},
                    "A", {"A": 5, "B": 0, "C": 0, "D": 0, "E": 0}, "Sila ke-3 Pancasila menempatkan persatuan dan kesatuan bangsa di atas kepentingan golongan."),
            "TIU": ("Kemampuan Numerik & Logika", "Tentukan bilangan lanjutan dari deret: 4, 7, 13, 25, 49, ...",
                    {"A": "85", "B": "97", "C": "98", "D": "101", "E": "95"},
                    "B", {"A": 0, "B": 5, "C": 0, "D": 0, "E": 0}, "Selisih berlipat dua (+3, +6, +12, +24, +48), sehingga 49 + 48 = 97."),
            "TKP": ("Pelayanan Publik", "Seorang warga lansia datang menjelang loket tutup dengan berkas kurang satu lembar fotokopi. Sikap Anda adalah...",
                    {"A": "Membantu memfotokopikan berkas yang kurang dan segera memproses layanannya",
                     "B": "Meminta warga mencari fotokopi di luar kantor terlebih dahulu",
                     "C": "Menerima berkas namun menjanjikan proses minggu depan",
                     "D": "Menolak melayani karena jam loket sudah berakhir",
                     "E": "Menyuruh warga kembali esok hari"},
                    "A", {"A": 5, "B": 4, "C": 3, "D": 1, "E": 2}, "Pelayanan publik prima mengutamakan empati dan solusi cepat bagi masyarakat.")
        }
        rows = []  # Penampung 330 baris soal
        tingkat_arr = ["Mudah", "Sedang", "HOTS"]  # Sebaran merata tingkat kesulitan soal
        for sub in ["TWK", "TIU", "TKP"]:  # Iterasi 3 subtes
            topik, stem, opsi, knc, skr, pmb = templates[sub]  # Ekstrak templat
            for i in range(1, 111):  # 110 soal per subtes
                rows.append({  # Tambah rekaman soal
                    "Kode_Soal": f"{sub}-{i:03d}", "Subtes": sub, "Topik": topik, "Tingkat_Kesulitan": tingkat_arr[(i - 1) % 3],
                    "Pertanyaan": f"[Standar BKN #{i:03d}] {stem}",
                    "Opsi_A": opsi["A"], "Opsi_B": opsi["B"], "Opsi_C": opsi["C"], "Opsi_D": opsi["D"], "Opsi_E": opsi["E"],
                    "Kunci_Jawaban": knc, "Skor_A": skr["A"], "Skor_B": skr["B"], "Skor_C": skr["C"], "Skor_D": skr["D"], "Skor_E": skr["E"],
                    "Skor_Opsi_JSON": json.dumps(skr), "Pembahasan": pmb, "Gambar_Path": ""
                })
        pd.DataFrame(rows).to_csv(FILE_SOAL, index=False)  # Simpan ke CSV

    if not os.path.exists(FILE_INFO):  # Membuat pengumuman perdana dengan penulis resmi "SAHABAT CPNS"
        pd.DataFrame([  # Data pengumuman perdana
            {"ID_Info": "INF-001", "Kategori": "Pengumuman Resmi", "Judul": "Simulasi SKD Resmi Mengacu Standar CAT BKN (110 Soal)",
             "Konten": "Komposisi resmi 30 TWK, 35 TIU, dan 45 TKP dengan durasi 100 menit (Umum) dan 130 menit (Penyandang Disabilitas Sensorik Netra).",
             "Penulis": "SAHABAT CPNS", "Tanggal": "2026-12-01"}
        ]).to_csv(FILE_INFO, index=False)  # Simpan ke CSV

    if not os.path.exists(FILE_HASIL):  # Membuat header file hasil ujian jika belum tersedia
        pd.DataFrame(columns=["ID_Hasil", "Waktu_Selesai", "Nama", "Email", "Instansi_Tujuan", "Paket_Ujian", "Total_Soal",
                              "Skor_TWK", "Skor_TIU", "Skor_TKP", "Skor_Total", "Skor_Maks", "Durasi_Detik", "Status_Kelulusan"]).to_csv(FILE_HASIL, index=False)  # Simpan header CSV

    if not os.path.exists(FILE_NOTIF):  # Membuat header file log notifikasi admin jika belum tersedia
        pd.DataFrame(columns=["ID_Notif", "Waktu", "Tujuan_Email", "Nama_Peserta", "Email_Peserta", "Kategori_Pelamar", "Paket", "Status_Pengiriman"]).to_csv(FILE_NOTIF, index=False)  # Simpan header CSV

    if not os.path.exists(FILE_AUDIT_SEC):  # Membuat header file log audit keamanan jika belum tersedia
        pd.DataFrame(columns=["ID_Audit", "Waktu", "Kategori_Event", "Aktor", "Detail_Aktivitas", "Status"]).to_csv(FILE_AUDIT_SEC, index=False)

    if not os.path.exists(FILE_SESI_AKTIF):  # Membuat header pengunci 1 User = 1 Sesi Aktif jika belum tersedia
        pd.DataFrame(columns=["Email", "Session_Token", "Heartbeat_Terakhir"]).to_csv(FILE_SESI_AKTIF, index=False)

pastikan_data_awal()  # Menjalankan verifikasi ketersediaan 7 file basis data CSV

def kirim_notifikasi_pendaftaran(nama, email, no_hp, kategori_pelamar, paket_kode):  # Mengirim & mencatat notifikasi pendaftaran
    waktu_skrg = datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # Waktu transaksi
    status = "Tercatat di Kotak Masuk Admin & Antrean SMTP"  # Status cadangan offline
    smtp_u = os.environ.get("SMTP_USER", "")  # Kredensial SMTP opsional
    smtp_p = os.environ.get("SMTP_PASS", "")  # Sandi SMTP opsional
    if smtp_u and smtp_p:  # Jika kredensial SMTP aktif, kirimkan email langsung ke ADMIN_EMAIL_UTAMA
        try:  # Blok pengiriman email SMTP SSL
            msg = MIMEMultipart()  # Objek pesan MIME
            msg["From"] = smtp_u  # Pengirim
            msg["To"] = ADMIN_EMAIL_UTAMA  # Penerima Admin
            msg["Subject"] = f"[SAHABAT CPNS] Registrasi Baru: {nama}"  # Subjek email
            msg.attach(MIMEText(f"Peserta baru terdaftar: {nama} ({email}) | Paket: {paket_kode}", "plain"))  # Isi pesan
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=5) as srv:  # Koneksi SMTP Gmail SSL
                srv.login(smtp_u, smtp_p)  # Autentikasi SMTP
                srv.send_message(msg)  # Kirim email
            status = f"Terkirim ke {ADMIN_EMAIL_UTAMA}"  # Status sukses
        except Exception:  # Penanganan error jaringan
            status = "Tercatat di Kotak Masuk Admin (SMTP Offline)"  # Status fallback aman

    df_n = muat_csv_aman(FILE_NOTIF, ["ID_Notif", "Waktu", "Tujuan_Email", "Nama_Peserta", "Email_Peserta", "Kategori_Pelamar", "Paket", "Status_Pengiriman"])  # Muat log notifikasi
    baru = pd.DataFrame([{  # Menyimpan catatan notifikasi ke log Panel Admin
        "ID_Notif": f"NTF-{uuid.uuid4().hex[:6].upper()}",  # ID unik notifikasi
        "Waktu": waktu_skrg,  # Waktu pendaftaran
        "Tujuan_Email": ADMIN_EMAIL_UTAMA,  # Email Admin tujuan
        "Nama_Peserta": nama,  # Nama peserta baru
        "Email_Peserta": samarkan_email(email),  # Email tersamar
        "Kategori_Pelamar": kategori_pelamar,  # Kategori durasi pelamar
        "Paket": paket_kode,  # Kode paket dipilih
        "Status_Pengiriman": status  # Status pengiriman
    }])
    simpan_csv_multiuser_aman(pd.concat([df_n, baru], ignore_index=True), FILE_NOTIF)  # Simpan atomik multi-user

def acak_soal_unik(df_bank, email_user, kode_paket, sesi=1):  # Mengacak soal & posisi opsi A-E secara unik per peserta
    konfig = KONFIG_PAKET.get(kode_paket, KONFIG_PAKET["Gratis_1_Gabungan_10"])  # Mengambil spesifikasi paket
    komposisi = konfig["Komposisi"]  # Mendapatkan kuota TWK, TIU, dan TKP
    filter_kesulitan = konfig.get("Filter_Kesulitan", None)  # Mengambil filter tingkat kesulitan jika paket menetapkan level
    seed_str = f"{str(email_user).strip().lower()}::{kode_paket}::SESI_{sesi}"  # Membentuk seed deterministik unik per email
    seed_int = int(hashlib.sha256(seed_str.encode("utf-8")).hexdigest()[:12], 16)  # Konversi hash SHA-256 ke integer
    rng = random.Random(seed_int)  # Inisialisasi PRNG terisolasi untuk peserta

    hasil_soal = []  # Daftar penampung soal siap ujian
    for sub in ["TWK", "TIU", "TKP"]:  # Iterasi ketiga subtes secara berurutan
        butuh = komposisi.get(sub, 0)  # Jumlah soal yang dibutuhkan untuk subtes ini
        if butuh <= 0:  # Lewati jika kuota nol
            continue  # Lanjut subtes berikutnya
        df_sub_all = df_bank[df_bank["Subtes"] == sub]  # Menyaring kandidat soal subtes
        if filter_kesulitan and "Tingkat_Kesulitan" in df_sub_all.columns:  # Memprioritaskan tingkat kesulitan sesuai paket
            kand_p = df_sub_all[df_sub_all["Tingkat_Kesulitan"] == filter_kesulitan].to_dict("records")  # Soal prioritas
            kand_c = df_sub_all[df_sub_all["Tingkat_Kesulitan"] != filter_kesulitan].to_dict("records")  # Soal pelengkap
            rng.shuffle(kand_p)  # Acak kandidat prioritas
            rng.shuffle(kand_c)  # Acak kandidat pelengkap
            kandidat = kand_p + kand_c  # Gabungkan daftar soal
        else:  # Tanpa filter tingkat kesulitan khusus
            kandidat = df_sub_all.to_dict("records")  # Mengambil kandidat soal subtes
            rng.shuffle(kandidat)  # Mengacak urutan soal
        terambil = kandidat[:min(butuh, len(kandidat))]  # Mengambil sejumlah kuota paket
        for item in terambil:  # Mengacak urutan opsi jawaban A-E beserta bobot skornya
            skor_asli = json.loads(item["Skor_Opsi_JSON"])  # Parsing kamus bobot opsi
            pasangan = [  # Daftar tuple opsi dan bobotnya
                ("A", item["Opsi_A"], int(skor_asli.get("A", 0))),  # Opsi A
                ("B", item["Opsi_B"], int(skor_asli.get("B", 0))),  # Opsi B
                ("C", item["Opsi_C"], int(skor_asli.get("C", 0))),  # Opsi C
                ("D", item["Opsi_D"], int(skor_asli.get("D", 0))),  # Opsi D
                ("E", item["Opsi_E"], int(skor_asli.get("E", 0))),  # Opsi E
            ]
            rng.shuffle(pasangan)  # Acak urutan opsi
            opsi_tampil, bobot_tampil = {}, {}  # Penampung opsi & bobot baru
            kunci_opt, maks_p = "A", -1  # Pelacak opsi optimal
            for idx, (_, teks_o, nil_o) in enumerate(pasangan):  # Pemetaan ulang A-E
                hrf = ["A", "B", "C", "D", "E"][idx]  # Huruf baru
                opsi_tampil[hrf] = teks_o  # Simpan teks opsi
                bobot_tampil[hrf] = nil_o  # Simpan nilai bobot
                if nil_o > maks_p:  # Cek nilai maksimal
                    maks_p = nil_o  # Perbarui skor maksimal
                    kunci_opt = hrf  # Perbarui kunci optimal
            s_baru = dict(item)  # Salin kamus soal
            s_baru["Opsi_Tampil"] = opsi_tampil  # Simpan opsi teracak
            s_baru["Bobot_Tampil"] = bobot_tampil  # Simpan bobot teracak
            s_baru["Kunci_Tampil"] = kunci_opt  # Simpan kunci teracak
            hasil_soal.append(s_baru)  # Tambahkan ke daftar soal ujian

    for i, s in enumerate(hasil_soal, start=1):  # Memberikan nomor urut 1..N
        s["Nomor_Urut"] = i  # Set nomor urut tampil
    return hasil_soal  # Kembalikan list soal siap ujian

def evaluasi_ujian_bkn(soal_list, jawaban_map, durasi_detik):  # Menghitung skor, kelulusan, dan Diagnosa Akademik Presisi
    skor_sub = {"TWK": 0, "TIU": 0, "TKP": 0}  # Skor per subtes
    maks_sub = {"TWK": 0, "TIU": 0, "TKP": 0}  # Skor maksimal per subtes
    topik_map = {}  # Rekap skor per topik kompetensi
    detail_rows = []  # Rincian evaluasi per butir

    for s in soal_list:  # Iterasi evaluasi setiap nomor soal
        no = s["Nomor_Urut"]  # Nomor urut soal
        sub = s["Subtes"]  # Subtes soal
        tpk = s["Topik"]  # Topik kompetensi
        maks_sub[sub] += 5  # Tambah skor maksimal 5 poin
        jwb = jawaban_map.get(no, "")  # Jawaban peserta
        poin = int(s["Bobot_Tampil"].get(jwb, 0)) if jwb in ["A", "B", "C", "D", "E"] else 0  # Tidak menjawab = 0
        skor_sub[sub] += poin  # Akumulasi skor subtes

        if tpk not in topik_map:  # Inisialisasi topik jika belum ada
            topik_map[tpk] = {"Subtes": sub, "Skor": 0, "Maks": 0}  # Kamus topik
        topik_map[tpk]["Skor"] += poin  # Tambah skor topik
        topik_map[tpk]["Maks"] += 5  # Tambah skor maksimal topik

        detail_rows.append({  # Tambah baris detail butir
            "No": no, "Kode_Soal": s["Kode_Soal"], "Subtes": sub, "Topik": tpk,
            "Jawaban_Anda": jwb if jwb else "Tidak Dijawab (0)",
            "Kunci_Optimal": s["Kunci_Tampil"], "Poin": poin,
            "Pembahasan": s["Pembahasan"]
        })

    tot = skor_sub["TWK"] + skor_sub["TIU"] + skor_sub["TKP"]  # Total skor SKD
    maks_tot = maks_sub["TWK"] + maks_sub["TIU"] + maks_sub["TKP"]  # Skor maksimal paket
    is_paket_110_gab = (maks_sub["TWK"] == 150 and maks_sub["TIU"] == 175 and maks_sub["TKP"] == 225)  # Cek paket gabungan 110
    if is_paket_110_gab:  # Validasi Passing Grade resmi BKN
        lulus = (skor_sub["TWK"] >= 65) and (skor_sub["TIU"] >= 80) and (skor_sub["TKP"] >= 166)  # Ketiga subtes wajib memenuhi PG
    else:  # Validasi paket latihan
        lulus = (tot / max(maks_tot, 1)) >= 0.62  # Ambang proporsional

    status_lulus = "LULUS PASSING GRADE BKN" if lulus else "BELUM MEMENUHI PASSING GRADE"  # Label status kelulusan
    df_tp = pd.DataFrame([  # Tabel capaian per topik kompetensi
        {"Topik": k, "Subtes": v["Subtes"], "Skor": v["Skor"], "Maks": v["Maks"],
         "Persen": round(v["Skor"] / max(v["Maks"], 1) * 100, 1)}
        for k, v in topik_map.items()
    ]).sort_values(by="Persen", ascending=True)  # Urutkan dari topik terlemah

    tempo = round(durasi_detik / max(len(soal_list), 1), 1)  # Rata-rata detik per soal
    topik_lemah = df_tp.iloc[0]["Topik"] if len(df_tp) > 0 else "-"  # Topik terlemah
    persen_lemah = df_tp.iloc[0]["Persen"] if len(df_tp) > 0 else 0  # Persentase topik terlemah
    topik_kuat = df_tp.iloc[-1]["Topik"] if len(df_tp) > 0 else "-"  # Topik terkuat
    persen_kuat = df_tp.iloc[-1]["Persen"] if len(df_tp) > 0 else 0  # Persentase topik terkuat

    selisih_pg = []  # Daftar kekurangan poin terhadap Passing Grade BKN
    if maks_sub["TWK"] == 150 and skor_sub["TWK"] < 65:  # Cek selisih TWK
        selisih_pg.append(f"TWK kurang {65 - skor_sub['TWK']} poin")
    if maks_sub["TIU"] == 175 and skor_sub["TIU"] < 80:  # Cek selisih TIU
        selisih_pg.append(f"TIU kurang {80 - skor_sub['TIU']} poin")
    if maks_sub["TKP"] == 225 and skor_sub["TKP"] < 166:  # Cek selisih TKP
        selisih_pg.append(f"TKP kurang {166 - skor_sub['TKP']} poin")
    catatan_pg = "Seluruh subtes melampaui ambang batas resmi BKN." if not selisih_pg else ("Target penguatan wajib: " + ", ".join(selisih_pg) + ".")

    diagnosa = (  # Narasi Diagnosa Akademik Presisi
        f"Hasil Evaluasi: {status_lulus} ({tot}/{maks_tot} poin). {catatan_pg} "
        f"Tempo pengerjaan Anda {tempo} detik/soal (batas ideal CAT BKN 54.5 detik/soal). "
        f"Kompetensi paling unggul pada '{topik_kuat}' ({persen_kuat}%), sedangkan prioritas latihan utama pada '{topik_lemah}' ({persen_lemah}%)."
    )

    return {  # Kembalikan hasil lengkap evaluasi
        "TWK": skor_sub["TWK"], "TIU": skor_sub["TIU"], "TKP": skor_sub["TKP"],
        "Total": tot, "Maks": maks_tot, "Status": status_lulus,
        "Tempo": tempo, "Topik_Lemah": topik_lemah, "Topik_Kuat": topik_kuat,
        "Diagnosa": diagnosa, "DF_Topik": df_tp, "DF_Detail": pd.DataFrame(detail_rows)
    }

if "portal_mode" not in st.session_state:  # Inisialisasi mode portal (Peserta Umum vs Admin/Operator)
    q_portal = st.query_params.get("portal", "peserta")  # Baca parameter query URL ?portal=...
    st.session_state["portal_mode"] = "admin" if str(q_portal).lower() == "admin" else "peserta"  # Set mode portal
if "admin_terautentikasi" not in st.session_state:  # State autentikasi admin
    st.session_state["admin_terautentikasi"] = False
if "admin_gagal_login" not in st.session_state:  # Penghitung percobaan login gagal (Anti Brute-Force)
    st.session_state["admin_gagal_login"] = 0
if "admin_lockout_sampai" not in st.session_state:  # Stempel waktu penguncian sementara bila gagal 5x
    st.session_state["admin_lockout_sampai"] = None
if "client_session_token" not in st.session_state:  # Token unik per tab/perangkat browser untuk kunci 1 User = 1 Platform
    st.session_state["client_session_token"] = uuid.uuid4().hex[:16]
if "user_aktif" not in st.session_state:  # State sesi peserta aktif
    st.session_state["user_aktif"] = None
if "auto_ke_ruang_ujian" not in st.session_state:  # State pemicu perpindahan tab otomatis ke Ruang Ujian
    st.session_state["auto_ke_ruang_ujian"] = False
if "ujian_sedang_berjalan" not in st.session_state:  # State status ujian aktif
    st.session_state["ujian_sedang_berjalan"] = False
if "soal_ujian_aktif" not in st.session_state:  # State daftar soal sesi aktif
    st.session_state["soal_ujian_aktif"] = []
if "jawaban_ujian" not in st.session_state:  # State kamus jawaban peserta
    st.session_state["jawaban_ujian"] = {}
if "nomor_soal_aktif" not in st.session_state:  # State nomor soal yang sedang dibuka
    st.session_state["nomor_soal_aktif"] = 1
if "waktu_mulai_ujian" not in st.session_state:  # State stempel waktu mulai ujian
    st.session_state["waktu_mulai_ujian"] = None
if "durasi_ujian_detik" not in st.session_state:  # State total detik durasi ujian
    st.session_state["durasi_ujian_detik"] = 6000
if "hasil_ujian_terakhir" not in st.session_state:  # State hasil evaluasi terakhir
    st.session_state["hasil_ujian_terakhir"] = None

is_admin_portal = (st.session_state["portal_mode"] == "admin")  # Flag penentu tampilan portal aktif

st.markdown(f"""
<style>
html, body, [class*="css"] {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
.block-container {{ padding-top: 1.1rem; padding-bottom: 1.5rem; max-width: 1220px; }}
{"section[data-testid='stSidebar'] { display: none !important; }" if not is_admin_portal else ""}
.bkn-banner {{
    background: linear-gradient(125deg, #071e3d 0%, #0b3b60 52%, #1e40af 100%);
    color: #ffffff; padding: 22px 28px; border-radius: 18px;
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-bottom: 4px solid #facc15; margin-bottom: 18px;
    box-shadow: 0 12px 28px -6px rgba(11, 59, 96, 0.24);
}}
.bkn-banner-grid {{
    display: flex; justify-content: space-between; align-items: center;
    flex-wrap: wrap; gap: 16px;
}}
.bkn-badge-pill {{
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(250, 204, 21, 0.16); border: 1px solid rgba(250, 204, 21, 0.45);
    color: #fde047; padding: 4px 12px; border-radius: 999px;
    font-size: 11px; font-weight: 800; letter-spacing: 1px; text-transform: uppercase;
}}
.bkn-main-title {{
    font-size: 25px; font-weight: 800; letter-spacing: -0.3px;
    margin-top: 8px; line-height: 1.25; color: #ffffff;
}}
.bkn-sub-info {{
    display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px;
}}
.bkn-chip {{
    background: rgba(255, 255, 255, 0.10); border: 1px solid rgba(255, 255, 255, 0.18);
    padding: 5px 12px; border-radius: 8px; font-size: 12.5px; color: #f1f5f9; font-weight: 500;
}}
.bkn-emblem-card {{
    background: rgba(255, 255, 255, 0.08); border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 14px; padding: 12px 18px; text-align: center; min-width: 155px;
}}
.admin-banner {{
    background: linear-gradient(125deg, #090d16 0%, #0f172a 52%, #1e293b 100%);
    color: #f8fafc; padding: 22px 28px; border-radius: 18px;
    border: 1px solid rgba(56, 189, 248, 0.22);
    border-bottom: 4px solid #38bdf8; margin-bottom: 18px;
    box-shadow: 0 12px 28px -6px rgba(15, 23, 42, 0.28);
}}
.admin-badge-pill {{
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(56, 189, 248, 0.15); border: 1px solid rgba(56, 189, 248, 0.42);
    color: #7dd3fc; padding: 4px 12px; border-radius: 999px;
    font-size: 11px; font-weight: 800; letter-spacing: 1px; text-transform: uppercase;
}}
.admin-main-title {{
    font-size: 24px; font-weight: 800; letter-spacing: -0.3px;
    margin-top: 8px; line-height: 1.25; color: #ffffff;
}}
.admin-chip {{
    background: rgba(255, 255, 255, 0.07); border: 1px solid rgba(255, 255, 255, 0.14);
    padding: 5px 12px; border-radius: 8px; font-size: 12.5px; color: #e2e8f0; font-weight: 500;
}}
.admin-status-card {{
    background: rgba(56, 189, 248, 0.08); border: 1px solid rgba(56, 189, 248, 0.25);
    border-radius: 14px; padding: 12px 18px; text-align: center; min-width: 165px;
}}
.cat-bkn-topbar {{
    background: #ffffff; border: 1.5px solid #cbd5e1; border-top: 5px solid #0b3b60;
    border-radius: 14px; padding: 14px 18px; margin-bottom: 14px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
}}
.cat-soal-card {{
    background: #ffffff; border: 1.5px solid #cbd5e1; border-left: 5px solid #0b3b60;
    border-radius: 14px; padding: 20px 22px; box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
    margin-bottom: 10px;
}}
.cat-nav-box {{
    background: #f8fafc; border: 1.5px solid #cbd5e1; border-top: 4px solid #0b3b60;
    border-radius: 14px; padding: 12px 14px; margin-bottom: 10px;
}}
.diagnosa-box {{
    background: #eff6ff; border-left: 5px solid #1d4ed8; padding: 14px 18px;
    border-radius: 10px; color: #1e3a8a; font-weight: 500; margin: 10px 0;
}}
div[data-baseweb="tab-list"] {{
    gap: 8px; background: #f1f5f9; padding: 6px; border-radius: 12px;
}}
button[data-baseweb="tab"] {{
    border-radius: 9px !important; font-weight: 700 !important; padding: 8px 14px !important;
}}
</style>
""", unsafe_allow_html=True)

if not is_admin_portal:  # Banner utama Portal User Umum dengan desain profesional & proporsional
    st.markdown("""
    <div class="bkn-banner">
        <div class="bkn-banner-grid">
            <div style="flex: 1; min-width: 280px;">
                <div class="bkn-badge-pill">
                    <span>●</span> SISTEM &amp; ANALITIK AKADEMIK • STANDAR RESMI CAT BKN
                </div>
                <div class="bkn-main-title">
                    🏛️ SAHABAT TRY OUT CPNS (SKD) ONLINE
                </div>
                <div class="bkn-sub-info">
                    <span class="bkn-chip">📋 <b>110 Butir Soal</b> (30 TWK • 35 TIU • 45 TKP)</span>
                    <span class="bkn-chip">⏱️ <b>100 Menit</b> (Umum) &amp; <b>130 Menit</b> (Disabilitas Netra)</span>
                </div>
            </div>
            <div class="bkn-emblem-card">
                <div style="font-size:11px; color:#fde047; font-weight:700; letter-spacing:0.8px; text-transform:uppercase;">Passing Grade BKN</div>
                <div style="font-size:14px; font-weight:800; color:#ffffff; margin-top:4px;">TWK 65 • TIU 80 • TKP 166</div>
                <div style="font-size:11px; color:#cbd5e1; margin-top:3px;">Skor Maksimal: 550 Poin</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
else:  # Banner khusus Workspace Admin & Operator (diakses eksklusif melalui /?portal=admin)
    st.markdown("""
    <div class="admin-banner">
        <div class="bkn-banner-grid">
            <div style="flex: 1; min-width: 280px;">
                <div class="admin-badge-pill">
                    <span>●</span> WORKSPACE PENGELOLA &amp; OPERATOR SISTEM
                </div>
                <div class="admin-main-title">
                    🔐 Panel Pengelolaan Khusus Admin &amp; Operator
                </div>
                <div class="admin-sub-info">
                    <span class="admin-chip">📚 <b>Bank Soal SKD</b> (Bobot TKP 1–5)</span>
                    <span class="admin-chip">👥 <b>Verifikasi Peserta</b></span>
                    <span class="admin-chip">🛡️ <b>Keamanan &amp; Audit Log</b></span>
                </div>
            </div>
            <div class="admin-status-card">
                <div style="font-size:11px; color:#7dd3fc; font-weight:700; letter-spacing:0.8px; text-transform:uppercase;">Otorisasi Sistem</div>
                <div style="font-size:14px; font-weight:800; color:#ffffff; margin-top:4px;">Mode Administrator</div>
                <div style="font-size:11px; color:#94a3b8; margin-top:3px;">SAHABAT CPNS • CAT BKN</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

if not is_admin_portal:  # Portal User Umum menampilkan 5 Tab termasuk Dashboard Eksekutif
    tabs = st.tabs([
        "📊 1. Dashboard & Analitik",
        "📝 2. Registrasi & Login Peserta",
        "🖥️ 3. Ruang Ujian CAT BKN",
        "🏆 4. Peringkat & Analisis User",
        "📢 5. Pengumuman & Materi Ajar"
    ])
else:  # Workspace Pengelola menampilkan 6 Tab Lengkap termasuk Dashboard & Panel Admin
    tabs = st.tabs([
        "📊 1. Dashboard & Analitik",
        "📝 2. Registrasi & Login Peserta",
        "🖥️ 3. Ruang Ujian CAT BKN",
        "🏆 4. Peringkat & Analisis User",
        "📢 5. Pengumuman & Materi Ajar",
        "🔐 6. Panel Khusus Admin & Operator"
    ])

# Keep-Alive & Anti-Idle Heartbeat: Menjaga sesi WebSocket dan kunci 1 User = 1 Platform selalu aktif 24/7
@st.fragment(run_every="25s")
def _heartbeat_keep_alive():
    if st.session_state.get("user_aktif") is not None:  # Perbarui detak jantung kunci sesi tunggal 1 User = 1 Platform
        kelola_kunci_sesi_tunggal(st.session_state["user_aktif"]["Email"], st.session_state["client_session_token"], aksi="klaim", paksa=True)
    st.components.v1.html("""
    <script>
    try { fetch('/_stcore/health', { cache: 'no-store' }); } catch (e) {}
    </script>
    """, height=0)

_heartbeat_keep_alive()

if st.session_state.get("auto_ke_ruang_ujian", False):  # Pengalihan otomatis (auto-redirect) ke Tab 3 Ruang Ujian CAT BKN
    st.session_state["auto_ke_ruang_ujian"] = False  # Reset flag auto-redirect
    st.components.v1.html("""
    <script>
    setTimeout(function() {
        const tabBtns = window.parent.document.querySelectorAll('button[data-baseweb="tab"]');
        if (tabBtns && tabBtns.length > 2) { tabBtns[2].click(); }
    }, 20);
    </script>
    """, height=0)

with tabs[0]:  # TAB 1: DASHBOARD EKSEKUTIF & VISUALISASI DATA KOMPREHENSIF
    st.subheader("📊 Dashboard Eksekutif & Visualisasi Analitik Akademik CAT BKN")
    st.caption("Pemantauan menyeluruh data User terdaftar, kapasitas Bank Soal SKD, tingkat keberhasilan peserta Try Out, serta analisis perbandingan antar-instansi.")

    df_dash_users = muat_csv_aman(FILE_USERS, ["User_ID", "Nama", "Email", "No_HP", "Instansi_Tujuan", "Kategori_Pelamar", "Durasi_Menit", "Tier_Akun", "Paket_Aktif", "Status_Verifikasi", "Waktu_Daftar"])
    if len(df_dash_users) > 0 and "Tier_Akun" in df_dash_users.columns:
        df_dash_users["Tier_Akun"] = df_dash_users["Tier_Akun"].replace({"Berbayar": "Premium"})
    df_dash_soal = muat_csv_aman(FILE_SOAL, ["Kode_Soal", "Subtes", "Topik", "Tingkat_Kesulitan", "Pertanyaan", "Opsi_A", "Opsi_B", "Opsi_C", "Opsi_D", "Opsi_E", "Kunci_Jawaban", "Skor_A", "Skor_B", "Skor_C", "Skor_D", "Skor_E", "Skor_Opsi_JSON", "Pembahasan", "Gambar_Path"])
    df_dash_hasil = muat_csv_aman(FILE_HASIL, ["ID_Hasil", "Waktu_Selesai", "Nama", "Email", "Instansi_Tujuan", "Paket_Ujian", "Total_Soal",
                                               "Skor_TWK", "Skor_TIU", "Skor_TKP", "Skor_Total", "Skor_Maks", "Durasi_Detik", "Status_Kelulusan"])

    df_110_dash = df_dash_hasil[df_dash_hasil["Total_Soal"] == 110].copy() if len(df_dash_hasil) > 0 else pd.DataFrame()
    rerata_skor_110 = df_110_dash["Skor_Total"].mean() if len(df_110_dash) > 0 else 0.0
    persen_lulus_110 = ((df_110_dash["Status_Kelulusan"] == "LULUS PASSING GRADE BKN").mean() * 100) if len(df_110_dash) > 0 else 0.0
    skor_tertinggi_110 = int(df_110_dash["Skor_Total"].max()) if len(df_110_dash) > 0 else 0
    jml_user_gratis = int((df_dash_users["Tier_Akun"] == "Gratis").sum()) if len(df_dash_users) > 0 else 0
    jml_user_premium = int((df_dash_users["Tier_Akun"] == "Premium").sum()) if len(df_dash_users) > 0 else 0
    jml_lulus_all = int((df_dash_hasil["Status_Kelulusan"] == "LULUS PASSING GRADE BKN").sum()) if len(df_dash_hasil) > 0 else 0
    jml_belum_lulus_all = len(df_dash_hasil) - jml_lulus_all

    kd1, kd2, kd3, kd4, kd5 = st.columns(5)  # 5 Kartu KPI Eksekutif Utama
    kd1.metric("👥 Total User Terdaftar", f"{len(df_dash_users):,} User", f"{jml_user_gratis} Gratis • {jml_user_premium} Premium")
    kd2.metric("📚 Total Jumlah Soal", f"{len(df_dash_soal):,} Butir", "TWK • TIU • TKP")
    kd3.metric("🎯 Rerata Skor SKD (110 Soal)", f"{rerata_skor_110:.1f} Poin", "Maksimal 550 Poin")
    kd4.metric("✅ Tingkat Keberhasilan", f"{persen_lulus_110:.1f}%", f"{jml_lulus_all} Lulus • {jml_belum_lulus_all} Belum")
    kd5.metric("🏆 Skor Tertinggi Nasional", f"{skor_tertinggi_110} Poin", f"{len(df_dash_hasil):,} Total Sesi Ujian")

    st.markdown("#### 📌 Informasi Ringkas User, Jumlah Soal, & Tingkat Keberhasilan Peserta")
    ci_u, ci_s, ci_k = st.columns(3)  # 3 Kartu Informasi Terstruktur (User, Jumlah Soal, & Keberhasilan)
    with ci_u:
        with st.container(border=True):
            st.markdown("##### 👥 Informasi Data User")
            jml_umum_u = int((df_dash_users["Durasi_Menit"] == 100).sum()) if len(df_dash_users) > 0 else 0
            jml_dis_u = int((df_dash_users["Durasi_Menit"] == 130).sum()) if len(df_dash_users) > 0 else 0
            jml_ver_u = int((df_dash_users["Status_Verifikasi"] == "Terverifikasi").sum()) if len(df_dash_users) > 0 else 0
            st.write(f"- **Total Peserta Terdaftar:** {len(df_dash_users)} User")
            st.write(f"- **Akun Gratis / Premium:** {jml_user_gratis} / {jml_user_premium} User")
            st.write(f"- **Kategori Umum / Disabilitas:** {jml_umum_u} / {jml_dis_u} User")
            st.write(f"- **Status Terverifikasi:** {jml_ver_u} User Aktif")

    with ci_s:
        with st.container(border=True):
            st.markdown("##### 📚 Informasi Jumlah Soal")
            s_twk = int((df_dash_soal["Subtes"] == "TWK").sum()) if len(df_dash_soal) > 0 else 0
            s_tiu = int((df_dash_soal["Subtes"] == "TIU").sum()) if len(df_dash_soal) > 0 else 0
            s_tkp = int((df_dash_soal["Subtes"] == "TKP").sum()) if len(df_dash_soal) > 0 else 0
            st.write(f"- **Total Bank Soal Aktif:** {len(df_dash_soal)} Butir Soal")
            st.write(f"- **Subtes TWK / TIU / TKP:** {s_twk} / {s_tiu} / {s_tkp} Butir")
            st.write(f"- **Komposisi Ujian BKN:** 30 TWK + 35 TIU + 45 TKP")
            st.write(f"- **Skema Bobot:** TWK/TIU (5/0) • TKP (1–5)")

    with ci_k:
        with st.container(border=True):
            st.markdown("##### 🎯 Informasi Tingkat Keberhasilan")
            persen_all_lulus = (jml_lulus_all / max(len(df_dash_hasil), 1)) * 100 if len(df_dash_hasil) > 0 else 0.0
            st.write(f"- **Keberhasilan Paket 110 Soal:** {persen_lulus_110:.1f}%")
            st.write(f"- **Keberhasilan Keseluruhan Sesi:** {persen_all_lulus:.1f}%")
            st.write(f"- **Peserta Lulus Passing Grade:** {jml_lulus_all} Sesi")
            st.write(f"- **Ambang Batas:** TWK 65 • TIU 80 • TKP 166")

    st.markdown("#### 📈 Grafik User, Jumlah Soal, & Tingkat Keberhasilan Peserta Try Out")
    fig_utama_3, ax_u3 = plt.subplots(1, 3, figsize=(15.0, 4.3), dpi=95)  # 3 Grafik Khusus: User, Jumlah Soal, & Keberhasilan
    fig_utama_3.patch.set_facecolor("#ffffff")

    if len(df_dash_users) > 0:
        kat_user_lbl = ["Total User", "Gratis", "Premium", "Terverifikasi"]
        kat_user_val = [
            len(df_dash_users),
            jml_user_gratis,
            jml_user_premium,
            int((df_dash_users["Status_Verifikasi"] == "Terverifikasi").sum())
        ]
        b_u3a = ax_u3[0].bar(kat_user_lbl, kat_user_val, color=["#0b3b60", "#0284c7", "#d97706", "#16a34a"], width=0.52)
        for b in b_u3a:
            hv = int(b.get_height())
            ax_u3[0].text(b.get_x() + b.get_width()/2, hv + 0.2, f"{hv}", ha="center", fontweight="bold", fontsize=9)
        ax_u3[0].set_ylim(0, max(kat_user_val) + 2)
    ax_u3[0].set_title("Grafik 1: Statistik & Kategori User Terdaftar", fontweight="bold", color="#0b3b60", fontsize=10.5)
    ax_u3[0].set_ylabel("Jumlah User")
    ax_u3[0].spines["top"].set_visible(False)
    ax_u3[0].spines["right"].set_visible(False)

    if len(df_dash_soal) > 0:
        sub_soal_lbl = ["TWK", "TIU", "TKP"]
        sub_soal_val = [
            int((df_dash_soal["Subtes"] == "TWK").sum()),
            int((df_dash_soal["Subtes"] == "TIU").sum()),
            int((df_dash_soal["Subtes"] == "TKP").sum())
        ]
        b_u3b = ax_u3[1].bar(sub_soal_lbl, sub_soal_val, color=["#1d4ed8", "#0f766e", "#b45309"], width=0.48)
        for b in b_u3b:
            hv = int(b.get_height())
            ax_u3[1].text(b.get_x() + b.get_width()/2, hv + 2.5, f"{hv} Soal", ha="center", fontweight="bold", fontsize=9)
        ax_u3[1].set_ylim(0, max(sub_soal_val) + 22)
    ax_u3[1].set_title("Grafik 2: Jumlah Bank Soal per Subtes SKD", fontweight="bold", color="#0b3b60", fontsize=10.5)
    ax_u3[1].set_ylabel("Jumlah Butir Soal")
    ax_u3[1].spines["top"].set_visible(False)
    ax_u3[1].spines["right"].set_visible(False)

    if len(df_110_dash) > 0:
        rate_twk = (df_110_dash["Skor_TWK"] >= 65).mean() * 100
        rate_tiu = (df_110_dash["Skor_TIU"] >= 80).mean() * 100
        rate_tkp = (df_110_dash["Skor_TKP"] >= 166).mean() * 100
        rate_all = (df_110_dash["Status_Kelulusan"] == "LULUS PASSING GRADE BKN").mean() * 100
        lbl_sukses = ["Lulus TWK\n(>=65)", "Lulus TIU\n(>=80)", "Lulus TKP\n(>=166)", "Lulus Total\nPG BKN"]
        val_sukses = [rate_twk, rate_tiu, rate_tkp, rate_all]
        b_u3c = ax_u3[2].bar(lbl_sukses, val_sukses, color=["#2563eb", "#0d9488", "#d97706", "#16a34a"], width=0.52)
        for b in b_u3c:
            hv = b.get_height()
            ax_u3[2].text(b.get_x() + b.get_width()/2, hv + 2, f"{hv:.1f}%", ha="center", fontweight="bold", fontsize=9)
        ax_u3[2].set_ylim(0, 118)
    ax_u3[2].set_title("Grafik 3: Tingkat Keberhasilan Peserta Try Out (%)", fontweight="bold", color="#0b3b60", fontsize=10.5)
    ax_u3[2].set_ylabel("Persentase Kelulusan (%)")
    ax_u3[2].spines["top"].set_visible(False)
    ax_u3[2].spines["right"].set_visible(False)

    plt.tight_layout(pad=1.5)
    st.pyplot(fig_utama_3)
    plt.close(fig_utama_3)

    st.markdown("---")
    if len(df_110_dash) == 0:
        st.info("Belum ada data sesi ujian 110 soal yang terekam untuk divisualisasikan pada Dashboard.")
    else:
        fig_dash, ax_d = plt.subplots(2, 3, figsize=(15.0, 8.6), dpi=95)  # Dashboard 6 Panel Visualisasi Profesional Lanjutan
        fig_dash.patch.set_facecolor("#ffffff")

        sub_names = ["TWK\n(Maks 150)", "TIU\n(Maks 175)", "TKP\n(Maks 225)"]
        rerata_subs = [df_110_dash["Skor_TWK"].mean(), df_110_dash["Skor_TIU"].mean(), df_110_dash["Skor_TKP"].mean()]
        pg_bkn_vals = [65, 80, 166]
        xd = np.arange(3)
        b_d1 = ax_d[0, 0].bar(xd - 0.17, rerata_subs, width=0.34, label="Rerata Peserta", color="#0b3b60")
        b_d2 = ax_d[0, 0].bar(xd + 0.17, pg_bkn_vals, width=0.34, label="Passing Grade BKN", color="#dc2626")
        for b in b_d1:
            ax_d[0, 0].text(b.get_x() + b.get_width()/2, b.get_height() + 3, f"{b.get_height():.1f}", ha="center", fontweight="bold", fontsize=8.5)
        for b in b_d2:
            ax_d[0, 0].text(b.get_x() + b.get_width()/2, b.get_height() + 3, f"{int(b.get_height())}", ha="center", fontweight="bold", fontsize=8.5, color="#b91c1c")
        ax_d[0, 0].set_xticks(xd)
        ax_d[0, 0].set_xticklabels(sub_names, fontsize=8.5)
        ax_d[0, 0].set_ylim(0, 245)
        ax_d[0, 0].set_title("1. Rerata Capaian Subtes vs Passing Grade BKN", fontweight="bold", color="#0b3b60", fontsize=10.5)
        ax_d[0, 0].legend(fontsize=8)
        ax_d[0, 0].spines["top"].set_visible(False)
        ax_d[0, 0].spines["right"].set_visible(False)

        ax_d[0, 1].hist(df_110_dash["Skor_Total"], bins=7, color="#1d4ed8", edgecolor="white", alpha=0.88)
        ax_d[0, 1].axvline(311, color="#dc2626", linestyle="--", linewidth=1.8, label="Batas PG Akumulasi (311)")
        ax_d[0, 1].axvline(rerata_skor_110, color="#16a34a", linestyle="-.", linewidth=1.8, label=f"Rerata ({rerata_skor_110:.1f})")
        ax_d[0, 1].set_title("2. Sebaran Skor Total Peserta (Paket 110 Soal)", fontweight="bold", color="#0b3b60", fontsize=10.5)
        ax_d[0, 1].set_xlabel("Skor Total SKD", fontsize=8.5)
        ax_d[0, 1].set_ylabel("Jumlah Sesi", fontsize=8.5)
        ax_d[0, 1].legend(fontsize=8)
        ax_d[0, 1].spines["top"].set_visible(False)
        ax_d[0, 1].spines["right"].set_visible(False)

        lulus_cnt = df_110_dash["Status_Kelulusan"].value_counts()
        cols_pie = ["#16a34a" if "LULUS PASSING" in k else "#dc2626" for k in lulus_cnt.index]
        wedges, texts, autotexts = ax_d[0, 2].pie(
            lulus_cnt.values, labels=["Lulus PG" if "LULUS PASSING" in k else "Belum Lulus" for k in lulus_cnt.index],
            autopct="%1.1f%%", startangle=135, colors=cols_pie, pctdistance=0.75,
            wedgeprops={"width": 0.45, "edgecolor": "white", "linewidth": 2}
        )
        for at in autotexts:
            at.set_color("white")
            at.set_fontweight("bold")
            at.set_fontsize(8.5)
        ax_d[0, 2].set_title("3. Proporsi Kelulusan Passing Grade BKN", fontweight="bold", color="#0b3b60", fontsize=10.5)

        top_inst = df_110_dash.groupby("Instansi_Tujuan")["Skor_Total"].mean().sort_values(ascending=True).tail(7)
        b_d4 = ax_d[1, 0].barh(top_inst.index, top_inst.values, color="#0f766e", height=0.58)
        for b in b_d4:
            wv = b.get_width()
            ax_d[1, 0].text(wv + 4, b.get_y() + b.get_height()/2, f"{wv:.1f}", va="center", fontweight="bold", fontsize=8)
        ax_d[1, 0].set_xlim(0, 510)
        ax_d[1, 0].set_title("4. Top 7 Instansi Tujuan (Rerata Skor SKD)", fontweight="bold", color="#0b3b60", fontsize=10.5)
        ax_d[1, 0].tick_params(axis="y", labelsize=8)
        ax_d[1, 0].spines["top"].set_visible(False)
        ax_d[1, 0].spines["right"].set_visible(False)

        menit_kerja = df_110_dash["Durasi_Detik"] / 60.0
        warna_scatter = ["#16a34a" if s == "LULUS PASSING GRADE BKN" else "#dc2626" for s in df_110_dash["Status_Kelulusan"]]
        ax_d[1, 1].scatter(menit_kerja, df_110_dash["Skor_Total"], c=warna_scatter, s=55, alpha=0.85, edgecolors="white")
        ax_d[1, 1].axhline(311, color="#64748b", linestyle=":", linewidth=1.2)
        ax_d[1, 1].set_title("5. Hubungan Durasi Pengerjaan vs Skor Total", fontweight="bold", color="#0b3b60", fontsize=10.5)
        ax_d[1, 1].set_xlabel("Durasi Pengerjaan (Menit)", fontsize=8.5)
        ax_d[1, 1].set_ylabel("Skor Total SKD", fontsize=8.5)
        ax_d[1, 1].spines["top"].set_visible(False)
        ax_d[1, 1].spines["right"].set_visible(False)

        if len(df_dash_soal) > 0 and "Tingkat_Kesulitan" in df_dash_soal.columns:
            ct_d6 = pd.crosstab(df_dash_soal["Subtes"], df_dash_soal["Tingkat_Kesulitan"])
            kol_urut = [c for c in ["Mudah", "Sedang", "HOTS"] if c in ct_d6.columns]
            ct_d6[kol_urut].plot(kind="bar", ax=ax_d[1, 2], color=["#16a34a", "#0284c7", "#d97706"], width=0.62)
            ax_d[1, 2].set_title("6. Komposisi Bank Soal per Level Kesulitan", fontweight="bold", color="#0b3b60", fontsize=10.5)
            ax_d[1, 2].set_xlabel("Subtes SKD", fontsize=8.5)
            ax_d[1, 2].tick_params(axis="x", rotation=0, labelsize=8.5)
            ax_d[1, 2].legend(fontsize=7.5)
            ax_d[1, 2].spines["top"].set_visible(False)
            ax_d[1, 2].spines["right"].set_visible(False)

        plt.tight_layout(pad=1.6)
        st.pyplot(fig_dash)
        plt.close(fig_dash)

        with st.expander("📋 Lihat Ringkasan Statistik Agregat per Paket Ujian"):
            df_ringkas_pkt = df_dash_hasil.groupby("Paket_Ujian").agg(
                Jumlah_Sesi=("ID_Hasil", "count"),
                Rerata_TWK=("Skor_TWK", "mean"),
                Rerata_TIU=("Skor_TIU", "mean"),
                Rerata_TKP=("Skor_TKP", "mean"),
                Rerata_Total=("Skor_Total", "mean"),
                Skor_Tertinggi=("Skor_Total", "max")
            ).round(1).reset_index()
            st.dataframe(df_ringkas_pkt, use_container_width=True, hide_index=True)

with tabs[1]:  # TAB 2: REGISTRASI & LOGIN PESERTA (TANPA INPUT NIK 16 DIGIT & 1 USER = 1 PLATFORM)
    col_reg, col_log = st.columns([1.25, 1.0], gap="large")  # Tata letak dua kolom sejajar
    with col_reg:  # Kolom kiri formulir pendaftaran
        st.subheader("📋 Pendaftaran Peserta Try Out CPNS (SKD)")
        st.caption("Demi kenyamanan dan privasi, pendaftaran tidak memerlukan NIK 16 digit. Gunakan alamat email aktif Anda untuk masuk ke ruang ujian.")
        with st.form("form_registrasi_peserta", clear_on_submit=False):  # Formulir pendaftaran akun
            nama_in = st.text_input("Nama Lengkap & Gelar *", placeholder="Contoh: Andi Pratama, S.Kom.")
            email_in = st.text_input("Alamat Email Aktif (Untuk Login Ruang Ujian) *", placeholder="nama@email.com")
            hp_in = st.text_input("Nomor WhatsApp Aktif *", placeholder="0812xxxxxxxx")
            instansi_in = st.text_input("Instansi Tujuan CPNS", value="Kementerian / Lembaga Pusat")
            kat_pelamar_in = st.selectbox(  # Pilihan kategori pelamar sesuai durasi resmi BKN
                "Kategori Pelamar (Aturan Durasi Resmi CAT BKN) *",
                ["Umum (100 Menit)", "Disabilitas Sensorik Netra (130 Menit)"]
            )
            pilihan_paket_labels = {v["Label"]: k for k, v in KONFIG_PAKET.items()}  # Peta label ke kode paket
            paket_lbl_in = st.selectbox("Pilih Paket Simulasi Try Out *", list(pilihan_paket_labels.keys()))
            kode_paket_in = pilihan_paket_labels[paket_lbl_in]  # Kode paket terpilih

            if KONFIG_PAKET[kode_paket_in]["Tier"] == "Premium":  # Informasi pembayaran resmi jika memilih paket 110 soal
                st.info("💳 **Info Paket Premium (Kontribusi Pengembangan Sistem Rp 20.000):** Transfer ke **Bank BRI 5733 0102 0163 535 a.n. IDI HERMANSYAH** / **Gopay 0852-9032-4023**. Akun langsung tercatat dan menunggu aktivasi Admin.")

            submit_reg = st.form_submit_button("✅ Daftar Sekarang", use_container_width=True, type="primary")  # Tombol daftar
            if submit_reg:  # Proses pendaftaran saat tombol ditekan
                if not nama_in.strip() or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email_in.strip()):  # Validasi nama & email
                    st.error("Mohon isi Nama Lengkap dan format Alamat Email yang valid.")
                else:  # Data masukan valid
                    df_u = muat_csv_aman(FILE_USERS, ["User_ID", "Nama", "Email", "No_HP", "Instansi_Tujuan", "Kategori_Pelamar", "Durasi_Menit", "Tier_Akun", "Paket_Aktif", "Status_Verifikasi", "Waktu_Daftar"])
                    email_clean = email_in.strip().lower()  # Normalisasi huruf kecil email
                    if email_clean in df_u["Email"].astype(str).str.lower().values:  # Cek duplikasi email
                        st.warning("Alamat email ini sudah terdaftar. Silakan langsung masuk melalui kolom Login di sebelah kanan.")
                    else:  # Simpan pendaftar baru
                        tier_acc = KONFIG_PAKET[kode_paket_in]["Tier"]  # Tier paket
                        status_ver = "Terverifikasi" if tier_acc == "Gratis" else "Menunggu Verifikasi"  # Aktivasi langsung untuk akun gratis
                        durasi_m = 130 if "130" in kat_pelamar_in else 100  # Durasi 100 atau 130 menit
                        nama_bersih = sanitasi_teks_aman(nama_in, 120)
                        hp_bersih = re.sub(r"[^0-9+]", "", str(hp_in))[:20]
                        inst_bersih = sanitasi_teks_aman(instansi_in or "Umum", 120)
                        user_baru = {  # Kamus profil peserta baru tervalidasi
                            "User_ID": f"USR-{uuid.uuid4().hex[:6].upper()}",
                            "Nama": nama_bersih,
                            "Email": email_clean,
                            "No_HP": hp_bersih,
                            "Instansi_Tujuan": inst_bersih,
                            "Kategori_Pelamar": kat_pelamar_in,
                            "Durasi_Menit": durasi_m,
                            "Tier_Akun": tier_acc,
                            "Paket_Aktif": kode_paket_in,
                            "Status_Verifikasi": status_ver,
                            "Waktu_Daftar": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
                        simpan_csv_multiuser_aman(pd.concat([df_u, pd.DataFrame([user_baru])], ignore_index=True), FILE_USERS)  # Simpan atomik multi-user
                        st.cache_data.clear()  # Bersihkan cache pembacaan CSV
                        catat_audit_keamanan("REGISTRASI_PESERTA", email_clean, f"Pendaftaran akun {tier_acc} paket {kode_paket_in}", "BERHASIL")
                        kirim_notifikasi_pendaftaran(nama_bersih, email_clean, hp_bersih, kat_pelamar_in, kode_paket_in)  # Kirim notifikasi ke Admin
                        if tier_acc == "Gratis":  # Akun gratis langsung masuk Ruang Ujian dengan kunci 1 sesi aktif
                            kelola_kunci_sesi_tunggal(email_clean, st.session_state["client_session_token"], aksi="klaim", paksa=True)
                            st.session_state["user_aktif"] = user_baru  # Set sesi aktif
                            st.session_state["auto_ke_ruang_ujian"] = True  # Aktifkan perpindahan otomatis ke Tab 3
                            st.success("Pendaftaran akun gratis berhasil! Mengalihkan otomatis ke Ruang Ujian CAT BKN...")
                            st.rerun()  # Muat ulang untuk pindah tab
                        else:  # Akun premium menunggu verifikasi pembayaran
                            st.success(f"Pendaftaran Paket Premium berhasil! Notifikasi telah dikirim ke Admin ({ADMIN_EMAIL_UTAMA}) untuk aktivasi akun.")

    with col_log:  # Kolom kanan formulir masuk ruang ujian
        st.subheader("🔑 Masuk Ruang Ujian CAT BKN")
        st.caption("Kebijakan **1 User dalam 1 Platform**: setiap akun hanya aktif pada 1 sesi/perangkat dalam waktu bersamaan.")
        with st.form("form_login_peserta"):  # Formulir login peserta
            email_login = st.text_input("Alamat Email Terdaftar", placeholder="Contoh: andi.pratama@gmail.com")
            ambil_alih_sesi = st.checkbox("Paksa ambil alih sesi jika akun masih terbuka di perangkat lama", value=False)
            btn_masuk = st.form_submit_button("🚀 Masuk sebagai Peserta", use_container_width=True, type="primary")  # Tombol masuk
            if btn_masuk:  # Proses login saat tombol ditekan
                df_u = muat_csv_aman(FILE_USERS, ["User_ID", "Nama", "Email", "No_HP", "Instansi_Tujuan", "Kategori_Pelamar", "Durasi_Menit", "Tier_Akun", "Paket_Aktif", "Status_Verifikasi", "Waktu_Daftar"])
                cocok = df_u[df_u["Email"].astype(str).str.lower() == email_login.strip().lower()]  # Cari kecocokan email
                if len(cocok) == 0:  # Email belum terdaftar
                    st.error("Alamat email belum terdaftar. Silakan lakukan pendaftaran pada formulir di samping.")
                else:  # Email ditemukan
                    rec = cocok.iloc[0].to_dict()  # Ambil profil peserta
                    if rec.get("Tier_Akun") == "Berbayar":
                        rec["Tier_Akun"] = "Premium"
                    if rec["Status_Verifikasi"] != "Terverifikasi":  # Cek status verifikasi akun premium
                        st.warning("Akun Paket Premium Anda sedang menunggu verifikasi pembayaran oleh Admin.")
                    else:  # Cek kunci sesi tunggal (1 User = 1 Platform) sebelum mengizinkan masuk
                        boleh_masuk, pesan_sesi = kelola_kunci_sesi_tunggal(
                            rec["Email"], st.session_state["client_session_token"], aksi="klaim", paksa=ambil_alih_sesi
                        )
                        if not boleh_masuk:
                            catat_audit_keamanan("TOLAK_LOGIN_GANDA", rec["Email"], "Percobaan login ganda saat sesi akun masih aktif", "DITOLAK")
                            st.error(f"🚫 {pesan_sesi} Centang opsi **Paksa ambil alih sesi** di atas jika ingin memindahkan sesi ke perangkat ini.")
                        else:  # Berhasil login -> otomatis pindah ke Tab 3 Ruang Ujian CAT BKN
                            st.session_state["user_aktif"] = rec  # Simpan sesi aktif
                            st.session_state["ujian_sedang_berjalan"] = False  # Siapkan layar persiapan CAT BKN
                            st.session_state["auto_ke_ruang_ujian"] = True  # Picu pengalihan otomatis ke Tab 3
                            catat_audit_keamanan("LOGIN_PESERTA", rec["Email"], "Autentikasi 1 User = 1 Platform berhasil menuju Ruang Ujian", "BERHASIL")
                            st.success(f"Selamat datang, {rec['Nama']}! Mengalihkan ke Ruang Ujian CAT BKN...")
                            st.rerun()  # Render ulang aplikasi untuk membuka Tab 3

        if st.session_state["user_aktif"] is not None:  # Informasi sesi peserta yang sedang login
            u_now = st.session_state["user_aktif"]
            st.success(f"**Sesi Tunggal Aktif:** {u_now['Nama']} ({samarkan_email(u_now['Email'])}) • {u_now['Kategori_Pelamar']}")
            if st.button("🚪 Keluar Sesi Peserta", use_container_width=True):  # Tombol logout peserta & melepas kunci sesi
                kelola_kunci_sesi_tunggal(u_now["Email"], st.session_state["client_session_token"], aksi="lepas")
                st.session_state["user_aktif"] = None
                st.session_state["ujian_sedang_berjalan"] = False
                st.rerun()

with tabs[2]:  # TAB 3: RUANG UJIAN CAT BKN & HASIL EVALUASI PRESISI
    user_now = st.session_state["user_aktif"]  # Ambil profil peserta yang sedang aktif
    if user_now is not None:  # Verifikasi apakah sesi masih dimiliki oleh perangkat ini atau sudah diambil alih
        masih_sah, _ = kelola_kunci_sesi_tunggal(user_now["Email"], st.session_state["client_session_token"], aksi="klaim", paksa=False)
        if not masih_sah:
            st.session_state["user_aktif"] = None
            st.session_state["ujian_sedang_berjalan"] = False
            st.warning("⚠️ Sesi Anda telah dialihkan ke perangkat/peramban lain sesuai aturan **1 User = 1 Sesi Aktif**.")
            st.rerun()
    if user_now is None:  # Jika belum login
        st.warning("Silakan login menggunakan **Alamat Email Terdaftar** pada **Tab 2. Registrasi & Login Peserta** untuk mengakses Ruang Ujian CAT BKN.")
    else:  # Peserta sudah terautentikasi
        df_bank = muat_csv_aman(FILE_SOAL, ["Kode_Soal", "Subtes", "Topik", "Tingkat_Kesulitan", "Pertanyaan", "Opsi_A", "Opsi_B", "Opsi_C", "Opsi_D", "Opsi_E", "Kunci_Jawaban", "Skor_A", "Skor_B", "Skor_C", "Skor_D", "Skor_E", "Skor_Opsi_JSON", "Pembahasan", "Gambar_Path"])
        if not st.session_state["ujian_sedang_berjalan"]:  # Layar persiapan sebelum menekan Mulai Ujian
            st.markdown(f"""
            <div class="cat-bkn-topbar">
                <div style="font-size:16px; font-weight:800; color:#0b3b60;">🖥️ PERSIAPAN UJIAN COMPUTER ASSISTED TEST (CAT) — BKN</div>
                <div style="font-size:13px; color:#334155; margin-top:4px;">
                    Peserta: <b>{html.escape(str(user_now['Nama']))}</b> | Kategori: <b>{user_now['Kategori_Pelamar']}</b> | Status Akun: <b>{user_now['Tier_Akun']}</b>
                </div>
            </div>
            """, unsafe_allow_html=True)

            paket_tersedia = {  # Menyaring paket sesuai hak akses akun Gratis (4 pilihan) vs Premium (10 pilihan)
                v["Label"]: k for k, v in KONFIG_PAKET.items()
                if (user_now["Tier_Akun"] in ["Premium", "Berbayar"]) or (v["Tier"] == "Gratis")
            }
            pilih_mode_lbl = st.selectbox("Pilih Paket Simulasi yang Akan Dikerjakan:", list(paket_tersedia.keys()))
            kode_pkt_mulai = paket_tersedia[pilih_mode_lbl]  # Kode paket dipilih
            info_pkt = KONFIG_PAKET[kode_pkt_mulai]  # Detail paket
            durasi_menit_aktif = int(user_now.get("Durasi_Menit", 100)) if info_pkt["Total_Soal"] == 110 else 15  # 100/130 menit untuk paket 110 soal

            c_m1, c_m2, c_m3, c_m4 = st.columns(4)  # 4 kartu metrik kesiapan CAT BKN
            c_m1.metric("Total Butir Soal", f"{info_pkt['Total_Soal']} Soal")
            c_m2.metric("Komposisi SKD", f"{info_pkt['Komposisi']['TWK']} TWK • {info_pkt['Komposisi']['TIU']} TIU • {info_pkt['Komposisi']['TKP']} TKP")
            c_m3.metric("Durasi Resmi CAT", f"{durasi_menit_aktif} Menit")
            c_m4.metric("Passing Grade BKN", "TWK 65 • TIU 80 • TKP 166")

            if st.button("▶️ MULAI UJIAN CAT BKN SEKARANG", type="primary", use_container_width=True):  # Tombol mulai ujian
                soal_siap = acak_soal_unik(df_bank, user_now["Email"], kode_pkt_mulai, sesi=random.randint(1, 999))  # Acak soal unik
                st.session_state["soal_ujian_aktif"] = soal_siap  # Simpan daftar soal sesi
                st.session_state["paket_sedang_dikerjakan"] = kode_pkt_mulai  # Simpan kode paket
                st.session_state["jawaban_ujian"] = {}  # Kosongkan jawaban sesi baru
                st.session_state["nomor_soal_aktif"] = 1  # Mulai dari soal nomor 1
                st.session_state["waktu_mulai_ujian"] = datetime.now()  # Catat waktu mulai
                st.session_state["durasi_ujian_detik"] = durasi_menit_aktif * 60  # Set total detik ujian
                st.session_state["ujian_sedang_berjalan"] = True  # Aktifkan mode ruang ujian
                st.rerun()  # Render ruang ujian aktif

            if st.session_state["hasil_ujian_terakhir"] is not None:  # Tampilkan hasil evaluasi & 4 grafik profesional pasca-ujian
                res = st.session_state["hasil_ujian_terakhir"]
                st.markdown("---")
                st.subheader("📊 Hasil Evaluasi CAT BKN & Diagnosa Akademik Presisi")
                st.markdown(f"<div class='diagnosa-box'>🩺 <b>Diagnosa Akademik Presisi:</b> {html.escape(str(res['Diagnosa']))}</div>", unsafe_allow_html=True)

                k1, k2, k3, k4, k5 = st.columns(5)  # 5 kartu skor hasil
                k1.metric("Skor TWK (PG 65)", f"{res['TWK']}")
                k2.metric("Skor TIU (PG 80)", f"{res['TIU']}")
                k3.metric("Skor TKP (PG 166)", f"{res['TKP']}")
                k4.metric("Skor Total SKD", f"{res['Total']} / {res['Maks']}")
                k5.metric("Status Kelulusan", "LULUS PG" if "LULUS" in res["Status"] else "BELUM LULUS")

                fig_res, ax_r = plt.subplots(2, 2, figsize=(11.5, 7.2), dpi=95)  # Kanvas 4 grafik profesional pasca-ujian
                fig_res.patch.set_facecolor("#ffffff")

                subs = ["TWK", "TIU", "TKP"]
                vals_s = [res["TWK"], res["TIU"], res["TKP"]]
                pg_s = [65, 80, 166]
                xr = np.arange(3)
                b_u = ax_r[0, 0].bar(xr - 0.17, vals_s, width=0.34, label="Skor Anda", color="#0b3b60")
                b_p = ax_r[0, 0].bar(xr + 0.17, pg_s, width=0.34, label="Passing Grade BKN", color="#dc2626")
                for b in b_u:
                    ax_r[0, 0].text(b.get_x() + b.get_width()/2, b.get_height() + 3, f"{int(b.get_height())}", ha="center", fontweight="bold", fontsize=9)
                for b in b_p:
                    ax_r[0, 0].text(b.get_x() + b.get_width()/2, b.get_height() + 3, f"{int(b.get_height())}", ha="center", fontweight="bold", fontsize=9, color="#b91c1c")
                ax_r[0, 0].set_xticks(xr)
                ax_r[0, 0].set_xticklabels(subs)
                ax_r[0, 0].set_ylim(0, 245)
                ax_r[0, 0].set_title("1. Perbandingan Skor Subtes vs Passing Grade BKN", fontweight="bold", color="#0b3b60")
                ax_r[0, 0].legend()
                ax_r[0, 0].spines["top"].set_visible(False)
                ax_r[0, 0].spines["right"].set_visible(False)

                poin_counts = res["DF_Detail"]["Poin"].value_counts().reindex([0, 1, 2, 3, 4, 5], fill_value=0)
                b_pt = ax_r[0, 1].bar([f"{i} Poin" for i in poin_counts.index], poin_counts.values,
                                      color=["#dc2626", "#f97316", "#eab308", "#38bdf8", "#0284c7", "#16a34a"], width=0.55)
                for b in b_pt:
                    hv = int(b.get_height())
                    ax_r[0, 1].text(b.get_x() + b.get_width()/2, hv + 0.3, f"{hv}", ha="center", fontweight="bold", fontsize=9)
                ax_r[0, 1].set_ylim(0, max(poin_counts.values) + 4)
                ax_r[0, 1].set_title("2. Sebaran Kualitas Poin Jawaban (Skala 0 - 5)", fontweight="bold", color="#0b3b60")
                ax_r[0, 1].spines["top"].set_visible(False)
                ax_r[0, 1].spines["right"].set_visible(False)

                df_tp_plot = res["DF_Topik"]
                cols_tp = ["#dc2626" if p < 55 else ("#d97706" if p < 70 else "#16a34a") for p in df_tp_plot["Persen"]]
                b_tp = ax_r[1, 0].barh(df_tp_plot["Topik"], df_tp_plot["Persen"], color=cols_tp, height=0.58)
                for b in b_tp:
                    wv = b.get_width()
                    ax_r[1, 0].text(wv + 1.2, b.get_y() + b.get_height()/2, f"{wv:.1f}%", va="center", fontsize=8.5, fontweight="bold")
                ax_r[1, 0].set_xlim(0, 114)
                ax_r[1, 0].set_title("3. Peta Penguasaan per Topik Kompetensi (%)", fontweight="bold", color="#0b3b60")
                ax_r[1, 0].spines["top"].set_visible(False)
                ax_r[1, 0].spines["right"].set_visible(False)

                jml_opt = (res["DF_Detail"]["Poin"] == 5).sum()
                jml_par = ((res["DF_Detail"]["Poin"] > 0) & (res["DF_Detail"]["Poin"] < 5)).sum()
                jml_nol = (res["DF_Detail"]["Poin"] == 0).sum()
                ax_r[1, 1].pie([jml_opt, jml_par, jml_nol],
                               labels=[f"Optimal 5 Poin ({jml_opt})", f"Parsial TKP 1-4 ({jml_par})", f"Salah/Kosong 0 ({jml_nol})"],
                               autopct="%1.1f%%", startangle=140, colors=["#16a34a", "#0284c7", "#dc2626"],
                               wedgeprops={"edgecolor": "white", "linewidth": 2})
                ax_r[1, 1].set_title("4. Proporsi Efektivitas Jawaban Peserta", fontweight="bold", color="#0b3b60")

                plt.tight_layout()
                st.pyplot(fig_res)
                plt.close(fig_res)

                with st.expander("📖 Lihat Pembahasan & Kunci Jawaban Lengkap Per Butir Soal"):  # Tabel pembahasan lengkap
                    st.dataframe(res["DF_Detail"], use_container_width=True, hide_index=True)

        else:  # Layar Ruang Ujian CAT BKN Aktif
            soal_list = st.session_state["soal_ujian_aktif"]
            total_s = len(soal_list)
            no_aktif = st.session_state["nomor_soal_aktif"]
            soal_kini = soal_list[no_aktif - 1]

            sudah_dijawab = len(st.session_state["jawaban_ujian"])
            belum_dijawab = total_s - sudah_dijawab
            berjalan_detik = int((datetime.now() - st.session_state["waktu_mulai_ujian"]).total_seconds())
            sisa_detik = max(0, st.session_state["durasi_ujian_detik"] - berjalan_detik)
            if sisa_detik == 0:  # Penguncian otomatis sisi server jika waktu ujian CAT BKN telah habis
                durasi_real = st.session_state["durasi_ujian_detik"]
                hasil_eval = evaluasi_ujian_bkn(soal_list, st.session_state["jawaban_ujian"], durasi_real)
                st.session_state["hasil_ujian_terakhir"] = hasil_eval
                st.session_state["ujian_sedang_berjalan"] = False
                pkt_aktif_selesai = st.session_state.get("paket_sedang_dikerjakan", "Paket_SKD")
                sig_skor = buat_tanda_tangan_skor(user_now["Email"], pkt_aktif_selesai, hasil_eval["TWK"], hasil_eval["TIU"], hasil_eval["TKP"], hasil_eval["Total"])
                df_h_old = muat_csv_aman(FILE_HASIL, ["ID_Hasil", "Waktu_Selesai", "Nama", "Email", "Instansi_Tujuan", "Paket_Ujian", "Total_Soal",
                                                      "Skor_TWK", "Skor_TIU", "Skor_TKP", "Skor_Total", "Skor_Maks", "Durasi_Detik", "Status_Kelulusan", "Signature_SHA256"])
                rekam_baru = pd.DataFrame([{
                    "ID_Hasil": f"TRY-{uuid.uuid4().hex[:6].upper()}",
                    "Waktu_Selesai": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Nama": user_now["Nama"],
                    "Email": user_now["Email"],
                    "Instansi_Tujuan": user_now.get("Instansi_Tujuan", "Umum"),
                    "Paket_Ujian": pkt_aktif_selesai,
                    "Total_Soal": total_s,
                    "Skor_TWK": hasil_eval["TWK"],
                    "Skor_TIU": hasil_eval["TIU"],
                    "Skor_TKP": hasil_eval["TKP"],
                    "Skor_Total": hasil_eval["Total"],
                    "Skor_Maks": hasil_eval["Maks"],
                    "Durasi_Detik": durasi_real,
                    "Status_Kelulusan": hasil_eval["Status"],
                    "Signature_SHA256": sig_skor
                }])
                simpan_csv_multiuser_aman(pd.concat([df_h_old, rekam_baru], ignore_index=True), FILE_HASIL)
                catat_audit_keamanan("AUTO_SUBMIT_TIMEOUT", user_now["Email"], f"Waktu ujian habis otomatis (Checksum: {sig_skor})", "TERKUNCI")
                st.cache_data.clear()
                st.rerun()

            jam_s, sisa_m = divmod(sisa_detik, 3600)
            menit_s, detik_s = divmod(sisa_m, 60)

            jml_twk = sum(1 for x in soal_list if x["Subtes"] == "TWK")
            jml_tiu = sum(1 for x in soal_list if x["Subtes"] == "TIU")
            jml_tkp = sum(1 for x in soal_list if x["Subtes"] == "TKP")

            st.markdown(f"""
            <div class="cat-bkn-topbar">
                <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:12px; align-items:center;">
                    <div>
                        <span style="background:#0b3b60; color:#fde047; padding:4px 10px; border-radius:6px; font-size:11.5px; font-weight:800; letter-spacing:0.6px;">CAT BKN — SELEKSI KOMPETENSI DASAR</span>
                        <span style="font-weight:800; font-size:16.5px; color:#0f172a; margin-left:8px;">{html.escape(str(user_now['Nama']))}</span>
                        <div style="font-size:12.5px; color:#475569; margin-top:5px;">
                            Subtes Aktif: <b>{soal_kini['Subtes']}</b> ({html.escape(str(soal_kini['Topik']))}) • Ambang Batas Resmi BKN: <b>TWK 65 | TIU 80 | TKP 166</b>
                        </div>
                    </div>
                    <div style="display:flex; gap:10px; flex-wrap:wrap;">
                        <div style="background:#f1f5f9; border:1px solid #cbd5e1; padding:6px 13px; border-radius:9px; text-align:center;">
                            <div style="font-size:11px; color:#475569; font-weight:600;">Jumlah Soal</div>
                            <div style="font-size:17px; font-weight:800; color:#0f172a;">{total_s}</div>
                        </div>
                        <div style="background:#dcfce7; border:1px solid #86efac; padding:6px 13px; border-radius:9px; text-align:center;">
                            <div style="font-size:11px; color:#166534; font-weight:600;">Sudah Dijawab</div>
                            <div style="font-size:17px; font-weight:800; color:#15803d;">{sudah_dijawab}</div>
                        </div>
                        <div style="background:#fee2e2; border:1px solid #fca5a5; padding:6px 13px; border-radius:9px; text-align:center;">
                            <div style="font-size:11px; color:#991b1b; font-weight:600;">Belum Dijawab</div>
                            <div style="font-size:17px; font-weight:800; color:#dc2626;">{belum_dijawab}</div>
                        </div>
                        <div style="background:#0b3b60; color:white; padding:6px 15px; border-radius:9px; text-align:center;">
                            <div style="font-size:11px; color:#fde047; font-weight:600;">Sisa Waktu</div>
                            <div style="font-size:17px; font-weight:800; font-variant-numeric:tabular-nums;">{jam_s:02d}:{menit_s:02d}:{detik_s:02d}</div>
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            col_soal, col_nav = st.columns([2.35, 1.0], gap="medium")  # Layout kiri kartu soal & kanan papan nomor CAT BKN
            with col_soal:  # Kolom kiri: Kartu pertanyaan & pilihan jawaban A-E
                st.markdown(f"""
                <div class="cat-soal-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; flex-wrap:wrap; gap:6px;">
                        <span style="background:#0b3b60; color:white; padding:4px 11px; border-radius:6px; font-size:12px; font-weight:700;">
                            Soal No. {no_aktif} dari {total_s} • {soal_kini['Subtes']} ({soal_kini['Tingkat_Kesulitan']})
                        </span>
                        <span style="background:#f1f5f9; color:#334155; padding:4px 10px; border-radius:6px; font-size:12px; font-weight:600;">
                            Topik: {html.escape(str(soal_kini['Topik']))}
                        </span>
                    </div>
                    <div style="font-size:15.5px; line-height:1.65; color:#0f172a; font-weight:500;">
                        {html.escape(str(soal_kini['Pertanyaan']))}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                opsi_labels = [f"{hrf}. {soal_kini['Opsi_Tampil'][hrf]}" for hrf in ["A", "B", "C", "D", "E"]]
                jwb_tersimpan = st.session_state["jawaban_ujian"].get(no_aktif, None)
                idx_radio = ["A", "B", "C", "D", "E"].index(jwb_tersimpan) if jwb_tersimpan in ["A", "B", "C", "D", "E"] else None
                pilihan_radio = st.radio(
                    "Pilih salah satu jawaban yang paling tepat:",
                    opsi_labels,
                    index=idx_radio,
                    key=f"radio_bkn_{no_aktif}"
                )

                btn_c1, btn_c2, btn_c3 = st.columns([1.35, 1.15, 1.0])  # Tombol standar resmi CAT BKN
                if btn_c1.button("💾 Simpan dan Lanjutkan", type="primary", use_container_width=True):
                    if pilihan_radio:
                        st.session_state["jawaban_ujian"][no_aktif] = pilihan_radio[0]
                    if no_aktif < total_s:
                        st.session_state["nomor_soal_aktif"] = no_aktif + 1
                    st.rerun()

                if btn_c2.button("⏭️ Lewatkan Soal Ini", use_container_width=True):
                    if no_aktif < total_s:
                        st.session_state["nomor_soal_aktif"] = no_aktif + 1
                    st.rerun()

                if btn_c3.button("🏁 Selesai Ujian", use_container_width=True):
                    durasi_real = min(st.session_state["durasi_ujian_detik"], max(1, int((datetime.now() - st.session_state["waktu_mulai_ujian"]).total_seconds())))
                    hasil_eval = evaluasi_ujian_bkn(soal_list, st.session_state["jawaban_ujian"], durasi_real)
                    st.session_state["hasil_ujian_terakhir"] = hasil_eval
                    st.session_state["ujian_sedang_berjalan"] = False
                    pkt_aktif_selesai = st.session_state.get("paket_sedang_dikerjakan", "Paket_SKD")
                    sig_skor = buat_tanda_tangan_skor(user_now["Email"], pkt_aktif_selesai, hasil_eval["TWK"], hasil_eval["TIU"], hasil_eval["TKP"], hasil_eval["Total"])

                    df_h_old = muat_csv_aman(FILE_HASIL, ["ID_Hasil", "Waktu_Selesai", "Nama", "Email", "Instansi_Tujuan", "Paket_Ujian", "Total_Soal",
                                                          "Skor_TWK", "Skor_TIU", "Skor_TKP", "Skor_Total", "Skor_Maks", "Durasi_Detik", "Status_Kelulusan", "Signature_SHA256"])
                    rekam_baru = pd.DataFrame([{
                        "ID_Hasil": f"TRY-{uuid.uuid4().hex[:6].upper()}",
                        "Waktu_Selesai": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "Nama": user_now["Nama"],
                        "Email": user_now["Email"],
                        "Instansi_Tujuan": user_now.get("Instansi_Tujuan", "Umum"),
                        "Paket_Ujian": pkt_aktif_selesai,
                        "Total_Soal": total_s,
                        "Skor_TWK": hasil_eval["TWK"],
                        "Skor_TIU": hasil_eval["TIU"],
                        "Skor_TKP": hasil_eval["TKP"],
                        "Skor_Total": hasil_eval["Total"],
                        "Skor_Maks": hasil_eval["Maks"],
                        "Durasi_Detik": durasi_real,
                        "Status_Kelulusan": hasil_eval["Status"],
                        "Signature_SHA256": sig_skor
                    }])
                    simpan_csv_multiuser_aman(pd.concat([df_h_old, rekam_baru], ignore_index=True), FILE_HASIL)
                    catat_audit_keamanan("SUBMIT_UJIAN_CAT", user_now["Email"], f"Skor {hasil_eval['Total']} tersimpan dengan SHA-256: {sig_skor}", "TERVERIFIKASI")
                    st.cache_data.clear()
                    st.rerun()

            with col_nav:  # Kolom kanan: Papan Navigasi Nomor Soal CAT BKN (5 kolom per baris)
                st.markdown(f"""
                <div class="cat-nav-box">
                    <div style="font-weight:800; font-size:13.5px; color:#0b3b60; margin-bottom:4px;">🧭 Navigasi Nomor Soal CAT BKN</div>
                    <div style="font-size:11.5px; color:#475569;">Komposisi: <b>TWK {jml_twk}</b> | <b>TIU {jml_tiu}</b> | <b>TKP {jml_tkp}</b></div>
                    <div style="font-size:11.5px; margin-top:4px;">🟢 Dijawab &nbsp; 🔴 Belum &nbsp; 🔵 Aktif</div>
                </div>
                """, unsafe_allow_html=True)

                for start_idx in range(1, total_s + 1, 5):  # Merender tombol nomor soal 5 kolom per baris
                    cols_grid = st.columns(5)
                    for offset in range(5):
                        n_btn = start_idx + offset
                        if n_btn <= total_s:
                            is_curr = (n_btn == no_aktif)
                            is_ans = (n_btn in st.session_state["jawaban_ujian"])
                            ikon = "🔵" if is_curr else ("🟢" if is_ans else "🔴")
                            if cols_grid[offset].button(f"{ikon}{n_btn}", key=f"nav_bkn_{n_btn}", use_container_width=True):
                                st.session_state["nomor_soal_aktif"] = n_btn
                                st.rerun()

with tabs[3]:  # TAB 4: KLASEMEN PERINGKAT NASIONAL & ANALITIK USER
    st.subheader("🏆 Klasemen Peringkat Nasional & Analitik Capaian Peserta")
    df_h_all = muat_csv_aman(FILE_HASIL, ["ID_Hasil", "Waktu_Selesai", "Nama", "Email", "Instansi_Tujuan", "Paket_Ujian", "Total_Soal",
                                          "Skor_TWK", "Skor_TIU", "Skor_TKP", "Skor_Total", "Skor_Maks", "Durasi_Detik", "Status_Kelulusan"])
    if len(df_h_all) == 0:
        st.info("Belum ada riwayat pengerjaan ujian yang tercatat.")
    else:
        filter_paket_rank = st.selectbox("Filter Kategori Paket Ujian:", ["Semua Paket (110 Soal Lengkap)", "Semua Sesi (10 & 110 Soal)"])
        df_rank = df_h_all[df_h_all["Total_Soal"] == 110].copy() if "110" in filter_paket_rank else df_h_all.copy()
        df_rank = df_rank.sort_values(by=["Skor_Total", "Skor_TKP", "Skor_TIU"], ascending=False).reset_index(drop=True)
        df_rank["Peringkat"] = df_rank.index + 1
        df_rank["Email_Peserta"] = df_rank["Email"].apply(samarkan_email)

        st.dataframe(
            df_rank[["Peringkat", "Nama", "Email_Peserta", "Instansi_Tujuan", "Total_Soal", "Skor_TWK", "Skor_TIU", "Skor_TKP", "Skor_Total", "Status_Kelulusan"]],
            use_container_width=True,
            hide_index=True
        )

with tabs[4]:  # TAB 5: PAPAN PENGUMUMAN RESMI & MATERI AJAR STRATEGIS
    st.subheader("📢 Papan Pengumuman Resmi & Materi Ajar Strategis")
    df_inf = muat_csv_aman(FILE_INFO, ["ID_Info", "Kategori", "Judul", "Konten", "Penulis", "Tanggal"])
    for _, row_i in df_inf.iterrows():
        with st.container(border=True):
            st.markdown(f"**[{row_i['Kategori']}] {row_i['Judul']}**")
            st.write(row_i["Konten"])
            st.caption(f"Oleh: {row_i['Penulis']} • Tanggal: {row_i['Tanggal']}")

if is_admin_portal:  # TAB 6: WORKSPACE KHUSUS ADMIN & OPERATOR (EKSKLUSIF VIA /?portal=admin)
    with tabs[5]:
        if not st.session_state["admin_terautentikasi"]:
            lock_until = st.session_state.get("admin_lockout_sampai")
            if lock_until is not None and datetime.now() < lock_until:
                sisa_kunci = int((lock_until - datetime.now()).total_seconds())
                st.error(f"🔒 Akses login Admin dikunci sementara demi keamanan setelah 5x percobaan gagal. Coba lagi dalam {sisa_kunci} detik.")
            else:
                st.warning("Masukkan Kata Sandi Otorisasi Administrator untuk membuka panel manajemen (Dilindungi Proteksi Brute-Force & Audit Log).")
                pwd_in = st.text_input("Kata Sandi Admin / Operator", type="password")
                if st.button("🔓 Masuk Workspace Admin", type="primary"):
                    if hmac.compare_digest(str(pwd_in), str(KODE_AKSES_ADMIN)):
                        st.session_state["admin_terautentikasi"] = True
                        st.session_state["admin_gagal_login"] = 0
                        st.session_state["admin_lockout_sampai"] = None
                        catat_audit_keamanan("LOGIN_ADMIN", ADMIN_EMAIL_UTAMA, "Otorisasi berhasil masuk Workspace Admin", "BERHASIL")
                        st.rerun()
                    else:
                        st.session_state["admin_gagal_login"] += 1
                        sisa_coba = max(0, 5 - st.session_state["admin_gagal_login"])
                        catat_audit_keamanan("LOGIN_ADMIN_GAGAL", "UNKNOWN_CLIENT", f"Percobaan sandi salah ke-{st.session_state['admin_gagal_login']}", "PERINGATAN")
                        if st.session_state["admin_gagal_login"] >= 5:
                            st.session_state["admin_lockout_sampai"] = datetime.now() + timedelta(minutes=15)
                            st.error("🔒 Terlalu banyak percobaan gagal! Akses dikunci selama 15 menit.")
                        else:
                            st.error(f"Kata sandi otorisasi tidak valid. Sisa kesempatan sebelum penguncian: {sisa_coba}x.")
        else:
            c_adm_hdr1, c_adm_hdr2 = st.columns([3.2, 1.0])
            c_adm_hdr1.success("✅ Terautentikasi sebagai Administrator & Operator Sistem (Keamanan Aktif).")
            if c_adm_hdr2.button("🔒 Kunci & Keluar Admin", use_container_width=True):
                st.session_state["admin_terautentikasi"] = False
                catat_audit_keamanan("LOGOUT_ADMIN", ADMIN_EMAIL_UTAMA, "Admin keluar dan mengunci sesi workspace", "AMAN")
                st.rerun()
            sub_adm = st.tabs(["📚 Input & Kelola Bank Soal (Bobot TKP 1-5)", "👥 Verifikasi Peserta", "📧 Kotak Masuk Notifikasi", "📢 Kelola Pengumuman", "🛡️ Log Audit Keamanan"])

            with sub_adm[0]:  # SUB-TAB 1: TEMPLAT UNGGAH/UNDUH SOAL, TAMBAH MANUAL, & CRUD MASSAL BANK SOAL
                st.markdown("#### 📥 Download & Upload Templat Soal (Excel / CSV)")
                st.caption("Kolom wajib templat: **Kategori_Tes**, **Tingkat Soal**, **Bagian**, **Soal**, **Pilihan Jawaban A–E**, **Kunci_Jawaban**, dan **Pembahasan**.")

                kolom_templat_soal = [  # Daftar kolom resmi templat soal sesuai kebutuhan Admin/Operator
                    "Kategori_Tes", "Tingkat Soal", "Bagian", "Soal",
                    "Pilihan Jawaban A", "Pilihan Jawaban B", "Pilihan Jawaban C",
                    "Pilihan Jawaban D", "Pilihan Jawaban E", "Kunci_Jawaban", "Pembahasan"
                ]
                df_contoh_tpl = pd.DataFrame([  # Contoh 3 baris templat siap unduh untuk panduan pengisian
                    {
                        "Kategori_Tes": "TWK", "Tingkat Soal": "Mudah", "Bagian": "Nasionalisme & Wawasan Nusantara",
                        "Soal": "Semboyan Bhinneka Tunggal Ika pertama kali tertulis dalam kitab...",
                        "Pilihan Jawaban A": "Sutasoma", "Pilihan Jawaban B": "Negarakertagama",
                        "Pilihan Jawaban C": "Arjunawiwaha", "Pilihan Jawaban D": "Bharatayuddha",
                        "Pilihan Jawaban E": "Pararaton", "Kunci_Jawaban": "A",
                        "Pembahasan": "Kitab Sutasoma karya Mpu Tantular memuat frasa Bhinneka Tunggal Ika Tan Hana Dharma Mangrwa."
                    },
                    {
                        "Kategori_Tes": "TIU", "Tingkat Soal": "HOTS", "Bagian": "Kemampuan Numerik (Deret Angka)",
                        "Soal": "Tentukan angka berikutnya pada pola barisan: 3, 6, 12, 24, 48, ...",
                        "Pilihan Jawaban A": "72", "Pilihan Jawaban B": "96",
                        "Pilihan Jawaban C": "84", "Pilihan Jawaban D": "60",
                        "Pilihan Jawaban E": "108", "Kunci_Jawaban": "B",
                        "Pembahasan": "Setiap suku dikalikan 2 dari suku sebelumnya: 48 x 2 = 96."
                    },
                    {
                        "Kategori_Tes": "TKP", "Tingkat Soal": "Sedang", "Bagian": "Pelayanan Publik",
                        "Soal": "Warga datang mendekati jam tutup loket dengan dokumen kurang lengkap. Sikap Anda adalah...",
                        "Pilihan Jawaban A": "Membantu mengarahkan dan memproses berkas dengan ramah hingga tuntas",
                        "Pilihan Jawaban B": "Meminta warga melengkapi berkas dan kembali besok pagi",
                        "Pilihan Jawaban C": "Menerima berkas tetapi menunda proses hingga minggu depan",
                        "Pilihan Jawaban D": "Menolak karena jam layanan loket sudah selesai",
                        "Pilihan Jawaban E": "Menyarankan warga mencari bantuan di loket lain",
                        "Kunci_Jawaban": "A (A:5,B:4,C:3,D:1,E:2)",
                        "Pembahasan": "Pelayanan publik prima mengutamakan solusi cepat dan empati (TKP bobot 1-5; kosong = 0)."
                    }
                ], columns=kolom_templat_soal)

                buf_xlsx = BytesIO()  # Membuat buffer memori berkas Excel
                with pd.ExcelWriter(buf_xlsx, engine="openpyxl") as writer_tpl:  # Menulis templat ke Excel
                    df_contoh_tpl.to_excel(writer_tpl, sheet_name="Templat_Soal_SKD", index=False)  # Sheet templat utama
                csv_tpl_bytes = df_contoh_tpl.to_csv(index=False).encode("utf-8-sig")  # Menyiapkan versi CSV UTF-8 BOM

                c_dl1, c_dl2 = st.columns(2)  # Dua tombol unduhan templat Excel & CSV
                c_dl1.download_button(
                    label="⬇️ Download Templat Soal (.xlsx)",
                    data=buf_xlsx.getvalue(),
                    file_name="Templat_Soal_CPNS_SKD_BKN.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
                c_dl2.download_button(
                    label="⬇️ Download Templat Soal (.csv)",
                    data=csv_tpl_bytes,
                    file_name="Templat_Soal_CPNS_SKD_BKN.csv",
                    mime="text/csv",
                    use_container_width=True
                )

                file_upload_tpl = st.file_uploader(  # Widget unggah berkas templat soal (.xlsx atau .csv)
                    "Upload Berkas Templat Soal (.xlsx atau .csv) sesuai struktur kolom di atas:",
                    type=["xlsx", "csv"],
                    key="uploader_templat_soal"
                )
                if file_upload_tpl is not None:  # Memproses berkas yang diunggah Admin/Operator
                    try:
                        if file_upload_tpl.name.lower().endswith(".xlsx"):  # Membaca format Excel
                            df_imp = pd.read_excel(file_upload_tpl)
                        else:  # Membaca format CSV
                            df_imp = pd.read_csv(file_upload_tpl)
                        df_imp.columns = [str(c).strip() for c in df_imp.columns]  # Membersihkan spasi nama kolom
                        kolom_kurang = [k for k in kolom_templat_soal if k not in df_imp.columns]  # Cek kelengkapan 11 kolom
                        if kolom_kurang:
                            st.error(f"Format kolom belum sesuai. Kolom yang kurang: {', '.join(kolom_kurang)}")
                        else:
                            st.dataframe(df_imp[kolom_templat_soal].head(5), use_container_width=True, hide_index=True)
                            if st.button("🚀 Impor & Tambahkan Semua Soal ke Bank Soal", type="primary", use_container_width=True):
                                df_s_old = pd.read_csv(FILE_SOAL, dtype={"Kode_Soal": str})
                                urutan_awal = len(df_s_old)
                                baris_impor_list = []
                                for idx_r, r_in in df_imp.iterrows():
                                    sub_imp = str(r_in.get("Kategori_Tes", "TWK")).strip().upper()
                                    if sub_imp not in ["TWK", "TIU", "TKP"]:
                                        sub_imp = "TWK"
                                    diff_imp = sanitasi_teks_aman(r_in.get("Tingkat Soal", "Sedang"), 30) or "Sedang"
                                    bagian_imp = sanitasi_teks_aman(r_in.get("Bagian", "Umum"), 120) or "Umum"
                                    soal_imp = sanitasi_teks_aman(r_in.get("Soal", ""), 2000)
                                    if not soal_imp or soal_imp.lower() == "nan":
                                        continue
                                    kunci_raw = str(r_in.get("Kunci_Jawaban", "A")).strip().upper()
                                    kunci_huruf = kunci_raw[0] if kunci_raw and kunci_raw[0] in ["A", "B", "C", "D", "E"] else "A"

                                    if sub_imp == "TKP":  # Pembobotan bergradasi 1-5 khusus TKP
                                        opsi_skr_imp = {"A": 1, "B": 1, "C": 1, "D": 1, "E": 1}
                                        cocok_bobot = re.findall(r"([A-E])\s*:\s*([1-5])", kunci_raw)
                                        if cocok_bobot:  # Jika admin menulis format A:5,B:4,C:3,D:2,E:1
                                            for h_b, n_b in cocok_bobot:
                                                opsi_skr_imp[h_b] = int(n_b)
                                            kunci_huruf = max(opsi_skr_imp, key=opsi_skr_imp.get)
                                        else:  # Distribusi otomatis 5 untuk kunci utama & 4..1 untuk opsi lainnya
                                            sisa_nilai = [4, 3, 2, 1]
                                            idx_sisa = 0
                                            for h_opt in ["A", "B", "C", "D", "E"]:
                                                if h_opt == kunci_huruf:
                                                    opsi_skr_imp[h_opt] = 5
                                                else:
                                                    opsi_skr_imp[h_opt] = sisa_nilai[idx_sisa]
                                                    idx_sisa += 1
                                    else:  # Pembobotan TWK & TIU (Benar = 5, Salah/Kosong = 0)
                                        opsi_skr_imp = {h_opt: (5 if h_opt == kunci_huruf else 0) for h_opt in ["A", "B", "C", "D", "E"]}

                                    urutan_awal += 1
                                    baris_impor_list.append({
                                        "Kode_Soal": f"{sub_imp}-{urutan_awal:03d}",
                                        "Subtes": sub_imp,
                                        "Topik": bagian_imp,
                                        "Tingkat_Kesulitan": diff_imp,
                                        "Pertanyaan": soal_imp,
                                        "Opsi_A": sanitasi_teks_aman(r_in.get("Pilihan Jawaban A", ""), 600),
                                        "Opsi_B": sanitasi_teks_aman(r_in.get("Pilihan Jawaban B", ""), 600),
                                        "Opsi_C": sanitasi_teks_aman(r_in.get("Pilihan Jawaban C", ""), 600),
                                        "Opsi_D": sanitasi_teks_aman(r_in.get("Pilihan Jawaban D", ""), 600),
                                        "Opsi_E": sanitasi_teks_aman(r_in.get("Pilihan Jawaban E", ""), 600),
                                        "Kunci_Jawaban": kunci_huruf,
                                        "Skor_A": opsi_skr_imp["A"],
                                        "Skor_B": opsi_skr_imp["B"],
                                        "Skor_C": opsi_skr_imp["C"],
                                        "Skor_D": opsi_skr_imp["D"],
                                        "Skor_E": opsi_skr_imp["E"],
                                        "Skor_Opsi_JSON": json.dumps(opsi_skr_imp),
                                        "Pembahasan": sanitasi_teks_aman(r_in.get("Pembahasan", ""), 1500),
                                        "Gambar_Path": ""
                                    })

                                if baris_impor_list:
                                    simpan_csv_multiuser_aman(pd.concat([df_s_old, pd.DataFrame(baris_impor_list)], ignore_index=True), FILE_SOAL)
                                    catat_audit_keamanan("IMPOR_TEMPLAT_SOAL", ADMIN_EMAIL_UTAMA, f"Impor {len(baris_impor_list)} soal baru tervalidasi", "BERHASIL")
                                    st.cache_data.clear()
                                    st.success(f"Berhasil mengimpor {len(baris_impor_list)} butir soal baru ke Bank Soal SKD!")
                                    st.rerun()
                                else:
                                    st.warning("Tidak ditemukan baris soal valid untuk diimpor.")
                    except Exception as err_imp:
                        st.error(f"Gagal memproses berkas templat soal: {err_imp}")

                st.markdown("---")
                st.markdown("#### ➕ Tambah Butir Soal Baru (Dengan Pengaturan Bobot Skor 1–5 Khusus TKP)")
                with st.form("form_tambah_soal_admin"):
                    c_s1, c_s2, c_s3 = st.columns(3)
                    sub_baru = c_s1.selectbox("Subtes SKD", ["TWK", "TIU", "TKP"])
                    topik_baru = c_s2.text_input("Topik Kompetensi", value="Pelayanan Publik")
                    diff_baru = c_s3.selectbox("Tingkat Kesulitan", ["Mudah", "Sedang", "HOTS"])
                    tanya_baru = st.text_area("Narasi Pertanyaan Soal")

                    st.markdown("**Pilihan Jawaban & Pengaturan Bobot Skor (Aturan BKN: TKP bernilai 1–5, Tidak Menjawab = 0)**")
                    opsi_txt, opsi_skr = {}, {}
                    for hrf, def_nil in [("A", 5), ("B", 4), ("C", 3), ("D", 2), ("E", 1)]:
                        ca, cb = st.columns([3.5, 1.0])
                        opsi_txt[hrf] = ca.text_input(f"Teks Pilihan {hrf}", key=f"adm_opt_{hrf}")
                        if sub_baru == "TKP":
                            opsi_skr[hrf] = cb.selectbox(f"Bobot {hrf} (1–5)", [5, 4, 3, 2, 1], index=[5, 4, 3, 2, 1].index(def_nil), key=f"adm_skr_{hrf}")
                        else:
                            opsi_skr[hrf] = cb.selectbox(f"Bobot {hrf} (0 atau 5)", [5, 0], index=(0 if hrf == "A" else 1), key=f"adm_skr_{hrf}")

                    bahas_baru = st.text_area("Pembahasan Kunci Jawaban")
                    if st.form_submit_button("💾 Simpan Butir Soal ke Bank Soal", type="primary"):
                        if tanya_baru.strip():
                            df_s_old = pd.read_csv(FILE_SOAL, dtype={"Kode_Soal": str})
                            kunci_opt = max(opsi_skr, key=opsi_skr.get)
                            kode_baru = f"{sub_baru}-{len(df_s_old)+1:03d}"
                            baris_s = pd.DataFrame([{
                                "Kode_Soal": kode_baru, "Subtes": sub_baru, "Topik": sanitasi_teks_aman(topik_baru, 120), "Tingkat_Kesulitan": diff_baru,
                                "Pertanyaan": sanitasi_teks_aman(tanya_baru, 2000),
                                "Opsi_A": sanitasi_teks_aman(opsi_txt["A"], 600), "Opsi_B": sanitasi_teks_aman(opsi_txt["B"], 600),
                                "Opsi_C": sanitasi_teks_aman(opsi_txt["C"], 600), "Opsi_D": sanitasi_teks_aman(opsi_txt["D"], 600),
                                "Opsi_E": sanitasi_teks_aman(opsi_txt["E"], 600),
                                "Kunci_Jawaban": kunci_opt,
                                "Skor_A": opsi_skr["A"], "Skor_B": opsi_skr["B"], "Skor_C": opsi_skr["C"], "Skor_D": opsi_skr["D"], "Skor_E": opsi_skr["E"],
                                "Skor_Opsi_JSON": json.dumps(opsi_skr), "Pembahasan": sanitasi_teks_aman(bahas_baru, 1500), "Gambar_Path": ""
                            }])
                            simpan_csv_multiuser_aman(pd.concat([df_s_old, baris_s], ignore_index=True), FILE_SOAL)
                            st.cache_data.clear()
                            st.success(f"Soal {kode_baru} berhasil disimpan dengan bobot skor {opsi_skr}!")
                            st.rerun()

                st.markdown("---")
                st.markdown("#### 🔍 Pencarian, Filter, Centang Massal, Edit & Hapus Bank Soal Tersimpan")
                df_s_view = pd.read_csv(FILE_SOAL, dtype={"Kode_Soal": str})
                c_f_s1, c_f_s2, c_f_s3 = st.columns([1.0, 1.0, 2.0])
                f_sub = c_f_s1.selectbox("Filter Subtes", ["Semua", "TWK", "TIU", "TKP"], key="flt_sub_adm")
                f_diff = c_f_s2.selectbox("Filter Tingkat Soal", ["Semua", "Mudah", "Sedang", "HOTS"], key="flt_diff_adm")
                q_cari_soal = c_f_s3.text_input("🔎 Cari Kode, Topik, atau Isi Soal", placeholder="Ketik kata kunci soal...", key="cari_soal_adm")

                if f_sub != "Semua":
                    df_s_view = df_s_view[df_s_view["Subtes"] == f_sub].copy()
                if f_diff != "Semua":
                    df_s_view = df_s_view[df_s_view["Tingkat_Kesulitan"] == f_diff].copy()
                if q_cari_soal.strip():
                    kw_s = q_cari_soal.strip().lower()
                    mask_s = (
                        df_s_view["Kode_Soal"].astype(str).str.lower().str.contains(kw_s, na=False) |
                        df_s_view["Topik"].astype(str).str.lower().str.contains(kw_s, na=False) |
                        df_s_view["Pertanyaan"].astype(str).str.lower().str.contains(kw_s, na=False)
                    )
                    df_s_view = df_s_view[mask_s].copy()

                df_s_editor = df_s_view[["Kode_Soal", "Subtes", "Topik", "Tingkat_Kesulitan", "Pertanyaan", "Kunci_Jawaban", "Skor_A", "Skor_B", "Skor_C", "Skor_D", "Skor_E"]].copy()
                df_s_editor.insert(0, "Pilih", False)

                edited_soal_df = st.data_editor(
                    df_s_editor,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Pilih": st.column_config.CheckboxColumn("Pilih", help="Centang soal yang ingin dihapus massal", default=False)
                    },
                    disabled=["Kode_Soal", "Subtes", "Topik", "Tingkat_Kesulitan", "Pertanyaan", "Kunci_Jawaban", "Skor_A", "Skor_B", "Skor_C", "Skor_D", "Skor_E"],
                    key="editor_tabel_soal_admin"
                )

                kode_tercentang = edited_soal_df[edited_soal_df["Pilih"] == True]["Kode_Soal"].tolist()
                if st.button(f"🗑️ Hapus Semua Soal yang Tercentang ({len(kode_tercentang)} Terpilih)", type="secondary", use_container_width=True):
                    if not kode_tercentang:
                        st.warning("Silakan centang minimal satu soal pada kolom 'Pilih' di tabel atas sebelum menghapus.")
                    else:
                        df_s_full = pd.read_csv(FILE_SOAL, dtype={"Kode_Soal": str})
                        df_s_sisa = df_s_full[~df_s_full["Kode_Soal"].isin(kode_tercentang)].copy()
                        simpan_csv_multiuser_aman(df_s_sisa, FILE_SOAL)
                        st.cache_data.clear()
                        st.success(f"Berhasil menghapus {len(kode_tercentang)} soal yang tercentang ({', '.join(kode_tercentang[:5])}{'...' if len(kode_tercentang) > 5 else ''})!")
                        st.rerun()

                st.markdown("#### ✏️ Edit Soal atau Hapus Soal Satuan")
                df_s_all_edit = pd.read_csv(FILE_SOAL, dtype={"Kode_Soal": str})
                if len(df_s_all_edit) > 0:
                    opsi_pilih_edit = [f"{r['Kode_Soal']} | [{r['Subtes']}] {str(r['Pertanyaan'])[:65]}..." for _, r in df_s_all_edit.iterrows()]
                    pilihan_edit_lbl = st.selectbox("Pilih Butir Soal untuk Diedit / Dihapus:", opsi_pilih_edit, key="sel_edit_soal_adm")
                    kode_target_edit = pilihan_edit_lbl.split(" | ")[0].strip()
                    baris_edit = df_s_all_edit[df_s_all_edit["Kode_Soal"] == kode_target_edit].iloc[0]

                    with st.form("form_edit_hapus_soal_satuan"):
                        ce1, ce2, ce3 = st.columns(3)
                        sub_ed = ce1.selectbox("Subtes", ["TWK", "TIU", "TKP"], index=["TWK", "TIU", "TKP"].index(str(baris_edit["Subtes"])))
                        topik_ed = ce2.text_input("Topik / Bagian", value=str(baris_edit["Topik"]))
                        diff_ed_list = ["Mudah", "Sedang", "HOTS"]
                        idx_diff_ed = diff_ed_list.index(str(baris_edit["Tingkat_Kesulitan"])) if str(baris_edit["Tingkat_Kesulitan"]) in diff_ed_list else 1
                        diff_ed = ce3.selectbox("Tingkat Soal", diff_ed_list, index=idx_diff_ed)

                        tanya_ed = st.text_area("Narasi Pertanyaan", value=str(baris_edit["Pertanyaan"]))
                        opsi_ed_txt, opsi_ed_skr = {}, {}
                        for hrf in ["A", "B", "C", "D", "E"]:
                            cea, ceb = st.columns([3.5, 1.0])
                            opsi_ed_txt[hrf] = cea.text_input(f"Pilihan Jawaban {hrf}", value=str(baris_edit[f"Opsi_{hrf}"]), key=f"ed_opt_{kode_target_edit}_{hrf}")
                            nilai_lama = int(baris_edit[f"Skor_{hrf}"])
                            if sub_ed == "TKP":
                                daftar_bobot_tkp = [5, 4, 3, 2, 1]
                                idx_b_tkp = daftar_bobot_tkp.index(nilai_lama) if nilai_lama in daftar_bobot_tkp else 4
                                opsi_ed_skr[hrf] = ceb.selectbox(f"Bobot {hrf} (1–5)", daftar_bobot_tkp, index=idx_b_tkp, key=f"ed_skr_{kode_target_edit}_{hrf}")
                            else:
                                opsi_ed_skr[hrf] = ceb.selectbox(f"Bobot {hrf} (0 atau 5)", [5, 0], index=(0 if nilai_lama == 5 else 1), key=f"ed_skr_{kode_target_edit}_{hrf}")

                        bahas_ed = st.text_area("Pembahasan", value=str(baris_edit["Pembahasan"]))
                        btn_ed_col1, btn_ed_col2 = st.columns(2)
                        simpan_edit_btn = btn_ed_col1.form_submit_button("💾 Simpan Perubahan Edit Soal", type="primary", use_container_width=True)
                        hapus_satu_btn = btn_ed_col2.form_submit_button("🗑️ Hapus Soal Ini", use_container_width=True)

                        if simpan_edit_btn:
                            kunci_baru_ed = max(opsi_ed_skr, key=opsi_ed_skr.get)
                            idx_loc = df_s_all_edit[df_s_all_edit["Kode_Soal"] == kode_target_edit].index
                            df_s_all_edit.loc[idx_loc, "Subtes"] = sub_ed
                            df_s_all_edit.loc[idx_loc, "Topik"] = sanitasi_teks_aman(topik_ed, 120)
                            df_s_all_edit.loc[idx_loc, "Tingkat_Kesulitan"] = diff_ed
                            df_s_all_edit.loc[idx_loc, "Pertanyaan"] = sanitasi_teks_aman(tanya_ed, 2000)
                            for hrf in ["A", "B", "C", "D", "E"]:
                                df_s_all_edit.loc[idx_loc, f"Opsi_{hrf}"] = sanitasi_teks_aman(opsi_ed_txt[hrf], 600)
                                df_s_all_edit.loc[idx_loc, f"Skor_{hrf}"] = opsi_ed_skr[hrf]
                            df_s_all_edit.loc[idx_loc, "Kunci_Jawaban"] = kunci_baru_ed
                            df_s_all_edit.loc[idx_loc, "Skor_Opsi_JSON"] = json.dumps(opsi_ed_skr)
                            df_s_all_edit.loc[idx_loc, "Pembahasan"] = sanitasi_teks_aman(bahas_ed, 1500)
                            simpan_csv_multiuser_aman(df_s_all_edit, FILE_SOAL)
                            st.cache_data.clear()
                            st.success(f"Perubahan pada soal {kode_target_edit} berhasil disimpan!")
                            st.rerun()

                        if hapus_satu_btn:
                            df_s_sisa_satu = df_s_all_edit[df_s_all_edit["Kode_Soal"] != kode_target_edit].copy()
                            simpan_csv_multiuser_aman(df_s_sisa_satu, FILE_SOAL)
                            st.cache_data.clear()
                            st.success(f"Soal {kode_target_edit} berhasil dihapus dari Bank Soal!")
                            st.rerun()

            with sub_adm[1]:  # SUB-TAB 2: PENCARIAN, FILTER, CENTANG, EDIT & HAPUS MASSAL PESERTA
                st.markdown("#### 👥 Pencarian, Filter & Manajemen Tabel Peserta (Centang Massal, Verifikasi, Edit & Hapus)")
                df_u_adm = pd.read_csv(FILE_USERS, dtype={"No_HP": str, "User_ID": str})
                if "Tier_Akun" in df_u_adm.columns:
                    df_u_adm["Tier_Akun"] = df_u_adm["Tier_Akun"].replace({"Berbayar": "Premium"})
                if "No_HP" in df_u_adm.columns:
                    df_u_adm["No_HP"] = df_u_adm["No_HP"].fillna("").astype(str).str.replace(r"\.0$", "", regex=True)
                if len(df_u_adm) == 0:
                    st.info("Belum ada data peserta yang tercatat.")
                else:
                    c_fu1, c_fu2, c_fu3 = st.columns([1.0, 1.0, 2.0])
                    flt_ver_u = c_fu1.selectbox("Filter Status Verifikasi", ["Semua", "Terverifikasi", "Menunggu Verifikasi"], key="flt_ver_u_adm")
                    flt_tier_u = c_fu2.selectbox("Filter Tier Akun", ["Semua", "Gratis", "Premium"], key="flt_tier_u_adm")
                    q_cari_u = c_fu3.text_input("🔎 Cari ID, Nama, Email, atau Instansi", placeholder="Ketik kata kunci peserta...", key="cari_u_adm")

                    df_u_view = df_u_adm.copy()
                    if flt_ver_u != "Semua":
                        df_u_view = df_u_view[df_u_view["Status_Verifikasi"] == flt_ver_u].copy()
                    if flt_tier_u != "Semua":
                        df_u_view = df_u_view[df_u_view["Tier_Akun"] == flt_tier_u].copy()
                    if q_cari_u.strip():
                        kw_u = q_cari_u.strip().lower()
                        mask_u = (
                            df_u_view["User_ID"].astype(str).str.lower().str.contains(kw_u, na=False) |
                            df_u_view["Nama"].astype(str).str.lower().str.contains(kw_u, na=False) |
                            df_u_view["Email"].astype(str).str.lower().str.contains(kw_u, na=False) |
                            df_u_view["Instansi_Tujuan"].astype(str).str.lower().str.contains(kw_u, na=False)
                        )
                        df_u_view = df_u_view[mask_u].copy()

                    df_u_editor = df_u_view.copy()
                    df_u_editor.insert(0, "Pilih", False)
                    edited_user_df = st.data_editor(
                        df_u_editor,
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "Pilih": st.column_config.CheckboxColumn("Pilih", help="Centang peserta yang ingin dihapus massal", default=False)
                        },
                        disabled=[c for c in df_u_adm.columns],
                        key="editor_tabel_peserta_admin"
                    )

                    uid_tercentang = edited_user_df[edited_user_df["Pilih"] == True]["User_ID"].tolist()
                    if st.button(f"🗑️ Hapus Semua Peserta yang Tercentang ({len(uid_tercentang)} Terpilih)", type="secondary", use_container_width=True, key="btn_hps_massal_user"):
                        if not uid_tercentang:
                            st.warning("Silakan centang minimal satu baris peserta pada kolom 'Pilih' sebelum menghapus.")
                        else:
                            df_u_sisa = df_u_adm[~df_u_adm["User_ID"].isin(uid_tercentang)].copy()
                            simpan_csv_multiuser_aman(df_u_sisa, FILE_USERS)
                            st.cache_data.clear()
                            st.success(f"Berhasil menghapus {len(uid_tercentang)} data peserta yang tercentang!")
                            st.rerun()

                    st.markdown("#### ✏️ Edit Data Peserta, Verifikasi Paket, atau Hapus Peserta Satuan")
                    opsi_pilih_user = [f"{r['User_ID']} | {r['Nama']} ({r['Email']}) — {r['Status_Verifikasi']}" for _, r in df_u_adm.iterrows()]
                    pilihan_user_lbl = st.selectbox("Pilih Peserta untuk Diedit / Diverifikasi / Dihapus:", opsi_pilih_user, key="sel_edit_user_adm")
                    uid_target_edit = pilihan_user_lbl.split(" | ")[0].strip()
                    baris_u_edit = df_u_adm[df_u_adm["User_ID"] == uid_target_edit].iloc[0]

                    with st.form("form_edit_hapus_user_satuan"):
                        cu1, cu2 = st.columns(2)
                        nama_u_ed = cu1.text_input("Nama Lengkap Peserta", value=str(baris_u_edit["Nama"]))
                        email_u_ed = cu2.text_input("Alamat Email", value=str(baris_u_edit["Email"]))
                        cu3, cu4, cu5 = st.columns(3)
                        hp_u_ed = cu3.text_input("Nomor WhatsApp", value=str(baris_u_edit["No_HP"]))
                        inst_u_ed = cu4.text_input("Instansi Tujuan", value=str(baris_u_edit["Instansi_Tujuan"]))
                        st_ver_list = ["Terverifikasi", "Menunggu Verifikasi"]
                        idx_ver_u = st_ver_list.index(str(baris_u_edit["Status_Verifikasi"])) if str(baris_u_edit["Status_Verifikasi"]) in st_ver_list else 0
                        ver_u_ed = cu5.selectbox("Status Verifikasi Akun", st_ver_list, index=idx_ver_u)

                        btn_u_c1, btn_u_c2 = st.columns(2)
                        simpan_u_btn = btn_u_c1.form_submit_button("💾 Simpan Perubahan Peserta", type="primary", use_container_width=True)
                        hapus_u_btn = btn_u_c2.form_submit_button("🗑️ Hapus Peserta Ini", use_container_width=True)

                        if simpan_u_btn:
                            idx_u_loc = df_u_adm[df_u_adm["User_ID"] == uid_target_edit].index
                            df_u_adm["No_HP"] = df_u_adm["No_HP"].astype(str)
                            df_u_adm.loc[idx_u_loc, "Nama"] = sanitasi_teks_aman(nama_u_ed, 120)
                            df_u_adm.loc[idx_u_loc, "Email"] = str(email_u_ed).strip().lower()
                            df_u_adm.loc[idx_u_loc, "No_HP"] = re.sub(r"[^0-9+]", "", str(hp_u_ed))[:20]
                            df_u_adm.loc[idx_u_loc, "Instansi_Tujuan"] = sanitasi_teks_aman(inst_u_ed, 120)
                            df_u_adm.loc[idx_u_loc, "Status_Verifikasi"] = str(ver_u_ed)
                            simpan_csv_multiuser_aman(df_u_adm, FILE_USERS)
                            catat_audit_keamanan("UPDATE_PESERTA", ADMIN_EMAIL_UTAMA, f"Pembaruan akun {uid_target_edit} -> {ver_u_ed}", "BERHASIL")
                            st.cache_data.clear()
                            st.success(f"Data peserta {uid_target_edit} berhasil diperbarui ({ver_u_ed})!")
                            st.rerun()

                        if hapus_u_btn:
                            df_u_sisa_satu = df_u_adm[df_u_adm["User_ID"] != uid_target_edit].copy()
                            simpan_csv_multiuser_aman(df_u_sisa_satu, FILE_USERS)
                            st.cache_data.clear()
                            st.success(f"Peserta {uid_target_edit} berhasil dihapus!")
                            st.rerun()

            with sub_adm[2]:  # SUB-TAB 3: PENCARIAN, FILTER, CENTANG, EDIT & HAPUS MASSAL NOTIFIKASI EMAIL
                st.markdown("#### 📧 Pencarian, Filter & Manajemen Kotak Masuk Notifikasi (Centang Massal, Edit & Hapus)")
                df_ntf_adm = muat_csv_aman(FILE_NOTIF, ["ID_Notif", "Waktu", "Tujuan_Email", "Nama_Peserta", "Email_Peserta", "Kategori_Pelamar", "Paket", "Status_Pengiriman"])
                if len(df_ntf_adm) == 0:
                    st.info("Belum ada catatan notifikasi pendaftaran yang masuk.")
                else:
                    c_fn1, c_fn2 = st.columns([1.2, 2.3])
                    opsi_kat_ntf = ["Semua"] + sorted(df_ntf_adm["Kategori_Pelamar"].dropna().unique().tolist())
                    flt_kat_ntf = c_fn1.selectbox("Filter Kategori Pelamar", opsi_kat_ntf, key="flt_kat_ntf_adm")
                    q_cari_ntf = c_fn2.text_input("🔎 Cari ID Notif, Nama Peserta, Paket, atau Status", placeholder="Ketik kata kunci notifikasi...", key="cari_ntf_adm")

                    df_ntf_view = df_ntf_adm.copy()
                    if flt_kat_ntf != "Semua":
                        df_ntf_view = df_ntf_view[df_ntf_view["Kategori_Pelamar"] == flt_kat_ntf].copy()
                    if q_cari_ntf.strip():
                        kw_n = q_cari_ntf.strip().lower()
                        mask_n = (
                            df_ntf_view["ID_Notif"].astype(str).str.lower().str.contains(kw_n, na=False) |
                            df_ntf_view["Nama_Peserta"].astype(str).str.lower().str.contains(kw_n, na=False) |
                            df_ntf_view["Paket"].astype(str).str.lower().str.contains(kw_n, na=False) |
                            df_ntf_view["Status_Pengiriman"].astype(str).str.lower().str.contains(kw_n, na=False)
                        )
                        df_ntf_view = df_ntf_view[mask_n].copy()

                    df_ntf_editor = df_ntf_view.copy()
                    df_ntf_editor.insert(0, "Pilih", False)
                    edited_ntf_df = st.data_editor(
                        df_ntf_editor,
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "Pilih": st.column_config.CheckboxColumn("Pilih", help="Centang notifikasi yang ingin dihapus massal", default=False)
                        },
                        disabled=[c for c in df_ntf_adm.columns],
                        key="editor_tabel_notif_admin"
                    )

                    ntf_tercentang = edited_ntf_df[edited_ntf_df["Pilih"] == True]["ID_Notif"].tolist()
                    if st.button(f"🗑️ Hapus Semua Notifikasi yang Tercentang ({len(ntf_tercentang)} Terpilih)", type="secondary", use_container_width=True, key="btn_hps_massal_ntf"):
                        if not ntf_tercentang:
                            st.warning("Silakan centang minimal satu baris notifikasi pada kolom 'Pilih' sebelum menghapus.")
                        else:
                            df_ntf_sisa = df_ntf_adm[~df_ntf_adm["ID_Notif"].isin(ntf_tercentang)].copy()
                            simpan_csv_multiuser_aman(df_ntf_sisa, FILE_NOTIF)
                            st.cache_data.clear()
                            st.success(f"Berhasil menghapus {len(ntf_tercentang)} log notifikasi yang tercentang!")
                            st.rerun()

                    st.markdown("#### ✏️ Edit Status Notifikasi atau Hapus Notifikasi Satuan")
                    opsi_pilih_ntf = [f"{r['ID_Notif']} | {r['Nama_Peserta']} ({r['Paket']}) — {r['Status_Pengiriman']}" for _, r in df_ntf_adm.iterrows()]
                    pilihan_ntf_lbl = st.selectbox("Pilih Log Notifikasi untuk Diedit / Dihapus:", opsi_pilih_ntf, key="sel_edit_ntf_adm")
                    id_ntf_target = pilihan_ntf_lbl.split(" | ")[0].strip()
                    baris_ntf_edit = df_ntf_adm[df_ntf_adm["ID_Notif"] == id_ntf_target].iloc[0]

                    with st.form("form_edit_hapus_ntf_satuan"):
                        cn1, cn2 = st.columns(2)
                        nama_ntf_ed = cn1.text_input("Nama Peserta pada Notifikasi", value=str(baris_ntf_edit["Nama_Peserta"]))
                        status_ntf_ed = cn2.text_input("Status Pengiriman / Tindak Lanjut", value=str(baris_ntf_edit["Status_Pengiriman"]))
                        btn_n_c1, btn_n_c2 = st.columns(2)
                        simpan_n_btn = btn_n_c1.form_submit_button("💾 Simpan Perubahan Notifikasi", type="primary", use_container_width=True)
                        hapus_n_btn = btn_n_c2.form_submit_button("🗑️ Hapus Notifikasi Ini", use_container_width=True)

                        if simpan_n_btn:
                            idx_n_loc = df_ntf_adm[df_ntf_adm["ID_Notif"] == id_ntf_target].index
                            df_ntf_adm.loc[idx_n_loc, "Nama_Peserta"] = sanitasi_teks_aman(nama_ntf_ed, 120)
                            df_ntf_adm.loc[idx_n_loc, "Status_Pengiriman"] = sanitasi_teks_aman(status_ntf_ed, 150)
                            simpan_csv_multiuser_aman(df_ntf_adm, FILE_NOTIF)
                            st.cache_data.clear()
                            st.success(f"Log notifikasi {id_ntf_target} berhasil diperbarui!")
                            st.rerun()

                        if hapus_n_btn:
                            df_ntf_sisa_satu = df_ntf_adm[df_ntf_adm["ID_Notif"] != id_ntf_target].copy()
                            simpan_csv_multiuser_aman(df_ntf_sisa_satu, FILE_NOTIF)
                            st.cache_data.clear()
                            st.success(f"Log notifikasi {id_ntf_target} berhasil dihapus!")
                            st.rerun()

            with sub_adm[3]:  # SUB-TAB 4: PENERBITAN, PENCARIAN, FILTER, CENTANG, EDIT & HAPUS MASSAL PENGUMUMAN
                st.markdown("#### 📢 Terbitkan Pengumuman Resmi / Materi Ajar Baru")
                with st.form("form_info_baru"):
                    kat_i = st.selectbox("Kategori", ["Pengumuman Resmi", "Materi Ajar Strategis"])
                    jdl_i = st.text_input("Judul Informasi")
                    isi_i = st.text_area("Isi Pengumuman / Materi")
                    if st.form_submit_button("📢 Terbitkan Sekarang", type="primary"):
                        if jdl_i.strip():
                            df_i_old = muat_csv_aman(FILE_INFO, ["ID_Info", "Kategori", "Judul", "Konten", "Penulis", "Tanggal"])
                            row_i = pd.DataFrame([{
                                "ID_Info": f"INF-{len(df_i_old)+1:03d}", "Kategori": kat_i, "Judul": sanitasi_teks_aman(jdl_i, 200),
                                "Konten": sanitasi_teks_aman(isi_i, 2000), "Penulis": "SAHABAT CPNS", "Tanggal": datetime.now().strftime("%Y-%m-%d")
                            }])
                            simpan_csv_multiuser_aman(pd.concat([df_i_old, row_i], ignore_index=True), FILE_INFO)
                            st.cache_data.clear()
                            st.success("Pengumuman berhasil diterbitkan oleh SAHABAT CPNS!")
                            st.rerun()

                st.markdown("---")
                st.markdown("#### 📋 Pencarian, Filter & Tabel Pengumuman/Materi (Centang Massal, Edit & Hapus)")
                df_inf_adm = muat_csv_aman(FILE_INFO, ["ID_Info", "Kategori", "Judul", "Konten", "Penulis", "Tanggal"])
                if len(df_inf_adm) == 0:
                    st.info("Belum ada pengumuman atau materi yang tersimpan.")
                else:
                    c_fi1, c_fi2 = st.columns([1.2, 2.3])
                    flt_kat_inf = c_fi1.selectbox("Filter Kategori Informasi", ["Semua", "Pengumuman Resmi", "Materi Ajar Strategis"], key="flt_kat_inf_adm")
                    q_cari_inf = c_fi2.text_input("🔎 Cari ID, Judul, atau Isi Pengumuman/Materi", placeholder="Ketik kata kunci informasi...", key="cari_inf_adm")

                    df_inf_view = df_inf_adm.copy()
                    if flt_kat_inf != "Semua":
                        df_inf_view = df_inf_view[df_inf_view["Kategori"] == flt_kat_inf].copy()
                    if q_cari_inf.strip():
                        kw_i = q_cari_inf.strip().lower()
                        mask_i = (
                            df_inf_view["ID_Info"].astype(str).str.lower().str.contains(kw_i, na=False) |
                            df_inf_view["Judul"].astype(str).str.lower().str.contains(kw_i, na=False) |
                            df_inf_view["Konten"].astype(str).str.lower().str.contains(kw_i, na=False)
                        )
                        df_inf_view = df_inf_view[mask_i].copy()

                    df_inf_editor = df_inf_view.copy()
                    df_inf_editor.insert(0, "Pilih", False)
                    edited_inf_df = st.data_editor(
                        df_inf_editor,
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "Pilih": st.column_config.CheckboxColumn("Pilih", help="Centang pengumuman yang ingin dihapus massal", default=False)
                        },
                        disabled=[c for c in df_inf_adm.columns],
                        key="editor_tabel_info_admin"
                    )

                    inf_tercentang = edited_inf_df[edited_inf_df["Pilih"] == True]["ID_Info"].tolist()
                    if st.button(f"🗑️ Hapus Semua Pengumuman yang Tercentang ({len(inf_tercentang)} Terpilih)", type="secondary", use_container_width=True, key="btn_hps_massal_inf"):
                        if not inf_tercentang:
                            st.warning("Silakan centang minimal satu baris pengumuman pada kolom 'Pilih' sebelum menghapus.")
                        else:
                            df_inf_sisa = df_inf_adm[~df_inf_adm["ID_Info"].isin(inf_tercentang)].copy()
                            simpan_csv_multiuser_aman(df_inf_sisa, FILE_INFO)
                            st.cache_data.clear()
                            st.success(f"Berhasil menghapus {len(inf_tercentang)} pengumuman yang tercentang!")
                            st.rerun()

                    st.markdown("#### ✏️ Edit Pengumuman / Materi atau Hapus Satuan")
                    opsi_pilih_inf = [f"{r['ID_Info']} | [{r['Kategori']}] {r['Judul']}" for _, r in df_inf_adm.iterrows()]
                    pilihan_inf_lbl = st.selectbox("Pilih Pengumuman / Materi untuk Diedit / Dihapus:", opsi_pilih_inf, key="sel_edit_inf_adm")
                    id_inf_target = pilihan_inf_lbl.split(" | ")[0].strip()
                    baris_inf_edit = df_inf_adm[df_inf_adm["ID_Info"] == id_inf_target].iloc[0]

                    with st.form("form_edit_hapus_inf_satuan"):
                        ci1, ci2 = st.columns([1.2, 2.5])
                        kat_i_list = ["Pengumuman Resmi", "Materi Ajar Strategis"]
                        idx_kat_i = kat_i_list.index(str(baris_inf_edit["Kategori"])) if str(baris_inf_edit["Kategori"]) in kat_i_list else 0
                        kat_i_ed = ci1.selectbox("Kategori", kat_i_list, index=idx_kat_i)
                        jdl_i_ed = ci2.text_input("Judul Informasi", value=str(baris_inf_edit["Judul"]))
                        isi_i_ed = st.text_area("Isi Pengumuman / Materi", value=str(baris_inf_edit["Konten"]))

                        btn_i_c1, btn_i_c2 = st.columns(2)
                        simpan_i_btn = btn_i_c1.form_submit_button("💾 Simpan Perubahan Pengumuman", type="primary", use_container_width=True)
                        hapus_i_btn = btn_i_c2.form_submit_button("🗑️ Hapus Pengumuman Ini", use_container_width=True)

                        if simpan_i_btn:
                            idx_i_loc = df_inf_adm[df_inf_adm["ID_Info"] == id_inf_target].index
                            df_inf_adm.loc[idx_i_loc, "Kategori"] = kat_i_ed
                            df_inf_adm.loc[idx_i_loc, "Judul"] = sanitasi_teks_aman(jdl_i_ed, 200)
                            df_inf_adm.loc[idx_i_loc, "Konten"] = sanitasi_teks_aman(isi_i_ed, 2000)
                            simpan_csv_multiuser_aman(df_inf_adm, FILE_INFO)
                            st.cache_data.clear()
                            st.success(f"Pengumuman {id_inf_target} berhasil diperbarui!")
                            st.rerun()

                        if hapus_i_btn:
                            df_inf_sisa_satu = df_inf_adm[df_inf_adm["ID_Info"] != id_inf_target].copy()
                            simpan_csv_multiuser_aman(df_inf_sisa_satu, FILE_INFO)
                            st.cache_data.clear()
                            st.success(f"Pengumuman {id_inf_target} berhasil dihapus!")
                            st.rerun()

            with sub_adm[4]:  # SUB-TAB 5: LOG AUDIT KEAMANAN & INTEGRITAS DATA
                st.markdown("#### 🛡️ Log Audit Keamanan Siber & Integritas Skor SHA-256")
                st.caption("Rekaman aktivitas sensitif (login admin, percobaan sandi gagal, registrasi, login ganda tertolak, dan tanda tangan digital SHA-256 hasil ujian).")
                df_sec_view = muat_csv_aman(FILE_AUDIT_SEC, ["ID_Audit", "Waktu", "Kategori_Event", "Aktor", "Detail_Aktivitas", "Status"])
                if len(df_sec_view) == 0:
                    st.info("Belum ada catatan peristiwa keamanan yang terekam.")
                else:
                    st.dataframe(df_sec_view.iloc[::-1], use_container_width=True, hide_index=True)