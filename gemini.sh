#!/bin/bash
# ./gemini.sh        kerjakan tugas berikutnya    ./gemini.sh T3     tugas tertentu
# ./gemini.sh jelek  suruh perbaiki hasil terakhir ./gemini.sh batal  kembali ke sebelum Gemini bekerja
# ./gemini.sh lihat  buka game                     ./gemini.sh daftar lihat antrian
cd "$(dirname "$0")" || exit 1; PARTS="src tools tests/smoke.mjs tests/interact.mjs docs public index.html .agents"
simpan(){ d="backup/$(date +%Y%m%d-%H%M%S)$1"; mkdir -p "$d"; tar cf - $PARTS | tar xf - -C "$d"; echo "Cadangan: $d"; }
ATURAN="Baca AGENTS.md dan .agents/skills/character-creator-3d/SKILL.md sampai habis dulu."
CEK="Setelah selesai: jalankan node tests/smoke.mjs dan node tests/interact.mjs, buat sheet dengan python3 tests/sheet.py, BUKA gambarnya, bandingkan dengan docs/reference, beri nilai jujur 1-10 tiap poin checklist. Nilai di bawah 8 harus diperbaiki dulu. Lalu centang tugas dan tulis laporan di docs/TASKS.md. Jangan lanjut ke tugas lain."
case "$1" in
 daftar) grep -E '^- \[.\] \*\*T' docs/TASKS.md | cut -c1-90; exit;;
 lihat) (sleep 3; open http://localhost:5179) & exec npm run dev;;
 batal) last=$(ls -d backup/*-mulai 2>/dev/null | tail -1); [ -z "$last" ] && { echo "Belum ada cadangan."; exit 1; }
  read -r -p "Kembalikan ke $last? Kondisi sekarang dicadangkan dulu. (y/n) " a; [ "$a" = y ] || exit; simpan -sebelum-batal; tar cf - -C "$last" . | tar xf - ; echo "Sudah dikembalikan."; exit;;
 jelek) P="$ATURAN Buka tests/shots/_sheet.jpg. Sebutkan 3 masalah visual terbesar beserta file dan baris penyebabnya. Perbaiki satu per satu, ambil screenshot baru setelah tiap perbaikan. Jangan menulis ulang sistem. $CEK";;
 *) T=$(grep -E "^- \[ \] \*\*${1:-T}" docs/TASKS.md | head -1); [ -z "$T" ] && { echo "Tidak ada tugas yang cocok. Coba: ./gemini.sh daftar"; exit 1; }
  echo "Tugas: ${T:6:80}"; P="$ATURAN Kerjakan HANYA tugas ini: ${T:6} -- Mulai dengan rencana 5 baris dan daftar file yang disentuh. $CEK";;
esac
[ -n "$DRY" ] && { echo "$P"; exit; }
simpan -mulai; exec agy -i "$P"
