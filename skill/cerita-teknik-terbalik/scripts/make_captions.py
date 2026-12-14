#!/usr/bin/env python3
"""make_captions.py - ubah naskah bertanda waktu menjadi caption 1-3 kata gaya rujukan (SRT, VTT, ASS, JSON).

Gaya (diukur dari 20 video rujukan, lihat library/captions.md):
  * 1-3 kata per caption (sekitar 60% satu kata, rata-rata 1,5 kata), tampil sekitar 0,3-0,5 detik
  * ganti caption sekitar 2,4 kali per detik, nyaris tanpa jeda sepanjang narasi
  * putih tebal, garis tepi hitam tebal, tanpa bayangan; pusat di tengah horizontal dan 70% ke bawah
  * huruf kecil-besar biasa (bukan kapital semua); tinggi huruf sekitar 4% tinggi frame

Cara pakai:
    python3 make_captions.py naskah.md -o caption.ass            # format dari ekstensi (.ass .srt .vtt .json)
    python3 make_captions.py naskah.json -o caption.srt --max-words 2
    python3 make_captions.py naskah.md -o caption.ass --size 1080x1920 --font "Arial" --upper

Masukan: tabel markdown dengan kolom Waktu dan Narasi (seperti script_timing.py) atau JSON
[{"start": 0, "end": 4, "text": "..."}]. Waktu per kata dibagi sebanding panjang kata; jika ada waktu
kata yang pasti (mis. dari TTS), beri JSON berisi "words": [{"word", "start", "end"}] pada tiap baris.

Render contoh:  ffmpeg -i video.mp4 -vf "ass=caption.ass" -c:a copy hasil.mp4   (butuh libass)
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script_timing import load  # noqa: E402

# kata fungsi yang sebaiknya menempel pada kata isi berikutnya (Indonesia + Inggris)
FUNCTION_WORDS = {
    "id": {"yang", "di", "ke", "dari", "dan", "atau", "itu", "ini", "untuk", "pada", "dengan", "tapi", "lalu",
           "saat", "jika", "karena", "agar", "sebuah", "si", "para", "ada", "akan", "sudah", "tak", "tidak"},
    "en": {"a", "an", "the", "to", "of", "in", "on", "at", "and", "or", "but", "is", "it", "his", "her", "for"},
}


def split_words(text):
    text = re.sub(r"\[[^\]]*\]", " ", text)
    return [w for w in text.split() if re.search(r"\w", w)]


def chunk(words, max_words, lang, max_chars, pair_every=2):
    """Kelompokkan kata menjadi caption: pecah setelah tanda baca; kata fungsi menempel ke kata berikutnya."""
    fw = FUNCTION_WORDS.get(lang, set())
    out, cur, singles = [], [], 0
    for i, w in enumerate(words):
        cur.append(w)
        bare = re.sub(r"\W", "", w).lower()
        end_punct = bool(re.search(r"[.,;:!?\u2026]$", w))
        nxt_len = len(words[i + 1]) if i + 1 < len(words) else 0
        too_long = len(" ".join(cur)) + 1 + nxt_len > max_chars
        want_more = (bare in fw or len(bare) <= 3) and len(cur) < max_words and not end_punct and not too_long and i + 1 < len(words)
        if want_more:
            continue
        # setelah `pair_every` caption satu kata berturut-turut, gabung dengan kata berikutnya agar
        # rata-rata sekitar 1,3-1,5 kata (seperti rujukan)
        if (pair_every and singles >= pair_every and len(cur) == 1 and not end_punct and not too_long
                and i + 1 < len(words) and max_words >= 2):
            singles = 0
            continue
        # kata isi menutup caption; kata fungsi sudah menempel di atas
        out.append(cur)
        singles = singles + 1 if len(cur) == 1 else 0
        cur = []
    if cur:
        out.append(cur)
    return out


def weight(group):
    """Bobot waktu sebuah caption: panjang huruf + 2 per kata + jeda tanda baca."""
    txt = " ".join(group)
    w = sum(len(re.sub(r"\W", "", x)) for x in group) + 2 * len(group)
    if re.search(r"[.!?]$", txt):
        w += 4
    elif re.search(r"[,;:]$", txt):
        w += 2
    return w


def build(rows, max_words=3, lang="id", max_chars=18, min_dur=0.18, upper=False, pair_every=2):
    caps = []
    for r in rows:
        if "words" in r and r["words"]:
            ws = r["words"]
            words = [w["word"] for w in ws]
            groups = chunk(words, max_words, lang, max_chars, pair_every)
            k = 0
            for g in groups:
                seg = ws[k:k + len(g)]
                k += len(g)
                caps.append({"start": seg[0]["start"], "end": seg[-1]["end"], "text": " ".join(g)})
            continue
        words = split_words(r["text"])
        if not words:
            continue
        groups = chunk(words, max_words, lang, max_chars, pair_every)
        ws = [weight(g) for g in groups]
        total = float(sum(ws))
        t = r["start"]
        span = r["end"] - r["start"]
        for g, wt in zip(groups, ws):
            d = span * wt / total
            caps.append({"start": t, "end": t + d, "text": " ".join(g)})
            t += d
    # durasi minimum, tanpa tumpang tindih
    for i, c in enumerate(caps):
        if c["end"] - c["start"] < min_dur and i + 1 < len(caps):
            c["end"] = min(c["start"] + min_dur, caps[i + 1]["end"] - 0.05)
    for i in range(len(caps) - 1):
        if caps[i]["end"] > caps[i + 1]["start"]:
            caps[i]["end"] = caps[i + 1]["start"]
    if upper:
        for c in caps:
            c["text"] = c["text"].upper()
    return caps


def ts_srt(t, sep=","):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02}{sep}{ms % 1000:03}"


def ts_ass(t):
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def to_srt(caps):
    return "".join(f"{i}\n{ts_srt(c['start'])} --> {ts_srt(c['end'])}\n{c['text']}\n\n" for i, c in enumerate(caps, 1))


def to_vtt(caps):
    return "WEBVTT\n\n" + "".join(f"{ts_srt(c['start'], '.')} --> {ts_srt(c['end'], '.')}\n{c['text']}\n\n" for c in caps)


def to_ass(caps, w, h, font, size_frac=0.040, y_frac=0.704, outline_frac=0.0035):
    """ASS dengan posisi tetap (\\pos) di tengah horizontal dan y_frac dari atas."""
    fs = int(round(h * size_frac * 1.07))      # dikalibrasi dengan OCR: font 1,07 x (0,040 x tinggi frame) menghasilkan tinggi teks terukur ~4% (seperti rujukan)
    ol = max(2, int(round(h * outline_frac)))
    px, py = w // 2, int(round(h * y_frac))
    head = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {w}\nPlayResY: {h}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
            "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
            "MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Cap,{font},{fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,{ol},0,5,40,40,40,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ev = "".join(f"Dialogue: 0,{ts_ass(c['start'])},{ts_ass(c['end'])},Cap,,0,0,0,,{{\\pos({px},{py})}}{c['text']}\n" for c in caps)
    return head + ev


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--lang", choices=["id", "en"], default="id")
    ap.add_argument("--max-words", type=int, default=3)
    ap.add_argument("--max-chars", type=int, default=18)
    ap.add_argument("--pair-every", type=int, default=2, help="setelah N caption satu kata, gabung dua kata (0 = matikan)")
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--font", default="Arial")
    ap.add_argument("--upper", action="store_true", help="huruf kapital semua (bukan gaya rujukan)")
    a = ap.parse_args()
    w, h = (int(x) for x in a.size.lower().split("x"))
    caps = build(load(a.file), a.max_words, a.lang, a.max_chars, upper=a.upper, pair_every=a.pair_every)
    ext = os.path.splitext(a.out)[1].lower()
    if ext == ".srt":
        text = to_srt(caps)
    elif ext == ".vtt":
        text = to_vtt(caps)
    elif ext == ".ass":
        text = to_ass(caps, w, h, a.font)
    elif ext == ".json":
        text = json.dumps(caps, ensure_ascii=False, indent=1)
    else:
        sys.exit("ekstensi keluaran harus .ass .srt .vtt atau .json")
    open(a.out, "w", encoding="utf-8").write(text)
    n = len(caps)
    one = sum(len(c["text"].split()) == 1 for c in caps)
    dur = caps[-1]["end"] - caps[0]["start"]
    print(f"{n} caption, {n / dur:.2f} per detik, {one / n:.0%} satu kata, rata-rata {sum(len(c['text'].split()) for c in caps) / n:.2f} kata -> {a.out}")


if __name__ == "__main__":
    main()
