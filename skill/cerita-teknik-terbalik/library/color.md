# Warna

Sumber: palet k-means dan statistik warna dari analyze_video.py (terukur, 20 video) dan pembacaan lembar kontak (diamati).
Hex adalah **rata-rata klaster**, bukan warna tepat berkas sumber; gunakan sebagai arah, bukan sebagai spesifikasi.

## Terukur

| Ukuran | Median | p10-p90 | Rentang |
|---|---|---|---|
| Saturasi rata-rata | 0,45 | 0,37-0,53 | 0,32-0,65 |
| Porsi hangat dari piksel berwarna | 53% | 28-85% | 18-97% |
| Porsi dingin dari piksel berwarna | 41% | 11-58% | 3-79% |

Kesimpulan: warna **jenuh sedang-tinggi** dan seimbang hangat-dingin secara rata-rata, tetapi **tiap video memilih satu suasana yang condong**
(misalnya tambang 97% hangat, antariksa 79% dingin).

## Pola (diamati)

- **Kepala krem tetap** di semua video; tokoh selalu paling terang di tengah warna latar.
- **Satu palet per lokasi**, dan berubah mengikuti alur: kota biru malam lalu padang hijau terang (Button); abu-biru lalu merah muda (Pink Prison);
  krem dapur lalu merah dalam tubuh (Painkillers); senja ungu, malam biru, kilas balik hijau, fajar merah muda (Grave Bell).
- **Hangat melawan dingin untuk dua pihak:** kapal merah-oranye di laut biru (Sailors); biru lawan merah-putih (Cannonballs).
- **Warna pakaian = peran** (Characters.md); jangan memakai warna peran itu untuk latar tempat tokoh berdiri.
- **Aksen jenuh** untuk benda kunci (tombol merah, kartu emas, kapsul biru-hijau).

## Palet rujukan (dari 20 video; `scripts/palette.py suggest NAMA`)

| Nama | 5 warna dominan | Kecerahan | Saturasi | Hangat / dingin | Suasana |
|---|---|---|---|---|---|
| apartemen-gelap-kartu | #211a2a #e1d8cd #78452d #918b96 #2f4073 | 0.418 | 0.448 | 61% / 34% | ungu-cokelat gelap, kartu jingga-emas bercahaya |
| tambang-hangat | #6a4225 #331f15 #a26c38 #c39d71 #6c7580 | 0.391 | 0.548 | 97% / 2% | terowongan kayu dan batu cokelat-oranye, satu lampu hangat |
| dalam-tubuh | #934639 #d56a5b #572424 #c8a29d #6b6882 | 0.462 | 0.507 | 87% / 7% | interior tubuh merah-merah muda, dapur krem di luar |
| kota-pacuan-hangat | #36262c #645f59 #b55f2c #ad9a86 #d8d8de | 0.455 | 0.445 | 57% / 31% | kota hangat, hijau cerah bukit dan trek, langit biru |
| pulau-karang-siang | #c08e69 #8f543b #452d35 #d8ccbd #6fafdd | 0.482 | 0.487 | 59% / 32% | laut biru jernih, kayu hangat, senja pada tahap api |
| istana-emas | #362c3d #9d7a69 #6e4f45 #e3ab7f #445aa5 | 0.438 | 0.411 | 64% / 30% | emas dan merah istana, oranye fajar, biru malam bencana |
| kantor-sejuk | #6c8d9e #1d43b2 #bab1b5 #312a3e #e9e7e7 | 0.512 | 0.439 | 23% / 60% | kantor hijau-biru terang yang tampak ramah |
| penjara-merah-muda | #617383 #98a8b1 #2e3c52 #e4dede #d15185 | 0.528 | 0.372 | 29% / 51% | abu-biru dingin berhadapan dengan merah muda jenuh |
| penjara-biru-emas | #574d56 #272740 #bab1a3 #808386 #dfded6 | 0.464 | 0.329 | 46% / 47% | biru-putih dingin penjara, emas hangat brankas |
| kota-teal-taksi | #28252f #665b63 #9296a7 #dbd7d2 #24a187 | 0.433 | 0.324 | 35% / 55% | teal dan kuning taksi sebagai identitas kota |
| parit-lumpur | #2f1f25 #79503a #ece3da #c09267 #9ba6c9 | 0.482 | 0.384 | 68% / 29% | cokelat-oranye siang, abu-biru malam, kayu hangat di bunker |
| kota-lingkaran-biru | #7f8cb1 #32468e #453842 #d8cab5 #cb8f52 | 0.476 | 0.459 | 28% / 51% | biru malam kota melingkar; hijau terang padang setelah pembalikan |
| kota-neon | #1b1f3f #55251a #494977 #ba9a89 #9a613d | 0.337 | 0.515 | 48% / 47% | gang malam ungu-biru, aula jingga-merah, neon |
| desa-senja-salju | #291d3e #ddbcbd #7a4c2f #3e4295 #6b7fdd | 0.416 | 0.517 | 38% / 48% | senja ungu-oranye, malam biru bersalju, kilas balik hijau cerah |
| antariksa | #06061a #282939 #4c5773 #949ba7 #e5e9ea | 0.244 | 0.526 | 18% / 79% | hitam-biru tua dengan aksen oranye pada pesawat |
| bank-gurun-krem | #e3b78e #c58c62 #82614a #ddd9ca #4b3931 | 0.597 | 0.38 | 85% / 11% | krem dan jingga hangat, senja merah muda di adegan penjelasan |
| laut-badai | #385bd4 #2b1a22 #202f8e #e1a04f #904727 | 0.406 | 0.648 | 41% / 58% | laut biru jenuh, kapal merah-oranye, kontras dingin-hangat tinggi |
| kemah-malam | #2a2934 #43495c #683b2b #7e7d88 #b3703b | 0.302 | 0.374 | 44% / 55% | malam biru dengan api unggun oranye sebagai satu-satunya cahaya hangat |
| gurun-siang | #2d2238 #c79a72 #595f88 #84483a #e3d2c1 | 0.436 | 0.48 | 59% / 36% | jalan kota barat di siang terik, langit biru jenuh, pasir jingga |
| ruang-fokus-gelap | #191210 #482f21 #95643f #355576 #dfc1a2 | 0.255 | 0.498 | 74% / 26% | ruang bundar gelap, satu bohlam gantung, pola lingkaran konsentris |

## Aturan

1. Pilih satu palet per lokasi dan catat; pakai ulang antar-adegan lokasi sama.
2. Komposisi per bingkai (usulan): 1 warna dominan sekitar 60%, 1 pendamping sekitar 30%, 1 aksen sekitar 10% (benda kunci).
3. Ganti palet total **hanya sekali** untuk pembalikan utama.
4. Pastikan caption putih dengan garis hitam tetap terbaca: `palette.py check "#ffffff" HEX_LATAR` (kontras < 4,5 -> andalkan garis tepi tebal).
5. Pertahankan warna kepala tokoh sama di semua adegan.

## Jangan

- Jangan memakai neon penuh di seluruh bingkai sekaligus kecuali satu adegan (Gambling Window memakainya sebagai identitas satu lokasi).
- Jangan pucat: saturasi di bawah sekitar 0,37 keluar dari rentang rujukan.

## Periksa

`palette.py extract hasil.mp4 --k 6` dan `compare_to_corpus.py hasil.mp4` (saturasi, hangat, dingin).
