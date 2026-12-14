# Naskah dan gaya narasi

Sumber: 20 transkrip Inggris (terukur) dan pembacaan ringkasan (diamati). Narator tunggal, orang ketiga, kala kini,
suara datar-jenaka.

## Aturan inti

1. Kalimat pertama sebaiknya 6-21 kata (median 14), dan sudah memuat tokoh atau benda serta sesuatu yang aneh.
2. Kalimat rata-rata 12,5 kata; kalimat penutup boleh lebih panjang (median 18,5) karena menggabungkan penjelasan dan puncak.
3. Konkret: angka spesifik ("satu pint", "12 meter", "lima dolar", "20 peluru"), benda yang bisa digambar, bukan istilah abstrak.
4. Satu gagasan per kalimat; satu perubahan visual per klausa.
5. Dialog pendek dalam kutipan, paling banyak satu-dua baris ("Roboh nanti!"); suara narator yang memeragakan.
6. Pertanyaan retoris di sekitar 21% durasi (15 dari 20 video) lalu dijawab sebelum 90%.

## Penghubung (diamati dan terhitung)

| Inggris | Fungsi | Indonesia |
|---|---|---|
| And (81 kali di 20 video) | menyambung aksi | Dan / Lalu |
| So (42) | akibat atau pemantik | Jadi / Maka |
| But (41, di 18 video) | pembalikan | Tapi / Namun |
| Then (14) | urutan waktu | Lalu / Kemudian |
| You see, | engsel ke penjelasan | Jadi begini, / Begini, |
| Now, | pindah topik | Nah, |
| Not to be outdone | balasan pihak lain | Tak mau kalah, |
| Except | pengecualian | Kecuali |

Sekitar 30% kalimat diawali penghubung; itu yang membuat tempo terasa seperti bercerita lisan.

## Pola kalimat yang berulang (diamati)

- **Aturan + syarat:** "Dia membangun rumah tanpa menanam satu pun tiangnya."
- **Ejekan menaikkan taruhan:** "Mereka tertawa. Lalu mereka tertawa lebih keras."
- **Waktu berlalu:** "Berbulan-bulan berlalu." (satu kalimat, satu gambar musim).
- **Perbandingan skala:** "Lebih kecil dari ... lebih besar dari ..."
- **Penjelasan lewat benda rumah tangga:** sup, lift, alarm asap, benang pada gulungan.
- **Kalimat pamungkas pendek setelah panjang:** "Nah?" setelah klaim panjang.

## Adaptasi ke bahasa Indonesia

- Tulis lisan, bukan terjemahan kata per kata; baca keras sebelum dikunci.
- Indonesia biasanya lebih panjang daripada Inggris. Anggaran awal konservatif **2,6 kata per detik**; ini **usulan**,
  ukur dengan rekaman suara Anda memakai `script_timing.py --calibrate DETIK KATA`.
- Sesuaikan sapaan ("kamu"/"Anda"), mata uang, satuan, dan contoh sehari-hari lokal.
- Onomatope diganti padanan lokal ("tak-tuk" untuk "clickety clack").
- Hindari menerjemahkan lelucon yang bertumpu pada pelesetan bahasa Inggris; ganti dengan lelucon situasi.
- Nama tokoh: pakai nama yang mudah diucapkan satu-dua suku kata; hindari nama orang atau merek nyata.

## Fakta

Semua klaim sejarah, hukum, dan ilmiah di video rujukan disajikan tanpa sumber. Untuk video Anda: cantumkan sumber di
deskripsi, tandai bagian fiktif, dan jangan mengarang angka seolah-olah data.

## Periksa

`script_timing.py naskah.md --strict` dan `narration_stats.py` (bandingkan dengan tabel di storystructure.md).
