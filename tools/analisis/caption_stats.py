#!/usr/bin/env python3
"""caption_stats.py - ukur gaya caption (teks layar) sebuah video dari hasil OCR keyframe.

Tiga bagian:
  1. Waktu:   dari ocr_captions.json (keluaran ocr_scan / video-to-code) -> berapa frasa per detik,
              berapa kata per frasa, berapa lama satu frasa tampil.
  2. Ritme dari video (opsional, --video): mask teks putih bergaris gelap pada 15 fps, jadi durasi
              tampil caption terukur tanpa batas interval keyframe.
  3. Geometri (opsional, --keyframes DIR): jalankan OCR pada sampel keyframe untuk mengukur posisi
              vertikal, tinggi huruf, dan lebar teks relatif terhadap frame.

Cara pakai:
    python3 caption_stats.py ocr_captions.json [--video VIDEO] [--keyframes DIR] [--samples 10] [-o stats.json]

Format ocr_captions.json: {"namafile.png": {"t": detik, "text": "teks"}, ...}
Batasan: OCR kadang menghilangkan spasi atau menangkap teks properti (papan, kartu); statistik memakai
median dan hanya frasa pendek (<= 4 kata) agar lebih mewakili caption.
Butuh: numpy, opencv-python, rapidocr_onnxruntime (hanya untuk --keyframes).
"""
import argparse
import json
import re
import statistics as st


def phrases(ocr, max_words=4):
    """Kelompokkan frame berurutan dengan teks sama menjadi frasa: (mulai, selesai, teks)."""
    frames = sorted((v["t"], v["text"].strip()) for v in ocr.values())
    if len(frames) < 2:
        return [], 0.5
    gaps = [b[0] - a[0] for a, b in zip(frames, frames[1:]) if 0 < b[0] - a[0] < 2]
    step = st.median(gaps) if gaps else 0.5
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    out, cur = [], None
    for t, text in frames:
        n = norm(text)
        if not n:
            cur = None
            continue
        if cur and norm(cur[2]) == n and t - cur[1] <= 2 * step:
            cur[1] = t
        else:
            cur = [t, t, text]
            out.append(cur)
    keep = [(a, b + step, s) for a, b, s in out if 1 <= len(s.split()) <= max_words]
    return keep, step


def timing_stats(ocr, duration=None):
    ph, step = phrases(ocr)
    if not ph:
        return {"phrases": 0}
    dur = duration or max(v["t"] for v in ocr.values())
    words = [len(s.split()) for _, _, s in ph]
    shown = [b - a for a, b, _ in ph]
    return {"frames": len(ocr), "frame_step_s": round(step, 2), "phrases": len(ph),
            "phrases_per_s": round(len(ph) / dur, 2),
            "words_per_phrase_median": st.median(words),
            "words_per_phrase_mean": round(st.mean(words), 2),
            "share_1_word": round(words.count(1) / len(words), 2),
            "share_2_words": round(words.count(2) / len(words), 2),
            "share_3plus_words": round(sum(w >= 3 for w in words) / len(words), 2),
            "phrase_on_screen_median_s": round(st.median(shown), 2),
            "coverage_of_duration": round(min(1.0, sum(shown) / dur), 2)}


def geometry_stats(kf_dir, ocr, samples=10, band=(0.55, 0.88)):
    """OCR sampel keyframe untuk posisi dan ukuran caption (relatif terhadap tinggi/lebar frame)."""
    import glob
    import os
    import cv2
    import numpy as np
    from rapidocr_onnxruntime import RapidOCR
    engine = RapidOCR()
    cand = [k for k, v in sorted(ocr.items(), key=lambda kv: kv[1]["t"]) if 1 <= len(v["text"].split()) <= 3]
    if not cand:
        return {}
    pick = [cand[int(i * len(cand) / samples)] for i in range(min(samples, len(cand)))]
    ys, hs, ws, xs = [], [], [], []
    for name in pick:
        im = cv2.imread(os.path.join(kf_dir, name))
        if im is None:
            continue
        h, w = im.shape[:2]
        y0, y1 = int(h * band[0]), int(h * band[1])
        crop = im[y0:y1]
        res, _ = engine(crop)
        for box, text, conf in (res or []):
            if float(conf) < 0.8 or not text.strip():
                continue
            pts = np.array(box)
            cy = (y0 + pts[:, 1].mean()) / h
            ys.append(cy)
            hs.append((pts[:, 1].max() - pts[:, 1].min()) / h)
            ws.append((pts[:, 0].max() - pts[:, 0].min()) / w)
            xs.append(pts[:, 0].mean() / w)
    if not ys:
        return {}
    return {"samples": len(ys), "center_y_frac_median": round(st.median(ys), 3),
            "center_x_frac_median": round(st.median(xs), 3),
            "text_height_frac_median": round(st.median(hs), 4),
            "text_width_frac_median": round(st.median(ws), 3)}


def video_timing(video, fps=15, band=(0.55, 0.88), width=360):
    """Ukur ritme caption langsung dari video (bukan dari keyframe).

    Frame diambil pada `fps`, bagian caption dipotong, lalu dibuat mask 'teks putih bergaris gelap'
    (piksel sangat terang yang bersebelahan dengan piksel gelap). Pergantian caption = IoU mask berubah
    drastis. Mengembalikan jumlah pergantian per detik dan durasi tampil per frasa."""
    import subprocess
    import cv2
    import numpy as np
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height:format=duration", "-of", "json", video],
                        capture_output=True, text=True, check=True)
    j = json.loads(pr.stdout)
    W, H = j["streams"][0]["width"], j["streams"][0]["height"]
    dur = float(j["format"]["duration"])
    cw = width
    ch = int(H * (band[1] - band[0]) * cw / W) // 2 * 2
    vf = f"fps={fps},crop=iw:ih*{band[1]-band[0]}:0:ih*{band[0]},scale={cw}:{ch}:flags=area"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", video, "-vf", vf, "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = cw * ch * 3
    k = np.ones((5, 5), np.uint8)
    masks = []
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        f = np.frombuffer(buf, np.uint8).reshape(ch, cw, 3)
        white = (f.min(axis=2) > 225).astype(np.uint8)
        dark = (f.max(axis=2) < 70).astype(np.uint8)
        text = white & cv2.dilate(dark, k)
        masks.append(text > 0)
    p.wait()
    present = [m.sum() > 0.003 * m.size for m in masks]
    events, start, prev = [], None, None
    for i, (m, pr_) in enumerate(zip(masks, present)):
        if pr_:
            if prev is None:
                start = i
            else:
                inter = (m & prev).sum()
                union = (m | prev).sum()
                if union and inter / union < 0.35:        # teks berganti
                    events.append((start / fps, i / fps))
                    start = i
            prev = m
        else:
            if prev is not None:
                events.append((start / fps, i / fps))
            prev = None
    if prev is not None:
        events.append((start / fps, len(masks) / fps))
    shown = [b - a for a, b in events if b - a >= 2 / fps]
    return {"fps_used": fps, "caption_events": len(shown), "events_per_s": round(len(shown) / dur, 2),
            "on_screen_median_s": round(st.median(shown), 2) if shown else 0,
            "on_screen_p10_s": round(float(np.percentile(shown, 10)), 2) if shown else 0,
            "on_screen_p90_s": round(float(np.percentile(shown, 90)), 2) if shown else 0,
            "present_share": round(sum(present) / max(1, len(present)), 2)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ocr_json")
    ap.add_argument("--keyframes", help="folder keyframe untuk mengukur geometri caption")
    ap.add_argument("--samples", type=int, default=10)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--video", help="video asli untuk mengukur ritme caption pada 15 fps (lebih akurat dari keyframe)")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    ocr = json.load(open(a.ocr_json))
    res = {"timing": timing_stats(ocr, a.duration)}
    if a.video:
        res["video_timing"] = video_timing(a.video)
    if a.keyframes:
        res["geometry"] = geometry_stats(a.keyframes, ocr, a.samples)
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
