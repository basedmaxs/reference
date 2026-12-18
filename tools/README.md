# Alat

Dua kelompok; keduanya hanya untuk mereproduksi isi repositori, bukan untuk membuat video.

- `ekstraksi/`: alur yang menghasilkan `archive/` (skrip resmi video-to-code-skill dijalankan dengan pengganti `whisper.py` berbasis Parakeet,
  lalu `post.py` membuat `narration.md` dan lembar kontak, `archive.py` menyusun folder). Beberapa skrip lama (`ocr_scan.py`, `align.py`, `suspect.py`,
  `screenonly.py`) digantikan oleh `analisis/ocr_captions.py` dan `analisis/verify_transcript.py`.
- `analisis/`: pengukuran yang menghasilkan `metrics/`: `analyze_video.py` (potongan, gerak kamera, cahaya, warna), `caption_stats.py` (ritme dan
  posisi caption), `ocr_captions.py` (teks layar), `verify_transcript.py` (transkrip terhadap teks layar), `narration_stats.py` (gaya naskah),
  `corpus_report.py` (rangkuman), `contact_sheet.py`, `closeups.py`, dan `build_reference_index.py` (membangun `index.json`).

Butuh Python 3.10+, numpy, opencv, Pillow, ffmpeg; `rapidocr_onnxruntime` untuk OCR. Video asli tidak ada di repositori, jadi skrip yang membaca video
hanya bisa dijalankan bila Anda punya berkas aslinya.
