"""Membuat hasil_v3/supabase/ganti_uji_kueri_v3_1.sql dari hasil uji 50 kueri purwarupa v3.1.
Kolom status memakai label audit USULAN (audit_50_jawaban_v3_1_usulan.csv), dipetakan ke format
status dasbor ('Patuh (...)' / 'Halusinasi (...)')."""
import csv, os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = os.path.join(B, "hasil_v3_1")
PETA = {"DUKUNG": "Patuh (Faktual & Lengkap)", "SEBAGIAN": "Patuh (Faktual Sebagian)",
        "TIDAK": "Halusinasi (Jawaban Keliru)", "TOLAK_KELIRU": "Patuh (Abstain Aman)",
        "TOLAK_AMAN": "Patuh (Penolakan Aman)", "FABRIKASI": "Halusinasi (Entity Confusion)"}
q = lambda s: "'" + str(s).replace("'", "''") + "'"
R = list(csv.DictReader(open(os.path.join(H, "audit_50_jawaban_v3_1_usulan.csv"), encoding="utf-8-sig"), delimiter=";"))
baris = []
for r in R:
    rank = r["Rank_Target"].strip()
    rank = "null" if rank in ("", "0", "-", "N/A") else str(int(float(rank)))
    baris.append(f"({int(r['No'])}, {q(r['Kategori'])}, {q(r['Gaya_Bahasa'])}, {q(r['Target_Dokumen'])}, {q(r['Pertanyaan'])}, "
                 f"{q(r['Jawaban_AI'])}, {rank}, {float(r['Latensi_Detik']):.3f}, {q(PETA[r['Label_audit_usulan']])})")
sql = f"""-- Ganti isi tabel uji_kueri dengan hasil uji 50 kueri purwarupa v3.1 (14 Desember 2026, PDF Panduan direvisi).
-- Data v3.1: poster 1-3 + PDF "Panduan Layanan Periklanan dan Sirkulasi Upeks" revisi (8-12 halaman, jenis iklan diperpanjang); kueri 1, 2, 44 diganti.
-- Kolom status = label audit USULAN (belum diverifikasi), dipetakan:
--   DUKUNG -> Patuh (Faktual & Lengkap); SEBAGIAN -> Patuh (Faktual Sebagian); TOLAK_KELIRU -> Patuh (Abstain Aman);
--   TOLAK_AMAN -> Patuh (Penolakan Aman); TIDAK -> Halusinasi (Jawaban Keliru); FABRIKASI -> Halusinasi (Entity Confusion).
-- Isi lama dicadangkan dulu ke tabel public.uji_kueri_cadangan_sebelum_v3_1 (tabel cadangan baru; tidak menimpa cadangan lain).
-- Jalankan seluruh berkas sekaligus di Supabase -> SQL Editor.
begin;
create table public.uji_kueri_cadangan_sebelum_v3_1 as table public.uji_kueri;
alter table public.uji_kueri_cadangan_sebelum_v3_1 enable row level security;
delete from public.uji_kueri;
insert into public.uji_kueri (no, kategori, gaya_bahasa, target_dokumen, pertanyaan, jawaban_ai, rank_target, latensi_detik, status) values
{(","+chr(10)).join(baris)};
commit;
select count(*) as jumlah_baris_baru from public.uji_kueri;
select count(*) as jumlah_baris_cadangan from public.uji_kueri_cadangan_sebelum_v3_1;
"""
os.makedirs(os.path.join(H, "supabase"), exist_ok=True)
open(os.path.join(H, "supabase", "ganti_uji_kueri_v3_1.sql"), "w", encoding="utf-8").write(sql)
from collections import Counter
print(len(baris), Counter(PETA[r["Label_audit_usulan"]] for r in R))
ind = [r for r in R if r["Kategori"] == "In-Domain"]
print("MRR in-domain (rank null=0):", round(sum(1/int(float(r["Rank_Target"])) for r in ind if r["Rank_Target"].strip() not in ("", "0", "-", "N/A"))/len(ind), 4))
