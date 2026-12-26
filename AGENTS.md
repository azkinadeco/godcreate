# GOD Create: aturan kerja untuk Gemini / Antigravity CLI
Game character creator 3D anime semi-realistis di browser (Three.js + Vite, tanpa framework). Pemakaian pribadi. Bahasa UI: Indonesia.
**Baca dulu:** `.agents/skills/character-creator-3d/SKILL.md`, lalu ambil SATU tugas teratas yang belum selesai di `docs/TASKS.md`.

## Aturan keras
1. **Jangan membuat karakter, rambut, atau baju dari primitive/kode** (sphere, box, lathe, tube). Itu penyebab hasil jelek. Semua bentuk berasal dari mesh asli lewat pipeline di `tools/`.
2. Jangan menulis ulang `src/core/morph.js`, `src/core/character.js`, `src/core/materials.js`, atau `tools/build_morphs.py` dari nol. Ubah bagian terkecil yang perlu.
3. Kontrol baru = satu baris di `src/core/schema.js`. Jangan menaruh angka slider di file UI.
4. `/Users/apple/Documents/character` **hanya dibaca**. Jangan mengubah, memindah, atau menghapus isinya.
5. Setiap perubahan visual WAJIB: jalankan tes, buat sheet, lalu **buka gambarnya dan nilai dengan checklist di skill**. "Tes LULUS" bukan berarti bagus.
6. Jangan bilang selesai kalau belum melihat screenshot. Kalau gagal, tulis apa adanya di `docs/TASKS.md`.
7. Karakter selalu dewasa dan selalu memakai minimal pakaian dalam dasar (`under_*`). Konten seksual di luar cakupan.
8. Mac ini 8GB RAM + Intel Iris 6100. Paling banyak 2 proses berat bersamaan. Batas adegan: 120 ribu segitiga, tekstur 1024 (kepala 2048), DPR 1.5.
9. Blender: selalu `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec -P ...` (versi 3.6). Jangan pakai symlink `~/.local/bin/blender`.

## Perintah
- `npm run dev` : buka http://localhost:5179
- `node tests/smoke.mjs [base|wajah|tubuh|item|ui]` lalu `python3 tests/sheet.py [awalan]` : lihat `tests/shots/_sheet.jpg`
- `node tests/interact.mjs` : uji slider, urungkan, outfit, simpan, tampilan HP
- `bash tools/build_all.sh` : bangun ulang semua aset dari sumber
