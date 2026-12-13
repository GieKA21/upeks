# Sistem tayang setelah pembaruan data v3 (14 Desember 2026)

Komentar dosen yang dijawab: **#72** (VDU tayang dengan gambar/prompt/GT identik) dan **#68** (uji 50 kueri + audit langsung pada sistem tayang).
Label audit di bawah ini masih **USULAN**, belum diverifikasi penulis maupun penilai kedua.

## Yang diubah di sistem tayang (lewat panel admin yang sudah login, atas permintaan Syfa)
- Cadangan sebelum perubahan: `_arsip_lama_2026-12-14/supabase_tayang_sebelum_v3/dokumen_potongan.json` (4 dokumen + 42 potongan, tanpa vektor).
- Dihapus 4 dokumen lama: Profil Perusahaan, Persyaratan, Tarif, File Regulasi (PDF).
- Diunggah 3 poster v3 + GT dan `Panduan Layanan Periklanan dan Sirkulasi Upeks.pdf`. Berkasnya identik (MD5) dengan `sumber/data/`.
- Keadaan sesudahnya: `supabase_tayang_v3.json` (4 dokumen, 46 potongan).
- TIDAK diubah: kode Edge Functions (guardrail #95 belum dipasang), tabel `uji_kueri` (menunggu SQL dari pemilik proyek Supabase), secret, dan kanal WhatsApp.

## VDU tayang vs purwarupa (#72)
Rinciannya ada di `perbandingan_vdu_tayang_vs_purwarupa.md`. Rata-rata F1 3 poster: tayang 88,03%, purwarupa 89,43%. Jumlah potongan sama-sama 46.

## Uji 50 kueri ke fungsi `tanya` (#68)
Skrip: `analisis_v3/uji_tayang_tanya_v3.py` (HTTP langsung ke fungsi tayang, kunci anon publik situs, jeda 6 detik).
Hasil: `hasil_tayang_tanya_50.csv`. Audit usulan: `audit_50_jawaban_tayang_usulan.csv`, log di `log_audit_tayang_usulan.txt`.

| Ukuran | Tayang | Purwarupa |
|---|---|---|
| MRR ketat tingkat dokumen (40 in-domain) | 0,7417 | 0,8625 |
| Target di peringkat 1 | 23/40 | 31/40 |
| Target tidak masuk top-6 | 2 (no. 9, 39) | 1 (no. 39) |
| DUKUNG in-domain | 36/40 (90,00%) | 36/40 (90,00%) |
| DUKUNG + SEBAGIAN in-domain | 37/40 (92,50%) | 37/40 (92,50%) |
| TOLAK_AMAN di luar domain | 9/10 | 9/10 |
| Bebas fabrikasi (50) | 49/50 (98,00%; SK Wilson 95% 89,50–99,65) | 49/50 (98,00%) |
| Kepatuhan faktual (bukan FABRIKASI/TIDAK) | 48/50 (96,00%; SK Wilson 95% 86,54–98,90) | 49/50 (98,00%) |
| Latensi rata-rata, diukur dari klien skrip | 2,70 s (median 2,77; 49/50 < 5 s) | 2,28 s |
| Latensi server (retrieval + generasi) | 1,70 s (0,61 + 1,10) | – |

**Temuan**
1. Satu-satunya label yang berbeda dari purwarupa adalah kueri 35. Sistem tayang menyebut "Supri" sebagai biro pemasaran Bulukumba, padahal di PDF Supri tercatat sebagai *wartawan* Bulukumba. Biro pemasaran yang benar (H. Asparwandi) tidak ikut tertarik. Ini kebingungan peran antartabel yang mirip, sehingga dilabeli TIDAK; purwarupa menolak (TOLAK_KELIRU). Guardrail A/B/C tidak akan menangkap kasus ini karena tidak ada entitas media lain, nilai Rp 0, ataupun nominal.
2. Fabrikasi kueri 41 (tarif Iklan Baris Upeks diatribusikan ke Harian Fajar) juga muncul di tayang. Ini wajar karena guardrail belum dipasang di tayang (#95).
3. MRR tayang lebih rendah. Penyebabnya, potongan PDF tayang lebih sering naik ke peringkat atas (kueri 6–8 dan 11–14 menempatkan potongan Panduan di atas poster target). Algoritma pemecah teks sama, tetapi teks PDF tayang diekstrak dengan pdf.js di peramban, sedangkan purwarupa memakai PyPDFLoader. Teks VDU poster juga sedikit berbeda (lihat #72). Akibatnya isi potongan dan vektornya berbeda. MRR longgar tidak terdampak: PDF memang memuat jawabannya.
4. Latensi diukur dari skrip HTTP di laptop sampai aliran jawaban selesai. Waktu render peramban dan antrean Fonnte tidak termasuk, jadi angka ini tidak bisa langsung dibandingkan dengan pengukuran kanal web/WA nyata di naskah lama.
5. Kanal WhatsApp (`wa`) tidak diuji otomatis karena akan mengirim pesan sungguhan lewat Fonnte. Uji WA perlu dilakukan Syfa secara manual dari HP.
