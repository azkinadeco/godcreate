import {DEFAULTS,sanitize} from './schema.js'
const KEY='god-create:v1',LIB='god-create:library'
export class Store{constructor(){this.subs=[];this.undoS=[];this.redoS=[];let r=null;try{r=JSON.parse(localStorage.getItem(KEY))}catch{}this.s=sanitize(r||DEFAULTS)}
 on(f){this.subs.push(f)}emit(){clearTimeout(this.t);this.t=setTimeout(()=>this.persist(KEY,this.s),300);this.subs.forEach(f=>f(this.s))}
 persist(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true}catch(e){console.error('Gagal menyimpan',e);return false}}
 mark(){this.undoS.push({...this.s});if(this.undoS.length>80)this.undoS.shift();this.redoS=[]}
 set(p,mark=true){if(mark)this.mark();this.s={...this.s,...p};this.emit()}
 replace(s){this.mark();this.s=sanitize(s);this.emit()}
 undo(){if(this.undoS.length){this.redoS.push(this.s);this.s=this.undoS.pop();this.emit()}}redo(){if(this.redoS.length){this.undoS.push(this.s);this.s=this.redoS.pop();this.emit()}}
 library(){try{return JSON.parse(localStorage.getItem(LIB))||[]}catch{return[]}}
 save(name){return this.persist(LIB,[{name,date:Date.now(),state:this.s},...this.library()].slice(0,60))}}
