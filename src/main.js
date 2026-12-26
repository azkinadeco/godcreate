import {Store} from './core/store.js'
import {Character} from './core/character.js'
import {pending} from './core/materials.js'
import {sanitize} from './core/schema.js'
import {Stage} from './stage.js'
import {buildUI} from './ui/panel.js'
import {VoiceEngine,VOICE_LINES} from './voice/index.js'
const $=q=>document.querySelector(q),toastE=$('#toast');let tt;const toast=m=>{toastE.textContent=m;toastE.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>toastE.classList.remove('on'),2600)}
const test=new URLSearchParams(location.search).has('test')
async function boot(){const store=new Store(),stage=new Stage($('#view'));if(test)stage.r.setClearColor(0xd9d3d6,1);const ch=await new Character().load();stage.scene.add(ch.root)
 const voice=new VoiceEngine();ch.voice=voice
 if(test)store.s=sanitize({});await ch.apply(store.s);await Promise.all(pending)
 let dirty=false,busy=false;store.on(()=>dirty=true)
 const onAction=(id,s)=>{const m=id.match(/^voice([123])$/);if(m){const idx=+m[1];voice.play(s.voice,idx,{pitch:s.voicePitch,speed:s.voiceSpeed}).catch(e=>{console.error(e);toast('Suara gagal diputar.')});toast(VOICE_LINES[s.voice]?.[idx-1]||'')}}
 const ui=buildUI(store,{onTab:t=>stage.focus(t.cam,ch),onShot:()=>stage.shot(),onAction,toast});ui.open('face');stage.focus('body',ch,true);if(!test)stage.focus('face',ch)
 const flush=async()=>{if(!dirty||busy)return;dirty=false;busy=true;try{await ch.apply(store.s)}catch(e){console.error(e);toast('Item gagal dimuat. Coba pilih lagi.')}busy=false}
 $('#view').addEventListener('pointermove',e=>{const r=e.target.getBoundingClientRect();ch.look.set((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2)})
 $('#view').addEventListener('pointerleave',()=>ch.look.set(0,0))
 let last=performance.now();const loop=n=>{const dt=Math.min(.05,(n-last)/1000);last=n;flush();ch.update(dt);stage.render(dt)}
 if(!test)stage.r.setAnimationLoop(loop)
 window.__game={store,ch,stage,ui,async snap(patch={},cam='body',expr={},yaw){store.s=sanitize({...store.s,...patch});await ch.apply(store.s);await Promise.all(pending);ch.setExpression(expr);ch.blinkAt=1e9;ch.update(0);stage.focus(cam,ch,true);if(yaw!==undefined){const t=stage.ctl.target,p=stage.cam.position,d=p.distanceTo(t);p.set(t.x+Math.sin(yaw)*d,t.y,t.z+Math.cos(yaw)*d)}stage.render(0);let geo=0;stage.scene.traverseVisible(o=>{if(o.isMesh)geo+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3});return geo}}
 $('#load').remove();document.body.dataset.ready='1'}
boot().catch(e=>{console.error(e);$('#load').textContent='Gagal memuat: '+e.message})
