import * as THREE from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MorphData,MorphTarget} from './morph.js'
import {morphWeights,BODIES} from './schema.js'
import * as M from './materials.js'
const A='assets/',gl=new GLTFLoader(),BODY='wild_CC_Base_Body',V=()=>new THREE.Vector3()
const SLOTS=['hair','bang','dress','top','bottom','skirt','shoes']
const FOOT={none:.62,boots_thigh:.12,heels:0} // rotasi telapak: rest pose aset = posisi heels
const CLOSED=new Set(['boots_thigh']) // sepatu tertutup: seluruh telapak disembunyikan
export class Character{
 constructor(){this.root=new THREE.Group();this.items={};this.loading={};this.st=null;this.expr={};this.t=0;this.blinkAt=2;this.look=new THREE.Vector2();this.lookS=new THREE.Vector2()}
 async load(){const[md,g]=await Promise.all([MorphData.load(A),gl.loadAsync(A+'base.glb')]);this.md=md;this.root.add(g.scene)
  this.skin=M.makeSkin();this.eyeL=M.makeEye();this.eyeR=M.makeEye();this.under=M.plain(0x1b1b22,.7)
  const mats={...this.skin,Std_Eyelash:M.makeLash(),Std_Eye_L:this.eyeL,Std_Eye_R:this.eyeR,Std_Upper_Teeth:M.makeCloth('wild__Std_Upper_Teeth__color'),Std_Lower_Teeth:M.makeCloth('wild__Std_Lower_Teeth__color'),Std_Tongue:M.makeCloth('wild__Std_Tongue__color'),under_top:this.under,under_short:this.under,under_suit:this.under}
  const by={};g.scene.traverse(o=>{if(!o.isMesh)return;const n=o.material.name;if(!mats[n]){o.visible=false;return}
   o.material=mats[n];o.frustumCulled=false;o.castShadow=n!=='Std_Eyelash';o.receiveShadow=true
   if(!['Std_Skin_Head','Std_Eyelash'].includes(n)&&o.geometry.morphAttributes.position){o.geometry.morphAttributes={};o.morphTargetInfluences=undefined;o.morphTargetDictionary=undefined}
   const root=this.origin(o);(by[root]||=[]).push(o)})
  this.skeleton=by[BODY][0].skeleton;this.bones=Object.fromEntries(this.skeleton.bones.map(b=>[b.name,b]))
  this.exprMeshes=by[BODY].filter(m=>m.morphTargetDictionary)
  this.T={};for(const n in by)this.T[n]=new MorphTarget(n,by[n],md)
  // Iris harus diam terhadap normal: bola mata tidak perlu recalc
  this.T.wild_CC_Base_Eye.recalc=false
  this.root.updateMatrixWorld(true);this.rest={};for(const n in this.bones){const b=this.bones[n];this.rest[n]={p:b.position.clone(),q:b.quaternion.clone(),pw:b.parent.getWorldQuaternion(new THREE.Quaternion())}}
  this.bodyTri=this.T[BODY].parts;return this}
 origin(o){for(let p=o;p;p=p.parent){const n=p.name.replace(/_\d+$/,'');if(this.md.j.follow[n]||Object.values(this.md.j.keys).some(k=>k[n]))return n}return o.name}
 // ---- item (rambut/outfit): dimuat saat dipilih, dipasang ke skeleton utama
 async ensure(id){if(this.items[id])return this.items[id];return this.loading[id]||=(async()=>{const g=await gl.loadAsync(A+'item_'+id+'.glb'),grp=new THREE.Group(),by={},mats=[],hair=id.startsWith('hair'),HI=hair?await M.hairInfo:{};g.scene.updateMatrixWorld(true);const list=[],soft=[];g.scene.traverse(o=>o.isSkinnedMesh&&list.push(o))
   for(const o of list){const src=this.origin(o),mn=o.material.name,key=(src.split('_')[0]+'__'+mn).replace(/[^A-Za-z0-9_]/g,'_'),nk=this.md.j.materials[src]||{},ch=Object.entries(nk).find(([k])=>k.replace(/[^A-Za-z0-9]/g,'')===mn.replace(/[^A-Za-z0-9]/g,''))?.[1]||[]
    const hm=mn.match(/^hair_([a-z]+)_(\d)$/);const ft=this.md.j.fit[mn];o.material=ft?M.makeCloth(ft.includes('color')?mn+'__color':null,{normal:ft.includes('normal')&&mn+'__normal',alpha:ft.includes('alpha')}):hm?M.makeHair(mn,HI[hm[1]][hm[2]].toFixed(4)):hair?M.makeHair(key+'__color',id==='hair_braid'?'.02':'.09'):M.makeCloth(key+'__color',{normal:ch.includes('normal')&&key+'__normal',alpha:ch.includes('alpha')});mats.push(o.material)
    o.bind(new THREE.Skeleton(o.skeleton.bones.map(b=>this.bones[b.name]),o.skeleton.boneInverses),o.bindMatrix);o.frustumCulled=false;o.castShadow=o.receiveShadow=true;(by[src]||=[]).push(o);if(o.material.soft){const h=new THREE.SkinnedMesh(o.geometry,o.material.soft);h.bind(o.skeleton,o.bindMatrix);h.frustumCulled=false;h.renderOrder=2;soft.push(h)}}
   const targets=Object.keys(by).map(n=>new MorphTarget(n,by[n],this.md,{recalc:!hair}));const closed=CLOSED.has(id)||!hair&&targets.some(t=>t.parts.some(({base})=>{for(let i=0;i<base.length;i+=3)if(base[i+1]<.09&&base[i+2]>.05)return true}));for(const o of[...list,...soft])grp.add(o);this.root.add(grp);await Promise.all(M.pending)
   const fm=this.md.j.fitMeta[id];return this.items[id]={id,closed,foot:closed?(fm?.foot??FOOT[id]):null,grp,mats,targets,cover:hair?null:this.coverage(targets,closed)}})()}
 // vertex tubuh yang tertutup garmen (untuk disembunyikan supaya kulit tidak menembus baju)
 coverage(targets,closed,R=.03){const n=this.T[BODY].n,c=new Uint8Array(n),B=this.restBody(),H=new Map(),K=(x,y,z)=>(x+99)*4e4+(y+99)*200+z+99,f=v=>Math.floor(v/R);let top=0
  for(const t of targets)for(const[pi,{base:p}]of t.parts.entries())if(!(t.meshes[pi].material.alphaTest>0))for(let i=0;i<p.length;i+=3){if(p[i+1]>top)top=p[i+1];const k=K(f(p[i]),f(p[i+1]),f(p[i+2]));let a=H.get(k);if(!a)H.set(k,a=[]);a.push(p[i],p[i+1],p[i+2])}
  for(let q=0;q<n;q++){const x=B[q*3],y=B[q*3+1],z=B[q*3+2],X=f(x),Y=f(y),Z=f(z);s:for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)for(let k=-1;k<2;k++){const a=H.get(K(X+i,Y+j,Z+k));if(a)for(let m=0;m<a.length;m+=3)if((a[m]-x)**2+(a[m+1]-y)**2+(a[m+2]-z)**2<R*R){c[q]=1;break s}}}
  // mundur sejauh R dari tepi baju supaya tidak ada lubang di kerah/lengan
  for(let r=0;r<3;r++){const e=c.slice();for(const{vid,index:I}of this.bodyTri)for(let t=0;t<I.length;t+=3){const a=vid[I[t]],b=vid[I[t+1]],d=vid[I[t+2]];if(!(c[a]&&c[b]&&c[d]))e[a]=e[b]=e[d]=0}c.set(e)}
  if(closed){const cut=Math.min(.22,top-.03);for(let i=0;i<n;i++)if(B[i*3+1]<cut)c[i]=1}return c}
 restBody(){if(this._rb)return this._rb;const r=new Float32Array(this.T[BODY].n*3);for(const{vid,base}of this.bodyTri)for(let i=0;i<vid.length;i++)for(let a=0;a<3;a++)r[vid[i]*3+a]=base[i*3+a];return this._rb=r}
 applyMask(active,under=[]){const n=this.T[BODY].n,c=new Uint8Array(n);for(const it of active)if(it.cover)for(let i=0;i<n;i++)c[i]|=it.cover[i]
  const cut=(t,hid)=>{for(const{g,vid,index:I}of t.parts){const out=[];for(let i=0;i<I.length;i+=3)if(!(hid(vid[I[i]])&&hid(vid[I[i+1]])&&hid(vid[I[i+2]])))out.push(I[i],I[i+1],I[i+2]);g.setIndex(out)}}
  this._uc||={};const b=c.slice();for(const u of under){const m=this._uc[u]||=this.coverage([this.T[u]],false,.012);for(let i=0;i<n;i++)b[i]|=m[i]}cut(this.T[BODY],v=>b[v]);for(const u of['under_top','under_short']){const{idx,k}=this.T[u].f;cut(this.T[u],v=>{for(let j=0;j<k;j++)if(!c[idx[v*k+j]])return false;return true})}}
 async apply(st){const seq=this.seq=(this.seq||0)+1;this.st=st;const want=SLOTS.map(s=>[s,st[s]]).filter(x=>x[1]&&x[1]!=='none');if(st.wear==='under')for(const s of['dress','top','bottom','skirt','shoes']){const i=want.findIndex(x=>x[0]===s);if(i>=0)want.splice(i,1)}
  if(st.dress!=='none')for(const s of['top','bottom','skirt']){const i=want.findIndex(x=>x[0]===s);if(i>=0)want.splice(i,1)}
  if(['set_freya','set_bunny'].includes(st.dress)){const x=want.find(x=>x[0]==='shoes');if(x&&x[1]==='boots_thigh')x[1]='shoes_rainy'} // stoking + boots paha saling menembus
  let got=await Promise.all(want.map(async([s,id])=>[s,await this.ensure(id)]));if(seq!==this.seq)return
  if(got.some(x=>x[0]==='dress'&&x[1].closed))got=got.filter(x=>x[0]!=='shoes') // set sudah punya sepatu
  const act=got.map(x=>x[1]);for(const k in this.items)this.items[k].grp.visible=act.includes(this.items[k]);
  const suit=st.wear==='under'&&st.underStyle==='suit';const sh=got.find(x=>x[0]==='shoes')?.[1]||got.find(x=>x[1].closed)?.[1];this.shoeItem=sh;this.ftA=sh?sh.foot??FOOT[sh.id]??0:FOOT.none
  const on=s=>want.some(x=>x[0]===s),vis=(n,v)=>this.T[n].meshes.forEach(m=>m.visible=v);const full=['dress_leather','top_camisole'].some(x=>act.some(i=>i.id===x));vis('under_top',!suit&&!full);vis('under_short',!suit&&!act.some(i=>['pants','bottom_rainy','bottom_ranger'].includes(i.id)));vis('under_suit',suit);const ul=['under_top','under_short','under_suit'].filter(u=>this.T[u].meshes[0].visible),sig=[...got.map(x=>x[1].id),...ul].join();if(sig!==this.sig){this.sig=sig;this.applyMask(act,ul)} // dalaman hanya hilang bila tertutup penuh
  const w=morphWeights(st),b=this.T[BODY];for(const n in this.T){const t=this.T[n];if(t.f)continue;this.md.accumulate(n,w,t.delta);t.commit()}
  for(const u of['under_top','under_short','under_suit']){this.T[u].followFrom(b.delta);this.T[u].commit()}
  for(const it of act)for(const t of it.targets){t.followFrom(b.delta);t.commit()}
  this.proportions(st);this.colors(st,got)}
 proportions(st){const R=this.rest,B=this.bones,pr=BODIES[st.bodyBase]?.[2]||{},kL=1+(st.legs+(pr.legs||0))*.09,kA=1+(st.arms+(pr.arms||0))*.08,hd=1+(st.head+(pr.head||0))*.12
  for(const S of'LR'){for(const n of['Calf','ThighTwist01','ThighTwist02','KneeShareBone','Foot','CalfTwist01','CalfTwist02'])this.scaleP(`CC_Base_${S}_${n}`,kL);for(const n of['Forearm','UpperarmTwist01','UpperarmTwist02','ElbowShareBone','Hand','ForearmTwist01','ForearmTwist02'])this.scaleP(`CC_Base_${S}_${n}`,kA)}
  B.CC_Base_Head.scale.setScalar(hd);this.pose();this.root.scale.setScalar(1);this.root.position.y=0;this.root.updateMatrixWorld(true)
  let lo=9;const v=V(),shoes=this.shoeItem?.targets.flatMap(t=>t.parts)||this.bodyTri.filter(p=>p.m.material===this.skin.Std_Skin_Leg);for(const{m}of shoes){const a=m.geometry.attributes.position;for(let i=0;i<a.count;i+=2){if(a.getY(i)>.25)continue;m.getVertexPosition(i,v);v.applyMatrix4(m.matrixWorld);lo=Math.min(lo,v.y)}}
  const top=this.bones.CC_Base_Head.getWorldPosition(v).y+.18*hd,k=st.height/100/(top-lo);this.root.scale.setScalar(k);this.ground=-lo*k;this.root.position.y=this.ground;this.root.updateMatrixWorld(true)}
 scaleP(n,k){if(this.bones[n])this.bones[n].position.copy(this.rest[n].p).multiplyScalar(k)}
 rot(n,x,y,z){const b=this.bones[n],r=this.rest[n];if(!b)return;const q=new THREE.Quaternion().setFromEuler(new THREE.Euler(x,y,z)),i=r.pw.clone().invert();b.quaternion.copy(i.multiply(q).multiply(r.pw)).multiply(r.q)}
 // pose diam prosedural (sumbu dunia karakter: X kanan-layar, Y atas, Z depan)
 pose(){const t=this.t,br=Math.sin(t*1.5),sw=Math.sin(t*.55),st=this.st||{},L=this.lookS
  this.rot('CC_Base_Waist',0,0,sw*.012);this.rot('CC_Base_Spine01',br*.006,0,-sw*.010);this.rot('CC_Base_Spine02',-br*.012,0,-sw*.008)
  for(const[S,q]of[['L',1],['R',-1]]){this.rot(`CC_Base_${S}_Clavicle`,0,0,q*(br*.008-.03));this.rot(`CC_Base_${S}_Upperarm`,.06,0,-q*(.80+br*.006));this.rot(`CC_Base_${S}_Forearm`,-.16,-q*.22,-q*.05);this.rot(`CC_Base_${S}_Hand`,0,0,q*.05)
   for(const f of['Index','Mid','Ring','Pinky'])for(const j of[1,2,3])this.rot(`CC_Base_${S}_${f}${j}`,0,0,-q*(.10+.05*j+(f==='Pinky'?.08:f==='Ring'?.05:0)))
   const ft=this.ftA??0;this.rot(`CC_Base_${S}_Foot`,-ft,0,0);this.rot(`CC_Base_${S}_ToeBase`,ft*.75,0,0)}
  this.rot('CC_Base_NeckTwist01',-L.y*.10,L.x*.16,0);this.rot('CC_Base_Head',-L.y*.14,L.x*.22,sw*.012)
  for(const S of'LR')this.rot(`CC_Base_${S}_Eye`,-L.y*.12,L.x*.20,0)}
 colors(st,got){const u=this.skin.u,C=(x,h)=>x.value.set(h);C(u.uTint,st.skin);const w=st.skinS*.06;u.uTint.value.r*=1+w;u.uTint.value.b*=1-w;C(u.uLipC,st.lipC);C(u.uShC,st.shC);C(u.uBlC,st.blC);C(u.uBrC,st.browC);u.uMk.value.set(st.lipI,st.shI,st.blI,st.lnI);u.uBr.value=st.browI;u.uGloss.value=st.skinG;u.uLipG.value=st.lipG;u.uScalp.value=st.hair==='none'?0:1;C(u.uHairC,st.hairC)
  for(const k in this.skin)if(k!=='u')this.skin[k].normalScale.setScalar(st.skinD);M.G.uToon.value=st.toon
  for(const[m,h]of[[this.eyeL,st.irisL],[this.eyeR,st.irisR]]){C(m.u.uIris,h);m.u.uS.value=st.irisS;m.u.uP.value=st.pupil;m.u.uA.value=st.irisA}this.under.color.set(st.underC)
  for(const[s,it]of got)for(const m of it.mats)if(m.u){C(m.u.uRoot,st.hairC);C(m.u.uTip,st.hairT);m.u.uSh.value=st.hairG}else m.color.set(st[s+'C']||'#ffffff')}
 setExpression(e){this.expr=e||{}}
 update(dt){this.t+=dt;M.G.uTime.value=this.t;this.lookS.lerp(this.look,1-Math.exp(-dt*5));if(!this.st)return;this.pose()
  let bl=0;const d=this.t-this.blinkAt;if(d>0){bl=d<.07?d/.07:d<.11?1:Math.max(0,1-(d-.11)/.12);if(d>.25)this.blinkAt=this.t+2+Math.random()*4}
  const mouth=this.voice?.mouthLevel(dt);
  const amp=1.22+Math.max(0,this.st.eyeS)*.35+Math.max(0,this.st.eyeH)*.2+Math.max(0,this.st.stylize)*.12;for(const m of this.exprMeshes)for(const k in m.morphTargetDictionary){const i=m.morphTargetDictionary[k],isB=k==='blink_l'||k==='blink_r',w=(this.expr[k]||0)+(isB?bl:0)+(mouth?.[k]||0);m.morphTargetInfluences[i]=isB?Math.min(1,w)*amp:Math.min(1.25,w)}}
}
