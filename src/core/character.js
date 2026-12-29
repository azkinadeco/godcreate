import * as THREE from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MorphData,MorphTarget} from './morph.js'
import {morphWeights,BODIES} from './schema.js'
import {RACES} from './races.js'
import * as M from './materials.js'
const A='assets/',gl=new GLTFLoader(),BODY='wild_CC_Base_Body',V=()=>new THREE.Vector3()
const SLOTS=['hair','bang','dress','top','bottom','skirt','sock','shoes','hat','acc','back','kalung','sarung','bh','cd'],BAJU=['dress','top','bottom','skirt','sock','shoes','hat','kalung','sarung']
// Urutan lapisan, dalam -> luar. Bila dua baju bertumpuk, yang dalam dirapatkan di bawah yang luar lalu disembunyikan.
const LONGGAR=new Set(['top_rainy','top_sweater','top_raglan','top_white','top_rose','top_tee','top_tank']),RANK=(slot,id)=>slot==='sock'?0:slot==='bh'||slot==='cd'?.3:slot==='top'?(LONGGAR.has(id)?3:1):slot==='bottom'?2:slot==='dress'?2.5:slot==='shoes'?4:slot==='skirt'?5:-1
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
    const hm=mn.match(/^hair_([a-z]+\d*)_(\d)$/);const ft=this.md.j.fit[mn];o.material=ft?M.makeCloth(ft.color||null,{normal:ft.normal,alpha:ft.alpha,rgb:ft.rgb,renda:ft.alpha}):hm?M.makeHair(mn,HI[hm[1]][hm[2]].toFixed(4)):hair?M.makeHair(key+'__color',id==='hair_braid'?'.02':'.09'):M.makeCloth(key+'__color',{normal:ch.includes('normal')&&key+'__normal',alpha:ch.includes('alpha'),renda:id==='heels'});mats.push(o.material)
    o.bind(new THREE.Skeleton(o.skeleton.bones.map(b=>this.bones[b.name]),o.skeleton.boneInverses),o.bindMatrix);o.frustumCulled=false;o.castShadow=o.receiveShadow=true;(by[src]||=[]).push(o);if(o.material.soft){const h=new THREE.SkinnedMesh(o.geometry,o.material.soft);h.bind(o.skeleton,o.bindMatrix);h.frustumCulled=false;h.renderOrder=2;h.userData.soft=true;soft.push(h)}}
   await this.md.siapkan(Object.keys(by));const targets=Object.keys(by).map(n=>new MorphTarget(n,by[n],this.md,{recalc:!hair}));const closed=CLOSED.has(id)||!hair&&targets.some(t=>t.parts.some(({base})=>{for(let i=0;i<base.length;i+=3)if(base[i+1]<.09&&base[i+2]>.05)return true}));for(const o of[...list,...soft])grp.add(o);this.root.add(grp);await Promise.all(M.pending)
   const fm=this.md.j.fitMeta[id],baju=!hair&&!/^(hat|acc|mask|neck)_/.test(id),hh=baju?this.heights({targets},true):null,hs=baju&&(mats.some(m=>m.renda))?this.heights({targets}):hh;return this.items[id]={id,H:hh?.H,Hs:hs?.H,Hx:hh?.Hx,closed,foot:closed?(fm?.foot??FOOT[id]):null,grp,mats,targets,cover:baju?this.coverage(targets,closed,.03,hs.H,id):null}})()}
 // vertex tubuh yang tertutup garmen (untuk disembunyikan supaya kulit tidak menembus baju)
 samples(targets,all=false){const o=[];for(const t of targets)for(const[pi,{base:p,index:I}]of t.parts.entries()){if(!all&&t.meshes[pi].material.renda)continue;for(let i=0;i<p.length;i++)o.push(p[i]);for(let q=0;q<I.length;q+=3){const a=I[q]*3,b=I[q+1]*3,c=I[q+2]*3,D=(u,v)=>Math.hypot(p[u]-p[v],p[u+1]-p[v+1],p[u+2]-p[v+2]),m=Math.min(7,Math.ceil(Math.max(D(a,b),D(b,c),D(c,a))/.013));if(m<2)continue;for(let i=0;i<=m;i++)for(let j=0;j<=m-i;j++){const u=i/m,v=j/m,w=1-u-v;if(u===1||v===1||w===1)continue;for(let e=0;e<3;e++)o.push(p[a+e]*u+p[b+e]*v+p[c+e]*w)}}}return o}
 erode(c,n=1){for(let r=0;r<n;r++){const e=c.slice();for(const{vid,index:I}of this.bodyTri)for(let t=0;t<I.length;t+=3){const a=vid[I[t]],b=vid[I[t+1]],d=vid[I[t+2]];if(!(c[a]&&c[b]&&c[d]))e[a]=e[b]=e[d]=0}c.set(e)}return c}
 coverage(targets,closed,R=.03,H=null,id=''){const n=this.T[BODY].n,c=new Uint8Array(n),B=this.restBody(),H_=new Map(),K=(x,y,z)=>(x+99)*4e4+(y+99)*200+z+99,f=v=>Math.floor(v/R);let top=0;const sp=this.samples(targets,id.startsWith('shoes_'));for(let i=0;i<sp.length;i+=3){if(sp[i+1]>top)top=sp[i+1];const k=K(f(sp[i]),f(sp[i+1]),f(sp[i+2]));let a=H_.get(k);if(!a)H_.set(k,a=[]);a.push(sp[i],sp[i+1],sp[i+2])}
  for(let q=0;q<n;q++){if(H&&H[q]===H[q]){c[q]=1;continue}const x=B[q*3],y=B[q*3+1],z=B[q*3+2],X=f(x),Y=f(y),Z=f(z);s:for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)for(let k=-1;k<2;k++){const a=H_.get(K(X+i,Y+j,Z+k));if(a)for(let m=0;m<a.length;m+=3)if((a[m]-x)**2+(a[m+1]-y)**2+(a[m+2]-z)**2<R*R){c[q]=1;break s}}}
  // mundur sejauh R dari tepi baju supaya tidak ada lubang di kerah/lengan
  for(let r=0;r<3;r++){const e=c.slice();for(const{vid,index:I}of this.bodyTri)for(let t=0;t<I.length;t+=3){const a=vid[I[t]],b=vid[I[t+1]],d=vid[I[t+2]];if(!(c[a]&&c[b]&&c[d]))e[a]=e[b]=e[d]=0}c.set(e)}
  if(closed){const cut=Math.min(.22,top-.03);for(let i=0;i<n;i++)if(B[i*3+1]<cut)c[i]=1}
  for(let i=0;i<n;i++)if(B[i*3+1]>1.57||B[i*3+1]>1.5&&B[i*3+2]>.04)c[i]=0 // dagu & wajah tidak pernah disembunyikan kerah
  if(id==='set_nier')for(let i=0;i<n;i++)if(B[i*3+1]>1.17&&B[i*3+1]<1.43&&B[i*3+2]>0&&Math.abs(B[i*3])<.13)c[i]=0 // renda dada berlubang: kulit tetap ada di baliknya
  return c}
 // ---- lapisan: rapatkan baju dalam di bawah baju luar (jarak diukur sepanjang normal kulit), potong bagian yang tertutup penuh
 bodyNormals(){if(this._bn)return this._bn;const B=this.restBody(),N=new Float32Array(B.length);for(const{vid,index:I}of this.bodyTri)for(let t=0;t<I.length;t+=3){const a=vid[I[t]]*3,b=vid[I[t+1]]*3,c=vid[I[t+2]]*3,x1=B[b]-B[a],y1=B[b+1]-B[a+1],z1=B[b+2]-B[a+2],x2=B[c]-B[a],y2=B[c+1]-B[a+1],z2=B[c+2]-B[a+2],x=y1*z2-z1*y2,y=z1*x2-x1*z2,z=x1*y2-y1*x2;for(const q of[a,b,c]){N[q]+=x;N[q+1]+=y;N[q+2]+=z}}for(let i=0;i<N.length;i+=3){const l=Math.hypot(N[i],N[i+1],N[i+2])||1;N[i]/=l;N[i+1]/=l;N[i+2]/=l}return this._bn=N}
 // tinggi baju di atas tiap titik kulit (terendah), NaN bila tidak ada baju di situ
 heights(it,all=false){const B=this.restBody(),N=this.bodyNormals(),n=B.length/3,H=new Float32Array(n).fill(NaN),Hx=new Float32Array(n).fill(NaN),R=.06,f=v=>Math.floor(v/R),K=(x,y,z)=>(x+99)*4e4+(y+99)*200+z+99,G=new Map(),p=this.samples(it.targets,all);for(let i=0;i<p.length;i+=3){const k=K(f(p[i]),f(p[i+1]),f(p[i+2]));let a=G.get(k);if(!a)G.set(k,a=[]);a.push(p[i],p[i+1],p[i+2])}
  for(let q=0;q<n;q++){const x=B[q*3],y=B[q*3+1],z=B[q*3+2],nx=N[q*3],ny=N[q*3+1],nz=N[q*3+2],X=f(x),Y=f(y),Z=f(z);let h=Infinity,g=-1;const lo=y>.85&&y<1.4&&Math.abs(x)<.17?-.035:-.012;for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)for(let k=-1;k<2;k++){const a=G.get(K(X+i,Y+j,Z+k));if(a)for(let m=0;m<a.length;m+=3){const dx=a[m]-x,dy=a[m+1]-y,dz=a[m+2]-z,d=dx*nx+dy*ny+dz*nz;if(d>lo&&d<.09&&dx*dx+dy*dy+dz*dz-d*d<.000196){if(d<h)h=d;if(d>g)g=d}}}if(h<Infinity){H[q]=h;Hx[q]=g}}
  return{H,Hx}}
 temu(a,b){const c=a.temu||={};if(c[b.id]===undefined){let n=0;for(let q=0;q<a.H.length;q++)if(a.H[q]===a.H[q]&&b.H[q]===b.H[q])n++;c[b.id]=n>3}return c[b.id]} // dua baju yang tidak bertumpuk dilewati
 layers(got,ul=[]){const L=[...ul.map(u=>({s:'under',it:{targets:[this.T[u]]},k:-.5})),...got.map(([s,it])=>({s,it,k:RANK(s,it.id)}))].filter(x=>x.k>=0||x.s==='under').sort((a,b)=>a.k-b.k),B=this.restBody(),N=this.bodyNormals()
  for(const[,it]of got)for(const t of it.targets){if(t.adj){t.adj=null;t.dirtyAdj=true}if(t.cut){for(const p of t.parts)p.g.setIndex(Array.from(p.index));t.cut=false}}for(const u of['under_top','under_short','under_suit']){this.T[u].adj=null;this.T[u].cut=true}
  for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){if(!L[j].it.H)continue;if(L[i].it.H&&!this.temu(L[i].it,L[j].it))continue;const oi=L[j].it,Ho=oi.H,Hc=oi.Hc||=this.erode(Uint8Array.from(oi.Hs,v=>v===v?1:0),1),hide=L[j].s!=='skirt'&&L[i].s!=='under',kaki=L[i].s==='sock'&&L[j].s==='shoes';for(const t of L[i].it.targets){const{idx,w,k}=t.f,n=t.n,cov=new Uint8Array(n),P=new Float32Array(n*3);let any=false,hem=9;if(oi.id==='top_sweater'&&L[i].s==='bottom'){for(const u of oi.targets)for(const{base:b}of u.parts)for(let q=0;q<b.length;q+=3)if(Math.abs(b[q])<.12)hem=Math.min(hem,b[q+1]);hem+=.06}for(const{vid,base}of t.parts)for(let v=0;v<vid.length;v++)for(let a=0;a<3;a++)P[vid[v]*3+a]=base[v*3+a]
     for(let v=0;v<n;v++){let hi=0,ho=0,wo=0,nx=0,ny=0,nz=0,c=0;for(let q=0;q<k;q++){const b=idx[v*k+q],ww=w[v*k+q]/65535,X=b*3;hi+=ww*((P[v*3]-B[X])*N[X]+(P[v*3+1]-B[X+1])*N[X+1]+(P[v*3+2]-B[X+2])*N[X+2]);nx+=ww*N[X];ny+=ww*N[X+1];nz+=ww*N[X+2];if(Ho[b]===Ho[b]){ho+=ww*Ho[b];wo+=ww;if(Hc[b])c++}}if(P[v*3+1]>hem||kaki&&P[v*3+1]<.10){cov[v]=2;any=true}if(!wo)continue;ho/=wo;const m=(L[i].s==='under'?(L[j].s==='top'?Math.max(ho-.008,0):Math.max(ho-.0025,.0012)):Math.max(ho-.006,.002))-hi;if(c===k&&!cov[v])cov[v]=1;if(m<0){t.adj||=new Float32Array(n*3);const A=t.adj,u=Math.min(1,wo*1.6)*Math.max(m,-.12);A[v*3]+=nx*u;A[v*3+1]+=ny*u;A[v*3+2]+=nz*u}any=true}
     if(!any||!hide)continue;if(L[i].s!=='sock'){const lebar=v0=>{const e=cov.slice();for(const{vid,index:I}of t.parts)for(let q=0;q<I.length;q+=3){const T3=[vid[I[q]],vid[I[q+1]],vid[I[q+2]]];if(T3.some(x=>!!cov[x]===v0))for(const x of T3)e[x]=v0?1:0}cov.set(e)};lebar(true);lebar(true);lebar(false);lebar(false)} // tutup pulau kecil yang tidak terdeteksi
     for(let r=0;r<(L[i].s==='under'?3:2);r++){const e=cov.slice();for(const{vid,index:I}of t.parts)for(let q=0;q<I.length;q+=3){const a=vid[I[q]],b=vid[I[q+1]],d=vid[I[q+2]];if(!(cov[a]&&cov[b]&&cov[d]))for(const x of[a,b,d])if(e[x]<2)e[x]=0}cov.set(e)}
     for(const p of t.parts){const cur=t.cut?p.g.index.array:p.index,o=[];for(let q=0;q<cur.length;q+=3)if(!(cov[p.vid[cur[q]]]&&cov[p.vid[cur[q+1]]]&&cov[p.vid[cur[q+2]]]))o.push(cur[q],cur[q+1],cur[q+2]);p.g.setIndex(o)}t.cut=true}
   const Hi=L[i].it.H;if(Hi){const up=new Float32Array(Ho.length);for(let b=0;b<up.length;b++)if(Hi[b]===Hi[b]&&Ho[b]<.009)up[b]=Math.min(.015,.009-Ho[b])
    for(const t of oi.targets){const{idx,w,k}=t.f;for(const{vid}of t.parts)for(const v of vid){let x=0,y=0,z=0;for(let q=0;q<k;q++){const b=idx[v*k+q],u=w[v*k+q]/65535*up[b];if(u){x+=u*N[b*3];y+=u*N[b*3+1];z+=u*N[b*3+2]}}if(x||y||z){const A=t.lift||=new Float32Array(t.n*3);A[v*3]=x;A[v*3+1]=y;A[v*3+2]=z}}
     if(t.lift){const A=t.adj||=new Float32Array(t.n*3);for(let q=0;q<A.length;q++)A[q]+=t.lift[q];t.lift=null}}}}
  for(const[s,h]of got)if(s==='hair')for(const[c,it]of got)if(['dress','top','skirt'].includes(c))for(const t of h.targets){const{idx,w,k}=t.f,P=new Float32Array(t.n*3),V=new Float32Array(t.n);for(const{vid,base}of t.parts)for(let v=0;v<vid.length;v++)for(let a=0;a<3;a++)P[vid[v]*3+a]=base[v*3+a]
    for(let v=0;v<t.n;v++){const y=P[v*3+1];if(y>1.5)continue;let hi=0,ho=0,wo=0;for(let q=0;q<k;q++){const b=idx[v*k+q],ww=w[v*k+q]/65535,X=b*3;hi+=ww*((P[v*3]-B[X])*N[X]+(P[v*3+1]-B[X+1])*N[X+1]+(P[v*3+2]-B[X+2])*N[X+2]);if(it.Hx[b]===it.Hx[b]){ho+=ww*it.Hx[b];wo+=ww}}if(wo)V[v]=Math.min(.06,Math.max(0,ho/wo+.009-hi))*Math.min(1,wo*1.5)*Math.min(1,(1.5-y)/.05)}
    const E=[];for(const{vid,index:I}of t.parts)for(let q=0;q<I.length;q+=3)E.push(vid[I[q]],vid[I[q+1]],vid[I[q+2]]);for(let r=0;r<8;r++){const S=new Float32Array(t.n),C=new Uint16Array(t.n);for(let q=0;q<E.length;q+=3){const a=E[q],b=E[q+1],d=E[q+2],m=V[a]+V[b]+V[d];S[a]+=m;S[b]+=m;S[d]+=m;C[a]+=3;C[b]+=3;C[d]+=3}for(let v=0;v<t.n;v++)if(C[v])V[v]=Math.max(V[v]*.9,S[v]/C[v])}
    const A=t.adj||=new Float32Array(t.n*3);for(let v=0;v<t.n;v++)if(V[v]>1e-4){const z=P[v*3+2]>=-.01?1:-1;A[v*3+2]+=z*V[v]}}
  this.squash(got)}
 // rambut di dalam topi dirapatkan ke kepala supaya tidak menembus
 squash(got){const hat=got.find(x=>x[0]==='hat')?.[1],hair=got.filter(x=>x[0]==='hair'||x[0]==='bang');if(!hat||hat.id==='hat_band')return;const C=[0,1.63,.01],NA=40,NB=24,D=new Float32Array(NA*NB).fill(Infinity),bin=(x,y,z,r)=>[((Math.atan2(x,z)/Math.PI+1)/2*NA|0)%NA,Math.min(NB-1,Math.acos(y/r)/Math.PI*NB|0)]
  const p=this.samples(hat.targets,true);for(let i=0;i<p.length;i+=3){const x=p[i]-C[0],y=p[i+1]-C[1],z=p[i+2]-C[2],r=Math.hypot(x,y,z),[a,b]=bin(x,y,z,r);if(b<NB*.62)D[b*NA+a]=Math.min(D[b*NA+a],r)}
  const E=D.slice();for(let b=0;b<NB;b++)for(let a=0;a<NA;a++)if(D[b*NA+a]===Infinity){let m=Infinity;for(const[i,j]of[[1,0],[-1,0],[0,1],[0,-1]]){const bb=b+j;if(bb<0||bb>=NB)continue;m=Math.min(m,D[bb*NA+(a+i+NA)%NA])}E[b*NA+a]=m}
  for(const[,it]of hair)for(const t of it.targets){const A=t.adj||=new Float32Array(t.n*3);for(const{vid,base:p}of t.parts)for(let i=0;i<vid.length;i++){const x=p[i*3]-C[0],y=p[i*3+1]-C[1],z=p[i*3+2]-C[2],r=Math.hypot(x,y,z);if(r>.32)continue;const[a,b]=bin(x,y,z,r),R=E[b*NA+a];if(R<Infinity&&r>R-.008){const m=Math.max(.082,R-.008)/r-1,v=vid[i]*3;A[v]=x*m;A[v+1]=y*m;A[v+2]=z*m}}}}
 restBody(){if(this._rb)return this._rb;const r=new Float32Array(this.T[BODY].n*3);for(const{vid,base}of this.bodyTri)for(let i=0;i<vid.length;i++)for(let a=0;a<3;a++)r[vid[i]*3+a]=base[i*3+a];return this._rb=r}
 applyMask(active,under=[]){const n=this.T[BODY].n,c=new Uint8Array(n),cu=new Uint8Array(n),B=this.restBody(),sepatu=active.some(x=>/^(shoes|heels|boots)/.test(x.id));for(const it of active)if(it.cover){const kaki=sepatu&&it.id.startsWith('legs_'),tipis=/corset|freya|sport/.test(it.id);for(let i=0;i<n;i++)if(it.cover[i]&&!(kaki&&B[i*3+1]<.11)){c[i]=1;if(!tipis)cu[i]=1}}
  const cut=(t,hid)=>{for(const{g,vid,index:I}of t.parts){const out=[];for(let i=0;i<I.length;i+=3)if(!(hid(vid[I[i]])&&hid(vid[I[i+1]])&&hid(vid[I[i+2]])))out.push(I[i],I[i+1],I[i+2]);g.setIndex(out)}}
  this._uc||={};const b=c.slice();for(const u of under){const m=this._uc[u]||=this.coverage([this.T[u]],false,.012);for(let i=0;i<n;i++)b[i]|=m[i]|(u==='under_short'&&Math.abs(B[i*3])<.045&&B[i*3+1]>.915&&B[i*3+1]<1)}cut(this.T[BODY],v=>b[v]);for(const u of['under_top','under_short','under_suit']){const{idx,k}=this.T[u].f;cut(this.T[u],v=>{for(let j=0;j<k;j++)if(!cu[idx[v*k+j]])return false;return true})}}
 async apply(st){const seq=this.seq=(this.seq||0)+1;this.st=st;const want=SLOTS.map(s=>[s,st[s]]).filter(x=>x[1]&&x[1]!=='none');if(st.wear==='under')for(const s of BAJU){const i=want.findIndex(x=>x[0]===s);if(i>=0)want.splice(i,1)}
  if(st.dress!=='none')for(const s of['top','bottom','skirt']){const i=want.findIndex(x=>x[0]===s);if(i>=0)want.splice(i,1)}
  if(['set_freya','set_bunny'].includes(st.dress)){const x=want.find(x=>x[0]==='shoes');if(x&&x[1]==='boots_thigh')x[1]='shoes_rainy'} // stoking + boots paha saling menembus
  let got=await Promise.all(want.map(async([s,id])=>[s,await this.ensure(id)]));if(seq!==this.seq)return
  if(got.some(x=>x[0]==='dress'&&x[1].closed))got=got.filter(x=>x[0]!=='shoes'&&x[0]!=='sock') // set sudah punya sepatu/stoking
  const act=got.map(x=>x[1]);for(const k in this.items)this.items[k].grp.visible=act.includes(this.items[k]);
  const pria=st.sex==='m',bh=got.some(x=>x[0]==='bh'),cd=got.some(x=>x[0]==='cd'),gaya=st.underStyle,suit=!pria&&gaya==='suit'&&!bh&&!cd;const sh=got.find(x=>x[0]==='shoes')?.[1]||got.find(x=>x[1].closed)?.[1];this.shoeItem=sh;this.ftA=sh?sh.foot??FOOT[sh.id]??0:FOOT.none
  const on=s=>want.some(x=>x[0]===s),vis=(n,v)=>this.T[n].meshes.forEach(m=>m.visible=v);const full=['dress_leather','top_camisole','top_tank','top_tali','top_strap'].some(x=>act.some(i=>i.id===x));vis('under_top',!pria&&!suit&&!full&&!bh);vis('under_short',!suit&&!cd&&!got.some(x=>x[1].id==='set_renang')&&!act.some(i=>['pants','bottom_rainy','bottom_ranger','bottom_street'].includes(i.id)));vis('under_suit',suit);const ul=['under_top','under_short','under_suit'].filter(u=>this.T[u].meshes[0].visible),sig=[...got.map(x=>x[1].id),...ul].join();if(sig!==this.sig){this.sig=sig;this.applyMask(act.filter(x=>!/^(hat|acc|hair|mask|neck)_/.test(x.id)),ul);this.layers(got,ul)} // dalaman hanya hilang bila tertutup penuh
  const w=morphWeights(st),b=this.T[BODY];for(const n in this.T){const t=this.T[n];if(t.f)continue;this.md.accumulate(n,w,t.delta);t.commit()}
  for(const u of['under_top','under_short','under_suit']){this.T[u].followFrom(b.delta);this.T[u].commit()}
  for(const it of act)for(const t of it.targets){t.followFrom(b.delta);t.commit()}
  this.proportions(st);this.colors(st,got)}
 proportions(st){const R=this.rest,B=this.bones,rb=RACES[st.race]?.bone||{},b0=BODIES[st.bodyBase]?.[2]||{},pr={legs:(b0.legs||0)+(rb.legs||0),arms:(b0.arms||0)+(rb.arms||0),head:(b0.head||0)+(rb.head||0)},kL=1+(st.legs+(pr.legs||0))*.09,kS=st.sex==='m'?1.12:1,kA=1+(st.arms+(pr.arms||0))*.08,hd=1+(st.head+(pr.head||0))*.12
  for(const S of'LR'){for(const n of['Calf','ThighTwist01','ThighTwist02','KneeShareBone','Foot','CalfTwist01','CalfTwist02'])this.scaleP(`CC_Base_${S}_${n}`,kL);for(const n of['Forearm','UpperarmTwist01','UpperarmTwist02','ElbowShareBone','Hand','ForearmTwist01','ForearmTwist02'])this.scaleP(`CC_Base_${S}_${n}`,kA)}
  for(const S of'LR')this.scaleP(`CC_Base_${S}_Upperarm`,kS) // bahu pria lebih lebar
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
  for(const[m,h]of[[this.eyeL,st.irisL],[this.eyeR,st.irisR]]){C(m.u.uIris,h);m.u.uS.value=st.irisS;m.u.uP.value=st.pupil;m.u.uA.value=st.irisA;C(m.u.uScl,st.sclera);m.u.uGl.value=st.eyeGlow}M.G.uGaib.value=st.gaib;M.G.uFeet.value=this.ground||0;this.under.color.set(st.underC)
  for(const[s,it]of got)for(const m of it.mats)if(m.u){C(m.u.uRoot,st.hairC);C(m.u.uTip,st.hairT);m.u.uSh.value=st.hairG}else{m.color.set(st[s+'C']||'#ffffff');if(m.tint0)m.color.multiply(m.tint0)}}
 setExpression(e){this.expr=e||{}}
 update(dt){this.t+=dt;M.G.uTime.value=this.t;this.lookS.lerp(this.look,1-Math.exp(-dt*5));if(!this.st||this.frozen)return;this.pose()
  let bl=0;const d=this.t-this.blinkAt;if(d>0){bl=d<.07?d/.07:d<.11?1:Math.max(0,1-(d-.11)/.12);if(d>.25)this.blinkAt=this.t+2+Math.random()*4}
  const mouth=this.voice?.mouthLevel(dt);
  const amp=1.22+Math.max(0,this.st.eyeS)*.35+Math.max(0,this.st.eyeH)*.2+Math.max(0,this.st.stylize)*.12;for(const m of this.exprMeshes)for(const k in m.morphTargetDictionary){const i=m.morphTargetDictionary[k],isB=k==='blink_l'||k==='blink_r',w=(this.expr[k]||0)+(isB?bl:0)+(mouth?.[k]||0);m.morphTargetInfluences[i]=isB?Math.min(1,w)*amp:Math.min(1.25,w)}}
}
