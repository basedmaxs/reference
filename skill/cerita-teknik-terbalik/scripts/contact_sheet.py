#!/usr/bin/env python3
"""contact_sheet.py - lembar kontak frame berlabel waktu dari video atau folder keyframe.

Cara pakai:
    python3 contact_sheet.py VIDEO.mp4 -o sheet.jpg [--n 35] [--cols 7] [--cell 216]
    python3 contact_sheet.py KEYFRAME_DIR -o sheet.jpg --n 35      # nama file berpola HH-MM-SS-mmm.png atau ..._MM-SS-mmm

Untuk video, frame diambil merata sepanjang durasi lewat ffmpeg. Untuk folder, dipilih keyframe terdekat dengan
titik-titik merata. Label kuning di pojok kiri atas = detik. Berguna untuk membaca isi visual video dengan cepat
(lihat juga captions.md: baca lembar kontak bersama transkrip sebelum menulis ringkasan).
Butuh: Pillow, numpy; ffmpeg dan ffprobe untuk video.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path],
                       capture_output=True, text=True, check=True)
    return float(json.loads(r.stdout)["format"]["duration"])


def video_frames(path, n, cell_w, cell_h):
    dur = duration(path)
    times = [dur * (i + 0.5) / n for i in range(n)]
    out = []
    for t in times:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                              "-vf", f"scale={cell_w}:{cell_h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True).stdout
        if len(raw) == cell_w * cell_h * 3:
            out.append((t, Image.frombytes("RGB", (cell_w, cell_h), raw)))
    return out


def stamp(name):
    m = re.search(r"(?:(\d\d)-)?(\d\d)-(\d\d)-(\d{3})\.(?:png|jpg|jpeg)$", name)
    if not m:
        return None
    h = int(m[1] or 0)
    return h * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000.0


def dir_frames(d, n, cell_w, cell_h):
    files = [(stamp(f), f) for f in sorted(glob.glob(os.path.join(d, "*.png")) + glob.glob(os.path.join(d, "*.jpg")))]
    files = [(t, f) for t, f in files if t is not None]
    if not files:
        sys.exit("tidak ada berkas dengan nama berpola waktu di folder itu")
    tmax = files[-1][0]
    out, used = [], set()
    for i in range(n):
        target = tmax * i / max(1, n - 1)
        t, f = min(files, key=lambda x: abs(x[0] - target))
        if f in used:
            continue
        used.add(f)
        out.append((t, Image.open(f).convert("RGB").resize((cell_w, cell_h))))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--n", type=int, default=35)
    ap.add_argument("--cols", type=int, default=7)
    ap.add_argument("--cell", type=int, default=216, help="lebar sel (tinggi mengikuti rasio 9:16)")
    ap.add_argument("--ratio", type=float, default=16 / 9.0, help="tinggi / lebar sel")
    a = ap.parse_args()
    cw = a.cell
    ch = int(cw * a.ratio) // 2 * 2
    frames = dir_frames(a.source, a.n, cw, ch) if os.path.isdir(a.source) else video_frames(a.source, a.n, cw, ch)
    rows = (len(frames) + a.cols - 1) // a.cols
    sheet = Image.new("RGB", (a.cols * cw, rows * ch), (20, 20, 24))
    dr = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(frames):
        x, y = (i % a.cols) * cw, (i // a.cols) * ch
        sheet.paste(im, (x, y))
        dr.rectangle([x, y, x + 58, y + 15], fill=(0, 0, 0))
        dr.text((x + 3, y + 2), f"{t:06.2f}", fill=(255, 255, 0))
    sheet.save(a.out, quality=84)
    print(f"{len(frames)} frame -> {a.out} ({sheet.width}x{sheet.height})")


if __name__ == "__main__":
    main()
