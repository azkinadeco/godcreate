// SATU-SATUNYA sumber kebenaran untuk semua kontrol. UI, acak, simpan, dan tes membaca file ini.
// slider: {id,label,min,max,def,keys:v=>({morph:bobot})}  |  tanpa keys -> dipakai langsung oleh Character
import {RACES} from './races.js'
import {VOICES} from '../voice/lines.js'
const s=(id,label,morph,min=-1,max=1,def=0)=>({type:'slider',id,label,min,max,def,keys:typeof morph==='string'?v=>({[morph]:v}):morph})
const p=(id,label,min,max,def)=>({type:'slider',id,label,min,max,def})
const c=(id,label,def,swatches)=>({type:'color',id,label,def,swatches})
const o=(id,label,options,def)=>({type:'option',id,label,options,def})
const pos=v=>Math.max(0,v),neg=v=>Math.max(0,-v)
export const SKIN=['#fbe3d6','#f6d2bd','#eebf9f','#dca27c','#c28560','#9c6543','#74462d','#4d2d1e','#7ba04a','#5b9bd8','#c23a34','#8a63b8','#3a3440','#dfe8f2']
export const HAIR=['#15131a','#3a241b','#6e4227','#b98a55','#e8d3a4','#e9e6ee','#8f2f3a','#d9799a','#5a4a9c','#3f7fa6']
export const EYES=['#4a2f20','#7a5230','#4f7a45','#3f78b5','#6b5ac2','#b04a5a','#c99a2e','#7d8794']
export const CLOTH=['#ffffff','#1b1b22','#8c2f3b','#2f4a7a','#3f6b52','#c9a46a','#b98bb5','#d8d2c6']
export const HAIRS=[['none','Tanpa'],['hair_rainy','Panjang berponi'],['hair_freya','Panjang lurus'],['hair_sigma','Bergelombang'],['hair_asiany','Pendek diikat'],['hair_ayane','Kuncir dua'],['hair_tachy','Tachy'],['hair_seori','Pendek asimetris'],['hair_bun','Cepol'],['hair_braid','Kepang panjang'],['hair_pria1','Pria: gondrong kucir'],['hair_pria2','Pria: pendek acak'],['hair_asianf','Sanggul rendah'],['hair_fox','Kepang mahkota'],['hair_nier','Separuh ikat'],['hair_nami','Separuh ikat ikal'],['hair_rosemary','Panjang bergelombang'],['hair_tasha','Bob berponi'],['hair_bunny','Bergelombang tebal'],['hair_warrior','Cepol berjurai'],['hair_rh10','Panjang licin'],['hair_rh13','Cepol berantakan'],['hair_kawaii','Anime pendek'],['hair_sketch','Anime panjang'],['hair_catgirl','Anime berponi rata'],['hair_angel','Anime sebahu'],['hair_twintail','Anime kuncir dua'],['hair_girl02','Bervolume'],['hair_ghost','Helai basah'],['hair_seolhwa','Bob Seolhwa'],['hair_shirley','Kepang Shirley']]
// Wajah hasil pembungkusan karakter lain (tools/wrap_faces.py). Tambah wajah = satu baris di sini.
export const FACES=[['none','Dasar'],['sigma','Sigma'],['tachy','Tachy'],['seori','Seori'],['ayane','Ayane'],['rainy','Rainy'],['asiany','Asian A'],['asianf','Asian B'],['fox','Fox'],['freya','Freya'],['fat','Chubby'],['pria1','Pria A'],['pria2','Pria B']]
// Ciri khas tiap wajah. Bentuk hasil scan (head_*) hanya beda beberapa mm; resep ini yang membuatnya langsung dikenali.
export const FACE_RECIPE={
 pria1:{jaw_width:.55,chin_width:.6,chin_length:.25,face_length:.3,eye_size:-.55,eye_height:-.35,eye_depth:.5,brow_height:-.75,brow_ridge:.9,nose_width:.35,nose_length:.25,nose_bridge:.6,lip_full:-.9,mouth_width:.45,cheek_full:-.45,cheekbone:.3,neck:.8},
 pria2:{jaw_width:.4,chin_width:.35,chin_length:.4,face_length:.45,eye_size:-.45,eye_height:-.5,eye_tilt:.45,eye_depth:.5,brow_height:-.9,brow_ridge:.8,nose_width:.2,nose_length:.35,nose_bridge:.7,lip_full:-.75,mouth_width:.3,mouth_corner:-.4,cheek_full:-.55,cheekbone:.45,neck:.6},
 sigma:{jaw_width:.4,chin_width:.4,mouth_width:.4,lip_full:.6,eye_size:-.15,nose_width:.15,cheekbone:.4,brow_height:-.4},
 tachy:{face_length:-.6,cheek_full:.6,eye_size:.7,eye_height:.5,chin_length:-.25,nose_length:-.25,nose_width:-.1,mouth_width:-.4,eye_tilt:-.35,mouth_corner:.4},
 seori:{face_length:.5,face_width:-.45,eye_height:-.5,eye_width:.35,eye_tilt:.7,nose_bridge:.5,lip_full:-.35,chin_width:-.2,jaw_width:-.15,brow_height:.3},
 ayane:{eye_tilt:1,eye_width:.5,eye_height:-.2,cheekbone:.6,chin_length:.2,chin_width:-.15,jaw_width:-.2,mouth_width:.2,nose_tip_up:.15},
 rainy:{face_width:.4,cheek_full:.4,eye_spacing:.5,eye_height:-.3,nose_width:.2,nose_bridge:-.5,mouth_width:-.15,chin_length:-.2,lip_full:.35},
 asiany:{eye_height:-.55,eye_width:.5,eye_tilt:.45,nose_bridge:-.4,face_length:.2,chin_width:-.1,lip_full:.5,mouth_width:-.2,cheekbone:.35,eye_depth:-.6,mouth_corner:.3},
 asianf:{face_length:-.4,face_width:-.3,eye_size:.5,eye_height:.3,jaw_width:-.1,chin_width:-.1,nose_length:-.1,lip_lower:.4,mouth_corner:.6,mouth_width:-.1},
 fox:{eye_tilt:.9,eye_width:.35,nose_tip_up:.15,face_width:-.2,chin_length:.1,chin_width:-.15,mouth_width:.2,mouth_corner:.6,cheekbone:.3},
 freya:{face_length:.4,jaw_width:.35,chin_width:.3,chin_out:.4,nose_length:.25,nose_bridge:.5,eye_depth:.6,eye_height:-.3,brow_ridge:.6,mouth_width:.3},
 fat:{cheek_full:.9,face_width:.55,jaw_width:.45,chin_length:-.3,chin_width:.4,eye_size:.15,nose_width:.25,lip_full:.4,mouth_width:-.35,neck:.6,mouth_corner:.4}}
// Warna bawaan tiap wajah; dipasang saat wajah pertama dipilih (bisa diurungkan dan diubah lagi).
const L=(iris,brow,browI,lip,lipI,sh,shI,skin,irisS=1.25)=>({irisL:iris,irisR:iris,browC:brow,browI,lipC:lip,lipI,shC:sh,shI,skin,irisS})
export const FACE_LOOK={pria1:L('#4f6a8a','#3a241b',1.2,'#c08478',.18,'#a8606a',0,'#eebf9f',1),pria2:L('#4a2f20','#15131a',1.4,'#b87a72',.2,'#5a3a4a',0,'#f6d2bd',1),none:L('#4f7a45','#6e4227',.7,'#d98a80',.5,'#c48a5a',.15,'#f6d2bd'),sigma:L('#7a5230','#15131a',1.2,'#a8323f',.8,'#5a3a4a',.45,'#eebf9f',1.15),tachy:L('#b04a5a','#6e4227',.65,'#e07aa0',.6,'#a8606a',.3,'#f4d8ca',1.45),
 seori:L('#6b5ac2','#15131a',.8,'#a8323f',.55,'#6a5aa0',.4,'#f4d8ca',1.15),ayane:L('#c99a2e','#3a241b',1.1,'#7a2338',.7,'#2a2028',.5,'#eebf9f',1.15),rainy:L('#4a2f20','#3a241b',.8,'#c4576a',.55,'#c48a5a',.25,'#f6d2bd',1.3),
 asiany:L('#4a2f20','#15131a',.9,'#c4576a',.75,'#a8606a',.35,'#f6d2bd',1.25),asianf:L('#7a5230','#6e4227',.6,'#d98a80',.65,'#e8a080',.2,'#f4d8ca',1.4),fox:L('#3f78b5','#3a241b',.85,'#c4576a',.65,'#a8606a',.25,'#f6d2bd'),
 freya:L('#7d8794','#b98a55',.9,'#8a5a4a',.55,'#5a3a4a',.3,'#f4d8ca',1.1),fat:L('#4f7a45','#8f2f3a',.8,'#e07aa0',.6,'#c48a5a',.2,'#eebf9f',1.35)}
// Tubuh awal = [label, morph, proporsi tulang]. Slider di tab Tubuh ditambahkan di atasnya.
export const BODIES={dasar:['Dasar',{},{}],
 diana:['Diana',{body_diana:1,bust_size:.2,waist:-.5,shoulders:.2},{legs:.3}],
 ramping:['Ramping',{body_thin:.75,body_skinny:.35,hips:-.4,glutes:-.2,thighs:-.25,bust_flat:.3,waist:-.2},{legs:.5,head:-.15}],
 mungil:['Mungil',{body_thin:.6,bust_flat:.45,shoulders:-.9,hips:-.8,glutes:-.4,thighs:-.4,upper_arms:-.4},{legs:-.6,arms:-.4,head:.35}],
 atletis:['Atletis',{body_fit:1.3,body_muscle:.9,body_tone:1.4,shoulders:.7,hips:-.6,bust_flat:.3,upper_arms:.5,forearms:.5,calves:1},{legs:.35,head:-.2}],
 berlekuk:['Berlekuk',{body_curvy:.8,bust_size:.35,waist:-.9,hips:.6,glutes:.6,thighs:.5,shoulders:.1},{legs:.2}],
 pear:['Pear',{body_pear:.5,hips:1,glutes:.8,thighs:1,bust_flat:.4,shoulders:-.5,waist:-.3},{legs:-.1}],
 chubby:['Chubby',{body_heavy:.45,bust_flat:.25,belly:.35,love_handles:.7,cheek_full:.45,upper_arms:.8,forearms:.6,thighs:.5,calves:.8,neck:.4},{}],
 pria_atletis:['Pria atletis',{body_muscle:.9,body_fit:.8,body_tone:1,shoulders:.6,upper_arms:.8,forearms:.6,neck:.5},{}],
 pria_ramping:['Pria ramping',{body_thin:.6,body_skinny:.2,upper_arms:-.3,shoulders:-.3},{head:.1}],
 pria_besar:['Pria besar',{body_heavy:.7,belly:.5,upper_arms:1.1,forearms:.9,calves:1,neck:.9,shoulders:.5},{}],
 besar:['Besar',{body_heavy:.9,bust_flat:.5,belly:.4,love_handles:.6,cheek_full:.8,upper_arms:1.5,forearms:1.1,thighs:.8,calves:1.4,shoulders:.4,neck:.8},{legs:-.15}]}
// Pria: morph male_body di atas topologi yang sama. PRIA = dua sampel siap pakai (tools/pria.py).
const PRIA0={sex:'m',voice:'pria',bodyBase:'dasar',height:181,legs:.35,arms:.15,head:-.35,shoulder:0,hips:0,thigh:0,waist:0,lipG:.15,lnI:.12,blI:0,shI:0,irisA:.3,stylize:.1,eyeS:0,eyeT:0,jaw:0,chinL:0,chinW:0,noseW:0,noseL:0,mouthW:0,corner:0,faceB:'none',faceMix:0,faceK:1.2,bang:'none',dress:'none',skirt:'none',sock:'none',underStyle:'set'}
export const PRIA={pria1:{...PRIA0,faceA:'pria1',...FACE_LOOK.pria1,hair:'hair_pria1',hairC:'#3a1a18',hairT:'#6e2f2a',top:'top_tank',bottom:'bottom_street',skirt:'skirt_jaket',shoes:'shoes_street',kalung:'neck_kalung',sarung:'glove_street'},
 pria2:{...PRIA0,faceA:'pria2',...FACE_LOOK.pria2,hair:'hair_pria2',hairC:'#15131a',hairT:'#15131a',dress:'set_bangsawan'}}
export const SCHEMA=[
 {id:'base',label:'Model awal',cam:'body',groups:[
  {label:'Jenis kelamin',note:'Mengganti badan, wajah, rambut, dan pakaian ke rekomendasinya. Bisa diurungkan.',items:[o('sex','Karakter',[['f','Perempuan'],['m','Pria']],'f'),{type:'action',id:'pria1',label:'Contoh pria: Street'},{type:'action',id:'pria2',label:'Contoh pria: Bangsawan'}]},
  {label:'Ras',note:'Memilih ras memasang rekomendasi lengkap. Bisa diurungkan.',items:[o('race','Ras',Object.entries(RACES).map(([k,v])=>[k,v.label]),'human')]},
  {label:'Tampilan',items:[o('wear','Mode',[['clothes','Pakai outfit'],['under','Tanpa outfit']],'clothes'),o('underStyle','Dasar badan',[['set','Dua potong'],['suit','Satu potong']],'set')]},
  {label:'Tubuh awal',items:[o('bodyBase','Bentuk',Object.entries(BODIES).map(([k,v])=>[k,v[0]]),'dasar')]},
  {label:'Campur wajah',cam:'face',items:[o('faceA','Wajah pertama',FACES,'fox'),o('faceB','Wajah kedua',FACES,'none'),p('faceMix','Campuran pertama ↔ kedua',0,1,0),p('faceK','Kekuatan bentuk',0,2,1.3)]}]},
 {id:'face',label:'Wajah',cam:'face',groups:[
  {label:'Gaya & bentuk',items:[s('stylize','Realistis ↔ Anime','face_stylize',-1,1,.35),s('faceW','Lebar wajah','face_width'),s('faceL','Panjang wajah','face_length'),s('jaw','Lebar rahang','jaw_width',-1,1,-.35),s('chinL','Panjang dagu','chin_length',-1,1,-.15),s('chinW','Lebar dagu','chin_width',-1,1,-.3),s('chinO','Dagu maju','chin_out'),s('cheek','Pipi berisi','cheek_full'),s('cheekB','Tulang pipi','cheekbone'),s('fore','Dahi','forehead')]},
  {label:'Hidung',items:[s('noseW','Lebar hidung','nose_width',-1.2,1.2,-.4),s('noseL','Panjang hidung','nose_length',-1,1,-.2),s('noseO','Mancung','nose_tip_out',-1,1,0),s('noseU','Ujung hidung','nose_tip_up'),s('noseB','Batang hidung','nose_bridge')]},
  {label:'Mulut',items:[s('mouthW','Lebar mulut','mouth_width',-1,1,-.2),s('mouthY','Posisi mulut','mouth_pos_y'),s('lipF','Tebal bibir','lip_full',-1,1,0),s('lipU','Bibir atas','lip_upper'),s('lipL','Bibir bawah','lip_lower'),s('corner','Sudut bibir','mouth_corner',-1,1,.5)]},
  {label:'Telinga',items:[s('earS','Ukuran telinga','ear_size',-1,1,0),s('earE','Telinga elf','ear_elf',0,1,0)]}]},
 {id:'eyes',label:'Mata',cam:'eyes',groups:[
  {label:'Bentuk',items:[s('eyeS','Ukuran mata','eye_size',-1,1.2,.35),s('eyeW','Lebar mata','eye_width'),s('eyeH','Tinggi mata','eye_height'),s('eyeD','Jarak mata','eye_spacing'),s('eyeY','Posisi mata','eye_pos_y'),s('eyeT','Kemiringan','eye_tilt',-1,1,.2),s('eyeZ','Kedalaman mata','eye_depth')]},
  {label:'Iris',items:[c('irisL','Warna mata kiri','#3f78b5',EYES),c('irisR','Warna mata kanan','#3f78b5',EYES),p('irisS','Ukuran iris',.8,1.6,1.25),p('pupil','Ukuran pupil',.5,1.6,1),p('irisA','Gaya iris anime',0,1,.6),c('sclera','Putih mata','#ffffff',['#ffffff','#f2e6a8','#0a1024','#120608']),p('eyeGlow','Mata menyala',0,1,0)]},
  {label:'Alis',items:[s('browY','Tinggi alis','brow_height'),s('browR','Tulang alis','brow_ridge'),c('browC','Warna alis','#3a241b',HAIR),p('browI','Ketebalan alis',0,1.4,.85)]}]},
 {id:'makeup',label:'Makeup',cam:'face',groups:[{label:'Riasan',items:[c('lipC','Warna bibir','#c4576a',['#c4576a','#a8323f','#d98a80','#7a2338','#e07aa0','#8a5a4a']),p('lipI','Intensitas bibir',0,1,.65),p('lipG','Kilap bibir',0,1,.5),c('shC','Eyeshadow','#a8606a',['#a8606a','#5a3a4a','#c48a5a','#6a5aa0','#3a6a80','#2a2028']),p('shI','Intensitas eyeshadow',0,1,.25),p('lnI','Eyeliner',0,1,.7),c('blC','Blush','#e8808a',['#e8808a','#e8a080','#c86a90','#b86050']),p('blI','Intensitas blush',0,1,.35)]}]},
 {id:'skin',label:'Kulit',cam:'bust',groups:[{label:'Kulit',items:[c('skin','Warna kulit','#f6d2bd',SKIN),p('skinS','Kehangatan',-1,1,0),p('skinD','Detail pori',0,1.2,.35),p('skinG','Kilap kulit',0,1,.4),p('toon','Bayangan anime',0,1,.45),p('gaib','Tembus pandang (gaib)',0,1,0)]}]},
 {id:'body',label:'Tubuh',cam:'body',groups:[
  {label:'Proporsi',items:[p('height','Tinggi badan (cm)',125,220,165),p('legs','Panjang kaki',-1,1,.4),p('arms','Panjang lengan',-1,1,0),p('head','Ukuran kepala',-1,1,-.05),
   s('weight','Kurus ↔ Gemuk',v=>({body_heavy:pos(v)*.8,bust_flat:pos(v)*.35,upper_arms:pos(v)*1.1-neg(v)*.5,forearms:pos(v)*.8-neg(v)*.3,calves:pos(v)-neg(v)*.6,thighs:pos(v)*.4-neg(v)*.5,belly:pos(v)*.25,body_thin:neg(v)*.9,body_skinny:neg(v)*.45,cheek_full:pos(v)*.5-neg(v)*.25,neck:pos(v)*.5})),s('muscle','Otot',v=>({body_fit:v,body_muscle:v*.6,body_tone:v}),0,1,0),s('curvy','Berlekuk','body_curvy',-.3,1,0),s('pear','Pinggul besar (pear)','body_pear',0,.6,0)]},
  {label:'Tubuh atas',items:[s('bust','Ukuran dada',v=>v>=0?{bust_size:v}:{bust_flat:-v*.8}),s('bustW','Lebar dada','bust_width'),s('bustP','Kelancipan dada','bust_point'),s('bustY','Dada turun ↔ naik','bust_lift'),s('shoulder','Bahu','shoulders',-1,1,.3),s('rib','Tulang rusuk','ribcage'),s('neck','Leher','neck'),s('uarm','Lengan atas','upper_arms'),s('farm','Lengan bawah','forearms')]},
  {label:'Tubuh bawah',items:[s('waist','Pinggang','waist',-1,1,0),s('belly','Perut','belly',-.5,1,0),s('love','Lemak pinggang','love_handles',0,1,0),s('hips','Pinggul','hips',-1,1,-.35),s('glutes','Bokong','glutes'),s('thigh','Paha','thighs',-1,1,-.3),s('calf','Betis','calves',-2,2,0)]}]},
 {id:'hair',label:'Rambut',cam:'face',groups:[{label:'Model',items:[o('hair','Rambut',HAIRS,'hair_rainy'),o('bang','Poni',[['none','Tanpa'],['hair_bang','Poni tipis']],'none'),c('hairC','Warna akar','#3a241b',HAIR),c('hairT','Warna ujung','#6e4227',HAIR),p('hairG','Kilap',0,1,.5)]}]},
 {id:'outfit',label:'Outfit',cam:'body',groups:[{label:'Pakaian',items:[o('dress','Set lengkap',[['none','Tanpa (rakit sendiri)'],['dress_leather','Dress kulit'],['set_sweater','Sweater garis'],['set_freya','Korset & rok'],['set_nier','Gaun Nier'],['set_seori','Jubah Seori'],['set_tachy','Tachy'],['set_bunny','Bunny vest'],['set_puff','Dress lengan balon'],['set_button','Dress kancing'],['set_cycling','Set sepeda'],['set_warrior','Ksatria'],['set_ayane','Ayane'],['set_pesta','Gaun halter'],['set_bangsawan','Pria: mantel bangsawan']],'dress_leather'),
   o('top','Atasan',[['none','Tanpa'],['top_raglan','Kaus raglan'],['top_shirt','Kemeja'],['top_long','Lengan panjang ketat'],['top_bra','Bra sport'],['top_tee','Kaus kartun'],['top_stripe','Kaus garis'],['top_sweater','Sweater panjang'],['top_rainy','Kemeja longgar'],['top_camisole','Camisole'],['top_sport','Top olahraga'],['top_corset','Korset'],['top_tachy','Atasan Tachy'],['top_ranger','Rompi ranger'],['top_tasha','Turtleneck'],['top_strap','Tank top tali'],['top_tali','Tank top panjang'],['top_tank','Pria: kaus tanpa lengan']],'none'),
   o('bottom','Bawahan',[['none','Tanpa'],['bottom_ranger','Jeans'],['bottom_rainy','Celana hitam'],['pants','Celana cokelat'],['bottom_skinny','Skinny'],['bottom_dungaree','Overall jeans'],['bottom_hot','Celana pendek'],['bottom_drape','Rok mini kerut'],['bottom_maxi','Rok panjang'],['bottom_jeanshorts','Jeans pendek'],['bottom_blueskirt','Rok biru'],['bottom_mini','Rok mini hitam'],['bottom_lipit','Rok lipit polos'],['bottom_lowrise','Hotpants jeans'],['bottom_street','Pria: jeans gradasi']],'none'),
   o('skirt','Luaran',[['none','Tanpa'],['skirt_ranger','Mantel ranger'],['skirt_seori','Mantel Seori'],['skirt_wrap','Kain lilit'],['skirt_jaket','Pria: jaket hitam']],'none'),
   o('sock','Stoking',[['none','Tanpa'],['legs_casual','Legging'],['legs_kimono','Motif emas'],['legs_blue','Garis biru'],['legs_stripe','Garis CWO'],['legs_lace','Renda hitam'],['legs_sheer','Tipis'],['legs_tasha','Hitam tinggi']],'none'),
   o('shoes','Sepatu',[['none','Tanpa'],['boots_thigh','Boots panjang'],['shoes_rainy','Boots tali'],['shoes_ranger','Boots ranger'],['shoes_jinx','Boots paku neon'],['shoes_casual','Boots pendek'],['shoes_punk','Boots punk'],['shoes_sneaker','Sneakers'],['shoes_mules','Sandal mules'],['heels','Heels'],['shoes_street','Pria: sneakers hitam']],'boots_thigh')]},
  {label:'Dalaman',note:'Bisa dipakai sendiri atau di bawah outfit.',items:[o('bh','Atas / satu potong',[['none','Tanpa'],['bh_polos','Atasan polos'],['set_renang','Baju renang halter']],'none'),o('cd','Bawah',[['none','Tanpa'],['cd_polos','Polos'],['cd_dua','Polos B']],'none')]},
  {label:'Aksesori',items:[o('hat','Topi',[['none','Tanpa'],['hat_beret','Baret'],['hat_beanie','Kupluk'],['hat_nami','Topi Nami'],['hat_rusa','Topi rusa'],['hat_band','Bando'],['hat_street','Pria: topi hitam']],'none'),o('acc','Kepala',[['none','Tanpa'],['acc_horns','Tanduk'],['acc_halo','Halo'],['mask_street','Masker hitam']],'none'),o('kalung','Kalung',[['none','Tanpa'],['neck_kalung','Kalung salib']],'none'),o('sarung','Sarung tangan',[['none','Tanpa'],['glove_street','Sarung tangan']],'none'),o('back','Punggung',[['none','Tanpa'],['acc_wings','Sayap']],'none')]},
  {label:'Warna',items:[c('dressC','Set','#ffffff',CLOTH),c('topC','Atasan','#ffffff',CLOTH),c('bottomC','Bawahan','#ffffff',CLOTH),c('skirtC','Luaran','#ffffff',CLOTH),c('shoesC','Sepatu','#ffffff',CLOTH),c('sockC','Stoking','#ffffff',CLOTH),c('hatC','Topi','#ffffff',CLOTH),c('accC','Aksesori kepala','#ffffff',['#ffffff','#2a1414','#3a2350','#e8b84a','#7a1a1a']),c('backC','Sayap','#ffffff',['#ffffff','#1a161e','#3a1014','#4a2a6e','#8fb8e0']),c('bhC','Dalaman atas','#ffffff',CLOTH),c('cdC','Dalaman bawah','#ffffff',CLOTH),c('underC','Dasar dua/satu potong','#1b1b22',CLOTH)]}]},
 {id:'voice',label:'Suara',cam:'face',groups:[
  {label:'Karakter suara',items:[o('voiceLang','Bahasa',[['id','Indonesia'],['ja','日本語 (Jepang)']],'id'),o('voice','Suara',Object.entries(VOICES).map(([k,v])=>[k,v.label]),'gadis'),p('voicePitch','Nada (semitone)',-4,4,0),p('voiceSpeed','Kecepatan',.75,1.35,1)]},
  {label:'Uji bicara',items:[{type:'action',id:'voice1',label:'Putar kalimat 1'},{type:'action',id:'voice2',label:'Putar kalimat 2'},{type:'action',id:'voice3',label:'Putar kalimat 3'}]}]},
]
export const ITEMS=SCHEMA.flatMap(t=>t.groups.flatMap(g=>g.items)).filter(i=>i.type!=='action')
export const DEFAULTS=Object.fromEntries(ITEMS.map(i=>[i.id,i.def]))
export function sanitize(raw){const out={...DEFAULTS};for(const i of ITEMS){const v=raw?.[i.id];if(v===undefined)continue
 if(i.type==='slider'&&Number.isFinite(v))out[i.id]=Math.min(i.max,Math.max(i.min,v))
 else if(i.type==='color'&&/^#[0-9a-f]{6}$/i.test(v))out[i.id]=v
 else if(i.type==='option'&&i.options.some(x=>x[0]===v))out[i.id]=v}return out}
export function morphWeights(st){const w={};for(const i of ITEMS)if(i.keys){const m=i.keys(st[i.id]);for(const k in m)w[k]=(w[k]||0)+m[k]}const add=(m,k)=>{for(const x in m)w[x]=(w[x]||0)+m[x]*k};add(BODIES[st.bodyBase]?.[1]||{},1);add(RACES[st.race]?.morph||{},1)
 if(st.sex==='m'){w.male_body=1;for(const k of['bust_size','bust_flat','bust_width','bust_point','bust_lift'])if(w[k])w[k]*=k==='bust_size'?.3:0;for(const k of['hips','glutes'])if(w[k])w[k]*=.5}
 const face=(id,k)=>{if(id==='none'||!k)return;add({['head_'+id]:.8},k);add(FACE_RECIPE[id]||{},k*.77)};face(st.faceA,st.faceK*(1-st.faceMix));face(st.faceB,st.faceK*st.faceMix)
 for(const k of['eye_size','eye_height','eye_width','eye_tilt'])if(w[k])w[k]=Math.max(-1.1,Math.min(1.5,w[k]));return w}
const WARNA_RAS=['skin','irisL','irisR','sclera','eyeGlow','gaib','earE','earS','hairC','hairT','browC','acc','accC','back','backC']
export const raceState=(id,st)=>{const L=RACES[id].look,n={...DEFAULTS,...L,race:id,voiceLang:st?.voiceLang};if(st?.sex==='m'){Object.assign(n,PRIA.pria1,{height:Math.round((L.height||165)*1.08)});if(id!=='human')for(const k of WARNA_RAS)if(k in L)n[k]=L[k];n.race=id}return sanitize(n)}
export const sexState=(v,st)=>v==='m'?raceState(st.race,{...st,sex:'m'}):raceState(st.race,{...st,sex:'f'})
export const priaState=(id,st)=>sanitize({...raceState(st.race,{...st,sex:'m'}),...(st.race==='human'?PRIA[id]:Object.fromEntries(Object.entries(PRIA[id]).filter(([k])=>!(k in RACES[st.race].look)||!WARNA_RAS.includes(k))))})
export function randomize(st){const any=a=>a[Math.random()*a.length|0],ids=Object.keys(RACES),race=Math.random()<.55?'human':any(ids.slice(1)),hum=race==='human',n=raceState(race,st)
 for(const i of ITEMS){if(i.type==='slider'&&i.keys){const r=(Math.random()+Math.random()+Math.random())/3-.5,span=i.max-i.min;n[i.id]=Math.min(i.max,Math.max(i.min,n[i.id]+r*span*(hum?.9:.35)))}else if(hum&&i.type==='color'&&['skin','irisL','hairC','lipC'].includes(i.id))n[i.id]=any(i.id==='skin'?SKIN.slice(0,8):i.swatches)}
 const opt=id=>any(ITEMS.find(i=>i.id===id).options.slice(1))[0];const pria=st.sex==='m',P=PRIA[any(['pria1','pria2'])];if(race!=='alien')n.hair=pria?any(['hair_pria1','hair_pria2']):any(HAIRS.slice(1).filter(h=>!/pria/.test(h[0])))[0];n.pear=0;n.love=0;n.faceB=any(FACES.filter(f=>/^pria/.test(f[0])===pria))[0];n.faceMix=Math.random()*.4
 if(hum){Object.assign(n,{faceA:any(FACES.filter(f=>/^pria/.test(f[0])===pria))[0],bodyBase:pria?any(['dasar','pria_atletis','pria_ramping','pria_besar']):any(Object.keys(BODIES).filter(k=>!/^pria/.test(k))),irisR:n.irisL,hairT:n.hairC,browC:n.hairC,earE:0,height:(pria?168:152)+Math.random()*(pria?25:30)});n.weight*=.5}
 if(pria){for(const k of['dress','top','bottom','skirt','shoes','kalung','sarung'])n[k]=P[k]||'none';if(Math.random()<.4)n.skirt='none';if(Math.random()<.3)n.hat='hat_street';return n}
 const wanita=id=>any(ITEMS.find(i=>i.id===id).options.slice(1).filter(x=>!x[1].startsWith('Pria:')))[0]
 if(Math.random()<.35)Object.assign(n,{dress:wanita('dress')});else Object.assign(n,{dress:'none',top:wanita('top'),bottom:wanita('bottom'),skirt:Math.random()<.25?wanita('skirt'):'none',sock:Math.random()<.4?opt('sock'):'none',shoes:wanita('shoes')});if(hum&&Math.random()<.25)n.hat=opt('hat');return n}
