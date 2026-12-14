# Daftar periksa sebelum rilis

## Naskah
- [ ] Kalimat pertama = klaim, aturan, tindakan aneh, atau pertanyaan (6-21 kata). Tanpa salam.
- [ ] `script_timing.py --strict` lulus pada kecepatan suara Anda.
- [ ] Ada engsel penjelasan di sekitar 65-80% durasi dan satu analogi sehari-hari.
- [ ] Penutup tanpa moral, ringkasan, atau ajakan.
- [ ] Semua klaim fakta punya sumber; bagian fiktif ditandai di deskripsi.

## Visual
- [ ] Tokoh original, konsisten antar-adegan; tes siluet lulus (Characters.md).
- [ ] Tiap lokasi punya satu palet dan satu penanda (Sets.md, color.md).
- [ ] Semua teks di layar berbahasa Indonesia dan terbaca di layar ponsel (Props.md).
- [ ] Kamera hidup (tidak diam lebih dari 1-2 dtk); dorong masuk dominan (Camera.md).
- [ ] Efek hemat; ledakan atau klimaks hanya di akhir (Effects.md).

## Caption dan suara
- [ ] Caption putih, garis tepi hitam tebal, pusat di 70% tinggi, tinggi huruf sekitar 4% (captions.md).
- [ ] Caption hadir hampir sepanjang durasi; 1-3 kata.
- [ ] Suara bersih; musik dan efek tidak menutupi suara; `audio_check.py` -14 LUFS, puncak <= -1,5 dBTP.

## Teknis
- [ ] 1080x1920, 30 fps, H.264, AAC.
- [ ] `compare_to_corpus.py` tidak menandai "DI LUAR" kecuali disengaja (catat alasannya).
- [ ] Musik, font, dan aset lain berlisensi untuk dipakai.
- [ ] Tidak ada merek, logo, atau tokoh nyata yang tidak berizin.
