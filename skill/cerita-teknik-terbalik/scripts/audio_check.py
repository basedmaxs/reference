#!/usr/bin/env python3
"""audio_check.py - ukur kenyaringan video/audio (LUFS terpadu, LRA, puncak) dan bandingkan dengan rujukan.

Cara pakai:
    python3 audio_check.py VIDEO.mp4 [--target -14] [--tolerance 1.5] [--json]
    python3 audio_check.py VIDEO.mp4 --normalize hasil.mp4          # normalisasi ke target (dua lintasan loudnorm)

Rujukan (20 video, ebur128): LUFS terpadu median -14,0 (rentang -15,6 sampai -14,0), LRA median 2,2 LU.
Artinya: kenyaringan seragam, dinamika sempit (suara narator dominan, musik dan efek berada di bawahnya).
Catatan: nilai rujukan diukur dari berkas yang sudah melalui pemrosesan platform; untuk ekspor sendiri
target -14 LUFS dengan puncak sejati <= -1,5 dBTP adalah titik awal yang aman, bukan aturan.
Butuh: ffmpeg.
"""
import argparse
import json
import re
import subprocess
import sys


def measure(path):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-vn", "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    s = r.stderr.split("Summary:")[-1]
    g = lambda pat: (lambda m: float(m[1]) if m else None)(re.search(pat, s))
    res = {"lufs": g(r"I:\s+(-?[\d.]+) LUFS"), "lra": g(r"LRA:\s+([\d.]+) LU"), "true_peak_dbtp": g(r"Peak:\s+(-?[\d.]+) dBFS")}
    if res["lufs"] is None:
        sys.exit("tidak ada aliran audio atau ffmpeg gagal mengukur")
    return res


def normalize(src, dst, target, tp=-1.5, lra=3.0):
    """Dua lintasan loudnorm: ukur dulu, lalu terapkan dengan nilai terukur (hasil lebih akurat daripada satu lintasan)."""
    first = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", src, "-vn", "-af",
                            f"loudnorm=I={target}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", first, re.S)
    if not m:
        sys.exit("gagal membaca hasil loudnorm")
    j = json.loads(m.group(0))
    flt = (f"loudnorm=I={target}:TP={tp}:LRA={lra}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
           f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-nostdin", "-i", src, "-c:v", "copy", "-af", flt, "-c:a", "aac", "-b:a", "192k", dst], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--target", type=float, default=-14.0)
    ap.add_argument("--tolerance", type=float, default=1.5)
    ap.add_argument("--normalize", metavar="KELUARAN")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = measure(a.video)
    flags = []
    if abs(res["lufs"] - a.target) > a.tolerance:
        flags.append(f"LUFS {res['lufs']} di luar {a.target} +/- {a.tolerance}: " + ("terlalu pelan" if res["lufs"] < a.target else "terlalu keras"))
    if res["lra"] is not None and res["lra"] > 6:
        flags.append(f"LRA {res['lra']} LU lebar (rujukan ~2,2): musik atau efek mungkin terlalu keras terhadap suara")
    if res["true_peak_dbtp"] is not None and res["true_peak_dbtp"] > -1.0:
        flags.append(f"puncak {res['true_peak_dbtp']} dBFS terlalu tinggi (target <= -1,5): risiko distorsi saat dikompres platform")
    res["flags"] = flags
    if a.json:
        print(json.dumps(res, indent=1, ensure_ascii=False))
    else:
        print(f"LUFS terpadu {res['lufs']} | LRA {res['lra']} LU | puncak {res['true_peak_dbtp']} dBFS")
        print("\n".join(flags) if flags else "dalam rentang rujukan")
    if a.normalize:
        normalize(a.video, a.normalize, a.target)
        print("dinormalisasi ->", a.normalize, measure(a.normalize))


if __name__ == "__main__":
    main()
