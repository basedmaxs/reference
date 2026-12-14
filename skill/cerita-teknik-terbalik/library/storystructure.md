# Struktur cerita

Sumber: 20 transkrip (narration_stats.py) dan pembacaan visual. Batas persen adalah perkiraan hasil sintesis; angka
statistik di tabel pertama adalah **terukur**.

## Angka naskah (terukur, 20 video)

| Ukuran | Median | Rentang |
|---|---|---|
| Durasi | 61 dtk | 34-67 |
| Kata per video (Inggris) | 222 | 137-246 |
| Kalimat per video | 17 | 9-22 |
| Kata per detik | 3,68 | - |
| Kata per kalimat | 12,5 | - |
| Kalimat pertama | 14 kata (berakhir di 6% durasi) | 6-21 kata |
| Kalimat terakhir | 18,5 kata (lebih panjang dari rata-rata) | - |
| Tanda tanya pertama | di 21% durasi (ada di 15 dari 20 video) | - |
| Kalimat diawali penghubung (But/And/So/Then/Now) | 30% | - |
| Frasa "You see" | 15 dari 20 video | - |

Engsel "You see": di **10** video ia menjadi pivot ke penjelasan (65-91% durasi, median 71%); di **8** video ia muncul juga di
awal (5-15%) sebagai pembuka cerita; 5 video tidak memakainya.

## Prinsip yang berulang (diamati)

1. **Kalimat pertama = klaim, aturan, tindakan aneh, atau pertanyaan.** Tidak ada salam, judul, atau perkenalan.
2. **Satu tokoh, satu pegangan.** Penonton memegang satu tokoh atau satu benda dari awal sampai akhir.
3. **Otoritas yang salah.** Orang berwenang (kapten, kaisar, bos, penjaga, warga) meremehkan; tokoh utama tidak berubah.
4. **Petunjuk kecil disimpan.** Satu detail diselipkan tanpa tekanan lalu dipakai di pengungkapan (tangan lawan, tidak ada jejak kaki, istri tidak di beranda).
5. **Penjelasan dalam 2-3 langkah sebab-akibat**, satu analogi sehari-hari, satu gambar penampang.
6. **Penutup tanpa moral**: puncak aksi, fakta dingin, atau satu kalimat jawaban. Tidak ada ajakan menonton atau ringkasan.

## Tujuh struktur

Batas dan fungsi tiap beat ada di `data/structures.json` dan dipakai `shotlist.py`.

| Struktur | Pakai bila | Contoh rujukan |
|---|---|---|
| aturan-aneh | ada tindakan yang tampak salah dan satu mekanisme yang membuktikan benar | Samurai, Sailors, Second Draw, Spike Effect, Pink Prison, Prisoner, Mine Salting, Ancient Jar, WWI Tree, Mirror Horse Race |
| pertanyaan-perumpamaan | topik abstrak yang bisa dijelaskan satu model rumah tangga | Painkillers, Random Numbers, Gambling Window |
| misteri-tertutup | Anda ingin penonton menyimpulkan sendiri | Town Built Around a Button |
| pembalikan-ganda | cerita punya dua kejutan (apa yang tampak, lalu apa yang sebenarnya) | Grave Bell |
| eskalasi-bertingkat | daftar tingkat dengan balasan antarpihak, tanpa tokoh | Pirate Cannonballs |
| klaim-demo-sains | klaim aneh, demonstrasi fisik, penjelasan ilmiah | Idea Zone |
| sudut-orang-kedua | penonton menjadi tokoh ("kamu") | Job Nobody Wants in Japan |

### Beat umum untuk "aturan-aneh" (persen durasi)

| Beat | Rentang | Fungsi |
|---|---|---|
| Hook | 0-7 | satu kalimat tindakan atau aturan aneh |
| Taruhan | 7-20 | siapa, apa yang dipertaruhkan, skala (satu gambar luas) |
| Ejekan atau penolakan | 20-42 | otoritas menertawakan; tokoh tetap |
| Bukti yang tampak keliru | 42-68 | pesaing menang atau akibat aneh; petunjuk kecil |
| Engsel | 68-74 | "Jadi begini," pivot ke mekanisme |
| Penjelasan | 74-92 | sebab-akibat, analogi, penampang |
| Penutup | 92-100 | puncak aksi atau kalimat jawaban |

## Jenis penutup (diamati)

- **Puncak aksi** dipotong (ledakan: Samurai, Cannonballs; gelombang: Sailors).
- **Fakta dingin** (Grave Bell: rumah menjadi miliknya).
- **Kalimat jawaban + wajah lega** (Painkillers).
- **Ujung terbuka** diucapkan tokoh (Button).
- **Tawa dibalik** (Mirror Horse Race: tak ada lagi yang tertawa).

## Cara memeriksa

`shotlist.py --structure NAMA --duration 60` untuk kerangka waktu; `script_timing.py` untuk memastikan kata muat;
`narration_stats.py` untuk membandingkan naskah Anda dengan angka di atas.
