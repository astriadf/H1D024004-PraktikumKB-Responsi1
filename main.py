import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
import sys

# Ambil fungsi dari file lain di folder 'modules'
from modules.sispak import ExpertSystem
from modules.fuzzy import FuzzyOilPredictor

# --- KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="Vehicle Assistant AI",
    page_icon="🚗",
    layout="wide"
)

# --- STYLE CSS (Buat mempercantik tampilan & benerin warna teks) ---
st.markdown("""
    <style>
    .main-header { font-size: 2.5rem; color: #1E88E5; text-align: center; font-weight: bold; }
    .sub-header { font-size: 1.2rem; color: #555; text-align: center; margin-bottom: 2rem; }
    
    /* Box untuk hasil diagnosa */
    .diagnosis-box { background-color: #E3F2FD; padding: 1.5rem; border-radius: 0.5rem; border-left: 5px solid #2196F3; color: #1A1A1A; margin-bottom: 1.5rem; }
    .success-box { background-color: #E8F5E9; padding: 1rem; border-radius: 0.5rem; border-left: 5px solid #4CAF50; color: #1A1A1A; margin-bottom: 1.2rem; }
    .warning-box { background-color: #FFF3E0; padding: 1rem; border-radius: 0.5rem; border-left: 5px solid #FF9800; color: #1A1A1A; margin-bottom: 1.2rem; }
    .danger-box { background-color: #FFEBEE; padding: 1rem; border-radius: 0.5rem; border-left: 5px solid #F44336; color: #1A1A1A; margin-bottom: 1.2rem; }
    .metric-card { background-color: #f0f2f6; padding: 1rem; border-radius: 0.5rem; border-left: 5px solid #1E88E5; color: #1A1A1A; margin-bottom: 1rem; }
    </style>
""", unsafe_allow_html=True)

# --- INISIALISASI (Jalanin mesin AI-nya) ---
if 'sispak' not in st.session_state:
    # Load database penyakit kendaraan dari JSON
    path_kb = os.path.join(os.path.dirname(__file__), 'data', 'knowledge_base.json')
    st.session_state.sispak = ExpertSystem(path_kb)

if 'fuzzy' not in st.session_state:
    # Load mesin logika fuzzy buat prediksi oli
    st.session_state.fuzzy = FuzzyOilPredictor()

# --- HEADER ---
st.markdown('<div class="main-header">🚗 Smart Vehicle Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Sistem Pakar (Forward Chaining) & Prediksi Oli (Fuzzy Logic)</div>', unsafe_allow_html=True)

# --- SIDEBAR (Tempat input data user) ---
with st.sidebar:
    st.header("📊 Data Kendaraan")
    
    # 1. Pilih Jenis Kendaraan (Bisa Mobil atau Motor)
    jenis_v = st.selectbox("Jenis Kendaraan", ["Mobil", "Motor"])
    merk = st.text_input("Merk/Model", placeholder="Contoh: Honda Vario / Toyota Avanza")
    
    st.markdown("---")
    
    # 2. Data Jarak Tempuh
    km_sekarang = st.number_input("Odometer (KM) Sekarang", value=10000, step=500)
    km_oli = st.number_input("KM Terakhir Ganti Oli", value=7000, max_value=km_sekarang, step=500)
    jarak_oli = km_sekarang - km_oli
    
    st.info(f"Oli sudah dipakai: **{jarak_oli:,} KM**")
    
    st.markdown("---")
    
    # 3. Kondisi Jalan (Input buat Fuzzy Logic)
    kondisi_jalan = st.slider("Kondisi Jalan (1=Lancar, 10=Macet)", 1, 10, 5)
    if kondisi_jalan <= 3: st.success("Jalanan Lancar")
    elif kondisi_jalan <= 7: st.warning("Jalanan Normal")
    else: st.error("Jalanan Macet Parah")

# --- KONTEN UTAMA (TABS) ---
tab1, tab2 = st.tabs(["🔍 Diagnosa Kerusakan", "⚙️ Prediksi Umur Oli"])

# TAB 1: SISTEM PAKAR
with tab1:
    st.header(f"🔍 Diagnosa Kerusakan {jenis_v}")
    
    # Kita filter gejala yang muncul biar gak campur aduk antara mobil dan motor
    # Kita ambil rules yang sesuai sama jenis kendaraan atau yang bersifat 'Umum'
    gejala_tersedia = []
    for r in st.session_state.sispak.rules:
        if r['jenis'] == jenis_v or r['jenis'] == "Umum":
            gejala_tersedia.extend(r['gejala'])
    
    # Hilangkan duplikat dan urutkan abjad
    gejala_tersedia = sorted(list(set(gejala_tersedia)))
    
    gejala_pilihan = st.multiselect(f"Pilih gejala {jenis_v} yang dirasakan:", gejala_tersedia)
    
    if st.button("Jalankan Diagnosa", type="primary"):
        if not gejala_pilihan:
            st.warning("Pilih dulu gejalanya!")
        else:
            # Panggil fungsi diagnose di sispak.py dengan filter jenis kendaraan
            hasil = st.session_state.sispak.diagnose(gejala_pilihan, jenis_v)
            
            if hasil:
                for h in hasil:
                    # Pilih warna box berdasarkan tingkat keparahan
                    warna = "danger-box" if h['tingkat_keparahan'] == "Tinggi" else "warning-box"
                    st.markdown(f"""
                        <div class='{warna}'>
                            <h4>📌 Hasil: {h['diagnosa']} ({h['confidence']}%)</h4>
                            <p><b>Solusi:</b> {h['solusi']}</p>
                            <small>Gejala cocok: {', '.join(h['gejala_cocok'])}</small>
                        </div><br>
                    """, unsafe_allow_html=True)
            else:
                st.info("Tidak ada kerusakan yang cocok dengan gejala tersebut.")

# TAB 2: FUZZY LOGIC
with tab2:
    st.header("⚙️ Prediksi Sisa Umur Oli")
    
    if st.button("Hitung Prediksi Oli", type="primary"):
        # Hitung pake mesin fuzzy di fuzzy.py
        p = st.session_state.fuzzy.predict(jarak_oli, kondisi_jalan)
        color = p['warna_status']
        
        # Bikin layout dua kolom (Kiri: Info, Kanan: Visual Bola Status)
        c1, c2 = st.columns([2, 1])
        
        with c1:
            st.markdown(f"""
<div style='min-height: 320px; display: flex; flex-direction: column; justify-content: space-between; margin-bottom: 20px;'>
<h3 style='margin-bottom: 15px;'>📊 Hasil Analisis</h3>
<div style="background-color: #f0f2f6; border-radius: 10px; padding: 15px; margin-bottom: 15px;">
<div style="background-color: #ddd; border-radius: 8px; overflow: hidden; height: 35px;">
<div style="background-color: {color}; width: {p['sisa_umur_persen']}%; height: 100%; text-align: center; line-height: 35px; color: white; font-weight: bold;">
{p['sisa_umur_persen']}%
</div>
</div>
</div>
<div class='metric-card' style='flex-grow: 1; border-left: 5px solid {color}; background-color: #f0f2f6; padding: 15px; margin-top: 5px;'>
<h4 style='margin:0;'>Status: {p['status']}</h4>
<p style='margin: 10px 0;'><strong>Sisa KM:</strong> ±{p['km_tersisa']:,} KM lagi</p>
<p style='font-size: 0.95rem; line-height: 1.4;'>{p['rekomendasi']}</p>
</div>
</div>
""", unsafe_allow_html=True)

        with c2:
            # Emoji/Bola status yang gede biar menarik
            emoji = {"Sangat Baik": "🟢", "Baik": "🟢", "Sedang": "🟡", "Rendah": "🟠", "Kritis": "🔴"}
            st.markdown(f"""
                <div style='text-align: center; padding: 2rem; background-color: {color}; color: white; border-radius: 10px; min-height: 320px; display: flex; flex-direction: column; justify-content: center; align-items: center; margin-bottom: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);'>
                    <div style='font-size: 5rem; margin-bottom: 10px;'>{emoji.get(p['status'], '⚪')}</div>
                    <div style='font-size: 2.2rem; font-weight: bold;'>{p['status']}</div>
                </div>
            """, unsafe_allow_html=True)
            
        # Tampilin grafik membership function (Fuzzifikasi)
        st.markdown("<div style='margin-top: 30px;'></div>", unsafe_allow_html=True)
        with st.expander("📈 Lihat Grafik Logika Fuzzy"):
            fig1, fig2 = st.session_state.fuzzy.visualize_membership_functions()
            st.pyplot(fig1)
            st.pyplot(fig2)
            st.info("Grafik ini menunjukkan bagaimana komputer 'berpikir' untuk menentukan status oli berdasarkan angka yang user masukkan.")