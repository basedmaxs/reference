#!/usr/bin/env python3
"""palette.py - alat palet warna untuk gaya rujukan.

Subperintah:
  extract SUMBER [--k 6]        palet dominan dari gambar atau video (video: 1 frame per detik)
  suggest NAMA | --list         tampilkan palet dari data/palettes.json (diturunkan dari 20 video rujukan)
  check HEX1 HEX2               rasio kontras WCAG (teks lawan latar); caption rujukan: putih lawan garis hitam
  build --video-json DIR -o palettes.json   bangun palettes.json dari keluaran analyze_video.py

Contoh:
    python3 palette.py extract frame.png --k 5
    python3 palette.py suggest tambang-hangat
    python3 palette.py check "#ffffff" "#8fb4d9"
Butuh: numpy, opencv-python; ffmpeg untuk video.
"""
import argparse
import glob
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "palettes.json")

# nama video rujukan -> (nama suasana, deskripsi singkat)
MOOD_MAP = {
    "Why_the_Second_Draw_Always_Wins": ("gurun-siang", "jalan kota barat di siang terik, langit biru jenuh, pasir jingga"),
    "How_Mine_Salting_Worked": ("tambang-hangat", "terowongan kayu dan batu cokelat-oranye, satu lampu hangat"),
    "Why_Samurai_Feared_The_Flying_Thunder": ("kemah-malam", "malam biru dengan api unggun oranye sebagai satu-satunya cahaya hangat"),
    "Your_Brain_s_Secret_Idea_Zone": ("ruang-fokus-gelap", "ruang bundar gelap, satu bohlam gantung, pola lingkaran konsentris"),
    "Why_Sailors_Carried_Storm_Oil": ("laut-badai", "laut biru jenuh, kapal merah-oranye, kontras dingin-hangat tinggi"),
    "The_Job_Nobody_Wants_in_Japan": ("kantor-sejuk", "kantor hijau-biru terang yang tampak ramah"),
    "The_Pink_Prison_Cell_Experiment": ("penjara-merah-muda", "abu-biru dingin berhadapan dengan merah muda jenuh"),
    "The_Window_That_Breaks_Japan_s_Gambling_Law": ("kota-neon", "gang malam ungu-biru, aula jingga-merah, neon"),
    "How_Painkillers_Actually_Work": ("dalam-tubuh", "interior tubuh merah-merah muda, dapur krem di luar"),
    "What_the_Grave_Bell_Really_Meant": ("desa-senja-salju", "senja ungu-oranye, malam biru bersalju, kilas balik hijau cerah"),
    "Why_Astronauts_Can_t_Flush_in_Space": ("antariksa", "hitam-biru tua dengan aksen oranye pada pesawat"),
    "Why_Humans_Can_t_Pick_Random_Numbers": ("bank-gurun-krem", "krem dan jingga hangat, senja merah muda di adegan penjelasan"),
    "The_Strangest_Tree_of_World_War_I": ("parit-lumpur", "cokelat-oranye siang, abu-biru malam, kayu hangat di bunker"),
    "The_Spike_Effect": ("kota-teal-taksi", "teal dan kuning taksi sebagai identitas kota"),
    "The_Ancient_Jar_That_Warned_an_Empire": ("istana-emas", "emas dan merah istana, oranye fajar, biru malam bencana"),
    "The_Town_Built_Around_a_Button": ("kota-lingkaran-biru", "biru malam kota melingkar; hijau terang padang setelah pembalikan"),
    "He_Could_Spot_Winning_Tickets_Just_by_Looking": ("apartemen-gelap-kartu", "ungu-cokelat gelap, kartu jingga-emas bercahaya"),
    "How_a_Mirror_Rigged_a_Horse_Race": ("kota-pacuan-hangat", "kota hangat, hijau cerah bukit dan trek, langit biru"),
    "Levels_of_Pirate_Cannonballs": ("pulau-karang-siang", "laut biru jernih, kayu hangat, senja pada tahap api"),
    "The_Prisoner_Who_Tunneled_Into_a_Bank": ("penjara-biru-emas", "biru-putih dingin penjara, emas hangat brankas"),
}


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def luminance(rgb):
    def f(c):
        c /= 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(h1, h2):
    a, b = luminance(hex_to_rgb(h1)), luminance(hex_to_rgb(h2))
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def kmeans_palette(pixels, k):
    import cv2
    data = pixels.reshape(-1, 3).astype(np.float32)
    if len(data) > 40000:
        data = data[np.random.RandomState(0).choice(len(data), 40000, replace=False)]
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, lab, cen = cv2.kmeans(data, k, None, crit, 3, cv2.KMEANS_PP_CENTS if hasattr(cv2, "KMEANS_PP_CENTS") else cv2.KMEANS_PP_CENTERS)
    share = np.bincount(lab.ravel(), minlength=k) / len(lab)
    order = np.argsort(-share)
    return [("#%02x%02x%02x" % tuple(int(c) for c in cen[i]), round(float(share[i]), 3)) for i in order]


def load_pixels(src):
    import cv2
    if src.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp")):
        im = cv2.imread(src)
        if im is None:
            sys.exit(f"gagal membaca {src}")
        im = cv2.resize(im, (120, int(120 * im.shape[0] / im.shape[1])))
        return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", src, "-vf", "fps=1,scale=72:128:flags=area",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 128, 72, 3)


def cmd_extract(a):
    px = load_pixels(a.source)
    for hx, sh in kmeans_palette(px, a.k):
        print(f"{hx}  {sh:.0%}")


def cmd_suggest(a):
    data = json.load(open(a.data, encoding="utf-8"))
    if a.list or not a.name:
        for k, v in data["palettes"].items():
            print(f"{k:24} {' '.join(v['colors'])}  | {v['mood']}")
        return
    if a.name not in data["palettes"]:
        sys.exit(f"tidak ada '{a.name}'. Pilihan: {', '.join(data['palettes'])}")
    v = data["palettes"][a.name]
    print(json.dumps(v, ensure_ascii=False, indent=1))


def cmd_check(a):
    r = contrast(a.fg, a.bg)
    verdict = "baik (>= 4.5)" if r >= 4.5 else "lemah (< 4.5): beri garis tepi tebal atau panel gelap"
    print(f"kontras {r:.2f}:1 - {verdict}")


def cmd_build(a):
    out = {"_catatan": "Palet dominan per video rujukan (k-means 6 warna, 10 fps) dari analyze_video.py. Hex adalah warna rata-rata klaster, bukan warna tepat dari file sumber.",
           "palettes": {}}
    for f in sorted(glob.glob(os.path.join(a.video_json, "*.json"))):
        name = os.path.basename(f)[:-5]
        if name not in MOOD_MAP:
            continue
        d = json.load(open(f))
        mood, desc = MOOD_MAP[name]
        out["palettes"][mood] = {"mood": desc, "source": name,
                                 "colors": [c["hex"] for c in d["color"]["palette"]],
                                 "shares": [c["share"] for c in d["color"]["palette"]],
                                 "luma_mean": d["light"]["luma_mean"], "saturation_mean": d["color"]["saturation_mean"],
                                 "warm_share": d["color"]["warm_share_of_colorful"],
                                 "cool_share": d["color"]["cool_share_of_colorful"]}
    json.dump(out, open(a.out, "w"), indent=1, ensure_ascii=False)
    print(f"{len(out['palettes'])} palet -> {a.out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("extract"); e.add_argument("source"); e.add_argument("--k", type=int, default=6); e.set_defaults(fn=cmd_extract)
    s = sub.add_parser("suggest"); s.add_argument("name", nargs="?"); s.add_argument("--list", action="store_true")
    s.add_argument("--data", default=DATA); s.set_defaults(fn=cmd_suggest)
    c = sub.add_parser("check"); c.add_argument("fg"); c.add_argument("bg"); c.set_defaults(fn=cmd_check)
    b = sub.add_parser("build"); b.add_argument("--video-json", required=True); b.add_argument("-o", "--out", default=DATA); b.set_defaults(fn=cmd_build)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
