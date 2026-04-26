import json
from typing import List, Dict

class ExpertSystem:
    # 1. Ini fungsi yang pertama kali jalan pas aplikasi dibuka
    def __init__(self, knowledge_base_path: str):
        # Buka file database (JSON) yang isinya kumpulan aturan diagnosa
        with open(knowledge_base_path, 'r', encoding='utf-8') as file:
            self.kb = json.load(file)
        
        # Simpan aturan-aturan (rules) ke dalam variabel biar gampang dipanggil
        self.rules = self.kb['rules']
        
        # Simpan daftar semua gejala yang ada di database
        self.daftar_gejala = self.kb['daftar_gejala']
    
    # 2. Fungsi buat ngambil semua gejala untuk ditampilin di layar (checkbox)
    def get_all_symptoms(self) -> List[str]:
        return self.daftar_gejala
    
    # 3. Fungsi inti untuk diagnosa (Metode: Forward Chaining)
    def diagnose(self, selected_symptoms: List[str], jenis_kendaraan: str = "Umum") -> List[Dict]:
        diagnosa_results = []
        
        # Kita cek satu-per-satu aturan yang ada di database kita
        for rule in self.rules:
            
            # Cek dulu: Apakah aturan ini sesuai dengan jenis kendaraan yang dipilih (Mobil/Motor)?
            # Kalau aturannya buat Motor tapi user pilih Mobil, kita lewati (skip)
            if rule.get('jenis') != "Umum" and rule.get('jenis') != jenis_kendaraan:
                continue
                
            # Ambil daftar gejala yang harusnya ada buat penyakit/kerusakan ini
            gejala_seharusnya = rule['gejala']
            
            # Cari gejala apa saja yang COCOK antara pilihan user dengan aturan di database
            gejala_yang_cocok = [g for g in gejala_seharusnya if g in selected_symptoms]
            
            # Kalau ada gejala yang cocok, kita hitung tingkat keyakinannya
            if len(gejala_yang_cocok) > 0:
                # Rumus Confidence: (gejala yang cocok / total gejala di aturan itu) * 100%
                confidence = (len(gejala_yang_cocok) / len(gejala_seharusnya)) * 100
                
                # Kita masukkan ke daftar hasil kalau tingkat keyakinannya cukup (misal > 0%)
                diagnosa_results.append({
                    'diagnosa': rule['diagnosa'],
                    'gejala_cocok': gejala_yang_cocok,
                    'confidence': round(confidence, 1),
                    'solusi': rule['solusi'],
                    'tingkat_keparahan': rule['tingkat_keparahan']
                })
        
        # Terakhir, kita urutkan hasilnya dari yang paling yakin (confidence tertinggi)
        diagnosa_results.sort(key=lambda x: x['confidence'], reverse=True)
        
        return diagnosa_results