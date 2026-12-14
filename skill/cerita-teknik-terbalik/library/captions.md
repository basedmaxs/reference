# Caption (teks layar)

Sumber: ritme dari video pada 15 fps (caption_stats.py --video), posisi dan ukuran dari OCR (caption_stats.py --keyframes),
20 video. Angka **terukur**.

## Spesifikasi (terukur)

| Ukuran | Median | Rentang |
|---|---|---|
| Pergantian caption per detik | 2,39 | 2,06-2,61 |
| Durasi tampil satu caption | 0,385 dtk | 0,33-0,40 |
| Porsi waktu ada caption | 98% | 97-100% |
| Kata per caption (rata-rata) | 1,5 | 1,29-2,47 |
| Porsi caption satu kata | 62% | 25-76% |
| Pusat horizontal | 0,502 lebar | 0,499-0,503 |
| Pusat vertikal | 0,704 tinggi (70% ke bawah) | 0,695-0,707 |
| Tinggi huruf | 0,040 tinggi frame (sekitar 77 px pada 1920) | 0,035-0,047 |
| Lebar caption satu kata | 0,21 lebar frame | - |

Cakupan: sedikitnya 71% kata isi (>= 4 huruf) tampil di layar (batas bawah karena derau OCR). Caption **tidak** selalu menampilkan
semua kata, tetapi hampir sepanjang waktu ada teks.

## Gaya (diamati)

- Putih, sangat tebal (sans-serif tebal), garis tepi hitam tebal, tanpa bayangan, tanpa kotak latar.
- Huruf kecil-besar biasa (bukan kapital semua); tanda baca tetap ditampilkan kadang-kadang.
- Animasi masuk-keluar caption tidak terukur dari keyframe; caption tampak berganti seketika mengikuti suara (usulan: tanpa animasi besar, agar ritme tetap bersih).
- Satu baris saja; pecah sebelum lebih dari kira-kira 18 karakter.
- Berada di tengah horizontal, sedikit di bawah tengah (di atas sepertiga bawah), jauh dari tepi bawah yang tertutup antarmuka aplikasi.

## Aturan pemecahan

1. 1-3 kata per caption, mayoritas satu kata (target 60-65% satu kata, rata-rata 1,4-1,5).
2. Kata fungsi menempel ke kata isi berikutnya ("di", "yang", "dan", "ke").
3. Pecah setelah tanda baca. Setelah dua caption satu kata, boleh gabung dua kata supaya tidak monoton.
4. Waktu caption mengikuti waktu kata; jangan menahan caption lebih dari sekitar 0,5 dtk.
5. Dengan narasi Indonesia 2,3-2,6 kata/dtk, laju caption sekitar 1,6-1,9 per detik; itu wajar, bukan 2,4.

## Cara membuat

```bash
python3 scripts/make_captions.py naskah.md -o caption.ass --font "NamaFontTebal"
ffmpeg -i video.mp4 -vf "ass=caption.ass" -c:a copy hasil.mp4
```

`make_captions.py` sudah dikalibrasi: posisi pusat (540,1352) pada 1080x1920 dan tinggi teks terukur 0,041 (rujukan 0,040).
Font: pilih sans-serif sangat tebal yang berlisensi untuk dipakai; nama font di `--font` harus terpasang.

## Jangan

- Jangan menaruh caption di tepi bawah (tertutup tombol platform).
- Jangan memakai kotak latar atau bayangan lembut; tekstur gaya ini adalah garis tepi tebal.
- Jangan mengubah ukuran antar-caption; ukuran konstan.

## Periksa

`caption_stats.py ocr_captions.json --video hasil.mp4` dan `compare_to_corpus.py hasil.mp4`.
