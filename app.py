import streamlit as st
import pandas as pd
import plotly.express as px
import io
import time
from datetime import datetime
from config_regulasi import KEPMENPANRB_2026, DIFFICULTY_LEVELS, ALL_SUB_MATERI_LIST
from database import (
    init_db, get_connection, get_randomized_exam_questions,
    register_new_user, authenticate_user, log_activity
)
from cat_engine import hitung_hasil_skd, hitung_hasil_skb, simpan_riwayat_ujian

# Konfigurasi Halaman Utama
st.set_page_config(
    page_title="Sahabat Try Out CPNS 2026 — Sistem CAT BKN",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inisialisasi Database Persisten
init_db()

# ==============================================================================
# CUSTOM CSS SUPER ELEGAN & PROFESIONAL (NAVY, GOLD & STANDAR CAT BKN)
# ==============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    h1, h2, h3, h4 {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    .hero-banner {
        background: linear-gradient(135deg, #0A192F 0%, #172A45 65%, #1E3A8A 100%);
        padding: 2rem 2.2rem;
        border-radius: 18px;
        color: #FFFFFF;
        border-bottom: 4px solid #F59E0B;
        box-shadow: 0 10px 25px -5px rgba(10, 25, 47, 0.25);
        margin-bottom: 1.5rem;
    }
    .gold-banner {
        background: linear-gradient(135deg, #0A192F 0%, #291D0A 60%, #78350F 100%);
        padding: 2rem 2.2rem;
        border-radius: 18px;
        color: #FFFFFF;
        border: 1px solid #F59E0B;
        box-shadow: 0 12px 28px -5px rgba(120, 53, 15, 0.35);
        margin-bottom: 1.5rem;
    }
    .auth-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 5px solid #0F2942;
        border-radius: 18px;
        padding: 1.8rem;
        box-shadow: 0 12px 30px -8px rgba(15, 23, 42, 0.08);
    }
    .bkn-header {
        background: linear-gradient(90deg, #082F49 0%, #0C4A6E 50%, #082F49 100%);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 12px;
        border-bottom: 4px solid #FBBF24;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# MANAJEMEN SESI AUTENTIKASI PENGGUNA (TERHUBUNG LANGSUNG KE DATABASE)
# ==============================================================================
if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None

ROLE_MENU_LIST = [
    "1. UI Umum (Landing Page & Kisi-Kisi)",
    "2. UI Login & Registrasi Member",
    "3. UI Member Gratis",
    "4. UI Member Premium SKD",
    "5. UI Member Premium SKB",
    "6. UI Member Gold (SKD & SKB)",
    "7. UI Member Operator (CRUD & Upload)",
    "8. Simulasi CAT Sistem BKN (Acak Random)",
    "9. Skema Database ERD & Audit Log"
]

ROLE_TO_MENU_MAP = {
    "Member Gratis": "3. UI Member Gratis",
    "Member Premium SKD": "4. UI Member Premium SKD",
    "Member Premium SKB": "5. UI Member Premium SKB",
    "Member Gold (SKD & SKB)": "6. UI Member Gold (SKD & SKB)",
    "Member Operator": "7. UI Member Operator (CRUD & Upload)",
}

with st.sidebar:
    st.markdown("### 🏛️ Sahabat Try Out CPNS")
    st.caption("Standar KepmenPANRB No. 674 Tahun 2026")
    st.divider()

    # Status Login Aktif di Sidebar
    if st.session_state.logged_in_user:
        u = st.session_state.logged_in_user
        st.success(f"👤 **{u['nama_lengkap']}**\nNIK: `{u['nik']}`\nPaket: **{u['role_tier']}**")
        if st.button("🚪 Keluar (Logout)", use_container_width=True):
            log_activity(u["email"], "LOGOUT", "Pengguna keluar dari sesi aplikasi")
            st.session_state.logged_in_user = None
            st.session_state.active_menu = "2. UI Login & Registrasi Member"
            st.rerun()
    else:
        st.warning("🔓 **Mode Pratinjau (Belum Login)**\nMasuk atau daftar di menu **2. UI Login & Registrasi** agar progres tersimpan ke akun Anda.")

    st.divider()
    default_menu = st.session_state.get("active_menu", ROLE_MENU_LIST[0])
    default_idx = ROLE_MENU_LIST.index(default_menu) if default_menu in ROLE_MENU_LIST else 0

    selected_role = st.selectbox(
        "Navigasi Antarmuka Pengguna (UI):",
        ROLE_MENU_LIST,
        index=default_idx
    )
    st.session_state.active_menu = selected_role

    st.divider()
    st.info(
        "**Ketentuan KepmenPANRB 674/2026:**\n"
        "- **SKD:** 110 Soal (TWK 30, TIU 35, TKP 45)\n"
        "- **Durasi SKD:** 100 Menit (Umum) / 130 Menit (Disabilitas Netra)\n"
        "- **SKB:** 80 Soal (Hitungan) / 100 Soal (Non-Hitungan)\n"
        "- **Durasi SKB:** 90 Menit (Umum) / 120 Menit (Disabilitas Netra)"
    )

# Helper identitas peserta aktif (menggunakan akun login jika tersedia, atau fallback demo)
active_user = st.session_state.logged_in_user or {
    "nik": "3201011508980001",
    "nama_lengkap": "Rizky Pratama, S.Kom (Mode Demo)",
    "email": "rizky.gold@sahabatcpns.id",
    "role_tier": "Member Gold (SKD & SKB)",
    "mode_disabilitas": "Umum (100 Menit)",
    "jenis_formasi": "Umum",
    "nilai_tpk_kdkmp": 132,
    "skor_skd_2024": 432,
    "instansi_tujuan": "Kementerian Keuangan"
}

# ==============================================================================
# 1. UI UMUM (LANDING PAGE & MATRIKS KISI-KISI 2026)
# ==============================================================================
if selected_role.startswith("1."):
    st.markdown("""
    <div class="hero-banner">
        <span style="background:#F59E0B; color:#0A192F; padding:4px 12px; border-radius:20px; font-size:12px; font-weight:800;">
            RESMI SESUAI KEPMENPANRB NOMOR 674 TAHUN 2026
        </span>
        <h1 style="margin-top:12px; margin-bottom:8px; font-size:2rem;">
            Platform Simulasi CAT BKN Terpercaya untuk Calon ASN 2026
        </h1>
        <p style="color:#CBD5E1; font-size:0.95rem; max-width:820px;">
            Dilengkapi autentikasi akun peserta persisten, pengacakan butir soal dan opsi jawaban otomatis (Anti-Kerja Sama),
            pemetaan sub-materi terbaru <b>TWK Bahasa Indonesia</b>, <b>TIU Penalaran Induktif</b>, serta kalkulator afirmasi <b>+10% SDM KDKMP/KNMP</b>.
        </p>
    </div>
    """, unsafe_allow_html=True)

    c_cta1, c_cta2, _ = st.columns([1.2, 1.2, 2])
    if c_cta1.button("🔐 Masuk / Daftar Akun Baru", type="primary", use_container_width=True):
        st.session_state.active_menu = "2. UI Login & Registrasi Member"
        st.rerun()
    if c_cta2.button("🖥️ Coba Simulasi CAT BKN", use_container_width=True):
        st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
        st.rerun()

    conn = get_connection()
    total_users_db = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    total_soal_db = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    total_sesi_db = conn.execute("SELECT COUNT(*) FROM exam_sessions").fetchone()[0]
    conn.close()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Peserta Terdaftar (Live DB)", f"{total_users_db} Akun", "Tersimpan Permanen")
    c2.metric("Tingkat Kelulusan PG", "89,4%", "+4,2% vs 2024")
    c3.metric("Bank Soal Aktif (Live DB)", f"{total_soal_db} Butir", "Basic • Inter • HOTS")
    c4.metric("Sesi Ujian Selesai (Live DB)", f"{total_sesi_db} Sesi", "Standar CAT BKN")

    st.subheader("📚 Struktur Materi SKD & Tingkat Kesulitan Soal (KepmenPANRB 674/2026)")
    tab_kisi, tab_level, tab_paket = st.tabs(["Kisi-Kisi SKD & SKB 2026", "3 Tingkatan Kesulitan Soal", "Perbandingan Paket Member"])

    with tab_kisi:
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            twk_info = KEPMENPANRB_2026["skd"]["komponen"]["TWK"]
            st.markdown(f"#### 🇮🇩 TWK ({twk_info['jumlah_soal']} Soal • Maks. {twk_info['nilai_maksimal']})")
            for idx, (sub, desc) in enumerate(twk_info["sub_materi"].items(), 1):
                st.markdown(f"**{idx}. {sub}:** {desc}")
            st.caption(f"Ambang Batas Umum: {twk_info['ambang_batas_umum']} | Benar = 5, Salah/Kosong = 0.")

        with col_b:
            tiu_info = KEPMENPANRB_2026["skd"]["komponen"]["TIU"]
            st.markdown(f"#### 🧠 TIU ({tiu_info['jumlah_soal']} Soal • Maks. {tiu_info['nilai_maksimal']})")
            for idx, (sub, desc) in enumerate(tiu_info["sub_materi"].items(), 1):
                st.markdown(f"**{idx}. {sub}:** {desc}")
            st.caption(f"Ambang Batas Umum: {tiu_info['ambang_batas_umum']} | Benar = 5, Salah/Kosong = 0.")

        with col_c:
            tkp_info = KEPMENPANRB_2026["skd"]["komponen"]["TKP"]
            st.markdown(f"#### 🤝 TKP ({tkp_info['jumlah_soal']} Soal • Maks. {tkp_info['nilai_maksimal']})")
            for idx, (sub, desc) in enumerate(tkp_info["sub_materi"].items(), 1):
                st.markdown(f"**{idx}. {sub}:** {desc}")
            st.caption(f"Ambang Batas Umum: {tkp_info['ambang_batas_umum']} | Skor 1 s.d. 5, Tidak Menjawab = 0.")

    with tab_level:
        l1, l2, l3 = st.columns(3)
        with l1:
            d1 = DIFFICULTY_LEVELS["Basic / Standard"]
            st.success(f"**1. {d1['label']}**")
            st.write(d1["deskripsi"])
        with l2:
            d2 = DIFFICULTY_LEVELS["Intermediate"]
            st.warning(f"**2. {d2['label']}**")
            st.write(d2["deskripsi"])
        with l3:
            d3 = DIFFICULTY_LEVELS["HOTS & FR"]
            st.error(f"**3. {d3['label']}**")
            st.write(d3["deskripsi"])

    with tab_paket:
        df_paket = pd.DataFrame([
            {"Fitur Utama": "Try Out SKD Dasar (Basic)", "Gratis": "2 Paket", "Premium SKD": "Unlimited", "Premium SKB": "-", "Member Gold": "Unlimited"},
            {"Fitur Utama": "Try Out SKD HOTS & FR 2026", "Gratis": "Terkunci", "Premium SKD": "35 Paket", "Premium SKB": "-", "Member Gold": "35 Paket"},
            {"Fitur Utama": "Simulasi SKB 80 & 100 Soal", "Gratis": "Terkunci", "Premium SKD": "-", "Premium SKB": "15 Paket", "Member Gold": "15 Paket"},
            {"Fitur Utama": "Kalkulator SKD 2024 & Afirmasi KDKMP", "Gratis": "Terbatas", "Premium SKD": "Lengkap", "Premium SKB": "Lengkap", "Member Gold": "Lengkap + Konselor"},
            {"Fitur Utama": "Live Zoom Mentoring & E-Book", "Gratis": "-", "Premium SKD": "-", "Premium SKB": "-", "Member Gold": "Akses Penuh VIP"},
        ])
        st.dataframe(df_paket, use_container_width=True, hide_index=True)

# ==============================================================================
# 2. UI LOGIN & REGISTRASI MEMBER (TERSIMPAN PERMANEN KE DATABASE SQLITE)
# ==============================================================================
elif selected_role.startswith("2."):
    st.markdown("""
    <div class="hero-banner">
        <span style="background:#F59E0B; color:#0A192F; padding:4px 12px; border-radius:20px; font-size:12px; font-weight:800;">
            PORTAL AUTENTIKASI & REGISTRASI PESERTA ASN 2026
        </span>
        <h2 style="margin-top:10px; margin-bottom:4px;">Masuk ke Akun atau Daftar Member Baru</h2>
        <p style="color:#CBD5E1; font-size:0.9rem;">
            Seluruh data pendaftaran (NIK, Jenjang/Formasi, Mode Disabilitas Netra, dan Skor SKD 2024) disimpan langsung ke database dan otomatis mengarahkan Anda ke Dashboard Role yang sesuai.
        </p>
    </div>
    """, unsafe_allow_html=True)

    tab_login, tab_register, tab_demo = st.tabs([
        "🔑 Masuk (Login Member / Operator)",
        "📝 Daftar Akun Baru (Registrasi)",
        "⚡ Akun Demo Cepat (Password: 123456)"
    ])

    with tab_login:
        col_l1, col_l2 = st.columns([1.2, 1])
        with col_l1:
            with st.form("form_login_member"):
                st.subheader("Masuk ke Sahabat Try Out CPNS")
                login_ident = st.text_input("Email Terdaftar atau NIK (16 Digit):", placeholder="Contoh: rizky.gold@sahabatcpns.id atau 320101...")
                login_pass = st.text_input("Kata Sandi:", type="password", placeholder="Masukkan kata sandi Anda...")
                submit_login = st.form_submit_button("🔓 Masuk Sekarang", type="primary", use_container_width=True)

                if submit_login:
                    if not login_ident.strip() or not login_pass.strip():
                        st.error("Mohon lengkapi Email/NIK dan Kata Sandi Anda.")
                    else:
                        ok, result = authenticate_user(login_ident, login_pass)
                        if ok:
                            st.session_state.logged_in_user = result
                            target_menu = ROLE_TO_MENU_MAP.get(result["role_tier"], "3. UI Member Gratis")
                            st.session_state.active_menu = target_menu
                            st.success(f"Selamat datang, {result['nama_lengkap']}! Mengarahkan ke {target_menu}...")
                            time.sleep(0.6)
                            st.rerun()
                        else:
                            st.error(result)

        with col_l2:
            st.info(
                "### 🛡️ Keamanan & Integrasi Data\n"
                "- **Enkripsi SHA-256:** Kata sandi disimpan dalam bentuk *cryptographic hash*.\n"
                "- **Auto-Routing Role:** Setelah berhasil login, sistem otomatis membuka dashboard sesuai paket aktif Anda (**Gratis, Premium SKD, Premium SKB, Gold, atau Operator**).\n"
                "- **Sinkronisasi CAT BKN:** Setiap skor ujian CAT otomatis tercatat di bawah NIK akun Anda."
            )

    with tab_register:
        with st.form("form_registrasi_member"):
            st.subheader("Formulir Pendaftaran Peserta Baru (Tersimpan ke Database)")
            r_col1, r_col2 = st.columns(2)
            with r_col1:
                reg_nik = st.text_input("Nomor Induk Kependudukan (NIK 16 Digit)*:", max_chars=16, placeholder="320101XXXXXXXXXX")
                reg_nama = st.text_input("Nama Lengkap beserta Gelar*:", placeholder="Contoh: Budi Santoso, S.Kom.")
                reg_email = st.text_input("Alamat Email Aktif*:", placeholder="budi.santoso@email.com")
                reg_hp = st.text_input("Nomor WhatsApp Aktif:", placeholder="0812XXXXXXXX")
                reg_pass = st.text_input("Buat Kata Sandi*:", type="password")
                reg_pass_conf = st.text_input("Konfirmasi Kata Sandi*:", type="password")

            with r_col2:
                reg_instansi = st.text_input("Instansi / Formasi Tujuan:", value="Kementerian / Pemerintah Daerah")
                reg_tier = st.selectbox(
                    "Pilih Paket Kepesertaan*:",
                    ["Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"]
                )
                reg_disabilitas = st.selectbox(
                    "Kebutuhan Waktu CAT (Diktum F.2 & G.3):",
                    ["Umum (100 Menit)", "Disabilitas Sensorik Netra (130 Menit)"]
                )
                reg_formasi = st.selectbox(
                    "Jenis Penetapan Kebutuhan / Formasi:",
                    ["Umum", "Lulusan Terbaik (Cumlaude)", "Disabilitas", "Putra/Putri Papua", "KDKMP / KNMP"]
                )
                reg_tpk = st.number_input("Nilai Tes Potensi Kognitif (Khusus KDKMP/KNMP, Afirmasi +10% jika ≥ 120):", min_value=0, max_value=200, value=0)
                reg_skd2024 = st.number_input("Skor SKD TA 2024 (Isi 0 jika belum pernah / ikut tes baru):", min_value=0, max_value=550, value=0)

            submit_reg = st.form_submit_button("✅ Daftar & Simpan Permanen ke Database", type="primary", use_container_width=True)
            if submit_reg:
                if len(reg_nik.strip()) != 16 or not reg_nik.strip().isdigit():
                    st.error("NIK wajib terdiri dari tepat 16 digit angka sesuai ketentuan SSCASN.")
                elif not reg_nama.strip() or not reg_email.strip() or len(reg_pass) < 4:
                    st.error("Mohon lengkapi Nama Lengkap, Email, dan Kata Sandi (minimal 4 karakter).")
                elif reg_pass != reg_pass_conf:
                    st.error("Konfirmasi kata sandi tidak cocok.")
                else:
                    ok, msg = register_new_user(
                        reg_nik, reg_nama, reg_email, reg_pass, reg_hp, reg_instansi,
                        reg_tier, reg_disabilitas, reg_formasi, reg_tpk, reg_skd2024
                    )
                    if ok:
                        st.success(msg)
                        st.balloons()
                    else:
                        st.error(msg)

    with tab_demo:
        st.write("Gunakan akun demo bawaan database berikut untuk menguji setiap tampilan dashboard (kata sandi semua akun demo: **`123456`**):")
        conn = get_connection()
        df_demo_users = pd.read_sql_query(
            "SELECT nik, nama_lengkap, email, role_tier, mode_disabilitas, jenis_formasi, status_akun FROM users ORDER BY id ASC",
            conn
        )
        conn.close()
        st.dataframe(df_demo_users, use_container_width=True, hide_index=True)

# ==============================================================================
# 3. UI MEMBER GRATIS
# ==============================================================================
elif selected_role.startswith("3."):
    st.title("👋 Dashboard Member Gratis")
    st.caption(f"Peserta Aktif: **{active_user['nama_lengkap']}** (NIK: `{active_user['nik']}`) | Mode Waktu: **{active_user['mode_disabilitas']}**")

    col1, col2 = st.columns(2)
    with col1:
        st.info("### ✅ Paket Try Out Gratis Tersedia")
        st.write("**Try Out Nasional SKD Dasar #01 (110 Soal)** — Tingkat kesulitan *Basic / Standard* dengan pengacakan soal & opsi otomatis.")
        if st.button("🚀 Mulai Try Out Gratis Sekarang", type="primary"):
            st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
            st.rerun()
    with col2:
        st.warning("### 🔒 Paket HOTS & FR Terkunci")
        st.write("Akses ke 35 Paket Try Out HOTS & FR 2026, Analitik Sub-Materi Lemah, dan Modul SKB tersedia untuk **Member Premium & Gold**.")

# ==============================================================================
# 4. UI MEMBER PREMIUM SKD
# ==============================================================================
elif selected_role.startswith("4."):
    st.title("📊 Dashboard Member Premium SKD")
    st.caption(f"Peserta Aktif: **{active_user['nama_lengkap']}** | Instansi Tujuan: **{active_user.get('instansi_tujuan', '-')}**")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Skor Kumulatif Terbaik", "438 / 550", "Lulus PG")
    m2.metric("TWK (PG: 65)", "115 / 150", "+50 di atas PG")
    m3.metric("TIU (PG: 80)", "135 / 175", "+55 di atas PG")
    m4.metric("TKP (PG: 166)", "188 / 225", "+22 di atas PG")

    with st.expander("⚖️ Simulator Kebijakan Penggunaan Nilai SKD TA 2024 vs Ikut Tes SKD 2026 (Diktum F.6)", expanded=True):
        c_left, c_right = st.columns(2)
        with c_left:
            nik_sama = st.checkbox("NIK SSCASN sama dengan pendaftaran TA 2024", value=True)
            jenjang_sama = st.checkbox("Jenjang pendidikan sama dengan TA 2024", value=True)
            lulus_admin = st.checkbox("Dinyatakan lulus seleksi administrasi TA 2026", value=True)
        with c_right:
            skor_2024 = st.number_input("Total Skor SKD TA 2024 Anda:", min_value=0, max_value=550, value=int(active_user.get("skor_skd_2024", 432)))
            if nik_sama and jenjang_sama and lulus_admin and skor_2024 >= 311:
                st.success(f"✅ **MEMENUHI SYARAT Diktum F.6:** Anda berhak memilih menggunakan skor SKD 2024 ({skor_2024}). Catatan: Jika memilih mengikuti SKD 2026, nilai 2024 otomatis dinyatakan tidak berlaku.")
            else:
                st.error("⚠️ Belum memenuhi syarat penggunaan skor SKD 2024. Anda wajib mengikuti tes SKD 2026.")

    # Tampilkan Riwayat Hasil Ujian CAT Peserta dari Database
    conn = get_connection()
    df_hist = pd.read_sql_query(
        "SELECT kategori_ujian, skor_twk, skor_tiu, skor_tkp, (skor_twk+skor_tiu+skor_tkp) AS total_skd, status_pg, waktu_selesai FROM exam_sessions WHERE user_nik = ? ORDER BY id DESC",
        conn,
        params=(active_user["nik"],)
    )
    conn.close()
    if not df_hist.empty:
        st.subheader("🗂️ Riwayat Hasil Ujian CAT Tersimpan di Database")
        st.dataframe(df_hist, use_container_width=True, hide_index=True)

    df_trend = pd.DataFrame({
        "Try Out": ["TO #13", "TO #14", "TO #15", "TO #16", "TO #17", "TO #18"],
        "Skor SKD": [385, 398, 412, 408, 425, 438]
    })
    fig = px.area(df_trend, x="Try Out", y="Skor SKD", markers=True, title="Tren Perkembangan Skor SKD 2026")
    st.plotly_chart(fig, use_container_width=True)

# ==============================================================================
# 5. UI MEMBER PREMIUM SKB
# ==============================================================================
elif selected_role.startswith("5."):
    st.title("🎯 Dashboard Member Premium SKB")
    st.caption(f"Peserta Aktif: **{active_user['nama_lengkap']}** | Formasi: **{active_user['jenis_formasi']}**")

    col_skb1, col_skb2 = st.columns([1.4, 1])
    with col_skb1:
        st.subheader("Konfigurasi Paket Simulasi SKB (Diktum G.3 & G.4)")
        jenis_skb = st.radio(
            "Pilih Karakteristik Jabatan:",
            [
                "100 Butir Soal — Jabatan dengan materi SKB TIDAK dominan operasi perhitungan (Maks. 500)",
                "80 Butir Soal — Jabatan dengan materi SKB DOMINAN memuat operasi perhitungan (Maks. 400)"
            ]
        )
        max_skb = 500 if "100 Butir" in jenis_skb else 400
        skor_skb_mentah = st.slider("Simulasi Skor SKB Murni Anda:", 0, max_skb, int(max_skb * 0.82))
        skor_skd_peserta = st.number_input("Skor SKD Anda (Maks. 550):", 0, 550, 438)

    with col_skb2:
        st.subheader("Kalkulator Integrasi & Afirmasi KDKMP/KNMP")
        is_kdkmp = st.checkbox(
            "Pelamar SDM Koperasi Desa/Kelurahan Merah Putih (KDKMP) / Kampung Nelayan Merah Putih (KNMP)",
            value=(active_user["jenis_formasi"] == "KDKMP / KNMP")
        )
        nilai_tpk = st.number_input("Nilai Tes Potensi Kognitif (TPK):", min_value=0, max_value=200, value=int(active_user.get("nilai_tpk_kdkmp", 132)))

        tambahan_afirmasi = (0.10 * max_skb) if (is_kdkmp and nilai_tpk >= 120) else 0
        skor_skb_final = min(max_skb, skor_skb_mentah + tambahan_afirmasi)
        nilai_akhir_cpns = ((skor_skd_peserta / 550) * 40) + ((skor_skb_final / max_skb) * 60)

        st.metric("Skor SKB Akhir (Setelah Afirmasi)", f"{skor_skb_final:.0f} / {max_skb}", f"+{tambahan_afirmasi:.0f} pts afirmasi" if tambahan_afirmasi > 0 else "Tanpa afirmasi")
        st.metric("Nilai Akhir Integrasi (40% SKD + 60% SKB)", f"{nilai_akhir_cpns:.2f}", "Siap Pemeringkatan")

# ==============================================================================
# 6. UI MEMBER GOLD (ALL-IN-ONE SKD & SKB VIP)
# ==============================================================================
elif selected_role.startswith("6."):
    st.markdown(f"""
    <div class="gold-banner">
        <span style="background:#FBBF24; color:#0A192F; padding:4px 12px; border-radius:20px; font-size:12px; font-weight:800;">
            👑 GOLD VIP MEMBER • {active_user['nama_lengkap'].upper()}
        </span>
        <h2 style="margin-top:10px;">Command Center Persiapan Terpadu ASN 2026</h2>
        <p style="color:#FDE68A; font-size:0.92rem;">
            Seluruh modul SKD 110 Soal, SKB 80/100 Soal, Bank Soal HOTS & FR, serta Konsultasi Formasi Prioritas aktif penuh.
        </p>
    </div>
    """, unsafe_allow_html=True)

    g1, g2, g3 = st.columns(3)
    g1.metric("Progres Jalur SKD", "28 / 35 Paket", "Skor Terbaik: 452")
    g2.metric("Progres Jalur SKB", "11 / 15 Paket", "Skor Terbaik: 445")
    g3.metric("Jadwal Live Zoom VIP", "19.30 WIB", "Bedah Soal HOTS & FR")

# ==============================================================================
# 7. UI MEMBER OPERATOR (UPLOAD EXCEL/CSV + FILTER + SEARCH + EDIT + CHECKLIST + HAPUS)
# ==============================================================================
elif selected_role.startswith("7."):
    st.title("🛡️ Panel Operator & Manajemen Data Terpadu")
    st.caption("Kelola Bank Soal CAT (Import/Export Excel & CSV, Filter, Edit, Ceklis Massal) serta Manajemen Member. Seluruh perubahan langsung tersimpan permanen di database.")

    tab_soal, tab_member = st.tabs(["📚 Manajemen Bank Soal CAT", "👥 Manajemen Akun & Paket Member"])

    with tab_soal:
        st.subheader("1. Unduh Template & Unggah Soal Massal (Excel / CSV)")
        col_t1, col_t2 = st.columns([1, 2])

        with col_t1:
            conn = get_connection()
            df_export = pd.read_sql_query("""
                SELECT kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
                       opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                       bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan
                FROM questions
            """, conn)
            conn.close()

            csv_buffer = df_export.head(3).to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Unduh Template CSV (.csv)",
                data=csv_buffer,
                file_name="Template_Soal_CPNS_2026.csv",
                mime="text/csv",
                use_container_width=True
            )

            excel_buffer = io.BytesIO()
            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                df_export.head(3).to_excel(writer, index=False, sheet_name="BankSoal2026")
            st.download_button(
                label="⬇️ Unduh Template Excel (.xlsx)",
                data=excel_buffer.getvalue(),
                file_name="Template_Soal_CPNS_2026.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        with col_t2:
            uploaded_file = st.file_uploader(
                "Unggah File Bank Soal (.xlsx atau .csv):",
                type=["xlsx", "csv"],
                key="upload_soal_file"
            )
            if uploaded_file is not None:
                try:
                    df_up = pd.read_csv(uploaded_file) if uploaded_file.name.endswith(".csv") else pd.read_excel(uploaded_file)
                    st.dataframe(df_up.head(5), use_container_width=True)
                    if st.button("💾 Proses & Simpan Semua Soal ke Database", type="primary"):
                        conn = get_connection()
                        cur = conn.cursor()
                        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        inserted = 0
                        for _, row in df_up.iterrows():
                            cur.execute("""
                                INSERT OR REPLACE INTO questions (
                                    kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
                                    opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                                    bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, created_at
                                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                str(row["kode_soal"]), str(row["jenis_tes"]), str(row["sub_materi"]),
                                str(row["difficulty_level"]), str(row["pertanyaan"]),
                                str(row["opsi_a"]), str(row["opsi_b"]), str(row["opsi_c"]),
                                str(row["opsi_d"]), str(row["opsi_e"]),
                                int(row["bobot_a"]), int(row["bobot_b"]), int(row["bobot_c"]),
                                int(row["bobot_d"]), int(row["bobot_e"]), str(row["pembahasan"]), now
                            ))
                            inserted += 1
                        conn.commit()
                        conn.close()
                        log_activity(active_user["email"], "UPLOAD_BANK_SOAL", f"Mengunggah {inserted} soal dari file {uploaded_file.name}")
                        st.success(f"✅ Berhasil mengimpor {inserted} butir soal ke database!")
                        st.rerun()
                except Exception as e:
                    st.error(f"Gagal memproses file: {e}")

        st.divider()
        st.subheader("2. Tabel Bank Soal (Filter, Pencarian, Edit, Ceklis & Hapus)")

        f1, f2, f3 = st.columns([1, 1, 2])
        filter_tes = f1.selectbox("Filter Jenis Tes:", ["Semua", "TWK", "TIU", "TKP", "SKB"])
        filter_diff = f2.selectbox("Filter Tingkat Kesulitan:", ["Semua", "Basic / Standard", "Intermediate", "HOTS & FR"])
        search_soal = f3.text_input("🔍 Cari Kode Soal / Sub-Materi / Redaksi Pertanyaan:", placeholder="Ketik kata kunci...")

        conn = get_connection()
        df_soal = pd.read_sql_query("SELECT * FROM questions ORDER BY id DESC", conn)
        conn.close()

        if filter_tes != "Semua":
            df_soal = df_soal[df_soal["jenis_tes"] == filter_tes]
        if filter_diff != "Semua":
            df_soal = df_soal[df_soal["difficulty_level"] == filter_diff]
        if search_soal.strip():
            q_low = search_soal.lower()
            df_soal = df_soal[
                df_soal["kode_soal"].str.lower().str.contains(q_low) |
                df_soal["sub_materi"].str.lower().str.contains(q_low) |
                df_soal["pertanyaan"].str.lower().str.contains(q_low)
            ]

        ceklis_all_soal = st.checkbox("☑️ Ceklis ALL (Pilih Semua Soal Tampil)", key="check_all_soal")
        df_soal_view = df_soal[["id", "kode_soal", "jenis_tes", "sub_materi", "difficulty_level", "pertanyaan"]].copy()
        df_soal_view.insert(0, "Pilih", ceklis_all_soal)

        edited_soal_df = st.data_editor(
            df_soal_view,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "kode_soal": st.column_config.TextColumn("Kode Soal"),
                "jenis_tes": st.column_config.SelectboxColumn("Jenis Tes", options=["TWK", "TIU", "TKP", "SKB"]),
                "difficulty_level": st.column_config.SelectboxColumn("Tingkatan", options=["Basic / Standard", "Intermediate", "HOTS & FR"]),
            },
            key="editor_bank_soal"
        )

        b_col1, b_col2, _ = st.columns([1.2, 1.2, 2])
        if b_col1.button("✏️ Simpan Perubahan Edit Tabel", use_container_width=True):
            conn = get_connection()
            cur = conn.cursor()
            for _, r in edited_soal_df.iterrows():
                cur.execute("""
                    UPDATE questions
                    SET kode_soal = ?, jenis_tes = ?, sub_materi = ?, difficulty_level = ?, pertanyaan = ?
                    WHERE id = ?
                """, (r["kode_soal"], r["jenis_tes"], r["sub_materi"], r["difficulty_level"], r["pertanyaan"], int(r["id"])))
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "EDIT_BANK_SOAL", "Memperbarui data butir soal via tabel operator")
            st.success("✅ Perubahan pada tabel bank soal berhasil disimpan permanen!")
            st.rerun()

        selected_soal_ids = edited_soal_df[edited_soal_df["Pilih"] == True]["id"].tolist()
        if b_col2.button(f"🗑️ Hapus Soal Terpilih ({len(selected_soal_ids)})", type="primary", use_container_width=True, disabled=len(selected_soal_ids) == 0):
            conn = get_connection()
            cur = conn.cursor()
            cur.executemany("DELETE FROM questions WHERE id = ?", [(int(i),) for i in selected_soal_ids])
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "HAPUS_BANK_SOAL", f"Menghapus {len(selected_soal_ids)} butir soal")
            st.warning(f"🗑️ {len(selected_soal_ids)} butir soal berhasil dihapus dari database.")
            st.rerun()

    with tab_member:
        st.subheader("Tabel Manajemen Member (Filter, Pencarian, Edit, Ceklis & Hapus)")
        mf1, mf2, mf3 = st.columns([1, 1, 2])
        filter_role = mf1.selectbox("Filter Paket Member:", ["Semua", "Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)", "Member Operator"])
        filter_status = mf2.selectbox("Filter Status:", ["Semua", "Aktif", "Nonaktif"])
        search_member = mf3.text_input("🔍 Cari NIK / Nama Lengkap / Email Member:", placeholder="Ketik NIK atau nama...")

        conn = get_connection()
        df_members = pd.read_sql_query("SELECT * FROM users ORDER BY id DESC", conn)
        conn.close()

        if filter_role != "Semua":
            df_members = df_members[df_members["role_tier"] == filter_role]
        if filter_status != "Semua":
            df_members = df_members[df_members["status_akun"] == filter_status]
        if search_member.strip():
            m_low = search_member.lower()
            df_members = df_members[
                df_members["nik"].str.lower().str.contains(m_low) |
                df_members["nama_lengkap"].str.lower().str.contains(m_low) |
                df_members["email"].str.lower().str.contains(m_low)
            ]

        ceklis_all_member = st.checkbox("☑️ Ceklis ALL (Pilih Semua Member Tampil)", key="check_all_member")
        df_member_view = df_members[["id", "nik", "nama_lengkap", "email", "role_tier", "mode_disabilitas", "jenis_formasi", "status_akun"]].copy()
        df_member_view.insert(0, "Pilih", ceklis_all_member)

        edited_member_df = st.data_editor(
            df_member_view,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "role_tier": st.column_config.SelectboxColumn(
                    "Paket Role",
                    options=["Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)", "Member Operator"]
                ),
                "mode_disabilitas": st.column_config.SelectboxColumn(
                    "Mode Durasi CAT",
                    options=["Umum (100 Menit)", "Disabilitas Sensorik Netra (130 Menit)"]
                ),
                "status_akun": st.column_config.SelectboxColumn("Status", options=["Aktif", "Nonaktif"]),
            },
            key="editor_member"
        )

        m_btn1, m_btn2, _ = st.columns([1.2, 1.2, 2])
        if m_btn1.button("✏️ Simpan Perubahan Edit Member", use_container_width=True):
            conn = get_connection()
            cur = conn.cursor()
            for _, r in edited_member_df.iterrows():
                cur.execute("""
                    UPDATE users
                    SET nama_lengkap = ?, role_tier = ?, mode_disabilitas = ?, jenis_formasi = ?, status_akun = ?
                    WHERE id = ?
                """, (r["nama_lengkap"], r["role_tier"], r["mode_disabilitas"], r["jenis_formasi"], r["status_akun"], int(r["id"])))
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "EDIT_MEMBER", "Memperbarui data/paket member via tabel operator")
            st.success("✅ Data member berhasil diperbarui permanen!")
            st.rerun()

        selected_member_ids = edited_member_df[edited_member_df["Pilih"] == True]["id"].tolist()
        if m_btn2.button(f"🗑️ Hapus Member Terpilih ({len(selected_member_ids)})", type="primary", use_container_width=True, disabled=len(selected_member_ids) == 0):
            conn = get_connection()
            cur = conn.cursor()
            cur.executemany("DELETE FROM users WHERE id = ?", [(int(i),) for i in selected_member_ids])
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "HAPUS_MEMBER", f"Menghapus {len(selected_member_ids)} akun member")
            st.warning(f"🗑️ {len(selected_member_ids)} akun member berhasil dihapus dari database.")
            st.rerun()

# ==============================================================================
# 8. SIMULASI CAT SISTEM BKN (SOAL & OPSI ACAK RANDOM ANTI-KERJA SAMA)
# ==============================================================================
elif selected_role.startswith("8."):
    st.markdown(f"""
    <div class="bkn-header">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
            <div>
                <span style="background:#FBBF24; color:#082F49; padding:2px 8px; border-radius:4px; font-weight:800; font-size:11px;">
                    COMPUTER ASSISTED TEST (CAT) — STANDAR BKN 2026
                </span>
                <h3 style="margin:6px 0 2px 0;">Simulasi Ujian CAT Anti-Kerja Sama (Soal & Opsi Diacak Otomatis)</h3>
                <span style="font-size:12px; color:#BAE6FD;">Peserta Aktif: <b>{active_user['nama_lengkap'].upper()}</b> (NIK: {active_user['nik']})</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    c_top0, c_top1, c_top2, c_top3 = st.columns([1.1, 1.2, 1.1, 1])
    jenis_paket_cat = c_top0.selectbox("Jenis Ujian:", ["SKD", "SKB"])
    default_dis_idx = 1 if "130" in active_user.get("mode_disabilitas", "") else 0
    mode_waktu = c_top1.selectbox(
        "Mode Waktu (Diktum F.2 & G.3):",
        ["Umum (100 Menit SKD / 90 Menit SKB)", "Disabilitas Sensorik Netra (130 Menit SKD / 120 Menit SKB)"],
        index=default_dis_idx
    )

    if jenis_paket_cat == "SKD":
        durasi_detik = (130 if "130" in mode_waktu else 100) * 60
    else:
        durasi_detik = (120 if "120" in mode_waktu else 90) * 60

    if ("cat_session_seed" not in st.session_state) or (st.session_state.get("cat_mode_active") != jenis_paket_cat):
        st.session_state.cat_mode_active = jenis_paket_cat
        st.session_state.cat_session_seed = int(time.time())
        st.session_state.cat_questions = get_randomized_exam_questions(jenis_paket_cat, st.session_state.cat_session_seed)
        st.session_state.cat_current_idx = 0
        st.session_state.cat_answers = {}
        st.session_state.cat_start_time = time.time()
        st.session_state.cat_finished = False

    if c_top2.button("🔀 Acak Ulang Soal & Opsi", use_container_width=True):
        st.session_state.cat_session_seed = int(time.time())
        st.session_state.cat_questions = get_randomized_exam_questions(jenis_paket_cat, st.session_state.cat_session_seed)
        st.session_state.cat_current_idx = 0
        st.session_state.cat_answers = {}
        st.session_state.cat_start_time = time.time()
        st.session_state.cat_finished = False
        st.rerun()

    if c_top3.button("🏁 Selesai Ujian & Simpan Skor", type="primary", use_container_width=True):
        st.session_state.cat_finished = True

    questions = st.session_state.cat_questions
    total_q = len(questions)
    answered_q = len(st.session_state.cat_answers)
    unanswered_q = total_q - answered_q

    elapsed = int(time.time() - st.session_state.cat_start_time)
    rem = max(0, durasi_detik - elapsed)
    mins, secs = divmod(rem, 60)
    hrs, mins = divmod(mins, 60)

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Jumlah Soal", f"{total_q} Butir")
    s2.metric("Sudah Dijawab (Hijau)", f"{answered_q} Soal")
    s3.metric("Belum Dijawab (Merah)", f"{unanswered_q} Soal")
    s4.metric("Sisa Waktu CAT", f"{hrs:02d}:{mins:02d}:{secs:02d}")

    if st.session_state.cat_finished:
        if jenis_paket_cat == "SKD":
            res = hitung_hasil_skd(questions, st.session_state.cat_answers)
            if "saved_cat_session_id" not in st.session_state:
                st.session_state.saved_cat_session_id = simpan_riwayat_ujian(
                    active_user["nik"], "SKD 2026",
                    twk=res["twk"], tiu=res["tiu"], tkp=res["tkp"],
                    status_pg=res["status_pg"],
                    rekomendasi_ringkas=res["ringkasan_rekomendasi"],
                    detail_jawaban=res["detail_jawaban"]
                )
            sid = st.session_state.saved_cat_session_id
            st.success(f"🎉 **UJIAN SKD SELESAI & TERSIMPAN PERMANEN KE DB (Sesi #{sid} • {res['status_pg']})!**")

            r1, r2, r3, r4 = st.columns(4)
            r1.metric("Total Skor SKD", f"{res['total']} / 550", res["status_pg"])
            r2.metric("TWK (PG: 65)", f"{res['twk']} / 150", "Lulus PG" if res["twk"] >= 65 else "Di Bawah PG")
            r3.metric("TIU (PG: 80)", f"{res['tiu']} / 175", "Lulus PG" if res["tiu"] >= 80 else "Di Bawah PG")
            r4.metric("TKP (PG: 166)", f"{res['tkp']} / 225", "Lulus PG" if res["tkp"] >= 166 else "Di Bawah PG")
            diag_data = res
        else:
            is_afirmasi = (active_user.get("jenis_formasi") == "KDKMP / KNMP")
            tpk_val = int(active_user.get("nilai_tpk_kdkmp", 0))
            res_skb = hitung_hasil_skb(questions, st.session_state.cat_answers, "NON_HITUNGAN_100", is_kdkmp_knmp=is_afirmasi, nilai_tpk=tpk_val)
            if "saved_cat_session_id" not in st.session_state:
                st.session_state.saved_cat_session_id = simpan_riwayat_ujian(
                    active_user["nik"], "SKB 2026",
                    skb_murni=res_skb["skor_murni"], skb_akhir=res_skb["skor_akhir"],
                    status_pg="TERSIMPAN",
                    rekomendasi_ringkas=res_skb["ringkasan_rekomendasi"],
                    detail_jawaban=res_skb["detail_jawaban"]
                )
            sid = st.session_state.saved_cat_session_id
            st.success(f"🎉 **UJIAN SKB SELESAI & TERSIMPAN PERMANEN KE DB (Sesi #{sid})!**")

            r1, r2, r3 = st.columns(3)
            r1.metric("Skor SKB Murni", f"{res_skb['skor_murni']} / {res_skb['nilai_maks']}")
            r2.metric("Afirmasi KDKMP/KNMP (+10%)", f"+{res_skb['tambahan_afirmasi']:.0f} pts", "TPK ≥ 120" if res_skb["tambahan_afirmasi"] > 0 else "Tidak Aktif")
            r3.metric("Nilai Akhir SKB", f"{res_skb['skor_akhir']:.0f} / {res_skb['nilai_maks']}", "Capped Maksimal")
            diag_data = res_skb

        st.divider()
        st.subheader("🔬 Analisis Diagnostik Mendalam & Rekomendasi Peningkatan Pengetahuan")
        tab_rek, tab_sub, tab_lvl, tab_bhs = st.tabs([
            "🎯 Rekomendasi Materi yang Perlu Ditingkatkan",
            "📊 Grafik & Peta Penguasaan Sub-Materi",
            "🧠 Evaluasi Tingkat Kesulitan (Basic vs HOTS)",
            "📖 Bedah Kunci Jawaban & Pembahasan Per Soal"
        ])

        with tab_rek:
            rek_list = diag_data["rekomendasi_list"]
            if not rek_list:
                st.balloons()
                st.success("🌟 **Luar Biasa!** Penguasaan Anda pada seluruh sub-materi uji sudah mencapai ≥ 80%. Pertahankan kecepatan dan ketelitian Anda!")
            else:
                st.warning(f"Ditemukan **{len(rek_list)} sub-materi** yang memerlukan penguatan pemahaman berdasarkan hasil jawaban Anda:")
                for item in rek_list:
                    with st.container(border=True):
                        c_rk1, c_rk2 = st.columns([3, 1])
                        c_rk1.markdown(f"#### 📌 {item['bidang']}")
                        c_rk2.markdown(f"**Prioritas: `{item['prioritas']}`**\nPenguasaan: **{item['penguasaan_persen']}%**")
                        st.markdown(f"**Tujuan Kompetensi (KepmenPANRB 674/2026):** {item['fokus_peningkatan']}")
                        st.info(f"💡 **Rekomendasi Belajar:** {item['saran_aksi']}")

        with tab_sub:
            df_sub_diag = pd.DataFrame(diag_data["ringkasan_submateri"])
            col_s1, col_s2 = st.columns([1.2, 1])
            with col_s1:
                st.dataframe(df_sub_diag, use_container_width=True, hide_index=True)
            with col_s2:
                fig_diag = px.bar(
                    df_sub_diag,
                    x="Penguasaan (%)",
                    y="Sub-Materi",
                    orientation="h",
                    color="Status",
                    title="Persentase Penguasaan per Sub-Materi (%)",
                    range_x=[0, 100]
                )
                st.plotly_chart(fig_diag, use_container_width=True)

        with tab_lvl:
            lvl_rows = []
            for lvl_name, st_l in diag_data["level_stats"].items():
                if st_l["jumlah_soal"] > 0:
                    akurasi = round((st_l["skor"] / st_l["maks"]) * 100, 1)
                    lvl_rows.append({
                        "Tingkatan Soal": lvl_name,
                        "Jumlah Butir": st_l["jumlah_soal"],
                        "Skor Diperoleh": f"{st_l['skor']} / {st_l['maks']}",
                        "Akurasi (%)": akurasi
                    })
            if lvl_rows:
                df_lvl = pd.DataFrame(lvl_rows)
                st.dataframe(df_lvl, use_container_width=True, hide_index=True)
                st.caption("Catatan: Jika akurasi pada level 'HOTS & FR' masih di bawah 70%, perbanyak latihan soal analisis kasus dan manajemen waktu 50 detik/soal.")

        with tab_bhs:
            for q in questions:
                ans_lbl = st.session_state.cat_answers.get(q["no"], "Tidak Dijawab")
                pts_now = int(q["options"][ans_lbl]["score"]) if (ans_lbl in q["options"]) else 0
                st.markdown(f"**No. {q['no']} [{q['jenis_tes']} — {q['sub_materi']}]** • Level: `{q['difficulty_level']}` • Skor Anda: **{pts_now}/5**")
                st.write(q["pertanyaan"])
                st.caption(f"Jawaban Anda: **{ans_lbl}** | Pembahasan Resmi: {q['pembahasan']}")
                st.divider()
    else:
        col_left, col_right = st.columns([2.2, 1])

    if ("cat_session_seed" not in st.session_state) or (st.session_state.get("cat_mode_active") != jenis_paket_cat):
        st.session_state.cat_mode_active = jenis_paket_cat
        st.session_state.cat_session_seed = int(time.time())
        st.session_state.cat_questions = get_randomized_exam_questions(jenis_paket_cat, st.session_state.cat_session_seed)
        st.session_state.cat_current_idx = 0
        st.session_state.cat_answers = {}
        st.session_state.cat_question_times = {}
        st.session_state.cat_q_enter_time = time.time()
        st.session_state.cat_start_time = time.time()
        st.session_state.cat_finished = False
        st.session_state.pop("saved_cat_session_id", None)

    if c_top2.button("🔀 Acak Ulang Soal & Opsi", use_container_width=True):
        st.session_state.cat_session_seed = int(time.time())
        st.session_state.cat_questions = get_randomized_exam_questions(jenis_paket_cat, st.session_state.cat_session_seed)
        st.session_state.cat_current_idx = 0
        st.session_state.cat_answers = {}
        st.session_state.cat_question_times = {}
        st.session_state.cat_q_enter_time = time.time()
        st.session_state.cat_start_time = time.time()
        st.session_state.cat_finished = False
        st.session_state.pop("saved_cat_session_id", None)
        st.rerun()

    if c_top3.button("🏁 Selesai Ujian & Simpan Skor", type="primary", use_container_width=True):
        st.session_state.cat_finished = True

    questions = st.session_state.cat_questions
    total_q = len(questions)
    answered_q = len(st.session_state.cat_answers)
    unanswered_q = total_q - answered_q

    elapsed = int(time.time() - st.session_state.cat_start_time)
    rem = max(0, durasi_detik - elapsed)
    mins, secs = divmod(rem, 60)
    hrs, mins = divmod(mins, 60)

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Jumlah Soal", f"{total_q} Butir")
    s2.metric("Sudah Dijawab (Hijau)", f"{answered_q} Soal")
    s3.metric("Belum Dijawab (Merah)", f"{unanswered_q} Soal")
    s4.metric("Sisa Waktu CAT", f"{hrs:02d}:{mins:02d}:{secs:02d}")

    if st.session_state.cat_finished:
        q_times = st.session_state.get("cat_question_times", {})
        if jenis_paket_cat == "SKD":
            res = hitung_hasil_skd(questions, st.session_state.cat_answers, q_times)
            save_twk = res["proj_twk"] if res["is_sample_mode"] else res["twk"]
            save_tiu = res["proj_tiu"] if res["is_sample_mode"] else res["tiu"]
            save_tkp = res["proj_tkp"] if res["is_sample_mode"] else res["tkp"]

            if "saved_cat_session_id" not in st.session_state:
                st.session_state.saved_cat_session_id = simpan_riwayat_ujian(
                    active_user["nik"], "SKD 2026",
                    twk=save_twk, tiu=save_tiu, tkp=save_tkp,
                    status_pg=res["status_pg"],
                    rekomendasi_ringkas=res["ringkasan_rekomendasi"],
                    detail_jawaban=res["detail_jawaban"]
                )
            sid = st.session_state.saved_cat_session_id
            st.success(f"🎉 **UJIAN SKD SELESAI & TERSIMPAN PERMANEN KE DB (Sesi #{sid} • {res['status_pg']})!**")

            if res["is_sample_mode"]:
                st.info(f"ℹ️ **Mode Kalibrasi Sampel ({total_q} Soal):** Menampilkan skor mentah sekaligus proyeksi skala penuh 110 soal (550 poin) sesuai KepmenPANRB 674/2026.")

            r1, r2, r3, r4 = st.columns(4)
            r1.metric("Skor Proyeksi SKD (110 Soal)", f"{res['proj_total']} / 550", res["status_pg"])
            r2.metric("TWK (PG: 65)", f"{save_twk} / 150", f"Mentah: {res['twk']}")
            r3.metric("TIU (PG: 80)", f"{save_tiu} / 175", f"Mentah: {res['tiu']}")
            r4.metric("TKP (PG: 166)", f"{save_tkp} / 225", f"Mentah: {res['tkp']}")
            diag_data = res
        else:
            is_afirmasi = (active_user.get("jenis_formasi") == "KDKMP / KNMP")
            tpk_val = int(active_user.get("nilai_tpk_kdkmp", 0))
            res_skb = hitung_hasil_skb(questions, st.session_state.cat_answers, "NON_HITUNGAN_100", is_kdkmp_knmp=is_afirmasi, nilai_tpk=tpk_val, question_times=q_times)
            if "saved_cat_session_id" not in st.session_state:
                st.session_state.saved_cat_session_id = simpan_riwayat_ujian(
                    active_user["nik"], "SKB 2026",
                    skb_murni=res_skb["skor_murni"], skb_akhir=res_skb["skor_akhir"],
                    status_pg="TERSIMPAN",
                    rekomendasi_ringkas=res_skb["ringkasan_rekomendasi"],
                    detail_jawaban=res_skb["detail_jawaban"]
                )
            sid = st.session_state.saved_cat_session_id
            st.success(f"🎉 **UJIAN SKB SELESAI & TERSIMPAN PERMANEN KE DB (Sesi #{sid})!**")

            r1, r2, r3 = st.columns(3)
            r1.metric("Skor SKB Murni", f"{res_skb['skor_murni']} / {res_skb['nilai_maks']}")
            r2.metric("Afirmasi KDKMP/KNMP (+10%)", f"+{res_skb['tambahan_afirmasi']:.0f} pts", "TPK ≥ 120" if res_skb["tambahan_afirmasi"] > 0 else "Tidak Aktif")
            r3.metric("Nilai Akhir SKB", f"{res_skb['skor_akhir']:.0f} / {res_skb['nilai_maks']}", "Capped Maksimal")
            diag_data = res_skb

        st.divider()
        st.subheader("🔬 Analisis Diagnostik Mendalam, Akurat & Rekomendasi Peningkatan Pengetahuan")
        tab_rek, tab_sub, tab_lvl, tab_bhs = st.tabs([
            "🎯 Rekomendasi Materi yang Perlu Ditingkatkan",
            "📊 Grafik Radar & Peta Penguasaan Sub-Materi",
            "🧠 Evaluasi Tingkat Kesulitan & Manajemen Waktu",
            "📖 Bedah Kunci Jawaban & Pembahasan Per Soal"
        ])

        with tab_rek:
            rek_list = diag_data["rekomendasi_list"]
            if not rek_list:
                st.balloons()
                st.success("🌟 **Luar Biasa!** Penguasaan Anda pada seluruh sub-materi uji sudah mencapai ≥ 80% dengan manajemen waktu optimal. Pertahankan konsistensi Anda!")
            else:
                st.warning(f"Ditemukan **{len(rek_list)} bidang kompetensi** yang memerlukan penguatan pemahaman & strategi pengerjaan berdasarkan hasil ujian Anda:")
                for item in rek_list:
                    with st.container(border=True):
                        c_rk1, c_rk2 = st.columns([3, 1])
                        c_rk1.markdown(f"#### 📌 {item['bidang']}")
                        c_rk2.markdown(f"**Prioritas: `{item['prioritas']}`**\nPenguasaan: **{item['penguasaan_persen']}%** ({item['avg_detik']} dtk/soal)")
                        st.markdown(f"**Indikator Kompetensi Resmi (KepmenPANRB 674/2026):** {item['fokus_peningkatan']}")
                        st.info(f"💡 **Rekomendasi Peningkatan Pengetahuan:** {item['saran_aksi']}")

        with tab_sub:
            df_sub_diag = pd.DataFrame(diag_data["ringkasan_submateri"])
            col_s1, col_s2 = st.columns([1.15, 1])
            with col_s1:
                st.dataframe(df_sub_diag, use_container_width=True, hide_index=True)
            with col_s2:
                fig_diag = px.bar(
                    df_sub_diag,
                    x="Penguasaan (%)",
                    y="Sub-Materi",
                    orientation="h",
                    color="Status",
                    title="Persentase Penguasaan per Sub-Materi (%)",
                    range_x=[0, 100]
                )
                st.plotly_chart(fig_diag, use_container_width=True)

            if len(df_sub_diag) >= 3:
                fig_radar = px.line_polar(
                    df_sub_diag,
                    r="Penguasaan (%)",
                    theta="Sub-Materi",
                    line_close=True,
                    range_r=[0, 100],
                    title="Peta Radar Keseimbangan Kompetensi ASN 2026"
                )
                fig_radar.update_traces(fill="toself")
                st.plotly_chart(fig_radar, use_container_width=True)

        with tab_lvl:
            lvl_rows = []
            for lvl_name, st_l in diag_data["level_stats"].items():
                if st_l["jumlah_soal"] > 0:
                    akurasi = round((st_l["skor"] / st_l["maks"]) * 100, 1)
                    avg_w = round(st_l["total_detik"] / st_l["jumlah_soal"], 1)
                    lvl_rows.append({
                        "Tingkatan Soal": lvl_name,
                        "Jumlah Butir": st_l["jumlah_soal"],
                        "Skor Diperoleh": f"{st_l['skor']} / {st_l['maks']}",
                        "Akurasi (%)": akurasi,
                        "Rata-rata Waktu (dtk/soal)": avg_w
                    })
            if lvl_rows:
                df_lvl = pd.DataFrame(lvl_rows)
                st.dataframe(df_lvl, use_container_width=True, hide_index=True)
                st.caption("Standar Ideal CAT BKN: 100 menit untuk 110 soal = maksimal 54,5 detik per butir soal. Jika akurasi pada level 'HOTS & FR' < 70%, perbanyak latihan soal penalaran analitis dan studi kasus.")

        with tab_bhs:
            for q in questions:
                ans_lbl = st.session_state.cat_answers.get(q["no"], "Tidak Dijawab")
                pts_now = int(q["options"][ans_lbl]["score"]) if (ans_lbl in q["options"]) else 0
                st.markdown(f"**No. {q['no']} [{q['jenis_tes']} — {q['sub_materi']}]** • Level: `{q['difficulty_level']}` • Skor Anda: **{pts_now}/5**")
                st.write(q["pertanyaan"])
                st.caption(f"Jawaban Anda: **{ans_lbl}** | Pembahasan Resmi: {q['pembahasan']}")
                st.divider()
    else:
        col_left, col_right = st.columns([2.2, 1])
        idx = st.session_state.cat_current_idx
        curr_q = questions[idx]

        def _catat_durasi_butir(q_no):
            dur = max(1, int(time.time() - st.session_state.get("cat_q_enter_time", time.time())))
            st.session_state.cat_question_times[q_no] = st.session_state.cat_question_times.get(q_no, 0) + dur
            st.session_state.cat_q_enter_time = time.time()

        with col_left:
            with st.container(border=True):
                st.markdown(f"**Soal No. {curr_q['no']} dari {total_q}** • `{curr_q['jenis_tes']} — {curr_q['sub_materi']}` • Level: **{curr_q['difficulty_level']}**")
                st.divider()
                st.write(curr_q["pertanyaan"])

                opts_labels = ["A", "B", "C", "D", "E"]
                opts_display = [f"{lbl}. {curr_q['options'][lbl]['text']}" for lbl in opts_labels]
                saved_ans = st.session_state.cat_answers.get(curr_q["no"])
                saved_idx = opts_labels.index(saved_ans) if saved_ans in opts_labels else None

                choice = st.radio(
                    "Pilih Jawaban Anda:",
                    opts_display,
                    index=saved_idx,
                    key=f"radio_q_{curr_q['no']}"
                )

                btn1, btn2, btn3 = st.columns([1, 1.3, 1.1])
                if btn1.button("⬅️ Sebelumnya", use_container_width=True, disabled=idx == 0):
                    _catat_durasi_butir(curr_q["no"])
                    st.session_state.cat_current_idx -= 1
                    st.rerun()

                if btn2.button("💾 Simpan dan Lanjutkan", type="primary", use_container_width=True):
                    if choice:
                        _catat_durasi_butir(curr_q["no"])
                        chosen_letter = choice.split(".")[0]
                        st.session_state.cat_answers[curr_q["no"]] = chosen_letter
                        if idx < total_q - 1:
                            st.session_state.cat_current_idx += 1
                        st.rerun()
                    else:
                        st.warning("Silakan pilih salah satu opsi A–E terlebih dahulu.")

                if btn3.button("⏭️ Lewatkan Soal Ini", use_container_width=True):
                    _catat_durasi_butir(curr_q["no"])
                    if idx < total_q - 1:
                        st.session_state.cat_current_idx += 1
                        st.rerun()

        with col_right:
            st.markdown("#### Navigasi Nomor Soal")
            st.caption("🟩 Hijau = Sudah Dijawab | 🟥 Merah = Belum Dijawab")
            grid_cols = st.columns(5)
            for i, q_item in enumerate(questions):
                q_no = q_item["no"]
                is_ans = q_no in st.session_state.cat_answers
                label_btn = f"🟩 {q_no}" if is_ans else f"🟥 {q_no}"
                if grid_cols[i % 5].button(label_btn, key=f"nav_{q_no}", use_container_width=True):
                    _catat_durasi_butir(curr_q["no"])
                    st.session_state.cat_current_idx = i
                    st.rerun()

# ==============================================================================
# 9. SKEMA DATABASE ERD, AUDIT LOG & SPESIFIKASI TINGKATAN SOAL
# ==============================================================================
elif selected_role.startswith("9."):
    st.title("🗄️ Arsitektur Skema Database Inti (ERD), Audit Log & Tingkat Soal")
    st.caption("Memastikan seluruh transaksi registrasi, login, bank soal, dan hasil CAT tersimpan permanen di database.")

    tab_erd_sql, tab_audit = st.tabs(["📐 Skema SQL ERD & Tingkat Soal", "📜 Log Aktivitas Database (Live Audit Trail)"])

    with tab_erd_sql:
        col_e1, col_e2, col_e3 = st.columns(3)
        for col_box, (lvl_key, lvl_val) in zip([col_e1, col_e2, col_e3], DIFFICULTY_LEVELS.items()):
            with col_box:
                st.markdown(f"### `{lvl_val['kode']}`")
                st.write(f"**{lvl_val['label']}**")
                st.caption(lvl_val["deskripsi"])
                st.info(f"Akses Tier: {', '.join(lvl_val['akses_tier'])}")

        with open("docs/schema_erd_2026.sql", "r", encoding="utf-8") as f:
            sql_text = f.read()
        st.code(sql_text, language="sql")

    with tab_audit:
        conn = get_connection()
        df_logs = pd.read_sql_query("SELECT id, actor_email, aksi, detail, created_at FROM audit_logs ORDER BY id DESC LIMIT 100", conn)
        conn.close()
        st.dataframe(df_logs, use_container_width=True, hide_index=True)
