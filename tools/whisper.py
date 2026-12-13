"""Pengganti `whisper` untuk lingkungan tanpa akses model Whisper.
Meniru load_model(...).transcribe(path, word_timestamps=True) dengan Parakeet TDT 0.6B v2 (Inggris)."""
import subprocess
from pathlib import Path
import numpy as np
import sherpa_onnx

_NAME = "sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"
_DIR = Path.home() / ".cache" / "video-en-id" / _NAME
SR = 16000

class _Model:
    def __init__(self):
        self.rec = sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=str(_DIR / "encoder.int8.onnx"), decoder=str(_DIR / "decoder.int8.onnx"),
            joiner=str(_DIR / "joiner.int8.onnx"), tokens=str(_DIR / "tokens.txt"), model_type="nemo_transducer")

    def transcribe(self, path, word_timestamps=True, verbose=False, language=None, **kw):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                             check=True, capture_output=True).stdout
        if not raw:
            raise RuntimeError("no audio")
        audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        words, start = [], 0
        while start < len(audio):
            end = len(audio)
            if end - start > 30 * SR:
                lo, step = start + 20 * SR, SR // 10
                e = [np.abs(audio[i:i + step]).mean() for i in range(lo, start + 30 * SR, step)]
                end = lo + int(np.argmin(e)) * step + step // 2
            st = self.rec.create_stream(); st.accept_waveform(SR, audio[start:end]); self.rec.decode_stream(st)
            off = start / SR
            cur = None
            for tok, t in zip(st.result.tokens, st.result.timestamps):
                if tok.startswith(" ") or tok.startswith("\u2581") or cur is None:
                    if cur: words.append(cur)
                    cur = {"word": tok.replace("\u2581", "").strip(), "start": off + t, "end": off + t + 0.2}
                else:
                    cur["word"] += tok
                    cur["end"] = off + t + 0.2
            if cur: words.append(cur)
            start = end
        for i, w in enumerate(words[:-1]):
            w["end"] = min(w["end"], words[i + 1]["start"]) if words[i + 1]["start"] > w["start"] else w["end"]
        segs, buf = [], []
        for w in words:
            buf.append(w)
            if w["word"].endswith((".", "?", "!")):
                segs.append(buf); buf = []
        if buf: segs.append(buf)
        out = [{"id": i, "start": b[0]["start"], "end": b[-1]["end"],
                "text": " ".join(x["word"] for x in b), "words": [dict(x) for x in b]} for i, b in enumerate(segs)]
        return {"language": "en", "text": " ".join(s["text"] for s in out), "segments": out}

def load_model(name="base", *a, **k):
    return _Model()
