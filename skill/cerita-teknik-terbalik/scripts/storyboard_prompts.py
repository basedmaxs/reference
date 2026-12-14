#!/usr/bin/env python3
"""storyboard_prompts.py - ubah daftar shot menjadi prompt gambar dan prompt gerak video yang konsisten gayanya.

Masukan (pilih satu):
  * JSON keluaran shotlist.py --json  (field: scenes[].visual opsional, shot_size, camera, start, end)
  * tabel markdown "Daftar shot" dengan kolom Waktu, Visual, Cara membuat
    (isi kolom Visual dengan adegan konkret; awalan "(close-up)" / "(wide)" dst. dipakai sebagai ukuran shot)

Cara pakai:
    python3 storyboard_prompts.py shots.md -o prompts.json [--palette tambang-hangat] [--expression smug]
    python3 storyboard_prompts.py shots.json --md -o prompts.md --character "gadis tukang kayu berbaju merah"

Prompt gambar = adegan + ukuran shot + token gaya (karakter, set, cahaya, komposisi) + palet (opsional).
Prompt video  = "image-to-video": gerak kamera dari kolom Cara membuat + durasi shot + catatan gerak halus.
Token gaya dari data/style_tokens.json; palet dari data/palettes.json. Prompt negatif ikut dikeluarkan.
Penting: tulis visual dengan tokoh dan latar ORIGINAL; jangan menyebut karakter atau merek milik orang lain.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")


def load_json(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as fh:
        return json.load(fh)


def parse_time(tok):
    tok = tok.strip().replace(",", ".")
    sec = 0.0
    for p in tok.split(":"):
        sec = sec * 60 + float(p)
    return sec


def read_markdown(path):
    rows, header = [], None
    for line in open(path, encoding="utf-8"):
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        low = [c.lower() for c in cells]
        if "waktu" in low and "visual" in low:
            header = low
            continue
        if header is None or set("".join(cells)) <= set("-: "):
            continue
        m = re.match(r"^([\d:.,]+)\s*[-\u2013]\s*([\d:.,]+)$", cells[header.index("waktu")])
        if not m:
            continue
        cam_i = next((i for i, c in enumerate(header) if "cara" in c), None)
        rows.append({"start": parse_time(m[1]), "end": parse_time(m[2]), "visual": cells[header.index("visual")],
                     "camera": cells[cam_i] if cam_i is not None else ""})
    if header is None:
        sys.exit("tabel dengan kolom 'Waktu' dan 'Visual' tidak ditemukan")
    return rows


def read_input(path):
    if path.endswith(".json"):
        d = json.load(open(path, encoding="utf-8"))
        return d["scenes"] if isinstance(d, dict) else d
    return read_markdown(path)


SIZE_WORDS = [("close-up", "close-up"), ("extreme close", "close-up"), ("insert", "insert"), ("diagram", "diagram"),
              ("wide", "wide"), ("establishing", "wide"), ("medium", "medium")]
MOVE_WORDS = [("push-in", "push-in"), ("dorong", "push-in"), ("dolly", "dolly"), ("mengitari", "orbit"), ("orbit", "orbit"),
              ("putar", "orbit"), ("mundur", "pull-back"), ("pull-back", "pull-back"), ("geser", "drift"), ("drift", "drift"),
              ("tahan", "static"), ("diam", "static")]


def pick(text, table, default):
    t = text.lower()
    for key, val in table:
        if key in t:
            return val
    return default


def make(scene, tokens, palette=None, character=None, expression=None):
    visual = re.sub(r"^\([^)]*\)\s*", "", scene.get("visual", "").strip()) or scene.get("note", "") or "scene"
    size = pick((scene.get("visual", "") + " " + scene.get("shot_size", "")), SIZE_WORDS, "medium")
    move = pick(scene.get("camera", ""), MOVE_WORDS, "push-in")
    dur = max(0.5, scene["end"] - scene["start"])
    expr = tokens["expressions"].get(expression or "", tokens["face_default"])
    char = character or "the main character"
    parts = [visual + ".", tokens["shot_size_mod"][size] + ".", f"{char}: {tokens['character']}, {expr}.",
             tokens["set"] + ".", tokens["light"] + ".", tokens["composition"] + ".", tokens["camera"] + "."]
    if palette:
        parts.append("Color palette: " + ", ".join(palette["colors"][:5]) + f" ({palette['mood']}).")
    img = " ".join(parts)
    vid = (f"Animate the image: {tokens['camera_move_mod'][move]}, {dur:.1f} seconds, 30 fps. Small natural character motion only "
           f"(blink, head turn, arm gesture). Keep the character design, outline and colors unchanged. No cuts.")
    return {"start": scene["start"], "end": scene["end"], "shot_size": size, "move": move, "image_prompt": img,
            "video_prompt": vid, "negative_prompt": tokens["negative"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("shots")
    ap.add_argument("-o", "--out")
    ap.add_argument("--md", action="store_true", help="keluaran markdown (default JSON)")
    ap.add_argument("--palette", help="nama palet dari data/palettes.json")
    ap.add_argument("--character", help="deskripsi tokoh utama (Inggris) agar konsisten antarshot")
    ap.add_argument("--expression", help="ekspresi default: deadpan, smug, panic, delight, shout, dread")
    a = ap.parse_args()
    tokens = load_json("style_tokens.json")
    pal = None
    if a.palette:
        pals = load_json("palettes.json")["palettes"]
        if a.palette not in pals:
            sys.exit(f"palet '{a.palette}' tidak ada; lihat: python3 palette.py suggest --list")
        pal = pals[a.palette]
    out = [make(s, tokens, pal, a.character, a.expression) for s in read_input(a.shots)]
    if a.md:
        text = "".join(f"## {i}. {p['start']:.1f}-{p['end']:.1f} dtk ({p['shot_size']}, {p['move']})\n\n**Gambar:** {p['image_prompt']}\n\n"
                       f"**Video:** {p['video_prompt']}\n\n**Negatif:** {p['negative_prompt']}\n\n" for i, p in enumerate(out, 1))
    else:
        text = json.dumps(out, ensure_ascii=False, indent=1)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(text)
        print(f"{len(out)} prompt -> {a.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
