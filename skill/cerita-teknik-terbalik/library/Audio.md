# Audio

Catatan jujur: **musik dan efek bunyi tidak dianalisis** (pemisahan stem dilewati); yang terukur hanya kenyaringan akhir.
Bagian lain adalah **usulan** dari praktik umum dan harus diuji dengan telinga.

## Terukur (20 video, ebur128)

| Ukuran | Median | Rentang |
|---|---|---|
| Kenyaringan terpadu | -14,0 LUFS | -15,6 sampai -14,0 |
| Rentang kenyaringan (LRA) | 2,2 LU | - |

Semua video hampir sama keras, dengan dinamika sempit. Catatan: nilai ini dari berkas yang telah melalui pemrosesan platform, jadi
tidak membuktikan bagaimana kreator mengekspor.

## Tidak terukur dengan andal

Waktu kata dari transkripsi hanyalah perkiraan, sehingga **jeda antarkalimat dan porsi ucapan tidak diukur**. Jangan mengutip angka jeda dari library ini.

## Suara narator

- Satu narator, nada datar-jenaka, kecepatan stabil; jeda singkat sebelum pembalikan (diamati dari narasi, bukan angka).
- Rekam bersih (tanpa gema), jarak mikrofon dekat, tanpa musik di bawah saat merekam.
- Suara sintetis: uji beberapa mesin dengan naskah yang sama dan dengarkan; belum ada tolok ukur independen bahasa Indonesia yang bisa saya rujuk.
  Periksa lisensi komersial.
- Kalibrasi kecepatan: rekam 30 detik, hitung kata, `script_timing.py --calibrate DETIK KATA`.

## Campuran (usulan)

| Lapisan | Pegangan awal |
|---|---|
| Suara | paling depan; puncak sekitar -3 dBFS sebelum normalisasi akhir |
| Musik | instrumental berlisensi, 18-24 dB di bawah suara, naik pelan menuju puncak |
| Efek bunyi | pada aksi kunci (ketukan, derit, benturan, gemuruh), 6-12 dB di bawah suara |
| Diam | satu jeda singkat sebelum pembalikan untuk menahan napas |
| Akhir | berhenti pada puncak; jangan memudar lama |

## Normalisasi

```bash
python3 scripts/audio_check.py hasil.mp4                    # ukur dan bandingkan
python3 scripts/audio_check.py hasil.mp4 --normalize akhir.mp4   # -14 LUFS, puncak <= -1,5 dBTP
```

## Jangan

- Jangan memakai musik atau efek bunyi berhak cipta tanpa lisensi.
- Jangan membuat musik lebih keras daripada suara (LRA lebar menandakan masalah ini).
- Jangan menyalin audio rujukan.
