// Morph CPU: jumlah slider bebas tanpa membebani GPU. Delta sparse int16 -> posisi akhir + normal dihitung ulang.
export class MorphData{
 constructor(json,buf,base){this.j=json;this.buf=buf;this.base=base;this.ikut={}}
 static async load(base){const[j,b]=await Promise.all([fetch(base+'morphs.json').then(r=>r.json()),fetch(base+'morphs.bin').then(r=>r.arrayBuffer())]);return new MorphData(j,b,base)}
 // data ikut-badan milik item dimuat saat item itu dipakai
 async siapkan(names){await Promise.all(names.filter(n=>this.j.follow[n]?.sendiri&&!this.ikut[n]).map(async n=>{const r=await fetch(this.base+'ikut/'+n+'.bin');if(!r.ok)throw Error('Data '+n+' gagal dimuat');this.ikut[n]=await r.arrayBuffer()}))}
 accumulate(mesh,weights,out){out.fill(0);for(const k in weights){const w=weights[k];if(Math.abs(w)<1e-4)continue;const e=this.j.keys[k]?.[mesh];if(!e)continue
  const I=new Uint16Array(this.buf,e.idx,e.n),D=new Int16Array(this.buf,e.d,e.n*3),s=e.s*w
  for(let a=0,b=0;a<e.n;a++,b+=3){const q=I[a]*3;out[q]+=D[b]*s;out[q+1]+=D[b+1]*s;out[q+2]+=D[b+2]*s}}return out}
 follow(name){const f=this.j.follow[name],B=f?.sendiri?this.ikut[name]:this.buf;return f&&{n:f.n,k:f.k,idx:new Uint16Array(B,f.idx,f.n*f.k),w:new Uint16Array(B,f.w,f.n*f.k)}}
}
// Satu mesh asli bisa terpecah jadi beberapa primitive glTF; _vid menyatukannya kembali.
export class MorphTarget{
 constructor(name,meshes,md,{recalc=true}={}){this.name=name;this.meshes=meshes;this.recalc=recalc;let n=0
  this.parts=meshes.map(m=>{const g=m.geometry,a=g.attributes._vid,v=new Uint32Array(a.count);for(let i=0;i<a.count;i++){v[i]=Math.round(a.getX(i));n=Math.max(n,v[i]+1)}g.deleteAttribute('_vid');return{m,g,vid:v,base:g.attributes.position.array.slice(),index:g.index.array.slice()}})
  this.n=n;this.adj=null;this.delta=new Float32Array(n*3);this.pos=new Float32Array(n*3);this.nor=new Float32Array(n*3);this.f=md.follow(name)}
 followFrom(b){const{n,k,idx,w}=this.f,d=this.delta;for(let i=0,q=0;i<n;i++){let x=0,y=0,z=0;for(let j=0;j<k;j++,q++){const s=w[q]/65535,t=idx[q]*3;x+=b[t]*s;y+=b[t+1]*s;z+=b[t+2]*s}d[i*3]=x;d[i*3+1]=y;d[i*3+2]=z}}
 commit(){const{delta:d,pos:P,nor:N,adj:A}=this;for(const{g,vid,base}of this.parts){const a=g.attributes.position.array;for(let i=0;i<vid.length;i++){const q=vid[i]*3,r=i*3;P[q]=a[r]=base[r]+d[q]+(A?A[q]:0);P[q+1]=a[r+1]=base[r+1]+d[q+1]+(A?A[q+1]:0);P[q+2]=a[r+2]=base[r+2]+d[q+2]+(A?A[q+2]:0)}g.attributes.position.needsUpdate=true}
  if(!this.recalc)return;N.fill(0)
  for(const{vid,index:I}of this.parts)for(let t=0;t<I.length;t+=3){const a=vid[I[t]]*3,b=vid[I[t+1]]*3,c=vid[I[t+2]]*3,ux=P[b]-P[a],uy=P[b+1]-P[a+1],uz=P[b+2]-P[a+2],vx=P[c]-P[a],vy=P[c+1]-P[a+1],vz=P[c+2]-P[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx
   N[a]+=x;N[a+1]+=y;N[a+2]+=z;N[b]+=x;N[b+1]+=y;N[b+2]+=z;N[c]+=x;N[c+1]+=y;N[c+2]+=z}
  for(const{g,vid}of this.parts){const a=g.attributes.normal.array;for(let i=0;i<vid.length;i++){const q=vid[i]*3,l=Math.hypot(N[q],N[q+1],N[q+2])||1;a[i*3]=N[q]/l;a[i*3+1]=N[q+1]/l;a[i*3+2]=N[q+2]/l}g.attributes.normal.needsUpdate=true}}
}
