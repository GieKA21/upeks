// Pengaman deterministik (guardrail) - port TypeScript dari sumber/guardrail.py (versi v3, 14 Des 2026).
// Dipasang di sistem tayang (fungsi tanya dan wa) pada 14 Des 2026 atas keputusan penulis (komentar dosen #95).
// A. Entitas lain  : kueri yang menyebut media/perusahaan lain ditolak sebelum LLM dipanggil.
// B. Nilai nol     : "Rp 0" yang disajikan sebagai tarif diganti; kalimat negasi dibiarkan; catatan netral.
// C. Nominal liar  : setiap nominal harus ada di konteks, atau hasil kali tarif konteks x angka di kueri,
//                    atau jumlah 2-3 nominal sah di jawaban; jika tidak, jawaban diganti rujukan ke staf.

export const KONTAK_STAF = "(0411) 457457 / 085396988079";
const PENGECUALIAN = ["fajar graha pena", "graha pena", "fajar makassar grafika", "media fajar grup",
  "media fajar group", "fajar grup", "fajar group",
  "fajar ujungpandang"]; // PT Fajar Ujungpandang Intermedia = penerbit Upeks (celah ditemukan saat uji WA produksi, 14 Des 2026)
const MEDIA_LAIN = ["fajar", "tribun", "tribun timur", "kompas", "radar makassar", "rakyat sulsel",
  "berita kota", "sindo", "jawa pos", "jawapos", "republika", "detik", "antara",
  "rcti", "sctv", "indosiar", "trans7", "trans 7", "trans tv", "metro tv", "tvri",
  "tvone", "tv one", "kompas tv", "inews", "mnc", "celebes", "pedoman rakyat"];
const NAMA_SENDIRI = new Set(["upeks", "ujungpandang", "ujung", "bisnis", "ini", "kalian", "kamu",
  "anda", "ta", "kita", "kami"]);
const POLA_MEDIA_UMUM = /\b(?:di|pada|milik|dari|untuk|ke)\s+(?:harian|koran|surat kabar|stasiun televisi|televisi|tv|radio|majalah|media|portal)\s+([a-z][\w-]*)/i;
const POLA_RUPIAH = /Rp\.?\s*(\d[\d.,]*)/gi;
const POLA_ANGKA_KUERI = /(?<![\w.,])(\d{1,4})(?![\d.,]\d)/g;
const POLA_NOL = /Rp\.?\s*0[0.,]*0*\b(?:\s*\/\s*mm\s*\/\s*kolom)?/gi;
const POLA_NEGASI = /\b(tidak|tak|bukan|tanpa)\b/i;
const BATAS_PENGALI = 3;
const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

export function entitasLain(kueri: string): string | null {
  let q = " " + (kueri ?? "").toLowerCase() + " ";
  for (const f of PENGECUALIAN) q = q.split(f).join(" ");
  for (const nama of MEDIA_LAIN) if (new RegExp("\\b" + esc(nama) + "\\b").test(q)) return nama;
  const m = POLA_MEDIA_UMUM.exec(q);
  if (m && !NAMA_SENDIRI.has(m[1].toLowerCase())) return m[1];
  return null;
}

export const pesanTolakEntitas = (nama: string) =>
  `Mohon maaf, Cbot Upeks hanya melayani informasi PT Ujungpandang Ekspres Harian Bisnis, sehingga tidak memiliki data mengenai "${nama.replace(/\b\w/g, (c) => c.toUpperCase())}".`;

function nilai(teksAngka: string): number {
  const bagian = teksAngka.split(/,(?=\d{1,2}\b)/)[0];
  const digit = bagian.replace(/\D/g, "");
  return digit ? parseInt(digit, 10) : 0;
}
const nominal = (teks: string): [string, number][] =>
  [...(teks ?? "").matchAll(POLA_RUPIAH)].map((m) => [m[0], nilai(m[1])]);

function angkaKueri(kueri: string): number[] {
  const s = new Set<number>();
  for (const m of (kueri ?? "").matchAll(POLA_ANGKA_KUERI)) { const a = parseInt(m[1], 10); if (a > 0 && a <= 5000) s.add(a); }
  return [...s].sort((x, y) => x - y);
}
function kombinasi<T>(xs: T[], r: number): T[][] {
  if (r === 0) return [[]];
  const out: T[][] = [];
  xs.forEach((x, i) => kombinasi(xs.slice(i + 1), r - 1).forEach((k) => out.push([x, ...k])));
  return out;
}
function nilaiTertelusur(konteks: Set<number>, kueri: string, jawaban: number[]): Set<number> {
  const sah = new Set(konteks);
  const angka = angkaKueri(kueri).slice(0, BATAS_PENGALI + 1);
  if (!angka.length) return sah;
  const penuh = angka.reduce((a, b) => a * b, 1);
  const antara = new Set<number>();
  for (let r = 1; r < angka.length; r++) for (const k of kombinasi(angka, r)) antara.add(k.reduce((a, b) => a * b, 1));
  const dj = new Set(jawaban);
  for (const v of konteks) {
    sah.add(v * penuh);
    if (dj.has(v * penuh)) for (const m of antara) sah.add(v * m);
  }
  return sah;
}
function gantiNol(teks: string): string {
  return teks.replace(POLA_NOL, (cocok: string, offset: number) => {
    const awal = Math.max(...[".", "!", "?", "\n"].map((c) => teks.lastIndexOf(c, offset - 1))) + 1;
    return POLA_NEGASI.test(teks.slice(awal, offset)) ? cocok : "tidak tercantum dalam dokumen resmi (perlu konfirmasi staf)";
  });
}

/** Aturan B dan C. Mengembalikan jawaban (mungkin diganti) dan daftar aturan yang terpicu. */
/** Aturan A dipakai sebelum pencarian; B dan C sesudah generasi, sebelum jawaban dikirim. */
export function periksaJawaban(jawaban: string, konteks: string, kueri = ""): { jawaban: string; terpicu: string[] } {
  const terpicu: string[] = [];
  const nk = new Set(nominal(konteks).map(([, v]) => v).filter((v) => v !== 0));
  const nj = nominal(jawaban).map(([, v]) => v).filter((v) => v !== 0);
  const sah = nilaiTertelusur(nk, kueri, nj);
  const dasar = [...new Set(nj.filter((v) => sah.has(v)))].sort((a, b) => a - b);
  for (const r of [2, 3]) for (const k of kombinasi(dasar, r)) sah.add(k.reduce((a, b) => a + b, 0));
  const liar = nominal(jawaban).filter(([, v]) => v !== 0 && !sah.has(v)).map(([t]) => t);
  if (liar.length) {
    terpicu.push("C:nominal_tidak_ada_di_konteks=" + liar.join("|"));
    return { jawaban: `Mohon maaf, Cbot Upeks belum dapat memastikan nominal tersebut dari dokumen resmi. Silakan konfirmasi langsung ke staf Divisi Iklan melalui ${KONTAK_STAF}.`, terpicu };
  }
  if (nominal(jawaban).some(([, v]) => v === 0)) {
    terpicu.push("B:placeholder_nol");
    jawaban = gantiNol(jawaban) + `\n\nCatatan: nilai Rp 0 tidak tercantum sebagai tarif dalam dokumen resmi. Silakan konfirmasi ke staf Divisi Iklan melalui ${KONTAK_STAF}.`;
  }
  return { jawaban, terpicu };
}
