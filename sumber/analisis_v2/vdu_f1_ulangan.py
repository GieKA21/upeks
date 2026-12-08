"""Uji VDU v2: F1 kata (fungsi sama dengan rag_engine.hitung_akurasi_f1) untuk
ekstraksi resmi (run 1, yang diindeks) ditambah 2 ulangan ekstraksi, terhadap GT v2 dan GT v1.
Ulangan TIDAK diindeks; hanya untuk melaporkan variasi keluaran VDU (temperature 0)."""
import os, sys, json, statistics
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rag_engine import hitung_akurasi_f1
from vdu_extractor import extract_text_from_image

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(B, "hasil_v2", "vdu_ulangan")
os.makedirs(OUT, exist_ok=True)
baca = lambda p: open(p, encoding="utf-8-sig").read()
hasil = {}
for i in (1, 2, 3):
    runs = [baca(os.path.join(B, f"data/ekstraksi/doc-{i}.md"))]
    for k in (2, 3):
        jalur = os.path.join(OUT, f"doc-{i}_run{k}.md")
        if not os.path.exists(jalur):
            t = extract_text_from_image(os.path.join(B, f"data/images/{i}.png"))
            open(jalur, "w", encoding="utf-8").write(t)
        runs.append(baca(jalur))
    gt2 = baca(os.path.join(B, f"data/ground_truth/{i}_gt.txt"))
    gt1 = baca(os.path.join(B, f"data/ground_truth/v1/{i}_gt.txt"))
    f2 = [hitung_akurasi_f1(r, gt2) for r in runs]
    f1 = [hitung_akurasi_f1(r, gt1) for r in runs]
    hasil[i] = {"GT_v2": f2, "GT_v1": f1}
    print(f"{i}.png GT v2: run1={f2[0]:.2f} run2={f2[1]:.2f} run3={f2[2]:.2f} rerata={statistics.mean(f2):.2f} sd={statistics.stdev(f2):.2f}"
          f" | GT v1: run1={f1[0]:.2f} rerata={statistics.mean(f1):.2f}")
for g in ("GT_v2", "GT_v1"):
    r1 = statistics.mean(hasil[i][g][0] for i in (1, 2, 3))
    allm = statistics.mean(statistics.mean(hasil[i][g]) for i in (1, 2, 3))
    print(f"Makro {g}: run1 (diindeks)={r1:.2f} | rerata 3 run={allm:.2f}")
json.dump(hasil, open(os.path.join(B, "hasil_v2", "vdu_f1_ulangan.json"), "w"), indent=2)
