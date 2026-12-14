# Transisi

Sumber: pergantian adegan (terukur, 96% lembut) dan pembacaan lembar kontak (diamati).

## Jenis (diamati)

| Jenis | Ciri | Dipakai untuk |
|---|---|---|
| Dissolve tumpuk | dua adegan terlihat bersamaan sekitar 0,3-0,6 dtk, perkiraan dari frame, tidak terukur (karakter "hantu" tembus pandang) | perpindahan lokasi atau waktu; paling umum |
| Gerak kamera menyapu | kamera bergerak melewati benda atau ke langit/lantai lalu tiba di adegan baru | pindah ke adegan lanjutan tanpa jeda |
| Potongan keras | pergantian instan | benturan, hasil aksi, lompatan tempat, ledakan |
| Masker lingkaran (iris/teropong) | gambar bulat dengan sekeliling gelap | melihat melalui alat (cermin, teropong) |
| Ganti palet | seluruh warna berubah sekaligus | pembalikan cerita (kota biru malam menjadi padang hijau terang) |
| Masuk ke dalam | kamera masuk ke mata atau tubuh dan tampil penampang | pindah dari cerita ke penjelasan |
| Pencocokan bentuk | bentuk benda lama menjadi benda baru | menyambung dua gambar (usulan; tidak terukur) |

## Data (terukur)

- Pergantian adegan 21,8 per menit; 96% lembut (rentang 74-100%).
- Potongan keras 2,2 per menit; video dengan potongan terbanyak (Mine Salting 9, Astronauts 7, Spike Effect 6) tetap 74-100% lembut.
- Kilatan kecerahan hampir tidak ada (satu di Cannonballs): transisi tidak memakai flash putih.

## Aturan

1. Default: dissolve tumpuk 0,3-0,6 dtk sambil kamera tetap bergerak.
2. Gunakan "masuk ke dalam" tepat pada engsel penjelasan (sekitar 70% durasi).
3. Potongan keras hanya pada puncak atau lompatan; simpan untuk momen yang terasa seperti benturan.
4. Ganti palet total hanya sekali per video (pembalikan utama).
5. Jangan memakai wipe, geser, atau efek transisi bawaan aplikasi yang mencolok; tidak ada di rujukan.

## Periksa

`analyze_video.py` -> `scene_changes[].type` ("hard" atau "soft"); target porsi lembut >= 80%.
