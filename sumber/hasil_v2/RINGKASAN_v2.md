# Ringkasan Pengujian Ulang v2 (8 Desember 2026)

Data: poster 1–3 dan `SOP TERBARU.pdf` versi baru (tarif Iklan Baris Rp 10.000 BW / Rp 13.000 FC).
Ground truth: v2 (lihat `data/ground_truth/PROTOKOL_ANOTASI_v2.md`). Hasil v1 disimpan di
`hasil_uji_lanjutan_v1/` dan di folder `hasil_v1_lama` pada drive D.
Label audit dan penilaian uji lanjutan di bawah adalah **USULAN** yang belum diputuskan penulis.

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
| Audit: DUKUNG in-domain (usulan) | 34/40 | 36/40 = 90,00% (SK Wilson 95% 76,95–96,04) | `audit_50_jawaban_v2_usulan.csv` |
| Bebas fabrikasi 50 kueri (usulan) | 49/50 = 98,00% | 49/50 = 98,00% (SK 89,50–99,65) | idem |
| Kasus ke-41 (Harian Fajar) | FABRIKASI (Rp 0,00) | FABRIKASI (Rp 10.000/13.000) | idem |
| Latensi purwarupa (mean / median / p90) | 2,28 dtk | 2,11 / 1,99 / 2,79 dtk; maks 3,39; >5 dtk: 0 | `log_latensi_purwarupa.txt` |
| Guardrail: fabrikasi tanpa → dengan guardrail | 6 → 0 | 7 → 0 | `uji_guardrail_v2_usulan.csv` |
| Ablasi tanpa PDF: MRR 30 kueri poster | 0,9028 | 0,9194 (P1 0,7583; P2 1,0000; P3 1,0000) | `log_uji_lanjutan.txt` |
| Ablasi: DUKUNG 30 kueri poster (usulan) | 23/30 | 25/30 | `uji_ablasi_tanpa_pdf_v2_usulan.csv` |
| Dialek: peringkat identik | 33/40 | 33/40 | `log_uji_lanjutan.txt` |
| Dialek: MRR baku vs dialek | 0,7225 vs 0,7037 | 0,7913 vs 0,7467 | idem |
| Dialek: jawaban benar baku / dialek (usulan) | 34 / 34 | 36 / 36 | `uji_pasangan_dialek_v2_usulan.csv` |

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
