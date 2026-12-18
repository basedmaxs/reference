#!/usr/bin/env python3
"""narration_stats.py - ukur gaya naskah dari transkrip bertanda baca (kalimat, tempo, penanda alur).

Cara pakai:
    python3 narration_stats.py transcript.json [transcript2.json ...] [-o stats.json] [--markers "You see,But,So"]
    python3 narration_stats.py --glob "archive/*/analysis/transcript.json" -o stats.json

Format transcript.json: {"segments": [{"start": s, "end": e, "text": "...", "words": [{"word", "start", "end"}]}]}
(keluaran video-to-code-skill atau modul whisper pengganti). Untuk naskah tulisan sendiri, buat JSON yang sama
atau pakai script_timing.py.

Yang dihitung per video:
  jumlah kalimat, kata, kata per detik, kata per kalimat (median, maks), panjang kalimat pertama dan terakhir,
  posisi relatif (0-1 dari durasi) penanda alur (default: "You see", "But", "So", "Then", "And"),
  posisi relatif tanda tanya pertama, porsi kalimat yang diawali penghubung.
Lalu ringkasan lintas video (median).
"""
import argparse
import glob
import json
import re
import statistics as st

DEFAULT_MARKERS = ["You see", "But", "So", "Then", "And", "Now", "Except", "Meanwhile"]


def sentences(segments):
    """Segmen sudah per kalimat (berakhir . ? !). Gabungkan bila ada yang terpotong tanpa tanda baca."""
    out, buf = [], None
    for s in segments:
        text = s["text"].strip()
        if not text:
            continue
        if buf is None:
            buf = {"start": s["start"], "end": s["end"], "text": text}
        else:
            buf["end"] = s["end"]
            buf["text"] += " " + text
        if re.search(r"[.?!][\"')]*$", text):
            out.append(buf)
            buf = None
    if buf:
        out.append(buf)
    return out


def analyze(path, markers):
    data = json.load(open(path))
    sents = sentences(data["segments"])
    if not sents:
        return None
    t0, t1 = sents[0]["start"], sents[-1]["end"]
    dur = max(t1 - t0, 1e-6)
    wc = [len(s["text"].split()) for s in sents]
    words = sum(wc)
    rel = lambda t: round((t - t0) / dur, 3)
    mk = {}
    for m in markers:
        pos = [rel(s["start"]) for s in sents if re.match(rf"^{re.escape(m)}\b", s["text"])
               or re.search(rf"[,;] {re.escape(m.lower())}\b", s["text"].lower())]
        if pos:
            mk[m] = {"count": len(pos), "first_rel": pos[0]}
    q = [rel(s["start"]) for s in sents if "?" in s["text"]]
    conn = sum(bool(re.match(r"^(But|And|So|Then|Now|Except|Meanwhile|Still|Yet)\b", s["text"])) for s in sents)
    return {"file": path, "duration_s": round(dur, 1), "sentences": len(sents), "words": words,
            "words_per_s": round(words / dur, 2),
            "words_per_sentence_median": st.median(wc), "words_per_sentence_max": max(wc),
            "first_sentence_words": wc[0], "first_sentence_ends_rel": rel(sents[0]["end"]),
            "last_sentence_words": wc[-1], "last_sentence_text": sents[-1]["text"],
            "first_question_rel": q[0] if q else None, "question_sentences": len(q),
            "connector_start_share": round(conn / len(sents), 2), "markers": mk}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--glob")
    ap.add_argument("--markers", default=",".join(DEFAULT_MARKERS))
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    files = list(a.files) + (sorted(glob.glob(a.glob)) if a.glob else [])
    if not files:
        ap.error("beri file transcript.json atau --glob")
    markers = [m.strip() for m in a.markers.split(",") if m.strip()]
    res = [r for r in (analyze(f, markers) for f in files) if r]
    summary = {"videos": len(res),
               "words_per_s_median": st.median(r["words_per_s"] for r in res),
               "words_per_sentence_median": st.median(r["words_per_sentence_median"] for r in res),
               "first_sentence_words_median": st.median(r["first_sentence_words"] for r in res),
               "first_sentence_ends_rel_median": st.median(r["first_sentence_ends_rel"] for r in res),
               "connector_start_share_median": st.median(r["connector_start_share"] for r in res),
               "first_question_rel_median": (st.median([r["first_question_rel"] for r in res if r["first_question_rel"] is not None])
                                             if any(r["first_question_rel"] is not None for r in res) else None),
               "you_see": {"videos_with": sum("You see" in r["markers"] for r in res),
                           "first_rel_median": (st.median([r["markers"]["You see"]["first_rel"] for r in res if "You see" in r["markers"]])
                                                if any("You see" in r["markers"] for r in res) else None)}}
    out = {"summary": summary, "videos": res}
    if a.out:
        json.dump(out, open(a.out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    for r in res:
        print(f"{r['file'].split('Ricks_Clips_-_')[-1][:36]:36} {r['sentences']:>3} kalimat {r['words']:>3} kata "
              f"{r['words_per_sentence_median']:>4} k/kal; kal.1={r['first_sentence_words']} kata; "
              f"YouSee@{r['markers'].get('You see', {}).get('first_rel')}; ?@{r['first_question_rel']}")


if __name__ == "__main__":
    main()
