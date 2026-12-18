#!/usr/bin/env python3
"""corpus_report.py - rangkum hasil analyze_video.py dan caption_stats.py dari banyak video.

Cara pakai:
    python3 corpus_report.py --video-json DIR [--caption-json DIR] [--caption-video-json DIR] [-o laporan.md] [--json-out stats.json]

  --video-json          folder berisi <nama>.json keluaran analyze_video.py
  --caption-json        folder berisi <nama>.json keluaran caption_stats.py (timing + geometry dari keyframe)
  --caption-video-json  folder berisi <nama>.json keluaran caption_stats.py --video (ritme dari video)

Keluaran: tabel per video dan ringkasan korpus (median, min, maks) dalam markdown.
Semua angka adalah hasil pengukuran otomatis; baca batasan di docstring analyze_video.py.
"""
import argparse
import glob
import json
import os
import statistics as st


def load_dir(d):
    out = {}
    if d:
        for f in sorted(glob.glob(os.path.join(d, "*.json"))):
            out[os.path.basename(f)[:-5]] = json.load(open(f))
    return out


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(st.median(xs), 3) if xs else None


def rng(xs):
    xs = [x for x in xs if x is not None]
    return (round(min(xs), 3), round(max(xs), 3)) if xs else (None, None)


def row(label, xs, unit=""):
    lo, hi = rng(xs)
    return f"| {label} | {med(xs)}{unit} | {lo} - {hi}{unit} |"


def stats_dict(V, cap, capv, names):
    """Statistik ringkas dengan kunci tetap (dipakai compare_to_corpus.py)."""
    def s(xs):
        xs = sorted(x for x in xs if x is not None)
        if not xs:
            return None
        q = lambda p: xs[min(len(xs) - 1, int(round(p * (len(xs) - 1))))]
        return {"median": round(st.median(xs), 4), "min": round(xs[0], 4), "max": round(xs[-1], 4),
                "p10": round(q(0.1), 4), "p90": round(q(0.9), 4), "n": len(xs)}
    T = [capv[n]["video_timing"] for n in names if n in capv]
    C = [cap[n] for n in names if n in cap]
    G = [c["geometry"] for c in C if c.get("geometry")]
    return {
        "cuts_per_min": s([v["cuts_per_min"] for v in V]),
        "scene_changes_per_min": s([v["scene_changes_per_min"] for v in V]),
        "soft_share_of_scene_changes": s([v["soft_share_of_scene_changes"] for v in V]),
        "moving_share": s([v["motion"]["moving_share"] for v in V]),
        "fast_moving_share": s([v["motion"].get("fast_moving_share") for v in V]),
        "zoom_in_share": s([v["motion"]["share"].get("zoom_in", 0) for v in V]),
        "static_share": s([v["motion"]["share"].get("static", 0) for v in V]),
        "median_speed_widths_per_s": s([v["motion"]["median_speed_widths_per_s"] for v in V]),
        "jitter": s([v["motion"]["jitter"] for v in V]),
        "luma_mean": s([v["light"]["luma_mean"] for v in V]),
        "contrast_mean": s([v["light"]["contrast_mean"] for v in V]),
        "vignette_center_over_edge": s([v["light"]["vignette_center_over_edge"] for v in V]),
        "dark_frames_share": s([v["light"]["dark_frames_share"] for v in V]),
        "saturation_mean": s([v["color"]["saturation_mean"] for v in V]),
        "warm_share_of_colorful": s([v["color"]["warm_share_of_colorful"] for v in V]),
        "cool_share_of_colorful": s([v["color"]["cool_share_of_colorful"] for v in V]),
        "caption_events_per_s": s([t["events_per_s"] for t in T]),
        "caption_on_screen_median_s": s([t["on_screen_median_s"] for t in T]),
        "caption_present_share": s([t["present_share"] for t in T]),
        "caption_center_y": s([g["center_y_frac_median"] for g in G]),
        "caption_text_height": s([g["text_height_frac_median"] for g in G]),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video-json", required=True)
    ap.add_argument("--caption-json")
    ap.add_argument("--caption-video-json")
    ap.add_argument("-o", "--out")
    ap.add_argument("--json-out", help="simpan statistik ringkas (median, min, maks, p10, p90) sebagai JSON")
    a = ap.parse_args()
    vid, cap, capv = load_dir(a.video_json), load_dir(a.caption_json), load_dir(a.caption_video_json)
    names = sorted(vid)
    L = []
    L.append(f"# Laporan korpus ({len(names)} video)\n")
    L.append("## Per video\n")
    L.append("| Video | Durasi | Potongan keras | Pergantian adegan/mnt | Lembut | Bergerak | Cepat | Zoom in | Luma | Hangat | Dingin | Saturasi |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for n in names:
        d = vid[n]; m = d["motion"]; c = d["color"]
        L.append(f"| {n[:34]} | {d['meta']['duration']:.0f}s | {len(d['cuts'])} | {d['scene_changes_per_min']} | "
                 f"{d['soft_share_of_scene_changes']:.0%} | {m['moving_share']:.0%} | {m.get('fast_moving_share', 0):.0%} | {m['share'].get('zoom_in', 0):.0%} | "
                 f"{d['light']['luma_mean']} | {c['warm_share_of_colorful']:.0%} | {c['cool_share_of_colorful']:.0%} | "
                 f"{c['saturation_mean']} |")
    V = [vid[n] for n in names]
    L.append("\n## Ringkasan korpus (median | rentang)\n")
    L.append("| Ukuran | Median | Rentang |\n|---|---|---|")
    L.append(row("Potongan keras per menit", [v["cuts_per_min"] for v in V]))
    L.append(row("Pergantian adegan per menit", [v["scene_changes_per_min"] for v in V]))
    L.append(row("Porsi transisi lembut", [v["soft_share_of_scene_changes"] for v in V]))
    L.append(row("Porsi waktu kamera bergerak (lambat ke atas)", [v["motion"]["moving_share"] for v in V]))
    L.append(row("Porsi waktu kamera bergerak cepat", [v["motion"].get("fast_moving_share") for v in V]))
    for k in ("static", "zoom_in", "zoom_out", "pan_left", "pan_right", "tilt_up", "tilt_down", "roll"):
        L.append(row(f"  porsi {k}", [v["motion"]["share"].get(k, 0) for v in V]))
    for k in ("zoom_in", "zoom_out", "pan_left", "pan_right"):
        L.append(row(f"  porsi {k} (cepat)", [v["motion"].get("fast_share", {}).get(k, 0) for v in V]))
    L.append(row("Kecepatan gerak median (lebar frame/dtk)", [v["motion"]["median_speed_widths_per_s"] for v in V]))
    L.append(row("Kecepatan gerak p90 (lebar frame/dtk)", [v["motion"]["p90_speed_widths_per_s"] for v in V]))
    L.append(row("Jitter (goyangan)", [v["motion"]["jitter"] for v in V]))
    L.append(row("Luma rata-rata (0-1)", [v["light"]["luma_mean"] for v in V]))
    L.append(row("Kontras (std luma)", [v["light"]["contrast_mean"] for v in V]))
    L.append(row("Vignette (tengah / tepi)", [v["light"]["vignette_center_over_edge"] for v in V]))
    L.append(row("Porsi frame gelap (<0.25)", [v["light"]["dark_frames_share"] for v in V]))
    L.append(row("Saturasi rata-rata", [v["color"]["saturation_mean"] for v in V]))
    L.append(row("Porsi hangat dari piksel berwarna", [v["color"]["warm_share_of_colorful"] for v in V]))
    L.append(row("Porsi dingin dari piksel berwarna", [v["color"]["cool_share_of_colorful"] for v in V]))
    L.append(row("Kilatan per video", [len(v["flashes"]) for v in V]))
    if capv:
        T = [capv[n]["video_timing"] for n in names if n in capv]
        L.append(row("Pergantian caption per detik (dari video)", [t["events_per_s"] for t in T]))
        L.append(row("Durasi tampil caption median (dtk)", [t["on_screen_median_s"] for t in T]))
        L.append(row("Caption terlihat sepanjang durasi", [t["present_share"] for t in T]))
    if cap:
        C = [cap[n] for n in names if n in cap]
        L.append(row("Kata per frasa caption (rata-rata, OCR)", [c["timing"].get("words_per_phrase_mean") for c in C]))
        L.append(row("Porsi caption 1 kata", [c["timing"].get("share_1_word") for c in C]))
        G = [c["geometry"] for c in C if c.get("geometry")]
        L.append(row("Posisi vertikal pusat caption (0=atas, 1=bawah)", [g["center_y_frac_median"] for g in G]))
        L.append(row("Posisi horizontal pusat caption", [g["center_x_frac_median"] for g in G]))
        L.append(row("Tinggi huruf caption (frac tinggi frame)", [g["text_height_frac_median"] for g in G]))
        L.append(row("Lebar teks caption (frac lebar frame)", [g["text_width_frac_median"] for g in G]))
    # palet gabungan: warna dominan lintas video
    L.append("\n## Palet dominan per video (6 warna)\n")
    for n in names:
        L.append(f"- {n[:40]}: " + " ".join(c["hex"] for c in vid[n]["color"]["palette"]))
    text = "\n".join(L) + "\n"
    if a.json_out:
        json.dump({"videos": len(names), "stats": stats_dict(V, cap, capv, names)}, open(a.json_out, "w"), indent=1)
    if a.out:
        open(a.out, "w").write(text)
    print(text)


if __name__ == "__main__":
    main()
