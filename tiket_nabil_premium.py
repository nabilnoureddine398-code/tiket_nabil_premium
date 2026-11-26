import sqlite3
from datetime import datetime, timedelta
import pandas as pd
import streamlit as st

# ==============================================================================
# KONFIGURASI HALAMAN & CUSTOM CSS (CLEAN LIGHT MODE - TEAL & SLATE)
# ==============================================================================
st.set_page_config(
    page_title="TiketKu — D4 Manajemen Informatika IT HelpDesk",
    page_icon="🛠️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }

        /* Latar belakang utama terang & bersih */
        .stApp {
            background-color: #f8fafc;
            color: #0f172a;
        }

        /* Sidebar terang agar teks & alert selalu jelas */
        section[data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e2e8f0;
        }
        section[data-testid="stSidebar"] .stRadio > div {
            gap: 0.35rem;
        }
        section[data-testid="stSidebar"] .stRadio label {
            background-color: #f8fafc;
            color: #1e293b;
            padding: 0.5rem 0.8rem;
            border-radius: 10px;
            border: 1px solid #e2e8f0;
            font-weight: 500;
            transition: all 0.15s ease;
        }
        section[data-testid="stSidebar"] .stRadio label:hover {
            background-color: #f0fdfa;
            border-color: #0d9488;
            color: #0f766e;
        }

        /* Header Banner Utama */
        .main-header {
            background: linear-gradient(125deg, #0f172a 0%, #115e59 58%, #0d9488 100%);
            padding: 1.65rem 2rem;
            border-radius: 16px;
            color: #ffffff;
            margin-bottom: 1.4rem;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.12);
        }
        .header-title {
            margin: 0.45rem 0 0 0;
            font-size: 1.75rem;
            font-weight: 800;
            letter-spacing: -0.4px;
            line-height: 1.2;
            color: #ffffff;
        }
        .header-subtitle {
            margin: 0.4rem 0 0 0;
            color: #ccfbf1;
            font-size: 0.93rem;
        }
        .prodi-pill {
            display: inline-block;
            background: rgba(255, 255, 255, 0.16);
            border: 1px solid rgba(153, 246, 228, 0.5);
            color: #f0fdfa;
            font-size: 0.72rem;
            font-weight: 700;
            padding: 0.25rem 0.8rem;
            border-radius: 999px;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        }

        /* Identitas Sidebar */
        .sidebar-identity {
            padding: 0.95rem 1rem;
            background: linear-gradient(135deg, #f0fdfa 0%, #e6fffa 100%);
            border: 1px solid #99f6e4;
            border-left: 4px solid #0d9488;
            border-radius: 12px;
            margin-bottom: 1rem;
        }
        .sidebar-identity-title {
            color: #0f172a;
            font-weight: 800;
            font-size: 0.96rem;
            line-height: 1.25;
        }
        .sidebar-identity-sub {
            color: #0f766e;
            font-size: 0.76rem;
            font-weight: 700;
            margin-top: 3px;
        }

        /* Kartu Metric / KPI */
        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-top: 4px solid #0d9488;
            padding: 1rem 1.2rem;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        }
        div[data-testid="column"]:nth-child(1) div[data-testid="stMetric"] {
            border-top-color: #0284c7;
        }
        div[data-testid="column"]:nth-child(2) div[data-testid="stMetric"] {
            border-top-color: #d97706;
        }
        div[data-testid="column"]:nth-child(3) div[data-testid="stMetric"] {
            border-top-color: #4f46e5;
        }
        div[data-testid="column"]:nth-child(4) div[data-testid="stMetric"] {
            border-top-color: #059669;
        }

        /* Kartu Insiden Critical */
        .badge-critical {
            background-color: #fee2e2;
            color: #991b1b;
            border: 1px solid #fca5a5;
            padding: 3px 10px;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.74rem;
        }
        .ticket-card {
            background-color: #ffffff;
            border-left: 4px solid #dc2626;
            padding: 1rem 1.25rem;
            border-radius: 10px;
            margin-bottom: 0.8rem;
            border-top: 1px solid #e2e8f0;
            border-right: 1px solid #e2e8f0;
            border-bottom: 1px solid #e2e8f0;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        }

        /* Banner SLA */
        .sla-banner {
            background-color: #f0fdfa;
            border: 1px solid #99f6e4;
            border-left: 4px solid #0d9488;
            padding: 0.85rem 1.15rem;
            border-radius: 10px;
            color: #134e4a;
            font-size: 0.9rem;
            margin-bottom: 1.15rem;
        }

        /* Tombol Primary */
        .stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
            background-color: #0d9488;
            color: #ffffff;
            border: none;
            border-radius: 10px;
            font-weight: 600;
        }
        .stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover {
            background-color: #0f766e;
            color: #ffffff;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

DB_PATH = "tiketku_helpdesk.db"


# ==============================================================================
# INISIALISASI & FUNGSI DATABASE SQLITE
# ==============================================================================
def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_code TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            reporter_name TEXT NOT NULL,
            department TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL,
            assigned_to TEXT DEFAULT 'Belum Ditugaskan',
            description TEXT NOT NULL,
            resolution_note TEXT DEFAULT '-',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM tickets")
    count = cursor.fetchone()[0]
    if count == 0:
        seed_data(conn)
    conn.close()


def seed_data(conn):
    now = datetime.now()
    sample_tickets = [
        (
            "TKT-2026-0001",
            "Server Lokal Lab Jaringan Tidak Dapat Di-Ping",
            "Andi Pratama",
            "D4 Manajemen Informatika",
            "Jaringan",
            "Critical",
            "In Progress",
            "Idzam (Lead Network)",
            "Koneksi ke server praktikum 192.168.10.2 terputus sejak pukul 08.00 WIB. Switch utama menunjukkan lampu indikator berkedip cepat.",
            "Sedang dilakukan pengecekan kabel patch cord dan konfigurasi VLAN pada MikroTik.",
            (now - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M"),
            (now - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M"),
        ),
        (
            "TKT-2026-0002",
            "Reset Password Akun SSO Akademik Dosen",
            "Dr. Rina Marlina",
            "Fakultas Vokasi",
            "Akun & Akses",
            "High",
            "Resolved",
            "Amel (Service Desk)",
            "Tidak bisa login ke portal akademik setelah penggantian perangkat laptop baru.",
            "Password berhasil di-reset melalui panel admin LDAP dan verifikasi dua langkah telah diaktifkan ulang.",
            (now - timedelta(days=1, hours=4)).strftime("%Y-%m-%d %H:%M"),
            (now - timedelta(days=1, hours=2)).strftime("%Y-%m-%d %H:%M"),
        ),
        (
            "TKT-2026-0003",
            "Proyektor Ruang Kuliah B-204 Tidak Menampilkan Gambar",
            "Dimas Saputra",
            "D4 Manajemen Informatika",
            "Hardware",
            "Medium",
            "Open",
            "Belum Ditugaskan",
            "Kabel HDMI sudah terpasang ke laptop, tetapi proyektor hanya menampilkan layar biru (No Signal).",
            "-",
            (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M"),
            (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M"),
        ),
        (
            "TKT-2026-0004",
            "Error MariaDB / MySQL Tidak Mau Start di XAMPP",
            "Siti Aisyah",
            "D4 Manajemen Informatika",
            "Software",
            "Medium",
            "Resolved",
            "Nanda (Database & Support)",
            "Muncul pesan 'Error: MySQL shutdown unexpectedly' saat menjalankan praktikum Basis Data.",
            "Dilakukan backup folder data lama dan restore dari folder mysql/backup. Service kembali normal.",
            (now - timedelta(days=2)).strftime("%Y-%m-%d %H:%M"),
            (now - timedelta(days=1, hours=20)).strftime("%Y-%m-%d %H:%M"),
        ),
        (
            "TKT-2026-0005",
            "Wi-Fi Gedung Vokasi Sering Putus-Nyambung",
            "Budi Santoso",
            "Administrasi Umum",
            "Jaringan",
            "High",
            "In Progress",
            "Aurel (SysAdmin)",
            "Sinyal Access Point lantai 2 penuh tetapi tidak ada akses internet (DNS Probe Finished No Internet).",
            "Terdeteksi konflik IP DHCP pool. Sedang dilakukan pembagian ulang subnet.",
            (now - timedelta(hours=5)).strftime("%Y-%m-%d %H:%M"),
            (now - timedelta(minutes=45)).strftime("%Y-%m-%d %H:%M"),
        ),
        (
            "TKT-2026-0006",
            "Permintaan Instalasi Python & Streamlit di PC Lab",
            "Fajar Nugroho",
            "Lab Komputer & Jaringan",
            "Software",
            "Low",
            "Closed",
            "Amel (Service Desk)",
            "Membutuhkan environment Python, Streamlit, dan VS Code untuk praktikum pemrograman aplikasi.",
            "Instalasi selesai pada seluruh unit PC di Lab dan sudah diuji coba.",
            (now - timedelta(days=4)).strftime("%Y-%m-%d %H:%M"),
            (now - timedelta(days=3)).strftime("%Y-%m-%d %H:%M"),
        ),
        (
            "TKT-2026-0007",
            "Printer Administrasi Paper Jam Terus-Menerus",
            "Ratna Dewi",
            "Biro Keuangan",
            "Hardware",
            "High",
            "Open",
            "Belum Ditugaskan",
            "Setiap mencetak dokumen lebih dari 3 lembar, kertas tersangkut di roller bagian belakang.",
            "-",
            (now - timedelta(minutes=50)).strftime("%Y-%m-%d %H:%M"),
            (now - timedelta(minutes=50)).strftime("%Y-%m-%d %H:%M"),
        ),
        (
            "TKT-2026-0008",
            "Akses Folder Sharing Samba Departemen Ditolak",
            "Hendra Wijaya",
            "Perpustakaan Pusat",
            "Akun & Akses",
            "Medium",
            "Closed",
            "Idzam (Lead Network)",
            "Muncul notifikasi 'Access Denied' saat membuka direktori arsip digital di server lokal.",
            "Hak akses user ditambahkan ke grup smb_staff dan permission direktori disesuaikan.",
            (now - timedelta(days=3, hours=2)).strftime("%Y-%m-%d %H:%M"),
            (now - timedelta(days=3)).strftime("%Y-%m-%d %H:%M"),
        ),
    ]

    cursor = conn.cursor()
    cursor.executemany(
        """
        INSERT INTO tickets (
            ticket_code, title, reporter_name, department, category,
            priority, status, assigned_to, description, resolution_note,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        sample_tickets,
    )
    conn.commit()


def generate_ticket_code(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT MAX(id) FROM tickets")
    max_id = cursor.fetchone()[0] or 0
    year = datetime.now().year
    return f"TKT-{year}-{max_id + 1:04d}"


def fetch_all_tickets():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM tickets ORDER BY id DESC", conn)
    conn.close()
    return df


def create_ticket(title, reporter_name, department, category, priority, description):
    conn = get_connection()
    ticket_code = generate_ticket_code(conn)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO tickets (
            ticket_code, title, reporter_name, department, category,
            priority, status, assigned_to, description, resolution_note,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, 'Open', 'Belum Ditugaskan', ?, '-', ?, ?)
        """,
        (
            ticket_code,
            title,
            reporter_name,
            department,
            category,
            priority,
            description,
            now_str,
            now_str,
        ),
    )
    conn.commit()
    conn.close()
    return ticket_code


def update_ticket(ticket_id, status, priority, assigned_to, resolution_note):
    conn = get_connection()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE tickets
        SET status = ?, priority = ?, assigned_to = ?, resolution_note = ?, updated_at = ?
        WHERE id = ?
        """,
        (status, priority, assigned_to, resolution_note, now_str, ticket_id),
    )
    conn.commit()
    conn.close()


def delete_ticket(ticket_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,))
    conn.commit()
    conn.close()


# ==============================================================================
# INISIALISASI DATABASE
# ==============================================================================
init_db()

# ==============================================================================
# HEADER UTAMA (IDENTITAS D4 MANAJEMEN INFORMATIKA)
# ==============================================================================
st.markdown(
    """
    <div class="main-header">
        <span class="prodi-pill">PRODI D4 MANAJEMEN INFORMATIKA • IT SERVICE PORTAL</span>
        <h1 class="header-title">TiketKu — IT HelpDesk &amp; Incident Management</h1>
        <p class="header-subtitle">Sistem Terpadu Pelaporan Kendala Teknis, Pemantauan SLA, dan Dokumentasi Penyelesaian Insiden</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# SIDEBAR NAVIGASI (IDENTITAS D4 MANAJEMEN INFORMATIKA)
# ==============================================================================
ANGGOTA_KELOMPOK = [
    {"nama": "Idzam", "peran": "Project Lead & Lead Network"},
    {"nama": "Aurel", "peran": "System Admin & Infrastructure"},
    {"nama": "Amel", "peran": "UI/UX & Service Desk"},
    {"nama": "Nanda", "peran": "Database & Reporting"},
]

with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-identity">
            <div class="sidebar-identity-title">D4 Manajemen Informatika</div>
            <div class="sidebar-identity-sub">TiketKu IT HelpDesk System</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Navigasi Sistem")
    menu = st.radio(
        "Pilih Halaman:",
        [
            "📊 Dashboard Monitoring",
            "➕ Buat Tiket Baru",
            "🗂️ Kelola & Tangani Tiket",
            "📑 Audit Log & Laporan",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    df_sidebar = fetch_all_tickets()
    open_count = len(df_sidebar[df_sidebar["status"].isin(["Open", "In Progress"])])
    critical_count = len(
        df_sidebar[
            (df_sidebar["priority"] == "Critical")
            & (df_sidebar["status"].isin(["Open", "In Progress"]))
        ]
    )
    st.markdown("#### Ringkasan Cepat")
    st.info(f"**Tiket Aktif:** {open_count} tiket")
    if critical_count > 0:
        st.error(f"**Perlu Segera (Critical):** {critical_count} tiket")
    else:
        st.success("**Status Kritis:** Aman (0 tiket)")

    st.markdown("---")
    with st.expander("👥 Anggota Kelompok (4 Orang)", expanded=True):
        for anggota in ANGGOTA_KELOMPOK:
            st.markdown(f"**{anggota['nama']}** — {anggota['peran']}")

    st.caption("© 2026 D4 Manajemen Informatika • Streamlit + SQLite")


# ==============================================================================
# HALAMAN 1: DASHBOARD MONITORING
# ==============================================================================
if menu == "📊 Dashboard Monitoring":
    df = fetch_all_tickets()

    if not df.empty:
        belum_ditugaskan = len(
            df[
                (df["status"].isin(["Open", "In Progress"]))
                & (df["assigned_to"] == "Belum Ditugaskan")
            ]
        )
        st.markdown(
            f"""
            <div class="sla-banner">
                <strong>ℹ️ Pemantauan SLA & Antrean Tim:</strong> Terdapat <b>{belum_ditugaskan}</b> tiket aktif yang belum memiliki PIC teknisi. Segera tugaskan ke <b>Idzam</b>, <b>Aurel</b>, <b>Amel</b>, atau <b>Nanda</b> melalui menu <i>Kelola & Tangani Tiket</i>.
            </div>
            """,
            unsafe_allow_html=True,
        )

    total_tickets = len(df)
    open_tickets = len(df[df["status"] == "Open"])
    in_progress_tickets = len(df[df["status"] == "In Progress"])
    resolved_tickets = len(df[df["status"].isin(["Resolved", "Closed"])])
    resolution_rate = (
        round((resolved_tickets / total_tickets) * 100, 1) if total_tickets > 0 else 0
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Semua Tiket", f"{total_tickets}", "Seluruh rekaman")
    col2.metric("Menunggu (Open)", f"{open_tickets}", "Belum ditangani", delta_color="inverse")
    col3.metric("Sedang Diproses", f"{in_progress_tickets}", "Dalam penanganan")
    col4.metric("Tingkat Penyelesaian", f"{resolution_rate}%", f"{resolved_tickets} tiket selesai")

    st.markdown("---")

    critical_active = df[
        (df["priority"] == "Critical") & (df["status"].isin(["Open", "In Progress"]))
    ]
    if not critical_active.empty:
        st.warning(
            f"⚠️ **Perhatian:** Terdapat **{len(critical_active)} insiden prioritas CRITICAL** yang masih aktif dan memerlukan penanganan prioritas utama!"
        )
        for _, row in critical_active.iterrows():
            st.markdown(
                f"""
                <div class="ticket-card">
                    <strong>[{row['ticket_code']}] {row['title']}</strong>
                    <span class="badge-critical" style="float:right;">CRITICAL • {row['status']}</span><br>
                    <small style="color:#475569;">Pelapor: {row['reporter_name']} ({row['department']}) | Teknisi: <b>{row['assigned_to']}</b> | Dibuat: {row['created_at']}</small>
                </div>
                """,
                unsafe_allow_html=True,
            )

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("📌 Distribusi Tiket per Kategori")
        if not df.empty:
            cat_counts = df["category"].value_counts()
            st.bar_chart(cat_counts, color="#0d9488")
        else:
            st.info("Belum ada data tiket.")

    with chart_col2:
        st.subheader("🚦 Distribusi Berdasarkan Prioritas")
        if not df.empty:
            prio_order = ["Critical", "High", "Medium", "Low"]
            prio_counts = (
                df["priority"].value_counts().reindex(prio_order).fillna(0)
            )
            st.bar_chart(prio_counts, color="#334155")
        else:
            st.info("Belum ada data tiket.")

    st.subheader("🕒 5 Tiket Terbaru Masuk")
    if not df.empty:
        st.dataframe(
            df[
                [
                    "ticket_code",
                    "title",
                    "category",
                    "priority",
                    "status",
                    "assigned_to",
                    "created_at",
                ]
            ].head(5),
            use_container_width=True,
            hide_index=True,
        )


# ==============================================================================
# HALAMAN 2: BUAT TIKET BARU
# ==============================================================================
elif menu == "➕ Buat Tiket Baru":
    st.subheader("📝 Formulir Pengajuan Tiket Kendala IT")
    st.write(
        "Silakan isi detail kendala teknis secara lengkap agar tim IT D4 Manajemen Informatika dapat segera menindaklanjuti."
    )

    with st.form("form_tiket_baru", clear_on_submit=True):
        col_a, col_b = st.columns(2)
        with col_a:
            reporter_name = st.text_input(
                "Nama Lengkap Pelapor *", placeholder="Contoh: Idzam / Aurel / Amel / Nanda"
            )
            department = st.selectbox(
                "Unit / Departemen / Prodi *",
                [
                    "D4 Manajemen Informatika",
                    "Lab Komputer & Jaringan",
                    "Fakultas Vokasi",
                    "Administrasi Umum",
                    "Biro Keuangan",
                    "Perpustakaan Pusat",
                ],
            )
            category = st.selectbox(
                "Kategori Kendala *",
                ["Jaringan", "Hardware", "Software", "Akun & Akses"],
            )

        with col_b:
            title = st.text_input(
                "Judul Singkat Kendala *",
                placeholder="Contoh: Koneksi Wi-Fi Lab 2 Terputus",
            )
            priority = st.select_slider(
                "Tingkat Urgensi (Prioritas) *",
                options=["Low", "Medium", "High", "Critical"],
                value="Medium",
            )
            st.info(
                "**Panduan Prioritas:**\n"
                "- **Low:** Permintaan instalasi/bantuan ringan\n"
                "- **Medium:** Kendala individu, masih ada alternatif\n"
                "- **High:** Menghambat pekerjaan utama unit\n"
                "- **Critical:** Server/jaringan utama lumpuh total"
            )

        description = st.text_area(
            "Deskripsi Detail & Kronologi Kendala *",
            height=130,
            placeholder="Jelaskan lokasi perangkat, pesan error yang muncul, dan sejak kapan kendala terjadi...",
        )

        submitted = st.form_submit_button("🚀 Kirim Tiket Sekarang", type="primary")

        if submitted:
            if not reporter_name.strip() or not title.strip() or not description.strip():
                st.error("❌ Mohon lengkapi semua kolom wajib bertanda bintang (*).")
            else:
                new_code = create_ticket(
                    title.strip(),
                    reporter_name.strip(),
                    department,
                    category,
                    priority,
                    description.strip(),
                )
                st.success(
                    f"✅ Tiket berhasil dibuat dengan nomor referensi **{new_code}**! Tim IT akan segera menindaklanjuti laporan Anda."
                )


# ==============================================================================
# HALAMAN 3: KELOLA & TANGANI TIKET
# ==============================================================================
elif menu == "🗂️ Kelola & Tangani Tiket":
    st.subheader("🔧 Manajemen & Pembaruan Status Tiket")
    df = fetch_all_tickets()

    if df.empty:
        st.info("Belum ada tiket yang tercatat di sistem.")
    else:
        f_col1, f_col2, f_col3 = st.columns(3)
        with f_col1:
            filter_status = st.multiselect(
                "Filter Status:",
                options=["Open", "In Progress", "Resolved", "Closed"],
                default=["Open", "In Progress", "Resolved", "Closed"],
            )
        with f_col2:
            filter_category = st.multiselect(
                "Filter Kategori:",
                options=["Jaringan", "Hardware", "Software", "Akun & Akses"],
                default=["Jaringan", "Hardware", "Software", "Akun & Akses"],
            )
        with f_col3:
            search_query = st.text_input(
                "Cari Kode / Judul / Pelapor:", placeholder="Ketik kata kunci..."
            )

        filtered_df = df[
            (df["status"].isin(filter_status))
            & (df["category"].isin(filter_category))
        ]
        if search_query.strip():
            q = search_query.strip().lower()
            filtered_df = filtered_df[
                filtered_df["ticket_code"].str.lower().str.contains(q)
                | filtered_df["title"].str.lower().str.contains(q)
                | filtered_df["reporter_name"].str.lower().str.contains(q)
            ]

        st.dataframe(
            filtered_df[
                [
                    "ticket_code",
                    "title",
                    "reporter_name",
                    "department",
                    "category",
                    "priority",
                    "status",
                    "assigned_to",
                    "updated_at",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("---")
        st.subheader("✏️ Update Penanganan / Resolution Log")

        ticket_options = {
            f"{row['ticket_code']} — {row['title']} ({row['status']})": row["id"]
            for _, row in filtered_df.iterrows()
        }

        if not ticket_options:
            st.warning("Tidak ada tiket yang cocok dengan filter saat ini.")
        else:
            selected_label = st.selectbox(
                "Pilih Tiket yang Akan Diproses:", list(ticket_options.keys())
            )
            selected_id = ticket_options[selected_label]
            ticket_row = df[df["id"] == selected_id].iloc[0]

            with st.expander("📄 Lihat Detail Laporan Lengkap", expanded=True):
                d1, d2, d3 = st.columns(3)
                d1.write(f"**Pelapor:** {ticket_row['reporter_name']}")
                d2.write(f"**Departemen:** {ticket_row['department']}")
                d3.write(f"**Dibuat pada:** {ticket_row['created_at']}")
                st.markdown(f"**Deskripsi Masalah:**\n> {ticket_row['description']}")

            with st.form("form_update_tiket"):
                u1, u2, u3 = st.columns(3)
                status_list = ["Open", "In Progress", "Resolved", "Closed"]
                prio_list = ["Low", "Medium", "High", "Critical"]
                tech_list = [
                    "Belum Ditugaskan",
                    "Idzam (Lead Network)",
                    "Aurel (SysAdmin)",
                    "Amel (Service Desk)",
                    "Nanda (Database & Support)",
                    "Tim Infrastruktur IT",
                ]

                with u1:
                    new_status = st.selectbox(
                        "Update Status:",
                        status_list,
                        index=status_list.index(ticket_row["status"]),
                    )
                with u2:
                    new_priority = st.selectbox(
                        "Tingkat Prioritas:",
                        prio_list,
                        index=prio_list.index(ticket_row["priority"]),
                    )
                with u3:
                    current_tech = (
                        ticket_row["assigned_to"]
                        if ticket_row["assigned_to"] in tech_list
                        else "Belum Ditugaskan"
                    )
                    new_tech = st.selectbox(
                        "Teknisi / PIC Penanggung Jawab:",
                        tech_list,
                        index=tech_list.index(current_tech),
                    )

                new_resolution = st.text_area(
                    "Catatan Tindakan / Resolution Log:",
                    value=""
                    if ticket_row["resolution_note"] == "-"
                    else ticket_row["resolution_note"],
                    height=110,
                    placeholder="Tuliskan langkah perbaikan yang sudah dilakukan atau solusi akhir...",
                )

                btn_col1, btn_col2 = st.columns([3, 1])
                with btn_col1:
                    save_btn = st.form_submit_button(
                        "💾 Simpan Perubahan Tiket", type="primary"
                    )
                with btn_col2:
                    delete_btn = st.form_submit_button("🗑️ Hapus Tiket")

                if save_btn:
                    final_note = new_resolution.strip() if new_resolution.strip() else "-"
                    update_ticket(
                        int(selected_id),
                        new_status,
                        new_priority,
                        new_tech,
                        final_note,
                    )
                    st.success(
                        f"✅ Tiket **{ticket_row['ticket_code']}** berhasil diperbarui!"
                    )
                    st.rerun()

                if delete_btn:
                    delete_ticket(int(selected_id))
                    st.warning(
                        f"🗑️ Tiket **{ticket_row['ticket_code']}** telah dihapus dari database."
                    )
                    st.rerun()

        aktif_df = df[df["status"].isin(["Open", "In Progress"])].copy()
        if not aktif_df.empty:
            st.markdown("---")
            st.subheader("⏱️ Indikator Usia / Durasi Tiket Aktif (SLA Monitor)")
            now_dt = datetime.now()
            sla_rows = []
            for _, r in aktif_df.iterrows():
                try:
                    created_dt = datetime.strptime(r["created_at"], "%Y-%m-%d %H:%M")
                    selisih = now_dt - created_dt
                    jam = int(selisih.total_seconds() // 3600)
                    menit = int((selisih.total_seconds() % 3600) // 60)
                    durasi_str = f"{jam} jam {menit} menit"
                except Exception:
                    durasi_str = "-"
                sla_rows.append(
                    {
                        "Kode Tiket": r["ticket_code"],
                        "Judul Kendala": r["title"],
                        "Prioritas": r["priority"],
                        "Status": r["status"],
                        "PIC Teknisi": r["assigned_to"],
                        "Durasi Terbuka": durasi_str,
                    }
                )
            st.dataframe(pd.DataFrame(sla_rows), use_container_width=True, hide_index=True)


# ==============================================================================
# HALAMAN 4: AUDIT LOG & LAPORAN CSV
# ==============================================================================
elif menu == "📑 Audit Log & Laporan":
    st.subheader("📑 Rekapitulasi Audit Log & Ekspor Laporan")
    df = fetch_all_tickets()

    if df.empty:
        st.info("Belum ada data untuk diekspor.")
    else:
        col_r1, col_r2 = st.columns([3, 1])
        with col_r1:
            st.write(
                "Seluruh riwayat tiket, teknisi yang menangani, serta catatan penyelesaian (*resolution log*) tersedia untuk diunduh sebagai dokumentasi evaluasi IT."
            )
        with col_r2:
            csv_data = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Download Laporan CSV",
                data=csv_data,
                file_name=f"laporan_helpdesk_it_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                type="primary",
            )

        st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("👥 Rekap Penanganan Tiket per Anggota Kelompok")
        rekap_rows = []
        for anggota in ANGGOTA_KELOMPOK:
            nama = anggota["nama"]
            cocok = df[df["assigned_to"].str.contains(nama, case=False, na=False)]
            aktif = len(cocok[cocok["status"].isin(["Open", "In Progress"])])
            selesai = len(cocok[cocok["status"].isin(["Resolved", "Closed"])])
            rekap_rows.append(
                {
                    "Anggota": nama,
                    "Peran": anggota["peran"],
                    "Tiket Aktif": aktif,
                    "Tiket Selesai": selesai,
                    "Total Ditangani": len(cocok),
                }
            )
        st.dataframe(pd.DataFrame(rekap_rows), use_container_width=True, hide_index=True)

        st.markdown("---")
        rep_col1, rep_col2 = st.columns(2)
        with rep_col1:
            st.subheader("🏢 Distribusi Tiket per Departemen")
            dept_counts = df["department"].value_counts()
            st.bar_chart(dept_counts, color="#0d9488")
        with rep_col2:
            st.subheader("📈 Ringkasan Status Tiket")
            status_counts = df["status"].value_counts()
            st.bar_chart(status_counts, color="#334155")