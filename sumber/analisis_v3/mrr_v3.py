"""MRR Ketat dan MRR Longgar v3 (40 kueri in-domain) dari konteks yang DISIMPAN saat uji 50 kueri
(hasil_v3/konteks_50_kueri.json), sehingga identik dengan penarikan yang dipakai menjawab.
- Ketat              : peringkat potongan pertama yang berasal dari dokumen target.
- Longgar (potongan) : peringkat potongan pertama (dokumen mana pun) yang MEMUAT kunci jawaban
                       (penanda di analisis_v3/kunci_v3.py; komentar #75).
- Longgar (dokumen)  : peringkat potongan pertama yang berasal dari dokumen mana pun yang memuat
                       kunci jawaban di salah satu potongannya (definisi v1/v2 "answer-bearing document").
Tabel per kueri menyimpan status pemuat jawaban untuk setiap peringkat 1-6 agar dapat dihitung ulang."""
import csv, json, os, sys, collections
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rag_engine as RE
from kunci_v3 import memuat, COCOK
H = os.path.join(B, "hasil_v3")
K = json.load(open(os.path.join(H, "konteks_50_kueri.json"), encoding="utf-8"))
R = {int(r["No"]): r for r in csv.DictReader(open(os.path.join(H, "hasil_evaluasi_50_kueri.csv"), encoding="utf-8-sig"), delimiter=";")}
S = {'Profil Perusahaan': 'P1', 'Tarif Iklan dan Berlangganan': 'P2', 'Persyaratan Administrasi dan Pemasangan': 'P3',
     'Panduan Layanan Periklanan dan Sirkulasi Upeks': 'PDF'}
semua = RE._dapatkan_db().get(include=["documents", "metadatas"])
teks_dok = collections.defaultdict(list)
for t, m in zip(semua["documents"], semua["metadatas"]):
    teks_dok[m["judul"]].append(t)
out, agg = [], collections.defaultdict(lambda: {"k": [], "lp": [], "ld": []})
gaya = collections.defaultdict(lambda: {"k": [], "lp": []})
for k in K:
    no = k["No"]; r = R[no]
    if r["Kategori"] != "In-Domain":
        continue
    t = r["Target_Dokumen"]; P = k["Potongan"]
    dok_pembawa = {d for d, ts in teks_dok.items() if any(memuat(x, no) for x in ts)}
    rk = next((p["Peringkat"] for p in P if p["Dokumen"] == t), 0)
    rlp = next((p["Peringkat"] for p in P if memuat(p["Teks"], no)), 0)
    rld = next((p["Peringkat"] for p in P if p["Dokumen"] in dok_pembawa), 0)
    for key, v in (("k", rk), ("lp", rlp), ("ld", rld)):
        agg[t][key].append(1 / v if v else 0.0)
    gaya[r["Gaya_Bahasa"]]["k"].append(1 / rk if rk else 0.0); gaya[r["Gaya_Bahasa"]]["lp"].append(1 / rlp if rlp else 0.0)
    rec = {"No": no, "Gaya": r["Gaya_Bahasa"], "Target": S[t], "Pertanyaan": r["Pertanyaan"],
           "Penanda_kunci": " | ".join("+".join(a) if isinstance(a, tuple) else a for a in COCOK[no]),
           "Dokumen_pemuat_jawaban": ", ".join(sorted(S[d] for d in dok_pembawa)) or "-"}
    for p in P:
        rec[f"R{p['Peringkat']}_potongan"] = p["id"]
        rec[f"R{p['Peringkat']}_pemuat"] = "Ya" if memuat(p["Teks"], no) else "Tidak"
    rec.update(Rank_ketat=rk, Rank_longgar_potongan=rlp, Rank_longgar_dokumen=rld, Rank_ketat_uji50=r["Rank_Target"])
    out.append(rec)
with open(os.path.join(H, "mrr_ketat_longgar_v3.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter=";"); w.writeheader(); w.writerows(out)
def m(x): return sum(x) / len(x)
print(f"{'Dokumen target':48s} n  Top1  R@6  MRR_ketat  MRR_longgar_pot  MRR_longgar_dok")
for t, a in agg.items():
    print(f"{t:48s} {len(a['k'])} {sum(1 for x in a['k'] if x == 1):4d} {sum(1 for x in a['k'] if x > 0):4d}   {m(a['k']):.4f}     {m(a['lp']):.4f}           {m(a['ld']):.4f}")
Kk = [x for a in agg.values() for x in a["k"]]; Lp = [x for a in agg.values() for x in a["lp"]]; Ld = [x for a in agg.values() for x in a["ld"]]
print(f"TOTAL 40: MRR ketat={m(Kk):.4f} (Top-1 {sum(1 for x in Kk if x == 1)}/40, Recall@6 {sum(1 for x in Kk if x > 0)}/40)")
print(f"          MRR longgar potongan={m(Lp):.4f} (Top-1 {sum(1 for x in Lp if x == 1)}/40, tanpa pemuat jawaban di top-6: {sum(1 for x in Lp if x == 0)})")
print(f"          MRR longgar dokumen={m(Ld):.4f} (Top-1 {sum(1 for x in Ld if x == 1)}/40)")
for g, a in gaya.items():
    print(f"  Gaya {g:8s} n={len(a['k'])} MRR ketat={m(a['k']):.4f} Top-1={sum(1 for x in a['k'] if x == 1)} Recall@6={sum(1 for x in a['k'] if x > 0)} | longgar potongan={m(a['lp']):.4f}")
print("Kueri tanpa potongan pemuat jawaban di top-6:", [o["No"] for o in out if o["Rank_longgar_potongan"] == 0])
print("Kueri tanpa dokumen target di top-6:", [o["No"] for o in out if o["Rank_ketat"] == 0])
print("Selisih peringkat ketat dengan CSV uji 50:", [o["No"] for o in out if str(o["Rank_ketat"]) != str(o["Rank_ketat_uji50"])])
