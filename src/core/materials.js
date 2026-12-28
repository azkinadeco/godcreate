import * as THREE from 'three'
const T='assets/tex/',loader=new THREE.TextureLoader(),cache={}
export const pending=[]
export function tex(n,srgb=true){if(cache[n])return cache[n];let t;pending.push(new Promise(r=>{t=loader.load(T+n+(n.includes('.')?'':'.webp'),r,undefined,()=>{console.error('Tekstur hilang: '+n);r()})}));t.flipY=false;t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;return cache[n]=t}
export const G={uToon:{value:.45},uTime:{value:0},uGaib:{value:0},uFeet:{value:0}} // dipakai bersama semua material
// Pencahayaan bersama: terminator lembut kemerahan (SSS murah) dicampur ramp anime. Jangan diganti MeshToonMaterial.
function anime(m,{sss=[.10,.10,.10],extra={},pars='',color='',rough='',rim=.25,spec=.6}={}){m.bake={extra,pars,color}
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,G,extra);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying float vWy;').replace('#include <project_vertex>','#include <project_vertex>\nvWy=(modelMatrix*vec4(transformed,1.)).y;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uToon,uGaib,uTime;varying float vWy;'+pars)
  .replace('#include <lights_physical_pars_fragment>',THREE.ShaderChunk.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;',`float rawNL=dot(geometryNormal,directLight.direction);vec3 wr=vec3(${sss.map(x=>x.toFixed(3))});vec3 soft=clamp((rawNL+wr)/(1.+wr),0.,1.);vec3 band=smoothstep(vec3(-.02)-wr*.6,vec3(.22),vec3(rawNL))*.82;vec3 irradiance=mix(soft,band,uToon)*directLight.color;`))
  .replace('#include <color_fragment>','#include <color_fragment>\n'+color).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+rough)
  .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>\nreflectedLight.directSpecular=min(reflectedLight.directSpecular,vec3(${spec.toFixed(2)}));`).replace('#include <opaque_fragment>',`float rimF=pow(1.-saturate(dot(normal,normalize(vViewPosition))),3.5);outgoingLight+=diffuseColor.rgb*rimF*${rim.toFixed(2)};outgoingLight=mix(outgoingLight,.70+.30*(1.-exp(-(outgoingLight-.70)/.30)),step(.70,outgoingLight));\nif(uGaib>.001){float fr=pow(1.-saturate(abs(dot(normal,normalize(vViewPosition)))),1.6);outgoingLight=mix(outgoingLight,outgoingLight*vec3(.72,.86,1.05)+vec3(.35,.55,.8)*fr,uGaib);float wv=.5+.5*sin(uTime*1.3+vWy*9.);float a_=1.-uGaib*(.95*(1.-smoothstep(.05,.62+.10*wv,vWy))+.12);float ds=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));if(ds>a_)discard;}\n#include <opaque_fragment>`)}
 m.customProgramCacheKey=()=>color+rough+sss+rim+spec;return m}
const col=()=>({value:new THREE.Color()}),val=v=>({value:v})
export function makeSkin(){const u={uTint:col(),uLipC:col(),uShC:col(),uBlC:col(),uBrC:col(),uMk:{value:new THREE.Vector4()},uBr:val(1),uGloss:val(.4),uLipG:val(.5),uScalp:val(1),uHairC:col(),uMask:{value:tex('mask_face.png',false)},uLiner:{value:tex('mask_liner.png',false)}}
 const make=(part,mean)=>{const head=part==='head';const m=new THREE.MeshStandardMaterial({map:tex('skin_'+part),roughness:.55})
  if(part!=='nails'){m.normalMap=tex('wild__Std_Skin_'+part[0].toUpperCase()+part.slice(1)+'__normal',false);m.normalScale.set(.35,.35)}
  return anime(m,{sss:[.34,.13,.08],rim:.35,extra:u,pars:'uniform vec3 uTint,uLipC,uShC,uBlC,uBrC;uniform vec4 uMk;uniform float uBr,uGloss,uLipG,uScalp;uniform vec3 uHairC;uniform sampler2D uMask,uLiner;'+(head?'vec4 mk;':''),
   color:`diffuseColor.rgb=uTint*pow(diffuseColor.rgb/vec3(${mean}),vec3(.75));`+(head?`mk=vec4(texture2D(uMask,vMapUv).rgb,texture2D(uLiner,vMapUv).r);vec2 q=vec2(abs(vMapUv.x-.5)-.115,vMapUv.y-.415);float bl=exp(-dot(q/vec2(.045,.030),q/vec2(.045,.030)));
   vec3 D=diffuseColor.rgb;D=mix(D,D*uBlC*1.25,bl*uMk.z);D=mix(D,uShC*mix(.5,1.,D.g),mk.b*uMk.y);D=mix(D,mix(uLipC,uLipC*D*1.6,.35),mk.r*uMk.x);D=mix(D,uBrC*.55,clamp(mk.g*uBr,0.,1.)*.92);D=mix(D,vec3(.012,.008,.01),mk.a*uMk.w);float yl=.165+.13*smoothstep(.13,.34,abs(vMapUv.x-.5));float sc=(1.-smoothstep(yl-.035,yl+.012,vMapUv.y))*uScalp;D=mix(D,uHairC*.75,sc*.93);diffuseColor.rgb=D;`:''),
   rough:`roughnessFactor=mix(.72,.38,uGloss);`+(head?`roughnessFactor=mix(roughnessFactor,mix(.6,.16,uLipG),mk.r);`:'')})}
 return{u,Std_Skin_Head:make('head','.625,.384,.284'),Std_Skin_Body:make('body','.617,.343,.242'),Std_Skin_Arm:make('arm','.617,.343,.242'),Std_Skin_Leg:make('leg','.617,.343,.242'),Std_Nails:make('nails','.617,.343,.242')}}
export function makeEye(){const u={uIris:col(),uS:val(1.2),uP:val(1),uA:val(.6),uScl:col(),uGl:val(0)}
 const m=anime(new THREE.MeshStandardMaterial({map:tex('wild__Std_Eye_L__color'),roughness:.08}),{sss:[.3,.3,.3],rim:0,spec:3,extra:u,pars:'uniform vec3 uIris;uniform float uS,uP,uA,uGl;uniform vec3 uScl;',color:`
 vec2 e=(vMapUv-.5)/uS;float r=length(e)/.128;vec3 tx=texture2D(map,.5+e).rgb;float lum=dot(tx,vec3(.3,.5,.2));
 vec3 real=uIris*(.35+lum*5.);float up=clamp(.5+e.y/.256,0.,1.);
 vec3 an=mix(uIris*.28,uIris*1.7+.05,smoothstep(.1,1.,up));an*=.85+.3*smoothstep(.55,.62,r)*(1.-smoothstep(.78,.86,r));
 vec3 ir=mix(real,an,uA);ir=mix(vec3(.006),ir,smoothstep(.34*uP,.42*uP,r));ir*=1.-.75*smoothstep(.80,.98,r);
 vec3 scl=mix(vec3(.80,.79,.80),tx*1.2,.12);scl*=uScl;scl*=mix(.62,1.,smoothstep(-.20,.06,(vMapUv.y-.5)));
 vec3 C=mix(ir,scl,smoothstep(.93,1.05,r));vec2 h1=e-vec2(-.045,-.050),h2=e-vec2(.040,.045);
 float hl=smoothstep(.030,.024,length(h1*vec2(1.,.8)))+.55*smoothstep(.015,.011,length(h2));diffuseColor.rgb=C;`})
 const f=m.onBeforeCompile;m.onBeforeCompile=s=>{f(s);s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>','float glw=uGl*(1.-smoothstep(.80,1.02,r))*smoothstep(.30*uP,.46*uP,r);outgoingLight+=uIris*glw*1.3+vec3(hl)*mix(.35,.95,uA);\n#include <opaque_fragment>')};m.u=u;return m}
export function makeLash(){return new THREE.MeshStandardMaterial({map:tex('wild__Std_Eyelash__color'),color:0x120d10,roughness:.8,transparent:true,alphaTest:.12,side:THREE.DoubleSide,depthWrite:false})}
// Dua lapis: inti padat (tulis depth) + tepi lembut transparan di atasnya. Alpha dikuatkan per mip supaya rambut tidak menipis dari jauh.
export function makeHair(name,mean){const u={uRoot:col(),uTip:col(),uSh:val(.5),uY:{value:new THREE.Vector2(1.25,1.68)}},solid=name.startsWith('grace')
 const mk=opt=>{const m=anime(new THREE.MeshStandardMaterial({map:tex(name),roughness:.5,side:THREE.DoubleSide,...opt}),{sss:[.18,.16,.16],rim:.3,spec:.3,extra:u,pars:'uniform vec3 uRoot,uTip;uniform float uSh;uniform vec2 uY;varying float vH;',color:`float hl_=dot(diffuseColor.rgb,vec3(.3,.5,.2))/(${mean}*max(.35,1.));diffuseColor.rgb=mix(uTip,uRoot,smoothstep(uY.x,uY.y,vH))*mix(.55,1.35,clamp(hl_*.6,0.,1.2));
  vec2 tz=vMapUv*vec2(textureSize(map,0));float lod=max(0.,.5*log2(max(dot(dFdx(tz),dFdx(tz)),dot(dFdy(tz),dFdy(tz)))));diffuseColor.a=clamp(diffuseColor.a*(1.35+lod*.35),0.,1.);`,rough:'roughnessFactor=mix(.75,.34,uSh);'})
 const f=m.onBeforeCompile;m.onBeforeCompile=s=>{f(s);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying float vH;').replace('#include <begin_vertex>','#include <begin_vertex>\nvH=position.y;')};m.u=u;return m}
 if(solid)return mk({});const m=mk({alphaTest:.42});m.soft=mk({transparent:true,depthWrite:false,alphaTest:.03});return m}
export const hairInfo=fetch('assets/hair.json').then(r=>r.json())
export function makeCloth(base,{normal,alpha,rgb,renda}={}){const m=new THREE.MeshStandardMaterial({map:base?tex(base):null,roughness:.62,side:THREE.DoubleSide});if(normal)m.normalMap=tex(normal,false);if(alpha)m.alphaTest=.4;m.renda=!!renda;m.tint0=new THREE.Color(...(!base&&rgb||[1,1,1]));if(!base&&Math.max(...m.tint0.toArray())<.12)m.tint0.setScalar(.8);m.color.copy(m.tint0);return anime(m,{sss:[.12,.12,.12],rim:.2,spec:.16})}
export const plain=(c,r=.5)=>anime(new THREE.MeshStandardMaterial({color:c,roughness:r}))
