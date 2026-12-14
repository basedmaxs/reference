#!/usr/bin/env python3
"""script_timing.py - periksa apakah narasi muat di durasi tiap shot.

Masukan (pilih satu):
  * berkas markdown berisi tabel "Daftar shot" dengan kolom Waktu dan Narasi
      | Waktu | Visual | Cara membuat | Narasi | Teks layar |
      | 0-4   | ...    | ...          | Dia membangun rumah ... | ... |
    Waktu boleh "0-4", "4-11.5", atau "00:04-00:11".
  * berkas JSON: [{"start": 0, "end": 4, "text": "..."}, ...]

Cara pakai:
    python3 script_timing.py naskah.md [--lang id|en] [--rate 2.6] [--tolerance 0.15] [--strict] [--json]

Aturan yang dicek per baris:
  - kata per detik di atas batas (--rate, default id 2.6, en 3.7)  -> "TERLALU PADAT" + berapa kata dipotong
  - kata per detik di bawah 1.0 padahal ada narasi             -> "RENGGANG"
  - baris tanpa narasi                                              -> "KOSONG" (hanya info)
  - celah atau tumpang tindih antar baris                           -> "CELAH x dtk" / "TUMPANG TINDIH x dtk"
Ringkasan: total kata, durasi, rata-rata kata per detik, perkiraan durasi baca pada --rate.

Catatan: default 3.7 kata/dtk (Inggris) berasal dari 20 video rujukan. Default 2.6 untuk Indonesia adalah
dugaan konservatif: ukur kecepatan suara TTS atau pengisi suara Anda dengan --calibrate DETIK JUMLAH_KATA,
lalu pakai angkanya di --rate.
"""
import argparse
import json
import re
import sys

RATE_DEFAULT = {"en": 3.7, "id": 2.6}


def parse_time(tok):
    tok = tok.strip().replace(",", ".")
    if ":" in tok:
        parts = [float(x) for x in tok.split(":")]
        sec = 0.0
        for p in parts:
            sec = sec * 60 + p
        return sec
    return float(tok)


def count_words(text):
    """Hitung kata sebenarnya: token yang mengandung huruf atau angka (tanda baca dan 'dan lain-lain' tidak dihitung ganda)."""
    text = re.sub(r"\[[^\]]*\]", " ", text)          # catatan dalam [ ] bukan narasi
    text = re.sub(r"\(maks[^)]*\)", " ", text)       # placeholder "(maks N kata)" dari shotlist.py bukan narasi
    return len([t for t in re.split(r"\s+", text.strip()) if re.search(r"\w", t)])


def parse_markdown(path):
    rows = []
    header = None
    for line in open(path, encoding="utf-8"):
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        low = [c.lower() for c in cells]
        if "waktu" in low and any("narasi" in c for c in low):
            header = low
            continue
        if header is None or set("".join(cells)) <= set("-: "):
            continue
        if len(cells) < len(header):
            continue
        t = cells[header.index("waktu")]
        m = re.match(r"^([\d:.,]+)\s*[-\u2013]\s*([\d:.,]+)$", t)
        if not m:
            continue
        ni = next(i for i, c in enumerate(header) if "narasi" in c)
        rows.append({"start": parse_time(m[1]), "end": parse_time(m[2]), "text": cells[ni]})
    if header is None:
        sys.exit("tabel dengan kolom 'Waktu' dan 'Narasi' tidak ditemukan")
    return rows


def load(path):
    if path.endswith(".json"):
        return json.load(open(path, encoding="utf-8"))
    return parse_markdown(path)


def check(rows, rate, tol):
    out, prev_end = [], None
    for r in rows:
        dur = r["end"] - r["start"]
        words = count_words(r["text"]) if r["text"] not in ("-", "") else 0
        wps = words / dur if dur > 0 else float("inf")
        flags = []
        if prev_end is not None:
            gap = r["start"] - prev_end
            if gap > tol:
                flags.append(f"CELAH {gap:.1f} dtk")
            elif gap < -tol:
                flags.append(f"TUMPANG TINDIH {-gap:.1f} dtk")
        if words == 0:
            flags.append("KOSONG")
        elif wps > rate:
            cut = words - int(rate * dur)
            flags.append(f"TERLALU PADAT (potong sekitar {cut} kata atau perpanjang {words / rate - dur:.1f} dtk)")
        elif wps < 1.0:
            flags.append("RENGGANG")
        out.append({"start": r["start"], "end": r["end"], "dur": round(dur, 2), "words": words,
                    "wps": round(wps, 2), "flags": flags})
        prev_end = r["end"]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--lang", choices=["id", "en"], default="id")
    ap.add_argument("--rate", type=float, help="batas kata per detik (default sesuai --lang)")
    ap.add_argument("--tolerance", type=float, default=0.15, help="toleransi celah antar baris (detik)")
    ap.add_argument("--strict", action="store_true", help="keluar dengan kode 1 jika ada TERLALU PADAT atau tumpang tindih")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--calibrate", nargs=2, type=float, metavar=("DETIK", "KATA"),
                    help="hitung kecepatan bicara dari rekaman contoh dan keluar")
    a = ap.parse_args()
    if a.calibrate:
        print(f"kecepatan bicara: {a.calibrate[1] / a.calibrate[0]:.2f} kata/dtk -> pakai --rate {a.calibrate[1] / a.calibrate[0] * 0.95:.2f}")
        return
    if not a.file:
        ap.error("beri berkas naskah")
    rate = a.rate or RATE_DEFAULT[a.lang]
    res = check(load(a.file), rate, a.tolerance)
    total_w = sum(r["words"] for r in res)
    span = res[-1]["end"] - res[0]["start"]
    summary = {"rows": len(res), "total_words": total_w, "span_s": round(span, 1),
               "avg_wps": round(total_w / span, 2) if span else 0, "limit_wps": rate,
               "estimated_read_s": round(total_w / rate, 1),
               "problems": sum(any(f.startswith(("TERLALU", "TUMPANG")) for f in r["flags"]) for r in res)}
    if a.json:
        print(json.dumps({"summary": summary, "rows": res}, ensure_ascii=False, indent=1))
    else:
        print(f"{'Waktu':>11} {'dtk':>5} {'kata':>5} {'k/dtk':>6}  catatan")
        for r in res:
            print(f"{r['start']:5.1f}-{r['end']:<5.1f} {r['dur']:5.1f} {r['words']:5d} {r['wps']:6.2f}  {'; '.join(r['flags'])}")
        print(f"\nTotal {summary['total_words']} kata dalam {summary['span_s']} dtk "
              f"(rata-rata {summary['avg_wps']} k/dtk, batas {rate}); perkiraan baca {summary['estimated_read_s']} dtk; "
              f"{summary['problems']} baris bermasalah")
    if a.strict and summary["problems"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
