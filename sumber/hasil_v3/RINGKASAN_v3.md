# Ringkasan Pengujian Ulang v3 (14 Desember 2026)

Data v3: poster 1–3 baru (Profil Perusahaan; Tarif Iklan dan Berlangganan; Persyaratan Administrasi dan
Pemasangan) dan PDF baru `Panduan Layanan Periklanan dan Sirkulasi Upeks.pdf`. Seluruh data, indeks ChromaDB,
ekstraksi, ground truth, dan hasil uji lama dipindahkan (tidak dihapus permanen) ke `_arsip_lama_2026-12-14/`.
Indeks baru: 46 potongan (doc-1 15, doc-2 8, doc-3 6, doc-4 17). Ground truth v3: `ground_truth/PROTOKOL_ANOTASI_v3.md`.
Kueri 1, 2, dan 44 diganti (disetujui Syfa); kueri 3 tetap sebagai keterbatasan (slogan hanya pada logo).

**Status label:** semua label audit dan penilaian uji lanjutan v3 masih **USULAN** (belum diverifikasi penulis
maupun penilai kedua). Angka otomatis (F1, butir, MRR, latensi) tidak bergantung pada label.

| Ukuran | v2 (8 Des 2026) | v3 (sekarang) | Berkas |
|---|---|---|---|
| F1 kata per poster (GT yang berlaku) | 88,69 / 52,38 / 97,37 | 95,41 / 76,03 / 96,85 | `ground_truth/log_f1_v3_setelah_verifikasi.txt` |
| F1 kata makro | 79,48% | 89,43% | idem |
| Akurasi tingkat butir | 40/63 (63,49%) | 61/75 = 81,33% (P1 26/30, P2 19/27, P3 16/18) | `ground_truth/butir_poster_v3_draf.csv` |
| Nominal tarif | 10/10 | 10/10 | idem |
| MRR Ketat (40 kueri) | 0,7612 (Top-1 24/40) | 0,8625 (Top-1 31/40, Recall@6 39/40) | `mrr_ketat_longgar_v3.csv` |
| MRR Longgar, tingkat potongan | 0,8675 | 0,8250 (Top-1 30/40) | idem |
| MRR Longgar, tingkat dokumen | 0,9750 | 0,9375 (Top-1 37/40) | idem |
| MRR Ketat baku / Makassar | – | 0,8667 / 0,8583 | `log_mrr_v3.txt` |
| Audit DUKUNG in-domain (USULAN) | 35/40 = 87,50% | 36/40 = 90,00% (SK Wilson 95% 76,95–96,04) | `audit_50_jawaban_v3_usulan.csv` |
| Sebaran in-domain (USULAN) | SEBAGIAN 2, TIDAK 1, TOLAK_KELIRU 2 | SEBAGIAN 1 (No 20), TOLAK_KELIRU 3 (No 3, 35, 39) | idem |
| TOLAK_AMAN out-of-domain (USULAN) | 9/10 | 9/10 = 90,00% (SK 59,58–98,21) | idem |
| Bebas fabrikasi 50 kueri (USULAN) | 49/50 | 49/50 = 98,00% (SK 89,50–99,65); FABRIKASI No 41 (Harian Fajar, Rp 10.000/baris) | idem |
| Latensi purwarupa mean / median / p90 | 2,11 / 1,99 / 2,79 dtk | 2,02 / 1,91 / 2,47 dtk; maks 5,28 (No 1); >5 dtk: 1 | `log_latensi_purwarupa.txt` |
| Guardrail: kueri harus ditolak (USULAN) | – | 12/12 sebelum dan sesudah perbaikan aturan C | `log_label_lanjutan_v3_usulan.txt` |
| Guardrail: kueri sah dijawab (USULAN) | – | sebelum 10/14 (tolak berlebih 4); sesudah 14/14 (SK 78,47–100) | idem |
| Ablasi tanpa PDF: MRR 30 kueri poster | 0,9194 | 0,9833 (P1 1,0000; P2 1,0000; P3 0,9500) | `log_uji_lanjutan.txt` |
| Ablasi: DUKUNG 30 kueri poster (USULAN) | 24/30 | 27/30 = 90,00% (SK 74,38–96,54); sistem lengkap 28/30 | `hasil_uji_lanjutan/uji_ablasi_tanpa_pdf_usulan.csv` |
| Ablasi: 6 kueri khas poster (USULAN) | DUKUNG 3 | DUKUNG 4; TOLAK_KELIRU 1 (slogan); TIDAK 1 (contoh iklan, perlu cek) | idem |
| Dialek: peringkat identik | 33/40 | 38/40 | `log_uji_lanjutan.txt` |
| Dialek: MRR Ketat baku vs dialek | 0,7913 vs 0,7467 | 0,8438 vs 0,8625 | `hasil_uji_lanjutan/uji_pasangan_dialek.csv` |
| Dialek: jawaban DUKUNG baku / dialek (USULAN) | 35 / 35 | 36 / 35 (beda hanya No 37) | `hasil_uji_lanjutan/uji_pasangan_dialek_usulan.csv` |

## Perbaikan aturan C guardrail (disetujui Syfa, 14 Des 2026)

Masalah: aturan C lama menolak setiap nominal yang tidak tertulis persis di konteks, sehingga jawaban hitungan
total yang benar (mis. 2 kolom × 100 mm × Rp 20.000 = Rp 4.000.000) ikut ditolak (tolak berlebih 4/4).

Perbaikan (`guardrail.py`, diff di `diff_guardrail_aturan_C.txt`): nominal juga dianggap tertelusur bila sama
dengan (a) nominal konteks × hasil kali angka kecil (1–5000) yang ditulis pengguna di kueri, (b) hasil kali
antara bila total penuhnya juga muncul di jawaban, atau (c) jumlah 2–3 nominal sah yang ada di jawaban.
Aturan A dan B tidak diubah. Uji 50 kueri tidak memakai guardrail, sehingga angka di atas tidak berubah.

Hasil:
- Uji deterministik (`uji_aturan_guardrail_deterministik_sebelum/setelah_perbaikan.csv`): total sah dan
  penjumlahan lolos; tarif lama Rp 45.000, diskon, PPN karangan, total salah Rp 3.500.000 dan Rp 250.000 tetap ditolak.
- Uji dengan model (`uji_guardrail_sebelum/setelah_perbaikan.csv`): keempat total sah kini dijawab dengan angka
  benar; diskon 10% karangan (Rp 3.000 / Rp 27.000) tetap ditolak; 11 kueri entitas lain tetap ditolak aturan A.
- **Keterbatasan yang dicatat:** total salah yang kebetulan sama dengan tarif lain × angka kueri tetap lolos
  (contoh uji: Rp 2.000.000 = Rp 10.000 × 200, padahal tarif yang dimaksud Rp 20.000). Aturan C memeriksa
  keterlacakan angka, bukan kebenaran pemilihan tarif.

## Temuan penting v3

1. **Kualitas VDU naik** (F1 makro 89,43%, butir 81,33%). Galat tersisa: Pemimpin Redaksi tidak terekstrak
   (poster 1); kalimat cara hitung/PPN terlewat dan "upkes" di kaki poster 2; "Serimoni", "Harga Ekstra",
   "berbentuk/berdimensi"; "bukti dan" dan `redaksi.upeks` (poster 3).
2. **Kasus No 41 tetap FABRIKASI tanpa guardrail** (tarif Iklan Baris Upeks diatribusikan ke Harian Fajar,
   5/5 ulangan); aturan A menolak seluruhnya. Akar masalah tetap kebingungan entitas.
3. **Efek samping aturan B:** dokumen v3 tidak lagi memuat Rp 00.000, tetapi aturan B tetap terpicu oleh kata
   "Rp 0" dari pengguna dan menambahkan catatan "Rp 00.000 pada dokumen resmi" yang kini tidak akurat; pada
   satu kasus penggantian frasa membuat kalimat bergeser makna. Disarankan dibahas sebagai keterbatasan
   atau aturan B dibatasi pada jawaban yang memang mengutip Rp 00.000 dari konteks.
4. **Kegagalan retrieval** No 3 (slogan, keterbatasan disetujui), No 35 (tabel Biro Pemasaran PDF) dan No 39
   (Fotografer & Asisten Manajer Keuangan di PDF) — dokumen/potongan pemuat jawaban tidak masuk top-6.
5. **Ablasi:** tanpa PDF, 30 kueri poster hanya kehilangan No 5 (Pemimpin Redaksi ada di PDF, tidak terekstrak dari poster).
6. Data Supabase/situs tayang **tidak diubah**; seed `data/*.json` lama dipindahkan ke arsip dan belum dibuat ulang.

## Perubahan catatan aturan B (disetujui Syfa, 14 Des 2026)

Masalah: dokumen v3 tidak memuat "Rp 00.000", tetapi aturan B (terpicu oleh "Rp 0" dari pengguna) menambahkan
catatan "tarif yang tertulis Rp 00.000 pada dokumen resmi belum ditetapkan", dan penggantian frasa membuat kalimat
negasi bergeser makna ("tidak ada jenis iklan yang tarifnya belum ditetapkan ...").

Perubahan (`guardrail.py`, diff `diff_guardrail_aturan_B.txt`): aturan B tetap aktif untuk nilai Rp nol;
"Rp 0" yang disajikan sebagai tarif diganti "tidak tercantum dalam dokumen resmi (perlu konfirmasi staf)";
kalimat yang menyangkal (tidak/tak/bukan/tanpa sebelum "Rp 0" dalam kalimat yang sama) dibiarkan utuh;
catatan penutup menjadi netral: "nilai Rp 0 tidak tercantum sebagai tarif dalam dokumen resmi. Silakan
konfirmasi ke staf Divisi Iklan ...". Aturan A dan C tidak diubah.

Hasil:
- Deterministik (`uji_aturan_guardrail_deterministik_sebelum/setelah_perubahan_B.csv`): 4 kasus B tetap terpicu;
  kasus negasi kini utuh; seluruh kasus C sama seperti sebelumnya.
- Dengan model (`uji_guardrail_sebelum/setelah_perubahan_B.csv`): harus ditolak 12/12; kueri sah 14/14; B terpicu 2/2
  dengan catatan netral, kasus 22 tidak bergeser makna. Kasus 21 kali ini berbunyi "harganya memang tidak ada,
  alias Rp 0" — memuat "tidak" sehingga dibiarkan; maknanya benar (tidak tersedia). Kasus 28: model menghitung
  setahun Rp 960.000 (angka 12 tidak tertulis di kueri), sehingga aturan C menahan dan mengarahkan ke staf.
- Keterbatasan heuristik negasi: kalimat yang memuat kata negasi di bagian lain sebelum "Rp 0" juga dibiarkan.
