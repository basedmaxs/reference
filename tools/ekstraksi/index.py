import json, os, glob
S=os.path.expanduser('~/video-to-code-skill-storage')
stats=json.load(open(f'{S}/.shim/stats.json'))+json.load(open(f'{S}/.shim/stats4.json')); arch={os.path.basename(d)[20+len('Ricks_Clips_-_')-20:]:os.path.basename(d) for d in glob.glob(f'{S}/archive/*')}
arch={os.path.basename(d).split(' ',1)[1].replace('Ricks_Clips_-_',''):os.path.basename(d) for d in glob.glob(f'{S}/archive/*')}
tipe={"Your_Brain_s_Secret_Idea_Zone":"klaim + demo + penjelasan ilmiah","Why_the_Second_Draw_Always_Wins":"aturan aneh + bukti + analogi","Why_Samurai_Feared_The_Flying_Thunder":"kegagalan yang disengaja","Why_Sailors_Carried_Storm_Oil":"perintah yang tak masuk akal","Why_Humans_Can_t_Pick_Random_Numbers":"kasus nyata + dua alat bantu","Why_Astronauts_Can_t_Flush_in_Space":"aturan yang dilanggar","What_the_Grave_Bell_Really_Meant":"pembalikan ganda","The_Window_That_Breaks_Japan_s_Gambling_Law":"celah hukum sebagai rute","The_Town_Built_Around_a_Button":"misteri tertutup (tanpa penjelasan)","The_Strangest_Tree_of_World_War_I":"misteri + pengungkapan","The_Spike_Effect":"eksperimen pikiran","The_Prisoner_Who_Tunneled_Into_a_Bank":"teka-teki logika","The_Pink_Prison_Cell_Experiment":"eksperimen aneh + pembalikan","The_Job_Nobody_Wants_in_Japan":"sudut pandang orang kedua","The_Ancient_Jar_That_Warned_an_Empire":"peringatan yang diabaikan","How_Painkillers_Actually_Work":"pertanyaan + perumpamaan","He_Could_Spot_Winning_Tickets_Just_by_Looking":"penemuan + belokan etis","How_Mine_Salting_Worked":"penipu ditipu balik","Levels_of_Pirate_Cannonballs":"eskalasi bertingkat tanpa tokoh","How_a_Mirror_Rigged_a_Horse_Race":"penantian panjang lalu satu pukulan"}
import re
you=sum(1 for d in glob.glob(f'{S}/archive/*') if re.search(r'\bYou see\b',open(d+'/narration.md').read()))
dur=sum(r[4] for r in stats); kf=sum(r[5] for r in stats); words=sum(r[8] for r in stats); mb=sum(r[6] for r in stats)
rows="\n".join(f"| {i} | [{r[0].replace('_',' ').replace(' s ',"'s ").replace('Can t',"Can't").replace('Japan s',"Japan's")}](archive/{arch[r[0]].replace(' ','%20')}/summary.md) | {r[4]:.0f} s | {r[5]} | {r[8]} | {r[8]/r[4]:.1f} | {tipe[r[0]]} |" for i,r in enumerate(stats,1))
md=f"""# Referensi video-to-code: 20 klip (Ricks Clips)

Dibuat dengan skill `run-video-to-code-skill` v1.3 (`-vd 10`, `-sd 10`), pada ukuran dan fps asli.

## Isi folder

- `archive/<waktu> <nama video>/`: satu folder per video.
  - `summary.md`: ringkasan lengkap (bahasa Indonesia): ringkasan, Key Moments, pertanyaan dan isu, waktu analisis, Detailed Walkthrough.
  - `narration.md`: transkrip narasi bahasa Inggris dengan rentang waktu.
  - `analysis/`: `keyframes/` (PNG 1080x1920), `analysis.json`, `analysis.md`, `transcript.json`, `ocr_captions.json` (teks layar hasil OCR), `contact_sheet.jpg` (35 frame contoh), `process.log`.
- `corrections.md`: koreksi transkrip beserta buktinya.
- `skill/cerita-teknik-terbalik/`: skill dan library gaya (22 berkas `.md`, 17 alat `.py`, data) yang diturunkan dari koleksi ini. Mulai dari `SKILL.md` dan `library/README.md`.
- `tools/`: skrip yang dipakai (pengganti `whisper`, pemroses batch, pembuat ringkasan teknis, OCR dan verifikasi transkrip).

File video asli tidak disertakan di folder ini (Anda sudah memilikinya). Nama berkasnya tercantum di tiap `summary.md`.

## Ringkasan koleksi

- **20 video**, total {dur:.0f} detik ({dur/60:.1f} menit). Semuanya 1080x1920, 30 fps, VP9 (WebM).
- **{kf} keyframe**, {mb/1000:.1f} GB (PNG ukuran asli), rata-rata {kf/dur:.1f} keyframe per detik.
- **{words} kata** narasi, rata-rata {words/dur:.1f} kata per detik. Rentang durasi 34 sampai 67 detik.

| # | Video | Durasi | Keyframe | Kata | Kata/dtk | Tipe cerita |
|---|---|---|---|---|---|---|
{rows}

## Pola yang berulang di seluruh koleksi

- **Pembuka:** semua video dibuka dengan klaim, tindakan aneh, atau pertanyaan di kalimat pertama. Tidak ada salam, judul, atau perkenalan.
- **Engsel cerita:** frasa "You see" muncul di {you} dari {len(stats)} video. Di 10 video ia menjadi engsel ke penjelasan (sekitar 65-90% durasi, median 71%), dan di 8 video ia juga muncul di awal (5-15% durasi) sebagai pembuka cerita. 5 video tidak memakainya.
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
- **Verifikasi transkrip:** teks yang tampil di layar dari seluruh {kf} keyframe dibaca dengan OCR (`analysis/ocr_captions.json`) dan dibandingkan dengan transkrip. Teks layar hanya menampilkan sebagian kata, jadi pembandingnya terbatas. Hasilnya 4 koreksi atau penandaan, dicatat di `corrections.md`: "Oy" menjadi "One guy" (Samurai), "loaners" menjadi "loners" (kartu gosok), satu kata tidak jelas (Mine Salting), dan ±5 detik yang terlewat ASR (Second Draw). Selain itu tidak ditemukan kesalahan lain yang bisa dibuktikan, tetapi itu bukan jaminan transkrip bebas salah.
"""
open(f'{S}/INDEX.md','w').write(md); print(len(md))
