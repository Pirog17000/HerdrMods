// Michael Susha aka Pirog, 2026
// Moves the parts of the wall. Each has a place in every one of five forms and is
// always on its way from one to the next, every spot of the wall in its own time,
// so that no form is ever whole. The app has the same in `palindrome.rs`.
// `wall(t, u, at)` gives the table for `palindrome.hlsl`, all of it one tile.
const PARTS=@WALL@
const FORMS=5,PACE=+(q.pace||70),SPREAD=.45
const smooth=k=>{k=Math.max(0,Math.min(1,k));return k*k*(3-2*k)},mix=(a,b,k)=>a+(b-a)*k
const roll=(a,b)=>{const v=Math.sin(a*127.1+b*311.7+1.3)*43758.5453;return v-Math.floor(v)}
// The whole wall breathes: columns and rows widen and narrow, and edges that
// share a line go on sharing it. The seams stay put.
const breath=(v,t,s)=>v+smooth(v/26)*(2.6*Math.sin(v/9.5+t*.13+s)+1.7*Math.sin(v/5.3-t*.085+s*2.7)+2.2*Math.sin(t*.05+s*1.9+v/40))
// When a part is just as form `n` has it: near ones close in time.
const due=(c,n)=>{const a=c[0]/38+n*2.4,b=c[1]/27-n*1.7;return n+SPREAD*(.5+.25*(Math.sin(a+Math.sin(b*1.3))+Math.sin(b+1.1*Math.sin(a*.8))))}
// Small works are quiet for the most part, and the light on them wanders: here
// they come out, there they sink back.
const FINE=new Set([4,7,10,11,12,13,14,15,16,17,18,19])
const light=(c,t,i)=>(.42+.58*roll(i,9)**1.6)*(.32+.68*smooth(.5+.42*Math.sin(c[0]/17+1.7*Math.sin(c[1]/21+t*.031)+t*.043)+.34*Math.sin(c[1]/12-1.3*Math.sin(c[0]/26-t*.027)-t*.037)))
const middle=v=>[(v[0]+v[2])/2,(v[1]+v[3])/2]
const pack=(a,b)=>Math.round(Math.min(1,a)*4095)*4096+Math.round(Math.min(1,b)*4095)
function place(part,i,at){
  // Which two forms it is between, and how far.
  const of=n=>{const v=part.at[((n%FORMS)+FORMS)%FORMS],w=v||part.at[(((n-1)%FORMS)+FORMS)%FORMS]||part.at[(((n+1)%FORMS)+FORMS)%FORMS]||part.at.find(x=>x);return{v,c:middle(w)}}
  let n=Math.floor(at),A=of(n);if(at<due(A.c,n)){n--;A=of(n)}
  const B=of(n+1),t0=due(A.c,n),f=(at-t0)/(due(B.c,n+1)-t0)
  if(!A.v&&!B.v)return null
  // One that is not there yet, or no longer, is a drawer pushed into its edge.
  const shut=v=>{const r=[...v],k=roll(i,n)<.5,w=v[2]-v[0]>v[3]-v[1];if(w)k?r[2]=r[0]:r[0]=r[2];else k?r[3]=r[1]:r[1]=r[3];return r}
  const a=A.v||shut(B.v),b=B.v||shut(A.v),here=A.v?B.v?1:1-smooth((f-.35)/.45):smooth((f-.2)/.45)
  const box=[0,0,0,0],lies=v=>v[2]-v[0]>v[3]-v[1],turns=A.v&&B.v&&lies(a)!==lies(b)&&Math.min(a[2]-a[0],a[3]-a[1])<6
  for(const x of [0,1]){const grows=(b[x+2]-b[x])>(a[x+2]-a[x]),out=b[x]+b[x+2]>a[x]+a[x+2]
    const far=Math.max(Math.abs(b[x]-a[x]),Math.abs(b[x+2]-a[x+2]))
    // The edge ahead goes first and the other follows. A long one that turns
    // draws in to a knot and then stretches the other way.
    let[from,to]=turns?grows?[.42,1]:[0,.58]:far>30?[0,1]:roll(i,x+5)<.5?[0,.86]:[.14,1]
    // A thin one goes over whole, or it would swell on the way.
    const lag=Math.max(a[x+2]-a[x],b[x+2]-b[x])<3?0:far>30?.06:(to-from)*.28
    box[x]=mix(a[x],b[x],smooth((f-from-(out?lag:0))/(to-from-lag)))
    box[x+2]=mix(a[x+2],b[x+2],smooth((f-from-(out?0:lag))/(to-from-lag)))}
  // A label on its side is a thing of its own.
  const sort=v=>v[7]===4&&v[3]-v[1]>v[2]-v[0]?10:v[7],ka=sort(A.v||B.v),kb=sort(B.v||A.v)
  const k=smooth(f),same=ka===kb
  const sides=(v,s)=>v[6]&s?v[5]:0,edge=[1,2,4,8].map(s=>mix(sides(a,s),sides(b,s),k)*here)
  const kind=f<.5?ka:kb
  return{box,tone:Math.abs(mix(a[4],b[4],k))*here,kind,much:here*(same?1:smooth(Math.abs(2*f-1)*1.4-.3)),edge}}
function wall(t,u,at){
  const many=PARTS.length,rows=[0,many,0,0]
  PARTS.forEach((part,i)=>{const g=place(part,i,at)
    if(!g||g.tone+g.much+Math.max(...g.edge)<.002){rows.push(-99,-99,-99,-99,0,part.k.startsWith('dark')?32:0,0,0);return}
    const b=g.box,r=[0,0,0,0]
    for(const x of [0,1]){const s=x?4:0,w=b[x+2]-b[x]
      // Thin ones keep how thick they are.
      const m=breath((b[x]+b[x+2])/2,t,s),free=smooth((w-1.5)/5)
      r[x]=mix(m-w/2,breath(b[x],t,s),free);r[x+2]=Math.max(r[x],mix(m+w/2,breath(b[x+2],t,s),free))
      // What touches the seam goes past it, or its line would show there.
      r[x]-=3*smooth(1-b[x]/2.5)}
    const fine=FINE.has(g.kind)?light(middle(b),t,i):1
    rows.push(...r.map(v=>v*u),g.tone,(part.k.startsWith('dark')?32:0)+g.kind+.99*Math.min(1,g.much*fine),pack(g.edge[0],g.edge[1]),pack(g.edge[2],g.edge[3]))})
  for(let i=0;i<many+3>>2<<2;i++)rows.push(i)
  return rows}
