"""MRR Ketat dan MRR Longgar (answer-bearing) v2 untuk 40 kueri in-domain.

Penarikan top-6 diulang langsung ke ChromaDB (tanpa LLM) agar teks setiap potongan bisa diperiksa.
- Ketat  : peringkat pertama potongan yang berasal dari dokumen target.
- Longgar: peringkat pertama potongan (dari dokumen mana pun) yang memuat KUNCI jawaban utama
           kueri tersebut (pencocokan teks, huruf kecil). Kunci ditetapkan dari dokumen sumber
           dan dicantumkan di CSV agar dapat diperiksa ulang penguji.
Aturan ini menggantikan berkas penilaian answer-bearing v1 yang tidak tersedia."""
import csv, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rag_engine as RE

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KUNCI = {
 1: ["ujungpandang intermedia"], 2: ["1 januari 2021"], 3: ["pebisnis sukses"], 4: ["urip sumoharjo"],
 5: ["buyung maksum"], 6: ["rusli siri"], 7: ["457457"], 8: ["gmail.com"], 9: ["pattene"], 10: ["tiktok"],
 11: ["45.000"], 12: ["36.000"], 13: ["mungil"], 14: ["duka cita"], 15: ["seremoni"], 16: ["13.000"],
 17: ["80.000"], 18: ["ongkos kirim"], 19: ["4.000 / eksemplar", "4.000/eksemplar", "rp 4.000"], 20: ["mungil"],
 21: ["npwp"], 22: ["faktur pajak"], 23: ["h-2"], 24: ["300dpi", "300 dpi"], 25: ["full payment"],
 26: ["formulir berlangganan"], 27: ["name card"], 28: ["loper"], 29: ["memungut"], 30: ["purchase order"],
 31: ["sirua"], 32: ["22 agustus 2007"], 33: ["tender"], 34: ["samsofian"], 35: ["syahruddin", "asparwandi"],
 36: ["ppn"], 37: ["broadsheet"], 38: ["sesi i"], 39: ["herwin", "fotografer"], 40: ["risal"],
}
SING = {'Profil Perusahaan': 'P1', 'Tarif Iklan dan Berlangganan': 'P2',
        'Persyaratan Administrasi dan Pemasangan': 'P3', 'File Regulasi': 'PDF'}
rows = list(csv.DictReader(open(os.path.join(B, "hasil_evaluasi_50_kueri.csv"), encoding="utf-8-sig"), delimiter=";"))
db = RE._dapatkan_db()
out, agg = [], {}
for r in rows:
    if r["Kategori"] != "In-Domain":
        continue
    no = int(r["No"]); t = r["Target_Dokumen"]
    hits = db.similarity_search_with_score(r["Pertanyaan"], k=RE.TOP_K)
    jud = [(d.metadata or {}).get("judul") for d, _ in hits]
    teks = [d.page_content.lower() for d, _ in hits]
    rk = next((i + 1 for i, j in enumerate(jud) if j == t), 0)
    rl = next((i + 1 for i, x in enumerate(teks) if any(k in x for k in KUNCI[no])), 0)
    a = agg.setdefault(t, {"k": [], "l": []}); a["k"].append(1 / rk if rk else 0); a["l"].append(1 / rl if rl else 0)
    out.append({"No": no, "Gaya": r["Gaya_Bahasa"], "Target": SING[t], "Pertanyaan": r["Pertanyaan"],
                "Top6": " > ".join(SING.get(j, str(j)) for j in jud), "Rank_ketat": rk,
                "Kunci_jawaban": " | ".join(KUNCI[no]), "Rank_longgar": rl,
                "Dok_pembawa_jawaban": SING.get(jud[rl - 1], "") if rl else "-",
                "Rank_ketat_log": r["Rank_Target"]})
w = csv.DictWriter(open(os.path.join(B, "hasil_v2", "mrr_ketat_longgar_v2.csv"), "w", newline="", encoding="utf-8-sig"),
                   fieldnames=list(out[0].keys()), delimiter=";")
w.writeheader(); w.writerows(out)
K = [x for a in agg.values() for x in a["k"]]; L = [x for a in agg.values() for x in a["l"]]
for t, a in agg.items():
    print(f"{t:42s} MRR ketat={sum(a['k'])/len(a['k']):.4f} longgar={sum(a['l'])/len(a['l']):.4f}")
print(f"TOTAL 40: MRR ketat={sum(K)/40:.4f} | MRR longgar={sum(L)/40:.4f} | longgar top1={sum(1 for x in L if x==1)} | tanpa pembawa jawaban={sum(1 for x in L if x==0)}")
beda = [o["No"] for o in out if str(o["Rank_ketat"]) != str(o["Rank_ketat_log"])]
print("Kueri yang peringkat ketatnya berbeda dari log uji 50:", beda)
