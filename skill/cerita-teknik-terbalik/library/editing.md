# Editing (ritme potongan dan pergantian adegan)

Sumber: analyze_video.py pada 20 video (10 fps, 108 px), scene_changes dan cuts. Angka **terukur** kecuali ditandai.

## Ritme (terukur)

| Ukuran | Median | p10-p90 | Rentang |
|---|---|---|---|
| Pergantian adegan per menit | 21,8 | 14,6-25,8 | 12,7-28,9 |
| Rata-rata satu adegan | sekitar 2,8 dtk | - | - |
| Potongan keras per menit | 2,2 | 0-6,0 | 0-8,8 |
| Porsi pergantian yang lembut | 96% | 80-100% | 74-100% |
| Keyframe unik per detik (visual berubah) | sekitar 1,9 | - | - |

Maknanya: **ada ritme visual yang cepat (sekitar tiap 2,8 detik), tetapi hampir semuanya disambung lembut**, bukan lewat potongan
keras. Potongan keras jarang dan dipakai untuk benturan atau lompatan lokasi. Tiga video dengan potongan keras terbanyak:
Mine Salting (9), Astronauts (7), Spike Effect (6); sebab pastinya tidak diukur (dugaan: pergantian tokoh dan lokasi).

## Hubungan dengan suara (terukur)

Pergantian adegan jatuh dalam 0,3 detik dari batas ucapan (akhir klausa atau jeda) sebanyak **50%**, dibanding 32% bila waktu diacak.
Jadi ada kecenderungan mengikuti suara, tetapi bukan aturan ketat: setengah pergantian terjadi di tengah klausa, mengikuti
isi gambar. **Usulan:** ganti visual pada batas klausa untuk perpindahan penting; gerakkan kamera untuk yang lain.

## Pola yang diamati

- Satu klausa penting = satu gambar baru; satu kalimat = 2-4 gambar.
- Beat pembuka dan penutup lebih lambat atau tertahan; beat bukti dan montase paling cepat.
- Lompatan lokasi memakai gambar luas (dari atas) sebagai "tanda baca".
- Close-up wajah ditahan 0,5-1,5 dtk sebagai reaksi, lalu kembali ke aksi.
- Satu gambar penampang atau diagram ditahan 1,5-3 dtk di bagian penjelasan, dengan dorong lambat.
- Penutup memotong di puncak; tidak ada layar akhir atau logo.

## Resep

1. Hitung adegan: `durasi / 2,8` (60 dtk -> sekitar 21). `shotlist.py` melakukannya per beat.
2. Pilih transisi: lembut untuk hampir semua pergantian (lihat Transitions.md); keras maksimal 0-6 per menit.
3. Taruh potongan keras pada benturan (hasil aksi, ledakan, pengungkapan) dan lompatan tempat.
4. Pastikan tiap adegan punya gerak kamera kecil (lihat Camera.md); jangan menahan layar diam lebih dari sekitar 2 detik.
5. Kunci suara dulu, baru atur gambar; caption mengikuti suara (captions.md).

## Jangan

- Jangan memotong keras tiap 2-3 detik (itu bukan gaya ini; porsi lembutnya 96%).
- Jangan menaruh dua perubahan besar bersamaan (potongan + kamera cepat + efek).
- Jangan menambah layar akhir, ajakan berlangganan, atau logo.

## Periksa

`analyze_video.py hasil.mp4` dan `compare_to_corpus.py hasil.mp4` (lihat potongan keras, pergantian adegan, porsi lembut).
