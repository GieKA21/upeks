# Perbandingan VDU sistem tayang vs purwarupa (komentar dosen #72)

Diambil 14 Desember 2026 (UTC 2026-12-13T18:57Z) dari Supabase tayang setelah 3 poster v3 dan Panduan PDF diunggah lewat panel admin.
Sumber angka: `supabase_tayang_v3.json` (tabel `dokumen`/`potongan`, tanpa vektor) dan `../ekstraksi/doc-N.md` (purwarupa).

**Kesetaraan masukan**
- Berkas gambar, GT, dan PDF yang diunggah ke tayang identik byte-per-byte dengan `sumber/data/` (MD5 dicocokkan: 1.png 7e9f01dc…, 2.png 929850bf…, 3.png 4070269f…, PDF 9f39212b…).
- GT yang tersimpan di kolom `ground_truth` tayang sama persis dengan berkas `N_gt.txt` (diperiksa: `gt_sama = true` untuk ketiga poster).
- Prompt VDU sama kata demi kata (`PROMPT_VDU` di `_shared/inti.ts` = `prompt_text` di `vdu_extractor.py`); model gpt-4o-mini, temperature 0, max_tokens 1500 pada keduanya.
- Rumus F1 sama: F1 tayang dihitung ulang dengan `hitungF1` di `web/assets/alat.js` dan cocok dengan nilai di basis data.

| Poster | F1 tayang | F1 purwarupa | Selisih | Potongan tayang | Kata yang berbeda (himpunan kata unik) |
|---|---|---|---|---|---|
| 1 Profil Perusahaan | 92,35 | 95,41 | −3,06 | 15 | tayang membaca "Upeks" → "Upkes" (redaksi_upkes, upkes.co.id, "upeskilan") |
| 2 Tarif Iklan dan Berlangganan | 75,34 | 76,03 | −0,69 | 8 | tayang: 085396**89**8079 (salah urutan digit), "berdasar"; purwarupa: 085396988079, "berdimensi" |
| 3 Persyaratan Administrasi dan Pemasangan | 96,41 | 96,85 | −0,44 | 6 | tayang menulis "chat bot" terpisah |
| Rata-rata 3 poster | **88,03** | **89,43** | −1,40 | | |
| Panduan PDF (teks langsung) | – | – | | 17 | |
| **Total potongan** | **46** | **46** | | | |

**Catatan untuk naskah**
1. Dengan masukan, prompt, dan parameter yang sama, F1 tayang tetap berbeda tipis dari purwarupa. Penyebabnya: keluaran gpt-4o-mini Vision tidak sepenuhnya deterministik walaupun temperature = 0. Selain itu, berkas gambar dikirim dengan tipe MIME berbeda (purwarupa menulis `image/jpeg` untuk berkas PNG, tayang memakai `image/png`).
2. Kesalahan khas yang sama muncul lagi: nama entitas "Upeks" terbaca "Upkes" (pola yang sama dengan temuan galat Bab IV D), dan nomor telepon terbaca dengan digit tertukar. Ini memperkuat temuan #76: angka keliru berasal dari salah baca VDU, bukan dari model generator.
3. Jumlah potongan total sama (46). Sebaran per dokumen bisa sedikit berbeda karena pemecah teks tayang (`pecahTeks`) bekerja atas hasil ekstraksi yang sedikit berbeda.
