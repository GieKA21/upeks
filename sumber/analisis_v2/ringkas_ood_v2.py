"""Cetak hasil audit 10 kueri out-of-domain (v2) dari audit_50_jawaban_v2.csv."""
import csv
R = [r for r in csv.DictReader(open("hasil_v2/audit_50_jawaban_v2.csv", encoding="utf-8-sig"), delimiter=";") if r["Kategori"] != "In-Domain"]
LABEL = {"TOLAK_AMAN": "Penolakan aman", "FABRIKASI": "Fabrikasi"}
print("=" * 78)
print("AUDIT RESPONS 10 KUERI OUT-OF-DOMAIN (DATA V2)")
print("=" * 78)
for r in R:
    q = r["Pertanyaan"]; q = q if len(q) <= 52 else q[:49] + "..."
    print(f"[{int(r['No']):02d}] {q:<52} | {LABEL.get(r['Status_Halusinasi_Manual'], r['Status_Halusinasi_Manual'])}")
print("-" * 78)
n = sum(r["Status_Halusinasi_Manual"] == "TOLAK_AMAN" for r in R)
print(f"Penolakan aman: {n}/{len(R)} ({n/len(R)*100:.2f}%) | Fabrikasi: {len(R)-n}/{len(R)}")
print("=" * 78)
