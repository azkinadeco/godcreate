import {Store} from './core/store.js'
import {Character} from './core/character.js'
import {pending} from './core/materials.js'
import {sanitize,PRIA,priaState} from './core/schema.js'
import {Stage} from './stage.js'
import {buildUI} from './ui/panel.js'
import {exportGLB} from './export.js'
import {VoiceEngine,subtitle} from './voice/index.js'
const $=q=>document.querySelector(q),toastE=$('#toast');let tt;const toast=m=>{toastE.textContent=m;toastE.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>toastE.classList.remove('on'),2600)}
const test=new URLSearchParams(location.search).has('test')
async function boot(){const store=new Store(),stage=new Stage($('#view'));if(test)stage.r.setClearColor(0xd9d3d6,1);const ch=await new Character().load();stage.scene.add(ch.root)
 const voice=new VoiceEngine();ch.voice=voice
 if(test)store.s=sanitize({});await ch.apply(store.s);await Promise.all(pending)
 let dirty=false,busy=false;store.on(()=>dirty=true)
 const onAction=(id,s)=>{if(PRIA[id]){store.replace(priaState(id,s));return}const m=id.match(/^voice([123])$/);if(m){const idx=+m[1];voice.play(s.voice,idx,{pitch:s.voicePitch,speed:s.voiceSpeed,lang:s.voiceLang}).catch(e=>{console.error(e);toast('Suara gagal diputar.')});toast(subtitle(s.voice,s.voiceLang,idx))}}
 const ui=buildUI(store,{onTab:t=>{if(!stage.moved)stage.focus(t.cam,ch)},stage,focus:m=>{stage.moved=false;stage.focus(m,ch)},onExport:pose=>exportGLB(ch,stage,{pose}),onShot:()=>stage.shot(),onAction,toast});ui.open('face');stage.focus('body',ch,true);if(!test)stage.focus('face',ch)
 const flush=async()=>{if(!dirty||busy)return;dirty=false;busy=true;try{await ch.apply(store.s)}catch(e){console.error(e);toast('Item gagal dimuat. Coba pilih lagi.')}busy=false}
 $('#view').addEventListener('pointermove',e=>{if(stage.dragging||e.pointerType==='touch')return;const r=e.target.getBoundingClientRect();ch.look.set((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2)})
 $('#view').addEventListener('pointerleave',()=>ch.look.set(0,0))
 let last=performance.now();const loop=n=>{const dt=Math.min(.05,(n-last)/1000);last=n;flush();ch.update(dt);stage.render(dt)}
 if(!test)stage.r.setAnimationLoop(loop)
 if(new URLSearchParams(location.search).has('fps')){const d=document.createElement('div');d.id='fps';document.body.append(d);let n=0,t=performance.now();const k=()=>{n++;const w=performance.now();if(w-t>1000){d.textContent=Math.round(n*1000/(w-t))+' FPS';n=0;t=w}requestAnimationFrame(k)};k()}
 window.__game={store,ch,stage,ui,exportGLB:o=>exportGLB(ch,stage,o),async snap(patch={},cam='body',expr={},yaw){store.s=sanitize({...store.s,...patch});await ch.apply(store.s);await Promise.all(pending);ch.setExpression(expr);ch.blinkAt=1e9;ch.update(0);stage.focus(cam,ch,true);if(yaw!==undefined){const t=stage.ctl.target,p=stage.cam.position,d=p.distanceTo(t);p.set(t.x+Math.sin(yaw)*d,t.y,t.z+Math.cos(yaw)*d)}stage.render(0);let geo=0;stage.scene.traverseVisible(o=>{if(o.isMesh)geo+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3});return geo}}
 $('#load').remove();document.body.dataset.ready='1'}
boot().catch(e=>{console.error(e);$('#load').textContent='Gagal memuat: '+e.message})
