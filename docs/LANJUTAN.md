# LANJUTAN (28 Des 2026): kamera, ekspor, ras, outfit tambahan, suara
Jangan dihapus: `backup/20261227-030901-sebelum-claude`. Sumber di `/Users/apple/Documents/character` hanya dibaca.

## Peta fitur baru
- **Kamera** (`src/stage.js`): putar bebas atas/bawah, cubit/scroll zoom .16-14 m ke arah kursor, geser dua jari atau klik kanan, klik dua kali = dekati titik itu. Tombol di `#cam` dibuat di `src/ui/panel.js`.
- **Simpan** (`src/export.js`): GLB T-pose / pose sekarang (bentuk tubuh dan warna dipanggang). `.blend` lewat `POST /__blend` di `vite.config.js` + `tools/blender/glb_ke_blend.py`, hanya jalan saat `npm run dev` di Mac ini.
- **Ras** (`src/core/races.js`): 10 ras. `look` = nilai kontrol, `morph` = di luar jangkauan slider, `bone` = proporsi. Efek hantu = `uGaib`, mata menyala = `uGl` di `materials.js`.
- **Outfit**: `tools/ekstrak_outfit.sh` (baca sumber) -> `tools/fit_outfits.py` (sendi di `J`/`P2`, daftar item di `GAR`, benda kaku di `RIGID`) -> `tools/rapat_outfit.py` (rapatkan ke badan) -> `assemble.py` -> `pack_textures.py`.
- **Lapisan baju** (`character.js`: `heights`, `layers`, `RANK`): baju dalam dirapatkan ke bawah baju luar, bagian tertutup dipotong. Kalau ada baju saling menembus, periksa urutan `RANK`/`LONGGAR` dulu.
- **Suara** (`src/voice/lines.js`, `tools/build_voice.mjs`): 9 karakter x 3 kalimat x 2 bahasa. Jepang = VOICEVOX (aplikasinya harus terbuka), Indonesia = Gemini TTS. Kunci dibaca dari Voice Lab, jangan disalin ke sini. Kredit VOICEVOX wajib tetap tampil di tab Suara.

- **Outfit dari `character/3d/outfit`** (28 Des): `Blender ... -P tools/blender/outfit_baru.py -- <id>` (arsip dibuka dulu ke `work/baru/`), sendi manekin di `P3` pada `fit_outfits.py`. Masuk: raglan, kemeja, lengan panjang, bra sport, skinny, overall, celana pendek, rok kerut, rok panjang, legging, stoking motif emas, boots neon, boots pendek, dress balon, dress kancing, set sepeda.
- **Kelancaran**: bayangan digambar tiap 3 gambar (`stage.js`), pasangan baju yang tidak bertumpuk dilewati. Buka `?fps` untuk melihat FPS asli.

## Tes
`node tests/smoke.mjs [ras|rasmuka|perut|kombinasi|setbaru|...]`, `node tests/ekspor.mjs human,goblin` (kamera + ekspor), lalu buka hasilnya: `Blender -b ... -P tools/blender/cek_glb.py -- file.glb gambar.jpg`.
Browser tes menggambar lewat CPU (beberapa detik per gambar). Itu bukan FPS asli. Jangan mengedit `src/` saat tes berjalan: halaman akan dimuat ulang dan tes gagal.

## Aset yang sengaja tidak dipakai
- Rusak saat dipasang: flat CWO, stoking Rosemary, kemeja Rosemary, bolero + celana Sketch, sweater + tank Asian Female, gaun Ghost Girl, jeans + sepatu Nami.
- Baju menyatu dengan badan: Mai, Chill Girl, Gothic, Fenwillow, Woman, Bunny Dark.
- Girl-02, Shirley, Seolhwa (ekstrak game): hanya rambutnya dipakai, lisensi diurus user. Proporsi anak: plana, lowpoly, chibi. Tidak terbaca: mielsie, leoverse.

- Dari `3d/outfit`: format Marvelous/Style3D/ZBrush (`.zprj .zpac .ZTL`) tidak bisa dibuka (`.sproj` sudah bisa), perlu diekspor ke OBJ/FBX. Rusak saat dipasang: hoodie, bodysuit, seragam, jaket crop, bandeau, set elegan. Tidak dipakai: Princess (proporsi anak), bunga Pomiya (lisensi melarang dibagikan, repo publik), Heel Base (satu sisi, tanpa tekstur).

## Belum beres
1. Semua ras memakai tubuh dasar perempuan yang sama; ogre/dwarf belum punya tubuh sendiri.
2. Suara baru belum didengar manusia, baru dicek panjang dan keutuhannya.
3. Hem sweater panjang bergerigi (dari aset), hotpants jeans ada celah kecil di selangkangan.
4. Ujung rambut Sigma bergerigi; hidung/mulut antar wajah agak mirip; FPS layar asli belum diukur (T10).
5. File lama tidak terpakai, tanya user sebelum menghapus: `item_{rainy_top,rainy_pants,fallout_coat,fallout_jeans,seori_robe,tachy_skirt,tachy_top}.glb`, 18 mp3 lama di `public/assets/voice`, `tools/wrap_outfits.py`, `tools/blender/extract_outfit.py`.
