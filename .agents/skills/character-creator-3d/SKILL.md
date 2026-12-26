---
name: character-creator-3d
description: Use when working on GOD Create or any Three.js 3D character creator - adding sliders, face/body morphs, hair, outfits, makeup, eye shaders, voice, presets, or judging whether a character render looks good enough.
---
# Character Creator 3D

## Peta sistem
| Lapisan | File | Tugas |
|---|---|---|
| Sumber | `work/{grace,wild,diana}.npz` | hasil baca aset asli |
| Morph | `tools/build_morphs.py` | campur kepala Grace+Wild, transfer tubuh Diana, slider wajah, garmen ikut kulit |
| Rakit | `tools/blender/assemble.py` | GLB, `morphs.bin`, pakaian dalam |
| Tekstur | `tools/pack_textures.py`, `tools/make_skin.py` | WebP, kulit polos, mask makeup |
| Kontrol | `src/core/schema.js` | daftar semua slider/warna/opsi |
| Karakter | `src/core/character.js` | morph, item, proporsi tulang, pose, kedip |
| Shader | `src/core/materials.js` | kulit, mata, rambut, kain |
| UI | `src/ui/panel.js`, `style.css` | dibangun otomatis dari schema |

Fakta: tubuh CC 14.164 vertex; Grace dan Wild punya topologi, UV, dan 101 tulang yang sama. Sumbu tools: meter, Z atas, wajah ke -Y. Sumbu web: Y atas, wajah ke +Z. Kiri karakter = +X.
Morph kustom dihitung di CPU (jumlah slider bebas); hanya 25 ekspresi yang memakai GPU morph.

## Menambah slider wajah
1. Tambah fungsi di dict `F` pada `build_morphs.py`: `lambda p: arah * g(p, landmark, sigma)`. Landmark: `eL tip mouth chin earc`. Perpindahan maksimum wajar 2-10 mm.
2. Kalau bola mata harus ikut, masukkan namanya ke `bald_eye`.
3. `bash tools/build_all.sh`, lalu tambah `s('id','Label','nama_morph')` di schema.
4. Uji di -1 dan +1 lewat `CASES` di `tests/smoke.mjs`.

## Menambah wajah/rambut dari karakter lain (sudah otomatis)
1. `extract_static.py -- <id> <file.blend>` lalu `hair_tex.py -- <id> <file.blend>`.
2. Tambah id ke `SRC` (dan `HAIR`) di `tools/wrap_faces.py`. Selisih (`sisa`) harus di bawah 2 mm; kalau lebih, jangan dipakai.
3. Tekstur rambut: tambah baris di `H` pada `pack_textures.py`. Lalu `build_all.sh`, dan daftarkan di `FACES`/`HAIRS` pada schema.

## Menambah outfit
**Jalur A, garmen dari karakter ber-topologi CC (14.164 vertex):** tambahkan ke `items` di `build_morphs.py` dan `ITEMS` di `assemble.py`. `rewrap()` memindahkan garmen ke tubuh kita.
**Jalur B, karakter statis tanpa rig (Seori, Rainy, Fallout Ranger, Tachy, Ayane, Bunny, Warrior):**
1. Ekspor garmen DAN tubuh karakternya ke npz (contoh `extract_source.py`), koordinat dunia dalam meter.
2. Buat korespondensi tubuh sumber ke tubuh kita: skala tinggi, pasangkan per segmen (pakai pola `seg()` dan `T` yang dipakai untuk Diana), lalu nearest point dengan filter arah normal.
3. `rewrap(garmen, tubuh_sumber, titik_pasangan)`, lalu dorong keluar minimal 3,5 mm.
4. Bobot tulang: rata-rata berbobot 8 vertex kulit terdekat. Rok panjang: pakai bobot Pelvis+Thigh yang dihaluskan supaya tidak robek.
5. Decimate sampai maksimal 15 ribu segitiga per garmen, 25 ribu untuk rambut.
6. Daftarkan opsi di schema, lalu uji pada gemuk, kurus, dan dada maksimum.

Skin yang kebiruan saat dibuka di Blender 3.6 berasal dari file 4.x. Ambil tekstur warnanya saja, jangan materialnya.

## Jebakan yang sudah terbukti
- Mask data jangan disimpan di channel alpha: Pillow dan browser melakukan premultiply, datanya hilang. Pakai RGB terpisah.
- `_vid` wajib ada di setiap mesh yang ikut morph. glTF memecah vertex di seam UV; `_vid` menyatukannya kembali.
- Rest pose kaki = posisi heels. Sudut telapak per sepatu ada di `FOOT`.
- Jangan aktifkan `alphaToCoverage` pada rambut: hasilnya berbintik di sebagian GPU. Nilai rambut dari `ui_desktop.jpg` juga, bukan hanya sheet.
- Rambut: jangan hitung ulang normal (kartu rambut jadi belang). `recalc:false`.
- Kedip harus menutup penuh pada semua ukuran mata; faktornya `amp` di `update()`.
- Jangan ganti ke `MeshToonMaterial`. Gaya anime berasal dari `uToon` di `materials.js`.

## Checklist mutu (nilai tiap screenshot, minimal 8/10)
- [ ] Wajah: mata jadi fokus, iris bulat, kelopak tidak menembus bola mata, tidak ada lipatan patah
- [ ] Kulit: transisi bayangan hangat, tidak seperti plastik, leher menyatu dengan kepala
- [ ] Rambut: ada variasi terang-gelap, tidak ada kulit kepala bocor, tepi tidak kotak-kotak
- [ ] Baju: tidak ada kulit menembus, tidak ada lubang, tetap rapi saat gemuk dan kurus
- [ ] Siluet: bahu, siku, pinggul halus; kaki menapak lantai
- [ ] UI: label terbaca, tidak ada yang terpotong di 390px, umpan balik terasa di bawah 100 ms
Kalau ada poin gagal, perbaiki lalu ambil screenshot baru. Bandingkan dengan `docs/reference/` (kondisi awal yang sudah disetujui); hasil baru tidak boleh lebih jelek.
