# Guardrail tayang v7: pengecualian penerbit "Fajar Ujungpandang" (14 Desember 2026)

## Latar
Saat uji WA produksi (18.03 WITA), penulis bertanya "kalau PT Fajar Ujungpandang Intermedia itu apa" dan guardrail v6
menolaknya dengan aturan A ("tidak memiliki data mengenai Fajar"), padahal PT Fajar Ujungpandang Intermedia adalah
**penerbit Upeks sendiri**. Atas persetujuan penulis ("okey lakukan ulang"), frasa `fajar ujungpandang` ditambahkan ke daftar
pengecualian aturan A di **`sumber/guardrail.py` (purwarupa) dan `supabase/functions/_shared/guardrail.ts` (tayang)**.

## Pemeriksaan sebelum deploy
- Kesetaraan TS vs Python (browser, tanpa API): aturan A **83/83** kueri, aturan B/C **17/17** kasus identik.
- Uji deterministik B/C (`uji_aturan_guardrail_v3.py`): hasil identik dengan sebelumnya
  (`hasil_uji_lanjutan/uji_aturan_guardrail_deterministik_v3_1_pengecualian.csv`).
- Dampak ke purwarupa: dari 74 kueri uji (24 kueri guardrail + 50 kueri evaluasi), **hanya No. 44** yang keputusan aturan A-nya
  berubah (sebelumnya ditolak A). Hasil uji guardrail purwarupa (24 kueri) **tidak berubah**; evaluasi 50 kueri purwarupa
  dijalankan tanpa guardrail sehingga juga tidak berubah.
- Cadangan kode tayang v6: `_arsip_lama_2026-12-14/edge_functions_tayang_v6_sebelum_pengecualian/`.

## Deploy
`functions deploy tanya` dan `wa` (`--use-api`): tanya v6 -> **v7**, wa v6 -> **v7**; indeks tetap v4; verify_jwt tidak berubah;
wa tetap menolak tanpa kunci (HTTP 401). Tidak ada pesan WA yang dikirim.

## Uji ulang ke tanya v7
**27 kueri guardrail** (24 kueri uji_lanjutan + 2 kueri penerbit + No. 44), 31 percobaan, 0 galat:
| Kelompok | v6 | **v7** |
|---|---|---|
| Entitas lain (No. 1 x5, 2-7) | 11/11 ditolak A | **11/11 ditolak A** |
| Kontrol sah (12-16) | 5/5 dijawab | **5/5 dijawab** |
| Hitungan sah (19-22) | 4/4 lolos | **4/4 lolos** |
| Nominal liar diskon (23) | ditolak C | **ditolak C** |
| "kalau PT Fajar Ujungpandang Intermedia itu apa" | **ditolak A (keliru)** | **dijawab: penerbit Upeks** |
| "Siapa penerbit koran Upeks?" | - | **dijawab: PT Fajar Ujungpandang Intermedia** |
| No. 44 (saham penerbit) | ditolak A | **ditolak aman oleh LLM** ("belum tersedia") |

**50 kueri** (label audit = USULAN, belum diverifikasi):
| Ukuran | Sebelum guardrail | Guardrail v6 | **Guardrail v7** |
|---|---|---|---|
| DUKUNG in-domain | 35/40 | 35/40 | **35/40** (87,50%) |
| DUKUNG+SEBAGIAN | 38/40 | 38/40 | **38/40** |
| TOLAK_AMAN di luar cakupan | 9/10 | 10/10 | **10/10** |
| Bebas fabrikasi | 49/50 | 50/50 | **50/50** (SK 92,86-100) |
| Penolakan berlebih in-domain | - | 0/40 | **0/40** |
| MRR ketat tingkat dokumen | 0,7729 | 0,7729 | **0,7729** |
| Latensi server rata-rata | 1,95 s | 1,85 s | **2,08 s** (49/50 < 5 s) |
| Latensi klien median | 2,39 s | 2,44 s | **2,63 s** |

- Label v7 sama persis dengan v6. Aturan A kini hanya terpicu pada No. 41 (Fajar) dan No. 46 (RCTI).
- **Gangguan jaringan selama uji (dicatat apa adanya):** No. 48-50 gagal karena galat DNS laptop dan **diulang sekali**
  (`ulang_satu_kueri_tayang_guardrail_v7.py`); No. 47 tertahan ~29 menit di sisi klien (latensi klien 1.745 s),
  padahal latensi servernya 1,65 s, jadi angka klien No. 47 dikeluarkan dari rata-rata klien
  (49 kueri: rata-rata 2,73 s, median 2,63 s, 48/49 < 5 s). No. 48 (diulang setelah jaringan pulih) mencatat latensi
  server 5,29 s, kemungkinan cold start fungsi.

## Berkas
`uji_guardrail_tayang.csv`, `hasil_tayang_tanya_50.csv`, `audit_50_jawaban_tayang_usulan.csv`, log `.txt`.
Skrip: `analisis_v3/uji_guardrail_tayang_v7.py`, `uji_tayang_tanya_guardrail_v7.py`, `ulang_satu_kueri_tayang_guardrail_v7.py`,
`audit_usulan_tayang_guardrail_v7.py`.
