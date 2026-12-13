import os
import json
import base64
import hashlib
import pandas as pd
import streamlit as st
from datetime import datetime

# ==============================================================================
# KONFIGURASI HALAMAN & DESAIN ANTARMUKA SUPER ELEGAN (idihermansyah.my.id)
# ==============================================================================
st.set_page_config(
    page_title="Idi Hermansyah | Portal Akademik & Repositori Karya (idihermansyah.my.id)",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_ROOT_PATH = os.path.join(os.path.dirname(__file__), "database_idihermansyah.json")
DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "database_idihermansyah.json")
DRIVE_MASTER_DATA_PATH = "/content/drive/MyDrive/DOSEN/Output_Penelitian/01_Database_Karya_dan_Pintasan/database_idihermansyah.json"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Lora:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}
h1, h2, h3 {
    font-family: 'Lora', serif !important;
    letter-spacing: -0.015em;
}
code, pre {
    font-family: 'JetBrains Mono', monospace !important;
}

.top-academic-bar {
    background: #08162B;
    color: #CBD5E1;
    padding: 0.55rem 1.25rem;
    border-radius: 12px;
    font-size: 0.78rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 1rem;
    border: 1px solid rgba(255,255,255,0.08);
}
.top-academic-bar a {
    color: #FDE68A;
    background: rgba(253, 230, 138, 0.1);
    border: 1px solid rgba(253, 230, 138, 0.28);
    padding: 0.2rem 0.6rem;
    border-radius: 999px;
    text-decoration: none;
    font-weight: 600;
    margin-left: 0.45rem;
    display: inline-block;
    transition: all 0.2s ease;
}
.top-academic-bar a:hover {
    background: rgba(253, 230, 138, 0.24);
    border-color: #FDE68A;
    color: #FFFFFF;
}

.hero-card {
    background: radial-gradient(circle at top right, #1E3A8A 0%, #0F294A 52%, #081529 100%);
    color: #FFFFFF;
    padding: 2.3rem 2.5rem;
    border-radius: 22px;
    border: 1px solid rgba(253, 230, 138, 0.22);
    box-shadow: 0 22px 45px -15px rgba(15, 41, 74, 0.42);
    margin-bottom: 1.5rem;
}
.domain-pill {
    display: inline-block;
    background: rgba(253, 230, 138, 0.14);
    border: 1px solid rgba(253, 230, 138, 0.45);
    color: #FDE68A;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    padding: 0.3rem 0.85rem;
    border-radius: 999px;
    margin-bottom: 0.85rem;
}
.hero-title {
    font-family: 'Lora', serif;
    font-size: 2.15rem;
    font-weight: 700;
    margin: 0 0 0.4rem 0;
    color: #FFFFFF;
}
.hero-sub {
    color: #CBD5E1;
    font-size: 0.95rem;
    line-height: 1.65;
    max-width: 820px;
}

.metric-box {
    background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%);
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 1.15rem 1.2rem;
    text-align: center;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.03);
}
.metric-val {
    font-family: 'Lora', serif;
    font-size: 1.85rem;
    font-weight: 700;
    color: #0F294A;
}
.metric-lbl {
    font-size: 0.73rem;
    font-weight: 700;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.elegant-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 1.25rem 1.4rem;
    margin-bottom: 0.75rem;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.025);
}
.badge-web {
    background: #0F294A;
    color: #FFFFFF;
    font-size: 0.7rem;
    font-weight: 600;
    padding: 0.22rem 0.65rem;
    border-radius: 6px;
}
.badge-karya {
    background: #065F46;
    color: #FFFFFF;
    font-size: 0.7rem;
    font-weight: 600;
    padding: 0.22rem 0.65rem;
    border-radius: 6px;
}
.badge-mhs {
    background: #3730A3;
    color: #FFFFFF;
    font-size: 0.7rem;
    font-weight: 600;
    padding: 0.22rem 0.65rem;
    border-radius: 6px;
}
.badge-cat {
    background: #F1F5F9;
    color: #334155;
    font-size: 0.7rem;
    font-weight: 600;
    padding: 0.22rem 0.65rem;
    border-radius: 6px;
    margin-left: 0.35rem;
}
.avatar-hero {
    width: 112px;
    height: 112px;
    border-radius: 50%;
    object-fit: cover;
    border: 3px solid #FDE68A;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.35);
    background: #1E3A8A;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'Lora', serif;
    font-size: 2.1rem;
    font-weight: 700;
    color: #FDE68A;
}
.avatar-small {
    width: 54px;
    height: 54px;
    border-radius: 50%;
    object-fit: cover;
    border: 2px solid #0F294A;
    background: #E2E8F0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    color: #0F294A;
    font-size: 1.05rem;
}
</style>
""", unsafe_allow_html=True)


# ==============================================================================
# FUNGSI PENYIMPANAN ATOMIK, AUTENTIKASI 3-PERAN, & SELEKSI MASSAL (CHECKLIST ALL)
# ==============================================================================
def konversi_upload_ke_base64(uploaded_file) -> str:
    """Mengonversi berkas gambar unggahan (JPG/PNG/WEBP) menjadi Data URI Base64."""
    if uploaded_file is None:
        return ""
    raw_bytes = uploaded_file.getvalue()
    mime = uploaded_file.type or "image/png"
    b64_str = base64.b64encode(raw_bytes).decode("utf-8")
    return f"data:{mime};base64,{b64_str}"

def dapatkan_inisial(nama: str) -> str:
    bagian = [p[0].upper() for p in (nama or "ID").split() if p and p[0].isalpha()]
    return "".join(bagian[:2]) or "ID"

def dapatkan_schema_default() -> dict:
    return {
        "schema_version": "4.3.0",
        "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "metadata_penelitian": {
            "domain_target": "idihermansyah.my.id",
            "peneliti_utama": "Idi Hermansyah, S.Kom., M.Kom.",
            "jabatan_fungsional": "Lektor / Dosen Tetap",
            "nidn": "0415088802",
            "afiliasi": "Fakultas Ilmu Komputer • Universitas Nusantara",
            "email": "idi.hermansyah@univ.ac.id",
            "username_dosen": "idihermansyah",
            "pin_dosen_hash": hashlib.sha256("123456".encode()).hexdigest(),
            "foto_profil_base64": "",
            "bio_singkat": "Portal akademik resmi, repositori karya ilmiah, dan ruang kolaborasi riset mahasiswa bimbingan.",
            "tautan_akademik": {
                "google_scholar": "https://scholar.google.com",
                "sinta": "https://sinta.kemdikbud.go.id",
                "scopus": "https://www.scopus.com",
                "orcid": "https://orcid.org",
                "referensi": "https://garuda.kemdikbud.go.id"
            },
            "metrik_akademik": {"publikasi_ilmiah": 42, "sitasi_scholar": 318, "h_index": 11, "hki_buku": 9}
        },
        "jalur_pintasan": [],
        "akun_mahasiswa": [],
        "repositori_karya": [],
        "pengajaran_materi": [],
        "referensi_jurnal": [],
        "log_aktivitas_autentikasi": []
    }

def validasi_integritas_relasional(payload: dict) -> dict:
    """Memastikan seluruh struktur kunci, relasi NIM mahasiswa, dan ID unik valid sebelum disimpan."""
    default_schema = dapatkan_schema_default()
    for k, v in default_schema.items():
        if k not in payload:
            payload[k] = v

    nim_terdaftar = {str(m.get("nim", "")).strip() for m in payload.get("akun_mahasiswa", []) if m.get("nim")}
    for idx, karya in enumerate(payload.get("repositori_karya", []), start=1):
        karya.setdefault("id", idx)
        karya.setdefault("status_moderasi", "TERBIT")
        nim_karya = str(karya.get("studentNim", "")).strip()
        karya["terintegrasi_akun_mhs"] = bool(nim_karya and nim_karya in nim_terdaftar)

    for idx, sc in enumerate(payload.get("jalur_pintasan", []), start=101):
        sc.setdefault("id", idx)
        sc.setdefault("pinned", False)

    for idx, mk in enumerate(payload.get("pengajaran_materi", []), start=201):
        mk.setdefault("id", idx)
        mk.setdefault("url_rps", "")

    for idx, rf in enumerate(payload.get("referensi_jurnal", []), start=301):
        rf.setdefault("id", idx)
        rf.setdefault("indeksasi", "SINTA 2")
        rf.setdefault("tahun", 2025)
        rf.setdefault("url_jurnal", "")

    return payload

def inisialisasi_database_aman():
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    if not os.path.exists(DATA_PATH) and not os.path.exists(DATA_ROOT_PATH):
        if os.path.exists(DRIVE_MASTER_DATA_PATH):
            with open(DRIVE_MASTER_DATA_PATH, "r", encoding="utf-8") as f:
                save_database(json.load(f))
        else:
            save_database(dapatkan_schema_default())
    elif os.path.exists(DATA_ROOT_PATH) and not os.path.exists(DATA_PATH):
        with open(DATA_ROOT_PATH, "r", encoding="utf-8") as f:
            save_database(json.load(f))

def load_database() -> dict:
    inisialisasi_database_aman()
    sumber = DATA_ROOT_PATH if os.path.exists(DATA_ROOT_PATH) else DATA_PATH
    with open(sumber, "r", encoding="utf-8") as f:
        data = json.load(f)
    return validasi_integritas_relasional(data)

def save_database(payload: dict) -> str:
    payload = validasi_integritas_relasional(payload)
    payload["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    kanonik = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    checksum = hashlib.sha256(kanonik.encode("utf-8")).hexdigest()[:16].upper()
    payload["integrity_checksum"] = checksum

    # 1. Simpan Atomik ke Root & Folder data/ Aplikasi Web (database_idihermansyah.json)
    for target_web_db in [DATA_ROOT_PATH, DATA_PATH]:
        os.makedirs(os.path.dirname(target_web_db), exist_ok=True)
        tmp_path = f"{target_web_db}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=4, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, target_web_db)

    # 2. Sinkronisasi Otomatis ke Database Master Google Drive apabila dijalankan di lingkungan Colab/Drive
    if os.path.exists(os.path.dirname(DRIVE_MASTER_DATA_PATH)):
        tmp_drive = f"{DRIVE_MASTER_DATA_PATH}.tmp"
        with open(tmp_drive, "w", encoding="utf-8") as f_drv:
            json.dump(payload, f_drv, indent=4, ensure_ascii=False)
            f_drv.flush()
            os.fsync(f_drv.fileno())
        os.replace(tmp_drive, DRIVE_MASTER_DATA_PATH)

    return checksum

def catat_log_aktivitas(payload, aktor, peran, aksi, status, keterangan):
    logs = payload.setdefault("log_aktivitas_autentikasi", [])
    logs.insert(0, {
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "aktor": aktor,
        "peran": peran,
        "aksi": aksi,
        "status": status,
        "keterangan": keterangan
    })
    payload["log_aktivitas_autentikasi"] = logs[:300]
    save_database(payload)

def render_toolbar_seleksi(prefix_key, daftar_item, label_entitas="item", allow_bulk_acc=False):
    """
    Komponen standar manajemen daftar:
    - Tombol Ceklis Semua (Checklist All) & Batal Ceklis
    - Indikator jumlah item terpilih
    - Tombol Hapus Terpilih (Bulk Delete) & Validasi Massal (opsional)
    """
    all_ids = [str(x.get("id") or x.get("nim")) for x in daftar_item]
    sel_state_key = f"{prefix_key}_selected_ids"
    if sel_state_key not in st.session_state:
        st.session_state[sel_state_key] = set()

    st.session_state[sel_state_key] = {i for i in st.session_state[sel_state_key] if i in all_ids}
    jumlah_terpilih = len(st.session_state[sel_state_key])

    c1, c2, c3, c4 = st.columns([1.2, 1.2, 1.5, 1.6])
    with c1:
        if st.button(f"☑️ Ceklis Semua ({len(all_ids)})", key=f"{prefix_key}_chk_all", use_container_width=True):
            st.session_state[sel_state_key] = set(all_ids)
            for item_id in all_ids:
                st.session_state[f"{prefix_key}_cb_{item_id}"] = True
            st.rerun()
    with c2:
        if st.button("⬜ Batal Ceklis", key=f"{prefix_key}_unchk_all", use_container_width=True):
            st.session_state[sel_state_key] = set()
            for item_id in all_ids:
                st.session_state[f"{prefix_key}_cb_{item_id}"] = False
            st.rerun()
    with c3:
        st.markdown(
            f"<div style='padding:0.42rem 0.75rem; background:#F1F5F9; border-radius:8px; "
            f"font-size:0.8rem; font-weight:600; color:#0F294A; text-align:center;'>"
            f"Terpilih: {jumlah_terpilih} {label_entitas}</div>",
            unsafe_allow_html=True
        )
    aksi_massal = None
    with c4:
        if jumlah_terpilih > 0:
            if allow_bulk_acc:
                b_acc, b_del = st.columns(2)
                with b_acc:
                    if st.button("✅ ACC Terpilih", key=f"{prefix_key}_bulk_acc", type="primary", use_container_width=True):
                        aksi_massal = "BULK_ACC"
                with b_del:
                    if st.button("🗑️ Hapus", key=f"{prefix_key}_bulk_del", use_container_width=True):
                        aksi_massal = "BULK_DELETE"
            else:
                if st.button(f"🗑️ Hapus Terpilih ({jumlah_terpilih})", key=f"{prefix_key}_bulk_del", type="primary", use_container_width=True):
                    aksi_massal = "BULK_DELETE"
    return st.session_state[sel_state_key], aksi_massal


db = load_database()
meta = db.get("metadata_penelitian", {})
metrik = meta.get("metrik_akademik", {})
tautan_ak = meta.get("tautan_akademik", {})

# Inisialisasi Session State 3-Peran (UMUM, MAHASISWA, ADMIN_DOSEN)
if "user_role" not in st.session_state:
    st.session_state.user_role = "UMUM"
if "active_user_id" not in st.session_state:
    st.session_state.active_user_id = "PUBLIK"
if "active_user_name" not in st.session_state:
    st.session_state.active_user_name = "Pengunjung Umum"
if "active_user_prodi" not in st.session_state:
    st.session_state.active_user_prodi = ""

pending_mhs = [m for m in db.get("akun_mahasiswa", []) if m.get("status_validasi") == "MENUNGGU_VALIDASI"]
pending_karya_mhs = [k for k in db.get("repositori_karya", []) if k.get("status_moderasi") == "MENUNGGU_ACC_DOSEN"]
karya_publik = [k for k in db.get("repositori_karya", []) if k.get("status_moderasi", "TERBIT") == "TERBIT"]


# ==============================================================================
# SIDEBAR: IDENTITAS, PINTASAN TERSEMAT, & PORTAL LOGIN 3-PERAN
# ==============================================================================
with st.sidebar:
    foto_dosen_sb = meta.get("foto_profil_base64", "")
    if foto_dosen_sb:
        st.markdown(
            f"<div style='display:flex; align-items:center; gap:12px; margin-bottom:0.4rem;'>"
            f"<img src='{foto_dosen_sb}' class='avatar-small'/>"
            f"<div><div style='font-weight:700; color:#0F294A; font-size:0.95rem;'>🌐 {meta.get('domain_target', 'idihermansyah.my.id')}</div>"
            f"<div style='font-size:0.75rem; color:#64748B;'>{meta.get('peneliti_utama')}</div></div></div>",
            unsafe_allow_html=True
        )
    else:
        st.markdown(f"### 🌐 `{meta.get('domain_target', 'idihermansyah.my.id')}`")
        st.caption(f"{meta.get('peneliti_utama')} • {meta.get('jabatan_fungsional', 'Dosen')}")
    st.divider()

    st.markdown("#### 📌 Pintasan Tersemat")
    pinned_sites = [s for s in db.get("jalur_pintasan", []) if s.get("pinned")]
    if not pinned_sites:
        st.caption("Belum ada pintasan tersemat.")
    else:
        for site in pinned_sites:
            st.link_button(f"↗ {site['title']}", site["url"], use_container_width=True)

    st.divider()
    st.markdown("#### 🔐 Status & Akses Sesi")

    if st.session_state.user_role == "ADMIN_DOSEN":
        st.success(f"🛡️ **ADMIN DOSEN AKTIF**\n\nID: `{st.session_state.active_user_id}`")
        if pending_mhs or pending_karya_mhs:
            st.warning(f"⏳ Antrean Validasi: **{len(pending_mhs)} Akun Mhs**, **{len(pending_karya_mhs)} Karya**")
        if st.button("🚪 Keluar (Kembali ke Mode Umum)", use_container_width=True):
            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "LOGOUT", "BERHASIL", "Admin dosen keluar dari sesi.")
            st.session_state.user_role = "UMUM"
            st.session_state.active_user_id = "PUBLIK"
            st.session_state.active_user_name = "Pengunjung Umum"
            st.rerun()

    elif st.session_state.user_role == "MAHASISWA":
        st.info(f"🎓 **MAHASISWA TERVALIDASI**\n\n{st.session_state.active_user_name}\nNIM: `{st.session_state.active_user_id}`")
        if st.button("🚪 Keluar Akun Mahasiswa", use_container_width=True):
            catat_log_aktivitas(db, st.session_state.active_user_id, "MAHASISWA", "LOGOUT", "BERHASIL", "Mahasiswa keluar dari sesi.")
            st.session_state.user_role = "UMUM"
            st.session_state.active_user_id = "PUBLIK"
            st.session_state.active_user_name = "Pengunjung Umum"
            st.rerun()

    else:
        st.info("👁️ **ANTARMUKA PUBLIK (UMUM)**\n\nAkses terbuka untuk membaca karya, menyalin sitasi, dan registrasi mahasiswa.")
        pilihan_login = st.radio("Masuk Sebagai:", ["Mahasiswa Bimbingan", "Admin Dosen"], horizontal=True)

        if pilihan_login == "Mahasiswa Bimbingan":
            with st.form("sidebar_login_mhs"):
                nim_in = st.text_input("NIM Mahasiswa", placeholder="Contoh: 210401089")
                pwd_mhs_in = st.text_input("Kata Sandi", type="password", placeholder="Sandi demo: mhs123")
                if st.form_submit_button("Masuk Ruang Mahasiswa", type="primary", use_container_width=True):
                    pwd_hash = hashlib.sha256(pwd_mhs_in.strip().encode()).hexdigest()
                    akun_cocok = next((m for m in db.get("akun_mahasiswa", []) if m.get("nim") == nim_in.strip()), None)
                    if not akun_cocok or akun_cocok.get("password_hash") != pwd_hash:
                        catat_log_aktivitas(db, nim_in.strip() or "ANON", "MAHASISWA", "LOGIN", "GAGAL", "NIM atau kata sandi salah.")
                        st.error("NIM atau kata sandi tidak sesuai.")
                    elif akun_cocok.get("status_validasi") != "DISETUJUI":
                        catat_log_aktivitas(db, nim_in.strip(), "MAHASISWA", "LOGIN", "DITOLAK_BELUM_VALIDASI", f"Status: {akun_cocok.get('status_validasi')}")
                        st.warning(f"Akun Anda berstatus **{akun_cocok.get('status_validasi')}**. Menunggu validasi Dosen.")
                    else:
                        st.session_state.user_role = "MAHASISWA"
                        st.session_state.active_user_id = akun_cocok["nim"]
                        st.session_state.active_user_name = akun_cocok["nama"]
                        st.session_state.active_user_prodi = akun_cocok.get("prodi", "")
                        catat_log_aktivitas(db, akun_cocok["nim"], "MAHASISWA", "LOGIN", "BERHASIL", f"Mahasiswa {akun_cocok['nama']} masuk.")
                        st.rerun()
        else:
            with st.form("sidebar_login_dosen"):
                user_in = st.text_input("ID Admin Dosen", value=meta.get("username_dosen", "idihermansyah"))
                pin_in = st.text_input("PIN Keamanan", type="password", placeholder="PIN default: 123456")
                if st.form_submit_button("Masuk Ruang Admin Dosen", type="primary", use_container_width=True):
                    pin_hash = hashlib.sha256(pin_in.strip().encode()).hexdigest()
                    if user_in.strip() == meta.get("username_dosen", "idihermansyah") and pin_hash == meta.get("pin_dosen_hash"):
                        st.session_state.user_role = "ADMIN_DOSEN"
                        st.session_state.active_user_id = user_in.strip()
                        st.session_state.active_user_name = meta.get("peneliti_utama")
                        catat_log_aktivitas(db, user_in.strip(), "ADMIN_DOSEN", "LOGIN", "BERHASIL", "Login admin dosen melalui sidebar.")
                        st.rerun()
                    else:
                        catat_log_aktivitas(db, user_in.strip(), "ADMIN_DOSEN", "LOGIN", "GAGAL", "Percobaan login admin dosen dengan PIN salah.")
                        st.error("ID Dosen atau PIN keamanan salah.")


# ==============================================================================
# BILAH AFILIASI AKADEMIK ATAS & HERO BANNER EKSEKUTIF
# ==============================================================================
foto_dosen_hero = meta.get("foto_profil_base64", "")
inisial_dosen = dapatkan_inisial(meta.get("peneliti_utama", "Idi Hermansyah"))
avatar_hero_html = (
    f"<img src='{foto_dosen_hero}' class='avatar-hero' alt='Foto Profil Dosen'/>"
    if foto_dosen_hero
    else f"<div class='avatar-hero'>{inisial_dosen}</div>"
)

st.markdown(f"""
<div class="top-academic-bar">
    <div>🏛️ <strong>{meta.get('afiliasi')}</strong> &nbsp;|&nbsp; NIDN: <code>{meta.get('nidn', '-')}</code></div>
    <div>
        Indeksasi Akademik:
        <a href="{tautan_ak.get('google_scholar', '#')}" target="_blank">Google Scholar ↗</a>
        <a href="{tautan_ak.get('sinta', '#')}" target="_blank">SINTA ↗</a>
        <a href="{tautan_ak.get('scopus', '#')}" target="_blank">Scopus ↗</a>
        <a href="{tautan_ak.get('orcid', '#')}" target="_blank">ORCID ↗</a>
        <a href="{tautan_ak.get('referensi', '#')}" target="_blank">REFERENSI ↗</a>
    </div>
</div>

<div class="hero-card">
    <div style="display:flex; align-items:center; gap:1.6rem; flex-wrap:wrap;">
        <div style="flex-shrink:0;">{avatar_hero_html}</div>
        <div style="flex:1; min-width:260px;">
            <div class="domain-pill">🌐 {meta.get('domain_target', 'idihermansyah.my.id')} &nbsp;•&nbsp; Portal Akademik & Repositori Resmi</div>
            <h1 class="hero-title">{meta.get('peneliti_utama')}</h1>
            <div style="color:#FDE68A; font-size:0.9rem; font-weight:600; margin-bottom:0.75rem;">
                {meta.get('jabatan_fungsional', 'Dosen Tetap')} &nbsp;•&nbsp; 📧 {meta.get('email')}
            </div>
            <p class="hero-sub">{meta.get('bio_singkat')}</p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown(f'<div class="metric-box"><div class="metric-val">{len(karya_publik)} / {metrik.get("publikasi_ilmiah", 42)}</div><div class="metric-lbl">Karya Terbit / Total</div></div>', unsafe_allow_html=True)
with m2:
    st.markdown(f'<div class="metric-box"><div class="metric-val">{metrik.get("sitasi_scholar", 318)}</div><div class="metric-lbl">Sitasi Google Scholar</div></div>', unsafe_allow_html=True)
with m3:
    st.markdown(f'<div class="metric-box"><div class="metric-val">{metrik.get("h_index", 11)}</div><div class="metric-lbl">h-index Akademik</div></div>', unsafe_allow_html=True)
with m4:
    st.markdown(f'<div class="metric-box"><div class="metric-val">{len([m for m in db.get("akun_mahasiswa", []) if m.get("status_validasi")=="DISETUJUI"])}</div><div class="metric-lbl">Mahasiswa Tervalidasi</div></div>', unsafe_allow_html=True)

st.write("")


# ==============================================================================
# NAVIGASI UTAMA BERDASARKAN HAK AKSES PERAN
# ==============================================================================
daftar_tab = [
    "🔗 Jalur Pintasan Website & Karya",
    "📚 Repositori Karya & Publikasi",
    "🎓 Publikasi Jurnal Mahasiswa",
    "📖 Pengajaran & Materi Kuliah",
    "📖 REFERENSI (JURNAL)"
]

if st.session_state.user_role == "UMUM":
    daftar_tab.append("🔐 Registrasi Mahasiswa & Login")
elif st.session_state.user_role == "MAHASISWA":
    daftar_tab.append("✍️ Ruang Mahasiswa (Karya & Profil)")
elif st.session_state.user_role == "ADMIN_DOSEN":
    daftar_tab.append(f"🛡️ Ruang Admin Dosen ({len(pending_mhs) + len(pending_karya_mhs)} Pending)")

tabs = st.tabs(daftar_tab)
tab_pintasan, tab_karya, tab_mhs, tab_ajar, tab_ref = tabs[0], tabs[1], tabs[2], tabs[3], tabs[4]
tab_auth = tabs[5] if st.session_state.user_role == "UMUM" else None
tab_ruang_mhs = tabs[5] if st.session_state.user_role == "MAHASISWA" else None
tab_dosen = tabs[5] if st.session_state.user_role == "ADMIN_DOSEN" else None


# === TAB 1: JALUR PINTASAN KHUSUS WEBSITE & KARYA ===
with tab_pintasan:
    st.subheader("Hub Jalur Pintasan Khusus Website & Karya Dosen")
    st.caption("Akses terpusat menuju aplikasi hasil penelitian, portal jurnal, repositori kode sumber terbuka, dan buku digital.")

    if st.session_state.user_role == "ADMIN_DOSEN":
        with st.expander("➕ Tambah Jalur Pintasan Website / Karya Baru", expanded=False):
            with st.form("form_tab_sc_baru", clear_on_submit=True):
                c_sc1, c_sc2, c_sc3 = st.columns([1, 1.5, 1])
                sc_grp = c_sc1.selectbox("Kelompok Pintasan", ["Website", "Karya"])
                sc_ttl = c_sc2.text_input("Nama Website / Karya *", placeholder="Contoh: Portal Jurnal SINTA Kampus")
                sc_cat = c_sc3.text_input("Kategori Label", value="Aplikasi Riset")
                sc_url = st.text_input("URL Lengkap *", placeholder="https://...")
                sc_dsc = st.text_input("Deskripsi Singkat", placeholder="Jelaskan kegunaan website atau karya ini...")
                sc_pin = st.checkbox("Sematkan di Sidebar Teratas", value=True)
                if st.form_submit_button("Simpan Jalur Pintasan", type="primary"):
                    if sc_ttl.strip() and sc_url.strip():
                        clean_url = sc_url.strip() if sc_url.strip().startswith(("http://", "https://")) else f"https://{sc_url.strip()}"
                        db["jalur_pintasan"].insert(0, {
                            "id": int(datetime.now().timestamp() * 1000),
                            "group": sc_grp,
                            "title": sc_ttl.strip(),
                            "category": sc_cat.strip(),
                            "url": clean_url,
                            "desc": sc_dsc.strip(),
                            "pinned": sc_pin
                        })
                        catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "TAMBAH_PINTASAN", "BERHASIL", f"Menambahkan pintasan: {sc_ttl.strip()}")
                        st.success("Jalur pintasan berhasil ditambahkan!")
                        st.rerun()
                    else:
                        st.error("Nama pintasan dan URL wajib diisi.")

    f_col1, f_col2 = st.columns([2, 1])
    with f_col1:
        jenis_filter = st.radio(
            "Saring Jenis Pintasan:",
            ["Semua Pintasan", "Website & Aplikasi Dosen", "Tautan Karya & Riset Khusus", "Tersemat"],
            horizontal=True
        )
    with f_col2:
        cari_sc = st.text_input("Cari nama pintasan...", placeholder="Misal: Jurnal, Lab AI, GitHub...")

    sc_list = db.get("jalur_pintasan", [])
    if jenis_filter == "Website & Aplikasi Dosen":
        sc_list = [s for s in sc_list if s.get("group") == "Website"]
    elif jenis_filter == "Tautan Karya & Riset Khusus":
        sc_list = [s for s in sc_list if s.get("group") == "Karya"]
    elif jenis_filter == "Tersemat":
        sc_list = [s for s in sc_list if s.get("pinned")]

    if cari_sc:
        sc_list = [
            s for s in sc_list
            if cari_sc.lower() in s.get("title", "").lower() or cari_sc.lower() in s.get("desc", "").lower()
        ]

    selected_sc_ids = set()
    if st.session_state.user_role == "ADMIN_DOSEN" and sc_list:
        selected_sc_ids, aksi_sc = render_toolbar_seleksi("sc_mgr", sc_list, "pintasan")
        if aksi_sc == "BULK_DELETE" and selected_sc_ids:
            db["jalur_pintasan"] = [s for s in db["jalur_pintasan"] if str(s.get("id")) not in selected_sc_ids]
            st.session_state["sc_mgr_selected_ids"] = set()
            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_MASSAL_PINTASAN", "BERHASIL", f"Menghapus {len(selected_sc_ids)} jalur pintasan.")
            st.rerun()

    if not sc_list:
        st.info("Tidak ditemukan jalur pintasan yang sesuai dengan kriteria filter.")
    else:
        cols = st.columns(2)
        for idx, item in enumerate(sc_list):
            item_id_str = str(item.get("id"))
            with cols[idx % 2]:
                is_web = item.get("group") == "Website"
                badge_html = '<span class="badge-web">Website Dosen</span>' if is_web else '<span class="badge-karya">Karya Khusus</span>'
                pin_mark = " 📌" if item.get("pinned") else ""
                st.markdown(f"""
                <div class="elegant-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.55rem;">
                        <div>{badge_html} <span class="badge-cat">{item.get('category', '')}</span></div>
                        <span style="font-size:0.75rem; color:#64748B;">{pin_mark}</span>
                    </div>
                    <h4 style="margin:0 0 0.35rem 0; color:#0F172A;">{item.get('title', '')}</h4>
                    <p style="font-size:0.85rem; color:#475569; line-height:1.55; margin-bottom:0.7rem;">{item.get('desc', '')}</p>
                    <code style="font-size:0.75rem; color:#0F294A;">{item.get('url', '')}</code>
                </div>
                """, unsafe_allow_html=True)

                if st.session_state.user_role == "ADMIN_DOSEN":
                    ac1, ac2, ac3, ac4 = st.columns([0.6, 2.2, 1.1, 1.1])
                    with ac1:
                        chk = st.checkbox("Pilih", value=(item_id_str in selected_sc_ids), key=f"sc_mgr_cb_{item_id_str}", label_visibility="collapsed")
                        if chk != (item_id_str in selected_sc_ids):
                            if chk:
                                st.session_state["sc_mgr_selected_ids"].add(item_id_str)
                            else:
                                st.session_state["sc_mgr_selected_ids"].discard(item_id_str)
                            st.rerun()
                    with ac2:
                        st.link_button("Buka Tautan ↗", item.get("url", "#"), use_container_width=True)
                    with ac3:
                        if st.button("✏️ Edit", key=f"edit_btn_sc_{item_id_str}", use_container_width=True):
                            st.session_state["editing_sc_id"] = item.get("id")
                    with ac4:
                        if st.button("🗑️ Hapus", key=f"del_btn_sc_{item_id_str}", use_container_width=True):
                            db["jalur_pintasan"] = [s for s in db["jalur_pintasan"] if s.get("id") != item.get("id")]
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_PINTASAN", "BERHASIL", f"Menghapus pintasan: {item.get('title')}")
                            st.rerun()

                    if st.session_state.get("editing_sc_id") == item.get("id"):
                        with st.form(f"form_edit_sc_{item_id_str}"):
                            st.markdown("**Edit Jalur Pintasan**")
                            e_grp = st.selectbox("Kelompok", ["Website", "Karya"], index=0 if item.get("group") == "Website" else 1)
                            e_ttl = st.text_input("Nama Pintasan", value=item.get("title", ""))
                            e_cat = st.text_input("Kategori", value=item.get("category", ""))
                            e_url = st.text_input("URL", value=item.get("url", ""))
                            e_dsc = st.text_area("Deskripsi", value=item.get("desc", ""))
                            e_pin = st.checkbox("Sematkan di Sidebar", value=bool(item.get("pinned")))
                            fc1, fc2 = st.columns(2)
                            if fc1.form_submit_button("💾 Simpan Perubahan", type="primary", use_container_width=True):
                                item["group"] = e_grp
                                item["title"] = e_ttl.strip()
                                item["category"] = e_cat.strip()
                                item["url"] = e_url.strip()
                                item["desc"] = e_dsc.strip()
                                item["pinned"] = e_pin
                                st.session_state["editing_sc_id"] = None
                                catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "EDIT_PINTASAN", "BERHASIL", f"Mengedit pintasan: {e_ttl.strip()}")
                                st.rerun()
                            if fc2.form_submit_button("Batal", use_container_width=True):
                                st.session_state["editing_sc_id"] = None
                                st.rerun()
                else:
                    st.link_button(f"Kunjungi {item.get('title')} ↗", item.get("url", "#"), use_container_width=True)


# === TAB 2: REPOSITORI KARYA & PUBLIKASI ===
with tab_karya:
    st.subheader("Repositori Karya Ilmiah & Kekayaan Intelektual")

    if st.session_state.user_role == "ADMIN_DOSEN":
        with st.expander("➕ Input Publikasi Karya Dosen / HKI / Buku Baru", expanded=False):
            with st.form("form_tab_karya_baru", clear_on_submit=True):
                ck1, ck2, ck3 = st.columns([2, 1, 0.8])
                w_ttl = ck1.text_input("Judul Karya / Artikel Ilmiah *")
                w_cat = ck2.selectbox("Kategori", ["Jurnal Ilmiah", "Buku & Modul", "HKI", "Prosiding", "Jurnal Mahasiswa"])
                w_yr = ck3.number_input("Tahun", min_value=2000, max_value=2035, value=datetime.now().year)
                ck4, ck5 = st.columns(2)
                w_pub = ck4.text_input("Nama Jurnal / Penerbit / No. Sertifikat HKI *")
                w_doi = ck5.text_input("DOI / ISBN / Nomor Pencatatan")
                w_pdf = st.text_input("Tautan Dokumen / PDF (https://...)")
                w_abs = st.text_area("Abstrak / Ringkasan Karya")
                if st.form_submit_button("Publikasikan Karya Sekarang", type="primary"):
                    if w_ttl.strip() and w_pub.strip():
                        db["repositori_karya"].insert(0, {
                            "id": int(datetime.now().timestamp() * 1000),
                            "title": w_ttl.strip(),
                            "category": w_cat,
                            "year": int(w_yr),
                            "publisher": w_pub.strip(),
                            "authors": meta.get("peneliti_utama"),
                            "studentAuthor": "",
                            "studentNim": "",
                            "doi": w_doi.strip(),
                            "url_pdf": w_pdf.strip(),
                            "abstract": w_abs.strip(),
                            "status_moderasi": "TERBIT"
                        })
                        catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "TAMBAH_KARYA", "BERHASIL", f"Mempublikasikan [{w_cat}]: {w_ttl.strip()[:45]}")
                        st.success("Karya baru berhasil dipublikasikan!")
                        st.rerun()
                    else:
                        st.error("Judul karya dan nama penerbit wajib diisi.")

    c_search, c_cat, c_exp = st.columns([2.2, 1.2, 1])
    with c_search:
        q_karya = st.text_input("Pencarian Karya:", placeholder="Cari judul artikel, penulis, penerbit, tahun, atau DOI...")
    with c_cat:
        kat_karya = st.selectbox("Kategori Publikasi:", ["Semua", "Jurnal Ilmiah", "Buku & Modul", "Jurnal Mahasiswa", "HKI", "Prosiding"])
    with c_exp:
        st.write("")
        st.write("")
        df_export = pd.DataFrame(karya_publik)
        if not df_export.empty:
            st.download_button(
                "📥 Unduh Katalog (CSV)",
                data=df_export.to_csv(index=False).encode("utf-8"),
                file_name="katalog_karya_idihermansyah.csv",
                mime="text/csv",
                use_container_width=True
            )

    filtered_karya = [
        w for w in karya_publik
        if (kat_karya == "Semua" or w.get("category") == kat_karya)
        and (
            q_karya.lower() in w.get("title", "").lower()
            or q_karya.lower() in w.get("authors", "").lower()
            or q_karya.lower() in w.get("publisher", "").lower()
            or q_karya.lower() in str(w.get("year", ""))
        )
    ]

    selected_karya_ids = set()
    if st.session_state.user_role == "ADMIN_DOSEN" and filtered_karya:
        selected_karya_ids, aksi_karya = render_toolbar_seleksi("karya_mgr", filtered_karya, "publikasi")
        if aksi_karya == "BULK_DELETE" and selected_karya_ids:
            db["repositori_karya"] = [w for w in db["repositori_karya"] if str(w.get("id")) not in selected_karya_ids]
            st.session_state["karya_mgr_selected_ids"] = set()
            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_MASSAL_KARYA", "BERHASIL", f"Menghapus {len(selected_karya_ids)} publikasi karya.")
            st.rerun()

    if not filtered_karya:
        st.warning("Belum ada publikasi karya terbit yang cocok dengan kata kunci pencarian Anda.")
    else:
        for w in filtered_karya:
            w_id_str = str(w.get("id"))
            cat_badge = "badge-mhs" if w.get("category") == "Jurnal Mahasiswa" else "badge-web"
            st.markdown(f"""
            <div class="elegant-card">
                <div style="margin-bottom:0.45rem;">
                    <span class="{cat_badge}">{w.get('category')}</span>
                    <span class="badge-cat">{w.get('year')}</span>
                    <span style="font-family:'JetBrains Mono',monospace; font-size:0.74rem; color:#64748B; margin-left:6px;">
                        {w.get('doi', '')}
                    </span>
                </div>
                <h4 style="margin:0.2rem 0 0.3rem 0; color:#0F172A; font-size:1.08rem;">{w.get('title')}</h4>
                <div style="font-size:0.83rem; font-weight:600; color:#334155;">{w.get('authors')}</div>
                <div style="font-size:0.82rem; font-weight:600; color:#0F294A; margin-bottom:0.5rem;">{w.get('publisher')}</div>
                <p style="font-size:0.85rem; color:#475569; line-height:1.6; margin-bottom:0;">{w.get('abstract', '')}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.session_state.user_role == "ADMIN_DOSEN":
                col_chk, col_a, col_b, col_ed, col_dl = st.columns([0.4, 2.3, 1.1, 0.8, 0.8])
                with col_chk:
                    chk_w = st.checkbox("Pilih", value=(w_id_str in selected_karya_ids), key=f"karya_mgr_cb_{w_id_str}", label_visibility="collapsed")
                    if chk_w != (w_id_str in selected_karya_ids):
                        if chk_w:
                            st.session_state["karya_mgr_selected_ids"].add(w_id_str)
                        else:
                            st.session_state["karya_mgr_selected_ids"].discard(w_id_str)
                        st.rerun()
                with col_a:
                    with st.expander("📋 Salin Sitasi Format APA (7th Edition)"):
                        apa_text = f"{w.get('authors')} ({w.get('year')}). {w.get('title')}. {w.get('publisher')}. {w.get('doi', '')}".strip()
                        st.code(apa_text, language="text")
                with col_b:
                    if w.get("url_pdf"):
                        st.link_button("📄 Dokumen", w.get("url_pdf"), use_container_width=True)
                with col_ed:
                    if st.button("✏️ Edit", key=f"edit_btn_w_{w_id_str}", use_container_width=True):
                        st.session_state["editing_karya_id"] = w.get("id")
                with col_dl:
                    if st.button("🗑️ Hapus", key=f"del_btn_w_{w_id_str}", use_container_width=True):
                        db["repositori_karya"] = [x for x in db["repositori_karya"] if x.get("id") != w.get("id")]
                        catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_KARYA", "BERHASIL", f"Menghapus karya: {w.get('title')[:45]}")
                        st.rerun()

                if st.session_state.get("editing_karya_id") == w.get("id"):
                    with st.form(f"form_edit_karya_{w_id_str}"):
                        st.markdown("**Edit Publikasi Karya**")
                        ew_ttl = st.text_input("Judul Karya", value=w.get("title", ""))
                        ew_c1, ew_c2 = st.columns(2)
                        kat_opts = ["Jurnal Ilmiah", "Buku & Modul", "Jurnal Mahasiswa", "HKI", "Prosiding"]
                        ew_cat = ew_c1.selectbox("Kategori", kat_opts, index=kat_opts.index(w.get("category")) if w.get("category") in kat_opts else 0)
                        ew_yr = ew_c2.number_input("Tahun", min_value=2000, max_value=2035, value=int(w.get("year", 2025)))
                        ew_auth = st.text_input("Penulis", value=w.get("authors", ""))
                        ew_pub = st.text_input("Penerbit / Jurnal", value=w.get("publisher", ""))
                        ew_doi = st.text_input("DOI / ISBN", value=w.get("doi", ""))
                        ew_pdf = st.text_input("URL Dokumen", value=w.get("url_pdf", ""))
                        ew_abs = st.text_area("Abstrak", value=w.get("abstract", ""))
                        b_sv, b_cn = st.columns(2)
                        if b_sv.form_submit_button("💾 Simpan Perubahan", type="primary", use_container_width=True):
                            w["title"] = ew_ttl.strip()
                            w["category"] = ew_cat
                            w["year"] = int(ew_yr)
                            w["authors"] = ew_auth.strip()
                            w["publisher"] = ew_pub.strip()
                            w["doi"] = ew_doi.strip()
                            w["url_pdf"] = ew_pdf.strip()
                            w["abstract"] = ew_abs.strip()
                            st.session_state["editing_karya_id"] = None
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "EDIT_KARYA", "BERHASIL", f"Mengedit karya: {ew_ttl.strip()[:45]}")
                            st.rerun()
                        if b_cn.form_submit_button("Batal", use_container_width=True):
                            st.session_state["editing_karya_id"] = None
                            st.rerun()
            else:
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    with st.expander("📋 Salin Sitasi Format APA (7th Edition)"):
                        apa_text = f"{w.get('authors')} ({w.get('year')}). {w.get('title')}. {w.get('publisher')}. {w.get('doi', '')}".strip()
                        st.code(apa_text, language="text")
                with col_b:
                    if w.get("url_pdf"):
                        st.link_button("📄 Tautan Dokumen", w.get("url_pdf"), use_container_width=True)


# === TAB 3: PUBLIKASI JURNAL MAHASISWA ===
with tab_mhs:
    st.subheader("Etalase Publikasi & Hasil Karya Mahasiswa Bimbingan")
    st.caption("Dokumentasi luaran artikel ilmiah dan prototipe hasil kolaborasi penelitian skripsi/tugas akhir yang telah divalidasi dosen pembimbing.")

    if st.session_state.user_role in ["ADMIN_DOSEN", "MAHASISWA"]:
        with st.expander("➕ Input Publikasi Jurnal Mahasiswa Baru", expanded=False):
            with st.form("form_tab_jurnal_mhs_baru", clear_on_submit=True):
                jm_ttl = st.text_input("Judul Artikel Jurnal / Skripsi / Riset Mahasiswa *")
                jm_c1, jm_c2, jm_c3 = st.columns([1.5, 1, 0.8])
                default_mhs_nama = f"{st.session_state.active_user_name} (NIM. {st.session_state.active_user_id})" if st.session_state.user_role == "MAHASISWA" else ""
                jm_mhs = jm_c1.text_input("Nama Mahasiswa & NIM *", value=default_mhs_nama, placeholder="Contoh: Ahmad Fauzi (NIM. 220401105)")
                jm_jurnal = jm_c2.text_input("Nama Jurnal / Forum Terbit *")
                jm_yr = jm_c3.number_input("Tahun", min_value=2020, max_value=2035, value=datetime.now().year)
                jm_doi = st.text_input("DOI / ISSN / Tautan Jurnal")
                jm_abs = st.text_area("Abstrak / Ringkasan Artikel *")
                if st.form_submit_button("Simpan Publikasi Mahasiswa", type="primary"):
                    if jm_ttl.strip() and jm_mhs.strip() and jm_jurnal.strip():
                        status_awal = "TERBIT" if st.session_state.user_role == "ADMIN_DOSEN" else "MENUNGGU_ACC_DOSEN"
                        db["repositori_karya"].insert(0, {
                            "id": int(datetime.now().timestamp() * 1000),
                            "title": jm_ttl.strip(),
                            "category": "Jurnal Mahasiswa",
                            "year": int(jm_yr),
                            "publisher": jm_jurnal.strip(),
                            "authors": f"{jm_mhs.strip()}, {meta.get('peneliti_utama')}",
                            "studentAuthor": jm_mhs.strip(),
                            "studentNim": st.session_state.active_user_id if st.session_state.user_role == "MAHASISWA" else "",
                            "doi": jm_doi.strip(),
                            "url_pdf": jm_doi.strip() if jm_doi.strip().startswith("http") else "",
                            "abstract": jm_abs.strip(),
                            "status_moderasi": status_awal
                        })
                        catat_log_aktivitas(db, st.session_state.active_user_id, st.session_state.user_role, "INPUT_JURNAL_MHS", status_awal, f"Input jurnal mhs: {jm_ttl.strip()[:45]}")
                        st.success("Berhasil disimpan!" if status_awal == "TERBIT" else "Berhasil diajukan, menunggu ACC Dosen!")
                        st.rerun()
                    else:
                        st.error("Judul, nama mahasiswa, dan nama jurnal wajib diisi.")

    mhs_works_all = [w for w in karya_publik if w.get("category") == "Jurnal Mahasiswa"]
    tahun_opts = ["Semua Tahun"] + sorted(list({str(w.get("year")) for w in mhs_works_all}), reverse=True)
    mf1, mf2 = st.columns([2.2, 1])
    cari_jm = mf1.text_input("Cari Jurnal Mahasiswa:", placeholder="Cari judul artikel, nama mahasiswa, NIM, atau nama jurnal...")
    filter_thn_jm = mf2.selectbox("Filter Tahun Terbit:", tahun_opts)

    mhs_works = [
        w for w in mhs_works_all
        if (filter_thn_jm == "Semua Tahun" or str(w.get("year")) == filter_thn_jm)
        and (
            cari_jm.lower() in w.get("title", "").lower()
            or cari_jm.lower() in w.get("studentAuthor", "").lower()
            or cari_jm.lower() in w.get("authors", "").lower()
            or cari_jm.lower() in w.get("publisher", "").lower()
        )
    ]

    selected_jm_ids = set()
    if st.session_state.user_role == "ADMIN_DOSEN" and mhs_works:
        selected_jm_ids, aksi_jm = render_toolbar_seleksi("jm_mgr", mhs_works, "jurnal mahasiswa")
        if aksi_jm == "BULK_DELETE" and selected_jm_ids:
            db["repositori_karya"] = [w for w in db["repositori_karya"] if str(w.get("id")) not in selected_jm_ids]
            st.session_state["jm_mgr_selected_ids"] = set()
            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_MASSAL_JM", "BERHASIL", f"Menghapus {len(selected_jm_ids)} jurnal mahasiswa.")
            st.rerun()

    if not mhs_works:
        st.info("Belum ada data publikasi jurnal mahasiswa yang sesuai dengan filter.")
    else:
        for m in mhs_works:
            m_id_str = str(m.get("id"))
            st.markdown(f"""
            <div class="elegant-card" style="border-left: 4px solid #3730A3;">
                <div style="margin-bottom:0.4rem;">
                    <span class="badge-mhs">Kolaborasi Bimbingan • Tervalidasi Dosen</span>
                    <span class="badge-cat">Tahun {m.get('year')}</span>
                </div>
                <h4 style="margin:0.2rem 0 0.4rem 0; color:#0F172A;">{m.get('title')}</h4>
                <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:10px; padding:0.65rem 0.9rem; margin-bottom:0.55rem; font-size:0.83rem;">
                    <div><strong>Mahasiswa Penulis Utama:</strong> {m.get('studentAuthor') or m.get('authors')}</div>
                    <div><strong>Dosen Pembimbing:</strong> {meta.get('peneliti_utama')}</div>
                    <div><strong>Jurnal / Forum Terbit:</strong> <span style="color:#0F294A; font-weight:600;">{m.get('publisher')}</span></div>
                </div>
                <p style="font-size:0.84rem; color:#475569; margin-bottom:0;">{m.get('abstract', '')}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.session_state.user_role == "ADMIN_DOSEN":
                jc1, jc2, jc3, jc4 = st.columns([0.4, 3, 0.8, 0.8])
                with jc1:
                    chk_jm = st.checkbox("Pilih", value=(m_id_str in selected_jm_ids), key=f"jm_mgr_cb_{m_id_str}", label_visibility="collapsed")
                    if chk_jm != (m_id_str in selected_jm_ids):
                        if chk_jm:
                            st.session_state["jm_mgr_selected_ids"].add(m_id_str)
                        else:
                            st.session_state["jm_mgr_selected_ids"].discard(m_id_str)
                        st.rerun()
                with jc2:
                    with st.expander("📋 Sitasi APA Jurnal Mahasiswa"):
                        st.code(f"{m.get('authors')} ({m.get('year')}). {m.get('title')}. {m.get('publisher')}. {m.get('doi', '')}", language="text")
                with jc3:
                    if st.button("✏️ Edit", key=f"edit_jm_{m_id_str}", use_container_width=True):
                        st.session_state["editing_jm_id"] = m.get("id")
                with jc4:
                    if st.button("🗑️ Hapus", key=f"del_jm_{m_id_str}", use_container_width=True):
                        db["repositori_karya"] = [x for x in db["repositori_karya"] if x.get("id") != m.get("id")]
                        catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_JM", "BERHASIL", f"Menghapus jurnal mahasiswa: {m.get('title')[:45]}")
                        st.rerun()

                if st.session_state.get("editing_jm_id") == m.get("id"):
                    with st.form(f"form_edit_jm_{m_id_str}"):
                        st.markdown("**Edit Publikasi Jurnal Mahasiswa**")
                        ej_ttl = st.text_input("Judul Artikel", value=m.get("title", ""))
                        ej_mhs = st.text_input("Mahasiswa Penulis Utama", value=m.get("studentAuthor", ""))
                        ej_pub = st.text_input("Nama Jurnal", value=m.get("publisher", ""))
                        ej_yr = st.number_input("Tahun", min_value=2020, max_value=2035, value=int(m.get("year", 2025)))
                        ej_abs = st.text_area("Abstrak", value=m.get("abstract", ""))
                        jb1, jb2 = st.columns(2)
                        if jb1.form_submit_button("💾 Simpan Perubahan", type="primary", use_container_width=True):
                            m["title"] = ej_ttl.strip()
                            m["studentAuthor"] = ej_mhs.strip()
                            m["authors"] = f"{ej_mhs.strip()}, {meta.get('peneliti_utama')}"
                            m["publisher"] = ej_pub.strip()
                            m["year"] = int(ej_yr)
                            m["abstract"] = ej_abs.strip()
                            st.session_state["editing_jm_id"] = None
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "EDIT_JM", "BERHASIL", f"Mengedit jurnal mahasiswa: {ej_ttl.strip()[:45]}")
                            st.rerun()
                        if jb2.form_submit_button("Batal", use_container_width=True):
                            st.session_state["editing_jm_id"] = None
                            st.rerun()
            else:
                col_jm1, col_jm2 = st.columns([3, 1])
                with col_jm1:
                    with st.expander("📋 Sitasi APA Jurnal Mahasiswa"):
                        st.code(f"{m.get('authors')} ({m.get('year')}). {m.get('title')}. {m.get('publisher')}. {m.get('doi', '')}", language="text")
                with col_jm2:
                    if m.get("url_pdf"):
                        st.link_button("📄 Baca Artikel", m.get("url_pdf"), use_container_width=True)


# === TAB 4: PENGAJARAN & MATERI KULIAH ===
with tab_ajar:
    st.subheader("Pengajaran, RPS & Bahan Ajar Perkuliahan")
    st.caption("Akses terbuka Rencana Pembelajaran Semester (RPS) dan silabus mata kuliah yang diampu.")

    if st.session_state.user_role == "ADMIN_DOSEN":
        with st.expander("➕ Input Mata Kuliah & Materi RPS Baru", expanded=False):
            with st.form("form_tab_mk_baru", clear_on_submit=True):
                mc1, mc2, mc3, mc4 = st.columns([0.9, 1.8, 1.1, 0.7])
                mk_kode = mc1.text_input("Kode MK *", placeholder="IF501")
                mk_nama = mc2.text_input("Nama Mata Kuliah *", placeholder="Pemrograman Web Lanjut")
                mk_sem = mc3.text_input("Semester", value="Ganjil 2025/2026")
                mk_sks = mc4.number_input("SKS", min_value=1, max_value=6, value=3)
                mk_url = st.text_input("Tautan RPS / Modul Kuliah (https://...)")
                mk_desc = st.text_area("Deskripsi Silabus & Capaian Pembelajaran *")
                if st.form_submit_button("Simpan Mata Kuliah", type="primary"):
                    if mk_kode.strip() and mk_nama.strip():
                        db["pengajaran_materi"].insert(0, {
                            "id": int(datetime.now().timestamp() * 1000),
                            "kode_mk": mk_kode.strip().upper(),
                            "nama_mk": mk_nama.strip(),
                            "semester": mk_sem.strip(),
                            "sks": int(mk_sks),
                            "url_rps": mk_url.strip(),
                            "deskripsi": mk_desc.strip()
                        })
                        catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "TAMBAH_MK", "BERHASIL", f"Menambahkan MK: {mk_kode.strip()} - {mk_nama.strip()}")
                        st.success("Mata kuliah baru berhasil ditambahkan!")
                        st.rerun()
                    else:
                        st.error("Kode MK dan Nama Mata Kuliah wajib diisi.")

    mk_all = db.get("pengajaran_materi", [])
    sem_opts = ["Semua Semester"] + sorted(list({m.get("semester", "") for m in mk_all if m.get("semester")}))
    mk_f1, mk_f2 = st.columns([2.2, 1])
    cari_mk = mk_f1.text_input("Cari Mata Kuliah / Materi:", placeholder="Cari kode MK, nama mata kuliah, atau topik silabus...")
    filter_sem = mk_f2.selectbox("Filter Semester:", sem_opts)

    mk_list = [
        m for m in mk_all
        if (filter_sem == "Semua Semester" or m.get("semester") == filter_sem)
        and (
            cari_mk.lower() in m.get("kode_mk", "").lower()
            or cari_mk.lower() in m.get("nama_mk", "").lower()
            or cari_mk.lower() in m.get("deskripsi", "").lower()
        )
    ]

    selected_mk_ids = set()
    if st.session_state.user_role == "ADMIN_DOSEN" and mk_list:
        selected_mk_ids, aksi_mk = render_toolbar_seleksi("mk_mgr", mk_list, "mata kuliah")
        if aksi_mk == "BULK_DELETE" and selected_mk_ids:
            db["pengajaran_materi"] = [m for m in db["pengajaran_materi"] if str(m.get("id")) not in selected_mk_ids]
            st.session_state["mk_mgr_selected_ids"] = set()
            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_MASSAL_MK", "BERHASIL", f"Menghapus {len(selected_mk_ids)} mata kuliah.")
            st.rerun()

    if not mk_list:
        st.info("Tidak ada mata kuliah yang sesuai dengan filter.")
    else:
        cols_mk = st.columns(2)
        for idx, mk in enumerate(mk_list):
            mk_id_str = str(mk.get("id", idx))
            with cols_mk[idx % 2]:
                st.markdown(f"""
                <div class="elegant-card">
                    <span class="badge-web">{mk.get('kode_mk')}</span>
                    <span class="badge-cat">{mk.get('sks')} SKS</span>
                    <span class="badge-cat">{mk.get('semester')}</span>
                    <h4 style="margin:0.6rem 0 0.25rem 0; color:#0F172A;">{mk.get('nama_mk')}</h4>
                    <p style="font-size:0.83rem; color:#475569; line-height:1.5; margin-bottom:0;">{mk.get('deskripsi')}</p>
                </div>
                """, unsafe_allow_html=True)

                if st.session_state.user_role == "ADMIN_DOSEN":
                    mc_a, mc_b, mc_c, mc_d = st.columns([0.5, 2, 1, 1])
                    with mc_a:
                        chk_mk = st.checkbox("Pilih", value=(mk_id_str in selected_mk_ids), key=f"mk_mgr_cb_{mk_id_str}", label_visibility="collapsed")
                        if chk_mk != (mk_id_str in selected_mk_ids):
                            if chk_mk:
                                st.session_state["mk_mgr_selected_ids"].add(mk_id_str)
                            else:
                                st.session_state["mk_mgr_selected_ids"].discard(mk_id_str)
                            st.rerun()
                    with mc_b:
                        if mk.get("url_rps"):
                            st.link_button("📄 Unduh RPS", mk.get("url_rps"), use_container_width=True)
                    with mc_c:
                        if st.button("✏️ Edit", key=f"edit_mk_{mk_id_str}", use_container_width=True):
                            st.session_state["editing_mk_id"] = mk.get("id")
                    with mc_d:
                        if st.button("🗑️ Hapus", key=f"del_mk_{mk_id_str}", use_container_width=True):
                            db["pengajaran_materi"] = [x for x in db["pengajaran_materi"] if x.get("id") != mk.get("id")]
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_MK", "BERHASIL", f"Menghapus MK: {mk.get('kode_mk')}")
                            st.rerun()

                    if st.session_state.get("editing_mk_id") == mk.get("id"):
                        with st.form(f"form_edit_mk_{mk_id_str}"):
                            st.markdown("**Edit Mata Kuliah & RPS**")
                            em_kd = st.text_input("Kode MK", value=mk.get("kode_mk", ""))
                            em_nm = st.text_input("Nama Mata Kuliah", value=mk.get("nama_mk", ""))
                            em_sm = st.text_input("Semester", value=mk.get("semester", ""))
                            em_sk = st.number_input("SKS", min_value=1, max_value=6, value=int(mk.get("sks", 3)))
                            em_ur = st.text_input("Tautan RPS", value=mk.get("url_rps", ""))
                            em_ds = st.text_area("Deskripsi Silabus", value=mk.get("deskripsi", ""))
                            mb1, mb2 = st.columns(2)
                            if mb1.form_submit_button("💾 Simpan Perubahan", type="primary", use_container_width=True):
                                mk["kode_mk"] = em_kd.strip().upper()
                                mk["nama_mk"] = em_nm.strip()
                                mk["semester"] = em_sm.strip()
                                mk["sks"] = int(em_sk)
                                mk["url_rps"] = em_ur.strip()
                                mk["deskripsi"] = em_ds.strip()
                                st.session_state["editing_mk_id"] = None
                                catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "EDIT_MK", "BERHASIL", f"Mengedit MK: {em_kd.strip()}")
                                st.rerun()
                            if mb2.form_submit_button("Batal", use_container_width=True):
                                st.session_state["editing_mk_id"] = None
                                st.rerun()
                elif mk.get("url_rps"):
                    st.link_button("📄 Unduh RPS & Materi Kuliah ↗", mk.get("url_rps"), use_container_width=True)


# === TAB 5: REFERENSI (JURNAL) ===
with tab_ref:
    st.subheader("Direktori Referensi Jurnal Ilmiah & Rujukan Publikasi")
    st.caption("Kumpulan jurnal ilmiah nasional terakreditasi (SINTA) dan internasional bereputasi (Scopus/IEEE) sebagai rujukan riset dosen & mahasiswa.")

    if st.session_state.user_role in ["ADMIN_DOSEN", "MAHASISWA"]:
        with st.expander("➕ Input Referensi (Jurnal) Baru", expanded=False):
            with st.form("form_tab_ref_jurnal_baru", clear_on_submit=True):
                rf1, rf2, rf3 = st.columns([2, 1, 0.8])
                rf_judul = rf1.text_input("Nama Lengkap Jurnal Ilmiah *", placeholder="Contoh: Jurnal Ilmu Komputer dan Informasi (JIKI)")
                rf_indeks = rf2.selectbox("Indeksasi / Akreditasi", ["SINTA 1", "SINTA 2", "SINTA 3", "SINTA 4", "Scopus Q1", "Scopus Q2", "Scopus Q3/Q4", "DOAJ / Garuda"])
                rf_tahun = rf3.number_input("Tahun Rujukan", min_value=2015, max_value=2035, value=datetime.now().year)
                rf4, rf5, rf6 = st.columns([1, 1.4, 1])
                rf_singkat = rf4.text_input("Singkatan / Akromim", placeholder="JIKI - UI")
                rf_penerbit = rf5.text_input("Penerbit / Institusi Pengelola *", placeholder="Universitas Indonesia")
                rf_issn = rf6.text_input("ISSN / E-ISSN", placeholder="2088-7051")
                rf_url = st.text_input("Tautan OJS / Laman Resmi Jurnal (https://...) *")
                rf_bidang = st.text_input("Bidang Fokus / Scope Jurnal", placeholder="Artificial Intelligence, Software Engineering, Sistem Informasi")
                rf_catatan = st.text_area("Catatan Rekomendasi / Panduan Submit")
                if st.form_submit_button("Simpan Referensi Jurnal", type="primary"):
                    if rf_judul.strip() and rf_penerbit.strip():
                        clean_ref_url = rf_url.strip() if not rf_url.strip() or rf_url.strip().startswith(("http://", "https://")) else f"https://{rf_url.strip()}"
                        db["referensi_jurnal"].insert(0, {
                            "id": int(datetime.now().timestamp() * 1000),
                            "judul_jurnal": rf_judul.strip(),
                            "singkatan": rf_singkat.strip() or rf_judul.strip()[:18],
                            "indeksasi": rf_indeks,
                            "penerbit": rf_penerbit.strip(),
                            "issn": rf_issn.strip(),
                            "tahun": int(rf_tahun),
                            "url_jurnal": clean_ref_url,
                            "bidang_fokus": rf_bidang.strip(),
                            "catatan": rf_catatan.strip()
                        })
                        catat_log_aktivitas(db, st.session_state.active_user_id, st.session_state.user_role, "TAMBAH_REFERENSI_JURNAL", "BERHASIL", f"Menambahkan referensi jurnal: {rf_judul.strip()[:45]}")
                        st.success("Referensi jurnal berhasil ditambahkan dan tersimpan!")
                        st.rerun()
                    else:
                        st.error("Nama jurnal dan penerbit wajib diisi.")

    ref_all = db.get("referensi_jurnal", [])
    indeks_opts = ["Semua Indeksasi"] + sorted(list({r.get("indeksasi", "") for r in ref_all if r.get("indeksasi")}))
    rf_f1, rf_f2, rf_f3 = st.columns([2, 1.1, 1])
    cari_ref = rf_f1.text_input("Cari Referensi Jurnal:", placeholder="Cari nama jurnal, penerbit, ISSN, atau bidang fokus...")
    filter_indeks = rf_f2.selectbox("Filter Indeksasi:", indeks_opts)
    with rf_f3:
        st.write("")
        st.write("")
        df_ref_exp = pd.DataFrame(ref_all)
        if not df_ref_exp.empty:
            st.download_button(
                "📥 Unduh Daftar (CSV)",
                data=df_ref_exp.to_csv(index=False).encode("utf-8"),
                file_name="referensi_jurnal_idihermansyah.csv",
                mime="text/csv",
                use_container_width=True
            )

    ref_list = [
        r for r in ref_all
        if (filter_indeks == "Semua Indeksasi" or r.get("indeksasi") == filter_indeks)
        and (
            cari_ref.lower() in r.get("judul_jurnal", "").lower()
            or cari_ref.lower() in r.get("singkatan", "").lower()
            or cari_ref.lower() in r.get("penerbit", "").lower()
            or cari_ref.lower() in r.get("issn", "").lower()
            or cari_ref.lower() in r.get("bidang_fokus", "").lower()
        )
    ]

    selected_ref_ids = set()
    if st.session_state.user_role == "ADMIN_DOSEN" and ref_list:
        selected_ref_ids, aksi_ref = render_toolbar_seleksi("ref_mgr", ref_list, "referensi jurnal")
        if aksi_ref == "BULK_DELETE" and selected_ref_ids:
            db["referensi_jurnal"] = [r for r in db["referensi_jurnal"] if str(r.get("id")) not in selected_ref_ids]
            st.session_state["ref_mgr_selected_ids"] = set()
            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_MASSAL_REF", "BERHASIL", f"Menghapus {len(selected_ref_ids)} referensi jurnal.")
            st.rerun()

    if not ref_list:
        st.info("Tidak ditemukan referensi jurnal yang sesuai dengan kriteria pencarian atau filter.")
    else:
        for rf in ref_list:
            rf_id_str = str(rf.get("id"))
            st.markdown(f"""
            <div class="elegant-card" style="border-left: 4px solid #0F294A;">
                <div style="margin-bottom:0.45rem;">
                    <span class="badge-web">{rf.get('indeksasi', 'SINTA')}</span>
                    <span class="badge-cat">{rf.get('singkatan', '')}</span>
                    <span class="badge-cat">ISSN: {rf.get('issn', '-')}</span>
                    <span class="badge-cat">Tahun {rf.get('tahun', 2025)}</span>
                </div>
                <h4 style="margin:0.25rem 0 0.3rem 0; color:#0F172A; font-size:1.05rem;">{rf.get('judul_jurnal')}</h4>
                <div style="font-size:0.82rem; font-weight:600; color:#0F294A; margin-bottom:0.25rem;">Penerbit: {rf.get('penerbit')}</div>
                <div style="font-size:0.81rem; font-weight:600; color:#334155; margin-bottom:0.4rem;">Fokus & Scope: {rf.get('bidang_fokus', '-')}</div>
                <p style="font-size:0.83rem; color:#475569; line-height:1.55; margin-bottom:0;">{rf.get('catatan', '')}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.session_state.user_role == "ADMIN_DOSEN":
                rc1, rc2, rc3, rc4, rc5 = st.columns([0.4, 2.2, 1.1, 0.8, 0.8])
                with rc1:
                    chk_rf = st.checkbox("Pilih", value=(rf_id_str in selected_ref_ids), key=f"ref_mgr_cb_{rf_id_str}", label_visibility="collapsed")
                    if chk_rf != (rf_id_str in selected_ref_ids):
                        if chk_rf:
                            st.session_state["ref_mgr_selected_ids"].add(rf_id_str)
                        else:
                            st.session_state["ref_mgr_selected_ids"].discard(rf_id_str)
                        st.rerun()
                with rc2:
                    with st.expander("📋 Salin Rujukan Jurnal"):
                        st.code(f"{rf.get('judul_jurnal')} ({rf.get('indeksasi')}). Penerbit: {rf.get('penerbit')}. ISSN: {rf.get('issn')}. URL: {rf.get('url_jurnal')}", language="text")
                with rc3:
                    if rf.get("url_jurnal"):
                        st.link_button("🌐 Kunjungi OJS ↗", rf.get("url_jurnal"), use_container_width=True)
                with rc4:
                    if st.button("✏️ Edit", key=f"edit_ref_{rf_id_str}", use_container_width=True):
                        st.session_state["editing_ref_id"] = rf.get("id")
                with rc5:
                    if st.button("🗑️ Hapus", key=f"del_ref_{rf_id_str}", use_container_width=True):
                        db["referensi_jurnal"] = [x for x in db["referensi_jurnal"] if x.get("id") != rf.get("id")]
                        catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_REF", "BERHASIL", f"Menghapus referensi jurnal: {rf.get('judul_jurnal')[:45]}")
                        st.rerun()

                if st.session_state.get("editing_ref_id") == rf.get("id"):
                    with st.form(f"form_edit_ref_{rf_id_str}"):
                        st.markdown("**Edit Referensi (Jurnal)**")
                        er_jdl = st.text_input("Nama Lengkap Jurnal", value=rf.get("judul_jurnal", ""))
                        er_c1, er_c2, er_c3 = st.columns([1.2, 1, 0.8])
                        ind_list = ["SINTA 1", "SINTA 2", "SINTA 3", "SINTA 4", "Scopus Q1", "Scopus Q2", "Scopus Q3/Q4", "DOAJ / Garuda"]
                        er_ind = er_c1.selectbox("Indeksasi", ind_list, index=ind_list.index(rf.get("indeksasi")) if rf.get("indeksasi") in ind_list else 0)
                        er_sng = er_c2.text_input("Singkatan", value=rf.get("singkatan", ""))
                        er_thn = er_c3.number_input("Tahun", min_value=2015, max_value=2035, value=int(rf.get("tahun", 2025)))
                        er_pnb = st.text_input("Penerbit", value=rf.get("penerbit", ""))
                        er_isn = st.text_input("ISSN / E-ISSN", value=rf.get("issn", ""))
                        er_url = st.text_input("URL OJS / Jurnal", value=rf.get("url_jurnal", ""))
                        er_bdg = st.text_input("Bidang Fokus", value=rf.get("bidang_fokus", ""))
                        er_cat = st.text_area("Catatan Rekomendasi", value=rf.get("catatan", ""))
                        rb1, rb2 = st.columns(2)
                        if rb1.form_submit_button("💾 Simpan Perubahan", type="primary", use_container_width=True):
                            rf["judul_jurnal"] = er_jdl.strip()
                            rf["indeksasi"] = er_ind
                            rf["singkatan"] = er_sng.strip()
                            rf["tahun"] = int(er_thn)
                            rf["penerbit"] = er_pnb.strip()
                            rf["issn"] = er_isn.strip()
                            rf["url_jurnal"] = er_url.strip()
                            rf["bidang_fokus"] = er_bdg.strip()
                            rf["catatan"] = er_cat.strip()
                            st.session_state["editing_ref_id"] = None
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "EDIT_REF", "BERHASIL", f"Mengedit referensi jurnal: {er_jdl.strip()[:45]}")
                            st.rerun()
                        if rb2.form_submit_button("Batal", use_container_width=True):
                            st.session_state["editing_ref_id"] = None
                            st.rerun()
            else:
                rc_pub1, rc_pub2 = st.columns([3, 1])
                with rc_pub1:
                    with st.expander("📋 Salin Rujukan Jurnal"):
                        st.code(f"{rf.get('judul_jurnal')} ({rf.get('indeksasi')}). Penerbit: {rf.get('penerbit')}. ISSN: {rf.get('issn')}. URL: {rf.get('url_jurnal')}", language="text")
                with rc_pub2:
                    if rf.get("url_jurnal"):
                        st.link_button("🌐 Kunjungi OJS ↗", rf.get("url_jurnal"), use_container_width=True)


# === TAB KHUSUS ANTARMUKA UMUM: REGISTRASI MAHASISWA & LOGIN ===
if tab_auth is not None and st.session_state.user_role == "UMUM":
    with tab_auth:
        col_reg, col_log = st.columns([1.25, 1])
        with col_reg:
            st.subheader("📝 Registrasi Akun Mahasiswa Bimbingan")
            st.caption("Mahasiswa bimbingan skripsi/riset dapat mendaftarkan akun di bawah ini. Setelah divalidasi oleh Dosen Pembimbing, Anda dapat login untuk mengajukan penerbitan hasil karya.")
            with st.form("form_registrasi_mahasiswa", clear_on_submit=True):
                reg_nim = st.text_input("Nomor Induk Mahasiswa (NIM) *", placeholder="Contoh: 220401118")
                reg_nama = st.text_input("Nama Lengkap Mahasiswa *", placeholder="Masukkan nama lengkap sesuai KHS/KTM")
                reg_prodi = st.selectbox("Program Studi *", ["Teknik Informatika", "Sistem Informasi", "Ilmu Komputer", "Teknologi Informasi"])
                reg_email = st.text_input("Email Akademik / Aktif *", placeholder="nama@mhs.univ.ac.id")
                reg_jenis_luaran = st.selectbox("Fokus Luaran Bimbingan *", ["Skripsi", "Riset / Penelitian", "Jurnal Ilmiah Mahasiswa"])
                reg_riset = st.text_input("Judul Skripsi / Riset / Jurnal *", placeholder="Masukkan judul lengkap skripsi, riset, atau artikel jurnal Anda")
                reg_foto = st.file_uploader("Upload Foto Profil Mahasiswa (Opsional - JPG/PNG/WEBP)", type=["jpg", "jpeg", "png", "webp"], key="reg_mhs_foto_up")
                reg_pwd = st.text_input("Buat Kata Sandi Akun (Min. 4 karakter) *", type="password")

                if st.form_submit_button("Kirim Permohonan Registrasi Mahasiswa", type="primary", use_container_width=True):
                    if not reg_nim.strip() or not reg_nama.strip() or not reg_riset.strip() or len(reg_pwd.strip()) < 4:
                        st.error("Mohon lengkapi NIM, Nama, Judul Skripsi/Riset/Jurnal, dan kata sandi (minimal 4 karakter).")
                    elif any(m.get("nim") == reg_nim.strip() for m in db.get("akun_mahasiswa", [])):
                        st.warning(f"NIM `{reg_nim.strip()}` sudah terdaftar di sistem. Silakan hubungi dosen jika belum divalidasi.")
                    else:
                        db["akun_mahasiswa"].insert(0, {
                            "nim": reg_nim.strip(),
                            "nama": reg_nama.strip(),
                            "prodi": reg_prodi,
                            "email": reg_email.strip(),
                            "jenis_luaran": reg_jenis_luaran,
                            "judul_riset": reg_riset.strip(),
                            "foto_profil_base64": konversi_upload_ke_base64(reg_foto),
                            "password_hash": hashlib.sha256(reg_pwd.strip().encode()).hexdigest(),
                            "status_validasi": "MENUNGGU_VALIDASI",
                            "tanggal_daftar": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "divalidasi_oleh": "",
                            "tanggal_validasi": ""
                        })
                        catat_log_aktivitas(db, reg_nim.strip(), "MAHASISWA", "REGISTRASI_AKUN", "MENUNGGU_VALIDASI", f"Registrasi baru: {reg_nama.strip()} ({reg_prodi}) - [{reg_jenis_luaran}] {reg_riset.strip()[:45]}")
                        st.success("✅ Permohonan registrasi berhasil dikirim dan tersimpan! Silakan tunggu validasi dari Dosen Pembimbing (Idi Hermansyah).")

        with col_log:
            st.subheader("🔑 Login Terpadu")
            st.markdown("""
            <div class="elegant-card">
                <h4 style="margin-top:0;">Panduan Akses 3 Peran Sistem</h4>
                <ul style="font-size:0.84rem; color:#475569; line-height:1.65; padding-left:1.2rem;">
                    <li><strong>Antarmuka Umum:</strong> Akses terbuka untuk membaca publikasi, mengunduh katalog CSV, dan menyalin sitasi APA.</li>
                    <li><strong>Mahasiswa Bimbingan:</strong> Masuk melalui bilah kiri (<em>Sidebar</em>) menggunakan NIM & sandi setelah akun divalidasi dosen (Demo aktif: NIM <code>210401089</code> / sandi <code>mhs123</code>).</li>
                    <li><strong>Admin Dosen:</strong> Masuk melalui <em>Sidebar</em> untuk memvalidasi mahasiswa, menyetujui karya mahasiswa, dan mengelola portal (ID <code>idihermansyah</code> / PIN <code>123456</code>).</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)


# === TAB KHUSUS RUANG MAHASISWA BIMBINGAN (TAMPIL SETELAH LOGIN MAHASISWA TERVALIDASI) ===
if tab_ruang_mhs is not None and st.session_state.user_role == "MAHASISWA":
    with tab_ruang_mhs:
        st.subheader(f"✍️ Ruang Mahasiswa Bimbingan — {st.session_state.active_user_name}")
        sub_mhs_karya, sub_mhs_profil = st.tabs(["📄 Ajukan & Kelola Karya Saya", "👤 Edit Profil Mahasiswa"])

        with sub_mhs_karya:
            st.info("Karya yang Anda ajukan akan masuk ke antrean validasi **Dosen Pembimbing (Idi Hermansyah)** sebelum ditampilkan secara resmi di etalase publik.")
            col_m1, col_m2 = st.columns([1.2, 1])
            with col_m1:
                with st.form("form_submit_karya_mhs", clear_on_submit=True):
                    st.markdown("#### Ajukan Penerbitan Hasil Skripsi / Riset / Jurnal")
                    km_judul = st.text_input("Judul Skripsi / Riset / Jurnal *", placeholder="Masukkan judul lengkap karya ilmiah Anda")
                    km_jenis = st.selectbox("Kategori Luaran", ["Jurnal Mahasiswa", "Laporan Skripsi / Tugas Akhir", "Hasil Riset / Prototipe", "Prosiding Seminar"])
                    km_tahun = st.number_input("Tahun Terbit / Penyelesaian", min_value=2020, max_value=2035, value=datetime.now().year)
                    km_jurnal = st.text_input("Nama Jurnal / Repositori Skripsi / Forum Riset *", placeholder="Contoh: Jurnal Teknologi Informasi (SINTA 2)")
                    km_doi = st.text_input("DOI / ISSN / Nomor Registrasi (Jika ada)")
                    km_url = st.text_input("Tautan Artikel / Naskah Skripsi / Demo Riset (https://...)")
                    km_abs = st.text_area("Abstrak / Ringkasan Skripsi, Riset, atau Jurnal *")

                    if st.form_submit_button("Kirim Karya untuk Divalidasi Dosen", type="primary", use_container_width=True):
                        if km_judul.strip() and km_jurnal.strip() and km_abs.strip():
                            mhs_identitas = f"{st.session_state.active_user_name} (NIM. {st.session_state.active_user_id})"
                            db["repositori_karya"].insert(0, {
                                "id": int(datetime.now().timestamp() * 1000),
                                "title": km_judul.strip(),
                                "category": "Jurnal Mahasiswa",
                                "sub_category": km_jenis,
                                "year": int(km_tahun),
                                "publisher": km_jurnal.strip(),
                                "authors": f"{st.session_state.active_user_name} (Mhs), {meta.get('peneliti_utama')}",
                                "studentAuthor": mhs_identitas,
                                "studentNim": st.session_state.active_user_id,
                                "doi": km_doi.strip(),
                                "url_pdf": km_url.strip(),
                                "abstract": km_abs.strip(),
                                "status_moderasi": "MENUNGGU_ACC_DOSEN",
                                "tanggal_pengajuan": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            })
                            catat_log_aktivitas(db, st.session_state.active_user_id, "MAHASISWA", "AJUKAN_KARYA_MHS", "MENUNGGU_ACC_DOSEN", f"Mengajukan [{km_jenis}]: {km_judul.strip()[:45]}")
                            st.success("✅ Karya berhasil tersimpan! Menunggu persetujuan/validasi dari Dosen Pembimbing.")
                            st.rerun()
                        else:
                            st.error("Judul Skripsi/Riset/Jurnal, nama jurnal/forum, dan abstrak wajib diisi.")

            with col_m2:
                st.markdown("#### Status Pengajuan Karya Saya")
                my_works = [k for k in db.get("repositori_karya", []) if k.get("studentNim") == st.session_state.active_user_id or st.session_state.active_user_id in k.get("studentAuthor", "")]
                if not my_works:
                    st.caption("Anda belum mengajukan publikasi karya melalui portal ini.")
                else:
                    for mw in my_works:
                        st_mod = mw.get("status_moderasi", "TERBIT")
                        ikon_st = "✅ TERBIT DI ETALASE PUBLIK" if st_mod == "TERBIT" else ("⏳ MENUNGGU VALIDASI DOSEN" if st_mod == "MENUNGGU_ACC_DOSEN" else "❌ PERLU REVISI")
                        st.markdown(f"""
                        <div class="elegant-card">
                            <div style="font-size:0.75rem; font-weight:700; color:#3730A3; margin-bottom:0.3rem;">{ikon_st}</div>
                            <div style="font-weight:700; color:#0F172A; font-size:0.92rem;">{mw.get('title')}</div>
                            <div style="font-size:0.78rem; color:#64748B; margin-top:0.2rem;">{mw.get('publisher')} ({mw.get('year')})</div>
                        </div>
                        """, unsafe_allow_html=True)

        with sub_mhs_profil:
            akun_saya = next((m for m in db.get("akun_mahasiswa", []) if m.get("nim") == st.session_state.active_user_id), None)
            if akun_saya:
                if "edit_mode_profil_mhs" not in st.session_state:
                    st.session_state["edit_mode_profil_mhs"] = False

                st.markdown("#### Kartu Profil & Foto Mahasiswa Bimbingan")
                fp_m1, fp_m2 = st.columns([0.8, 2.2])
                with fp_m1:
                    foto_m_saat_ini = akun_saya.get("foto_profil_base64", "")
                    if foto_m_saat_ini:
                        st.markdown(f"<img src='{foto_m_saat_ini}' style='width:96px; height:96px; border-radius:50%; object-fit:cover; border:3px solid #0F294A;'/>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<div style='width:96px; height:96px; border-radius:50%; background:#E2E8F0; color:#0F294A; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:1.5rem; border:2px solid #0F294A;'>{dapatkan_inisial(akun_saya.get('nama', 'MHS'))}</div>", unsafe_allow_html=True)
                with fp_m2:
                    up_foto_mhs = st.file_uploader("Upload / Edit Foto Profil Baru (JPG, PNG, WEBP)", type=["jpg", "jpeg", "png", "webp"], key="mhs_self_foto_uploader")
                    b_mf1, b_mf2, b_mf3 = st.columns([1.2, 1.2, 1.2])
                    if b_mf1.button("📤 Simpan Foto Profil", key="btn_save_foto_mhs_self", type="primary", use_container_width=True):
                        if up_foto_mhs is not None:
                            akun_saya["foto_profil_base64"] = konversi_upload_ke_base64(up_foto_mhs)
                            catat_log_aktivitas(db, st.session_state.active_user_id, "MAHASISWA", "UPLOAD_FOTO_MHS", "BERHASIL", "Mahasiswa memperbarui foto profil.")
                            st.success("Foto profil mahasiswa berhasil disimpan!")
                            st.rerun()
                        else:
                            st.warning("Silakan pilih berkas foto terlebih dahulu.")
                    if akun_saya.get("foto_profil_base64"):
                        if b_mf2.button("🗑️ Hapus Foto Profil", key="btn_del_foto_mhs_self", use_container_width=True):
                            akun_saya["foto_profil_base64"] = ""
                            catat_log_aktivitas(db, st.session_state.active_user_id, "MAHASISWA", "HAPUS_FOTO_MHS", "BERHASIL", "Mahasiswa menghapus foto profil.")
                            st.success("Foto profil mahasiswa telah dihapus.")
                            st.rerun()
                    if b_mf3.button("✏️ Edit Data Profil" if not st.session_state["edit_mode_profil_mhs"] else "✖️ Tutup Form Edit", key="toggle_edit_prof_mhs", use_container_width=True):
                        st.session_state["edit_mode_profil_mhs"] = not st.session_state["edit_mode_profil_mhs"]
                        st.rerun()

                st.markdown(f"""
                <div class="elegant-card" style="margin-top:0.8rem;">
                    <div><strong>NIM:</strong> <code>{akun_saya.get('nim')}</code> &nbsp;|&nbsp; <strong>Status Akun:</strong> <span class="badge-cat">{akun_saya.get('status_validasi')}</span></div>
                    <div style="margin-top:0.35rem;"><strong>Nama Lengkap:</strong> {akun_saya.get('nama')}</div>
                    <div><strong>Program Studi:</strong> {akun_saya.get('prodi')} &nbsp;|&nbsp; <strong>Email:</strong> {akun_saya.get('email')}</div>
                    <div><strong>Fokus Luaran:</strong> {akun_saya.get('jenis_luaran', '-')}</div>
                    <div><strong>Judul Skripsi / Riset / Jurnal:</strong> {akun_saya.get('judul_riset', '-')}</div>
                </div>
                """, unsafe_allow_html=True)

                if st.session_state["edit_mode_profil_mhs"]:
                    st.divider()
                    with st.form("form_edit_profil_mahasiswa_sendiri"):
                        st.markdown("#### Edit Biodata & Kata Sandi Mahasiswa")
                        st.text_input("Nomor Induk Mahasiswa (NIM)", value=akun_saya.get("nim", ""), disabled=True)
                        em_nama = st.text_input("Nama Lengkap Mahasiswa", value=akun_saya.get("nama", ""))
                        prodi_opts = ["Teknik Informatika", "Sistem Informasi", "Ilmu Komputer", "Teknologi Informasi"]
                        em_prodi = st.selectbox("Program Studi", prodi_opts, index=prodi_opts.index(akun_saya.get("prodi")) if akun_saya.get("prodi") in prodi_opts else 0)
                        em_email = st.text_input("Email Akademik / Aktif", value=akun_saya.get("email", ""))
                        luaran_opts = ["Skripsi", "Riset / Penelitian", "Jurnal Ilmiah Mahasiswa"]
                        em_luaran = st.selectbox("Fokus Luaran Bimbingan", luaran_opts, index=luaran_opts.index(akun_saya.get("jenis_luaran")) if akun_saya.get("jenis_luaran") in luaran_opts else 0)
                        em_riset = st.text_input("Judul Skripsi / Riset / Jurnal", value=akun_saya.get("judul_riset", ""))
                        em_pwd_baru = st.text_input("Kata Sandi Baru (Kosongkan jika tidak ingin mengubah)", type="password")
                        if st.form_submit_button("💾 Simpan Data Profil Mahasiswa", type="primary", use_container_width=True):
                            akun_saya["nama"] = em_nama.strip()
                            akun_saya["prodi"] = em_prodi
                            akun_saya["email"] = em_email.strip()
                            akun_saya["jenis_luaran"] = em_luaran
                            akun_saya["judul_riset"] = em_riset.strip()
                            if len(em_pwd_baru.strip()) >= 4:
                                akun_saya["password_hash"] = hashlib.sha256(em_pwd_baru.strip().encode()).hexdigest()
                            st.session_state.active_user_name = akun_saya["nama"]
                            st.session_state.active_user_prodi = akun_saya["prodi"]
                            st.session_state["edit_mode_profil_mhs"] = False
                            catat_log_aktivitas(db, st.session_state.active_user_id, "MAHASISWA", "EDIT_PROFIL_MHS", "BERHASIL", "Mahasiswa memperbarui profil pribadinya.")
                            st.success("✅ Profil mahasiswa berhasil diperbarui dan tersimpan!")
                            st.rerun()


# === TAB 5: RUANG ADMIN PENGELOLA DOSEN (TAMPIL SETELAH LOGIN ADMIN DOSEN) ===
if tab_dosen is not None and st.session_state.user_role == "ADMIN_DOSEN":
    with tab_dosen:
        st.success(f"✅ **Ruang Admin Dosen Terautentikasi (`{st.session_state.active_user_id}`)** — Kelola validasi akun mahasiswa, moderasi karya mahasiswa, jalur pintasan, dan profil.")

        sub_val_mhs, sub_sc, sub_pub, sub_prof, sub_audit = st.tabs([
            f"🎓 Validasi Mahasiswa & Karya ({len(pending_mhs) + len(pending_karya_mhs)})",
            "➕ Kelola Jalur Pintasan",
            "➕ Tambah / Hapus Publikasi",
            "👤 Edit Profil Dosen & Mahasiswa",
            "📜 Log Aktivitas & Integritas Data"
        ])

        with sub_val_mhs:
            st.markdown("#### 1. Manajemen & Validasi Akun Mahasiswa Bimbingan")
            with st.expander("➕ Tambah Akun Mahasiswa Bimbingan Manual", expanded=False):
                with st.form("form_admin_add_mhs", clear_on_submit=True):
                    am1, am2, am3 = st.columns([1, 1.5, 1.2])
                    n_nim = am1.text_input("NIM *")
                    n_nama = am2.text_input("Nama Lengkap Mahasiswa *")
                    n_prodi = am3.selectbox("Program Studi *", ["Teknik Informatika", "Sistem Informasi", "Ilmu Komputer", "Teknologi Informasi"])
                    n_email = st.text_input("Email Mahasiswa")
                    n_riset = st.text_input("Judul Skripsi / Riset / Jurnal *")
                    n_foto_m = st.file_uploader("Upload Foto Profil Mahasiswa (Opsional)", type=["jpg", "jpeg", "png", "webp"], key="adm_add_mhs_foto")
                    n_pwd = st.text_input("Kata Sandi Awal *", value="mhs123")
                    if st.form_submit_button("Simpan & Setujui Akun Mahasiswa", type="primary"):
                        if n_nim.strip() and n_nama.strip() and n_riset.strip():
                            db["akun_mahasiswa"].insert(0, {
                                "nim": n_nim.strip(),
                                "nama": n_nama.strip(),
                                "prodi": n_prodi,
                                "email": n_email.strip(),
                                "jenis_luaran": "Skripsi / Riset / Jurnal",
                                "judul_riset": n_riset.strip(),
                                "foto_profil_base64": konversi_upload_ke_base64(n_foto_m),
                                "password_hash": hashlib.sha256(n_pwd.strip().encode()).hexdigest(),
                                "status_validasi": "DISETUJUI",
                                "tanggal_daftar": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                "divalidasi_oleh": meta.get("peneliti_utama"),
                                "tanggal_validasi": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            })
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "TAMBAH_MHS_MANUAL", "DISETUJUI", f"Admin menambahkan akun mhs: {n_nama.strip()} ({n_nim.strip()})")
                            st.success("Akun mahasiswa berhasil ditambahkan dan disetujui!")
                            st.rerun()
                        else:
                            st.error("NIM, Nama, dan Judul Skripsi/Riset/Jurnal wajib diisi.")

            mf_col1, mf_col2 = st.columns([2, 1])
            cari_mhs_adm = mf_col1.text_input("Cari Mahasiswa:", placeholder="Cari NIM, nama mahasiswa, prodi, atau judul skripsi/riset...")
            filter_st_mhs = mf_col2.selectbox("Filter Status Akun:", ["Semua Status", "MENUNGGU_VALIDASI", "DISETUJUI", "DITOLAK"])

            daftar_mhs = [
                m for m in db.get("akun_mahasiswa", [])
                if (filter_st_mhs == "Semua Status" or m.get("status_validasi") == filter_st_mhs)
                and (
                    cari_mhs_adm.lower() in m.get("nim", "").lower()
                    or cari_mhs_adm.lower() in m.get("nama", "").lower()
                    or cari_mhs_adm.lower() in m.get("judul_riset", "").lower()
                )
            ]

            selected_mhs_nims = set()
            if daftar_mhs:
                selected_mhs_nims, aksi_mhs = render_toolbar_seleksi("adm_mhs_mgr", daftar_mhs, "akun mahasiswa", allow_bulk_acc=True)
                if aksi_mhs == "BULK_ACC" and selected_mhs_nims:
                    for m in db["akun_mahasiswa"]:
                        if str(m.get("nim")) in selected_mhs_nims:
                            m["status_validasi"] = "DISETUJUI"
                            m["divalidasi_oleh"] = meta.get("peneliti_utama")
                            m["tanggal_validasi"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    st.session_state["adm_mhs_mgr_selected_ids"] = set()
                    catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "ACC_MASSAL_MHS", "DISETUJUI", f"Menyetujui massal {len(selected_mhs_nims)} akun mahasiswa.")
                    st.rerun()
                elif aksi_mhs == "BULK_DELETE" and selected_mhs_nims:
                    db["akun_mahasiswa"] = [m for m in db["akun_mahasiswa"] if str(m.get("nim")) not in selected_mhs_nims]
                    st.session_state["adm_mhs_mgr_selected_ids"] = set()
                    catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_MASSAL_MHS", "BERHASIL", f"Menghapus massal {len(selected_mhs_nims)} akun mahasiswa.")
                    st.rerun()

            if not daftar_mhs:
                st.info("Tidak ada akun mahasiswa yang sesuai dengan filter.")
            else:
                for idx_m, mhs in enumerate(daftar_mhs):
                    nim_str = str(mhs.get("nim"))
                    st_val = mhs.get("status_validasi", "MENUNGGU_VALIDASI")
                    warna_border = "#F59E0B" if st_val == "MENUNGGU_VALIDASI" else ("#10B981" if st_val == "DISETUJUI" else "#EF4444")
                    foto_mhs_card = mhs.get("foto_profil_base64", "")
                    av_mhs_html = (
                        f"<img src='{foto_mhs_card}' class='avatar-small' style='flex-shrink:0;'/>"
                        if foto_mhs_card
                        else f"<div class='avatar-small' style='flex-shrink:0;'>{dapatkan_inisial(mhs.get('nama', 'M'))}</div>"
                    )
                    st.markdown(f"""
                    <div class="elegant-card" style="border-left: 5px solid {warna_border}; display:flex; align-items:center; gap:14px;">
                        {av_mhs_html}
                        <div style="flex:1;">
                            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
                                <strong>{mhs.get('nama')} (NIM: {nim_str}) — {mhs.get('prodi')}</strong>
                                <span class="badge-cat">Status: {st_val}</span>
                            </div>
                            <div style="font-size:0.82rem; color:#334155; margin-top:0.3rem;"><strong>Judul Skripsi/Riset/Jurnal ({mhs.get('jenis_luaran', 'Riset')}):</strong> {mhs.get('judul_riset')}</div>
                            <div style="font-size:0.75rem; color:#64748B; margin-top:0.2rem;">Email: {mhs.get('email')} • Daftar: {mhs.get('tanggal_daftar')}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    b_chk, b_col1, b_col2, b_col3, b_col4 = st.columns([0.4, 1.1, 1.1, 1.0, 1.0])
                    with b_chk:
                        chk_m = st.checkbox("Pilih", value=(nim_str in selected_mhs_nims), key=f"adm_mhs_mgr_cb_{nim_str}", label_visibility="collapsed")
                        if chk_m != (nim_str in selected_mhs_nims):
                            if chk_m:
                                st.session_state["adm_mhs_mgr_selected_ids"].add(nim_str)
                            else:
                                st.session_state["adm_mhs_mgr_selected_ids"].discard(nim_str)
                            st.rerun()
                    with b_col1:
                        if st_val != "DISETUJUI" and st.button("✅ Setujui", key=f"acc_mhs_{nim_str}_{idx_m}", type="primary", use_container_width=True):
                            mhs["status_validasi"] = "DISETUJUI"
                            mhs["divalidasi_oleh"] = meta.get("peneliti_utama")
                            mhs["tanggal_validasi"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "VALIDASI_AKUN_MHS", "DISETUJUI", f"Menyetujui akun mahasiswa {mhs.get('nama')} ({nim_str}).")
                            st.rerun()
                    with b_col2:
                        if st_val != "DITOLAK" and st.button("❌ Tolak", key=f"rej_mhs_{nim_str}_{idx_m}", use_container_width=True):
                            mhs["status_validasi"] = "DITOLAK"
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "VALIDASI_AKUN_MHS", "DITOLAK", f"Menolak akun mahasiswa {mhs.get('nama')} ({nim_str}).")
                            st.rerun()
                    with b_col3:
                        if st.button("✏️ Edit", key=f"edit_mhs_{nim_str}_{idx_m}", use_container_width=True):
                            st.session_state["editing_mhs_nim"] = nim_str
                    with b_col4:
                        if st.button("🗑️ Hapus", key=f"del_mhs_{nim_str}_{idx_m}", use_container_width=True):
                            db["akun_mahasiswa"] = [x for x in db["akun_mahasiswa"] if x.get("nim") != nim_str]
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_AKUN_MHS", "BERHASIL", f"Menghapus data akun mahasiswa {nim_str}.")
                            st.rerun()

                    if st.session_state.get("editing_mhs_nim") == nim_str:
                        with st.form(f"form_adm_edit_mhs_{nim_str}"):
                            st.markdown(f"**Edit Data Akun Mahasiswa ({nim_str})**")
                            aem_nama = st.text_input("Nama Mahasiswa", value=mhs.get("nama", ""))
                            aem_prodi = st.text_input("Program Studi", value=mhs.get("prodi", ""))
                            aem_email = st.text_input("Email", value=mhs.get("email", ""))
                            aem_riset = st.text_input("Judul Skripsi / Riset / Jurnal", value=mhs.get("judul_riset", ""))
                            aem_pwd = st.text_input("Reset Kata Sandi Baru (Opsional)", type="password")
                            ab1, ab2 = st.columns(2)
                            if ab1.form_submit_button("💾 Simpan Perubahan", type="primary", use_container_width=True):
                                mhs["nama"] = aem_nama.strip()
                                mhs["prodi"] = aem_prodi.strip()
                                mhs["email"] = aem_email.strip()
                                mhs["judul_riset"] = aem_riset.strip()
                                if len(aem_pwd.strip()) >= 4:
                                    mhs["password_hash"] = hashlib.sha256(aem_pwd.strip().encode()).hexdigest()
                                st.session_state["editing_mhs_nim"] = None
                                catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "EDIT_AKUN_MHS", "BERHASIL", f"Admin mengedit akun mhs {nim_str}.")
                                st.rerun()
                            if ab2.form_submit_button("Batal", use_container_width=True):
                                st.session_state["editing_mhs_nim"] = None
                                st.rerun()

            st.divider()
            st.markdown("#### 2. Validasi / ACC Penerbitan Karya Mahasiswa")
            antrean_semua = [k for k in db.get("repositori_karya", []) if k.get("status_moderasi") in ["MENUNGGU_ACC_DOSEN", "PERLU_REVISI"]]
            ak_f1, ak_f2 = st.columns([2, 1])
            cari_antrean = ak_f1.text_input("Cari Pengajuan Karya:", placeholder="Cari judul karya, nama mahasiswa, NIM, atau nama jurnal...")
            filter_st_antrean = ak_f2.selectbox("Filter Status Moderasi:", ["MENUNGGU_ACC_DOSEN", "PERLU_REVISI", "Semua Antrean"])

            antrean_karya = [
                k for k in antrean_semua
                if (filter_st_antrean == "Semua Antrean" or k.get("status_moderasi") == filter_st_antrean)
                and (
                    cari_antrean.lower() in k.get("title", "").lower()
                    or cari_antrean.lower() in k.get("studentAuthor", "").lower()
                    or cari_antrean.lower() in k.get("publisher", "").lower()
                )
            ]
            selected_antrean_ids = set()
            if antrean_karya:
                selected_antrean_ids, aksi_antrean = render_toolbar_seleksi("adm_karya_pending", antrean_karya, "pengajuan karya", allow_bulk_acc=True)
                if aksi_antrean == "BULK_ACC" and selected_antrean_ids:
                    for k in db["repositori_karya"]:
                        if str(k.get("id")) in selected_antrean_ids:
                            k["status_moderasi"] = "TERBIT"
                            k["tanggal_terbit_acc"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    st.session_state["adm_karya_pending_selected_ids"] = set()
                    catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "ACC_MASSAL_KARYA", "TERBIT", f"Menyetujui massal {len(selected_antrean_ids)} karya mahasiswa.")
                    st.rerun()
                elif aksi_antrean == "BULK_DELETE" and selected_antrean_ids:
                    db["repositori_karya"] = [k for k in db["repositori_karya"] if str(k.get("id")) not in selected_antrean_ids]
                    st.session_state["adm_karya_pending_selected_ids"] = set()
                    catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_MASSAL_ANTRIAN", "BERHASIL", f"Menghapus {len(selected_antrean_ids)} pengajuan karya.")
                    st.rerun()

            if not antrean_karya:
                st.success("Tidak ada pengajuan karya mahasiswa yang menunggu persetujuan saat ini.")
            else:
                for idx_ak, ak in enumerate(antrean_karya):
                    ak_id_str = str(ak.get("id"))
                    st.markdown(f"""
                    <div class="elegant-card" style="border-left: 5px solid #4338CA;">
                        <span class="badge-mhs">Menunggu Validasi Penerbitan</span>
                        <h4 style="margin:0.4rem 0 0.2rem 0;">{ak.get('title')}</h4>
                        <div style="font-size:0.82rem; font-weight:600;">Penulis: {ak.get('authors')}</div>
                        <div style="font-size:0.8rem; color:#0F294A;">Jurnal/Forum: {ak.get('publisher')} ({ak.get('year')})</div>
                        <p style="font-size:0.82rem; color:#475569; margin-top:0.4rem;">{ak.get('abstract')}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    ka_chk, ka1, ka2, ka3, ka4 = st.columns([0.4, 1.3, 1.0, 0.9, 0.9])
                    with ka_chk:
                        chk_ak = st.checkbox("Pilih", value=(ak_id_str in selected_antrean_ids), key=f"adm_karya_pending_cb_{ak_id_str}", label_visibility="collapsed")
                        if chk_ak != (ak_id_str in selected_antrean_ids):
                            if chk_ak:
                                st.session_state["adm_karya_pending_selected_ids"].add(ak_id_str)
                            else:
                                st.session_state["adm_karya_pending_selected_ids"].discard(ak_id_str)
                            st.rerun()
                    with ka1:
                        if st.button("✅ Validasi & Terbitkan", key=f"acc_karya_{ak_id_str}_{idx_ak}", type="primary", use_container_width=True):
                            ak["status_moderasi"] = "TERBIT"
                            ak["tanggal_terbit_acc"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "ACC_KARYA_MAHASISWA", "TERBIT", f"Menyetujui & menerbitkan karya mahasiswa: {ak.get('title')[:45]}")
                            st.rerun()
                    with ka2:
                        if st.button("❌ Revisi", key=f"rev_karya_{ak_id_str}_{idx_ak}", use_container_width=True):
                            ak["status_moderasi"] = "PERLU_REVISI"
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "REVISI_KARYA_MAHASISWA", "PERLU_REVISI", f"Mengembalikan karya mahasiswa untuk revisi: {ak.get('title')[:45]}")
                            st.rerun()
                    with ka3:
                        if st.button("✏️ Edit", key=f"edit_ak_{ak_id_str}_{idx_ak}", use_container_width=True):
                            st.session_state["editing_antrean_id"] = ak.get("id")
                    with ka4:
                        if st.button("🗑️ Hapus", key=f"del_ak_{ak_id_str}_{idx_ak}", use_container_width=True):
                            db["repositori_karya"] = [x for x in db["repositori_karya"] if x.get("id") != ak.get("id")]
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_ANTRIAN_KARYA", "BERHASIL", f"Menghapus pengajuan karya: {ak.get('title')[:45]}")
                            st.rerun()

                    if st.session_state.get("editing_antrean_id") == ak.get("id"):
                        with st.form(f"form_edit_antrean_{ak_id_str}"):
                            st.markdown("**Edit & Kurasi Pengajuan Karya Mahasiswa Sebelum Terbit**")
                            eak_ttl = st.text_input("Judul Karya Mahasiswa", value=ak.get("title", ""))
                            eak_pub = st.text_input("Nama Jurnal / Forum", value=ak.get("publisher", ""))
                            eak_doi = st.text_input("DOI / ISSN", value=ak.get("doi", ""))
                            eak_abs = st.text_area("Abstrak", value=ak.get("abstract", ""))
                            eb_sv, eb_cn = st.columns(2)
                            if eb_sv.form_submit_button("💾 Simpan Perubahan", type="primary", use_container_width=True):
                                ak["title"] = eak_ttl.strip()
                                ak["publisher"] = eak_pub.strip()
                                ak["doi"] = eak_doi.strip()
                                ak["abstract"] = eak_abs.strip()
                                st.session_state["editing_antrean_id"] = None
                                catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "EDIT_ANTRIAN_KARYA", "BERHASIL", f"Mengedit antrean karya: {eak_ttl.strip()[:45]}")
                                st.rerun()
                            if eb_cn.form_submit_button("Batal", use_container_width=True):
                                st.session_state["editing_antrean_id"] = None
                                st.rerun()

        with sub_sc:
            with st.form("form_tambah_pintasan", clear_on_submit=True):
                st.markdown("#### Tambah Jalur Pintasan Website / Karya")
                c1, c2 = st.columns(2)
                grp = c1.selectbox("Kelompok Pintasan", ["Website", "Karya"])
                cat = c2.text_input("Kategori Label", value="Aplikasi Riset")
                ttl = st.text_input("Nama Website / Karya *")
                url = st.text_input("URL Lengkap (https://...) *")
                dsc = st.text_area("Deskripsi Singkat")
                pin = st.checkbox("Sematkan di Sidebar Teratas", value=True)
                if st.form_submit_button("Simpan Jalur Pintasan", type="primary"):
                    if ttl.strip() and url.strip():
                        clean_url = url.strip() if url.strip().startswith(("http://", "https://")) else f"https://{url.strip()}"
                        db["jalur_pintasan"].insert(0, {
                            "id": int(datetime.now().timestamp() * 1000),
                            "group": grp,
                            "title": ttl.strip(),
                            "category": cat.strip(),
                            "url": clean_url,
                            "desc": dsc.strip(),
                            "pinned": pin
                        })
                        catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "TAMBAH_PINTASAN", "BERHASIL", f"Menambahkan pintasan: {ttl.strip()}")
                        st.success("Jalur pintasan berhasil ditambahkan!")
                        st.rerun()
                    else:
                        st.error("Nama pintasan dan URL wajib diisi.")

        with sub_pub:
            with st.form("form_tambah_karya", clear_on_submit=True):
                st.markdown("#### Tambah Publikasi Karya Dosen")
                w_title = st.text_input("Judul Karya / Artikel Ilmiah *")
                col_k1, col_k2 = st.columns(2)
                w_cat = col_k1.selectbox("Kategori", ["Jurnal Ilmiah", "Buku & Modul", "HKI", "Prosiding"])
                w_year = col_k2.number_input("Tahun Terbit", min_value=2000, max_value=2035, value=datetime.now().year)
                w_pub = st.text_input("Nama Jurnal / Penerbit / No. HKI *")
                w_doi = st.text_input("DOI / ISBN / Nomor Pencatatan")
                w_pdf = st.text_input("Tautan Dokumen / PDF (https://...)")
                w_abs = st.text_area("Abstrak / Ringkasan Karya")
                if st.form_submit_button("Publikasikan Karya Sekarang", type="primary"):
                    if w_title.strip() and w_pub.strip():
                        db["repositori_karya"].insert(0, {
                            "id": int(datetime.now().timestamp() * 1000),
                            "title": w_title.strip(),
                            "category": w_cat,
                            "year": int(w_year),
                            "publisher": w_pub.strip(),
                            "authors": meta.get("peneliti_utama"),
                            "studentAuthor": "",
                            "studentNim": "",
                            "doi": w_doi.strip(),
                            "url_pdf": w_pdf.strip(),
                            "abstract": w_abs.strip(),
                            "status_moderasi": "TERBIT"
                        })
                        catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "TAMBAH_KARYA", "BERHASIL", f"Menambahkan [{w_cat}]: {w_title.strip()[:45]}")
                        st.success("Publikasi karya berhasil disimpan dan diterbitkan!")
                        st.rerun()
                    else:
                        st.error("Judul karya dan nama penerbit wajib diisi.")

        with sub_prof:
            if "edit_mode_profil_dosen" not in st.session_state:
                st.session_state["edit_mode_profil_dosen"] = True
            if "edit_mode_profil_mhs_adm" not in st.session_state:
                st.session_state["edit_mode_profil_mhs_adm"] = True

            col_pd1, col_pd2 = st.columns([1.2, 1])
            with col_pd1:
                st.markdown("#### Foto Profil Dosen Utama")
                fd1, fd2 = st.columns([0.8, 2.2])
                with fd1:
                    if meta.get("foto_profil_base64"):
                        st.markdown(f"<img src='{meta.get('foto_profil_base64')}' style='width:96px; height:96px; border-radius:50%; object-fit:cover; border:3px solid #FDE68A; box-shadow:0 4px 12px rgba(0,0,0,0.15);'/>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<div style='width:96px; height:96px; border-radius:50%; background:#0F294A; color:#FDE68A; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:1.5rem; border:3px solid #FDE68A;'>{inisial_dosen}</div>", unsafe_allow_html=True)
                with fd2:
                    up_foto_dosen = st.file_uploader("Upload / Edit Foto Profil Dosen (JPG, PNG, WEBP)", type=["jpg", "jpeg", "png", "webp"], key="adm_dosen_foto_up")
                    bfd1, bfd2, bfd3 = st.columns(3)
                    if bfd1.button("📤 Simpan Foto", key="btn_save_foto_dosen", type="primary", use_container_width=True):
                        if up_foto_dosen is not None:
                            meta["foto_profil_base64"] = konversi_upload_ke_base64(up_foto_dosen)
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "UPLOAD_FOTO_DOSEN", "BERHASIL", "Memperbarui foto profil utama dosen.")
                            st.success("Foto profil dosen berhasil diperbarui!")
                            st.rerun()
                        else:
                            st.warning("Pilih berkas foto dosen terlebih dahulu.")
                    if meta.get("foto_profil_base64"):
                        if bfd2.button("🗑️ Hapus Foto", key="btn_del_foto_dosen", use_container_width=True):
                            meta["foto_profil_base64"] = ""
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_FOTO_DOSEN", "BERHASIL", "Menghapus foto profil utama dosen.")
                            st.success("Foto profil dosen telah dihapus.")
                            st.rerun()
                    if bfd3.button("✏️ Edit Profil" if not st.session_state["edit_mode_profil_dosen"] else "👁️ Ringkasan", key="btn_toggle_edit_dosen", use_container_width=True):
                        st.session_state["edit_mode_profil_dosen"] = not st.session_state["edit_mode_profil_dosen"]
                        st.rerun()

                st.divider()
                if not st.session_state["edit_mode_profil_dosen"]:
                    st.markdown(f"""
                    <div class="elegant-card">
                        <h4 style="margin-top:0;">{meta.get('peneliti_utama')}</h4>
                        <div><strong>Jabatan:</strong> {meta.get('jabatan_fungsional')} &nbsp;|&nbsp; <strong>NIDN:</strong> <code>{meta.get('nidn')}</code></div>
                        <div><strong>Domain:</strong> <code>{meta.get('domain_target')}</code> &nbsp;|&nbsp; <strong>Email:</strong> {meta.get('email')}</div>
                        <div><strong>Afiliasi:</strong> {meta.get('afiliasi')}</div>
                        <p style="font-size:0.83rem; color:#475569; margin-top:0.5rem;">{meta.get('bio_singkat')}</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    with st.form("form_profil_dosen"):
                        st.markdown("#### Edit Profil Akademik Dosen & Kredensial")
                        p_nama = st.text_input("Nama Lengkap & Gelar Akademik", value=meta.get("peneliti_utama", ""))
                        p_jab = st.text_input("Jabatan Fungsional", value=meta.get("jabatan_fungsional", ""))
                        p_nidn = st.text_input("NIDN", value=meta.get("nidn", ""))
                        p_dom = st.text_input("Nama Domain Utama", value=meta.get("domain_target", "idihermansyah.my.id"))
                        p_aff = st.text_input("Afiliasi / Fakultas & Perguruan Tinggi", value=meta.get("afiliasi", ""))
                        p_eml = st.text_input("Email Akademik", value=meta.get("email", ""))
                        p_bio = st.text_area("Ringkasan Kepakaran & Profil", value=meta.get("bio_singkat", ""))
                        st.markdown("**Tautan Indeksasi Akademik**")
                        idx_c1, idx_c2 = st.columns(2)
                        p_gs = idx_c1.text_input("URL Google Scholar", value=tautan_ak.get("google_scholar", "https://scholar.google.com"))
                        p_sinta = idx_c2.text_input("URL SINTA", value=tautan_ak.get("sinta", "https://sinta.kemdikbud.go.id"))
                        idx_c3, idx_c4 = st.columns(2)
                        p_scopus = idx_c3.text_input("URL Scopus", value=tautan_ak.get("scopus", "https://www.scopus.com"))
                        p_orcid = idx_c4.text_input("URL ORCID", value=tautan_ak.get("orcid", "https://orcid.org"))
                        p_ref = st.text_input("URL REFERENSI (Garuda / Repositori / Referensi Ilmiah)", value=tautan_ak.get("referensi", "https://garuda.kemdikbud.go.id"))
                        st.divider()
                        p_user = st.text_input("ID / Username Login Dosen", value=meta.get("username_dosen", "idihermansyah"))
                        new_pin = st.text_input("PIN Keamanan Baru (Kosongkan jika tidak ingin mengubah)", type="password")
                        if st.form_submit_button("💾 Simpan Data Profil Dosen", type="primary", use_container_width=True):
                            meta["peneliti_utama"] = p_nama.strip()
                            meta["jabatan_fungsional"] = p_jab.strip()
                            meta["nidn"] = p_nidn.strip()
                            meta["domain_target"] = p_dom.strip()
                            meta["afiliasi"] = p_aff.strip()
                            meta["email"] = p_eml.strip()
                            meta["bio_singkat"] = p_bio.strip()
                            meta.setdefault("tautan_akademik", {}).update({
                                "google_scholar": p_gs.strip(),
                                "sinta": p_sinta.strip(),
                                "scopus": p_scopus.strip(),
                                "orcid": p_orcid.strip(),
                                "referensi": p_ref.strip()
                            })
                            if p_user.strip():
                                meta["username_dosen"] = p_user.strip()
                                st.session_state.active_user_id = p_user.strip()
                            if len(new_pin.strip()) >= 4:
                                meta["pin_dosen_hash"] = hashlib.sha256(new_pin.strip().encode()).hexdigest()
                            catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "UPDATE_PROFIL", "BERHASIL", "Memperbarui profil akademik dan kredensial dosen.")
                            st.success("✅ Profil dan kredensial dosen berhasil disimpan!")
                            st.rerun()

            with col_pd2:
                st.markdown("#### Edit Cepat Profil & Foto Mahasiswa Bimbingan")
                daftar_mhs_edit = db.get("akun_mahasiswa", [])
                if not daftar_mhs_edit:
                    st.info("Belum ada akun mahasiswa terdaftar.")
                else:
                    opsi_mhs = {f"{m.get('nim')} — {m.get('nama')}": m for m in daftar_mhs_edit}
                    pilihan_mhs_lbl = st.selectbox("Pilih Mahasiswa yang Akan Diedit:", list(opsi_mhs.keys()))
                    mhs_target = opsi_mhs[pilihan_mhs_lbl]

                    fm_adm1, fm_adm2 = st.columns([0.8, 2.2])
                    with fm_adm1:
                        if mhs_target.get("foto_profil_base64"):
                            st.markdown(f"<img src='{mhs_target.get('foto_profil_base64')}' style='width:80px; height:80px; border-radius:50%; object-fit:cover; border:2px solid #0F294A;'/>", unsafe_allow_html=True)
                        else:
                            st.markdown(f"<div style='width:80px; height:80px; border-radius:50%; background:#E2E8F0; color:#0F294A; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:1.3rem;'>{dapatkan_inisial(mhs_target.get('nama', 'M'))}</div>", unsafe_allow_html=True)
                    with fm_adm2:
                        up_foto_mhs_adm = st.file_uploader("Upload / Edit Foto Mahasiswa", type=["jpg", "jpeg", "png", "webp"], key=f"adm_edit_foto_mhs_{mhs_target.get('nim')}")
                        bfm1, bfm2, bfm3 = st.columns(3)
                        if bfm1.button("📤 Simpan Foto", key=f"btn_adm_sv_fm_{mhs_target.get('nim')}", type="primary", use_container_width=True):
                            if up_foto_mhs_adm is not None:
                                mhs_target["foto_profil_base64"] = konversi_upload_ke_base64(up_foto_mhs_adm)
                                catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "UPLOAD_FOTO_MHS", "BERHASIL", f"Admin mengunggah foto profil mhs {mhs_target.get('nim')}.")
                                st.success("Foto profil mahasiswa berhasil disimpan!")
                                st.rerun()
                            else:
                                st.warning("Pilih berkas gambar terlebih dahulu.")
                        if mhs_target.get("foto_profil_base64"):
                            if bfm2.button("🗑️ Hapus Foto", key=f"btn_adm_dl_fm_{mhs_target.get('nim')}", use_container_width=True):
                                mhs_target["foto_profil_base64"] = ""
                                catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "HAPUS_FOTO_MHS", "BERHASIL", f"Admin menghapus foto profil mhs {mhs_target.get('nim')}.")
                                st.success("Foto profil mahasiswa dihapus.")
                                st.rerun()
                        if bfm3.button("✏️ Edit Data" if not st.session_state["edit_mode_profil_mhs_adm"] else "👁️ Ringkasan", key=f"btn_tog_adm_mhs_{mhs_target.get('nim')}", use_container_width=True):
                            st.session_state["edit_mode_profil_mhs_adm"] = not st.session_state["edit_mode_profil_mhs_adm"]
                            st.rerun()

                    if st.session_state["edit_mode_profil_mhs_adm"]:
                        with st.form("form_quick_edit_mhs_in_prof"):
                            qm_nama = st.text_input("Nama Mahasiswa", value=mhs_target.get("nama", ""))
                            qm_prodi = st.text_input("Program Studi", value=mhs_target.get("prodi", ""))
                            qm_email = st.text_input("Email Mahasiswa", value=mhs_target.get("email", ""))
                            qm_riset = st.text_input("Judul Skripsi / Riset / Jurnal", value=mhs_target.get("judul_riset", ""))
                            st_opts = ["DISETUJUI", "MENUNGGU_VALIDASI", "DITOLAK"]
                            qm_status = st.selectbox("Status Validasi", st_opts, index=st_opts.index(mhs_target.get("status_validasi")) if mhs_target.get("status_validasi") in st_opts else 0)
                            qm_pwd = st.text_input("Reset Kata Sandi Mahasiswa (Opsional)", type="password")
                            if st.form_submit_button("💾 Simpan Data Profil Mahasiswa", type="primary", use_container_width=True):
                                mhs_target["nama"] = qm_nama.strip()
                                mhs_target["prodi"] = qm_prodi.strip()
                                mhs_target["email"] = qm_email.strip()
                                mhs_target["judul_riset"] = qm_riset.strip()
                                mhs_target["status_validasi"] = qm_status
                                if len(qm_pwd.strip()) >= 4:
                                    mhs_target["password_hash"] = hashlib.sha256(qm_pwd.strip().encode()).hexdigest()
                                catat_log_aktivitas(db, st.session_state.active_user_id, "ADMIN_DOSEN", "EDIT_PROFIL_MHS", "BERHASIL", f"Memperbarui profil mhs {mhs_target.get('nim')}.")
                                st.success("✅ Profil mahasiswa berhasil disimpan!")
                                st.rerun()
                    else:
                        st.markdown(f"""
                        <div class="elegant-card" style="margin-top:0.75rem;">
                            <div><strong>{mhs_target.get('nama')}</strong> (<code>{mhs_target.get('nim')}</code>)</div>
                            <div style="font-size:0.82rem; color:#475569;">{mhs_target.get('prodi')} • {mhs_target.get('email')}</div>
                            <div style="font-size:0.82rem; margin-top:0.3rem;"><strong>Judul Riset:</strong> {mhs_target.get('judul_riset')}</div>
                        </div>
                        """, unsafe_allow_html=True)

        with sub_audit:
            st.markdown("#### Status Integritas Database & Cadangan (*Non-Destructive Backup*)")
            checksum_kini = save_database(db)
            st.code(
                f"Domain Website   : {meta.get('domain_target', 'idihermansyah.my.id')}\n"
                f"Skema Versi      : {db.get('schema_version')}\n"
                f"Pembaruan Akhir  : {db.get('last_updated')}\n"
                f"Checksum SHA-256 : {checksum_kini}\n"
                f"Total Mahasiswa  : {len(db.get('akun_mahasiswa', []))} Akun\n"
                f"Total Karya      : {len(db.get('repositori_karya', []))} Item",
                language="text"
            )
            st.download_button(
                "💾 Unduh Cadangan Penuh Database (JSON)",
                data=json.dumps(db, indent=4, ensure_ascii=False).encode("utf-8"),
                file_name=f"backup_idihermansyah_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                mime="application/json"
            )
            st.divider()
            st.markdown("#### Pulihkan / Impor Cadangan Database (JSON) Tanpa Hilang Struktur")
            uploaded_backup = st.file_uploader("Unggah berkas backup JSON untuk sinkronisasi:", type=["json"])
            if uploaded_backup is not None:
                try:
                    imported_db = json.load(uploaded_backup)
                    if "metadata_penelitian" in imported_db and "repositori_karya" in imported_db:
                        if st.button("🔄 Terapkan & Sinkronkan Database Terunggah", type="primary"):
                            cs_imp = save_database(imported_db)
                            st.success(f"Database berhasil dipulihkan dan terintegrasi! Checksum baru: {cs_imp}")
                            st.rerun()
                    else:
                        st.error("Format berkas JSON tidak sesuai dengan skema database idihermansyah.my.id.")
                except Exception as ex:
                    st.error(f"Gagal membaca berkas JSON: {ex}")

            st.divider()
            st.markdown("#### Log Aktivitas & Audit Sistem")
            df_logs = pd.DataFrame(db.get("log_aktivitas_autentikasi", []))
            if not df_logs.empty:
                st.dataframe(df_logs, use_container_width=True, hide_index=True)

st.divider()
st.caption(f"© {datetime.now().year} {meta.get('peneliti_utama')} • Portal Akademik {meta.get('domain_target')} • Arsitektur 3-Peran Tervalidasi")
