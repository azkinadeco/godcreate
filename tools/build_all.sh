#!/bin/bash
# Bangun ulang aset. "--source" = ulangi juga pembacaan aset asli (lama).
set -e; cd "$(dirname "$0")/.."; B="/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec -P"
run(){ local out; out=$($B "$@" 2>&1) || { echo "$out"|tail -20; exit 1; }; echo "$out"|grep -E 'Traceback' -A12 && exit 1; echo "$out"|grep -E 'EXTRACT|ASSEMBLED|UNDER'; }
if [ "$1" = "--source" ]; then for x in grace wild diana; do run tools/blender/extract_source.py -- $x; done; for x in 1 2; do run tools/blender/pria_baca.py -- $x; done; fi
python3 tools/build_morphs.py; python3 -W ignore tools/pria.py kepala; python3 tools/wrap_faces.py; [ work/outfits_fit.npz -nt tools/fit_outfits.py ] || { python3 tools/fit_outfits.py; python3 -W ignore tools/outfit_rh.py; }; [ work/rambut2.npz -nt tools/tambah_rambut.py ] || python3 -W ignore tools/tambah_rambut.py; python3 -W ignore tools/rapat_outfit.py; python3 -W ignore tools/pria.py; run tools/blender/assemble.py; python3 tools/pisah_ikut.py
python3 -W ignore tools/pack_textures.py; python3 -W ignore tools/make_skin.py
rm -f public/assets/tex/wild__Std_Skin_{Head,Body,Arm,Leg}__color.webp public/assets/tex/wild__Std_Nails__color.webp public/assets/tex/grace__Std_*.webp; echo SELESAI
