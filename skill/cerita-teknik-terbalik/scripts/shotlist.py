#!/usr/bin/env python3
"""shotlist.py - bangun kerangka daftar shot dari struktur cerita, durasi, dan anggaran kata.

Cara pakai:
    python3 shotlist.py --list                                   # daftar struktur
    python3 shotlist.py --structure aturan-aneh --duration 60 --lang id [--topic "rumah umpak"]
    python3 shotlist.py --structure misteri-tertutup --duration 55 --json -o shots.json
    python3 shotlist.py --structure aturan-aneh --duration 60 --md -o shots.md

Keluaran:
  * --md   tabel markdown "Daftar shot" (kolom Waktu | Beat | Visual | Cara membuat | Narasi | Teks layar)
           yang bisa langsung diperiksa script_timing.py setelah kolom Narasi diisi
  * --json daftar adegan: id, beat, start, end, kata maksimum, ukuran shot, kamera, catatan

Aturan:
  - batas beat dari data/structures.json (persen durasi; perkiraan dari 20 video rujukan)
  - jumlah adegan = durasi / 2,8 dtk (median rujukan: ~21,8 pergantian adegan per menit), dibagi ke beat sebanding
    durasinya, minimal 1 per beat
  - anggaran kata = durasi beat x kata per detik (id 2,6 konservatif, en 3,68 sesuai rujukan) x 0,92
    (sisakan jeda napas); hook dibatasi sekitar 14 kata (median kalimat pertama rujukan)
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "structures.json")


def load_structures(path=DATA):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def build(structure, duration, lang="id", wps=None, scene_every=None, data=None):
    data = data or load_structures()
    if structure not in data["structures"]:
        sys.exit(f"struktur '{structure}' tidak ada; pilihan: {', '.join(data['structures'])}")
    d = data["defaults"]
    wps = wps or (d["words_per_s_id_conservative"] if lang == "id" else d["words_per_s_en"])
    scene_every = scene_every or d["scene_every_s"]
    beats = data["structures"][structure]["beats"]
    total_scenes = max(len(beats), round(duration / scene_every))
    # alokasi adegan sebanding durasi, minimal 1, jumlah dipertahankan dengan metode sisa terbesar
    raw = [(b["to"] - b["from"]) * total_scenes for b in beats]
    alloc = [max(1, int(x)) for x in raw]
    while sum(alloc) < total_scenes:
        i = max(range(len(beats)), key=lambda k: raw[k] - alloc[k])
        alloc[i] += 1
    while sum(alloc) > total_scenes and max(alloc) > 1:
        i = max(range(len(beats)), key=lambda k: alloc[k] - raw[k])
        alloc[i] -= 1
    scenes, n = [], 1
    for b, k in zip(beats, alloc):
        t0, t1 = b["from"] * duration, b["to"] * duration
        words_beat = int((t1 - t0) * wps * 0.92)
        if b["id"] in ("hook", "klaim", "paradoks") and lang == "id":
            words_beat = min(words_beat, 16)
        for j in range(k):
            s0, s1 = t0 + (t1 - t0) * j / k, t0 + (t1 - t0) * (j + 1) / k
            scenes.append({"id": n, "beat": b["id"], "beat_nama": b["nama"], "start": round(s0, 1), "end": round(s1, 1),
                           "max_words": max(0, int(round(words_beat / k))), "shot_size": b["shot_size"],
                           "camera": b["camera"], "note": b["fungsi"] if j == 0 else ""})
            n += 1
    return {"structure": structure, "duration": duration, "lang": lang, "words_per_s": wps,
            "total_scenes": len(scenes), "total_word_budget": sum(s["max_words"] for s in scenes), "scenes": scenes}


def to_markdown(plan, topic=None):
    L = [f"# Daftar shot: {plan['structure']} ({plan['duration']} dtk, {plan['lang']})"]
    if topic:
        L.append(f"\nTopik: {topic}")
    L.append(f"\nAnggaran kata total: {plan['total_word_budget']} (batas {plan['words_per_s']} kata/dtk), {plan['total_scenes']} adegan.\n")
    L.append("| Waktu | Beat | Visual | Cara membuat | Narasi | Teks layar |")
    L.append("|---|---|---|---|---|---|")
    for s in plan["scenes"]:
        visual = f"({s['shot_size']}) " + (s["note"] if s["note"] else "lanjutan beat")
        L.append(f"| {s['start']:.1f}-{s['end']:.1f} | {s['beat_nama']} | {visual} | {s['camera']} | (maks {s['max_words']} kata) | ikut narasi |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--structure")
    ap.add_argument("--duration", type=float, default=60)
    ap.add_argument("--lang", choices=["id", "en"], default="id")
    ap.add_argument("--wps", type=float)
    ap.add_argument("--scene-every", type=float)
    ap.add_argument("--topic")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--md", action="store_true")
    ap.add_argument("-o", "--out")
    ap.add_argument("--data", default=DATA)
    a = ap.parse_args()
    data = load_structures(a.data)
    if a.list:
        for k, v in data["structures"].items():
            print(f"{k:24} {v['nama']}  (contoh: {', '.join(v['contoh'])})")
        return
    if not a.structure:
        ap.error("beri --structure atau --list")
    plan = build(a.structure, a.duration, a.lang, a.wps, a.scene_every, data)
    text = json.dumps(plan, ensure_ascii=False, indent=1) if a.json else to_markdown(plan, a.topic)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(text)
        print(f"{plan['total_scenes']} adegan, anggaran {plan['total_word_budget']} kata -> {a.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
