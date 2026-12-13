"""Latensi purwarupa v3 dari hasil_v3/hasil_evaluasi_50_kueri.csv (50 kueri, satu sesi, kanal evaluasi_50)."""
import csv, os, statistics as st
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = list(csv.DictReader(open(os.path.join(B, "hasil_v3", "hasil_evaluasi_50_kueri.csv"), encoding="utf-8-sig"), delimiter=";"))
def ring(x):
    x = sorted(x); p90 = x[int(round(0.9 * (len(x) - 1)))]
    return f"mean={st.mean(x):.2f} med={st.median(x):.2f} p90={p90:.2f} min={x[0]:.2f} max={x[-1]:.2f}"
t = [float(r["Latensi_Detik"]) for r in R]
print(f"evaluasi_50 v3 n={len(t)} total: {ring(t)} >5s={sum(1 for v in t if v > 5)} galat={sum(int(r['Galat']) for r in R)}")
print("  retrieval:", ring([float(r["Latensi_Retrieval"]) for r in R]))
print("  generasi :", ring([float(r["Latensi_Generasi"]) for r in R]))
print("  kueri >5 dtk:", [(r["No"], r["Latensi_Detik"]) for r in R if float(r["Latensi_Detik"]) > 5])
for k in ("In-Domain", "Out-of-Domain"):
    print(f"  {k}: {ring([float(r['Latensi_Detik']) for r in R if r['Kategori'] == k])}")
