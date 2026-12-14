# Gerak (karakter, objek, kerumunan, partikel)

Catatan jujur: **yang terukur hanya gerak kamera** (lihat Camera.md). Gerak karakter dan objek dibaca dari keyframe diam,
jadi isi di bawah adalah **diamati** (dari pose dan urutan frame) atau **usulan**.

## Karakter (diamati)

- Pose besar dan jelas: lengan terangkat, tubuh condong, kaki panjang melangkah; siluet terbaca bahkan tanpa wajah.
- Ekspresi wajah berubah cepat di tengah gerak (lihat Faces.md); tubuh tidak perlu banyak gerak bila wajah bereaksi.
- Anggota badan tipis seperti tongkat sehingga gerak ayun mudah dan murah.
- Kerumunan: banyak sosok kecil identik bergerak serempak atau menumpuk; satu-dua individu dibedakan warna.

## Objek (diamati)

- Objek penjelas bergerak melalui jalur yang bisa diikuti mata: bola menggelinding, bola jatuh dari mulut naga, api merayap pada spiral sumbu.
- Penghitung berubah angka (0 menjadi 1, 47 menjadi 48) sebagai cerita tanpa kata.
- Benda dibuka atau dipecahkan tepat pada kata kunci.

## Partikel dan lingkungan (diamati)

Debu, serpihan kayu, percikan, asap, ombak, bintang berkerlip, daun jatuh; bergerak lambat di latar untuk memberi kehidupan pada adegan statis.

## Anggaran gerak (usulan, selaras dengan data kamera)

| Lapisan | Pegangan |
|---|---|
| Kamera | selalu bergerak lambat (72% waktu, 0,03-0,08 lebar/dtk) |
| Karakter | satu gerak besar per beat; sisanya gestur kecil dan ekspresi |
| Objek kunci | satu objek bergerak jelas per adegan |
| Partikel | satu jenis di latar, kecil |
| Penutup | gerak terbesar (ledakan, gelombang, retak) hanya di akhir |

## Aturan

1. Jangan menumpuk lebih dari dua gerak besar dalam satu adegan.
2. Gerak mengikuti suara: aksi pada kata kerja kunci, jeda pada tanda baca.
3. Biarkan satu elemen diam sebagai jangkar mata.
4. Jaga desain tetap: karakter tidak berubah bentuk antar-adegan.

## Jika memakai generator video

Mulai dari gambar karakter yang sudah jadi (image-to-video), minta gerak kamera lambat dan gerak karakter kecil; hindari klip
lebih dari beberapa detik per adegan agar wajah dan garis tepi tidak melenceng. `storyboard_prompts.py` menyiapkan prompt gambar dan prompt gerak.
