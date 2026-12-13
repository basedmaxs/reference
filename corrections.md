# Koreksi transkrip (diverifikasi dengan teks layar)

Sumber bukti: OCR pada bagian caption di seluruh keyframe (`analysis/ocr_captions.json` per video). `analysis/transcript.json` dan `analysis.json` tetap berisi keluaran mentah; koreksi diterapkan di `narration.md`.

| Video | Waktu | ASR | Layar | Tindakan |
|---|---|---|---|---|
| Why Samurai Feared The Flying Thunder | 00:25 | "Oy creeps over" | "One guy creeps over," | Dikoreksi menjadi "One guy creeps over". |
| He Could Spot Winning Tickets Just by Looking | 00:40 | "those loaners" | "loners" | Dikoreksi menjadi "loners". |
| How Mine Salting Worked | 00:45 | "those two bullet with the money" | "bottles," | Belum pasti. Ditandai tidak jelas di `narration.md`; kemungkinan "bolt" (tafsiran). |
| Why the Second Draw Always Wins | 00:03-00:08 | (tidak ada kata) | "Imagine / standing / the street / at noon / a guy / everyone / Slow" | Celah ditandai di `narration.md`; kalimat lengkap tidak bisa dipulihkan. |

## Yang dicek dan ternyata benar

- "Barbie's gonna love it" (Pink Prison, 00:12) tertulis di layar.
- Pada "Body's twitch" (Grave Bell, 00:24) layar hanya menampilkan "twitch". Kata pertama tidak bisa diverifikasi, dibiarkan apa adanya.

## Batasan

Caption di layar tidak menampilkan semua kata yang diucapkan, dan OCR memiliki derau, jadi pemeriksaan ini hanya menangkap kesalahan yang tampak di layar. Audio tidak didengarkan.
