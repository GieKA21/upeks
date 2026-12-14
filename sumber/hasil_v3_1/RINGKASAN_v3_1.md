# Hasil v3.1: PDF Panduan direvisi (14 Desember 2026)

**Perubahan data.** Hanya `Panduan Layanan Periklanan dan Sirkulasi Upeks.pdf` yang direvisi atas permintaan Syfa (8 menjadi 9 halaman):
- Nomor Ali Muhtar (Biro Pemasaran Majene): "-" diganti 082297423836.
- Jumlah Halaman: 20 halaman diganti "8 hingga 12 halaman per edisi, tergantung banyaknya iklan; 20 halaman = jumlah halaman masa sebelumnya".
- Halaman Warna: ditambah "berlaku untuk edisi 20 halaman".
- Keterangan Jenis Iklan: diperpanjang. Cara Perhitungan Biaya: ditambah contoh Rp 2.000.000.

Poster tidak berubah. Poster 2 hanya memuat ringkasan jenis iklan yang konsisten dengan PDF; tidak ada poster yang memuat jumlah halaman atau biro Majene.

**Prosedur**
- ChromaDB lama dipindah ke `_arsip_lama_2026-12-14/sebelum_pdf_revisi_14Des/` (bersama PDF lama, ekstraksi doc-4, dan salinan hasil_v3). Indeks ulang dimulai dari folder kosong (`analisis_v3/indeks_ulang_v3_1.py`).
- Potongan poster dibangun ulang dari ekstraksi VDU v3 yang tersimpan; VDU tidak dijalankan ulang karena gambar tidak berubah. Dengan begitu F1 VDU tetap 95,41 / 76,03 / 96,85, dan selisih hasil murni berasal dari perubahan PDF.
- Kunci jawaban kueri 37 diganti menjadi 8–12 halaman per edisi. Kueri 38 ditambah keterangan "berlaku untuk edisi 20 halaman". Kueri lain tidak terdampak: tidak ada kueri tentang Majene, Ali Muhtar, atau contoh hitungan.
- Hasil v3 tetap utuh di `hasil_v3/`; hasil v3.1 ada di folder ini.

| Ukuran | v3 | v3.1 |
|---|---|---|
| Potongan ChromaDB (Profil/Tarif/Persyaratan/Panduan) | 46 (15/8/6/17) | 51 (15/8/6/22) |
| MRR ketat (40 in-domain) | 0,8625 | 0,8083 |
| Top-1 / Recall@6 | 31/40 / 39/40 | 27/40 / 39/40 |
| MRR longgar potongan | 0,8250 | 0,8321 |
| MRR longgar dokumen | 0,9375 | 0,9375 |
| Latensi purwarupa rata-rata (median) | 2,02 s (1,91) | 2,48 s (2,32); 0 kueri > 5 s |
| DUKUNG in-domain | 36/40 | 35/40 (87,50%; SK Wilson 73,89–94,54) |
| DUKUNG + SEBAGIAN in-domain | 37/40 | 38/40 (95,00%) |
| TOLAK_AMAN di luar domain | 9/10 | 9/10 |
| Bebas fabrikasi / kepatuhan faktual (50) | 49/50 | 49/50 (98,00%; SK Wilson 89,50–99,65) |
| Guardrail: harus ditolak / kueri sah dijawab | 12/12 / 14/14 | 12/12 / 14/14 |
| Fabrikasi tanpa guardrail (11 kueri entitas lain) | 8/11 | 7/11 |
| Ablasi tanpa PDF (MRR P1/P2/P3) | 1,00 / 1,00 / 0,95 | 1,00 / 1,00 / 0,95 (sama, karena poster tidak berubah) |
| Pasangan baku–dialek dengan peringkat identik | 38/40 | 33/40 |

**Perubahan label (USULAN, belum diverifikasi):**
- **Kueri 35** naik dari TOLAK_KELIRU ke SEBAGIAN: Pare-pare kini dijawab benar (Syahruddin), Bulukumba ditolak.
- **Kueri 10** turun dari DUKUNG ke SEBAGIAN: YouTube tidak disebut.
- **Kueri 37** DUKUNG menurut kunci baru (8–12 halaman).
- Fabrikasi kueri 41 (tarif Upeks diatribusikan ke Harian Fajar) tetap ada tanpa guardrail.

**Catatan.** MRR ketat turun karena PDF kini memuat penjelasan jenis iklan yang lebih panjang (22 potongan). Potongan PDF lebih sering menyaingi poster target pada kueri tarif dan profil, sedangkan MRR longgar dokumen tetap 0,9375. Pertanyaan tetap terjawab karena PDF memuat informasi yang sama.

**Sistem tayang BELUM diperbarui ke v3.1.** Website masih memakai PDF v3 (17 potongan), menunggu keputusan Syfa.

Kaitan komentar dosen: #68 (uji + audit diulang setelah korpus berubah), #72 (F1 VDU tetap karena gambar dan ekstraksi sama), #75 (peringkat potongan per kueri di `mrr_ketat_longgar_v3.csv`), #81 (uji pemicu aturan guardrail diulang, `hasil_uji_lanjutan/`).

**Mengapa pasangan baku–dialek identik turun dari 38/40 ke 33/40.** Dua pasangan yang sudah berbeda di v3 (no. 9 dan 35) tetap berbeda. Ada lima pasangan baru yang berbeda:

| No | Target | Peringkat baku → dialek |
|---|---|---|
| 11 | Tarif | 1 → 2 |
| 14 | Tarif | 2 → 1 |
| 16 | Tarif | 1 → 4 |
| 18 | Tarif | 1 → 2 |
| 28 | Persyaratan | 3 → 2 |

Pada v3, kelimanya berperingkat 1 → 1. Semuanya hanya **perubahan peringkat**: dokumen target tetap masuk top-4 pada kedua gaya bahasa. Dari pembacaan cepat, jawaban baku dan dialek pada kelima pasangan tetap memuat nilai kunci yang sama (Rp 30.000; Rp 10.000/15.000; Rp 10.000 per baris; Rp 90.000–100.000; loper koran), tetapi kolom penilaian jawaban belum diisi (USULAN). Penyebabnya: potongan PDF tentang jenis iklan kini lebih panjang dan lebih mirip kueri tarif, sehingga posisi poster target bergeser 1–3 peringkat tergantung pilihan kata kueri.
