#!/usr/bin/env python3
"""Transkripsi Inggris dengan Parakeet TDT 0.6B v2. Pakai: transcribe_en.py VIDEO KELUARAN.vtt"""
import hashlib, subprocess, sys, tarfile, urllib.request
from pathlib import Path
import numpy as np, sherpa_onnx

NAME = "sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"
URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{NAME}.tar.bz2"
SHA = "6fc4426b54aa549a0019b8a75b8dea59164e71790a37ac56a045ad57f915f714"
SR = 16000

cache = Path.home() / ".cache" / "video-en-id"
model = cache / NAME
if not (model / "tokens.txt").exists():
    cache.mkdir(parents=True, exist_ok=True)
    arc = cache / "model.tar.bz2"
    urllib.request.urlretrieve(URL, arc)
    with arc.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA if hasattr(hashlib, "file_digest") else hashlib.sha256(f.read()).hexdigest() != SHA:
            sys.exit("GALAT: checksum model tidak cocok")
    with tarfile.open(arc) as t:
        t.extractall(cache)
    arc.unlink()

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                     check=True, capture_output=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
rec = sherpa_onnx.OfflineRecognizer.from_transducer(
    encoder=str(model / "encoder.int8.onnx"), decoder=str(model / "decoder.int8.onnx"),
    joiner=str(model / "joiner.int8.onnx"), tokens=str(model / "tokens.txt"), model_type="nemo_transducer")

def stamp(s):
    ms = int(round(s * 1000))
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}.{ms%1000:03}"

cues, start = [], 0
while start < len(audio):
    end = len(audio)
    if end - start > 30 * SR:  # potong di titik paling hening antara detik 20-30
        lo, step = start + 20 * SR, SR // 10
        energy = [np.abs(audio[i:i + step]).mean() for i in range(lo, start + 30 * SR, step)]
        end = lo + int(np.argmin(energy)) * step + step // 2
    st = rec.create_stream()
    st.accept_waveform(SR, audio[start:end])
    rec.decode_stream(st)
    toks, times, off = st.result.tokens, st.result.timestamps, start / SR
    buf, t0 = "", None
    for i, (tok, t) in enumerate(zip(toks, times)):
        t0 = t if t0 is None else t0
        buf += tok
        nxt = toks[i + 1] if i + 1 < len(toks) else " "
        if i + 1 == len(toks) or (buf.rstrip().endswith((".", "?", "!")) and nxt.startswith((" ", "▁"))):
            cues.append((off + t0, off + t + 0.2, buf.replace("▁", " ").strip()))
            buf, t0 = "", None
    start = end

out = Path(sys.argv[2])
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("WEBVTT\n\n" + "".join(f"{stamp(a)} --> {stamp(b)}\n{x}\n\n" for a, b, x in cues), encoding="utf-8")
print(out, len(cues), "baris")
