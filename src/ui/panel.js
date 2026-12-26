import {SCHEMA,randomize,DEFAULTS,FACE_LOOK} from '../core/schema.js'
const h=(t,a={},...k)=>{const e=document.createElement(t);for(const n in a)n.startsWith('on')?e.addEventListener(n.slice(2),a[n]):n==='class'?e.className=a[n]:e.setAttribute(n,a[n]);e.append(...k);return e}
export function buildUI(store,{onTab,onShot,onAction,toast}){const nav=document.querySelector('#nav'),panel=document.querySelector('#panel'),bar=document.querySelector('#bar');let sync=[]
 const open=id=>{const tab=SCHEMA.find(t=>t.id===id);nav.querySelectorAll('button').forEach(b=>b.setAttribute('aria-selected',b.dataset.id===id));panel.replaceChildren();panel.scrollTop=0;sync=[]
  for(const g of tab.groups){const box=h('section',{},h('h2',{},g.label));for(const i of g.items)box.append(control(i));panel.append(box)}sync.forEach(f=>f(store.s));onTab(tab)}
 const control=i=>{const id='c-'+i.id
  if(i.type==='action')return h('div',{class:'row'},h('button',{class:'opt',onclick:()=>onAction?.(i.id,store.s)},i.label))
  if(i.type==='slider'){const r=h('input',{type:'range',id,min:i.min,max:i.max,step:(i.max-i.min)/200}),v=h('output',{for:id});let drag=false
   r.addEventListener('input',()=>{store.set({[i.id]:+r.value},!drag);drag=true});r.addEventListener('change',()=>drag=false);const row=h('div',{class:'row'},h('label',{for:id},i.label),v,r);row.addEventListener('dblclick',()=>store.set({[i.id]:i.def}))
   sync.push(s=>{if(+r.value!==s[i.id])r.value=s[i.id];r.style.setProperty('--p',(s[i.id]-i.min)/(i.max-i.min)*100+'%');v.textContent=i.id==='voicePitch'?((s[i.id]>0?'+':'')+s[i.id].toFixed(1)):i.id==='voiceSpeed'?s[i.id].toFixed(2)+'x':i.max>10?Math.round(s[i.id]):i.min<0?Math.round(s[i.id]*100):Math.round((s[i.id]-i.min)/(i.max-i.min)*100)});return row}
  if(i.type==='color'){const pick=h('input',{type:'color',id,'aria-label':i.label+' bebas'});let drag=false;pick.addEventListener('input',()=>{store.set({[i.id]:pick.value},!drag);drag=true});pick.addEventListener('change',()=>drag=false)
   const sw=i.swatches.map(c=>h('button',{class:'sw',style:'--c:'+c,'aria-label':i.label+' '+c,onclick:()=>store.set({[i.id]:c})}));sync.push(s=>{pick.value=s[i.id];sw.forEach((b,n)=>b.setAttribute('aria-pressed',i.swatches[n]===s[i.id]))});return h('div',{class:'row color'},h('label',{for:id},i.label),h('div',{class:'sws'},...sw,pick))}
  const bs=i.options.map(([v,l])=>h('button',{class:'opt',onclick:()=>{store.set({[i.id]:v,...(i.id==='faceA'?FACE_LOOK[v]:{}),...(i.id==='dress'||v==='none'||!['top','bottom','skirt'].includes(i.id)?{}:{dress:'none'}),...(['dress','top','bottom','skirt','shoes'].includes(i.id)?{wear:'clothes'}:{})});if(i.id==='voice')onAction?.('voice1',store.s)}},l));sync.push(s=>bs.forEach((b,n)=>b.setAttribute('aria-pressed',i.options[n][0]===s[i.id])));return h('div',{class:'row'},h('span',{class:'lab'},i.label),h('div',{class:'opts'},...bs))}
 for(const t of SCHEMA)nav.append(h('button',{role:'tab','data-id':t.id,onclick:()=>open(t.id)},t.label))
 const file=h('input',{type:'file',accept:'.json',hidden:''});file.addEventListener('change',async()=>{try{store.replace(JSON.parse(await file.files[0].text()));toast('Karakter dimuat')}catch{toast('File tidak bisa dibaca. Pilih file .json hasil ekspor game ini.')}file.value=''})
 const dl=(b,n)=>{const a=h('a',{href:URL.createObjectURL(b),download:n});a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)}
 const B=(l,f,c='')=>h('button',{onclick:f,class:c},l)
 bar.append(B('Urungkan',()=>store.undo()),B('Ulangi',()=>store.redo()),B('Acak',()=>store.replace(randomize(store.s))),B('Reset',()=>store.replace(DEFAULTS)),B('Buka file',()=>file.click()),B('Simpan file',()=>dl(new Blob([JSON.stringify(store.s,null,1)],{type:'application/json'}),'karakter.json')),B('Foto',async()=>dl(await onShot(),'karakter.png'),'pri'),file)
 addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key==='z'){e.preventDefault();e.shiftKey?store.redo():store.undo()}})
 store.on(s=>sync.forEach(f=>f(s)));return{open}}
