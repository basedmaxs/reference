#!/usr/bin/env python3
"""build_reference_index.py - bangun index.json dan metrics/ dari hasil analisis 20 video rujukan.

Keluaran (di --out):
  index.json                 indeks mesin: satu entri per video (jalur berkas, spesifikasi, ekstraksi, struktur, metrik ringkas)
  metrics/per_video.json     metrik ringkas per video (sama dengan bagian 'metrics' di index.json, dalam satu berkas)
  metrics/analyze/<nama>.json        keluaran lengkap analyze_video.py (potongan, gerak, cahaya, warna, deret gerak)
  metrics/captions/<nama>.json       statistik caption dari keyframe (waktu OCR, geometri)
  metrics/captions_video/<nama>.json ritme caption dari video pada 15 fps
  metrics/narration_stats.json       statistik naskah dari transkrip

Cara pakai:
    python3 build_reference_index.py --storage ~/video-to-code-skill-storage --corpus DIR --corpus-cap DIR --corpus-capv DIR \
        --narr-stats FILE --out OUTDIR [--corpus-stats FILE --palettes FILE --report FILE]
"""
import argparse
import glob
import json
import os
import shutil

TIPE = {"Your_Brain_s_Secret_Idea_Zone": "klaim-demo-sains", "Why_the_Second_Draw_Always_Wins": "aturan-aneh",
        "Why_Samurai_Feared_The_Flying_Thunder": "aturan-aneh", "Why_Sailors_Carried_Storm_Oil": "aturan-aneh",
        "Why_Humans_Can_t_Pick_Random_Numbers": "pertanyaan-perumpamaan", "Why_Astronauts_Can_t_Flush_in_Space": "aturan-aneh",
        "What_the_Grave_Bell_Really_Meant": "pembalikan-ganda", "The_Window_That_Breaks_Japan_s_Gambling_Law": "pertanyaan-perumpamaan",
        "The_Town_Built_Around_a_Button": "misteri-tertutup", "The_Strangest_Tree_of_World_War_I": "aturan-aneh",
        "The_Spike_Effect": "aturan-aneh", "The_Prisoner_Who_Tunneled_Into_a_Bank": "aturan-aneh",
        "The_Pink_Prison_Cell_Experiment": "aturan-aneh", "The_Job_Nobody_Wants_in_Japan": "sudut-orang-kedua",
        "The_Ancient_Jar_That_Warned_an_Empire": "aturan-aneh", "How_Painkillers_Actually_Work": "pertanyaan-perumpamaan",
        "He_Could_Spot_Winning_Tickets_Just_by_Looking": "aturan-aneh", "How_Mine_Salting_Worked": "aturan-aneh",
        "Levels_of_Pirate_Cannonballs": "eskalasi-bertingkat", "How_a_Mirror_Rigged_a_Horse_Race": "aturan-aneh"}


def title(n):
    return n.replace("_", " ").replace(" s ", "'s ").replace("Can t", "Can't").replace("Japan s", "Japan's").replace("Don t", "Don't")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--storage", required=True)
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--corpus-cap", required=True)
    ap.add_argument("--corpus-capv", required=True)
    ap.add_argument("--narr-stats", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--corpus-stats")
    ap.add_argument("--palettes")
    ap.add_argument("--report")
    a = ap.parse_args()
    S = os.path.expanduser(a.storage)
    stats = {r[0]: r for f in ("stats.json", "stats4.json") for r in json.load(open(os.path.join(S, ".shim", f)))}
    narr = {os.path.basename(os.path.dirname(os.path.dirname(v["file"]))).split("Ricks_Clips_-_")[-1]: v
            for v in json.load(open(a.narr_stats))["videos"]}
    os.makedirs(os.path.join(a.out, "metrics"), exist_ok=True)
    for sub in ("analyze", "captions", "captions_video"):
        os.makedirs(os.path.join(a.out, "metrics", sub), exist_ok=True)
    entries = []
    for d in sorted(glob.glob(os.path.join(S, "archive", "*"))):
        folder = os.path.basename(d)
        n = folder.split("Ricks_Clips_-_")[1]
        if n not in stats:
            continue
        _, w, h, fps, dur, kf, mb, seg, words, ptime = stats[n]
        an = json.load(open(os.path.join(a.corpus, n + ".json")))
        cap = json.load(open(os.path.join(a.corpus_cap, n + ".json")))
        capv = json.load(open(os.path.join(a.corpus_capv, n + ".json")))
        nv = narr[n]
        for src, sub in ((os.path.join(a.corpus, n + ".json"), "analyze"), (os.path.join(a.corpus_cap, n + ".json"), "captions"),
                         (os.path.join(a.corpus_capv, n + ".json"), "captions_video")):
            shutil.copy(src, os.path.join(a.out, "metrics", sub, n + ".json"))
        m, c, li = an["motion"], an["color"], an["light"]
        g = cap.get("geometry", {})
        metrics = {
            "editing": {"hard_cuts": len(an["cuts"]), "cuts_per_min": an["cuts_per_min"], "scene_changes_per_min": an["scene_changes_per_min"],
                        "soft_share_of_scene_changes": an["soft_share_of_scene_changes"]},
            "camera": {"moving_share": m["moving_share"], "fast_moving_share": m.get("fast_moving_share"),
                       "static_share": m["share"].get("static", 0), "zoom_in_share": m["share"].get("zoom_in", 0),
                       "median_speed_widths_per_s": m["median_speed_widths_per_s"], "jitter": m["jitter"],
                       "method": "flow, pita caption 58-82% dikecualikan"},
            "light": {"luma_mean": li["luma_mean"], "contrast_mean": li["contrast_mean"],
                      "vignette_center_over_edge": li["vignette_center_over_edge"], "dark_frames_share": li["dark_frames_share"]},
            "color": {"palette": [x["hex"] for x in c["palette"]], "saturation_mean": c["saturation_mean"],
                      "warm_share": c["warm_share_of_colorful"], "cool_share": c["cool_share_of_colorful"]},
            "captions": {"events_per_s": capv["video_timing"]["events_per_s"], "on_screen_median_s": capv["video_timing"]["on_screen_median_s"],
                         "present_share": capv["video_timing"]["present_share"],
                         "words_per_phrase_mean_ocr": cap["timing"].get("words_per_phrase_mean"),
                         "center_y_frac": g.get("center_y_frac_median"), "text_height_frac": g.get("text_height_frac_median")},
            "narration": {"sentences": nv["sentences"], "words": nv["words"], "words_per_s": nv["words_per_s"],
                          "words_per_sentence_median": nv["words_per_sentence_median"], "first_sentence_words": nv["first_sentence_words"],
                          "last_sentence_words": nv["last_sentence_words"], "first_question_rel": nv["first_question_rel"],
                          "you_see_first_rel": nv["markers"].get("You see", {}).get("first_rel")}}
        entries.append({
            "name": n, "title": title(n), "structure_label": TIPE.get(n), "structure_label_note": "label saya (interpretasi), bukan dari kreator",
            "archive_dir": "archive/" + folder,
            "files": {"summary": f"archive/{folder}/summary.md", "narration": f"archive/{folder}/narration.md",
                      "analysis": f"archive/{folder}/analysis/analysis.json", "transcript": f"archive/{folder}/analysis/transcript.json",
                      "ocr_captions": f"archive/{folder}/analysis/ocr_captions.json", "contact_sheet": f"archive/{folder}/analysis/contact_sheet.jpg",
                      "keyframes_dir": f"archive/{folder}/analysis/keyframes/",
                      "metrics_analyze": f"metrics/analyze/{n}.json", "metrics_captions": f"metrics/captions/{n}.json",
                      "metrics_captions_video": f"metrics/captions_video/{n}.json"},
            "video": {"width": w, "height": h, "fps": fps, "duration_s": dur, "source_file": f"Ricks_Clips_-_{n}.webm (tidak disertakan)"},
            "extraction": {"keyframes": kf, "keyframes_mb": mb, "transcript_segments": seg, "transcript_words": words, "processing_time": ptime,
                           "transcription_engine": "Parakeet TDT 0.6B v2 (Inggris); koreksi berdasarkan teks layar di corrections.md"},
            "metrics": metrics})
    json.dump({"description": "Indeks mesin untuk 20 video rujukan. Semua jalur relatif terhadap akar repositori.",
               "videos": len(entries), "schema_version": 1, "entries": entries},
              open(os.path.join(a.out, "index.json"), "w"), indent=1, ensure_ascii=False)
    json.dump({e["name"]: e["metrics"] for e in entries}, open(os.path.join(a.out, "metrics", "per_video.json"), "w"), indent=1)
    shutil.copy(a.narr_stats, os.path.join(a.out, "metrics", "narration_stats.json"))
    for src, name in ((a.corpus_stats, "corpus_stats.json"), (a.palettes, "palettes.json"), (a.report, "corpus_report.md")):
        if src:
            shutil.copy(src, os.path.join(a.out, "metrics", name))
    print(f"{len(entries)} video -> {a.out}")


if __name__ == "__main__":
    main()
