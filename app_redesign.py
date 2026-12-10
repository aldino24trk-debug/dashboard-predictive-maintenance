import streamlit as st
import pandas as pd
import plotly.express as px
from pymongo import MongoClient

# 1. Konfigurasi Halaman Web
st.set_page_config(
    page_title="Dashboard Descriptive Analytics - Predictive Maintenance IoT",
    page_icon="⚙️",
    layout="wide"
)

# Styling CSS agar tampilan kartu KPI rapi seperti versi HTML
st.markdown("""
<style>
    :root {
        --ink: #172b24;
        --forest: #17382d;
        --forest-soft: #244b3d;
        --moss: #78965a;
        --lime: #c8ed78;
        --ivory: #f3f1e8;
        --paper: #fffef9;
        --muted: #78847a;
        --line: #e7e8dc;
        --coral: #df806c;
        --gold: #d4ae61;
    }

    html, body, [class*="css"] {
        font-family: Inter, "Segoe UI", sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 92% 3%, rgba(200, 237, 120, 0.12), transparent 24rem),
            var(--ivory);
        color: var(--ink);
    }

    .block-container {
        max-width: 1580px;
        padding-top: 2.1rem;
        padding-bottom: 3rem;
    }

    /* Sidebar: dark control panel */
    section[data-testid="stSidebar"] > div {
        background: linear-gradient(180deg, #142f26 0%, #1b3d31 100%);
        border-right: 1px solid rgba(255,255,255,0.07);
    }
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p {
        color: #edf1e8;
    }
    section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        color: #bdcbbd;
        font-size: 0.78rem;
        font-weight: 650;
        letter-spacing: .04em;
    }
    section[data-testid="stSidebar"] [data-baseweb="select"] > div {
        background: #244638;
        border: 1px solid rgba(220,238,211,.16);
        border-radius: 11px;
        color: #f7f8f1;
    }
    section[data-testid="stSidebar"] [data-baseweb="tag"] {
        background: #c8ed78;
        color: #203329;
        border: 0;
        border-radius: 7px;
    }
    section[data-testid="stSidebar"] [data-testid="stMultiSelect"] svg {
        fill: #eaf1df;
    }
    section[data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,.13);
    }
    .sidebar-brand {
        padding: 18px 16px 17px;
        margin: 0 0 25px 0;
        border: 1px solid rgba(226,239,215,.13);
        border-radius: 15px;
        background: rgba(255,255,255,.045);
    }
    .sidebar-brand-mark {
        display: inline-flex;
        width: 38px;
        height: 38px;
        align-items: center;
        justify-content: center;
        margin-bottom: 14px;
        border-radius: 11px;
        background: var(--lime);
        color: #17382d;
        font-size: 20px;
        font-weight: 900;
    }
    .sidebar-brand small {
        display: block;
        color: #b8cbb8;
        font-size: 9px;
        font-weight: 800;
        letter-spacing: .18em;
        text-transform: uppercase;
    }
    .sidebar-brand strong {
        display: block;
        margin-top: 5px;
        color: #fffef7;
        font-size: 17px;
        letter-spacing: -.03em;
    }
    .sidebar-brand span {
        display: block;
        margin-top: 5px;
        color: #bdcbbd;
        font-size: 11px;
    }

    /* Dashboard masthead */
    .header-box {
        position: relative;
        overflow: hidden;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 24px;
        min-height: 190px;
        padding: 30px 34px;
        margin-bottom: 24px;
        border: 1px solid rgba(255,255,255,.08);
        border-radius: 22px;
        color: #fffef7;
        background:
            radial-gradient(circle at 83% 15%, rgba(200,237,120,.18), transparent 18rem),
            linear-gradient(118deg, #142f26 0%, #1e4637 58%, #315b45 100%);
        box-shadow: 0 18px 38px rgba(27, 56, 43, .13);
    }
    .header-box:after {
        content: "";
        position: absolute;
        width: 250px;
        height: 250px;
        right: 12%;
        bottom: -190px;
        border: 1px solid rgba(200,237,120,.2);
        border-radius: 50%;
        box-shadow: 0 0 0 28px rgba(200,237,120,.035), 0 0 0 58px rgba(200,237,120,.025);
        pointer-events: none;
    }
    .header-copy { position: relative; z-index: 1; max-width: 850px; }
    .header-eyebrow {
        display: inline-block;
        margin-bottom: 13px;
        color: var(--lime);
        font-size: 10px;
        font-weight: 850;
        letter-spacing: .2em;
        text-transform: uppercase;
    }
    .header-box h1 {
        margin: 0 0 10px 0;
        color: #fffef7;
        font-size: clamp(24px, 2.3vw, 34px);
        font-weight: 760;
        line-height: 1.15;
        letter-spacing: -.045em;
    }
    .header-box p {
        margin: 0;
        color: #d2dfd2;
        font-size: 13px;
        line-height: 1.6;
    }
    .header-meta {
        position: relative;
        z-index: 1;
        flex: 0 0 auto;
        text-align: right;
    }
    .live-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 9px 13px;
        border: 1px solid rgba(200,237,120,.3);
        border-radius: 100px;
        background: rgba(200,237,120,.1);
        color: #e6f5c6;
        font-size: 9px;
        font-weight: 850;
        letter-spacing: .12em;
        white-space: nowrap;
    }
    .live-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--lime);
        box-shadow: 0 0 0 4px rgba(200,237,120,.12);
    }
    .header-index {
        margin-top: 12px;
        color: #b5c8b6;
        font-size: 11px;
        letter-spacing: .08em;
    }
    .header-index strong { color: #fffef7; }

    /* KPI metric panels */
    div[data-testid="stMetric"] {
        min-height: 130px;
        padding: 19px 21px;
        border: 1px solid #e6e8dc;
        border-top: 3px solid #8eae65;
        border-radius: 16px;
        background: var(--paper);
        box-shadow: 0 7px 18px rgba(34, 54, 40, .045);
        transition: transform .18s ease, box-shadow .18s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 24px rgba(34,54,40,.09);
    }
    div[data-testid="stMetric"] label {
        color: #718075 !important;
        font-size: 11px !important;
        font-weight: 800 !important;
        letter-spacing: .08em;
        text-transform: uppercase;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #1a3328;
        font-size: clamp(25px, 2vw, 32px);
        font-weight: 780;
        letter-spacing: -.045em;
    }
    div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
        font-size: 11px;
        font-weight: 700;
    }

    /* Section headings, charts, alerts and table */
    h1, h2, h3 { color: var(--ink); }
    h2, h3 {
        letter-spacing: -.025em;
    }
    div[data-testid="stPlotlyChart"] {
        padding: 13px 14px 5px;
        border: 1px solid #e6e8dc;
        border-radius: 17px;
        background: var(--paper);
        box-shadow: 0 7px 18px rgba(34,54,40,.045);
    }
    div[data-testid="stDataFrame"] {
        overflow: hidden;
        border: 1px solid #e3e6d9;
        border-radius: 15px;
        background: var(--paper);
        box-shadow: 0 7px 18px rgba(34,54,40,.045);
    }
    div[data-testid="stDataFrame"] [role="columnheader"] {
        background: #edf1e5;
        color: #294437;
        font-weight: 800;
    }
    div[data-testid="stAlert"] {
        border-radius: 13px;
    }
    hr {
        border: none;
        height: 1px;
        background: #dfe4d7;
        margin: 25px 0;
    }

    @media (max-width: 760px) {
        .block-container { padding: 1.1rem 1rem 2rem; }
        .header-box { align-items: flex-start; flex-direction: column; padding: 24px; }
        .header-meta { text-align: left; }
        div[data-testid="stMetric"] { min-height: 112px; padding: 15px; }
    }
</style>
""", unsafe_allow_html=True)

# Tema grafik: pengaturan visual saja, tidak mengubah data maupun perhitungannya.
def apply_chart_theme(fig):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#fffef9",
        font={"family": "Inter, Segoe UI, sans-serif", "color": "#34483b", "size": 11},
        title={"font": {"size": 14, "color": "#203b2e", "family": "Inter, Segoe UI, sans-serif"}, "x": 0.02, "xanchor": "left"},
        margin={"l": 18, "r": 18, "t": 58, "b": 28},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1, "font": {"size": 10}},
        hoverlabel={"bgcolor": "#17382d", "bordercolor": "#17382d", "font": {"color": "#fffef7", "size": 11}},
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#e3e7dc", tickfont={"color": "#718075"})
    fig.update_yaxes(showgrid=True, gridcolor="#edf0e8", zeroline=False, linecolor="#e3e7dc", tickfont={"color": "#718075"})
    return fig


# 2. Koneksi & Ambil Data Live dari MongoDB Atlas
MONGO_URI = "mongodb+srv://aldino:aldino@bigdata.bwmyuvu.mongodb.net/"
DB_NAME   = "db_predictive_maintenance"

@st.cache_data(ttl=300)
def load_data_from_mongodb():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    projection = {
        "_id": 0, "product_id": 1, "machine_type": 1, "air_temp_k": 1,
        "process_temp_k": 1, "rotational_speed_rpm": 1, "torque_nm": 1,
        "tool_wear_min": 1, "wear_category": 1, "machine_failure": 1,
        "TWF": 1, "HDF": 1, "PWF": 1, "OSF": 1, "RNF": 1, "status_mesin": 1
    }
    records = list(db["fact_sensor_clean"].find({}, projection))
    return pd.DataFrame(records)

try:
    df = load_data_from_mongodb()
except Exception as e:
    st.error(f"Gagal terhubung ke MongoDB Atlas: {e}")
    st.stop()

# 3. Header Dashboard
st.markdown("""
<div class="header-box">
    <div class="header-copy">
        <span class="header-eyebrow">Industrial intelligence / predictive maintenance</span>
        <h1>Dashboard Descriptive Analytics:<br>Kondisi Mesin Industri (IoT)</h1>
        <p>Sumber Data Live: PySpark ETL &amp; Cloud Storage MongoDB Atlas (Dataset AI4I 2020)</p>
    </div>
    <div class="header-meta">
        <div class="live-pill"><span class="live-dot"></span> CLOUD CONNECTED</div>
        <div class="header-index"><strong>IIoT</strong> &nbsp;·&nbsp; DATA OVERVIEW</div>
    </div>
</div>
""", unsafe_allow_html=True)

# 4. Sidebar Filter Interaktif
st.sidebar.markdown("""
<div class="sidebar-brand">
    <div class="sidebar-brand-mark">⌁</div>
    <small>Industrial Intelligence</small>
    <strong>Machine Monitor</strong>
    <span>Predictive maintenance · IoT analytics</span>
</div>
""", unsafe_allow_html=True)
st.sidebar.header("Filter Data Sensor")
opsi_tipe = ["L", "M", "H"]
pilih_tipe = st.sidebar.multiselect(
    "Tipe Kualitas Mesin:",
    options=opsi_tipe,
    default=opsi_tipe
)

opsi_wear = sorted(df["wear_category"].unique().tolist())
pilih_wear = st.sidebar.multiselect(
    "Kategori Keausan Alat:",
    options=opsi_wear,
    default=opsi_wear
)

df_filtered = df[
    (df["machine_type"].isin(pilih_tipe)) &
    (df["wear_category"].isin(pilih_wear))
]

if df_filtered.empty:
    st.warning("Tidak ada data yang sesuai dengan kombinasi filter. Silakan pilih minimal satu opsi pada sidebar.")
    st.stop()

# 5. Kartu KPI Utama
total_unit   = len(df_filtered)
total_rusak  = int(df_filtered["machine_failure"].sum())
total_normal = total_unit - total_rusak
persen_rusak = (total_rusak / total_unit) * 100
rata_torsi   = df_filtered["torque_nm"].mean()
rata_suhu    = df_filtered["process_temp_k"].mean()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Log Sensor", f"{total_unit:,}")
c2.metric("Mesin Kondisi Normal", f"{total_normal:,}", f"{100 - persen_rusak:.1f}% normal")
c3.metric("Mesin Mengalami Rusak", f"{total_rusak:,}", f"{persen_rusak:.2f}% rusak", delta_color="inverse")
c4.metric("Rata-Rata Torsi", f"{rata_torsi:.1f} Nm", f"Suhu Proses: {rata_suhu:.1f} K")

st.markdown("---")

# 6. Baris Grafik 1 (Proporsi Status & Jenis Kerusakan)
col1, col2 = st.columns(2)

with col1:
    fig_pie = px.pie(
        df_filtered,
        names="status_mesin",
        title="1. Proporsi Kondisi Mesin (Normal vs Rusak)",
        color="status_mesin",
        color_discrete_map={"Normal": "#91b76a", "Rusak": "#df806c"},
        hole=0.45
    )
    fig_pie.update_traces(textposition="inside", textinfo="percent+label")
    apply_chart_theme(fig_pie)
    st.plotly_chart(fig_pie, use_container_width=True)

with col2:
    jenis_df = pd.DataFrame({
        "Jenis Kerusakan": [
            "HDF (Panas Berlebih)",
            "OSF (Beban Berlebih)",
            "PWF (Kegagalan Daya)",
            "TWF (Keausan Alat)",
            "RNF (Kerusakan Acak)"
        ],
        "Jumlah Kasus": [
            int(df_filtered["HDF"].sum()),
            int(df_filtered["OSF"].sum()),
            int(df_filtered["PWF"].sum()),
            int(df_filtered["TWF"].sum()),
            int(df_filtered["RNF"].sum())
        ]
    })
    fig_bar = px.bar(
        jenis_df,
        x="Jenis Kerusakan",
        y="Jumlah Kasus",
        title="2. Distribusi Frekuensi Jenis Kegagalan Mesin",
        text="Jumlah Kasus",
        color_discrete_sequence=["#df806c"]
    )
    fig_bar.update_traces(textposition="outside")
    apply_chart_theme(fig_bar)
    st.plotly_chart(fig_bar, use_container_width=True)

# 7. Baris Grafik 2 (Perbandingan Torsi & Sebaran RPM vs Torsi)
col3, col4 = st.columns(2)

with col3:
    torsi_df = df_filtered.groupby("status_mesin", as_index=False)["torque_nm"].mean().round(2)
    fig_torsi = px.bar(
        torsi_df,
        x="status_mesin",
        y="torque_nm",
        title="3. Perbandingan Rata-Rata Torsi (Nm): Normal vs Rusak",
        text="torque_nm",
        color="status_mesin",
        color_discrete_map={"Normal": "#6f9b7d", "Rusak": "#d4ae61"},
        labels={"status_mesin": "Status Mesin", "torque_nm": "Rata-Rata Torsi (Nm)"}
    )
    fig_torsi.update_traces(textposition="outside")
    apply_chart_theme(fig_torsi)
    st.plotly_chart(fig_torsi, use_container_width=True)

with col4:
    # Optimasi rendering: tampilkan semua titik Rusak + maksimal 1.500 sampel Normal
    df_rusak_pt = df_filtered[df_filtered["machine_failure"] == 1]
    df_norm_pt  = df_filtered[df_filtered["machine_failure"] == 0]
    if len(df_norm_pt) > 1500:
        df_norm_pt = df_norm_pt.sample(n=1500, random_state=42)
    df_scatter = pd.concat([df_norm_pt, df_rusak_pt])

    fig_scatter = px.scatter(
        df_scatter,
        x="rotational_speed_rpm",
        y="torque_nm",
        color="status_mesin",
        title="4. Sebaran Sensor: Torsi (Nm) vs Kecepatan Putaran (RPM)",
        color_discrete_map={"Normal": "#91b76a", "Rusak": "#df806c"},
        labels={"rotational_speed_rpm": "Kecepatan Putaran (RPM)", "torque_nm": "Torsi (Nm)", "status_mesin": "Status"},
        opacity=0.65
    )
    apply_chart_theme(fig_scatter)
    st.plotly_chart(fig_scatter, use_container_width=True)

# 8. Tabel Monitoring Log Sensor
st.subheader("Top 15 Log Mesin dengan Beban Torsi Tertinggi (Hasil Filter)")
st.caption("Prioritas pemantauan · Diurutkan berdasarkan status kegagalan dan beban torsi")
top_df = df_filtered.sort_values(by=["machine_failure", "torque_nm"], ascending=False).head(15)
tampil_df = top_df[[
    "product_id", "machine_type", "air_temp_k", "process_temp_k",
    "rotational_speed_rpm", "torque_nm", "tool_wear_min", "wear_category", "status_mesin"
]].rename(columns={
    "product_id": "Product ID",
    "machine_type": "Tipe",
    "air_temp_k": "Suhu Udara (K)",
    "process_temp_k": "Suhu Proses (K)",
    "rotational_speed_rpm": "Kecepatan (RPM)",
    "torque_nm": "Torsi (Nm)",
    "tool_wear_min": "Keausan (mnt)",
    "wear_category": "Kategori Keausan",
    "status_mesin": "Status"
})
st.dataframe(tampil_df, use_container_width=True, hide_index=True)