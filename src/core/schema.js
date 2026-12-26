// SATU-SATUNYA sumber kebenaran untuk semua kontrol. UI, acak, simpan, dan tes membaca file ini.
// slider: {id,label,min,max,def,keys:v=>({morph:bobot})}  |  tanpa keys -> dipakai langsung oleh Character
const s=(id,label,morph,min=-1,max=1,def=0)=>({type:'slider',id,label,min,max,def,keys:typeof morph==='string'?v=>({[morph]:v}):morph})
const p=(id,label,min,max,def)=>({type:'slider',id,label,min,max,def})
const c=(id,label,def,swatches)=>({type:'color',id,label,def,swatches})
const o=(id,label,options,def)=>({type:'option',id,label,options,def})
const pos=v=>Math.max(0,v),neg=v=>Math.max(0,-v)
export const SKIN=['#fbe3d6','#f6d2bd','#eebf9f','#dca27c','#c28560','#9c6543','#74462d','#4d2d1e']
export const HAIR=['#15131a','#3a241b','#6e4227','#b98a55','#e8d3a4','#e9e6ee','#8f2f3a','#d9799a','#5a4a9c','#3f7fa6']
export const EYES=['#4a2f20','#7a5230','#4f7a45','#3f78b5','#6b5ac2','#b04a5a','#c99a2e','#7d8794']
export const CLOTH=['#ffffff','#1b1b22','#8c2f3b','#2f4a7a','#3f6b52','#c9a46a','#b98bb5','#d8d2c6']
export const HAIRS=[['none','Tanpa'],['hair_rainy','Panjang berponi'],['hair_freya','Panjang lurus'],['hair_sigma','Bergelombang'],['hair_asiany','Pendek diikat'],['hair_ayane','Kuncir dua'],['hair_tachy','Tachy'],['hair_seori','Pendek asimetris'],['hair_bun','Cepol'],['hair_braid','Kepang panjang']]
// Wajah hasil pembungkusan karakter lain (tools/wrap_faces.py). Tambah wajah = satu baris di sini.
export const FACES=[['none','Dasar'],['sigma','Sigma'],['tachy','Tachy'],['seori','Seori'],['ayane','Ayane'],['rainy','Rainy'],['asiany','Asian A'],['asianf','Asian B'],['fox','Fox'],['freya','Freya'],['fat','Chubby']]
// Tubuh awal = kombinasi morph; slider di tab Tubuh ditambahkan di atasnya.
export const BODIES={dasar:['Dasar',{}],diana:['Diana',{body_diana:1}],ramping:['Ramping',{body_thin:1,body_skinny:.6}],mungil:['Mungil',{body_thin:.7,bust_flat:.35,shoulders:-.5,hips:-.3}],atletis:['Atletis',{body_fit:.9,body_muscle:.45,body_tone:1}],berlekuk:['Berlekuk',{body_curvy:.55,bust_size:.25}],pear:['Pear',{body_pear:.45}],chubby:['Chubby',{body_heavy:.4,cheek_full:.35}],besar:['Besar',{body_heavy:.8,cheek_full:.6,neck:.4}]}
export const SCHEMA=[
 {id:'base',label:'Model awal',cam:'body',groups:[
  {label:'Tampilan',items:[o('wear','Mode',[['clothes','Pakaian'],['under','Pakaian dalam']],'clothes'),o('underStyle','Model pakaian dalam',[['set','Dua potong'],['suit','Satu potong']],'set')]},
  {label:'Tubuh awal',items:[o('bodyBase','Bentuk',Object.entries(BODIES).map(([k,v])=>[k,v[0]]),'dasar')]},
  {label:'Campur wajah',cam:'face',items:[o('faceA','Wajah pertama',FACES,'fox'),o('faceB','Wajah kedua',FACES,'none'),p('faceMix','Campuran pertama ↔ kedua',0,1,0),p('faceK','Kekuatan bentuk',0,2,1.3)]}]},
 {id:'face',label:'Wajah',cam:'face',groups:[
  {label:'Gaya & bentuk',items:[s('stylize','Realistis ↔ Anime','face_stylize',-1,1,.35),s('faceW','Lebar wajah','face_width'),s('faceL','Panjang wajah','face_length'),s('jaw','Lebar rahang','jaw_width',-1,1,-.35),s('chinL','Panjang dagu','chin_length',-1,1,-.15),s('chinW','Lebar dagu','chin_width',-1,1,-.3),s('chinO','Dagu maju','chin_out'),s('cheek','Pipi berisi','cheek_full'),s('cheekB','Tulang pipi','cheekbone'),s('fore','Dahi','forehead')]},
  {label:'Hidung',items:[s('noseW','Lebar hidung','nose_width',-1.2,1.2,-.4),s('noseL','Panjang hidung','nose_length',-1,1,-.2),s('noseO','Mancung','nose_tip_out',-1,1,0),s('noseU','Ujung hidung','nose_tip_up'),s('noseB','Batang hidung','nose_bridge')]},
  {label:'Mulut',items:[s('mouthW','Lebar mulut','mouth_width',-1,1,-.2),s('mouthY','Posisi mulut','mouth_pos_y'),s('lipF','Tebal bibir','lip_full',-1,1,0),s('lipU','Bibir atas','lip_upper'),s('lipL','Bibir bawah','lip_lower'),s('corner','Sudut bibir','mouth_corner',-1,1,.25)]},
  {label:'Telinga',items:[s('earS','Ukuran telinga','ear_size',-1,1,0),s('earE','Telinga elf','ear_elf',0,1,0)]}]},
 {id:'eyes',label:'Mata',cam:'eyes',groups:[
  {label:'Bentuk',items:[s('eyeS','Ukuran mata','eye_size',-1,1.2,.35),s('eyeW','Lebar mata','eye_width'),s('eyeH','Tinggi mata','eye_height'),s('eyeD','Jarak mata','eye_spacing'),s('eyeY','Posisi mata','eye_pos_y'),s('eyeT','Kemiringan','eye_tilt',-1,1,.2),s('eyeZ','Kedalaman mata','eye_depth')]},
  {label:'Iris',items:[c('irisL','Warna mata kiri','#3f78b5',EYES),c('irisR','Warna mata kanan','#3f78b5',EYES),p('irisS','Ukuran iris',.8,1.6,1.25),p('pupil','Ukuran pupil',.5,1.6,1),p('irisA','Gaya iris anime',0,1,.6)]},
  {label:'Alis',items:[s('browY','Tinggi alis','brow_height'),s('browR','Tulang alis','brow_ridge'),c('browC','Warna alis','#3a241b',HAIR),p('browI','Ketebalan alis',0,1.4,.85)]}]},
 {id:'makeup',label:'Makeup',cam:'face',groups:[{label:'Riasan',items:[c('lipC','Warna bibir','#c4576a',['#c4576a','#a8323f','#d98a80','#7a2338','#e07aa0','#8a5a4a']),p('lipI','Intensitas bibir',0,1,.65),p('lipG','Kilap bibir',0,1,.5),c('shC','Eyeshadow','#a8606a',['#a8606a','#5a3a4a','#c48a5a','#6a5aa0','#3a6a80','#2a2028']),p('shI','Intensitas eyeshadow',0,1,.25),p('lnI','Eyeliner',0,1,.7),c('blC','Blush','#e8808a',['#e8808a','#e8a080','#c86a90','#b86050']),p('blI','Intensitas blush',0,1,.35)]}]},
 {id:'skin',label:'Kulit',cam:'bust',groups:[{label:'Kulit',items:[c('skin','Warna kulit','#f6d2bd',SKIN),p('skinS','Kehangatan',-1,1,0),p('skinD','Detail pori',0,1.2,.35),p('skinG','Kilap kulit',0,1,.4),p('toon','Bayangan anime',0,1,.45)]}]},
 {id:'body',label:'Tubuh',cam:'body',groups:[
  {label:'Proporsi',items:[p('height','Tinggi badan (cm)',145,195,165),p('legs','Panjang kaki',-1,1,.2),p('arms','Panjang lengan',-1,1,0),p('head','Ukuran kepala',-1,1,.15),
   s('weight','Kurus ↔ Gemuk',v=>({body_heavy:pos(v)*.75,body_thin:neg(v)*1.3,body_skinny:neg(v)*.9,cheek_full:pos(v)*.5-neg(v)*.25,neck:pos(v)*.5})),s('muscle','Otot',v=>({body_fit:v,body_muscle:v*.6,body_tone:v}),0,1,0),s('curvy','Berlekuk','body_curvy',-.3,1,0),s('pear','Pinggul besar (pear)','body_pear',0,.6,0)]},
  {label:'Tubuh atas',items:[s('bust','Ukuran dada',v=>v>=0?{bust_size:v}:{bust_flat:-v*.8}),s('bustW','Lebar dada','bust_width'),s('shoulder','Bahu','shoulders',-1,1,-.15),s('rib','Tulang rusuk','ribcage'),s('neck','Leher','neck'),s('uarm','Lengan atas','upper_arms'),s('farm','Lengan bawah','forearms')]},
  {label:'Tubuh bawah',items:[s('waist','Pinggang','waist',-1,1,0),s('belly','Perut','belly',-.5,1,0),s('love','Lemak pinggang','love_handles',0,1,0),s('hips','Pinggul','hips'),s('glutes','Bokong','glutes'),s('thigh','Paha','thighs'),s('calf','Betis','calves',-2,2,0)]}]},
 {id:'hair',label:'Rambut',cam:'face',groups:[{label:'Model',items:[o('hair','Rambut',HAIRS,'hair_rainy'),o('bang','Poni',[['none','Tanpa'],['hair_bang','Poni tipis']],'none'),c('hairC','Warna akar','#3a241b',HAIR),c('hairT','Warna ujung','#6e4227',HAIR),p('hairG','Kilap',0,1,.5)]}]},
 {id:'outfit',label:'Outfit',cam:'body',groups:[{label:'Pakaian',items:[o('dress','Dress',[['none','Tanpa'],['dress_leather','Dress kulit']],'dress_leather'),o('top','Atasan',[['none','Tanpa'],['top_camisole','Camisole'],['rainy_top','Jaket Rainy'],['tachy_top','Atasan Tachy']],'none'),o('bottom','Bawahan',[['none','Tanpa'],['pants','Celana'],['rainy_pants','Celana Rainy'],['fallout_jeans','Jeans Ranger'],['tachy_skirt','Rok Tachy']],'none'),o('skirt','Luaran',[['none','Tanpa'],['skirt_wrap','Kain lilit'],['fallout_coat','Mantel Ranger'],['seori_robe','Jubah Seori']],'none'),o('shoes','Sepatu',[['none','Tanpa'],['boots_thigh','Boots panjang'],['heels','Heels']],'boots_thigh')]},
  {label:'Warna',items:[c('dressC','Dress','#ffffff',CLOTH),c('topC','Atasan','#ffffff',CLOTH),c('bottomC','Bawahan','#ffffff',CLOTH),c('skirtC','Luaran','#ffffff',CLOTH),c('shoesC','Sepatu','#ffffff',CLOTH),c('underC','Pakaian dalam','#1b1b22',CLOTH)]}]},
 {id:'voice',label:'Suara',cam:'face',groups:[
  {label:'Karakter suara',items:[o('voice','Suara',[['gadis','Lembut'],['manis','Ceria'],['tenang','Tenang'],['ceria','Lincah'],['tegas','Tegas'],['misterius','Misterius']],'gadis'),p('voicePitch','Nada (semitone)',-4,4,0),p('voiceSpeed','Kecepatan',.75,1.35,1)]},
  {label:'Uji bicara',items:[{type:'action',id:'voice1',label:'Putar kalimat 1'},{type:'action',id:'voice2',label:'Putar kalimat 2'},{type:'action',id:'voice3',label:'Putar kalimat 3'}]}]},
]
export const ITEMS=SCHEMA.flatMap(t=>t.groups.flatMap(g=>g.items)).filter(i=>i.type!=='action')
export const DEFAULTS=Object.fromEntries(ITEMS.map(i=>[i.id,i.def]))
export function sanitize(raw){const out={...DEFAULTS};for(const i of ITEMS){const v=raw?.[i.id];if(v===undefined)continue
 if(i.type==='slider'&&Number.isFinite(v))out[i.id]=Math.min(i.max,Math.max(i.min,v))
 else if(i.type==='color'&&/^#[0-9a-f]{6}$/i.test(v))out[i.id]=v
 else if(i.type==='option'&&i.options.some(x=>x[0]===v))out[i.id]=v}return out}
export function morphWeights(st){const w={};for(const i of ITEMS)if(i.keys){const m=i.keys(st[i.id]);for(const k in m)w[k]=(w[k]||0)+m[k]}const add=(m,k)=>{for(const x in m)w[x]=(w[x]||0)+m[x]*k};add(BODIES[st.bodyBase]?.[1]||{},1)
 if(st.faceA!=='none')add({['head_'+st.faceA]:1},st.faceK*(1-st.faceMix));if(st.faceB!=='none')add({['head_'+st.faceB]:1},st.faceK*st.faceMix);return w}
export function randomize(st){const n={...st};for(const i of ITEMS){if(i.type==='slider'){const r=(Math.random()+Math.random()+Math.random())/3-.5,span=i.max-i.min;n[i.id]=Math.min(i.max,Math.max(i.min,i.def+r*span*.9))}
 else if(i.type==='color'&&['skin','irisL','hairC','lipC'].includes(i.id))n[i.id]=i.swatches[Math.random()*i.swatches.length|0]}
 const any=a=>a[Math.random()*a.length|0];n.faceA=any(FACES)[0];n.faceB=any(FACES)[0];n.bodyBase=any(Object.keys(BODIES));n.hair=any(HAIRS.slice(1))[0];n.weight*=.5;n.irisR=n.irisL;n.hairT=n.hairC;n.browC=n.hairC;n.earE=Math.random()<.12?.8:0;n.pear=0;n.love=0;return n}
