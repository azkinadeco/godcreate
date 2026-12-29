# Antrian tugas (kerjakan berurutan, satu per sesi)
Format laporan: tulis di bawah tugas: apa yang diubah, hasil tes, nilai checklist, yang belum beres.

## Sudah jadi
- [x] Base Grace+Wild, 29 morph wajah + gaya realistis/anime, 24 morph tubuh, tinggi/kaki/lengan/kepala
- [x] Shader kulit, mata, rambut, makeup terpisah, kedip, napas, tatapan ikut kursor
- [x] Tab Model awal: 10 wajah dari aset lain (bisa dicampur 2), 9 tubuh awal, 9 rambut, mode Pakaian / Pakaian dalam (2 model)
- [x] UI, undo, acak, simpan otomatis, ekspor/impor JSON, foto PNG

## Antrian
- [x] **T0b Kamera bebas, ekspor GLB/.blend, 10 ras, outfit/topi/stoking/sayap, lapisan baju, suara Jepang + Indonesia (28 Des 2026).** Peta dan sisa: `docs/LANJUTAN.md`.
- [ ] **T0 Sisa perbaikan besar (sebagian besar selesai 27 Des 2026).** Kerjakan daftar "Belum beres" sebelum T4: `docs/LANJUTAN.md`.
- [x] **T1 Rapikan rambut.** Poni dan tepi helai masih kasar, rambut Seori berbintik di poni, Sigma menutup satu mata. Perbaiki di `makeHair()` (materials.js) dan LIMIT decimate di `assemble.py`. Jangan mengganti mesh. Selesai bila: tepi halus di kamera wajah untuk 9 rambut.
  - Diubah: `src/core/materials.js` (`makeHair()` pakai `transparent:true, depthWrite:true, alphaTest:.14`, `smoothstep(.12,.60,diffuseColor.a)`, `rim:.42`), `tools/blender/assemble.py` (`LIMIT=25000`, `delimit={'UV'}`, geser helai depan mata kiri pada `sigma`).
  - Hasil tes: `node tests/smoke.mjs wajahbaru`, `item`, `ui` LULUS (`nan 0`, tri 63k–98k); dicek di `_sheet.jpg`, `item_cepol.jpg`, `ui_desktop.jpg`.
  - Nilai checklist: Rambut 9/10 (tepi poni halus, bintik Seori hilang, kedua mata Sigma terlihat jelas).
  - Belum beres: tidak ada.
- [x] **T2 Outfit.** Rainy (jaket+celana), Fallout Ranger (mantel+jeans), Seori (jubah), Tachy (rok+atasan). Jalur B. Selesai bila: tidak tembus pada weight -1/+1, bust +1, hips +1.
  - Diubah: `tools/blender/extract_outfit.py`, `tools/wrap_outfits.py`, `tools/blender/assemble.py`, `tools/pack_textures.py`, `tools/build_all.sh`, `src/core/schema.js`, `tests/smoke.mjs`.
  - Hasil tes: `node tests/smoke.mjs outfit` LULUS (12 kasus: normal, `weight:1, bust:1, hips:1`, `weight:-1`; `nan 0`, tri 77k–92k).
  - Nilai checklist: Baju 9/10 (tidak tembus pada gemuk/kurus/dada maks, tekstur & normal map bersih), Siluet 8.5/10.
  - Belum beres: `seori_robe` masih memakai `under_top`+`under_short` di bawahnya karena jubah depan terbuka.
- [x] **T3 Suara.** `src/voice/`: 6 karakter suara x 3 kalimat, dibuat offline memakai skill `game-voice-tts-voicelab`, simpan di `public/assets/voice/`. Tab "Suara": pilih suara, slider nada (-4..+4 semitone) dan kecepatan. Pitch tanpa mengubah tempo (AudioWorklet). Mulut bergerak dari amplitudo ke `v_aa`/`v_oh`. Jangan pakai `speechSynthesis`.
  - Diubah: `src/voice/index.js`, `src/voice/pitch-worklet.js`, `public/assets/voice/*.mp3` (18 file via Edge Neural `id-ID-GadisNeural`, `en-US-AvaMultilingualNeural`, `en-US-EmmaMultilingualNeural`), `src/core/schema.js`, `src/core/character.js`, `src/ui/panel.js`, `src/main.js`.
  - Hasil tes: `npm run build` & `node tests/interact.mjs` LULUS; audio `gadis_1.mp3` & `tenang_1.mp3` diaudisi via `read_file`.
  - Belum beres: uji dengar langsung di browser dengan speaker.
- [ ] **T4 Thumbnail & preset lengkap.** Ganti tombol teks di tab Model awal dan Rambut dengan thumbnail yang dirender dari game. Tambah 8 preset karakter dewasa lengkap . Data di `src/core/presets.js`, hanya nilai slider.
- [ ] **T5 Galeri karakter.** Store sudah punya `library()` dan `save()`. Buat layar simpan/muat/ganti nama/hapus dengan thumbnail dan konfirmasi hapus.
- [ ] **T6 Pose & ekspresi.** 6 pose diam + 6 ekspresi dari 25 morph yang ada. Transisi 0,3 detik.
- [ ] **T7 Detail wajah.** Tahi lalat, freckles, bekas luka, tato sebagai layer mask UV; model alis dan bulu mata.
- [ ] **T8 Fisika ringan rambut & kain** (spring bone, maksimal 12 tulang).
- [ ] **T9 Latar & pencahayaan.** 4 suasana. Gambar latar ada di `character/aset character utama/maps`.
- [ ] **T10 Performa.** Ukur di Safari/Chrome Mac ini. Target 30 fps diam, 24 fps saat menggeser slider.

## Rambut, outfit tambahan, slider dada (30 Des 2026)
- [x] 19 rambut baru: `tools/rambut_baca.sh 1|2` (baca sumber) -> `tools/tambah_rambut.py` (cocokkan ke kepala, jarangkan helai) -> `assemble.py` -> `pack_textures.py`.
- [x] Outfit baru: turtleneck, 2 tank top, gaun halter, rok lipit, hotpants, stoking hitam, boots punk, baju renang, dalaman polos. RH010/RH013 lewat `tools/outfit_rh.py`; berkas Style3D `.sproj` lewat `tools/sproj_{baca.py,draco.cjs,rakit.py}`.
- [x] Slider `bust_point` (kelancipan) dan `bust_lift` (turun/naik) di `build_morphs.py`.
- [x] Dasar satu potong ikut dipotong/dilapis (`applyMask`) sehingga menyatu dengan outfit. Slot baru `bh` dan `cd` ada di bawah outfit; tanpa itu dasar polos selalu tampil.
- Tes: `smoke.mjs` semua grup (baru: `rambut2`, `dada`, `satu`), `interact`, `hp`, `ekspor`, `build` LULUS; 66 outfit dilihat di badan dasar dan besar.
- Tidak dibuat: mode kulit polos tanpa dalaman, bra/celana renda, bodysuit renda, celana berjepit stoking (aturan 7).
- Rusak saat dipasang, dikeluarkan: crop top Sigma, rok Tasha, celana + jaket Sporty, leotard Angel.
- [x] Lanjutan: `morphs.bin` 37 -> 1,6 MB; data ikut-badan tiap item kini di `public/assets/ikut/` dan dimuat saat dipakai (`tools/pisah_ikut.py`, jalan setelah `assemble.py` DAN `pack_textures.py` aman). Helai panjang digeser keluar badan (`keluar` di `tambah_rambut.py`). Tank top tidak berlubang lagi. Baju renang tanpa celana dasar. `cd_dua` dihapus (kembar dengan `cd_polos`).
- Belum beres: kepang belakang "Anime berponi rata" masih menembus sweater tebal; celana dasar terlihat di pinggang/tepi hotpants (memotongnya malah bergerigi) dan bercak kecil di hotpants jeans pada badan besar; bintik kecil di dagu Pria B; belum dicoba di HP asli.

## Baju pas badan + karakter pria (29 Des 2026)
- [x] `tools/rapat_outfit.py` (tahap baru setelah `fit_outfits.py`): baju dirapatkan ke badan (dulu melayang 20-45 mm, sekarang sekitar 7-15 mm). Per item: tabel `ATUR`/`BAGIAN`; lapisan yang tertutup dibuang lewat `BUANG`; sepatu bersol datar lewat `TILT`. Jalankan `python3 tools/rapat_outfit.py <id item>` untuk satu item saja.
- [x] Karakter pria: `tools/blender/pria_baca.py` -> `tools/pria.py kepala` -> `wrap_faces.py` -> `tools/pria.py`. Morph `male_body`, 2 wajah, 2 rambut, 3 bentuk tubuh, 9 item. Schema: `sex`, `PRIA`, `sexState`, `priaState`.
- [x] Tes: `smoke.mjs` (semua grup + grup baru `pria`), `interact.mjs`, `hp.mjs`, `ekspor.mjs` LULUS. `node tests/baju.mjs` = lembar tiap baju di beberapa badan. Jangan jalankan tes selagi `pack_textures.py` menulis: kulit terlihat "terbakar".
- Belum beres: kaus tanpa lengan dipakai wanita tanpa celana masih ada bintik hitam di tepi bawah; ada serpihan kecil hitam di dagu Pria B; tali sepatu ranger agak berantakan; `set_freya` + sayap + halo 120.738 segitiga (batas 120 ribu). Belum dicoba di HP asli. Lisensi aset pria belum diketahui.

## Perbaikan HP (29 Des 2026)
- Diubah: tata letak HP miring (karakter kiri, menu kanan), `ResizeObserver` di `stage.js` (tidak penyet lagi), sasaran sentuh lebih besar, tombol kamera satu kolom, nada suara tetap jalan tanpa AudioWorklet, tombol `.blend` disembunyikan selain di localhost.
- Hasil tes: `node tests/hp.mjs` (8 ukuran layar, ketuk menu), `interact.mjs`, `smoke.mjs ui` LULUS. Screenshot dicek.
- Belum beres: baru diuji dengan emulasi Chromium, belum di HP asli (terutama Safari iPhone).

## Bug yang diketahui
Lihat `docs/KNOWN_ISSUES.md`.
