// Uji HP sentuh: tegak, miring, lalu diputar. node tests/hp.mjs -> tests/shots/hp_*.jpg
import {chromium,devices} from 'playwright';import {createServer} from 'vite';import fs from 'fs'
const srv=await createServer({server:{port:0},logLevel:'error'});await srv.listen();const b=await chromium.launch(),bad=[];fs.mkdirSync('tests/shots',{recursive:true})
const ok=(c,m)=>{console.log(c?'ok   ':'GAGAL',m);c||bad.push(m)}
const c=await b.newContext({...devices['iPhone 13'],viewport:{width:390,height:844},acceptDownloads:true}),p=await c.newPage();p.on('pageerror',e=>bad.push(e.message));await p.goto(srv.resolvedUrls.local[0]);await p.waitForSelector('body[data-ready]',{timeout:60000});await p.waitForTimeout(2000)
// elemen bisa disentuh = setelah digulir, titik tengahnya ada di layar dan tidak tertutup
const hit=sel=>p.evaluate(sel=>[...document.querySelectorAll(sel)].filter(e=>{e.scrollIntoView({block:'nearest',inline:'nearest'});const r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,t=document.elementFromPoint(x,y);return!(t&&(t===e||e.contains(t)))}).map(e=>e.textContent||e.id||e.type),sel)
for(const[n,w,h]of[['tegak',390,844],['miring',844,390],['tegak_lagi',390,844],['miring_kecil',667,375],['miring_besar',932,430],['tablet',1024,768],['tegak_kecil',375,667],['miring_bilah',740,320]]){await p.setViewportSize({width:w,height:h});await p.waitForTimeout(700)
 const tabs=await p.$$eval('#nav button',l=>l.map(e=>e.dataset.id))
 for(const t of tabs){await p.evaluate(t=>__game.ui.open(t),t);const x=await hit('#panel button,#panel input');ok(!x.length,`${n} tab ${t} bisa disentuh ${x.slice(0,4)}`)}
 for(const s of['#nav button','#bar button','#cam button']){const x=await hit(s);ok(!x.length,`${n} ${s} ${x.join(',')}`)}
 ok(await p.evaluate(()=>document.querySelector('#cam').getBoundingClientRect().bottom<=document.querySelector('#stage').getBoundingClientRect().bottom),`${n} tombol kamera muat`)
 const m=await p.evaluate(()=>{const s=document.querySelector('#stage').getBoundingClientRect(),v=document.querySelector('#view');return{sw:s.width|0,sh:s.height|0,a:__game.stage.cam.aspect,buf:v.width/v.height,doc:[document.documentElement.scrollWidth,document.documentElement.scrollHeight]}})
 ok(Math.abs(m.a-m.sw/m.sh)<.03&&Math.abs(m.buf-m.sw/m.sh)<.03,`${n} tidak penyet ${JSON.stringify(m)}`);ok(m.sh>=h*.4&&m.doc[0]<=w&&m.doc[1]<=h,`${n} stage cukup besar, halaman tidak meluber`)
 await p.evaluate(()=>{__game.ui.open('face');document.querySelector('#panel').scrollTop=0;document.querySelector('#nav').scrollTo(0,0);__game.stage.moved=false;__game.stage.focus('body',__game.ch,true)});await p.waitForTimeout(500);await p.screenshot({path:`tests/shots/hp_${n}.jpg`,type:'jpeg'})}
for(const[n,w,h]of[['miring',844,390],['tegak',390,844]]){await p.setViewportSize({width:w,height:h});await p.waitForTimeout(500);const st=()=>p.evaluate(()=>({...__game.store.s}))
 await p.tap('#nav >> text=Outfit');await p.tap('.opt >> text=Camisole');await p.tap('.opt >> text="Celana cokelat"');ok((await st()).bottom==='pants',n+' ketuk outfit')
 await p.tap('#nav >> text=Wajah');const old=(await st()).jaw,r=await p.locator('#c-jaw').boundingBox()??{};await p.locator('#c-jaw').scrollIntoViewIfNeeded();const q=await p.locator('#c-jaw').boundingBox();await p.touchscreen.tap(q.x+q.width*.8,q.y+q.height/2);ok((await st()).jaw!==old,n+' ketuk slider');await p.tap('text=Urungkan');ok((await st()).jaw===old,n+' urungkan')
 await p.tap('#cam >> text=Wajah');await p.tap('text=Simpan file');ok(await p.locator('#save').isVisible(),n+' dialog simpan');const[d]=await Promise.all([p.waitForEvent('download'),p.tap('text=Data game (.json)')]);ok(d.suggestedFilename()==='karakter.json',n+' unduh json')
 await p.tap('#nav >> text=Suara');await p.tap('.opt >> text=Putar kalimat 1');await p.waitForTimeout(800);ok(await p.evaluate(()=>__game.ch.voice.playing),n+' suara')}
// tanpa AudioWorklet (HP lewat http://alamat-LAN): suara tetap jalan
ok(await p.evaluate(async()=>{const v=__game.ch.voice;v.workletOk=false;await v.play('gadis',1,{pitch:3});return v.playing&&v.active.src.buffer!==v.cache.get('id_gadis_1')}),'suara + nada tanpa AudioWorklet')
await b.close();await srv.close();if(bad.length){console.log('GAGAL',bad.length);process.exit(1)}console.log('LULUS')
