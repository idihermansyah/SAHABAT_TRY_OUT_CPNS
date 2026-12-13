import sqlite3
import os
import random
import hashlib
from datetime import datetime
import pandas as pd

DB_DIR = os.path.join(os.path.dirname(__file__), "data_persistent")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "sahabat_cpns_2026.db")

def hash_password(password: str) -> str:
    """Mengamankan kata sandi pengguna menggunakan SHA-256 + salt statis."""
    salted = f"SAHABAT_CPNS_2026::{password.strip()}"
    return hashlib.sha256(salted.encode("utf-8")).hexdigest()

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """Inisialisasi seluruh tabel ERD inti secara idempoten (zero data loss)."""
    conn = get_connection()
    cur = conn.cursor()

    # 1. Tabel Users (Mendukung Login/Registrasi, 6 Role, Disabilitas Netra, & Afirmasi KDKMP/KNMP)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nik TEXT UNIQUE NOT NULL,
        nama_lengkap TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL DEFAULT '',
        no_hp TEXT DEFAULT '',
        instansi_tujuan TEXT DEFAULT 'Umum / Instansi Pusat',
        role_tier TEXT NOT NULL DEFAULT 'Member Gratis',
        mode_disabilitas TEXT NOT NULL DEFAULT 'Umum (100 Menit)',
        jenis_formasi TEXT NOT NULL DEFAULT 'Umum',
        nilai_tpk_kdkmp INTEGER DEFAULT 0,
        skor_skd_2024 INTEGER DEFAULT 0,
        status_akun TEXT NOT NULL DEFAULT 'Aktif',
        last_login TEXT DEFAULT NULL,
        created_at TEXT NOT NULL
    )
    """)

    # Migrasi aman jika database lama belum memiliki kolom password_hash / no_hp / instansi_tujuan / last_login
    cur.execute("PRAGMA table_info(users)")
    existing_user_cols = [r[1] for r in cur.fetchall()]
    for col_name, col_def in [
        ("password_hash", "TEXT NOT NULL DEFAULT ''"),
        ("no_hp", "TEXT DEFAULT ''"),
        ("instansi_tujuan", "TEXT DEFAULT 'Umum / Instansi Pusat'"),
        ("last_login", "TEXT DEFAULT NULL"),
    ]:
        if col_name not in existing_user_cols:
            cur.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_def}")

    # 2. Tabel Questions (Bank Soal + Tingkatan Kesulitan + Sub-Materi KepmenPANRB 674/2026)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kode_soal TEXT UNIQUE NOT NULL,
        jenis_tes TEXT NOT NULL,          -- TWK, TIU, TKP, SKB
        sub_materi TEXT NOT NULL,         -- Sesuai Diktum F.1 & G.2 KepmenPANRB 674/2026
        difficulty_level TEXT NOT NULL,   -- Basic / Standard, Intermediate, HOTS & FR
        pertanyaan TEXT NOT NULL,
        opsi_a TEXT NOT NULL,
        opsi_b TEXT NOT NULL,
        opsi_c TEXT NOT NULL,
        opsi_d TEXT NOT NULL,
        opsi_e TEXT NOT NULL,
        bobot_a INTEGER NOT NULL DEFAULT 0,
        bobot_b INTEGER NOT NULL DEFAULT 0,
        bobot_c INTEGER NOT NULL DEFAULT 0,
        bobot_d INTEGER NOT NULL DEFAULT 0,
        bobot_e INTEGER NOT NULL DEFAULT 0,
        pembahasan TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    # 3. Tabel Exam Sessions (Riwayat & Analitik CAT BKN Tersimpan Permanen per NIK)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS exam_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_nik TEXT NOT NULL,
        kategori_ujian TEXT NOT NULL,
        skor_twk INTEGER DEFAULT 0,
        skor_tiu INTEGER DEFAULT 0,
        skor_tkp INTEGER DEFAULT 0,
        skor_skb_murni INTEGER DEFAULT 0,
        skor_skb_akhir REAL DEFAULT 0.0,
        status_pg TEXT NOT NULL,
        rekomendasi_ringkas TEXT DEFAULT '',
        waktu_selesai TEXT NOT NULL
    )
    """)

    # Migrasi aman jika kolom rekomendasi_ringkas belum ada
    cur.execute("PRAGMA table_info(exam_sessions)")
    existing_sess_cols = [r[1] for r in cur.fetchall()]
    if "rekomendasi_ringkas" not in existing_sess_cols:
        cur.execute("ALTER TABLE exam_sessions ADD COLUMN rekomendasi_ringkas TEXT DEFAULT ''")

    # 4. Tabel Exam Session Answers (Rincian Jawaban & Durasi Per Butir Soal Tersimpan Permanen)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS exam_session_answers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        kode_soal TEXT NOT NULL,
        jenis_tes TEXT NOT NULL,
        difficulty_level TEXT NOT NULL,
        jawaban_peserta TEXT NOT NULL,
        skor_diperoleh INTEGER NOT NULL DEFAULT 0,
        durasi_detik INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL,
        FOREIGN KEY (session_id) REFERENCES exam_sessions(id) ON DELETE CASCADE
    )
    """)

    # 5. Tabel Audit Logs (Mencatat Aktivitas Login, Registrasi, Upload Soal & Perubahan Data)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        actor_email TEXT NOT NULL,
        aksi TEXT NOT NULL,
        detail TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    conn.commit()
    seed_initial_data(conn)
    conn.close()

def log_activity(actor_email: str, aksi: str, detail: str):
    """Mencatat jejak aktivitas ke dalam database agar transparan dan teraudit."""
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute(
        "INSERT INTO audit_logs (actor_email, aksi, detail, created_at) VALUES (?, ?, ?, ?)",
        (actor_email, aksi, detail, now)
    )
    conn.commit()
    conn.close()

def register_new_user(nik, nama_lengkap, email, password, no_hp, instansi_tujuan, role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp=0, skor_skd_2024=0):
    """Mendaftarkan akun baru dan menyimpannya secara permanen ke tabel users."""
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        cur.execute("""
            INSERT INTO users (
                nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
                role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp,
                skor_skd_2024, status_akun, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
        """, (
            nik.strip(), nama_lengkap.strip(), email.strip().lower(), hash_password(password),
            no_hp.strip(), instansi_tujuan.strip(), role_tier, mode_disabilitas,
            jenis_formasi, int(nilai_tpk_kdkmp), int(skor_skd_2024), now
        ))
        conn.commit()
        conn.close()
        log_activity(email.strip().lower(), "REGISTRASI_AKUN", f"Pendaftaran member baru ({role_tier}) dengan NIK {nik}")
        return True, "Registrasi berhasil! Data Anda telah tersimpan di database. Silakan masuk (Login)."
    except sqlite3.IntegrityError as e:
        conn.close()
        if "nik" in str(e).lower():
            return False, "NIK sudah terdaftar dalam sistem. Silakan gunakan NIK lain atau masuk ke akun Anda."
        if "email" in str(e).lower():
            return False, "Email sudah terdaftar dalam sistem. Silakan gunakan email lain."
        return False, f"Gagal menyimpan data: {e}"
    except Exception as e:
        conn.close()
        return False, f"Terjadi kesalahan sistem: {e}"

def authenticate_user(identifier: str, password: str):
    """Memverifikasi login menggunakan Email atau NIK serta kata sandi terenkripsi."""
    conn = get_connection()
    cur = conn.cursor()
    ident = identifier.strip().lower()
    pw_hash = hash_password(password)
    cur.execute("""
        SELECT * FROM users
        WHERE (LOWER(email) = ? OR nik = ?) AND password_hash = ?
    """, (ident, identifier.strip(), pw_hash))
    row = cur.fetchone()
    if row:
        user_dict = dict(row)
        if user_dict["status_akun"] != "Aktif":
            conn.close()
            return False, "Akun Anda berstatus Nonaktif. Hubungi Operator untuk aktivasi."
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur.execute("UPDATE users SET last_login = ? WHERE id = ?", (now, user_dict["id"]))
        conn.commit()
        conn.close()
        log_activity(user_dict["email"], "LOGIN_BERHASIL", f"Login sebagai {user_dict['role_tier']}")
        return True, user_dict
    conn.close()
    return False, "Email/NIK atau Kata Sandi tidak sesuai."

def seed_initial_data(conn):
    """Mengisi data akun demo & bank soal awal hanya jika tabel masih kosong."""
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        default_pw = hash_password("123456")
        sample_users = [
            ("3201011508980001", "Rizky Pratama, S.Kom", "rizky.gold@sahabatcpns.id", default_pw, "081234567801", "Kementerian Keuangan", "Member Gold (SKD & SKB)", "Umum (100 Menit)", "Umum", 0, 432, "Aktif", now),
            ("3201012204990002", "Anisa Rahmawati, S.E.", "anisa.skd@sahabatcpns.id", default_pw, "081234567802", "Kementerian PANRB", "Member Premium SKD", "Umum (100 Menit)", "Umum", 0, 0, "Aktif", now),
            ("3201011011970003", "Dimas Anggara, S.Kep", "dimas.skb@sahabatcpns.id", default_pw, "081234567803", "Kementerian Kesehatan", "Member Premium SKB", "Umum (100 Menit)", "KDKMP / KNMP", 132, 418, "Aktif", now),
            ("3201010505000004", "Siti Nurhaliza", "siti.gratis@sahabatcpns.id", default_pw, "081234567804", "Pemprov DKI Jakarta", "Member Gratis", "Disabilitas Sensorik Netra (130 Menit)", "Disabilitas", 0, 0, "Aktif", now),
            ("3201010101900099", "Admin Operator BKN-Sim", "operator@sahabatcpns.id", default_pw, "081234567899", "Pusat Sistem CAT", "Member Operator", "Umum (100 Menit)", "Umum", 0, 0, "Aktif", now),
        ]
        cur.executemany("""
            INSERT INTO users (
                nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
                role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp,
                skor_skd_2024, status_akun, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_users)

    cur.execute("SELECT COUNT(*) FROM questions")
    if cur.fetchone()[0] == 0:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sample_questions = [
            ("TWK-2026-001", "TWK", "Bahasa Indonesia", "Basic / Standard",
             "Perbaikan penulisan kata tidak baku dalam kalimat: 'Instansi pemerintah terus berupaya meminimalisir praktik maladministrasi pelayanan publik' sesuai EYD V adalah...",
             "Mengubah 'praktik' menjadi 'praktek'",
             "Mengubah 'meminimalisir' menjadi 'meminimalkan'",
             "Mengubah 'maladministrasi' menjadi 'mal-administrasi'",
             "Mengubah 'instansi' menjadi 'instasi'",
             "Mengubah 'pelayanan' menjadi 'pelayan'",
             0, 5, 0, 0, 0,
             "Menurut KBBI dan EYD V, bentuk baku dari kata serapan 'meminimalisir' adalah 'meminimalkan'.", now),

            ("TWK-2026-002", "TWK", "Empat Konsensus Kebangsaan", "Intermediate",
             "Kewenangan memutus sengketa kewenangan lembaga negara yang kewenangannya diberikan oleh UUD NRI Tahun 1945 dimiliki oleh...",
             "Mahkamah Agung", "Mahkamah Konstitusi", "Komisi Yudisial", "Majelis Permusyawaratan Rakyat", "Dewan Perwakilan Daerah",
             0, 5, 0, 0, 0,
             "Pasal 24C ayat (1) UUD NRI Tahun 1945 menegaskan kewenangan Mahkamah Konstitusi.", now),

            ("TWK-2026-003", "TWK", "Integritas", "HOTS & FR",
             "Seorang pejabat pembuat komitmen menolak tawaran gratifikasi berupa fasilitas perjalanan dari vendor pemenang tender meskipun dilakukan di luar jam dinas. Sikap ini mencerminkan keselarasan prinsip integritas pada aspek...",
             "Kepatuhan administratif semata",
             "Konsistensi moral dan tanggung jawab publik di atas kepentingan pribadi",
             "Loyalitas kepada rekanan kerja",
             "Kehati-hatian terhadap sanksi sosial",
             "Efisiensi anggaran perjalanan dinas",
             0, 5, 0, 0, 0,
             "Integritas menuntut keselarasan pikiran, perkataan, dan tindakan berlandaskan kejujuran serta komitmen terhadap kepentingan negara.", now),

            ("TIU-2026-001", "TIU", "Verbal - Penalaran Induktif", "HOTS & FR",
             "Data evaluasi PTSP 4 triwulan menunjukkan setiap pemangkasan waktu antrean digital di bawah 10 menit diikuti kenaikan indeks kepuasan masyarakat rata-rata 14% dan penurunan keluhan 35%. Generalisasi induktif yang paling berpeluang benar adalah...",
             "Seluruh keluhan masyarakat hanya disebabkan antrean fisik.",
             "Efisiensi waktu tunggu layanan digital berkorelasi kuat dengan peningkatan kepuasan publik.",
             "Loket fisik harus dihapuskan di seluruh instansi pemerintah.",
             "Indeks kepuasan pasti mencapai 100% jika antrean ditiadakan.",
             "Layanan non-digital tidak pernah menghasilkan kepuasan masyarakat.",
             0, 5, 0, 0, 0,
             "Penalaran induktif menarik generalisasi berbasis tren data empiris tanpa klaim absolut ('seluruh', 'pasti').", now),

            ("TIU-2026-002", "TIU", "Numerik - Deret Angka", "Basic / Standard",
             "Tentukan angka berikutnya dari pola barisan: 3, 8, 15, 24, 35, ...",
             "44", "46", "48", "50", "52",
             0, 0, 5, 0, 0,
             "Selisih bertingkat: +5, +7, +9, +11, berikutnya +13 -> 35 + 13 = 48.", now),

            ("TIU-2026-003", "TIU", "Verbal - Silogisme", "Intermediate",
             "Semua ASN wajib menjunjung tinggi netralitas politik. Sebagian peserta rapat koordinasi adalah ASN. Kesimpulan yang paling tepat adalah...",
             "Semua peserta rapat koordinasi adalah ASN.",
             "Sebagian peserta rapat koordinasi wajib menjunjung tinggi netralitas politik.",
             "Semua yang menjunjung tinggi netralitas politik adalah peserta rapat.",
             "Tidak ada peserta rapat koordinasi yang merupakan ASN.",
             "Sebagian ASN tidak wajib menjunjung tinggi netralitas politik.",
             0, 5, 0, 0, 0,
             "Silogisme kategorik: Premis mayor universal afirmatif + premis minor partikular afirmatif menghasilkan kesimpulan partikular afirmatif.", now),

            ("TKP-2026-001", "TKP", "Anti Radikalisme", "HOTS & FR",
             "Seorang rekan kerja membagikan tautan berisi ajakan menolak dasar negara dan mendiskreditkan kelompok tertentu di grup internal unit kerja. Sikap Anda sebagai ASN adalah...",
             "Diam saja agar tidak memicu konflik di grup.",
             "Keluar dari grup secara diam-diam.",
             "Mengingatkan secara santun bahwa ruang kerja harus netral dari paham intoleran serta melaporkan konten bermuatan radikalisme kepada pimpinan.",
             "Membalas dengan hujatan keras di grup.",
             "Meneruskan tautan ke grup lain untuk meminta pendapat.",
             2, 1, 5, 1, 1,
             "Aspek Anti Radikalisme TKP menuntut ketegasan menolak paham kekerasan/intoleransi secara bijak dan sesuai prosedur organisasi (skor 5).", now),

            ("TKP-2026-002", "TKP", "Adaptasi TIK", "Intermediate",
             "Instansi Anda menerapkan sistem tanda tangan elektronik dan arsip digital baru yang belum dikuasai oleh beberapa pegawai senior di tim Anda. Langkah terbaik Anda adalah...",
             "Membiarkan mereka belajar sendiri dari buku panduan.",
             "Mengambil alih seluruh pekerjaan mereka selamanya.",
             "Membuat panduan ringkas langkah demi langkah dan mendampingi rekan senior mempraktikkannya hingga mandiri.",
             "Melaporkan ketidakmampuan mereka kepada bagian kepegawaian.",
             "Tetap menggunakan berkas fisik agar tidak menghambat pekerjaan.",
             2, 3, 5, 1, 1,
             "Adaptasi TIK mencakup pemanfaatan teknologi secara etis serta kolaborasi membantu tim bertransformasi digital (skor 5).", now),

            ("SKB-2026-001", "SKB", "Kompetensi Bidang JF - Tata Kelola TI", "Intermediate",
             "Dalam kerangka kerja manajemen layanan TI (ITIL v4), praktik yang bertanggung jawab meminimalkan dampak negatif insiden dengan memulihkan operasi layanan normal secepat mungkin adalah...",
             "Problem Management", "Incident Management", "Change Enablement", "Service Level Management", "Capacity Management",
             0, 5, 0, 0, 0,
             "Incident Management berfokus pada pemulihan layanan secepat mungkin sesuai SLA.", now),

            ("SKB-2026-002", "SKB", "Kompetensi Bidang JF - Basis Data & Keamanan", "HOTS & FR",
             "Untuk mencegah serangan SQL Injection pada aplikasi layanan publik berbasis web, mekanisme perlindungan paling fundamental pada lapisan akses basis data adalah...",
             "Menyembunyikan pesan error pada halaman frontend saja",
             "Menggunakan Prepared Statements (Parameterized Queries) dan validasi input ketat",
             "Mengganti nama tabel database secara berkala",
             "Menonaktifkan protokol HTTPS pada server lokal",
             "Membatasi panjang password maksimal 8 karakter",
             0, 5, 0, 0, 0,
             "Prepared Statements memisahkan struktur perintah SQL dari data parameter input sehingga mencegah injeksi sintaks SQL.", now),
        ]
        cur.executemany("""
            INSERT INTO questions (
                kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
                opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_questions)
    conn.commit()

def get_randomized_exam_questions(mode="SKD", seed_val=None):
    """
    Mengacak urutan butir soal per sub-tes (TWK -> TIU -> TKP atau SKB)
    sekaligus mengacak posisi opsi jawaban A-E beserta bobot nilainya
    untuk mencegah kerja sama antar peserta ujian (Anti-Cheating System).
    """
    conn = get_connection()
    if mode == "SKD":
        df = pd.read_sql_query("SELECT * FROM questions WHERE jenis_tes IN ('TWK', 'TIU', 'TKP')", conn)
    else:
        df = pd.read_sql_query("SELECT * FROM questions WHERE jenis_tes = 'SKB'", conn)
    conn.close()

    rng = random.Random(seed_val)
    records = df.to_dict(orient="records")

    if mode == "SKD":
        twk = [r for r in records if r["jenis_tes"] == "TWK"]
        tiu = [r for r in records if r["jenis_tes"] == "TIU"]
        tkp = [r for r in records if r["jenis_tes"] == "TKP"]
        rng.shuffle(twk)
        rng.shuffle(tiu)
        rng.shuffle(tkp)
        ordered_records = twk + tiu + tkp
    else:
        rng.shuffle(records)
        ordered_records = records

    randomized_list = []
    for idx, q in enumerate(ordered_records, start=1):
        raw_options = [
            {"text": q["opsi_a"], "score": int(q["bobot_a"])},
            {"text": q["opsi_b"], "score": int(q["bobot_b"])},
            {"text": q["opsi_c"], "score": int(q["bobot_c"])},
            {"text": q["opsi_d"], "score": int(q["bobot_d"])},
            {"text": q["opsi_e"], "score": int(q["bobot_e"])},
        ]
        rng.shuffle(raw_options)
        labels = ["A", "B", "C", "D", "E"]
        mapped_options = {lbl: opt for lbl, opt in zip(labels, raw_options)}

        randomized_list.append({
            "no": idx,
            "kode_soal": q["kode_soal"],
            "jenis_tes": q["jenis_tes"],
            "sub_materi": q["sub_materi"],
            "difficulty_level": q["difficulty_level"],
            "pertanyaan": q["pertanyaan"],
            "options": mapped_options,
            "pembahasan": q["pembahasan"]
        })

    return randomized_list
