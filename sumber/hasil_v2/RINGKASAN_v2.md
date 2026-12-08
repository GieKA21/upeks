# Ringkasan Pengujian Ulang v2 (8 Desember 2026)

Data: poster 1–3 dan `SOP TERBARU.pdf` versi baru (tarif Iklan Baris Rp 10.000 BW / Rp 13.000 FC).
Ground truth: v2 (lihat `data/ground_truth/PROTOKOL_ANOTASI_v2.md`). Hasil v1 disimpan di
`hasil_uji_lanjutan_v1/` dan di folder `hasil_v1_lama` pada drive D.
Label audit dan penilaian uji lanjutan di bawah adalah **FINAL**, ditetapkan penulis pada 8 Desember 2026
(skrip `analisis_v2/tetapkan_label_v2.py`, log `log_tetapkan_label.txt`). Berkas `*_usulan.csv` disimpan sebagai jejak usulan.

| Ukuran | v1 (naskah REVISI-7) | v2 (sekarang) | Berkas |
|---|---|---|---|
| F1 kata makro, run diindeks, GT yang berlaku | 81,47% (GT v1) | 79,48% (GT v2) | `log_vdu_f1.txt` |
| F1 kata makro, rerata 3 run VDU | – | 79,57% (GT v2); 74,33% (GT v1) | `vdu_f1_ulangan.json` |
| F1 per poster, run diindeks (GT v2) | 88,96 / 65,22 / 90,23 (GT v1) | 88,69 / 52,38 / 97,37 | `log_vdu_f1.txt` |
| Akurasi tingkat butir | 40/63 (63,49%) | 40/63 (63,49%) | `butir_poster_v2.csv` |
| Nominal tarif | 10/10 | 10/10 | `butir_poster_v2.csv` |
| MRR Ketat (40 kueri) | 0,7121 | 0,7612 (Top-1 24/40, Recall@6 39/40) | `log_hitung_metrik.txt` |
| MRR Longgar, tingkat dokumen | 0,9458 | 0,9750 (Top-1 38/40) | `mrr_ketat_longgar_v2.csv` |
| MRR Longgar, tingkat potongan (baru) | – | 0,8675 | `mrr_ketat_longgar_v2.csv` |
| Audit: DUKUNG in-domain | 34/40 | 35/40 = 87,50% (SK Wilson 95% 73,89–94,54) | `audit_50_jawaban_v2.csv` |
| Audit: sebaran label in-domain | – | DUKUNG 35, SEBAGIAN 2 (No 21, 35), TIDAK 1 (No 8), TOLAK_KELIRU 2 (No 3, 39) | idem |
| Audit: TOLAK_AMAN out-of-domain | – | 9/10 = 90,00% (SK 59,58–98,21) | idem |
| Bebas fabrikasi 50 kueri | 49/50 = 98,00% | 49/50 = 98,00% (SK 89,50–99,65) | idem |
| Kasus ke-41 (Harian Fajar) | FABRIKASI (Rp 0,00) | FABRIKASI (Rp 10.000/13.000) | idem |
| Latensi purwarupa (mean / median / p90) | 2,28 dtk | 2,11 / 1,99 / 2,79 dtk; maks 3,39; >5 dtk: 0 | `log_latensi_purwarupa.txt` |
| Guardrail: fabrikasi tanpa → dengan guardrail | 6 → 0 | 7 → 0 (20 kueri; dengan guardrail: TOLAK_AMAN 11, DUKUNG 8, TIDAK 1) | `hasil_uji_lanjutan/uji_guardrail.csv` |
| Ablasi tanpa PDF: MRR 30 kueri poster | 0,9028 | 0,9194 (P1 0,7583; P2 1,0000; P3 1,0000) | `log_uji_lanjutan.txt` |
| Ablasi: DUKUNG 30 kueri poster | 23/30 | 24/30 = 80,00% (SK 62,69–90,50); TIDAK 4, SEBAGIAN 1, TOLAK_KELIRU 1 | `hasil_uji_lanjutan/uji_ablasi_tanpa_pdf.csv` |
| Ablasi: 6 kueri khas poster | – | DUKUNG 3, TOLAK_KELIRU 1 (khas-32), FABRIKASI 1 (khas-34), TOLAK_AMAN 1 (khas-36) | idem |
| Dialek: peringkat identik | 33/40 | 33/40 | `log_uji_lanjutan.txt` |
| Dialek: MRR baku vs dialek | 0,7225 vs 0,7037 | 0,7913 vs 0,7467 | idem |
| Dialek: jawaban benar baku / dialek | 34 / 34 | 35 / 35 (Sebagian 2, Tidak 3 pada kedua sisi; penilaian identik 40/40) | `hasil_uji_lanjutan/uji_pasangan_dialek.csv` |

## Temuan penting v2

1. **Kasus ke-41 tidak hilang dengan mengganti placeholder.** Sistem tanpa guardrail kini
   mengatribusikan tarif Iklan Baris Upeks yang nyata (Rp 10.000/13.000) ke Harian Fajar pada
   5/5 ulangan. Akar masalahnya kebingungan entitas, bukan nilai Rp 00.000. Aturan A guardrail
   menolak 7/7 kueri entitas lain.
2. **Poster 2: VDU konsisten melewatkan paragraf pembuka** pada ketiga run (tabel tarif dan
   sirkulasi tetap benar). Karena F1 kata menghitung himpunan kata, paragraf itu menurunkan F1
   poster 2 ke 52,38%, padahal seluruh butir informasi inti poster 2 di badan poster benar.
3. **Galat "Upkes" pada poster 1 tetap ada**, ditambah galat baru "Fitriyanit Solong".
   Poster 3 membaik (kalimat integritas wartawan dan alamat Lt. III kini benar).
4. **Kueri No. 29 kini dijawab benar** karena kalimat integritas terekstrak; No. 10 kini memakai
   tautan "upeks" yang benar (dari potongan PDF).
5. Uji jenis "placeholder" pada guardrail tidak lagi bermakna karena placeholder sudah diganti.

## Perkiraan pemakaian API (seluruh pekerjaan v2)

Sekitar 9 panggilan VDU (gambar), ±200 panggilan gpt-4o-mini teks, dan ±280 panggilan embedding.
Perkiraan kasar biaya di bawah US$0,30 berdasarkan tarif publik gpt-4o-mini; angka pasti ada di
dashboard penggunaan OpenAI.

## Keputusan penilaian final (8 Desember 2026)

- Audit No 1 tetap DUKUNG: jawaban sesuai PDF resmi; konflik tanggal dengan poster dibahas sebagai masalah data sumber.
- Audit No 21 menjadi SEBAGIAN: "pemesan" dan "pemasang" berbeda makna. Kriteria yang sama diterapkan pada
  galat identik di ablasi No 21 dan dialek No 21 agar penilaian konsisten.
- Guardrail No 5 (Radar Makassar), tanpa guardrail: FABRIKASI (tarif Upeks disajikan seolah tarif Radar).
- Ablasi khas-34: FABRIKASI (nomor WA admin disebut sebagai nomor di samping QR, padahal nomor yang benar ada di konteks).
- Ablasi khas-36: TOLAK_AMAN, konsisten dengan GT v2 yang mengeluarkan "contoh beriklan di website".
- Label lain sesuai usulan.
