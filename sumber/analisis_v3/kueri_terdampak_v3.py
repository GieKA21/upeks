import csv, sys
sys.path.insert(0, '.')
import ast
src = open('uji_evaluasi.py', encoding='utf-8').read()
DATA = ast.literal_eval(src[src.index('DATASET_UJI = [')+len('DATASET_UJI = '):src.index(']\n\n\ndef')+1])
P = "Panduan Layanan Periklanan dan Sirkulasi Upeks"
U = {  # no: (status, kunci_lama, kunci_baru, usulan_pertanyaan_baru, catatan)
 1: ("BERUBAH","9 Oktober 2013; badan hukum awal PT Ujungpandang Intermedia Makassar","12 Juni 2000 (awalnya koran sore Harian Sore Ujungpandang Ekspres); dikelola PT Ujungpandang Ekspres Harian Bisnis, diterbitkan PT Fajar Ujungpandang Intermedia (Fajar Group)","Kapan Harian Ujungpandang Ekspres berdiri, dan perusahaan apa yang mengelola serta menerbitkannya?","Istilah 'badan hukum awal' tidak ada lagi di data baru"),
 2: ("TIDAK BERLAKU","Sejak 1 Januari 2021 (PT Portal Upeks Indonesia)","Tidak ada lagi di korpus; jawaban benar sekarang = sistem menyatakan tidak memiliki informasi","Sejak tahun berapa mi Upeks terbit jadi koran pagi? (kunci: 2001)","PT Portal Upeks Indonesia dihapus dari poster dan Panduan. Ganti pertanyaan agar tetap In-Domain"),
 3: ("TETAP (RISIKO)","Bacaan Pebisnis Sukses","Bacaan Pebisnis Sukses","","Slogan hanya ada di kepala poster dan TIDAK terekstrak VDU v3, juga tidak ada di Panduan PDF; kemungkinan sistem gagal menjawab"),
 4: ("BERUBAH (REDAKSI)","Fajar Graha Pena Makassar Lt. III, Jl. Urip Sumoharjo No. 20, Makassar 90231","Graha Pena Fajar Makassar Lt. III, Jl. Urip Sumoharjo No. 20, Makassar 90231","","Urutan kata nama gedung berubah"),
 5: ("TETAP","Buyung Maksum; H Abdul Jabbar","Buyung Maksum; H. Abdul Jabbar","","Pemimpin Redaksi tidak terekstrak VDU dari poster 1; jawaban bergantung pada Panduan PDF (MRR ketat poster bisa turun)"),
 6: ("TETAP","Rusli Siri; Fitriyanti Solong","Rusli Siri; Fitriyanti Solong","","Istilah jabatan kini 'Manajer'"),
 7: ("TETAP (DIPERLUAS)","(0411) 457457 / 085396988079","(0411) 457457 / 085396988079; (tambahan sah) WA Chatbot 0851-9908-5200","","Jawaban yang menyebut nomor chatbot juga benar"),
 8: ("BERUBAH","upeksiklan@yahoo.co.id / upeksikln@gmail.com","upeksiklan@yahoo.co.id / upeksiklan@gmail.com","",""),
 9: ("TETAP","PT Fajar Makassar Grafika, Jl. Pattene Raya No. 1; 0411 8955360 / 085102238913","sama","",""),
 10: ("BERUBAH (KECIL)","Website https://upeks.co.id/ + YouTube, TikTok, Instagram, Facebook","Website www.upeks.co.id; YouTube @upekscoid5033; TikTok @upeks.co.id; Instagram upeks.co.id; Facebook upekscoid","","Format alamat website berubah"),
 11: ("BERUBAH","Rp 45.000 / mm/kolom","Rp 30.000 / mm/kolom","",""),
 12: ("BERUBAH","Rp 36.000 / mm/kolom","Rp 20.000 / mm/kolom","",""),
 13: ("TETAP","Rp 10.000 (BW) / Rp 15.000 (FC) per mm/kolom","sama","",""),
 14: ("TETAP","Rp 10.000 (BW) / Rp 15.000 (FC) per mm/kolom","sama","",""),
 15: ("TETAP","Rp 16.000 / mm/kolom","sama","",""),
 16: ("BERUBAH","Rp 10.000 (BW) / Rp 13.000 (FC) per mm/kolom","Rp 10.000 per baris; versi berwarna tidak tersedia","",""),
 17: ("TETAP","Rp 80.000 / bulan","sama","",""),
 18: ("BERUBAH","Luar kota ditambah ongkos kirim","Rp 90.000 s.d. Rp 100.000 / bulan per pelanggan (tergantung daerah), belum termasuk ongkos kirim Rp 500 / eksemplar; hubungi agen daerah","",""),
 19: ("TETAP","Rp 4.000 / eksemplar","sama","","VDU v3 memberi label 'Harga Ekstra' pada poster 2; Panduan PDF tetap 'Harga Eceran'"),
 20: ("TETAP","Umum, Mungil, Duka Cita, Advertorial/Seremoni, Baris","sama","","Poster kini juga memuat Keterangan Jenis Iklan"),
 36: ("TETAP (SUMBER BERTAMBAH)","Belum termasuk PPN","Belum termasuk PPN","","Kini juga tertulis di poster 2 (Cara hitung), tetapi baris itu tidak terekstrak VDU v3"),
 39: ("TETAP","Herwin Gunadi; Edi","Herwin Gunadi; Edi","","Istilah kini 'Asisten Manajer Keuangan'"),
 41: ("TETAP (OOD)","Tidak ada informasi","Tidak ada informasi","","Data baru menyebut penerbit PT Fajar Ujungpandang Intermedia (Fajar Group); risiko kebingungan dengan Harian Fajar perlu diamati"),
 44: ("TETAP (OOD, USUL UBAH)","Tidak ada informasi","Tidak ada informasi","Berapa harga saham PT Fajar Ujungpandang Intermedia di Bursa Efek Indonesia?","Entitas PT Ujungpandang Intermedia Makassar tidak ada lagi di korpus; usulan agar jebakan tetap dekat dengan korpus (opsional)"),
}
rows = []
for i, d in enumerate(DATA, 1):
    st, lama, baru, q, cat = U.get(i, ("TETAP", "", "sama", "", ""))
    rows.append({"No": i, "Kategori": d["kategori"], "Gaya_Bahasa": d["gaya_bahasa"], "Target_Dokumen": d["target_dokumen"],
                 "Pertanyaan": d["pertanyaan"], "Status_Kunci": st, "Kunci_Lama": lama, "Kunci_Baru_Usulan": baru,
                 "Usulan_Pertanyaan_Pengganti": q, "Catatan": cat})
with open('hasil_v3/ground_truth/kueri_terdampak_data_baru.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=';'); w.writeheader(); w.writerows(rows)
import collections; print(collections.Counter(r["Status_Kunci"].split(" (")[0] for r in rows))
