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
    .header-box {
        background: linear-gradient(135deg, #1e3a8a, #2563eb);
        padding: 22px 26px;
        border-radius: 12px;
        color: white;
        margin-bottom: 20px;
    }
    .header-box h1 {
        margin: 0 0 6px 0;
        font-size: 24px;
        color: white;
    }
    .header-box p {
        margin: 0;
        font-size: 13px;
        opacity: 0.9;
    }
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 5px solid #2563eb;
        padding: 14px 18px;
        border-radius: 10px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }
</style>
""", unsafe_allow_html=True)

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
    <h1>Dashboard Descriptive Analytics: Kondisi Mesin Industri (IoT)</h1>
    <p>Sumber Data Live: PySpark ETL & Cloud Storage MongoDB Atlas (Dataset AI4I 2020)</p>
</div>
""", unsafe_allow_html=True)

# 4. Sidebar Filter Interaktif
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
        color_discrete_map={"Normal": "#2563eb", "Rusak": "#dc2626"},
        hole=0.45
    )
    fig_pie.update_traces(textposition="inside", textinfo="percent+label")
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
        color_discrete_sequence=["#dc2626"]
    )
    fig_bar.update_traces(textposition="outside")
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
        color_discrete_map={"Normal": "#1d4ed8", "Rusak": "#f59e0b"},
        labels={"status_mesin": "Status Mesin", "torque_nm": "Rata-Rata Torsi (Nm)"}
    )
    fig_torsi.update_traces(textposition="outside")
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
        color_discrete_map={"Normal": "#3b82f6", "Rusak": "#dc2626"},
        labels={"rotational_speed_rpm": "Kecepatan Putaran (RPM)", "torque_nm": "Torsi (Nm)", "status_mesin": "Status"},
        opacity=0.65
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# 8. Tabel Monitoring Log Sensor
st.subheader("Top 15 Log Mesin dengan Beban Torsi Tertinggi (Hasil Filter)")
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