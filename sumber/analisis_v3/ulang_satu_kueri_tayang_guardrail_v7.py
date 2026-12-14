"""Mengulang SATU kueri uji tayang v3.1 yang gagal karena galat jaringan klien (mis. DNS getaddrinfo),
lalu mengganti barisnya di hasil_v3_1/tayang_guardrail_v7/hasil_tayang_tanya_50.csv. Pemakaian: python ulang_satu_kueri_tayang_v3_1.py 36"""
import csv, pathlib, sys
SRC = pathlib.Path(__file__).with_name("uji_tayang_tanya_guardrail_v7.py").read_text(encoding="utf-8")
exec(SRC.split("kueri = list(")[0])  # memuat URL, KUNCI, KELUAR, tanya() versi guardrail (6 nilai)
no = sys.argv[1]
k = next(r for r in csv.DictReader(open(AKAR / "sumber/hasil_v3_1/kueri_uji_v3_1.csv", encoding="utf-8-sig"), delimiter=";") if r["No"] == no)
berkas = KELUAR / "hasil_tayang_tanya_50.csv"
rows = list(csv.DictReader(open(berkas, encoding="utf-8-sig"), delimiter=";")); kolom = list(rows[0].keys())
hits, teks, galat, lat, tk, gr = tanya(k["Pertanyaan"])
judul = [h["judul"] for h in hits]
rank = next((i + 1 for i, j in enumerate(judul) if j == k["Target_Dokumen"]), None)
baru = {"No": no, "Kategori": k["Kategori"], "Gaya_Bahasa": k["Gaya_Bahasa"], "Target_Dokumen": k["Target_Dokumen"],
    "Pertanyaan": k["Pertanyaan"], "Jawaban_Tayang": teks, "Dokumen_Top1": judul[0] if judul else "",
    "Rank_Target_Dokumen": rank if rank else ("N/A" if k["Target_Dokumen"] == "TIDAK_ADA" else "tidak masuk top-6"),
    "Reciprocal_Rank": "" if k["Target_Dokumen"] == "TIDAK_ADA" else (round(1 / rank, 4) if rank else 0),
    "Latensi_Klien_Detik": round(tk, 3), "Latensi_Server_Total": round(lat.get("total", 0), 3),
    "Latensi_Retrieval": round(lat.get("retrieval", 0), 3), "Latensi_Generasi": round(lat.get("generasi", 0), 3),
    "Galat": galat, "Guardrail_Terpicu": " ; ".join(gr), "Sumber_Top6": " | ".join(f'{h["judul"]}#{h.get("halaman") or "-"}' for h in hits)}
rows = [baru if r["No"] == no else r for r in rows]
with open(berkas, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=kolom, delimiter=";"); w.writeheader(); w.writerows(rows)
print(f"{no} diulang: rank={rank} {tk:.2f}s galat={galat!r}\n{teks}")
