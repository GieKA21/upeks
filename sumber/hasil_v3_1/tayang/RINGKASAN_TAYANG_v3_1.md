# Ringkasan sistem tayang v3.1 (14 Desember 2026)

Sistem tayang (`higieka.web.id/upeks`, Supabase `smnqwjpvajrxcifakrxt`) diperbarui ke data v3.1:
PDF "Panduan Layanan Periklanan dan Sirkulasi Upeks" revisi (nomor Ali Muhtar, jumlah halaman 8 hingga 12,
halaman warna untuk edisi 20 halaman, keterangan jenis iklan diperpanjang, contoh cara perhitungan biaya).

## Perubahan pada sistem tayang
| Langkah | Cara | Hasil |
|---|---|---|
| Cadangan sebelum perubahan | Supabase CLI (`db query --read-only`) | `_arsip_lama_2026-12-14/supabase_tayang_sebelum_v3_1/` (uji_kueri 50 baris, log_kueri); tidak di-commit |
| Tabel `uji_kueri` | Supabase CLI, `hasil_v3_1/supabase/ganti_uji_kueri_v3_1.sql` | 50 baris hasil uji **purwarupa** v3.1; cadangan isi lama di tabel baru `uji_kueri_cadangan_sebelum_v3_1` (50 baris) |
| PDF Panduan baru | Panel admin (fungsi `indeks` hanya menerima sesi admin) | doc-c73fe1ef, **18 potongan** (sha256 berkas = berkas lokal, 298d7ca98f24...) |
| PDF Panduan lama | Panel admin, tab Ubah > Hapus | doc-9c5a28a6 (17 potongan) dihapus; salinan isinya ada di cadangan 14 Des pagi |
| Poster 1-3 | tidak diubah | F1 VDU tayang tetap 92,35 / 75,34 / 96,41 (rata-rata 88,0) |

Edge Functions dan guardrail tayang (#95) tidak disentuh. Tidak ada pesan WhatsApp yang dikirim.

## Dasbor admin (Ringkasan) setelah pembaruan
4 dokumen, 47 potongan teks, F1 ekstraksi VDU 88,0% (di bawah target 90%), **MRR penarikan 0,81**,
**98% jawaban bebas halusinasi**, waktu respons median 2,3 dtk.
Kartu MRR dan % halusinasi dihitung dari tabel `uji_kueri`, yang sengaja diisi hasil uji **purwarupa** v3.1
(angka utama Bab IV). Hasil uji tayang di bawah ini disimpan terpisah sebagai pembanding (#68).

## Uji 50 kueri ke fungsi `tanya` (kanal web), kunci jawaban v3.1
Kueri 36 gagal sekali karena galat DNS di sisi klien (`getaddrinfo failed`); diulang sekali dengan
`ulang_satu_kueri_tayang_v3_1.py` dan berhasil. Label audit = **USULAN, belum diverifikasi**.

| Ukuran | Tayang v3 | **Tayang v3.1** | Purwarupa v3.1 |
|---|---|---|---|
| DUKUNG in-domain | 36/40 | **35/40** (87,50%; SK 73,89-94,54) | 35/40 |
| DUKUNG+SEBAGIAN in-domain | 37/40 | **38/40** (95,00%) | 38/40 |
| TOLAK_AMAN OOD | 9/10 | **9/10** | 9/10 |
| Bebas fabrikasi | 49/50 | **49/50** (98,00%; SK 89,50-99,65) | 49/50 |
| Kepatuhan faktual | 48/50 | **49/50** | 49/50 |
| MRR ketat tingkat dokumen | 0,7417 | **0,7729** | 0,8083 |
| Target di peringkat 1 | - | **26/40** | 27/40 |
| Latensi klien rata-rata | 2,70 s (49/50 < 5 s) | **2,58 s** (50/50 < 5 s) | 2,48 s |
| Latensi server rata-rata | 1,70 s | **1,95 s** | - |

Label tayang v3.1 sama persis dengan purwarupa v3.1. Berbeda dari tayang v3:
- No. 10 DUKUNG -> SEBAGIAN (YouTube dan website tidak disebut).
- No. 35 TIDAK -> SEBAGIAN (tidak lagi menyebut "Supri"; Pare-pare benar, Bulukumba dinyatakan belum tersedia).
- No. 41 tetap FABRIKASI (tarif iklan baris Upeks diatribusikan ke Harian Fajar), karena guardrail belum dipasang di tayang (#95).

## Berkas
`hasil_tayang_tanya_50.csv`, `audit_50_jawaban_tayang_usulan.csv`, `log_uji_tayang_tanya.txt`,
`log_audit_usulan_tayang_v3_1.txt`, `potongan_pdf_tayang_v3_1.json` (18 potongan PDF tayang, berisi
082297423836 dan "8 hingga 12 halaman per edisi").
Skrip: `analisis_v3/uji_tayang_tanya_v3_1.py`, `ulang_satu_kueri_tayang_v3_1.py`, `audit_usulan_tayang_v3_1.py`,
`buat_sql_uji_kueri_v3_1.py`.
