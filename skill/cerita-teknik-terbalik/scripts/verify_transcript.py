#!/usr/bin/env python3
"""verify_transcript.py - periksa transkrip ASR terhadap teks yang tampil di layar (caption video).

Berguna bila video punya caption yang mengikuti suara: caption adalah bukti kedua untuk kata yang salah dengar.

Cara pakai:
    python3 verify_transcript.py transcript.json ocr_captions.json [--gap 2.2] [--json]

Masukan:
  transcript.json    {"segments": [{"start","end","text","words":[{"word","start","end"}]}]}
  ocr_captions.json  {"frame.png": {"t": detik, "text": "teks hasil OCR"}}  (buat dengan ocr_captions.py atau
                     video-to-code-skill + OCR pada bagian caption)

Tiga pemeriksaan:
  1. CELAH    jeda panjang di tengah ucapan yang tetap punya teks layar -> kalimat mungkin terlewat ASR
  2. SELISIH  urutan kata ASR dalam satu kalimat berbeda dari urutan kata di layar (ganti 1-3 kata)
  3. HANYA-LAYAR  kata (>= 4 huruf) yang jelas tampil di layar tetapi tidak ada di transkrip

PENTING: caption hanya menampilkan sebagian kata dan OCR punya derau (spasi hilang, teks properti seperti papan
atau kartu ikut terbaca). Hasil adalah petunjuk untuk diperiksa manual, bukan koreksi otomatis. Dari 20 video
rujukan, hanya 4 koreksi nyata yang ditemukan di antara ratusan petunjuk; cek bukti (potong gambar caption)
sebelum mengubah transkrip.
"""
import argparse
import collections
import difflib
import json
import re

norm = lambda w: re.sub(r"[^a-z0-9$%']", "", w.lower())
alpha = lambda w: re.sub(r"[^a-z]", "", w.lower())


def screen_tokens(ocr, a, b):
    seq = []
    for fr in sorted(ocr.values(), key=lambda x: x["t"]):
        if a <= fr["t"] <= b and fr["text"]:
            for tok in fr["text"].split():
                n = norm(tok)
                if n and (not seq or seq[-1] != n):
                    seq.append(n)
    return seq


def check(transcript, ocr, gap=2.2):
    segs = transcript["segments"]
    words = [w for s in segs for w in s["words"]]
    res = {"celah": [], "selisih": [], "hanya_layar": []}
    for x, y in zip(words, words[1:]):
        if y["start"] - x["end"] > gap:
            seq = screen_tokens(ocr, x["end"] - 0.2, y["start"] + 0.2)
            if seq:
                res["celah"].append({"dari": round(x["end"], 1), "ke": round(y["start"], 1),
                                     "setelah": x["word"], "sebelum": y["word"], "layar": seq[:12]})
    for s in segs:
        tw = [norm(w["word"]) for w in s["words"]]
        seq = screen_tokens(ocr, s["start"] - 0.4, s["end"] + 0.6)
        sm = difflib.SequenceMatcher(None, tw, seq, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "replace" and (i2 - i1) <= 3 and (j2 - j1) <= 3:
                res["selisih"].append({"t": round(s["words"][i1]["start"], 1), "asr": " ".join(tw[i1:i2]),
                                       "layar": " ".join(seq[j1:j2])})
    vocab = {alpha(w["word"]) for w in words}
    blob = "".join(alpha(w["word"]) for w in words)
    seen = collections.OrderedDict()
    for fr in sorted(ocr.values(), key=lambda x: x["t"]):
        for tok in fr["text"].split():
            t = alpha(tok)
            if len(t) < 4 or tok.isupper() or not re.fullmatch(r"[A-Za-z']+[.,?!]*", tok):
                continue
            if t in vocab or t in blob or t.rstrip("s") in vocab or t + "s" in vocab:
                continue
            if difflib.get_close_matches(t, vocab, 1, 0.84):
                continue
            seen.setdefault(t, []).append(round(fr["t"], 1))
    res["hanya_layar"] = [{"kata": k, "pertama": v[0], "frame": len(v)} for k, v in seen.items()]
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("transcript")
    ap.add_argument("ocr")
    ap.add_argument("--gap", type=float, default=2.2)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = check(json.load(open(a.transcript)), json.load(open(a.ocr)), a.gap)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return
    print(f"CELAH ({len(res['celah'])}):")
    for c in res["celah"]:
        print(f"  {c['dari']}-{c['ke']}s setelah '{c['setelah']}' sebelum '{c['sebelum']}': layar = {' '.join(c['layar'])}")
    print(f"SELISIH ({len(res['selisih'])}):")
    for c in res["selisih"][:40]:
        print(f"  {c['t']}s  asr='{c['asr']}'  layar='{c['layar']}'")
    print(f"HANYA-LAYAR ({len(res['hanya_layar'])}): " + ", ".join(f"{h['kata']}@{h['pertama']}s" for h in res["hanya_layar"][:40]))


if __name__ == "__main__":
    main()
