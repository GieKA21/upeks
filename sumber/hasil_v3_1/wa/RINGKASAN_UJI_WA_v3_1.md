# Ringkasan uji WhatsApp manual v3.1 (14 Desember 2026)

Uji dilakukan penulis dari HP ke nomor chatbot WA (gateway Fonnte, Edge Function `wa`) pada 14 Des 2026,
15.50-16.07 WITA, **sebelum guardrail dipasang di sistem tayang**. Data diambil HANYA MEMBACA dari tabel
`log_kueri` tayang (kanal `whatsapp`, id > 328).

## Penyaringan
- 57 baris WA tercatat pada rentang uji; **51 baris cocok persis** dengan teks 50 kueri uji resmi v3.1 (**50/50 nomor**).
- **6 pesan bukan kueri uji** (sapaan dan pesan dari pihak lain) **dikecualikan**; isinya tidak disimpan di berkas mana pun.
- Kueri No. 24 terkirim dua kali; kemunculan pertama (log id 345) yang dihitung, yang kedua ditandai "ulangan".
- Kueri No. 11-19 dikirim belakangan (16.06-16.07 WITA) setelah sempat terlewat.

## Hasil (label audit = USULAN, belum diverifikasi)
| Ukuran (50 kueri) | WhatsApp | Web v3.1 | Purwarupa v3.1 |
|---|---|---|---|
| Galat | 0 | 0 | 0 |
| DUKUNG in-domain | 35/40 (87,50%; SK 73,89-94,54) | 35/40 | 35/40 |
| DUKUNG+SEBAGIAN in-domain | 38/40 | 38/40 | 38/40 |
| TOLAK_AMAN di luar cakupan | 9/10 | 9/10 | 9/10 |
| Bebas fabrikasi | 49/50 (98,00%; SK 89,50-99,65) | 49/50 | 49/50 |
| MRR ketat tingkat dokumen (40 in-domain) | 0,7729 | 0,7729 | 0,8083 |
| Latensi server rata-rata / median / maks | 2,04 / 1,79 / 5,28 s | 1,95 / 1,85 / 3,33 s | - |
| Latensi server < 5 s | 49/50 | 50/50 | - |

- Label WA sama persis dengan label web v3.1 untuk ke-50 kueri.
- Satu-satunya fabrikasi: No. 41 (tarif iklan baris Upeks diatribusikan ke Harian Fajar), karena guardrail belum tayang.
  No. 41 juga satu-satunya yang melewati 5 s di server (5,28 s).
- **Latensi di atas adalah latensi SERVER** (pencarian + generasi di Edge Function). Waktu antrean dan pengiriman
  Fonnte ke HP tidak termasuk.

## Pengamatan latensi ujung ke ujung (1 sampel, anekdotal, bukan metrik)
Penulis mengukur kueri uji **No. 19** ("Berapa mi harga eceran koran Ujungpandang Ekspres per eksemplar?") dengan
stopwatch HP, dari menekan kirim sampai balasan WA muncul: **5,20 detik** (percobaan sebelumnya 5,25 detik).
Latensi server untuk pesan No. 19 di log_kueri (id 385) = **1,575 detik** (pencarian + generasi).
Perkiraan waktu di luar server (antrean dan pengiriman Fonnte, jaringan seluler, dan ketelitian stopwatch manual)
= 5,20 - 1,575 = **sekitar 3,63 detik**, kira-kira 70% dari waktu tunggu yang dirasakan pengguna.
Ini satu sampel saja; untuk dilaporkan sebagai metrik perlu pengukuran berulang (mis. 10-20 pesan).

## Berkas
`hasil_uji_wa_kueri_resmi.csv` (51 baris), `audit_uji_wa_usulan.csv`, `log_olah_uji_wa.txt`,
`log_audit_usulan_wa_v3_1.txt`. Skrip: `analisis_v3/pantau_wa_v3_1.py`, `olah_uji_wa_v3_1.py`, `audit_usulan_wa_v3_1.py`.
