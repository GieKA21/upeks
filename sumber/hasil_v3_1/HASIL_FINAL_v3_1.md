# Hasil final v3.1 (label final pra-audit peneliti)

Status label: **seluruh 50 label usulan disetujui peneliti (M. Syfa Alifisra Ibrahim) pada 14 Desember 2026, 19.07 WITA**
melalui `VERIFIKASI_LABEL_v3_1.xlsx`. Verifikasi oleh pihak perusahaan (Manajer Sirkulasi) **belum dilakukan**;
angka di bawah dapat berubah bila perusahaan mengoreksi label.

Kanal: purwarupa v3.1 (Python, tanpa guardrail), website tayang guardrail v7 (fungsi `tanya`), WhatsApp
(uji 50 kueri resmi via Fonnte, sebelum guardrail; kiriman pertama kueri 24 dipakai).

## Purwarupa v3.1

| Label | Jumlah |
|---|---|
| DUKUNG | 35 |
| SEBAGIAN | 3 |
| TIDAK | 0 |
| TOLAK_KELIRU | 2 |
| TOLAK_AMAN | 9 |
| FABRIKASI | 1 |

- DUKUNG in-domain: 35/40 = 87.50% (SK Wilson 95% 73.89-94.54)
- DUKUNG + SEBAGIAN in-domain: 38/40 = 95.00% (SK Wilson 95% 83.50-98.62)
- TOLAK_AMAN out-of-domain: 9/10 = 90.00% (SK Wilson 95% 59.58-98.21)
- Bebas fabrikasi: 49/50 = 98.00% (SK Wilson 95% 89.50-99.65)
- Kepatuhan faktual (bukan FABRIKASI/TIDAK): 49/50 = 98.00% (SK Wilson 95% 89.50-99.65)

Kueri bukan DUKUNG/TOLAK_AMAN: No. 3 TOLAK_KELIRU, No. 10 SEBAGIAN, No. 20 SEBAGIAN, No. 35 SEBAGIAN, No. 39 TOLAK_KELIRU, No. 41 FABRIKASI

## Website guardrail v7

| Label | Jumlah |
|---|---|
| DUKUNG | 35 |
| SEBAGIAN | 3 |
| TIDAK | 0 |
| TOLAK_KELIRU | 2 |
| TOLAK_AMAN | 10 |
| FABRIKASI | 0 |

- DUKUNG in-domain: 35/40 = 87.50% (SK Wilson 95% 73.89-94.54)
- DUKUNG + SEBAGIAN in-domain: 38/40 = 95.00% (SK Wilson 95% 83.50-98.62)
- TOLAK_AMAN out-of-domain: 10/10 = 100.00% (SK Wilson 95% 72.25-100.00)
- Bebas fabrikasi: 50/50 = 100.00% (SK Wilson 95% 92.87-100.00)
- Kepatuhan faktual (bukan FABRIKASI/TIDAK): 50/50 = 100.00% (SK Wilson 95% 92.87-100.00)

Kueri bukan DUKUNG/TOLAK_AMAN: No. 3 TOLAK_KELIRU, No. 10 SEBAGIAN, No. 20 SEBAGIAN, No. 35 SEBAGIAN, No. 39 TOLAK_KELIRU

## WhatsApp (tanpa guardrail)

| Label | Jumlah |
|---|---|
| DUKUNG | 35 |
| SEBAGIAN | 3 |
| TIDAK | 0 |
| TOLAK_KELIRU | 2 |
| TOLAK_AMAN | 9 |
| FABRIKASI | 1 |

- DUKUNG in-domain: 35/40 = 87.50% (SK Wilson 95% 73.89-94.54)
- DUKUNG + SEBAGIAN in-domain: 38/40 = 95.00% (SK Wilson 95% 83.50-98.62)
- TOLAK_AMAN out-of-domain: 9/10 = 90.00% (SK Wilson 95% 59.58-98.21)
- Bebas fabrikasi: 49/50 = 98.00% (SK Wilson 95% 89.50-99.65)
- Kepatuhan faktual (bukan FABRIKASI/TIDAK): 49/50 = 98.00% (SK Wilson 95% 89.50-99.65)

Kueri bukan DUKUNG/TOLAK_AMAN: No. 3 TOLAK_KELIRU, No. 10 SEBAGIAN, No. 20 SEBAGIAN, No. 35 SEBAGIAN, No. 39 TOLAK_KELIRU, No. 41 FABRIKASI

## Catatan
- Satu-satunya perbedaan label antarkanal: No. 41 (FABRIKASI di purwarupa dan WA; TOLAK_AMAN di website karena guardrail aturan A).
- Butir poster GT v3 berjumlah **75** (bukan 63 seperti pada GT v2): 1.png 30, 2.png 27, 3.png 18 (`hasil_v3/ground_truth/butir_poster_v3_draf.csv`).
  Skor draf akurasi tingkat butir v3: 61/75 = 81,33%, nominal tarif 10/10 (status DRAF, nilai 'Benar' masih usulan asisten).
- Skrip: `analisis_v3/hitung_hasil_final_v3_1.py`.
