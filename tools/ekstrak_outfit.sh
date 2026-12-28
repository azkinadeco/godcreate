#!/bin/bash
# Baca garmen dari aset asli (hanya baca). Pakai: bash tools/ekstrak_outfit.sh 1 ; bash tools/ekstrak_outfit.sh 2
cd "$(dirname "$0")/.."
R=/Users/apple/Documents/character/3d; N="$R/new 3D"; B="$R/blender"
x(){ perl -e 'alarm 200; exec @ARGV' /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec -P tools/blender/outfit_src2.py -- "$1" "$2" "$3" "$4" 2>&1 | grep -E '^(FIT|Traceback|[A-Za-z]*Error)' ; }
if [ $1 = 1 ]; then
x cworeal "$R/image/anime image/model/CWO_Girl_Realistic.glb" 'Kaos|Rok|Stocking|Sepatu|Topi' Kulit
x kawaii "$B/ANIME GIRL no color/Anime+Girl+Kawaii.glb" 'jean|mules|bag|shirt|headband' '^Body'
x sketch "$B/sketch/skethfac.fbx" '^(br|j|shoe|s|simple sw)$' '^bo$'
x angel "$R/glb/anime-angel-girl glb/source/AngelF.glb" 'wings|halo|sleeves|socks|leotard' Body
x sigma "$B/sigma girl nice /Sigma Girl 4.0.blend" '^(hat|shirt)' '^body'
else
x nier "$N/Near automata/Nier Automata 4.0.blend" 'upper|skirt|boot|feather|^hat' '^body'
x nami "$B/nami/Nami no color.blend" 'sport_shirt|^hat|belt|sport_boot|jean' '^body'
fi
