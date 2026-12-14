# Kamera

Sumber: gerak kamera dari aliran optik (analyze_video.py, terukur) dan pembacaan lembar kontak (diamati).

## Bingkai

- Vertikal 9:16, 1080x1920, 30 fps (semua 20 video).
- Subjek di sekitar tengah; **sepertiga bawah dijaga tenang** karena caption berada di 70% tinggi (captions.md).
- Tokoh sering kecil di set yang besar; close-up wajah mengisi bingkai.

## Ukuran shot (diamati)

| Ukuran | Pemakaian | Tahan |
|---|---|---|
| Close-up ekstrem wajah | hook, reaksi, ejekan | 0,5-1,5 dtk |
| Medium (tokoh seluruh badan + set) | aksi dan dialog | 1-3 dtk |
| Luas dari atas | taruhan, skala, lompatan lokasi | 1-3 dtk |
| Insert benda | petunjuk, label, penghitung | 0,5-2 dtk |
| Penampang atau diagram | penjelasan | 1,5-3 dtk |

## Gerak kamera (terukur, 20 video)

| Ukuran | Median | p10-p90 |
|---|---|---|
| Kamera bergerak (lambat ke atas) | 72% waktu | 56-78% |
| Gerak cepat (2,4x ambang) | 46% | 31-59% |
| Diam | 28% | 22-45% |
| Zoom-in (dorong masuk) | 27% | 17-51% |
| Zoom-out (tarik mundur) | 11% | 7-17% |
| Pan kiri atau kanan | sekitar 5% masing-masing | - |
| Tilt atas atau bawah | sekitar 5% masing-masing | - |
| Roll (berputar) | 7% | - |
| Kecepatan median | 0,058 lebar frame/dtk | 0,03-0,08 |
| Kecepatan p90 | 0,22 lebar frame/dtk | - |
| Jitter (goyangan) | 0,075 | 0,054-0,117 |

Ambang: bergerak >= 0,05 lebar frame/dtk atau 0,05 zoom/dtk; cepat = 2,4 kali itu. Roll sebagian bisa derau atau gerak objek besar.
Kesimpulan: **kamera hampir selalu hidup; dorong masuk adalah gerak paling umum**, dengan tarik mundur untuk pengungkapan.

## Sudut (diamati)

- **Dari atas:** memperlihatkan tata letak dunia (kota melingkar, jalan, kamp).
- **Dari bawah (rendah):** untuk benda besar yang mengintimidasi (guci, pohon, gelombang).
- **Setinggi mata:** dialog dan reaksi.
- **Subjektif/kamera di dalam benda:** setir, loket, jendela (Spike Effect).

## Resep

1. Beri semua adegan satu gerak lambat: dorong masuk 3-6% lebar per detik.
2. Pengungkapan: tarik mundur atau naik ke sudut atas.
3. Aksi: dolly mengikuti subjek; goyangan hanya pada benturan.
4. Penjelasan: diagram ditahan dengan dorong sangat pelan.
5. Hook dan reaksi: close-up wajah, dorong masuk.

## Jangan

- Jangan menahan layar benar-benar diam lebih dari 1-2 detik.
- Jangan menggoyang terus-menerus (jitter median 0,075 itu halus).
- Jangan memakai zoom digital agresif atau lensa mata ikan yang tidak ada di rujukan.

## Periksa

`analyze_video.py` (motion.share) dan `compare_to_corpus.py`.
