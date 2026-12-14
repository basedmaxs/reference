# Library gaya: video penjelasan "aturan aneh lalu penjelasan"

Rujukan untuk membuat video vertikal 35-67 detik berbahasa Indonesia dengan gaya yang diturunkan dari 20 video rujukan
(1080x1920, 30 fps, satu narator, karakter datar berkepala bulat di set 3D).

## Cara membaca label

| Label | Arti |
|---|---|
| **terukur** | angka dari alat di `scripts/` pada 20 video (median, rentang). Bisa diulang dengan `selftest.py` dan skrip analisis. |
| **diamati** | hasil membaca lembar kontak (35 frame per video) dan transkrip; bukan angka. |
| **usulan** | saran praktik yang belum diuji pada video Anda atau tidak ada di rujukan. |

## Daftar berkas

| Berkas | Isi |
|---|---|
| storystructure.md | 7 struktur cerita, beat dan batas persen, engsel, penutup |
| Narration.md | gaya naskah, penghubung, humor lisan, adaptasi ke bahasa Indonesia |
| captions.md | caption 1-3 kata: ritme, posisi, ukuran, aturan pemecahan |
| editing.md | ritme potongan dan pergantian adegan, hubungan dengan suara |
| Transitions.md | transisi lembut, potongan keras, kapan memakainya |
| Camera.md | ukuran shot, sudut, komposisi, gerak kamera terukur |
| motions.md | gerak karakter, objek, kerumunan, partikel; anggaran gerak |
| Characters.md | peran, kostum, proporsi, skala |
| Faces.md | desain wajah, ekspresi, kapan close-up |
| Sets.md | katalog latar dan aturan membangun set |
| Props.md | benda penjelas: papan, penghitung, dokumen, alat |
| Infographics.md | penampang, diagram, penghitung, peta |
| light.md | cahaya: kecerahan, sumber, kontras, vignette |
| color.md | warna: palet, saturasi, hangat-dingin, warna sebagai alur |
| Effects.md | efek: ledakan, kilatan, kabut, tembus pandang, getaran |
| Audio.md | kenyaringan, suara, musik, efek bunyi (sebagian usulan) |
| Humor.md | pola lelucon dan cara menerjemahkannya |
| Pipeline.md | alur kerja dari topik sampai unggah, dengan alat yang dipakai |
| Checklist.md | daftar periksa sebelum rilis |
| Ideas.md | benih topik (semua klaim wajib diverifikasi) |
| Glossary.md | istilah |

## Batasan penting

- Statistik dihitung pada frame diperkecil (108 px lebar, 10 fps); gerak objek besar bisa terbaca sebagai gerak kamera.
- Audio (musik, efek bunyi) **tidak** dianalisis; kenyaringan terukur hanya dari video yang sudah diunggah ke platform.
- Waktu kata dari transkripsi adalah perkiraan, jadi jeda dan porsi ucapan tidak diukur.
- 20 video berasal dari satu kreator dan satu gaya; ini bukan norma semua video penjelasan.
- Buat karakter, latar, musik, dan naskah ORIGINAL. Library ini menjelaskan pola, bukan menyalin aset.
