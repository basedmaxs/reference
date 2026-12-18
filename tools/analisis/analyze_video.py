#!/usr/bin/env python3
"""analyze_video.py - analisis kuantitatif satu video: potongan, gerak kamera, cahaya, warna, kilatan.

Dipakai untuk menurunkan pola gaya dari video rujukan (lihat library/).

Cara pakai:
    python3 analyze_video.py VIDEO.webm -o hasil.json [--fps 10] [--width 108]

Yang dihitung (pada frame yang diperkecil, default lebar 108 px, 10 fps):
  cuts      potongan keras (lonjakan selisih antar-frame)
  scene_changes  pergantian adegan keras maupun lembut (jarak histogram warna), dengan tipe hard / soft
  motion    gerak kamera per transisi: tx, ty (lebar frame per detik), zoom (per detik),
            roll (derajat per detik); diringkas: persen statis / pan / tilt / zoom in / zoom out,
            kecepatan, goyangan (jitter). Dua tingkat: 'bergerak' (>= ambang lambat, default 0,05 lebar/dtk atau
            0,05 zoom/dtk) dan 'cepat' (2,4x ambang). deret mentah disimpan di motion_series untuk klasifikasi ulang
  light     luma rata-rata, kontras, vignette (tengah lawan tepi), persen frame gelap / terang
  color     palet dominan (k-means), saturasi, persen hangat / dingin, palet per seperlima durasi
  flashes   lonjakan kecerahan singkat (kilatan, ledakan)

Mode --method hybrid: bila aliran optik membaca "diam" tetapi penaksir fitur (ORB+RANSAC) menemukan gerak global di atas ambang,
maka taksiran fitur dipakai. Gunakan untuk ilustrasi 2D bidang warna datar, tempat aliran optik gagal. Statistik korpus di data/
dihitung dengan --method flow; hasil hybrid pada video bertekstur mendekati flow (lihat library/Camera.md).

Caption terpasang (statis) menarik taksiran gerak global ke nol. Karena itu pita 58%-82% tinggi frame (tempat caption gaya rujukan,
pusat 70%) dikecualikan dari taksiran gerak secara bawaan; matikan dengan --no-mask-captions.

Batasan: gerak objek besar (karakter dekat kamera) bisa terbaca sebagai gerak kamera, dan
transisi tumpuk (dissolve) tidak dihitung sebagai potongan keras. Ambang bisa diubah lewat argumen.
Butuh: numpy, opencv-python (atau -headless), ffmpeg dan ffprobe.
"""
import argparse
import json
import math
import subprocess
import sys

import cv2
import numpy as np


def probe(path):
    """Metadata video lewat ffprobe: lebar, tinggi, fps rata-rata, durasi."""
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,avg_frame_rate:format=duration", "-of", "json", path],
        capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    s = j["streams"][0]
    num, den = (int(x) for x in s["avg_frame_rate"].split("/"))
    return {"width": s["width"], "height": s["height"], "fps": num / den if den else 0.0,
            "duration": float(j["format"]["duration"])}


def read_frames(path, fps, w, h):
    """Generator frame RGB uint8 berukuran (h, w, 3) pada fps yang diminta."""
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-vf",
           f"fps={fps},scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
    p.stdout.close()
    p.wait()


def fit_similarity(flow, iters=3, keep=None):
    """Cocokkan v = [tx, ty] + s*[x, y] + r*[-y, x] (x, y dari pusat) dengan bobot robust.

    Mengembalikan tx, ty (piksel/frame), s (per frame), r (radian/frame)."""
    h, w = flow.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    sel = np.ones(h * w, bool) if keep is None else keep.ravel()      # piksel yang dipakai (caption dikecualikan)
    x = (xs - w / 2.0).ravel()[sel]
    y = (ys - h / 2.0).ravel()[sel]
    u = flow[..., 0].ravel()[sel]
    v = flow[..., 1].ravel()[sel]
    a = np.zeros((2 * x.size, 4))
    b = np.empty(2 * x.size)
    a[0::2, 0] = 1; a[0::2, 2] = x; a[0::2, 3] = -y; b[0::2] = u
    a[1::2, 1] = 1; a[1::2, 2] = y; a[1::2, 3] = x; b[1::2] = v
    wgt = np.ones(2 * x.size)
    p = np.zeros(4)
    for _ in range(iters):
        sw = np.sqrt(wgt)
        p, *_ = np.linalg.lstsq(a * sw[:, None], b * sw, rcond=None)
        res = np.abs(a @ p - b)
        sig = 1.4826 * np.median(res) + 1e-6
        wgt = 1.0 / (1.0 + (res / (2.5 * sig)) ** 2)
    return p


_ORB = None


def feature_motion(ga, gb, fps, w, min_inliers=10, keep=None):
    """Taksiran gerak global lewat fitur ORB + RANSAC (kemiripan: geser, skala, putar).

    Lebih andal daripada aliran optik pada ilustrasi bidang warna datar. Mengembalikan
    (tx, ty, zoom, roll) pada satuan yang sama dengan jalur aliran optik, atau None bila gagal."""
    global _ORB
    if _ORB is None:
        _ORB = (cv2.ORB_create(600, fastThreshold=8), cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True))
    orb, bf = _ORB
    up = lambda g: cv2.resize(g, (g.shape[1] * 2, g.shape[0] * 2), interpolation=cv2.INTER_LINEAR)
    mk = None if keep is None else cv2.resize(keep.astype(np.uint8) * 255, (ga.shape[1] * 2, ga.shape[0] * 2), interpolation=cv2.INTER_NEAREST)
    ka, da = orb.detectAndCompute(up(ga), mk)
    kb, db = orb.detectAndCompute(up(gb), mk)
    if da is None or db is None or len(ka) < min_inliers or len(kb) < min_inliers:
        return None
    m = bf.match(da, db)
    if len(m) < min_inliers:
        return None
    pa = np.float32([ka[x.queryIdx].pt for x in m]) / 2.0
    pb = np.float32([kb[x.trainIdx].pt for x in m]) / 2.0
    mat, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=1.0)
    if mat is None or int(inl.sum()) < min_inliers:
        return None
    s = math.hypot(mat[0, 0], mat[1, 0])
    rot = math.degrees(math.atan2(mat[1, 0], mat[0, 0]))
    # translasi pada pusat frame (kompensasi skala dan putar) agar sebanding dengan jalur aliran optik
    cx, cy = gb.shape[1] / 2.0, gb.shape[0] / 2.0
    tx = mat[0, 0] * cx + mat[0, 1] * cy + mat[0, 2] - cx
    ty = mat[1, 0] * cx + mat[1, 1] * cy + mat[1, 2] - cy
    return tx * fps / w, ty * fps / w, (s - 1.0) * fps, rot * fps


def classify_motion(tx, ty, zoom, roll, thr):
    """Beri label gerak. tx, ty: lebar frame/dtk; zoom: per dtk; roll: derajat/dtk."""
    cand = {"pan": abs(tx) / thr["pan"], "tilt": abs(ty) / thr["pan"],
            "zoom": abs(zoom) / thr["zoom"], "roll": abs(roll) / thr["roll"]}
    k = max(cand, key=cand.get)
    if cand[k] < 1.0:
        return "static"
    if k == "pan":      # konten bergerak ke kiri berarti kamera pan ke kanan
        return "pan_right" if tx < 0 else "pan_left"
    if k == "tilt":
        return "tilt_down" if ty < 0 else "tilt_up"
    if k == "zoom":
        return "zoom_in" if zoom > 0 else "zoom_out"
    return "roll"


def palette(pixels, k=6):
    """Palet dominan k-means. pixels: array (..., 3) RGB. Mengembalikan daftar {hex, share}."""
    data = pixels.reshape(-1, 3).astype(np.float32)
    if len(data) > 40000:
        data = data[np.random.RandomState(0).choice(len(data), 40000, replace=False)]
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, lab, cen = cv2.kmeans(data, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    share = np.bincount(lab.ravel(), minlength=k) / len(lab)
    order = np.argsort(-share)
    return [{"hex": "#%02x%02x%02x" % tuple(int(c) for c in cen[i]), "share": round(float(share[i]), 3)}
            for i in order]


def scene_changes(frames, fps, hard_cuts, win=3, thr=0.32, merge_s=0.7):
    """Deteksi pergantian adegan dari jarak histogram warna antara frame t dan t+win.

    Setiap pergantian diberi tipe 'hard' (ada potongan keras di dekatnya) atau 'soft'
    (transisi lembut: dissolve, tumpuk, gerak kamera yang menyapu)."""
    hists = []
    for f in frames:
        h = cv2.calcHist([f], [0, 1, 2], None, [6, 6, 6], [0, 256] * 3).ravel()
        hists.append(h / max(h.sum(), 1))
    d = np.array([cv2.compareHist(hists[i].astype(np.float32), hists[i + win].astype(np.float32),
                                  cv2.HISTCMP_BHATTACHARYYA) for i in range(len(hists) - win)])
    out, last = [], -1e9
    for i in range(1, len(d) - 1):
        if d[i] >= thr and d[i] >= d[i - 1] and d[i] >= d[i + 1]:
            t = (i + win / 2.0) / fps
            if t - last < merge_s:
                continue
            kind = "hard" if any(abs(t - c) <= 0.35 for c in hard_cuts) else "soft"
            out.append({"t": round(t, 2), "type": kind, "dist": round(float(d[i]), 2)})
            last = t
    return out


def analyze(path, fps=10, width=108, cut_thr=0.16, pan_thr=0.05, zoom_thr=0.05, roll_thr=3.0, fast_factor=2.4, method="flow", mask_band=(0.58, 0.82)):
    """Analisis lengkap; mengembalikan dict siap di-JSON-kan."""
    meta = probe(path)
    w = width
    h = int(round(w * meta["height"] / meta["width"] / 2.0) * 2)
    thr = {"pan": pan_thr, "zoom": zoom_thr, "roll": roll_thr}
    keep = None
    if mask_band:                      # caption terpasang bersifat statis dan menarik taksiran gerak ke nol: kecualikan pitanya
        keep = np.ones((h, w), bool)
        keep[int(h * mask_band[0]):int(h * mask_band[1]), :] = False
    fast_thr = {k: v * fast_factor for k, v in thr.items()}
    frames, gray = [], []
    for f in read_frames(path, fps, w, h):
        frames.append(f.copy())
        gray.append(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY))
    n = len(frames)
    if n < 6:
        sys.exit("video terlalu pendek untuk dianalisis")
    g = np.array(gray, np.float32) / 255.0
    diffs = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))

    # --- potongan keras
    cuts = []
    for i, d in enumerate(diffs):
        lo, hi = max(0, i - 5), min(len(diffs), i + 6)
        local = float(np.median(np.delete(diffs[lo:hi], i - lo))) if hi - lo > 1 else 0.0
        if d > cut_thr and d > 3 * local + 0.05:
            cuts.append(round((i + 1) / fps, 2))
    cutset = {int(round(t * fps)) for t in cuts}

    scenes = scene_changes(frames, fps, cuts)

    # --- gerak kamera
    mot = []
    for i in range(n - 1):
        if (i + 1) in cutset:
            mot.append(None)
            continue
        flow = cv2.calcOpticalFlowFarneback(gray[i], gray[i + 1], None, 0.5, 3, 15, 3, 5, 1.2, 0)
        tx, ty, s, r = fit_similarity(flow, keep=keep)
        cur = (tx * fps / w, ty * fps / w, s * fps, math.degrees(r) * fps)
        if method == "hybrid" and classify_motion(*cur, thr) == "static":
            alt = feature_motion(gray[i], gray[i + 1], fps, w, keep=keep)      # aliran optik gagal di area datar: coba fitur
            if alt is not None and classify_motion(*alt, thr) != "static":
                cur = alt
        mot.append(cur)
    valid = [m for m in mot if m is not None]
    labels = [classify_motion(*m, thr) for m in valid]
    fast_labels = [classify_motion(*m, fast_thr) for m in valid]
    arr = np.array(valid)
    speed = np.sqrt(arr[:, 0] ** 2 + arr[:, 1] ** 2)
    jit = (float(np.mean(np.abs(np.diff(arr[:, 0], 2))) + np.mean(np.abs(np.diff(arr[:, 1], 2))))
           if len(arr) > 4 else 0.0)
    counts = {k: labels.count(k) for k in sorted(set(labels))}
    total = max(1, len(labels))
    motion = {
        "share": {k: round(v / total, 3) for k, v in counts.items()},
        "moving_share": round(1 - counts.get("static", 0) / total, 3),
        "fast_moving_share": round(1 - fast_labels.count("static") / total, 3),
        "fast_share": {k: round(fast_labels.count(k) / total, 3) for k in sorted(set(fast_labels))},
        "thresholds": {"slow_plus": thr, "fast": {k: round(v, 3) for k, v in fast_thr.items()}},
        "median_speed_widths_per_s": round(float(np.median(speed)), 3),
        "p90_speed_widths_per_s": round(float(np.percentile(speed, 90)), 3),
        "median_abs_zoom_per_s": round(float(np.median(np.abs(arr[:, 2]))), 3),
        "jitter": round(jit, 3)}

    # --- cahaya
    luma = g.mean(axis=(1, 2))
    cy0, cy1, cx0, cx1 = h // 4, 3 * h // 4, w // 4, 3 * w // 4
    center = g[:, cy0:cy1, cx0:cx1].mean(axis=(1, 2))
    mask = np.ones((h, w), bool)
    mask[cy0:cy1, cx0:cx1] = False
    edge = g[:, mask].mean(axis=1)
    light = {"luma_mean": round(float(luma.mean()), 3),
             "luma_std_over_time": round(float(luma.std()), 3),
             "contrast_mean": round(float(g.std(axis=(1, 2)).mean()), 3),
             "vignette_center_over_edge": round(float((center / np.maximum(edge, 1e-3)).mean()), 3),
             "dark_frames_share": round(float((luma < 0.25).mean()), 3),
             "bright_frames_share": round(float((luma > 0.65).mean()), 3)}

    # --- warna
    hsv = np.array([cv2.cvtColor(f, cv2.COLOR_RGB2HSV) for f in frames[::2]])
    hue = hsv[..., 0].astype(np.float32) * 2
    sat = hsv[..., 1] / 255.0
    val = hsv[..., 2] / 255.0
    colorful = (sat > 0.25) & (val > 0.2)
    warm = colorful & ((hue < 70) | (hue > 330))
    cool = colorful & (hue >= 170) & (hue <= 270)
    nc = max(1, int(colorful.sum()))
    parts = []
    for q in range(5):
        a, b = q * n // 5, (q + 1) * n // 5
        parts.append({"from_s": round(a / fps, 1), "to_s": round(b / fps, 1),
                      "palette": palette(np.array(frames[a:b:3]), 4)})
    color = {"palette": palette(np.array(frames[::3]), 6),
             "saturation_mean": round(float(sat.mean()), 3),
             "warm_share_of_colorful": round(float(warm.sum()) / nc, 3),
             "cool_share_of_colorful": round(float(cool.sum()) / nc, 3),
             "per_fifth": parts}

    # --- kilatan
    flashes = []
    for i in range(1, n - 1):
        if luma[i] - max(luma[i - 1], luma[i + 1]) > 0.12:
            flashes.append({"t": round(i / fps, 2), "luma": round(float(luma[i]), 2)})

    return {"file": path, "meta": meta, "analysis_fps": fps, "frame_size": [w, h], "n_frames": n,
            "cuts": cuts, "cuts_per_min": round(len(cuts) / meta["duration"] * 60, 1),
            "scene_changes": scenes,
            "scene_changes_per_min": round(len(scenes) / meta["duration"] * 60, 1),
            "soft_share_of_scene_changes": round(sum(s["type"] == "soft" for s in scenes) / max(1, len(scenes)), 2),
            "motion": motion, "motion_mask_band": mask_band,
            "motion_series": [None if m is None else [round(x, 3) for x in m] for m in mot],
            "light": light, "color": color, "flashes": flashes}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("-o", "--out", help="berkas JSON keluaran (default: hanya cetak ringkasan)")
    ap.add_argument("--fps", type=float, default=10)
    ap.add_argument("--width", type=int, default=108)
    ap.add_argument("--cut-thr", type=float, default=0.16, help="ambang selisih rata-rata untuk potongan keras")
    ap.add_argument("--pan-thr", type=float, default=0.05, help="lebar frame/dtk dianggap bergerak (lambat ke atas); cepat = x2,4")
    ap.add_argument("--zoom-thr", type=float, default=0.05, help="zoom per dtk dianggap bergerak")
    ap.add_argument("--roll-thr", type=float, default=3.0, help="derajat/dtk dianggap berputar")
    ap.add_argument("--no-mask-captions", action="store_true", help="jangan kecualikan pita caption (lihat --mask-band) dari taksiran gerak")
    ap.add_argument("--mask-band", nargs=2, type=float, default=[0.58, 0.82], help="pita tinggi (pecahan) yang dikecualikan dari taksiran gerak")
    ap.add_argument("--method", choices=["flow", "hybrid"], default="flow",
                    help="flow = aliran optik (dipakai untuk statistik korpus); hybrid = tambah penaksir fitur ORB untuk ilustrasi datar")
    a = ap.parse_args()
    res = analyze(a.video, a.fps, a.width, a.cut_thr, a.pan_thr, a.zoom_thr, a.roll_thr, method=a.method, mask_band=None if a.no_mask_captions else tuple(a.mask_band))
    if a.out:
        with open(a.out, "w") as fh:
            json.dump(res, fh, indent=1)
    m = res["motion"]
    print(f"{res['meta']['duration']:.1f}s | potongan keras {len(res['cuts'])} | pergantian adegan {len(res['scene_changes'])} "
          f"({res['scene_changes_per_min']}/mnt, {res['soft_share_of_scene_changes']:.0%} lembut) | "
          f"bergerak {m['moving_share']:.0%} | luma {res['light']['luma_mean']} | "
          f"hangat {res['color']['warm_share_of_colorful']:.0%} | kilatan {len(res['flashes'])}")


if __name__ == "__main__":
    main()
