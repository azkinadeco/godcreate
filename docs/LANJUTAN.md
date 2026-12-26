# LANJUTAN: perbaikan baju, wajah, rambut, proporsi
Permintaan user: baju banyak bug, proporsi badan aneh, muka awal terlihat sama saja, rambut jarang; perbaiki sampai bagus.
Kondisi sebelum perbaikan: `backup/20261227-030901-sebelum-claude` (jangan dihapus).

## Sudah ditulis di kode
- **Baju:** `tools/blender/outfit_src.py` (baca garmen, read-only) -> `tools/fit_outfits.py` (pasang lewat sendi) -> blok outfit di `assemble.py` -> `fit()` di `pack_textures.py`. Cara lama `wrap_outfits.py` merobek mesh: JANGAN dipakai lagi. Set baru: sweater, freya, seori, tachy, bunny, warrior, ayane; potongan: rainy, ranger.
- **Wajah:** `FACE_RECIPE` di `src/core/schema.js` memberi ciri khas tiap wajah di atas morph `head_*`.
- **Tubuh:** `BODIES` = [label, morph, proporsi tulang]; default bahu/pinggul/paha/kaki/kepala diubah.
- **Rambut:** `makeHair()` dua lapis (inti padat + tepi lembut), kulit kepala diwarnai rambut (`uScalp`), LIMIT decimate 40000.

- **Lainnya:** masker kulit `coverage()` rapat, kilap tepi dibatasi (`spec`), `FACE_LOOK` = warna bawaan tiap wajah, tubuh Ramping tidak kurus kering, lampu utama 1.62.

## Hasil cek (27 Des 2026)
- 10 grup smoke, `tests/interact.mjs`, `npm run build`: LULUS. Setelah itu celana Seori diperbaiki dan grup `outfit` + `interact` diulang.
- Segitiga tertinggi di tes outfit sekitar 117 ribu (batas 120 ribu). `snap()` kini menghitung geometri terlihat, bukan hitungan ganda pass bayangan.
- Kulit menembus baju maksimal 0,5% titik pada tubuh dasar (`python3 tools/fit_outfits.py`, sekitar 25 detik).

## Belum beres (kerjakan satu per satu)
1. Rambut depan yang panjang masih hilang sebagian di bawah baju tebal, paling jelas Tachy + set_tachy, juga Rainy + set_bunny. Lihat pergeseran rambut di `assemble.py` (`BVH`).
2. Ujung rambut Sigma di dada masih bergerigi.
3. Hidung dan mulut antar wajah masih mirip bila warna disamakan; kuatkan lewat `FACE_RECIPE`, jangan sampai dagu runcing.
4. FPS di layar asli belum diukur (T10).
5. File lama tidak terpakai: `item_{rainy_top,rainy_pants,fallout_coat,fallout_jeans,seori_robe,tachy_skirt,tachy_top}.glb`, `tools/wrap_outfits.py`, `tools/blender/extract_outfit.py`. Tanya user sebelum menghapus.
