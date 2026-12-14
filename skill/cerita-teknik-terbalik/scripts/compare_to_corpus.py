#!/usr/bin/env python3
"""compare_to_corpus.py - bandingkan video Anda dengan statistik 20 video rujukan (data/corpus_stats.json).

Cara pakai:
    python3 compare_to_corpus.py VIDEO.mp4 [--no-captions] [--json] [--stats data/corpus_stats.json]

Langkah: jalankan analyze_video (potongan, gerak, cahaya, warna) dan caption_stats.video_timing (ritme caption), lalu
tandai tiap ukuran: DALAM (di antara min dan maks korpus), TEPI (di luar p10-p90 tapi dalam min-maks), atau
DI LUAR (di luar min-maks), beserta arah (di atas / di bawah) dan petunjuk perbaikan.

Catatan: ini bukan nilai mutu. Rentang rujukan berasal dari 20 video satu kreator; video yang sengaja berbeda
(misalnya lebih gelap) boleh DI LUAR. Gunakan untuk menemukan penyimpangan yang tidak disengaja: caption terlalu
lambat, kamera diam, potongan keras berlebihan, warna terlalu pucat, dan sebagainya.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze_video  # noqa: E402

STATS = os.path.join(HERE, "..", "data", "corpus_stats.json")

LABEL = {
    "cuts_per_min": ("Potongan keras per menit", "di atas rentang: terlalu banyak potongan keras; di bawah: coba beri satu potongan keras untuk benturan"),
    "scene_changes_per_min": ("Pergantian adegan per menit", "di bawah: visual terlalu lama bertahan (rujukan ~1 per 2,8 dtk); di atas: terlalu cepat"),
    "soft_share_of_scene_changes": ("Porsi transisi lembut", "rendah: terlalu banyak potongan keras; rujukan memakai tumpuk/dissolve/gerak kamera"),
    "moving_share": ("Porsi waktu kamera bergerak", "di bawah: kamera terlalu diam; beri dorong lambat di hampir tiap adegan"),
    "fast_moving_share": ("Porsi gerak cepat", "di atas: terlalu banyak gerak cepat; di bawah: tambah satu-dua gerakan menyapu"),
    "zoom_in_share": ("Porsi zoom-in", "rendah: gerak dorong masuk kurang; ini gerak paling umum di rujukan"),
    "static_share": ("Porsi diam", "tinggi: banyak bagian tanpa gerak kamera"),
    "median_speed_widths_per_s": ("Kecepatan gerak median", "tinggi: terlalu goyang; rendah: terlalu kaku"),
    "jitter": ("Jitter (goyangan)", "tinggi: gerak tidak halus"),
    "luma_mean": ("Kecerahan rata-rata", "di bawah: terlalu gelap; di atas: terlalu terang"),
    "contrast_mean": ("Kontras", "rendah: tampak pucat; tinggi: keras"),
    "vignette_center_over_edge": ("Vignette (tengah/tepi)", "<1: tepi lebih terang dari tengah; rujukan menaruh cahaya di subjek"),
    "dark_frames_share": ("Porsi frame gelap", "tinggi: terlalu banyak adegan gelap"),
    "saturation_mean": ("Saturasi", "rendah: warna pucat; rujukan jenuh sedang-tinggi"),
    "warm_share_of_colorful": ("Porsi warna hangat", "ekstrem boleh bila disengaja (satu suasana)"),
    "cool_share_of_colorful": ("Porsi warna dingin", "ekstrem boleh bila disengaja"),
    "caption_events_per_s": ("Pergantian caption per detik", "di bawah: caption terlalu lambat/panjang; rujukan ~2,4 per detik"),
    "caption_on_screen_median_s": ("Durasi tampil caption median (dtk)", "tinggi: caption terlalu panjang; pecah jadi 1-3 kata"),
    "caption_present_share": ("Porsi waktu ada caption", "rendah: ada bagian narasi tanpa caption"),
}


def metrics_from(res, cap):
    m = res["motion"]
    out = {"cuts_per_min": res["cuts_per_min"], "scene_changes_per_min": res["scene_changes_per_min"],
           "soft_share_of_scene_changes": res["soft_share_of_scene_changes"], "moving_share": m["moving_share"],
           "fast_moving_share": m.get("fast_moving_share"), "zoom_in_share": m["share"].get("zoom_in", 0),
           "static_share": m["share"].get("static", 0), "median_speed_widths_per_s": m["median_speed_widths_per_s"],
           "jitter": m["jitter"], "luma_mean": res["light"]["luma_mean"], "contrast_mean": res["light"]["contrast_mean"],
           "vignette_center_over_edge": res["light"]["vignette_center_over_edge"],
           "dark_frames_share": res["light"]["dark_frames_share"], "saturation_mean": res["color"]["saturation_mean"],
           "warm_share_of_colorful": res["color"]["warm_share_of_colorful"],
           "cool_share_of_colorful": res["color"]["cool_share_of_colorful"]}
    if cap:
        out.update({"caption_events_per_s": cap["events_per_s"], "caption_on_screen_median_s": cap["on_screen_median_s"],
                    "caption_present_share": cap["present_share"]})
    return out


def judge(val, s):
    if val is None or s is None:
        return "?", ""
    if val < s["min"]:
        return "DI LUAR", "bawah"
    if val > s["max"]:
        return "DI LUAR", "atas"
    if val < s["p10"]:
        return "TEPI", "bawah"
    if val > s["p90"]:
        return "TEPI", "atas"
    return "DALAM", ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--stats", default=STATS)
    ap.add_argument("--no-captions", action="store_true", help="lewati pengukuran caption (video tanpa caption)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    stats = json.load(open(a.stats))["stats"]
    res = analyze_video.analyze(a.video)
    cap = None
    if not a.no_captions:
        import caption_stats
        cap = caption_stats.video_timing(a.video)
    met = metrics_from(res, cap)
    rows = []
    for k, v in met.items():
        s = stats.get(k)
        verdict, direction = judge(v, s)
        rows.append({"metric": k, "value": v, "median": s and s["median"], "min": s and s["min"], "max": s and s["max"],
                     "verdict": verdict, "direction": direction})
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return
    print(f"{'Ukuran':40} {'video':>8} {'median':>8} {'p10-p90':>14}  status")
    for r in rows:
        s = stats.get(r["metric"])
        name, hint = LABEL[r["metric"]]
        rng = f"{s['p10']}-{s['p90']}" if s else "-"
        flag = r["verdict"] + (f" ({r['direction']})" if r["direction"] else "")
        print(f"{name:40} {r['value']!s:>8} {r['median']!s:>8} {rng:>14}  {flag}")
        if r["verdict"] in ("DI LUAR", "TEPI"):
            print(f"{'':40} -> {hint}")
    out_n = sum(r["verdict"] == "DI LUAR" for r in rows)
    print(f"\n{sum(r['verdict'] == 'DALAM' for r in rows)} dalam rentang, {sum(r['verdict'] == 'TEPI' for r in rows)} di tepi, {out_n} di luar (dari {len(rows)} ukuran)")


if __name__ == "__main__":
    main()
