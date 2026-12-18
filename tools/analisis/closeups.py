#!/usr/bin/env python3
"""closeups.py - pilih frame close-up karakter (kepala besar) dan susun lembar kontak wajah.

Karakter dalam gaya ini berkepala bulat berwarna krem pucat. Frame close-up dicari dengan mengukur
komponen terhubung krem terbesar di tengah frame; semakin besar, semakin dekat kameranya.

Cara pakai:
    python3 closeups.py KEYFRAME_DIR [KEYFRAME_DIR ...] -o lembar.jpg [--per-video 2] [--cols 8] [--cell 160]
    python3 closeups.py DIR -o lembar.jpg --json terpilih.json

Setiap folder dianggap satu video. Frame terpilih dipotong di sekitar kepala dan diberi label (nama video, detik).
Warna kepala bisa diatur (--head-hex) bila gaya karakter berbeda.
Butuh: numpy, opencv-python, Pillow.
"""
import argparse
import glob
import json
import os
import re

import cv2
import numpy as np
from PIL import Image, ImageDraw


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def head_blob(img_bgr, head_rgb, tol):
    """Komponen terhubung terbesar berwarna kepala. Mengembalikan (luas_relatif, bbox) atau (0, None)."""
    small = cv2.resize(img_bgr, (270, 480), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB).astype(np.int16)
    d = np.abs(rgb - np.array(head_rgb, np.int16)).max(axis=2)
    mask = (d <= tol).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, 8)
    best, bb, bscore = 0, None, 0
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        fill = area / float(w * h)                      # kepala bulat: isi kotak ~0.6-0.8
        asp = w / float(h)
        if 0.6 < asp < 1.5 and fill > 0.5 and area > 400:
            score = area * fill
            if score > bscore:
                best, bb, bscore = area, (x, y, w, h), score
    return best / mask.size, bb


def frame_time(name):
    m = re.search(r"(\d\d)-(\d\d)-(\d\d\d)", name)
    return int(m[1]) * 60 + int(m[2]) + int(m[3]) / 1000.0 if m else 0.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--json")
    ap.add_argument("--per-video", type=int, default=2)
    ap.add_argument("--min-gap", type=float, default=6.0, help="jarak minimum antar frame terpilih (detik)")
    ap.add_argument("--cols", type=int, default=8)
    ap.add_argument("--cell", type=int, default=160)
    ap.add_argument("--head-hex", default="#ecdfcb")
    ap.add_argument("--tol", type=int, default=22)
    a = ap.parse_args()
    head = hex_to_rgb(a.head_hex)
    picks = []
    for d in a.dirs:
        parts = d.rstrip("/").split("/")
        # untuk .../<video>/analysis/keyframes pakai nama folder video
        folder = parts[-3] if parts[-1] == "keyframes" and len(parts) >= 3 else parts[-1]
        label = re.sub(r"^.*Ricks_Clips_-_", "", folder)
        files = sorted(glob.glob(os.path.join(d, "*.png")) + glob.glob(os.path.join(d, "*.jpg")))
        scored = []
        for f in files:
            img = cv2.imread(f)
            if img is None:
                continue
            area, bb = head_blob(img, head, a.tol)
            if bb:
                scored.append((area, f, bb))
        scored.sort(reverse=True)
        chosen = []
        for area, f, bb in scored:
            t = frame_time(f)
            if all(abs(t - frame_time(c[1])) >= a.min_gap for c in chosen):
                chosen.append((area, f, bb))
            if len(chosen) >= a.per_video:
                break
        for area, f, bb in chosen:
            picks.append({"video": label[:28], "t": round(frame_time(f), 1), "head_area_frac": round(area, 3),
                          "file": f, "bbox_270x480": [int(v) for v in bb]})
    if not picks:
        raise SystemExit("tidak ada close-up ditemukan; coba --tol lebih besar atau --head-hex lain")
    rows = (len(picks) + a.cols - 1) // a.cols
    sheet = Image.new("RGB", (a.cols * a.cell, rows * (a.cell + 14)), (24, 24, 28))
    dr = ImageDraw.Draw(sheet)
    for i, p in enumerate(picks):
        img = Image.open(p["file"]).convert("RGB")
        sx, sy = img.width / 270.0, img.height / 480.0
        x, y, w, h = p["bbox_270x480"]
        cx, cy, side = (x + w / 2) * sx, (y + h / 2) * sy, max(w * sx, h * sy) * 1.5
        box = (int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2))
        crop = img.crop(box).resize((a.cell, a.cell))
        ox, oy = (i % a.cols) * a.cell, (i // a.cols) * (a.cell + 14)
        sheet.paste(crop, (ox, oy + 14))
        dr.text((ox + 2, oy + 1), f"{p['video'][:16]} {p['t']}s", fill=(255, 255, 0))
    sheet.save(a.out, quality=88)
    if a.json:
        json.dump(picks, open(a.json, "w"), indent=1)
    print(f"{len(picks)} close-up -> {a.out}")


if __name__ == "__main__":
    main()
