import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt
from typing import Dict, Tuple

class FuzzyOilPredictor:
    def __init__(self):
        # --- TAHAP 1: FUZZIFIKASI (Nentuin variabel apa aja yang mau kita hitung) ---
        
        # 1. Variabel Jarak Tempuh (KM): dari 0 sampai 10.000 KM
        self.jarak_tempuh = ctrl.Antecedent(np.arange(0, 10001, 100), 'jarak_tempuh')
        
        # 2. Variabel Kondisi Jalan: dari skala 1 sampai 10 (1=lancar banget, 10=macet parah)
        self.kondisi_jalan = ctrl.Antecedent(np.arange(0, 11, 1), 'kondisi_jalan')
        
        # 3. Variabel Output (Hasilnya): Sisa Umur Oli dakam persen (0% sampai 100%)
        self.sisa_umur = ctrl.Consequent(np.arange(0, 101, 1), 'sisa_umur')
        
        # --- TAHAP 2: Bikin Membership Function (Grafik naik-turunnya nilai fuzzy) ---
        
        # Grafik buat Jarak Tempuh
        self.jarak_tempuh['baru'] = fuzz.trapmf(self.jarak_tempuh.universe, [0, 0, 1000, 2500])
        self.jarak_tempuh['sedang'] = fuzz.trimf(self.jarak_tempuh.universe, [2000, 5000, 7000])
        self.jarak_tempuh['lama'] = fuzz.trapmf(self.jarak_tempuh.universe, [6000, 8000, 10000, 10000])
        
        # Grafik buat Kondisi Jalan
        self.kondisi_jalan['lancar'] = fuzz.trapmf(self.kondisi_jalan.universe, [0, 0, 2, 4])
        self.kondisi_jalan['normal'] = fuzz.trimf(self.kondisi_jalan.universe, [3, 5, 7])
        self.kondisi_jalan['macet'] = fuzz.trapmf(self.kondisi_jalan.universe, [6, 8, 10, 10])
        
        # Grafik buat Sisa Umur Oli (Outputnya ada 5 kategori biar makin akurat)
        self.sisa_umur['kritis'] = fuzz.trapmf(self.sisa_umur.universe, [0, 0, 10, 25])
        self.sisa_umur['rendah'] = fuzz.trimf(self.sisa_umur.universe, [15, 30, 45])
        self.sisa_umur['sedang'] = fuzz.trimf(self.sisa_umur.universe, [35, 50, 65])
        self.sisa_umur['baik'] = fuzz.trimf(self.sisa_umur.universe, [55, 70, 85])
        self.sisa_umur['sangat_baik'] = fuzz.trapmf(self.sisa_umur.universe, [75, 85, 100, 100])
        
        # --- TAHAP 3: Bikin Aturan/Rules (Logika "Jika - Maka") ---
        # Contoh: Kalau KM masih dikit tapi jalanan macet, oli tetep bakal lumayan kotor (Sedang)
        rules = [
            ctrl.Rule(self.jarak_tempuh['baru'] & self.kondisi_jalan['lancar'], self.sisa_umur['sangat_baik']),
            ctrl.Rule(self.jarak_tempuh['baru'] & self.kondisi_jalan['normal'], self.sisa_umur['baik']),
            ctrl.Rule(self.jarak_tempuh['baru'] & self.kondisi_jalan['macet'], self.sisa_umur['sedang']),
            ctrl.Rule(self.jarak_tempuh['sedang'] & self.kondisi_jalan['lancar'], self.sisa_umur['baik']),
            ctrl.Rule(self.jarak_tempuh['sedang'] & self.kondisi_jalan['normal'], self.sisa_umur['sedang']),
            ctrl.Rule(self.jarak_tempuh['sedang'] & self.kondisi_jalan['macet'], self.sisa_umur['rendah']),
            ctrl.Rule(self.jarak_tempuh['lama'] & self.kondisi_jalan['lancar'], self.sisa_umur['sedang']),
            ctrl.Rule(self.jarak_tempuh['lama'] & self.kondisi_jalan['normal'], self.sisa_umur['rendah']),
            ctrl.Rule(self.jarak_tempuh['lama'] & self.kondisi_jalan['macet'], self.sisa_umur['kritis'])
        ]
        
        # Masukin semua aturan ke sistem kontrol fuzzy
        self.oil_ctrl = ctrl.ControlSystem(rules)
        self.oil_simulation = ctrl.ControlSystemSimulation(self.oil_ctrl)
    
    # Fungsi buat ngitung hasil akhirnya
    def predict(self, km_sejak_ganti: float, kondisi_jln: float) -> Dict:
        # Masukin inputan dari user (KM dan kondisi jalan)
        self.oil_simulation.input['jarak_tempuh'] = km_sejak_ganti
        self.oil_simulation.input['kondisi_jalan'] = kondisi_jln
        
        # --- TAHAP 4: DEFUZZIFIKASI (Ngitung angka pasti pake metode Centroid) ---
        self.oil_simulation.compute()
        
        # Ambil nilai akhirnya (dalam persen)
        sisa_umur_persen = self.oil_simulation.output['sisa_umur']
        
        # Kasih label (Sangat Baik/Kritis) berdasarkan angka persennya
        interpretasi = self._interpret_result(sisa_umur_persen)
        
        # Itung kasar kira-kira berapa KM lagi harus ke bengkel
        km_tersisa = max(0, (sisa_umur_persen / 100) * (7500 - km_sejak_ganti))
        
        return {
            'sisa_umur_persen': round(sisa_umur_persen, 2),
            'status': interpretasi['status'],
            'rekomendasi': interpretasi['rekomendasi'],
            'warna_status': interpretasi['warna'],
            'km_tersisa': round(km_tersisa, 0)
        }
    
    # Fungsi pembantu buat nentuin label status dan warna
    def _interpret_result(self, sisa_umur: float) -> Dict:
        if sisa_umur >= 75:
            return {'status': 'Sangat Baik', 'warna': 'green', 'rekomendasi': 'Oli masih seger banget, gaspol terus!'}
        elif sisa_umur >= 50:
            return {'status': 'Baik', 'warna': 'lightgreen', 'rekomendasi': 'Oli masih oke, jangan lupa cek rutin.'}
        elif sisa_umur >= 30:
            return {'status': 'Sedang', 'warna': 'yellow', 'rekomendasi': 'Oli udah mulai capek, nabung buat ganti oli ya.'}
        elif sisa_umur >= 15:
            return {'status': 'Rendah', 'warna': 'orange', 'rekomendasi': 'Udah waktunya ganti oli nih, jangan ditunda.'}
        else:
            return {'status': 'Kritis', 'warna': 'red', 'rekomendasi': 'BAHAYA! Langsung ke bengkel sekarang atau mesin jebol!'}

    # Fungsi buat bikin grafik membership function (biar dosen seneng pas liat presentasi)
    def visualize_membership_functions(self) -> Tuple[plt.Figure, plt.Figure]:
        # Grafik Input (Jarak & Jalan)
        fig_input, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
        ax1.plot(self.jarak_tempuh.universe, fuzz.trapmf(self.jarak_tempuh.universe, [0, 0, 1000, 2500]), 'b', label='Baru')
        ax1.plot(self.jarak_tempuh.universe, fuzz.trimf(self.jarak_tempuh.universe, [2000, 5000, 7000]), 'g', label='Sedang')
        ax1.plot(self.jarak_tempuh.universe, fuzz.trapmf(self.jarak_tempuh.universe, [6000, 8000, 10000, 10000]), 'r', label='Lama')
        ax1.set_title('Grafik Jarak Tempuh (Input 1)')
        ax1.legend()
        
        ax2.plot(self.kondisi_jalan.universe, fuzz.trapmf(self.kondisi_jalan.universe, [0, 0, 2, 4]), 'b', label='Lancar')
        ax2.plot(self.kondisi_jalan.universe, fuzz.trimf(self.kondisi_jalan.universe, [3, 5, 7]), 'g', label='Normal')
        ax2.plot(self.kondisi_jalan.universe, fuzz.trapmf(self.kondisi_jalan.universe, [6, 8, 10, 10]), 'r', label='Macet')
        ax2.set_title('Grafik Kondisi Jalan (Input 2)')
        ax2.legend()
        plt.tight_layout()
        
        # Grafik Output (Sisa Umur)
        fig_output, ax3 = plt.subplots(figsize=(10, 5))
        ax3.plot(self.sisa_umur.universe, fuzz.trapmf(self.sisa_umur.universe, [0, 0, 10, 25]), 'darkred', label='Kritis')
        ax3.plot(self.sisa_umur.universe, fuzz.trimf(self.sisa_umur.universe, [15, 30, 45]), 'orange', label='Rendah')
        ax3.plot(self.sisa_umur.universe, fuzz.trimf(self.sisa_umur.universe, [35, 50, 65]), 'yellow', label='Sedang')
        ax3.plot(self.sisa_umur.universe, fuzz.trimf(self.sisa_umur.universe, [55, 70, 85]), 'lightgreen', label='Baik')
        ax3.plot(self.sisa_umur.universe, fuzz.trapmf(self.sisa_umur.universe, [75, 85, 100, 100]), 'green', label='Sangat Baik')
        ax3.set_title('Grafik Sisa Umur Oli (Output)')
        ax3.legend()
        
        return fig_input, fig_output