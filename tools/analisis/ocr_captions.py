#!/usr/bin/env python3
"""ocr_captions.py - baca teks layar (caption) dari video atau folder keyframe dengan RapidOCR.

Cara pakai:
    python3 ocr_captions.py VIDEO.mp4 -o ocr_captions.json [--fps 2]
    python3 ocr_captions.py KEYFRAME_DIR -o ocr_captions.json        # nama file berpola ..._MM-SS-mmm.png
    python3 ocr_captions.py DIR -o hasil.json --band 0.55 0.88       # pita vertikal yang dibaca (pecahan tinggi)

Hanya pita bawah-tengah frame yang dibaca (default 55%-88% tinggi, tempat caption gaya rujukan berada) dan
diperkecil setengah, sehingga sekitar 0,4 detik per frame pada satu CPU. Hasil dapat dilanjutkan: bila berkas
keluaran sudah ada, frame yang sudah dibaca dilewati (aman dijalankan berulang dengan --budget).

Keluaran: {"nama": {"t": detik, "text": "teks"}}  -> dipakai caption_stats.py dan verify_transcript.py
Butuh: numpy, opencv-python, rapidocr_onnxruntime; ffmpeg bila sumber berupa video.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import time

import cv2
import numpy as np


def frame_time(name):
    m = re.search(r"(?:(\d\d)-)?(\d\d)-(\d\d)-(\d{3})\.(?:png|jpg|jpeg)$", name)
    if not m:
        return None
    return int(m[1] or 0) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000.0


def video_frames(path, fps):
    """Generator (nama, t, gambar BGR penuh) dari video pada fps tertentu."""
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                         "-of", "json", path], capture_output=True, text=True, check=True)
    st = json.loads(pr.stdout)["streams"][0]
    w, h = st["width"], st["height"]
    sw = 540
    sh = int(h * sw / w) // 2 * 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-vf", f"fps={fps},scale={sw}:{sh}",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    n, i = sw * sh * 3, 0
    try:
        while True:
            buf = p.stdout.read(n)
            if len(buf) < n:
                break
            yield f"f{i:05d}", i / fps, np.frombuffer(buf, np.uint8).reshape(sh, sw, 3)
            i += 1
    finally:                      # hentikan ffmpeg bila pemanggil berhenti lebih awal (--budget)
        p.kill()
        p.stdout.close()
        p.wait()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--fps", type=float, default=2.0, help="untuk video: frame per detik")
    ap.add_argument("--band", nargs=2, type=float, default=[0.55, 0.88])
    ap.add_argument("--min-conf", type=float, default=0.6)
    ap.add_argument("--budget", type=float, default=0, help="batas waktu (detik) lalu simpan dan berhenti; 0 = tanpa batas")
    a = ap.parse_args()
    from rapidocr_onnxruntime import RapidOCR
    engine = RapidOCR()
    cache = json.load(open(a.out)) if os.path.exists(a.out) else {}
    t0 = time.time()
    done = 0

    def read(img):
        h, w = img.shape[:2]
        band = img[int(h * a.band[0]):int(h * a.band[1])]
        band = cv2.resize(band, (max(1, band.shape[1] // 2), max(1, band.shape[0] // 2))) if band.shape[1] > 700 else band
        res, _ = engine(band)
        return " ".join(x[1] for x in (res or []) if float(x[2]) >= a.min_conf)

    if os.path.isdir(a.source):
        files = sorted(glob.glob(os.path.join(a.source, "*.png")) + glob.glob(os.path.join(a.source, "*.jpg")))
        items = ((os.path.basename(f), frame_time(f), f) for f in files if frame_time(f) is not None)
        for name, t, f in items:
            if name in cache:
                continue
            if a.budget and time.time() - t0 > a.budget:
                break
            cache[name] = {"t": t, "text": read(cv2.imread(f))}
            done += 1
    else:
        for name, t, img in video_frames(a.source, a.fps):
            if name in cache:
                continue
            if a.budget and time.time() - t0 > a.budget:
                break
            cache[name] = {"t": t, "text": read(img)}
            done += 1
    json.dump(cache, open(a.out, "w"), ensure_ascii=False)
    print(f"{done} frame dibaca baru, total {len(cache)} -> {a.out}")


if __name__ == "__main__":
    main()
