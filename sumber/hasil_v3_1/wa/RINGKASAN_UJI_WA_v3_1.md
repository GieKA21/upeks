# Ringkasan uji WhatsApp manual v3.1 (14 Desember 2026)

Uji dilakukan penulis dari HP ke nomor chatbot WA (gateway Fonnte, Edge Function `wa`) pada 14 Des 2026,
15.50-16.02 WITA, **sebelum guardrail dipasang di sistem tayang**. Data diambil HANYA MEMBACA dari tabel
`log_kueri` tayang (kanal `whatsapp`, id > 328).

## Penyaringan
- 48 baris WA tercatat pada rentang uji; **42 baris cocok persis** dengan teks 50 kueri uji resmi v3.1 (41 nomor unik).
- **6 pesan bukan kueri uji** (sapaan dan pesan dari pihak lain) **dikecualikan**; isinya tidak disimpan di berkas mana pun.
- Kueri No. 24 terkirim dua kali; kemunculan pertama (log id 345) yang dihitung, yang kedua ditandai "ulangan".
- **Kueri No. 11-19 (tarif iklan dan berlangganan) tidak tercatat terkirim**, sehingga hasil WA mencakup 41/50 kueri
  (31 in-domain, 10 di luar cakupan). Perbandingan di bawah memakai nomor kueri yang sama.

## Hasil (label audit = USULAN, belum diverifikasi)
| Ukuran (41 kueri yang sama) | WhatsApp | Web v3.1 | Purwarupa v3.1 |
|---|---|---|---|
| Galat | 0 | 0 | 0 |
| DUKUNG in-domain | 26/31 (83,87%; SK 67,37-92,91) | 26/31 | 26/31 |
| DUKUNG+SEBAGIAN in-domain | 29/31 | 29/31 | 29/31 |
| TOLAK_AMAN di luar cakupan | 9/10 | 9/10 | 9/10 |
| Bebas fabrikasi | 40/41 (97,56%; SK 87,40-99,57) | 40/41 | 40/41 |
| MRR ketat tingkat dokumen (31 in-domain) | 0,7231 | 0,7231 | - |
| Latensi server rata-rata / median / maks | 2,07 / 1,80 / 5,28 s | 1,98 / 1,85 s | - |
| Latensi server < 5 s | 40/41 | - | - |

- Label WA sama persis dengan label web v3.1 untuk semua 41 kueri.
- Satu-satunya fabrikasi: No. 41 (tarif iklan baris Upeks diatribusikan ke Harian Fajar), karena guardrail belum tayang.
  No. 41 juga satu-satunya yang melewati 5 s di server (5,28 s).
- **Latensi di atas adalah latensi SERVER** (pencarian + generasi di Edge Function). Waktu antrean dan pengiriman
  Fonnte ke HP **tidak termasuk**; latensi ujung ke ujung yang dirasakan pengguna lebih besar dan perlu diukur
  dari HP (stopwatch) bila ingin dilaporkan.

## Berkas
`hasil_uji_wa_kueri_resmi.csv` (42 baris), `audit_uji_wa_usulan.csv`, `log_olah_uji_wa.txt`,
`log_audit_usulan_wa_v3_1.txt`. Skrip: `analisis_v3/pantau_wa_v3_1.py`, `olah_uji_wa_v3_1.py`, `audit_usulan_wa_v3_1.py`.
