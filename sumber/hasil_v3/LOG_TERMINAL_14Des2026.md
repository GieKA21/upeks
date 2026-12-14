# Log terminal — penggantian data lama ke data baru (14 Des 2026)
Semua perintah dijalankan dari Git Bash. Python: D:\insyallah  S.KOM\skripsi_asisten_cerdas - Copy\env\Scripts\python.exe

## 1. Arsip data lama (dipindah dengan mv, tidak dihapus)
```bash
cd "C:/Users/ASUS TUF/vdu"; A="_arsip_lama_2026-12-14"
mkdir -p "$A/dokumen" "$A/data" "$A/sumber/data"
mv dokumen/* "$A/dokumen/"
mv data/dokumen.json data/korpus.json data/log.json data/evaluasi-50-kueri.json "$A/data/"
mv sumber/vector_db "$A/sumber/"
mv sumber/data/ekstraksi sumber/data/ground_truth sumber/data/images sumber/data/pdf sumber/data/registry.json sumber/data/log_eksperimen.jsonl "$A/sumber/data/"
mv sumber/evaluasi_vdu.json sumber/hasil_evaluasi_50_kueri.csv sumber/hasil_uji_lanjutan sumber/hasil_uji_lanjutan_v1 sumber/hasil_v2 "$A/sumber/"
cd "D:/insyallah  S.KOM/proposal/Judul ke 3/project terbaru hasil"; mkdir -p _arsip_lama_2026-12-14
mv hasil_v2 hasil_uji_lanjutan hasil_v1_lama ground_truth_v2 ganti_uji_kueri_v2.sql _arsip_lama_2026-12-14/
```

## 2. Salin data baru + varian gambar
```bash
D="D:/insyallah  S.KOM/proposal/Judul ke 3/project terbaru hasil/data"; V="C:/Users/ASUS TUF/vdu"
for i in 1 2 3; do cp "$D/$i.png" "$V/sumber/data/images/$i.png"; cp "$D/$i.png" "$V/dokumen/doc-$i.png"; cp "$V/sumber/hasil_v3/ground_truth/${i}_gt.txt" "$V/sumber/data/ground_truth/"; done
cp "$D/Panduan Layanan Periklanan dan Sirkulasi Upeks.pdf" "$V/sumber/data/pdf/"
cp "$D/Panduan Layanan Periklanan dan Sirkulasi Upeks.pdf" "$V/dokumen/"
# PIL: doc-N.jpg lebar 1200 (q85), doc-N-kecil.jpg lebar 420 (q80)
# registry.json baru: doc-1..doc-3 (gambar), doc-4 (PDF Panduan)
```

## 3. Perubahan kode (sed)
```bash
sed -i 's/"File Regulasi"/"Panduan Layanan Periklanan dan Sirkulasi Upeks"/g' uji_evaluasi.py uji_lanjutan.py hitung_metrik_akhir.py
sed -i 's/nama_pdf = "SOP TERBARU.pdf"/nama_pdf = "Panduan Layanan Periklanan dan Sirkulasi Upeks.pdf"/' doc_manager.py
printf '_arsip_lama_*/\n' >> ../.gitignore
```
Lihat detail: `git diff -- sumber/*.py .gitignore`

## 4. Ekstraksi VDU + indeks ulang ChromaDB
```bash
cd "C:/Users/ASUS TUF/vdu/sumber"
python -c "import doc_manager as dm; [dm.indeks_dokumen(d) for d in ['doc-1','doc-2','doc-3','doc-4']]"
cp data/ekstraksi/*.md hasil_v3/ekstraksi/
```
Keluaran:
```
doc-1 Profil Perusahaan terindeks chunk= 15 F1= 95.41 
doc-2 Tarif Iklan dan Berlangganan terindeks chunk= 8 F1= 75.77 
doc-3 Persyaratan Administrasi dan Pemasangan terindeks chunk= 6 F1= 96.85 
doc-4 Panduan Layanan Periklanan dan Sirkulasi Upeks terindeks chunk= 17 F1= None 
total vektor 46
Counter({('doc-4', 'data/pdf/Panduan Layanan Periklanan dan Sirkulasi Upeks.pdf'): 17, ('doc-1', 'data/images/1.png'): 15, ('doc-2', 'data/images/2.png'): 8, ('doc-3', 'data/images/3.png'): 6})
```

## 5. Draf evaluasi tingkat butir
```bash
python analisis_v3/butir_poster_v3.py
```
```
1.png 26/30 = 86.67%
2.png 19/27 = 70.37%
3.png 16/18 = 88.89%
Total 61/75 = 81.33%
Nominal tarif 10/10
```

## 6. Daftar kueri terdampak
```bash
python analisis_v3/kueri_terdampak_v3.py
```
```
Counter({'TETAP': 41, 'BERUBAH': 8, 'TIDAK BERLAKU': 1})
```

## 7. Verifikasi GT terhadap teks acuan resmi poster (permintaan lanjutan)
Perbandingan kata (multiset) GT vs acuan: satu-satunya selisih di luar kepala logo/slogan adalah baris
"Tabel Tarif Iklan:" pada 2_gt.txt (label tambahan, tidak tercetak di poster) -> dihapus.
```bash
sed -i '/^Tabel Tarif Iklan:$/d' hasil_v3/ground_truth/2_gt.txt data/ground_truth/2_gt.txt
python -c "import doc_manager as dm; [print(d, dm.hitung_ulang_f1(d)) for d in ('doc-1','doc-2','doc-3')]"
doc-1 95.41
doc-2 76.03
doc-3 96.85
python analisis_v3/butir_poster_v3.py
Total 61/75 = 81.33%   (tidak berubah; seluruh nilai butir sudah sama dengan acuan)
```

## 8. Penggantian kueri no. 1, 2, 44 (disetujui Syfa, 14 Des 2026)
Edit string di uji_evaluasi.py (Python replace, tiap teks lama dipastikan muncul tepat 1 kali):
- No. 1 -> "Kapan Harian Ujungpandang Ekspres berdiri, dan perusahaan apa yang mengelola serta menerbitkannya?"
- No. 2 -> "Sejak tahun berapa mi Upeks terbit jadi koran pagi?" (kunci 2001)
- No. 44 -> "Berapa harga saham PT Fajar Ujungpandang Intermedia di Bursa Efek Indonesia?"
- No. 3 tetap; dilaporkan sebagai keterbatasan (slogan hanya pada logo).
Jumlah kueri tetap 50. Pengujian belum dijalankan.

## 9. Uji 50 kueri, MRR, latensi, usulan audit
```bash
python analisis_v3/uji_50_v3.py        # 50 kueri, galat 0 -> hasil_v3/hasil_evaluasi_50_kueri.csv
python analisis_v3/mrr_v3.py           # MRR ketat 0.8625 | longgar potongan 0.8250 | longgar dokumen 0.9375
python analisis_v3/latensi_v3.py       # mean 2.02 med 1.91 p90 2.47 maks 5.28 (>5 dtk: 1)
python analisis_v3/audit_usulan_v3.py  # USULAN: DUKUNG in-domain 36/40; bebas fabrikasi 49/50
```

## 10. Uji lanjutan (sebelum perbaikan aturan C)
```bash
python uji_lanjutan.py semua > hasil_v3/log_uji_lanjutan.txt
```
```
[guardrail] 24 kueri; kasus_41 diulang 5 kali
[ablasi] P1 MRR 1.0000 | P2 1.0000 | P3 0.9500
[dialek] peringkat target identik 38/40
```
Hasil guardrail disalin ke uji_guardrail_sebelum_perbaikan.csv; log ke log_uji_lanjutan_sebelum_perbaikan.txt.

## 11. Perbaikan aturan C guardrail (disetujui Syfa) dan uji ulang
```bash
python analisis_v3/uji_aturan_guardrail_v3.py   # deterministik, sebelum & setelah perbaikan
git diff --ignore-cr-at-eol sumber/guardrail.py > hasil_v3/diff_guardrail_aturan_C.txt
python uji_lanjutan.py guardrail > hasil_v3/log_uji_guardrail_setelah_perbaikan.txt
mv hasil_uji_lanjutan/uji_guardrail.csv hasil_uji_lanjutan/uji_guardrail_setelah_perbaikan.csv
python analisis_v3/label_lanjutan_v3.py          # USULAN label -> log_label_lanjutan_v3_usulan.txt
```
```
sebelum: harus ditolak 12/12 | kueri sah dijawab 10/14 (tolak berlebih 4: semua hitungan total)
setelah: harus ditolak 12/12 | kueri sah dijawab 14/14 (tolak berlebih 0)
```

## 12. Perubahan catatan aturan B (disetujui Syfa) dan uji ulang
```bash
python analisis_v3/uji_aturan_guardrail_v3.py uji_aturan_guardrail_deterministik_sebelum_perubahan_B.csv
# edit guardrail.py: POLA_NOL + _ganti_nol (negasi dibiarkan) + catatan netral
git diff --ignore-cr-at-eol guardrail.py > hasil_v3/diff_guardrail_aturan_B.txt
python analisis_v3/uji_aturan_guardrail_v3.py uji_aturan_guardrail_deterministik_setelah_perubahan_B.csv
cp hasil_uji_lanjutan/uji_guardrail_setelah_perbaikan.csv hasil_uji_lanjutan/uji_guardrail_sebelum_perubahan_B.csv
python uji_lanjutan.py guardrail > hasil_v3/log_uji_guardrail_setelah_perubahan_B.txt
mv hasil_uji_lanjutan/uji_guardrail.csv hasil_uji_lanjutan/uji_guardrail_setelah_perubahan_B.csv
python analisis_v3/label_lanjutan_v3.py
```
```
B_negasi sebelum: "Tidak ada jenis iklan di Upeks yang tarifnya belum ditetapkan pada dokumen resmi ... atau gratis." + catatan Rp 00.000
B_negasi setelah: "Tidak ada jenis iklan di Upeks yang tarifnya Rp 0 atau gratis." + catatan netral
Uji model setelah perubahan B: harus ditolak 12/12 | kueri sah 14/14 | B terpicu 2/2, catatan netral
```

## 13. Berkas untuk sistem tayang (Supabase TIDAK diubah)
Akses yang diperiksa: `.env` laptop tidak memuat SUPABASE_URL/SERVICE_ROLE_KEY; Supabase CLI, Node, dan Deno
tidak terpasang; panel admin dan dasbor Supabase di browser belum login. Syfa tidak memegang akun Supabase.
```bash
python analisis_v3/buat_sql_uji_kueri_v3.py   # -> hasil_v3/supabase/ganti_uji_kueri_v3.sql (50 baris)
# status: Faktual & Lengkap 36, Penolakan Aman 9, Abstain Aman 3, Faktual Sebagian 1, Entity Confusion 1; MRR 0.8625
# draf guardrail tayang (#95), dibuat di salinan scratchpad lalu:
diff -ruN a/functions b/functions > hasil_v3/supabase/guardrail_tayang.patch
git apply --check --ignore-whitespace sumber/hasil_v3/supabase/guardrail_tayang.patch   # OK (belum diterapkan)
```

## 14. Pembaruan sistem tayang lewat panel admin (atas permintaan Syfa) dan uji tayang (#72, #68)
Panel admin di browser laptop ternyata sudah login (akun admin website). Supabase sendiri tetap tanpa akses: akun Supabase Syfa belum menjadi anggota proyek ("You do not have access to this project").
```text
cadangan tayang lama  -> _arsip_lama_2026-12-14/supabase_tayang_sebelum_v3/dokumen_potongan.json (4 dok, 42 potongan)
md5 berkas lokal == berkas GitHub yang diunggah (1.png 7e9f01dc, 2.png 929850bf, 3.png 4070269f, PDF 9f39212b, GT 1-3 cocok)
panel: Tambah dokumen x4 (Simpan dan indeks), lalu Hapus 4 dokumen lama
  Profil Perusahaan            doc-dce2689e  15 potongan  F1 92,35
  Tarif Iklan dan Berlangganan doc-8aedd4db   8 potongan  F1 75,34
  Persyaratan Administrasi ... doc-cd1e4b13   6 potongan  F1 96,41
  Panduan Layanan ... (PDF)    doc-9c5a28a6  17 potongan
keadaan sesudah -> hasil_v3/tayang/supabase_tayang_v3.json (4 dok, 46 potongan)
```
```bash
python analisis_v3/uji_tayang_tanya_v3.py        # 50 kueri ke fungsi tanya, galat 0
python analisis_v3/audit_usulan_tayang_v3.py     # USULAN label
# MRR ketat dok: tayang 0.7417 | purwarupa 0.8625 ; bebas fabrikasi 49/50 ; kepatuhan faktual 48/50
# beda label dari purwarupa: no. 35 TOLAK_KELIRU -> TIDAK (Supri = wartawan, bukan biro pemasaran)
# latensi klien rata-rata 2.70 s (49/50 < 5 s); server 1.70 s
```
Ringkasan: `hasil_v3/tayang/RINGKASAN_TAYANG_v3.md`. Kode Edge Functions, tabel uji_kueri, dan kanal WA TIDAK diubah atau diuji.

## 15. Revisi PDF Panduan (v3.1): indeks ulang dari nol dan uji ulang purwarupa
```bash
A=_arsip_lama_2026-12-14/sebelum_pdf_revisi_14Des
mv sumber/vector_db $A/sumber/; mv "sumber/data/pdf/Panduan ... .pdf" $A/sumber/data/pdf/; cp -r sumber/hasil_v3 $A/sumber/
cp "D:/.../project terbaru hasil/data/Panduan Layanan Periklanan dan Sirkulasi Upeks.pdf" sumber/data/pdf/   # md5 3dfffd98
# kunci_v3.py: kueri 37 -> 8 hingga 12 halaman per edisi (20 = masa sebelumnya); kueri 38 + "berlaku untuk edisi 20 halaman"
python analisis_v3/indeks_ulang_v3_1.py   # poster dari ekstraksi VDU v3 (tidak diekstrak ulang); PDF diekstrak ulang
#   doc-1 15 | doc-2 8 | doc-3 6 | doc-4 22 | total 51
python analisis_v3/uji_50_v3.py; python analisis_v3/mrr_v3.py; python analisis_v3/latensi_v3.py
python uji_lanjutan.py semua; python analisis_v3/uji_aturan_guardrail_v3.py uji_aturan_guardrail_deterministik_v3_1.csv
# keluaran dipindah ke sumber/hasil_v3_1/, hasil_v3/ dikembalikan (git checkout) agar v3 tetap utuh
python analisis_v3/audit_usulan_v3_1.py
```
```
MRR ketat 0.8083 | longgar potongan 0.8321 | longgar dokumen 0.9375 ; latensi mean 2.48 s (0 > 5 s)
USULAN: DUKUNG in-domain 35/40 ; DUKUNG+SEBAGIAN 38/40 ; bebas fabrikasi 49/50
guardrail: harus ditolak 12/12 ; sah 14/14 ; ablasi P1/P2/P3 1.00/1.00/0.95 ; dialek identik 33/40
```
Ringkasan: `sumber/hasil_v3_1/RINGKASAN_v3_1.md`. Sistem tayang belum diperbarui ke v3.1.

## 16. Sistem tayang diperbarui ke v3.1 (Supabase CLI + panel admin)
Disetujui Syfa ("lanjut 1 2"). Akses Supabase: akun Syfa = Developer di GieKA21's Org.
```
alat\supabase.exe projects list                       -> smnqwjpvajrxcifakrxt ACTIVE_HEALTHY
alat\supabase.exe db query --remote=... --read-only   -> cadangan uji_kueri (50) + log_kueri ke _arsip_lama_2026-12-14\supabase_tayang_sebelum_v3_1\
alat\supabase.exe db query --remote=... --yes -f sumber\hasil_v3_1\supabase\ganti_uji_kueri_v3_1.sql
   -> uji_kueri 50 baris (purwarupa v3.1), cadangan uji_kueri_cadangan_sebelum_v3_1 50 baris, MRR 0,8083, 49/50 Patuh
Panel admin: unggah PDF Panduan revisi -> doc-c73fe1ef 18 potongan; hapus doc-9c5a28a6 (17 potongan)
Dasbor: 4 dokumen, 47 potongan, F1 88,0%, MRR 0,81, 98% bebas halusinasi, median 2,3 dtk
python analisis_v3\uji_tayang_tanya_v3_1.py          -> 50 kueri (No. 36 galat DNS klien, diulang: ulang_satu_kueri_tayang_v3_1.py 36)
python analisis_v3\audit_usulan_tayang_v3_1.py       -> DUKUNG 35/40, bebas fabrikasi 49/50, MRR dok 0,7729, latensi klien 2,58 s (50/50 < 5 s)
```
Rincian: `sumber/hasil_v3_1/tayang/RINGKASAN_TAYANG_v3_1.md`.

## 17. Uji WhatsApp manual v3.1 (sebelum guardrail tayang)
Penulis mengirim kueri uji dari HP (15.50-16.02 WITA). Saya hanya membaca log tayang:
```
python analisis_v3\pantau_wa_v3_1.py      -> memantau jumlah baris WA (id > 328) tiap 90 detik
python analisis_v3\olah_uji_wa_v3_1.py    -> 48 baris WA; 42 cocok kueri uji (41 nomor unik); 6 pesan bukan uji dikecualikan (isi tidak disimpan)
python analisis_v3\audit_usulan_wa_v3_1.py -> DUKUNG 26/31, bebas fabrikasi 40/41, latensi server rata-rata 2,07 s (40/41 < 5 s)
```
Pembaruan 16.08 WITA: No. 11-19 dikirim ulang -> 50/50 kueri; DUKUNG 35/40, bebas fabrikasi 49/50, latensi server rata-rata 2,04 s (49/50 < 5 s). Stopwatch HP penulis (1 pertanyaan, anekdotal): 5,25 s ujung ke ujung. Rincian: `sumber/hasil_v3_1/wa/RINGKASAN_UJI_WA_v3_1.md`.

## 18. Guardrail dipasang di sistem tayang (#95, keputusan penulis "pasang")
```
alat\supabase.exe functions download tanya|wa   -> cadangan _arsip_lama_2026-12-14\edge_functions_tayang_sebelum_guardrail (identik dengan repo)
uji kesetaraan TS vs guardrail.py (browser)      -> aturan A 80/80, B/C 17/17
alat\supabase.exe functions deploy tanya --use-api   -> tanya v6
alat\supabase.exe functions deploy wa --use-api      -> wa v6 (indeks tetap v4; verify_jwt tidak berubah)
python analisis_v3\uji_guardrail_tayang_v3_1.py       -> 24 kueri (28 percobaan): A 11/11 ditolak, kontrol 5/5 dijawab, hitungan sah 4/4 lolos, diskon liar ditolak C
python analisis_v3\uji_tayang_tanya_guardrail_v3_1.py -> 50 kueri, 0 galat
python analisis_v3\audit_usulan_tayang_guardrail_v3_1.py -> DUKUNG 35/40, TOLAK_AMAN 10/10, bebas fabrikasi 50/50, MRR 0,7729, latensi klien 2,38 s
```
Uji pertama 16.11 WITA terputus (internet laptop), diulang 17.40 WITA. Rincian: `sumber/hasil_v3_1/tayang_guardrail/RINGKASAN_GUARDRAIL_TAYANG_v3_1.md`.

## 19. Pengecualian penerbit "fajar ujungpandang" (tanya v7, wa v7)
Ditemukan saat uji WA produksi: pertanyaan tentang PT Fajar Ujungpandang Intermedia (penerbit Upeks) ditolak aturan A.
```
guardrail.py + guardrail.ts: PENGECUALIAN += "fajar ujungpandang"
uji kesetaraan TS vs Python -> A 83/83, B/C 17/17; uji deterministik B/C identik; keputusan A purwarupa berubah hanya No. 44
alat\supabase.exe functions deploy tanya|wa --use-api -> tanya v7, wa v7
python analisis_v3\uji_guardrail_tayang_v7.py        -> 27 kueri, 0 galat; kueri penerbit dijawab, No. 44 ditolak aman oleh LLM
python analisis_v3\uji_tayang_tanya_guardrail_v7.py  -> No. 48-50 galat DNS laptop, diulang sekali; No. 47 tertahan di klien
python analisis_v3\audit_usulan_tayang_guardrail_v7.py -> DUKUNG 35/40, TOLAK_AMAN 10/10, bebas fabrikasi 50/50, label = v6
```
Rincian: `sumber/hasil_v3_1/tayang_guardrail_v7/RINGKASAN_GUARDRAIL_TAYANG_v7.md`.
