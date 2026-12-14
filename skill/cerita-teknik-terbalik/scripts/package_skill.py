#!/usr/bin/env python3
"""package_skill.py - validasi seluruh skill lalu kemas menjadi zip.

Cara pakai:
    python3 scripts/package_skill.py [FOLDER_SKILL] [-o keluaran.zip] [--no-run]

Pemeriksaan:
  1. SKILL.md: frontmatter, name = nama folder (huruf kecil/angka/tanda hubung), description 1-1024 karakter
  2. berkas library wajib ada (22 berkas) dan tidak kosong
  3. semua rujukan `library/...`, `scripts/...`, `data/...`, `references/...` di SKILL.md benar-benar ada
  4. semua skrip .py: sintaks valid (py_compile) dan `--help` jalan (dilewati dengan --no-run)
  5. data/*.json valid; struktur cerita: beat menutup 0 sampai 1 tanpa celah
Zip tidak menyertakan __pycache__ dan berkas sementara.
"""
import argparse
import glob
import json
import os
import py_compile
import re
import subprocess
import sys
import zipfile

REQUIRED = ["README.md", "storystructure.md", "Narration.md", "captions.md", "editing.md", "Transitions.md", "Camera.md",
            "motions.md", "Characters.md", "Faces.md", "Sets.md", "Props.md", "Infographics.md", "light.md", "color.md",
            "Effects.md", "Audio.md", "Humor.md", "Pipeline.md", "Checklist.md", "Ideas.md", "Glossary.md"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    ap.add_argument("-o", "--out")
    ap.add_argument("--no-run", action="store_true")
    a = ap.parse_args()
    d = os.path.abspath(a.folder)
    errors, warns = [], []
    text = open(os.path.join(d, "SKILL.md"), encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        sys.exit("GALAT: frontmatter SKILL.md tidak ada")
    meta = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)
    name, desc = meta.get("name", "").strip(), meta.get("description", "").strip()
    if not re.fullmatch(r"[a-z0-9-]{1,64}", name) or name != os.path.basename(d):
        errors.append(f"name '{name}' harus huruf kecil/angka/tanda hubung dan sama dengan folder '{os.path.basename(d)}'")
    if not 0 < len(desc) <= 1024:
        errors.append("description harus 1-1024 karakter")
    elif len(desc) > 300:
        warns.append(f"description {len(desc)} karakter (>300): pertimbangkan dipersingkat")
    for f in REQUIRED:
        p = os.path.join(d, "library", f)
        if not os.path.exists(p) or os.path.getsize(p) < 200:
            errors.append(f"library/{f} tidak ada atau terlalu kecil")
    for ref in sorted(set(re.findall(r"`((?:library|scripts|data|references)/[A-Za-z0-9_./-]+)`", text))):
        if not os.path.exists(os.path.join(d, ref)):
            errors.append(f"rujukan di SKILL.md tidak ada: {ref}")
    for f in sorted(glob.glob(os.path.join(d, "scripts", "*.py"))):
        try:
            py_compile.compile(f, doraise=True)
        except py_compile.PyCompileError as e:
            errors.append(f"sintaks {os.path.basename(f)}: {e}")
            continue
        if not a.no_run:
            r = subprocess.run([sys.executable, f, "--help"], capture_output=True, text=True)
            if r.returncode != 0 and "subperintah" not in r.stdout:
                errors.append(f"{os.path.basename(f)} --help gagal: {(r.stderr or r.stdout)[-200:]}")
    for f in sorted(glob.glob(os.path.join(d, "data", "*.json"))):
        try:
            j = json.load(open(f, encoding="utf-8"))
        except ValueError as e:
            errors.append(f"{os.path.basename(f)} bukan JSON valid: {e}")
            continue
        if os.path.basename(f) == "structures.json":
            for k, v in j["structures"].items():
                b = v["beats"]
                if abs(b[0]["from"]) > 1e-9 or abs(b[-1]["to"] - 1) > 1e-9 or any(abs(x["to"] - y["from"]) > 1e-9 for x, y in zip(b, b[1:])):
                    errors.append(f"struktur '{k}': beat tidak menutup 0..1 tanpa celah")
    for w in warns:
        print("PERINGATAN:", w)
    if errors:
        sys.exit("GALAT:\n- " + "\n- ".join(errors))
    out = a.out or os.path.join(os.path.dirname(d), name + ".zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(d):
            dirs[:] = [x for x in dirs if x != "__pycache__"]
            for f in files:
                if f.endswith((".pyc", ".tmp")):
                    continue
                full = os.path.join(root, f)
                z.write(full, os.path.join(name, os.path.relpath(full, d)))
    print(f"OK: {len(REQUIRED)} berkas library, {len(glob.glob(os.path.join(d, 'scripts', '*.py')))} skrip -> {out}")


if __name__ == "__main__":
    main()
