# Responsi 1 Praktikum Kecerdasan Buatan

*   **Nama:** ASTRIA DINA FITRI
*   **NIM:** H1D024004
*   **Shift Awal:** G
*   **Shift Baru:** D

---

## 🚗 Smart Vehicle Maintenance Assistant
Sistem ini adalah aplikasi berbasis kecerdasan buatan (AI) yang dirancang untuk membantu pemilik kendaraan (Mobil & Motor) dalam melakukan perawatan mandiri. Aplikasi ini menggabungkan dua metode AI yang berbeda untuk memberikan hasil yang komprehensif.

### Fungsi Utama:
1.  **Diagnosa Kerusakan (Sistem Pakar):** Menggunakan metode **Forward Chaining** untuk mendeteksi potensi kerusakan pada kendaraan berdasarkan gejala-gejala yang dipilih oleh pengguna.
2.  **Prediksi Umur Oli (Logika Fuzzy):** Menggunakan metode **Logika Fuzzy** untuk memperkirakan sisa umur pemakaian oli mesin berdasarkan jarak tempuh dan kondisi kemacetan jalan.

---

## 📁 Struktur Folder dan File
Berikut adalah struktur direktori proyek ini:
```text
smart_vehicle_app/
├── data/
│   └── knowledge_base.json      # Database gejala, diagnosa, dan solusi (JSON)
├── modules/
│   ├── fuzzy.py                 # Logika Fuzzy untuk perhitungan umur oli
│   └── sispak.py                # Logika Sistem Pakar (Forward Chaining)
├── screenshot/
│   ├── ContohDiagnosaKerusakan.png
│   └── ContohPrediksiUmurOli.jpg
├── .gitignore                   
├── main.py                      # File utama aplikasi (Streamlit UI)
└── requirements.txt             # Daftar library yang dibutuhkan
```

---

## 🛠️ Teknologi yang Digunakan
Sistem ini dibangun menggunakan beberapa teknologi utama:

1.  **Python**: Bahasa pemrograman utama untuk logika bisnis dan pemrosesan data.
2.  **Streamlit**: Framework untuk membuat antarmuka web (UI) secara cepat dan interaktif.
3.  **Scikit-Fuzzy**: Library khusus untuk mengimplementasikan algoritma Logika Fuzzy.
4.  **Matplotlib**: Digunakan untuk memvisualisasikan grafik *membership function* pada logika fuzzy.
5.  **JSON**: Digunakan sebagai penyimpanan database ringan (*Knowledge Base*) untuk sistem pakar.
6.  **NumPy & Pandas**: Digunakan untuk pengolahan data numerik dan array.

---

## 🚀 Cara Menjalankan Program
Ikuti langkah-langkah berikut untuk menjalankan aplikasi di komputer Anda:

1.  **Persiapkan Environment:**
    Pastikan Python sudah terinstal, lalu instal library yang dibutuhkan:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Jalankan Aplikasi:**
    Buka terminal di folder proyek, lalu ketik perintah:
    ```bash
    streamlit run main.py
    ```

3.  **Akses Browser:**
    Aplikasi akan terbuka otomatis di browser Anda (biasanya di `http://localhost:8501`).

---

## 📸 Tampilan Contoh

### 1. Diagnosa Kerusakan (Sistem Pakar)
Tampilan saat pengguna memilih gejala dan sistem memberikan hasil diagnosa beserta tingkat keyakinan (*confidence*) dan solusinya.

![Diagnosa Kerusakan](screenshot/ContohDiagnosaKerusakan.png)

### 2. Prediksi Umur Oli (Logika Fuzzy)
Tampilan hasil perhitungan sisa umur oli menggunakan logika fuzzy, lengkap dengan status warna dan grafik keanggotaan.

![Prediksi Umur Oli](screenshot/ContohPrediksiUmurOli.jpg)
