import {defineConfig} from 'vite'
import {spawn} from 'child_process'
import fs from 'fs'
import os from 'os'
import path from 'path'
// POST /__blend : GLB -> .blend lewat Blender di Mac ini. Hanya dev server, hanya dari komputer ini sendiri, satu per satu.
const BL='/Applications/Blender.app/Contents/MacOS/Blender';let busy=false
const blend={name:'glb-ke-blend',configureServer(s){s.middlewares.use('/__blend',async(q,r)=>{const end=(c,m)=>{r.statusCode=c;r.setHeader('content-type','text/plain');r.end(m)},ip=q.socket.remoteAddress||'',o=q.headers.origin
  if(q.method!=='POST'||!/^(::1|(::ffff:)?127\.0\.0\.1)$/.test(ip)||(o&&new URL(o).host!==q.headers.host))return end(403,'Ditolak');if(busy)return end(429,'Masih memproses');busy=true
  const d=fs.mkdtempSync(path.join(os.tmpdir(),'godcreate-')),i=path.join(d,'a.glb'),b=path.join(d,'a.blend');try{const L=[];let n=0;for await(const c of q){n+=c.length;if(n>2e8)throw Error('Terlalu besar');L.push(c)}fs.writeFileSync(i,Buffer.concat(L))
   await new Promise((ok,no)=>{const p=spawn(BL,['-b','--factory-startup','--disable-autoexec','-P',path.resolve('tools/blender/glb_ke_blend.py'),'--',i,b]),t=setTimeout(()=>p.kill(),180000);p.on('error',no);p.on('close',c=>{clearTimeout(t);fs.existsSync(b)?ok():no(Error('Blender gagal '+c))})})
   r.setHeader('content-type','application/octet-stream');r.end(fs.readFileSync(b))}catch(e){end(500,e.message)}finally{busy=false;fs.rmSync(d,{recursive:true,force:true})}})}}
export default defineConfig({base:'./',plugins:[blend],server:{port:5179,watch:{ignored:['**/work/**','**/tools/**']}},build:{chunkSizeWarningLimit:900}})
