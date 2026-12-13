#!/usr/bin/env bash
# Jalankan skrip resmi (-vd 10) untuk 16 video di daftar16.txt; lewati yang selesai; berhenti sebelum batas 300 dtk.
S=~/video-to-code-skill-storage; T0=$(date +%s)
while read -r n; do
  [ -f "$S/analysis/$n/analysis.json" ] && continue
  [ $(( $(date +%s) - T0 )) -gt 200 ] && { echo "BATAS WAKTU, lanjutkan"; break; }
  PYTHONPATH=$S/.shim ~/.venv-video/bin/python /home/claude/video-to-code-skill/scripts/video-to-code-skill-processor.py "$S/Ricks_Clips_-_$n.webm" -o "$S/analysis/$n" -vd 10 < /dev/null > "$S/analysis/$n.log" 2>&1 \
    && echo "OK  $n: $(grep -E 'Keyframes extracted|Total:' "$S/analysis/$n.log" | tr -s ' ' | tr '\n' ' ')" || echo "GAGAL $n"
done < $S/.shim/daftar16.txt
