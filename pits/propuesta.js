// Prototipo de contraste. Solo geometría de la imagen, sin modelo entrenado.
function proponer(img){
 const scale=Math.min(1,256/Math.max(img.width,img.height))
 const W=Math.round(img.width*scale),H=Math.round(img.height*scale),N=W*H
 if(Math.min(W,H)<60)return [[],[]]
 const base=document.createElement('canvas');base.width=W;base.height=H
 const t=base.getContext('2d');t.drawImage(img,0,0,W,H)
 const p=t.getImageData(0,0,W,H).data,L=new Uint8Array(N),hist=new Int32Array(256)
 for(let i=0;i<N;i++){L[i]=Math.round(.3*p[4*i]+.59*p[4*i+1]+.11*p[4*i+2]);hist[L[i]]++}
 function q(f){let n=0;for(let i=0;i<256;i++)if((n+=hist[i])>=f*N)return i}
 const mid=q(.5),range=q(.99)-q(.01)
 if(range<20)return [[],[]]
 const xy=(x,y)=>[Math.round(x*img.width/W),Math.round(y*img.height/H)]
 // Contraste positivo y negativo. Excluir componentes recortados y trazos estrechos.
 let best=0,region=null
 const queue=new Int32Array(N)
 for(const sign of [1,-1])for(const fraction of [.45,.65,.25]){
  const cutoff=Math.max(16,range*fraction),seen=new Uint8Array(N)
  for(let i=0;i<N;i++){
   if(seen[i]||sign*(L[i]-mid)<cutoff)continue
   let n=1,left=W,right=0,top=H,bottom=0,diff=0
   queue[0]=i;seen[i]=1
   for(let j=0;j<n;j++){
    const u=queue[j],x=u%W,y=Math.floor(u/W)
    left=Math.min(x,left);right=Math.max(x,right);top=Math.min(top,y);bottom=Math.max(bottom,y)
    diff+=sign*(L[u]-mid)
    for(const v of [u-1,u+1,u-W,u+W]){
     if(v<0||v>=N||seen[v]||Math.abs(v%W-x)>1||sign*(L[v]-mid)<cutoff)continue
     queue[n++]=v;seen[v]=1
    }
   }
   const fill=n/((right-left+1)*(bottom-top+1))
   if(n<.025*N||n>.6*N||left<2||right>=W-2||top<2||bottom>=H-2||right-left<W*.14||bottom-top<H*.14||fill<.21||fill>.97)continue
   const score=diff/Math.sqrt(n)*Math.sqrt(fill)
   if(score>best){best=score;region=queue.slice(0,n)}
  }
 }
 const mask=new Uint8Array(N)
 let G=[],D=[]
 if(region){
  for(const u of region)mask[u]=1
  // Recorrer el borde externo en orden y reducir la densidad de vértices.
  let start=region[0],edges=new Map()
  for(const u of region){
   if(!mask[u-W])edges.set(u,u+1)
   if(!mask[u+1])edges.set(u+1,u+1+W)
   if(!mask[u+W])edges.set(u+1+W,u+W)
   if(!mask[u-1])edges.set(u+W,u)
  }
  let u=start,loop=[]
  while(edges.has(u)){
   loop.push(u);const v=edges.get(u);edges.delete(u);u=v
   if(u===start)break
  }
  if(u===start&&loop.length>20){
   const count=Math.min(24,Math.floor(loop.length/5))
   for(let i=0;i<count;i++){
    const v=loop[Math.floor(i*loop.length/count)]
    G.push(xy(v%W,Math.floor(v/W)))
   }
  }
 }
 // Buscar una curva con cambios de intensidad concordantes en los dos lados.
 // No usar el borde del componente gástrico como referencia diafragmática.
 let peak=0,fit=null
 const band=Math.max(2,Math.round(H*.012)),min=Math.max(10,range*.075)
 for(let y=Math.floor(H*.2);y<H*.8;y++)for(let tilt=-3;tilt<=3;tilt++)for(let bend=-4;bend<=4;bend++){
  const curve=z=>y+H*.025*(tilt*z+bend*z*z)
  let a=0,b=0
  for(let x=Math.ceil(.06*W);x<.94*W;x+=2){
   const z=x/W*2-1
   if(Math.abs(z)<.22)continue
   const row=Math.round(curve(z)),u=row*W+x
   if(row<=band||row>=H-band-1||mask[u]||mask[u-band*W]||mask[u+band*W])continue
   const delta=(L[u+W*(band-1)]-L[u-W*band]+L[u]-L[u-W])/2
   if(Math.abs(delta)<min)continue
   const v=Math.sign(delta)*Math.min(1,Math.abs(delta)/(2*min))
   if(z<0)a+=v;else b+=v
  }
  if(a*b<=0||Math.min(Math.abs(a),Math.abs(b))<.037*W)continue
  const score=Math.abs(a+b)-.5*Math.abs(a-b)
  if(score>peak){peak=score;fit=curve}
 }
 if(fit)for(let i=0;i<=6;i++)D.push(xy(W*i/6,Math.max(0,Math.min(H,fit(i/3-1)))))
 return [G,D]
}
