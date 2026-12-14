# Cahaya

Sumber: kecerahan, kontras, vignette dari analyze_video.py (terukur, 20 video) dan pembacaan lembar kontak (diamati).

## Terukur

| Ukuran | Median | p10-p90 | Rentang |
|---|---|---|---|
| Kecerahan rata-rata (0-1) | 0,44 | 0,30-0,51 | 0,24-0,60 |
| Kontras (std kecerahan) | 0,19 | 0,17-0,23 | 0,16-0,25 |
| Vignette (tengah / tepi) | 1,21 | 1,11-1,63 | 1,07-1,85 |
| Porsi frame gelap (<0,25) | 3,7% | 0-32% | 0-63% |

Tergelap: Astronauts (0,24), Idea Zone (0,26), Samurai (0,30). Tercerah: Random Numbers (0,60), Pink Prison (0,53), Job in Japan (0,51).
Vignette >1: **tengah selalu lebih terang dari tepi**, rata-rata 21%.

## Pola (diamati)

- **Satu sumber utama per adegan**, sering terlihat di gambar (bohlam gantung, lentera, api unggun, lampu meja, jendela, matahari).
- **Hangat melawan dingin:** cahaya utama hangat (oranye) dengan bayangan atau bayang sekitar dingin (biru, ungu); malam = biru gelap + satu titik hangat.
- **Cahaya tepi (rim light)** lembut di tokoh; menempelkan tokoh datar ke set.
- **Pendar (bloom)** pada benda penting (bom, bola emas, kartu); mata penonton diarahkan ke sana.
- **Cahaya sebagai alur:** warna dan arah cahaya berubah pada titik balik (kota malam menjadi padang siang; senja menjadi malam; ruang menjadi merah muda).
- **Adegan misteri lebih gelap** (Astronauts, Idea Zone); **adegan trik atau penjelasan lebih terang** (Random Numbers).

## Rencana cahaya per beat (usulan, mengikuti storystructure.md)

| Beat | Cahaya |
|---|---|
| Hook | satu sumber kuat, kontras tinggi, objek utama paling terang |
| Taruhan | siang merata atau senja; lokasi terbaca |
| Ejekan | hangat dan dekat; wajah terang, latar lebih gelap |
| Bukti (waktu berlalu) | cahaya berubah (siang ke senja, musim) |
| Engsel / penjelasan | terang dan bersih, diagram menyala; sedikit bayangan |
| Penutup | kontras tertinggi; puncak aksi paling terang |

## Jangan

- Jangan menerangi semua sisi sama rata (hilang kedalaman).
- Jangan memakai lebih dari satu sumber hangat kuat bersaing dalam satu bingkai.
- Jangan membiarkan caption jatuh di area terang putih: kontras putih-lawan-garis-hitam perlu latar yang tidak putih penuh (periksa `palette.py check`).

## Prompt (generator gambar)

`data/style_tokens.json` -> `light`: "one dominant key light source..., warm light against cool shadows, soft rim light on the character".

## Periksa

`compare_to_corpus.py` (kecerahan, kontras, vignette, porsi gelap).
