"""Indeks ulang ChromaDB dari nol untuk data v3.1 (PDF Panduan direvisi 14 Des 2026).
Poster TIDAK diekstrak ulang: gambar tidak berubah, jadi potongan dibangun dari ekstraksi VDU v3 yang tersimpan
(data/ekstraksi/doc-1..3.md) agar F1 VDU tetap sebanding. PDF diekstrak ulang (PyPDFLoader) lewat doc_manager."""
import os, sys, collections
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B); os.chdir(B)
assert not os.path.exists("vector_db"), "vector_db harus kosong/tidak ada sebelum indeks ulang"
import rag_engine as rag, doc_manager as dm
reg = dm.muat_registri()
for d in ("doc-1", "doc-2", "doc-3"):
    e = dm._cari_di(reg, d); teks = dm.baca_ekstraksi(d); chunks = rag.pecah_teks(teks)
    md = [{"doc_id": d, "judul": e["judul"], "source": e["berkas"], "type": "image", "chunk": i} for i in range(len(chunks))]
    n = rag._simpan_chunks(d, chunks, md); e.update(status_indeks="terindeks", jumlah_chunk=n, catatan="")
    print(d, e["judul"], "potongan", n, "F1", e.get("akurasi_f1"), "(ekstraksi VDU v3 dipakai ulang)")
dm.simpan_registri(reg)
e = dm.indeks_dokumen("doc-4"); print("doc-4", e["judul"], "potongan", e["jumlah_chunk"], e["status_indeks"], e["catatan"])
print("total vektor", rag.jumlah_vektor())
m = rag._dapatkan_db().get(include=["metadatas"])["metadatas"]
print(collections.Counter(x["doc_id"] for x in m))
