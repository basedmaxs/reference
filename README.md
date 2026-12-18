# Referensi 20 video penjelasan (Ricks Clips): data untuk skill lain

Repositori ini **hanya** berisi hasil analisis dari 20 video rujukan (vertikal 1080x1920, 30 fps, 34-67 detik): ringkasan per video, transkrip narasi,
keyframe berukuran asli, teks layar hasil OCR, dan metrik terukur. Tidak ada skill, proyek, atau video buatan di sini. File video asli tidak disertakan.

## Untuk skill lain: cara memakai

1. Baca `index.json`: satu entri per video dengan jalur berkas, spesifikasi video, ringkasan metrik, dan label struktur (label ini interpretasi saya).
2. Butuh angka gaya (kecepatan potongan, gerak kamera, warna, caption)? Baca `metrics/corpus_stats.json` (median, p10, p90, rentang) atau
   `metrics/per_video.json`; hitungan lengkap per video ada di `metrics/analyze/<nama>.json`.
3. Butuh isi cerita dan pola naskah? Baca `archive/<folder>/summary.md` (bahasa Indonesia) dan `narration.md` (transkrip Inggris dengan waktu).
4. Butuh bukti visual? `archive/<folder>/analysis/keyframes/` (PNG ukuran asli) dan `contact_sheet.jpg` (35 frame contoh).
5. Butuh palet? `metrics/palettes.json` (palet dominan per video; nama suasana adalah label saya).

```python
import json
idx = json.load(open("index.json"))
for e in idx["entries"]:
    if e["structure_label"] == "aturan-aneh" and e["metrics"]["camera"]["moving_share"] > 0.7:
        print(e["title"], e["files"]["summary"])
```

## Struktur

| Jalur | Isi |
|---|---|
| `index.json` | indeks mesin (skema versi 1) |
| `archive/<waktu> <nama>/` | `summary.md`, `narration.md`, dan `analysis/` (keyframes, `analysis.json`, `transcript.json`, `ocr_captions.json`, `contact_sheet.jpg`, `process.log`) |
| `metrics/` | `corpus_stats.json`, `per_video.json`, `palettes.json`, `corpus_report.md`, `narration_stats.json`, `analyze/`, `captions/`, `captions_video/` |
| `corrections.md` | koreksi transkrip beserta bukti teks layar |
| `tools/` | skrip untuk mereproduksi isi repositori (lihat `tools/README.md`) |

## Label keandalan (penting bagi pemakai otomatis)

- **terukur**: angka dari alat (metrics/). Metode dan ambangnya ada di docstring skrip di `tools/analisis/`.
- **diamati**: pembacaan manusia/model atas lembar kontak dan transkrip (`summary.md`, pola di bagian bawah). Bukan angka.
- **label saya**: `structure_label`, nama suasana pada palet, dan pengelompokan pola adalah interpretasi saya.

## Batasan

- 20 video dari satu kreator dan satu gaya; bukan norma semua video penjelasan.
- Transkrip dihasilkan ASR (Parakeet, Inggris). Dibandingkan dengan teks layar, ditemukan 4 koreksi atau penandaan (`corrections.md`); itu bukan jaminan bebas salah.
- Waktu kata dari transkripsi adalah perkiraan, jadi jeda dan porsi ucapan tidak diukur.
- Deskripsi visual di `summary.md` berasal dari 35 frame contoh per video, bukan seluruh keyframe. Hanya teks layar yang dibaca dari semua frame.
- Audio (musik dan efek bunyi) tidak dianalisis; kenyaringan hanya diukur sekilas (sekitar -14 LUFS pada semua video).
- Gerak kamera diukur dengan aliran optik pada frame 108 px, pita caption dikecualikan; ini cenderung meremehkan gerak (batas bawah). Gerak objek besar bisa terbaca sebagai gerak kamera.
- Klaim sejarah, hukum, dan ilmiah di video tidak bersumber dan tidak diverifikasi; ringkasan menandainya.
- Keyframe adalah gambar dari video milik pemilik repositori. Jika repositori ini publik, keyframe terlihat siapa saja.

## Ringkasan koleksi

- **20 video**, total 1157 detik (19.3 menit). Semuanya 1080x1920, 30 fps, VP9 (WebM).
- **2145 keyframe**, 3.5 GB (PNG ukuran asli), rata-rata 1.9 keyframe per detik.
- **4242 kata** narasi, rata-rata 3.7 kata per detik. Rentang durasi 34 sampai 67 detik.

| # | Video | Durasi | Keyframe | Kata | Kata/dtk | Tipe cerita |
|---|---|---|---|---|---|---|
| 1 | [Your Brain's Secret Idea Zone](archive/2026-12-13_09-26-32%20Ricks_Clips_-_Your_Brain_s_Secret_Idea_Zone/summary.md) | 39 s | 72 | 145 | 3.7 | klaim + demo + penjelasan ilmiah |
| 2 | [Why the Second Draw Always Wins](archive/2026-12-13_09-26-32%20Ricks_Clips_-_Why_the_Second_Draw_Always_Wins/summary.md) | 56 s | 99 | 202 | 3.6 | aturan aneh + bukti + analogi |
| 3 | [Why Samurai Feared The Flying Thunder](archive/2026-12-13_09-26-32%20Ricks_Clips_-_Why_Samurai_Feared_The_Flying_Thunder/summary.md) | 59 s | 108 | 211 | 3.6 | kegagalan yang disengaja |
| 4 | [Why Sailors Carried Storm Oil](archive/2026-12-13_09-26-32%20Ricks_Clips_-_Why_Sailors_Carried_Storm_Oil/summary.md) | 65 s | 121 | 246 | 3.8 | perintah yang tak masuk akal |
| 5 | [Why Humans Can't Pick Random Numbers](archive/2026-12-13_09-26-33%20Ricks_Clips_-_Why_Humans_Can_t_Pick_Random_Numbers/summary.md) | 47 s | 88 | 165 | 3.5 | kasus nyata + dua alat bantu |
| 6 | [Why Astronauts Can't Flush in Space](archive/2026-12-13_09-26-33%20Ricks_Clips_-_Why_Astronauts_Can_t_Flush_in_Space/summary.md) | 61 s | 113 | 204 | 3.3 | aturan yang dilanggar |
| 7 | [What the Grave Bell Really Meant](archive/2026-12-13_09-26-33%20Ricks_Clips_-_What_the_Grave_Bell_Really_Meant/summary.md) | 60 s | 109 | 220 | 3.7 | pembalikan ganda |
| 8 | [The Window That Breaks Japan's Gambling Law](archive/2026-12-13_09-26-33%20Ricks_Clips_-_The_Window_That_Breaks_Japan_s_Gambling_Law/summary.md) | 45 s | 84 | 161 | 3.6 | celah hukum sebagai rute |
| 9 | [The Town Built Around a Button](archive/2026-12-13_09-26-33%20Ricks_Clips_-_The_Town_Built_Around_a_Button/summary.md) | 66 s | 121 | 245 | 3.7 | misteri tertutup (tanpa penjelasan) |
| 10 | [The Strangest Tree of World War I](archive/2026-12-13_09-26-34%20Ricks_Clips_-_The_Strangest_Tree_of_World_War_I/summary.md) | 67 s | 125 | 243 | 3.6 | misteri + pengungkapan |
| 11 | [The Spike Effect](archive/2026-12-13_09-26-34%20Ricks_Clips_-_The_Spike_Effect/summary.md) | 60 s | 113 | 224 | 3.7 | eksperimen pikiran |
| 12 | [The Prisoner Who Tunneled Into a Bank](archive/2026-12-13_09-26-34%20Ricks_Clips_-_The_Prisoner_Who_Tunneled_Into_a_Bank/summary.md) | 55 s | 103 | 216 | 3.9 | teka-teki logika |
| 13 | [The Pink Prison Cell Experiment](archive/2026-12-13_09-26-35%20Ricks_Clips_-_The_Pink_Prison_Cell_Experiment/summary.md) | 65 s | 123 | 237 | 3.6 | eksperimen aneh + pembalikan |
| 14 | [The Job Nobody Wants in Japan](archive/2026-12-13_09-26-35%20Ricks_Clips_-_The_Job_Nobody_Wants_in_Japan/summary.md) | 60 s | 114 | 224 | 3.7 | sudut pandang orang kedua |
| 15 | [The Ancient Jar That Warned an Empire](archive/2026-12-13_09-26-35%20Ricks_Clips_-_The_Ancient_Jar_That_Warned_an_Empire/summary.md) | 65 s | 120 | 235 | 3.6 | peringatan yang diabaikan |
| 16 | [How Painkillers Actually Work](archive/2026-12-13_09-26-35%20Ricks_Clips_-_How_Painkillers_Actually_Work/summary.md) | 34 s | 65 | 137 | 4.0 | pertanyaan + perumpamaan |
| 17 | [He Could Spot Winning Tickets Just by Looking](archive/2026-12-13_09-53-15%20Ricks_Clips_-_He_Could_Spot_Winning_Tickets_Just_by_Looking/summary.md) | 63 s | 118 | 231 | 3.6 | penemuan + belokan etis |
| 18 | [How Mine Salting Worked](archive/2026-12-13_09-53-15%20Ricks_Clips_-_How_Mine_Salting_Worked/summary.md) | 61 s | 113 | 231 | 3.8 | penipu ditipu balik |
| 19 | [Levels of Pirate Cannonballs](archive/2026-12-13_09-53-15%20Ricks_Clips_-_Levels_of_Pirate_Cannonballs/summary.md) | 64 s | 116 | 221 | 3.5 | eskalasi bertingkat tanpa tokoh |
| 20 | [How a Mirror Rigged a Horse Race](archive/2026-12-13_09-53-15%20Ricks_Clips_-_How_a_Mirror_Rigged_a_Horse_Race/summary.md) | 64 s | 120 | 244 | 3.8 | penantian panjang lalu satu pukulan |

## Pola yang berulang di seluruh koleksi

- **Pembuka:** semua video dibuka dengan klaim, tindakan aneh, atau pertanyaan di kalimat pertama. Tidak ada salam, judul, atau perkenalan.
- **Engsel cerita:** frasa "You see" muncul di 15 dari 20 video. Di 10 video ia menjadi engsel ke penjelasan (sekitar 65-90% durasi, median 71%), dan di 8 video ia juga muncul di awal (5-15% durasi) sebagai pembuka cerita. 5 video tidak memakainya.
- **Penutup:** tidak ada ajakan menonton, ringkasan, atau logo di akhir. Video berhenti di puncak aksi atau di kalimat penjelasan terakhir.
- **Teks layar:** 1 sampai 3 kata mengikuti suara, putih tebal bergaris hitam, di tengah-bawah.
- **Visual:** karakter datar berkepala bulat di dalam set 3D. Karakter dibedakan lewat warna dan topi. Gerak kamera hampir tidak pernah berhenti.
- **Penjelasan lewat gambar:** gambar penampang (sumbu bom, pohon palsu, guci, lonceng makam, tubuh) dipakai di setidaknya 6 video sebagai pengungkapan.
- **Penanda waktu atau hasil:** penghitung dan stopwatch (Spike Effect, Pink Prison, Town Button) menceritakan perubahan tanpa kata.
- **Palet sebagai alur:** perubahan warna menandai pergantian fase (dingin ke hangat, malam ke pagi).
- **Otoritas yang mengejek:** kapten, kaisar, penjaga, atau warga menertawakan tokoh utama (misalnya di Samurai, Sailors, Ancient Jar, Spike Effect, Pink Prison), lalu ia terbukti benar.
- **Tempo:** sekitar 3,7 kata per detik. Klip terpadat 3,9 (Prisoner), terpendek dan tercepat 4,0 (Painkillers, 34 detik).

## Catatan proses dan batasan

- **Skrip:** skrip resmi `video-to-code-skill-processor.py` (repositori PiotrLason/video-to-code-skill, commit e5b4541) dijalankan tanpa diubah. Folder skill di sini hanya berisi `SKILL.md`, jadi skrip diambil dari repositori.
- **Transkripsi:** Whisper tidak bisa dipakai karena server modelnya diblokir di lingkungan ini. Sebagai gantinya modul `tools/whisper.py` meniru antarmuka Whisper dengan Parakeet TDT 0.6B v2 (hanya Inggris). Hasilnya diverifikasi terhadap teks layar (lihat di bawah).
- **Pembacaan visual:** deskripsi visual di `summary.md` berasal dari 35 keyframe contoh per video (`contact_sheet.jpg`) dan metadata, bukan dari tiap keyframe satu per satu. Hanya teks di layar yang dibaca dari semua frame (OCR). Audio (musik, efek) tidak dianalisis.
- **Klaim:** ringkasan menandai klaim sejarah, hukum, atau ilmiah yang perlu dicek. Tafsiran visual diberi keterangan sebagai tafsiran.
- **Dua gelombang:** 16 video pertama diproses lebih dulu, lalu 4 video tambahan (He Could Spot Winning Tickets, How Mine Salting Worked, Levels of Pirate Cannonballs, How a Mirror Rigged a Horse Race) dengan alur yang sama. Klip 'Why Perfect Railroads Don't Work' dianalisis terpisah dengan alat lain dan tidak ada di folder ini.
- **Verifikasi transkrip:** teks yang tampil di layar dari seluruh 2145 keyframe dibaca dengan OCR (`analysis/ocr_captions.json`) dan dibandingkan dengan transkrip. Teks layar hanya menampilkan sebagian kata, jadi pembandingnya terbatas. Hasilnya 4 koreksi atau penandaan, dicatat di `corrections.md`: "Oy" menjadi "One guy" (Samurai), "loaners" menjadi "loners" (kartu gosok), satu kata tidak jelas (Mine Salting), dan ±5 detik yang terlewat ASR (Second Draw). Selain itu tidak ditemukan kesalahan lain yang bisa dibuktikan, tetapi itu bukan jaminan transkrip bebas salah.
