"""Mengolah uji WhatsApp manual v3.1 (dikirim penulis dari HP, 14 Des 2026) dari log_kueri tayang (HANYA MEMBACA).
Pesan dicocokkan ke 50 kueri uji v3.1 berdasarkan teks yang sama persis (setelah normalisasi spasi/huruf besar);
pesan lain (sapaan, pesan bukan uji dari pihak lain) TIDAK disimpan dan tidak dihitung; hanya jumlahnya yang dicatat."""
import json, subprocess, pathlib, csv, re, sys, statistics as st
sys.stdout.reconfigure(encoding="utf-8")
AKAR = pathlib.Path(__file__).resolve().parents[2]; H = AKAR / "sumber/hasil_v3_1"; W = H / "wa"
SQL = ("select id, waktu, pertanyaan, jawaban, latensi_retrieval_s, latensi_generasi_s, latensi_total_s, galat, hasil "
       "from public.log_kueri where id > 328 and kanal = 'whatsapp' order by id")
o = subprocess.run([str(AKAR / "alat/supabase.exe"), "db", "query", "--remote=smnqwjpvajrxcifakrxt", "--read-only",
                    "--output-format", "json", SQL], capture_output=True, text=True, encoding="utf-8", timeout=120).stdout
rows = json.loads(o[o.index("{"):])["rows"]
norm = lambda s: re.sub(r"\s+", " ", s or "").strip().lower().rstrip("?.! ")
K = list(csv.DictReader(open(H / "kueri_uji_v3_1.csv", encoding="utf-8-sig"), delimiter=";"))
peta = {norm(k["Pertanyaan"]): k for k in K}
uji, bebas = [], []
for r in rows:
    k = peta.get(norm(r["pertanyaan"]))
    hasil = r["hasil"] if isinstance(r["hasil"], list) else json.loads(r["hasil"] or "[]")
    judul = [h["judul"] for h in sorted(hasil, key=lambda h: h["peringkat"])]
    d = {"Log_id": r["id"], "Waktu_UTC": str(r["waktu"])[:19], "Pertanyaan": r["pertanyaan"], "Jawaban_WA": r["jawaban"],
         "Latensi_Retrieval_s": r["latensi_retrieval_s"], "Latensi_Generasi_s": r["latensi_generasi_s"],
         "Latensi_Total_Server_s": r["latensi_total_s"], "Galat": r["galat"], "Sumber_Top6": " | ".join(judul)}
    if k:
        rank = next((i + 1 for i, j in enumerate(judul) if j == k["Target_Dokumen"]), None)
        d = {"No": k["No"], "Kategori": k["Kategori"], "Gaya_Bahasa": k["Gaya_Bahasa"], "Target_Dokumen": k["Target_Dokumen"],
             "Kunci_Jawaban": k["Kunci_Jawaban"],
             "Rank_Target_Dokumen": rank if rank else ("N/A" if k["Target_Dokumen"] == "TIDAK_ADA" else "tidak masuk top-6"), **d}
        uji.append(d)
    else: bebas.append(r["id"])
for nama, data in [("hasil_uji_wa_kueri_resmi.csv", uji)]:
    if data:
        with open(W / nama, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys()), delimiter=";"); w.writeheader(); w.writerows(data)
nos = sorted({int(d["No"]) for d in uji})
print("baris WA:", len(rows), "| kueri resmi:", len(uji), "(No unik:", len(nos), ") | pesan bukan kueri uji (dikecualikan, isinya tidak disimpan):", len(bebas))
print("No terkirim:", nos); print("No belum:", [n for n in range(1, 51) if n not in nos])
for nm in ["Latensi_Retrieval_s", "Latensi_Generasi_s", "Latensi_Total_Server_s"]:
    v = [float(d[nm]) for d in uji]
    if v: print(f"{nm}: rata-rata {st.mean(v):.2f} | median {st.median(v):.2f} | min {min(v):.2f} | maks {max(v):.2f} | <5 s {sum(x<5 for x in v)}/{len(v)}")
print("galat:", sum(1 for d in uji if d["Galat"]))
