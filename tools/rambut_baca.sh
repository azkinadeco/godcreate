#!/bin/bash
# Baca semua rambut tambahan. bash tools/rambut_baca.sh 1|2 (dua kelompok, boleh paralel)
cd "$(dirname "$0")/.."; S=/Users/apple/Documents/character/3d; N="$S/new 3D"; B="$S/blender"
P="$2"; x(){ [ -n "$P" ] && ! [[ ",$P," == *",$1,"* ]] && return; perl -e 'alarm 150; exec @ARGV' /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec -P tools/blender/rambut_baca.py -- "$@" 2>&1 | grep -E '^(RAMBUT|TEXHILANG|Traceback|[A-Za-z]*Error)' ; }
if [ $1 = 1 ]; then
x asianf "$B/Asian Female/Beautiful Asian girl 4.0.blend" '^hair1' . '^body'
x fox "$B/fox girl sit/fox girl 4.0+.blend" '^hair3' . '^body'
x nier "$N/Near automata/Nier Automata 4.0.blend" '^hair' . '^body'
x nami "$B/nami/Nami no color.blend" '^cutehair' . '^body'
x rosemary "$N/Rosemary Winters/Rosemary winters 4.0.blend" '^hair' . '^body'
x tasha "$PWD/work/tasha/Tasha/Tasha 4.0.blend" '^hair' . '^body'
x bunny "$B/bunny girl/The Girl 4.0.blend" '^hair' . '^body'
x warrior "$N/new blendeer/female warrior/female_blender 4.0_eevee .blend" '^hair' . '^body'
else
x kawaii "$B/ANIME GIRL no color/Anime+Girl+Kawaii.glb" '^hair' . '^body'
x sketch "$B/sketch/skethfac.fbx" '^h$' . '^bo$'
x ghost "$N/ghost_girl.glb" 'Cabelo' . 'corpo|body'
x catgirl "$B/ cat girl oke/source/Cat Girl 01/Cat Girl 01.fbx" '^(hair|body)' 'HAIR' '^face'
x angel "$S/glb/anime-angel-girl glb/source/AngelF.glb" '^hair' . '^body'
x twintail "$B/twintail no color/source/V3_1.blend" '^2$' . '^3$'
x girl02 "$S/image/girl-02 image/source/GIRL/GIRL.fbx" 'Mesh_0081' . 'Mesh_0071|Mesh_0005'
x seolhwa "$S/outfit/granado-espada-seolhwa-3d-model-extract/granado-espada-seolhwa-3d-model-extract.fbx" '^Object(.002|.004)?$' . '^Object.001'
x shirley "$N/shirley-yang.FBX" 'Mesh_0043' . .
x rh10 "$PWD/work/rh/10/RH010.Fbx" '^(default|hair6b)' . 'CC_Base_Body'
x rh13 "$PWD/work/rh/13/RH013.Fbx" 'Messy_high|Baby_bangs|Space_bun' . 'CC_Base_Body'
fi
