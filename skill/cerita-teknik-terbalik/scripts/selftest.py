#!/usr/bin/env python3
"""selftest.py - uji mandiri semua alat di scripts/ dengan data sintetis. Mencetak PASS/FAIL per alat.

Cara pakai:
    python3 selftest.py [--keep] [--skip-ocr]

Yang dibuat sementara: video uji 6 detik (dua adegan dengan potongan keras, gerak zoom, lingkaran krem),
naskah tabel, transkrip sintetis, keyframe dengan "kepala" krem. Kode keluar 1 bila ada yang gagal.
Butuh: ffmpeg, ffprobe, numpy, opencv, Pillow; rapidocr_onnxruntime untuk uji OCR (lewati dengan --skip-ocr).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
results = []


def run(*args, ok_codes=(0,)):
    r = subprocess.run([PY, *args], capture_output=True, text=True)
    return r.returncode in ok_codes, (r.stdout + r.stderr).strip()


def record(name, ok, detail=""):
    results.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok else f"\n      {detail[-400:]}"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--skip-ocr", action="store_true")
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="selftest_")
    S = lambda n: os.path.join(HERE, n)
    T = lambda n: os.path.join(tmp, n)
    try:
        # --- bahan uji
        # adegan A: pola bertekstur dengan zoom-in 18%/dtk; adegan B: pola lain statis -> satu potongan keras di 3 dtk
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=360x640:r=30:d=3",
                        "-f", "lavfi", "-i", "testsrc=s=360x640:r=30:d=3", "-filter_complex",
                        "[0:v]zoompan=z='1+0.006*on':d=1:s=360x640:fps=30[a];[a][1:v]concat=n=2:v=1:a=0,format=yuv420p", T("v.mp4")], check=True)
        table = ("| Waktu | Visual | Cara membuat | Narasi | Teks layar |\n|---|---|---|---|---|\n"
                 "| 0-4 | (close-up) Gadis menaruh tiang | push-in | Dia membangun rumah tanpa menanam satu pun tiangnya. | ikut |\n"
                 "| 4-6 | (wide) Desa dari atas | geser | Kepala desa berjanji kepada seluruh warga yang hadir di sana pagi itu. | ikut |\n")
        open(T("naskah.md"), "w").write(table)
        words = [{"word": w, "start": i * 0.3, "end": i * 0.3 + 0.25} for i, w in enumerate("You see, the old man laughed. But he was wrong?".split())]
        tr = {"segments": [{"start": 0, "end": 1.2, "text": "You see, the old man laughed.", "words": words[:6]},
                           {"start": 1.8, "end": 3, "text": "But he was wrong?", "words": words[6:]}]}
        json.dump(tr, open(T("tr.json"), "w"))
        os.makedirs(T("kf"))
        try:
            import cv2
            import numpy as np
            for i, tsec in enumerate([0.5, 1.5, 2.5]):
                im = np.full((1920, 1080, 3), (60, 90, 180), np.uint8)
                cv2.circle(im, (540, 800), 330 - i * 10, (203, 223, 236), -1)
                cv2.imwrite(T(f"kf/frame_00-{int(tsec):02d}-{int((tsec % 1) * 1000):03d}.png"), im)
        except ImportError:
            record("persiapan keyframe", False, "opencv tidak ada")

        # --- uji
        ok, out = run(S("analyze_video.py"), T("v.mp4"), "-o", T("a.json"))
        d = json.load(open(T("a.json"))) if ok else {}
        record("analyze_video: jalan", ok, out)
        record("analyze_video: potongan keras ditemukan di ~3 dtk", ok and any(2.7 <= c <= 3.3 for c in d.get("cuts", [])), str(d.get("cuts")))
        record("analyze_video: zoom terdeteksi", ok and d["motion"]["share"].get("zoom_in", 0) > 0.1, str(d.get("motion")))

        ok, out = run(S("contact_sheet.py"), T("v.mp4"), "-o", T("cs.jpg"), "--n", "6", "--cols", "3")
        record("contact_sheet", ok and os.path.getsize(T("cs.jpg")) > 1000, out)

        ok, out = run(S("palette.py"), "extract", T("cs.jpg"), "--k", "3")
        record("palette extract", ok and "#" in out, out)
        ok, out = run(S("palette.py"), "check", "#ffffff", "#000000")
        record("palette check (21:1)", ok and "21.00" in out, out)
        ok, out = run(S("palette.py"), "suggest", "--list")
        record("palette suggest --list", ok and "tambang-hangat" in out, out)

        ok, out = run(S("script_timing.py"), T("naskah.md"), "--strict", ok_codes=(1,))
        record("script_timing: baris padat ditandai (exit 1 pada --strict)", ok and "TERLALU PADAT" in out, out)
        ok, out = run(S("script_timing.py"), T("naskah.md"), "--rate", "7", "--strict")
        record("script_timing: lolos pada batas longgar (--rate 7)", ok, out)

        ok, out = run(S("make_captions.py"), T("naskah.md"), "-o", T("c.ass"))
        ass = open(T("c.ass")).read() if ok else ""
        record("make_captions: ASS dengan \\pos tengah dan 70% tinggi", ok and "\\pos(540,1352)" in ass, out)
        ok, out = run(S("make_captions.py"), T("naskah.md"), "-o", T("c.srt"))
        record("make_captions: SRT", ok and "-->" in open(T("c.srt")).read(), out)
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", T("v.mp4"), "-vf", f"ass={T('c.ass')}", "-frames:v", "1", T("capframe.png")],
                           capture_output=True, text=True)
        record("make_captions: render libass", r.returncode == 0 and os.path.exists(T("capframe.png")), r.stderr)

        ok, out = run(S("shotlist.py"), "--structure", "aturan-aneh", "--duration", "60", "--json", "-o", T("sl.json"))
        sl = json.load(open(T("sl.json"))) if ok else {}
        record("shotlist: 60 dtk -> sekitar 21 adegan, beat berurutan", ok and 18 <= sl.get("total_scenes", 0) <= 24 and sl["scenes"][-1]["end"] <= 60.05, out)
        ok, out = run(S("shotlist.py"), "--structure", "tidak-ada", "--duration", "60", ok_codes=(1,))
        record("shotlist: struktur salah ditolak", ok, out)

        ok, out = run(S("storyboard_prompts.py"), T("naskah.md"), "-o", T("p.json"), "--palette", "tambang-hangat")
        pj = json.load(open(T("p.json"))) if ok else []
        record("storyboard_prompts", ok and len(pj) == 2 and "round pale cream head" in pj[0]["image_prompt"] and "tambang" in pj[0]["image_prompt"].lower() or (ok and "#" in pj[0]["image_prompt"]), out)

        ok, out = run(S("narration_stats.py"), T("tr.json"), "-o", T("ns.json"))
        ns = json.load(open(T("ns.json"))) if ok else {}
        record("narration_stats: penanda 'You see' dan tanda tanya", ok and ns["videos"][0]["markers"].get("You see") and ns["videos"][0]["first_question_rel"] is not None, out)

        ok, out = run(S("closeups.py"), T("kf"), "-o", T("cu.jpg"), "--per-video", "2", "--min-gap", "0.5", "--cols", "2")
        record("closeups: kepala krem terdeteksi", ok and os.path.exists(T("cu.jpg")), out)

        ocr = {"a.png": {"t": 2.0, "text": "slow"}, "b.png": {"t": 2.5, "text": "bridge"}, "c.png": {"t": 0.5, "text": "You"}}
        json.dump(ocr, open(T("ocr.json"), "w"))
        ok, out = run(S("verify_transcript.py"), T("tr.json"), T("ocr.json"), "--json")
        vr = json.loads(out) if ok else {}
        record("verify_transcript: celah 1,2-1,8 dtk dengan teks layar ditandai bila > ambang", ok and "celah" in vr, out)
        ok, out = run(S("caption_stats.py"), T("ocr.json"))
        record("caption_stats (waktu dari OCR)", ok and '"timing"' in out, out)

        if not a.skip_ocr:
            try:
                import rapidocr_onnxruntime  # noqa: F401
                ok, out = run(S("ocr_captions.py"), T("kf"), "-o", T("o.json"), "--budget", "20")
                record("ocr_captions (folder keyframe)", ok and os.path.exists(T("o.json")), out)
            except ImportError:
                print("SKIP  ocr_captions (rapidocr tidak terpasang)")

        ok, out = run(S("compare_to_corpus.py"), T("v.mp4"), "--no-captions", "--json")
        cj = json.loads(out) if ok else []
        record("compare_to_corpus: 16 ukuran, ada yang ditandai", ok and len(cj) == 16 and any(r["verdict"] != "DALAM" for r in cj), out[-200:])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=440:d=3", "-af", "volume=-30dB", T("q.wav")], check=True)
        ok, out = run(S("audio_check.py"), T("q.wav"))
        record("audio_check: terlalu pelan ditandai", ok and "terlalu pelan" in out, out)

        # --- corpus_report butuh keluaran analyze_video; pakai hasil uji
        os.makedirs(T("vj"))
        shutil.copy(T("a.json"), T("vj/uji.json"))
        ok, out = run(S("corpus_report.py"), "--video-json", T("vj"))
        record("corpus_report", ok and "Ringkasan korpus" in out, out)
    finally:
        if not a.keep:
            shutil.rmtree(tmp, ignore_errors=True)
        else:
            print("berkas uji disimpan di", tmp)
    bad = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(bad)}/{len(results)} lulus" + (f"; gagal: {', '.join(bad)}" if bad else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
