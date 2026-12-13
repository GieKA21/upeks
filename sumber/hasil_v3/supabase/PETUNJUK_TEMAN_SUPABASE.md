# Petunjuk untuk pemegang akun Supabase Cbot Upeks (proyek `smnqwjpvajrxcifakrxt`)

Disiapkan 14 Desember 2026 untuk pembaruan data v3 skripsi Syfa. Tidak ada kunci/kata sandi di berkas ini.

## 1. Mengganti tabel `uji_kueri` (hasil uji 50 kueri) — WAJIB, ±2 menit

1. Buka <https://supabase.com/dashboard> → proyek Cbot Upeks → menu **SQL Editor** → **New query**.
2. Salin seluruh isi `ganti_uji_kueri_v3.sql` (folder yang sama dengan berkas ini; juga ada di GitHub
   `GieKA21/upeks`, `sumber/hasil_v3/supabase/`), tempel, lalu klik **Run**.
3. Hasil yang diharapkan di bagian bawah: `jumlah_baris_baru = 50` dan `jumlah_baris_cadangan = 50`.
   - Isi lama tersimpan di tabel baru `uji_kueri_cadangan_v2` (RLS aktif, tidak terbaca publik).
   - Jika ada galat, seluruh perubahan dibatalkan otomatis (dibungkus `begin ... commit`).

Yang berubah di dasbor admin (menu Ringkasan dan Uji 50 kueri) setelah dimuat ulang:

| Kartu | Sebelum | Sesudah |
|---|---|---|
| MRR penarikan | 0,71 | 0,86 |
| Jawaban bebas halusinasi | 98% | 98% (49/50; satu kasus Harian Fajar) |
| Daftar uji 50 kueri | kueri lama (PT Portal Upeks, tarif 45.000/36.000, dst.) | kueri v3 (No 1, 2, 44 sudah diganti) |

Catatan: angka ini hasil **purwarupa lokal** (ChromaDB). Uji langsung ke fungsi `tanya`/`wa` tayang
(komentar dosen #68) dilakukan terpisah setelah dokumen tayang diganti.

## 2. Mengembalikan isi lama (hanya bila perlu)

```sql
begin;
delete from public.uji_kueri;
insert into public.uji_kueri select * from public.uji_kueri_cadangan_v2;
commit;
```

## 3. Dokumen, potongan, dan F1 dasbor

Tidak perlu akun Supabase: Syfa mengganti dokumen lewat panel admin website (hapus 4 dokumen lama, unggah
3 poster v3 + GT dan Panduan PDF). Panel memanggil fungsi `indeks`, sehingga VDU dijalankan di tayang.

## 4. Guardrail di sistem tayang (#95) — JANGAN dijalankan sebelum Syfa memutuskan

`guardrail_tayang.patch` adalah DRAF perubahan Edge Functions (berkas baru `_shared/guardrail.ts`,
perubahan kecil di `tanya/index.ts` dan `_shared/inti.ts` yang dipakai `wa`). Draf ini belum diuji dengan
Deno karena tidak ada runtime JS di laptop Syfa. Bila nanti disetujui:

```sh
git apply sumber/hasil_v3/supabase/guardrail_tayang.patch
deno check supabase/functions/tanya/index.ts supabase/functions/wa/index.ts
supabase functions deploy tanya wa
```

Konsekuensi: jawaban web tidak lagi muncul per kata (streaming), tetapi sekaligus setelah diperiksa guardrail.
