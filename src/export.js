// Ekspor karakter -> GLB siap Blender/Unity/Mixamo: bentuk, proporsi, dan pose dipanggang ke rest pose; warna shader dipanggang ke tekstur.
import * as THREE from 'three'
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js'
import {pending} from './core/materials.js'
const M4=()=>new THREE.Matrix4(),V3=()=>new THREE.Vector3()
// ---- tekstur: jalankan potongan warna shader yang sama di ruang UV
const quad=new THREE.PlaneGeometry(2,2)
function bake(r,m,size,mesh,srgbOut=true){const u={map:{value:m.map},base:{value:m.color},hasMap:{value:m.map?1:0}};let color='',pars='';if(m.bake){Object.assign(u,m.bake.extra);color=m.bake.color;pars=m.bake.pars}
 const hair=pars.includes('varying float vH;');pars=pars.replace('varying float vH;','')
 const frag=`uniform sampler2D map;uniform vec3 base;uniform float hasMap;varying vec2 vMapUv;varying float vH;${pars}
  void main(){vec4 diffuseColor=vec4(base,1.);if(hasMap>.5)diffuseColor*=texture2D(map,vMapUv);float hl=0.;${color.replace(/float hl=/g,'hl=')}
  vec3 c=clamp(diffuseColor.rgb,0.,1.);c=mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));gl_FragColor=vec4(c,${m.map&&(hair||m.alphaTest||m.transparent)?'diffuseColor.a':'1.'});}`
 const mk=vert=>new THREE.ShaderMaterial({uniforms:u,vertexShader:`varying vec2 vMapUv;varying float vH;${vert}`,fragmentShader:frag,side:THREE.DoubleSide,depthTest:false,depthWrite:false,blending:THREE.NoBlending})
 const rt=new THREE.WebGLRenderTarget(size,size,{depthBuffer:false}),sc=new THREE.Scene(),cam=new THREE.Camera(),old=r.getRenderTarget(),oc=r.getClearColor(new THREE.Color()),oa=r.getClearAlpha(),sh=r.shadowMap.autoUpdate
 const q=new THREE.Mesh(quad,mk('void main(){vMapUv=uv;vH=1.45;gl_Position=vec4(position.xy,0.,1.);}'));q.frustumCulled=false;sc.add(q)
 if(hair&&mesh){const g=new THREE.Mesh(mesh.geometry,mk('void main(){vMapUv=uv;vH=position.y;gl_Position=vec4(fract(uv)*2.-1.,0.,1.);}'));g.frustumCulled=false;g.renderOrder=1;sc.add(g)}
 r.setRenderTarget(rt);r.setClearColor(0,0);r.clear();r.render(sc,cam);const px=new Uint8Array(size*size*4);r.readRenderTargetPixels(rt,0,0,size,size,px);r.setRenderTarget(old);r.setClearColor(oc,oa);rt.dispose()
 const cv=document.createElement('canvas');cv.width=cv.height=size;cv.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(px.buffer),size,size),0,0);const t=new THREE.CanvasTexture(cv);t.flipY=false;t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;return t}
// ---- pose T: lengan & kaki lurus dari arah tulang sebenarnya, jadi berlaku untuk semua proporsi
export function tPose(ch){const B=ch.bones,W=n=>B[n].getWorldPosition(V3()),aim=(a,b,dir)=>{ch.root.updateMatrixWorld(true);const d=W(b).sub(W(a)).normalize(),q=new THREE.Quaternion().setFromUnitVectors(d,dir),bone=B[a],pw=bone.parent.getWorldQuaternion(new THREE.Quaternion()),w=bone.getWorldQuaternion(new THREE.Quaternion());bone.quaternion.copy(pw.invert().multiply(q.multiply(w)))}
 for(const n in B)B[n].quaternion.copy(ch.rest[n].q)
 for(const[S,x]of[['L',1],['R',-1]]){const X=new THREE.Vector3(x,0,0),D=new THREE.Vector3(0,-1,0);aim(`CC_Base_${S}_Upperarm`,`CC_Base_${S}_Forearm`,X);aim(`CC_Base_${S}_Forearm`,`CC_Base_${S}_Hand`,X);if(B[`CC_Base_${S}_Mid1`])aim(`CC_Base_${S}_Hand`,`CC_Base_${S}_Mid1`,X)
  aim(`CC_Base_${S}_Thigh`,`CC_Base_${S}_Calf`,new THREE.Vector3(x*.06,-1,0).normalize());aim(`CC_Base_${S}_Calf`,`CC_Base_${S}_Foot`,D)}
 for(const S of'LR'){const ft=ch.ftA??0;ch.rot(`CC_Base_${S}_Foot`,-ft,0,0);ch.rot(`CC_Base_${S}_ToeBase`,ft*.75,0,0)}ch.root.updateMatrixWorld(true)}
export async function exportGLB(ch,stage,{pose='t',name='karakter'}={}){const r=stage.r,ex=ch.expr;ch.frozen=true
 try{ch.setExpression({});ch.blinkAt=1e9;if(pose==='t')tPose(ch);else{ch.pose();ch.root.updateMatrixWorld(true)}await Promise.all(pending)
  const src=[];ch.root.traverseVisible(o=>{if(o.isSkinnedMesh&&o.geometry.index?.count&&!o.userData.soft)src.push(o)})
  // kerangka baru: posisi & arah sama dengan pose sekarang, skala 1
  const old=ch.skeleton.bones,used=new Set(old),nb=new Map(),rootB=[];for(const b of old){const n=new THREE.Bone();n.name=b.name;nb.set(b,n)}
  const world=new Map(old.map(b=>[b,M4().compose(b.getWorldPosition(V3()),b.getWorldQuaternion(new THREE.Quaternion()),new THREE.Vector3(1,1,1))]))
  let floor=1e9;const out=new THREE.Group();out.name=name;for(const b of old){let p=b.parent;while(p&&!used.has(p))p=p.parent;const n=nb.get(b),m=p?world.get(p).clone().invert().multiply(world.get(b)):world.get(b).clone();m.decompose(n.position,n.quaternion,n.scale);n.scale.set(1,1,1);p?nb.get(p).add(n):rootB.push(n)}
  rootB.forEach(b=>out.add(b));const bones=old.map(b=>nb.get(b)),skel=new THREE.Skeleton(bones,old.map(b=>world.get(b).clone().invert())),idx=new Map(old.map((b,i)=>[b,i]))
  const texC=new Map(),baked=(m,mesh)=>{if(texC.has(m))return texC.get(m);const w=m.map?.image?.width||0,size=m.map?(w>=2048?2048:1024):0,o=new THREE.MeshStandardMaterial({name:m.name||mesh.name,roughness:m.roughness??.6,metalness:0,side:m.side});if(size||m.bake?.color)o.map=bake(r,m,size||256,mesh);else o.color.copy(m.color);if(m.normalMap){o.normalMap=m.normalMap;o.normalScale.copy(m.normalScale)}if(m.alphaTest||m.transparent){o.alphaTest=m.transparent&&m.alphaTest<.2?.2:m.alphaTest||.3}texC.set(m,o);return o}
  const A=M4(),B=M4(),S=M4(),v=V3(),n3=new THREE.Matrix3()
  for(const o of src){const g=o.geometry,sk=o.skeleton,P=g.attributes.position,N=g.attributes.normal,I=g.attributes.skinIndex,Wt=g.attributes.skinWeight,ix=g.index.array,map=new Int32Array(P.count).fill(-1),keep=[];for(const i of ix)if(map[i]<0){map[i]=keep.length;keep.push(i)}
   const bm=sk.bones.map((b,i)=>M4().multiplyMatrices(b.matrixWorld,sk.boneInverses[i])),K=keep.length,p=new Float32Array(K*3),nr=new Float32Array(K*3),uv=new Float32Array(K*2),si=new Uint16Array(K*4),sw=new Float32Array(K*4),mk=Object.keys(o.morphTargetDictionary||{}),md=mk.map(()=>new Float32Array(K*3)),ma=mk.map(k=>g.morphAttributes.position[o.morphTargetDictionary[k]])
   for(let q=0;q<K;q++){const i=keep[q];S.elements.fill(0);let tot=0;for(let j=0;j<4;j++)tot+=Wt.getComponent(i,j);tot=tot||1;for(let j=0;j<4;j++){const w=Wt.getComponent(i,j)/tot,b=I.getComponent(i,j);sw[q*4+j]=w;si[q*4+j]=w?idx.get(sk.bones[b])??0:0;if(w)for(let e=0;e<16;e++)S.elements[e]+=bm[b].elements[e]*w}
    S.multiply(o.bindMatrix);v.fromBufferAttribute(P,i).applyMatrix4(S);p[q*3]=v.x;p[q*3+1]=v.y;p[q*3+2]=v.z;if(v.y<floor)floor=v.y;n3.setFromMatrix4(S);v.fromBufferAttribute(N,i).applyMatrix3(n3).normalize();nr[q*3]=v.x;nr[q*3+1]=v.y;nr[q*3+2]=v.z;uv[q*2]=g.attributes.uv?.getX(i)||0;uv[q*2+1]=g.attributes.uv?.getY(i)||0
    ma.forEach((a,k)=>{v.fromBufferAttribute(a,i).applyMatrix3(n3);md[k][q*3]=v.x;md[k][q*3+1]=v.y;md[k][q*3+2]=v.z})}
   const G=new THREE.BufferGeometry(),set=(k,a,n)=>G.setAttribute(k,new THREE.BufferAttribute(a,n));set('position',p,3);set('normal',nr,3);set('uv',uv,2);set('skinIndex',si,4);set('skinWeight',sw,4);G.setIndex(new THREE.BufferAttribute(new Uint32Array(Array.from(ix,i=>map[i])),1))
   if(mk.length){G.morphTargetsRelative=true;G.morphAttributes.position=md.map((d,k)=>{const a=new THREE.BufferAttribute(d,3);a.name=mk[k];return a})}
   const mm=new THREE.SkinnedMesh(G,baked(o.material,o));mm.name=(o.userData.part||o.material.name||o.name||'bagian').replace(/[^A-Za-z0-9_]/g,'_');if(mk.length){mm.updateMorphTargets();mm.morphTargetDictionary=Object.fromEntries(mk.map((k,i)=>[k,i]))}mm.bind(skel,M4());out.add(mm)}
  out.updateMatrixWorld(true);const buf=await new GLTFExporter().parseAsync(out,{binary:true,onlyVisible:false,maxTextureSize:2048});texC.forEach(m=>{m.map?.dispose();m.dispose()});return new Blob([buf],{type:'model/gltf-binary'})}
 finally{ch.frozen=false;ch.setExpression(ex);ch.blinkAt=ch.t+2;ch.pose()}}
