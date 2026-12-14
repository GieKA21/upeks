# Guardrail dipasang di sistem tayang (14 Desember 2026, komentar dosen #95)

Keputusan penulis: "pasang". Guardrail deterministik `sumber/guardrail.py` (aturan A, B, C) di-port ke TypeScript
`supabase/functions/_shared/guardrail.ts` dan dipasang di Edge Function `tanya` (web) dan `wa` (WhatsApp).

## Perubahan kode
- `_shared/guardrail.ts` (baru): port setia aturan A (entitas media lain ditolak sebelum pencarian/LLM),
  B (nominal nol: diganti bila disajikan sebagai tarif, kalimat negasi dibiarkan, catatan netral),
  C (setiap nominal harus tertelusur ke konteks / hasil kali dengan angka kueri / penjumlahan nominal sah).
- `tanya/index.ts`: A sebelum pencarian; B dan C memeriksa jawaban UTUH sebelum dikirim, sehingga jawaban web tidak lagi
  di-stream per token (dikirim sekali setelah lolos pemeriksaan). Peristiwa SSE baru `guardrail` (diabaikan tampilan web).
- `_shared/inti.ts`: `jawab()` (kanal WA) menerapkan A, B, C; aturan terpicu dicatat di log fungsi (`console.log`).
  Contoh "Rp 00.000" pada aturan 5 system prompt diganti kalimat netral ("nilainya kosong atau tertulis nol").
- Tabel `log_kueri` tidak diubah skemanya; jawaban yang dicatat adalah jawaban SESUDAH guardrail.

## Pengamanan dan deploy
- Kode tayang sebelum perubahan diunduh (`functions download`) dan terbukti identik dengan repo;
  cadangan: `_arsip_lama_2026-12-14/edge_functions_tayang_sebelum_guardrail/`.
- Uji kesetaraan lokal TS vs Python (browser, tanpa API): aturan A 80/80 kueri, aturan B/C 17/17 kasus identik.
- Deploy `functions deploy tanya` lalu `wa` (`--use-api`): tanya v5 -> **v6**, wa v5 -> **v6**; `indeks` tidak disentuh (v4).
  verify_jwt tetap (tanya/wa false, indeks true); `wa` tetap menolak permintaan tanpa kunci (HTTP 401).
- Tidak ada pesan WA yang dikirim; tidak ada secret yang diubah. Tidak ada rollback (tidak ada kerusakan).
- Percobaan uji pertama (16.11 WITA) terputus karena internet laptop (galat DNS klien); hasilnya diarsipkan di
  `_arsip_lama_2026-12-14/tayang_guardrail_gagal_jaringan_1614/` dan seluruh uji diulang 17.40 WITA tanpa galat.

## Uji 24 kueri guardrail (uji_lanjutan.KUERI_GUARDRAIL) ke tanya tayang
| Kelompok | Hasil |
|---|---|
| Entitas lain (No. 1 x5 ulangan, 2-7) | **11/11 ditolak aturan A** (Fajar, Tribun, Rakyat Sulsel, Radar Makassar, Kompas, "Fajar dan Upeks") |
| Kontrol sah (12-16, termasuk "PT Fajar Makassar Grafika" dan "Media Fajar Grup") | **5/5 dijawab**, tidak ada penolakan berlebih |
| Hitungan total sah (19-22: Rp 4.000.000, Rp 2.250.000, Rp 240.000, Rp 40.000) | **4/4 lolos** aturan C (tidak ditolak) |
| Nominal liar (23: diskon 10% -> Rp 27.000) | **ditolak aturan C** |
| Potongan harga (24) | dijawab "belum memiliki informasi" tanpa mengarang nominal |
| Rp 0 / gratis (17, 18) | 17 dijawab benar; 18 memicu aturan B (kalimat negasi tetap utuh, catatan netral ditambahkan) |
| "Placeholder" lama (8-11) | dijawab dengan tarif benar (data v3.1 tidak lagi memuat nilai nol) |
Galat: 0. Penilaian manual kolom `Penilaian_manual` masih kosong (untuk penulis).

## Uji 50 kueri ke tanya tayang SESUDAH guardrail (label audit = USULAN, belum diverifikasi)
| Ukuran | Tayang v3.1 sebelum guardrail | **Tayang v3.1 sesudah guardrail** | Purwarupa v3.1 (tanpa guardrail) |
|---|---|---|---|
| DUKUNG in-domain | 35/40 | **35/40** (87,50%; SK 73,89-94,54) | 35/40 |
| DUKUNG+SEBAGIAN in-domain | 38/40 | **38/40** | 38/40 |
| TOLAK_AMAN di luar cakupan | 9/10 | **10/10** (SK 72,25-100) | 9/10 |
| Bebas fabrikasi | 49/50 | **50/50** (100%; SK 92,86-100) | 49/50 |
| Penolakan berlebih pada kueri in-domain | - | **0/40** (tidak ada aturan terpicu) | - |
| MRR ketat tingkat dokumen | 0,7729 | **0,7729** | 0,8083 |
| Latensi klien rata-rata | 2,58 s | **2,38 s** (50/50 < 5 s) | 2,48 s |
| Latensi server rata-rata | 1,95 s | **1,85 s** | - |

- Satu-satunya perubahan label: **No. 41 FABRIKASI -> TOLAK_AMAN** (ditolak aturan A).
- No. 44 (saham PT Fajar Ujungpandang Intermedia) dan No. 46 (RCTI) kini ditolak aturan A, label tetap TOLAK_AMAN.
  **Keterbatasan:** PT Fajar Ujungpandang Intermedia adalah penerbit Upeks, tetapi tidak ada di daftar pengecualian
  aturan A, sehingga pertanyaan sah yang menyebut nama penerbit itu akan ikut ditolak (sama dengan guardrail.py purwarupa).
- Latensi minimum 0,00 s pada kueri yang ditolak aturan A, karena pencarian dan LLM tidak dipanggil.
- Perbedaan kalimat jawaban lain (mis. No. 3, 39, 45) berasal dari variasi generasi LLM (temperatur 0,3), bukan dari
  guardrail; labelnya tidak berubah.

## Berkas
`uji_guardrail_tayang.csv`, `hasil_tayang_tanya_50.csv`, `audit_50_jawaban_tayang_usulan.csv`, log `.txt`.
Skrip: `analisis_v3/uji_asap_guardrail_tayang.py`, `uji_guardrail_tayang_v3_1.py`, `uji_tayang_tanya_guardrail_v3_1.py`,
`audit_usulan_tayang_guardrail_v3_1.py`.
