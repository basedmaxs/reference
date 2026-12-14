# Alur kerja: dari topik sampai unggah

Setiap langkah memakai alat di `scripts/`. Jalankan dari folder skill. Semua angka acuan ada di library lain.

| # | Langkah | Alat dan berkas |
|---|---|---|
| 0 | **Topik dan fakta**: pilih premis, cek minimal dua sumber, catat bagian fiktif | Ideas.md, Narration.md (bagian Fakta) |
| 1 | **Struktur**: pilih salah satu dari 7 struktur, tetapkan durasi 35-67 dtk | storystructure.md, `shotlist.py --list` |
| 2 | **Kerangka shot** dengan anggaran kata | `shotlist.py --structure aturan-aneh --duration 60 --md -o shots.md` |
| 3 | **Naskah** (isi kolom Narasi); baca keras | Narration.md |
| 4 | **Periksa waktu naskah** | `script_timing.py shots.md --strict` (kalibrasi `--calibrate`) |
| 5 | **Rancang tokoh, set, benda, palet** | Characters.md, Sets.md, Props.md, `palette.py suggest NAMA` |
| 6 | **Isi kolom Visual**, lalu buat prompt | `storyboard_prompts.py shots.md --md -o prompts.md --palette NAMA --character "..."` |
| 7 | **Gambar dasar** per adegan, tinjau konsistensi tokoh | `closeups.py` pada keluaran gambar (cek wajah), Faces.md |
| 8 | **Animasi** gambar menjadi klip (gerak kamera lambat) | motions.md, Camera.md |
| 9 | **Suara** (rekam atau sintesis), ukur kecepatan | Audio.md |
| 10 | **Caption** dari naskah bertanda waktu | `make_captions.py shots.md -o caption.ass` |
| 11 | **Rakit** di editor; potong, transisi lembut, caption, musik | editing.md, Transitions.md |
| 12 | **Mix dan normalisasi** | `audio_check.py hasil.mp4 --normalize akhir.mp4` |
| 13 | **QC** terhadap rujukan | `compare_to_corpus.py akhir.mp4`, Checklist.md |
| 14 | **Ekspor**: 1080x1920, 30 fps, H.264, AAC; cantumkan sumber fakta di deskripsi | - |

## Contoh rakit dengan ffmpeg (sederhana)

```bash
# gabung klip adegan (urutan di list.txt: file 'klip01.mp4' ...), tambah suara dan caption
ffmpeg -f concat -safe 0 -i list.txt -i suara.wav -vf "ass=caption.ass" -c:v libx264 -pix_fmt yuv420p -r 30 \
       -c:a aac -b:a 192k -shortest rakitan.mp4
```

Untuk dissolve tumpuk antar-klip gunakan editor (CapCut, DaVinci) atau filter `xfade` (`-filter_complex "xfade=transition=fade:duration=0.4:offset=..."`).

## Pemeriksaan otomatis

`python3 scripts/selftest.py` memastikan semua alat berfungsi di mesin Anda sebelum mulai.

## Keterbatasan

Alat tidak membuat gambar, suara, atau musik; mereka merencanakan, memeriksa, dan membuat caption. Layanan pembuat gambar, video, dan suara
memerlukan akun sendiri dan lisensi komersial yang harus Anda periksa.
