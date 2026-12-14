# Efek

Sumber: pembacaan 20 lembar kontak (diamati) dan deteksi kilatan dan goyangan (terukur). Prinsip: **efek hemat, dihemat untuk puncak**.

## Terukur

| Ukuran | Median | Rentang |
|---|---|---|
| Kilatan kecerahan mendadak per video | 0 | 0-1 (satu di Cannonballs) |
| Jitter kamera | 0,075 | 0,02-0,118 |

Artinya: tidak ada kilatan putih sebagai transisi, dan goyangan kamera halus.

## Pustaka efek (diamati)

| Efek | Tampilan | Dipakai untuk |
|---|---|---|
| Ledakan jamur | awan membara 3D bergaya, tanpa realisme | penutup puncak (Samurai, Cannonballs) |
| Gelombang raksasa dan kapal terangkat | ombak melengkung dengan sinar dari atas | klimaks (Sailors) |
| Cincin kejut | busur melingkar di sekitar benda atau tokoh | benturan kecil, getaran (Idea Zone) |
| Tembus pandang (cutaway) | badan atau benda tampak dalam gelembung atau penampang | pindah ke penjelasan |
| Sinar cahaya (god rays), matahari terbit | berkas dari atas atau tepi | fajar, pengharapan, bencana |
| Debu, serpihan, percikan, asap | partikel kecil di latar | menghidupkan adegan, menandai benturan |
| Retak dan urat merah | garis retak di lantai, urat merah di wajah | puncak amarah (Pink Prison) |
| Vignette dan tint warna | tepi menggelap, seluruh ruang berwarna | suasana (ruang merah muda, dalam tubuh merah) |
| Bokeh dan cahaya neon | latar kabur, pendar | kota malam (Gambling Window) |
| Masker teropong atau cermin | gambar bulat dengan tepi gelap | melihat lewat alat (Mirror) |
| Penghitung berubah angka | angka menyala lalu berganti | perjalanan waktu atau akibat |
| Teks besar | satu istilah besar di atas gambar (mis. HYPNAGOGIA) | memperkenalkan istilah kunci |

## Aturan

1. Satu efek besar per video (penutup); efek kecil boleh di latar tiap adegan.
2. Efek dibuat bergaya (bentuk sederhana, warna jenuh) agar menyatu dengan set 3D datar; hindari efek fotorealistik.
3. Tidak memakai kilatan putih penuh layar sebagai transisi (terukur 0).
4. Goyangan kamera hanya pada benturan; jaga jitter di sekitar 0,02-0,12.
5. Efek mengikuti suara: ledakan tepat di kata kunci, bukan sesudahnya.

## Jangan

- Jangan menumpuk efek (ledakan + goyang + kilatan + zoom) pada satu momen.
- Jangan memakai preset filter aplikasi (glitch, VHS, retro); tidak ada di rujukan.

## Periksa

`analyze_video.py` -> `flashes` dan `motion.jitter`.
