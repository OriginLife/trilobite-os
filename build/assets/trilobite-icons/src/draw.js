const fsn=require('fs'),{Path2D,Ctx}=require('./rec.js');
const src=fsn.readFileSync(__dirname+'/fossils.js','utf8').split('\n').slice(34,337).join('\n');
const src2=src.replace(/(  megalodon: \{[\s\S]*?\n  \} \},)/,m=>m.replace(/w \* \.75, R\)/g,'w * .75, "#6E4F30")').replace(/\.8, R\)/g,'.8, "#6E4F30")'));
if(src2===src)throw Error('no patch');
const K=new Function('Path2D',src2+';return {FOS,fossil,fs,sm,limb,leaf,both,dot,svg,A,B,C,D,E,R,PALE,CREAM}')(Path2D);
const {fossil,fs,sm,limb,leaf,both,dot,svg,A,B,C,D,E,R,PALE,CREAM}=K,TAU=Math.PI*2;
const merged=(c,ps,fill,w)=>{for(const p of ps)fs(c,p,0,w*2);for(const p of ps)fs(c,p,fill)};
const at=(c,x,y,s,rot,f)=>{c.save();c.translate(x,y);c.scale(s,s);c.rotate(rot);f();c.restore()};
function scallop(c,w,fine,c1=C,c2=A){
  const N=fine?9:5,H=[0,-26],ed=t=>{const p=(-80+160*t)*Math.PI/180;return [50*Math.sin(p),-28+66*Math.pow(Math.max(0,Math.cos(p)),.55)]};
  fs(c,svg('M-27 -40Q0 -44 27 -40L20 -20H-20Z'),B,w);
  const o=new Path2D();o.moveTo(-15,-31);o.lineTo(...ed(0));
  for(let i=0;i<N;i++){const a=ed(i/N),m=ed((i+.5)/N),b=ed((i+1)/N),k=1.1;o.quadraticCurveTo((m[0]-(a[0]+b[0])/4)*2*k-((k-1)*m[0]),((m[1]+28-(a[1]+b[1]+56)/4)*2)*1.03-28,b[0],b[1])}
  o.lineTo(15,-31);o.closePath();fs(c,o,c1);
  c.save();c.clip(o);
  for(let i=0;i<N;i++)if(i%2){const a=ed(i/N),b=ed((i+1)/N),q=new Path2D();q.moveTo(...H);q.lineTo(a[0]*1.3,(a[1]+28)*1.3-28);q.lineTo(b[0]*1.3,(b[1]+28)*1.3-28);q.closePath();fs(c,q,c2)}
  const rb=new Path2D();for(let i=1;i<N;i++){const a=ed(i/N);rb.moveTo(a[0]*.16,-26+(a[1]+26)*.16);rb.lineTo(a[0],a[1])}fs(c,rb,0,w*.8);
  if(fine)for(const k of[.55,.8]){const g=new Path2D();for(let i=0;i<=24;i++){const a=ed(i/24),P=[a[0]*k,-28+(a[1]+28)*k];i?g.lineTo(...P):g.moveTo(...P)}fs(c,g,0,w*.7,R)}
  c.restore();fs(c,o,0,w*1.15);
}
const GLY={
  home:'M-15 1L0 -13L15 1M-10 -2V12H10V-2',documents:'M-10 -9H10M-10 0H10M-10 9H3',download:'M0 -13V9M-10 0L0 10L10 0',
  pictures:'M-15 11L-5 -4L2 5L7 -1L15 11ZM8 -10h.1',music:'M-6 9V-11L10 -14V6M-6 9a4 4 0 1 1 -8 0a4 4 0 1 1 8 0M10 6a4 4 0 1 1 -8 0a4 4 0 1 1 8 0',videos:'M-7 -11L12 0L-7 11Z',desktop:'M-15 -11H15V7H-15ZM-6 13H6',public:'M-9 0L9 -9M-9 0L9 9M-6 0a4.500 4.500 0 1 1 -9 0a4.500 4.500 0 1 1 9 0M13 -9a4.500 4.500 0 1 1 -9 0a4.500 4.500 0 1 1 9 0M13 9a4.500 4.500 0 1 1 -9 0a4.500 4.500 0 1 1 9 0',templates:'M-10 -13H4L10 -7V13H-10ZM-4 2H4M0 -2V6',favorites:'M0 -14L4 -5L14 -4L6.500 2.500L9 12L0 7L-9 12L-6.500 2.500L-14 -4L-4 -5Z'};
const folder=g=>(c,w,fine)=>{scallop(c,w,g?fine:fine);if(g){const s=fine?1:1.25;const p=new Path2D();p.ellipse(0,9,25*(fine?1:1.18),24*(fine?1:1.12));fs(c,p,PALE,w*1.1);at(c,0,9,s,0,()=>fs(c,svg(GLY[g]),g==='videos'||g==='favorites'?D:0,w*1.25/s))}};
const poop=['M-37 36C-48 36 -47 13 -33 13H33C47 13 48 36 37 36Z','M-26 14C-37 14 -36 -7 -23 -7H23C36 -7 37 14 26 14Z','M-15 -6C-25 -8 -22 -23 -10 -24C-2 -25 2 -30 -2 -40C14 -38 26 -14 15 -6Z'];
const DRAW={
 menu:(c,w,f)=>fossil(c,'trilobite',0,0,92,100,w,f),
 browser:(c,w,f)=>fossil(c,'ammonite',0,0,96,96,w,f),
 settings:(c,w,f)=>{if(f)return fossil(c,'helicoprion',0,0,98,98,w,f);
   const N=11,q=new Path2D();for(let i=0;i<N;i++){const a=i/N*TAU,b=(i+.62)/N*TAU,e=(i+1)/N*TAU;if(!i)q.moveTo(31*Math.cos(a),31*Math.sin(a));q.lineTo(49*Math.cos(b),49*Math.sin(b));q.lineTo(31*Math.cos(e),31*Math.sin(e))}q.closePath();fs(c,q,C,w);
   dot(c,0,0,27,A);const sp=new Path2D();for(let i=0;i<=30;i++){const a=i/30*TAU*1.25,R1=27-i*.55;i?sp.lineTo(R1*Math.cos(a),R1*Math.sin(a)):sp.moveTo(R1,0)}fs(c,sp,0,w);dot(c,0,0,9,D)},
 finder:(c,w,f)=>fossil(c,'anomalocaris',0,0,92,104,w,f),
 editor:(c,w,f)=>fossil(c,'megalodon',0,2,92,98,w,f),
 monitor:(c,w,f)=>{if(f)return fossil(c,'hallucigenia',0,0,104,96,w,f);
   [[-31,40],[-14,30],[3,50],[20,36]].forEach(([x,h])=>fs(c,svg(`M${x-6} 14L${x+1} ${14-h}L${x+7} 14Z`),A,w));fs(c,svg('M-32 18L-36 40M-14 18L-17 40M4 18L3 40M21 18L22 40'),0,w*1.7);
   fs(c,limb([-46,14,-20,12,10,13,34,11,47,4],13,12),C,w);dot(c,43,5,3.4,D)},
 help:(c,w,f)=>fossil(c,'tullymonster',0,0,106,96,w,f),
 lock:(c,w,f)=>{if(f)return fossil(c,'dunkleosteus',0,0,102,96,w,f);
   fs(c,svg('M-14 27L8 13L17 20L23 13L39 21C35 39 14 43 -4 41C-15 39 -20 33 -14 27Z'),B,w);fs(c,svg('M-46 8C-48 -23 -23 -43 8 -42C35 -41 49 -21 46 3L37 15L28 3L13 8L-7 24C-21 34 -40 28 -46 8Z'),A,w*1.1);
   fs(c,svg('M-12 -37C-1 -20 -3 1 -13 24'),0,w);const e=new Path2D();e.ellipse(24,-15,10,10);fs(c,e,PALE,w);dot(c,24,-15,4,D)},
 calculator:(c,w,f)=>fossil(c,'sealily',0,0,92,106,w,f),
 images:(c,w,f)=>{const p=new Path2D();p.roundRect(-47,-41,94,82,5);fs(c,p,'#D2B583',w*1.2);const q=new Path2D();q.roundRect(-40,-34,80,68,3);fs(c,q,'#F3E8CF',w*.7);fossil(c,'archaeopteryx',0,1,f?82:88,f?70:76,w*.9,f)},
 terminal:(c,w,f)=>{at(c,-2,-8,1,0,()=>{for(const s of[1,-1]){c.save();c.scale(1,s);
   const T=[[-24,-28],[-12,-23],[-1,-16]];const t=new Path2D();for(const[x,y]of T){t.moveTo(x-5,y-4);t.lineTo(x+1,y+9);t.lineTo(x+7,y+1);t.closePath()}fs(c,t,CREAM,w*.8);
   fs(c,svg('M36 -4C32 -36 -4 -46 -42 -34C-22 -32 -2 -24 10 0Z'),s>0?C:A,w*1.15);if(f)fs(c,svg('M26 -14C18 -30 0 -36 -20 -35'),0,w*.8,R);c.restore()}
   fs(c,svg('M2 0C6 -17 40 -20 44 0C40 20 6 17 2 0Z'),B,w*1.1);dot(c,20,0,f?5:6,D)});
   const u=new Path2D();u.roundRect(2,30,42,13,6);fs(c,u,C,w*1.1);if(f)fs(c,svg('M16 31V42M30 31V42'),0,w*.8)},
 software:(c,w,f)=>{fs(c,svg('M0 -48C20 -48 36 -14 36 9C36 33 20 46 0 46C-20 46 -36 33 -36 9C-36 -14 -20 -48 0 -48Z'),C,w*1.2);
   fs(c,svg('M-34 -8L-22 -16L-14 -3L-3 -17L7 -2L17 -15L24 -4L34 -9L35 2L25 9L17 -1L7 13L-3 -1L-14 12L-22 0L-35 5Z'),D);
   if(f){for(const[x,y,q]of[[-16,-28,3],[6,-36,2.4],[14,-24,3.4],[-20,24,3.6],[-4,32,2.6],[12,22,4],[22,30,2.4],[-6,18,2.2],[-2,-26,1.8]])dot(c,x,y,q,R);fs(c,svg('M-24 -20C-20 -30 -14 -38 -8 -41'),0,w*1.4,E)}else for(const[x,y,q]of[[2,-32,5],[-16,26,5.5],[13,28,6]])dot(c,x,y,q,R)},
 music:(c,w,f)=>{fs(c,svg('M-40 27C-30 33 -8 34 16 24L20 14C2 20 -20 20 -40 27Z'),B,w*1.1);
   fs(c,svg('M-46 21C-44 8 -32 1 -20 -6C-10 -12 0 -18 10 -26C22 -36 34 -45 42 -44C49 -42 47 -33 41 -28C32 -20 26 -10 24 2C23 12 20 17 12 17C-8 15 -26 16 -46 21Z'),C,w*1.2);
   fs(c,svg('M4 -10C16 -22 28 -34 40 -38M14 -4C20 -16 28 -26 37 -31'),0,w*.9,f?D:R);
   const e=new Path2D();e.ellipse(6,2,f?6:7.5,f?6.5:8);fs(c,e,D);const n=new Path2D();n.ellipse(-27,8,6,3.6);fs(c,n,D);
   if(f){fs(c,svg('M-14 20L-13 25M-6 20L-5 25.500M2 19L3 25M10 17L11 23'),0,w*.8);fs(c,svg('M30 6C35 3 37 -2 37 -8M36 14C44 9 47 1 47 -9'),0,w,R)}else fs(c,svg('M36 12C43 7 46 0 46 -10'),0,w,R)},
 video:(c,w,f)=>{const o=svg('M-34 -39C-45 -20 -45 20 -34 39C-10 30 20 16 45 4C49 2 49 -2 45 -4C20 -16 -10 -30 -34 -39Z');fs(c,o,C);c.save();c.clip(o);
   const X=f?[-24,-13,-3,6,14,21.5,28,34,39]:[-18,2,18,31];X.forEach((x,i)=>{if(i%2===0){const n=X[i+1]??60;fs(c,svg(`M${x} -44C${x-9} -20 ${x-9} 20 ${x} 44L${n} 44C${n-8} 20 ${n-8} -20 ${n} -44Z`),A)}});
   const q=X.map(x=>`M${x} -44C${x-9} -20 ${x-9} 20 ${x} 44`).join('');fs(c,svg(q),0,w*.85);if(f)fs(c,svg('M-44 0H44'),0,w*.7,R);c.restore();fs(c,o,0,w*1.25)},
 archive:(c,w,f)=>{fs(c,svg('M4 -50C14 -34 43 -14 43 12C43 34 24 46 0 46C-24 46 -43 34 -43 12C-43 -14 -12 -26 4 -50Z'),'#D59B4C',w*1.25);fs(c,svg('M3 -38C10 -26 35 -10 35 12C35 29 20 38 0 38C-20 38 -35 29 -35 12C-35 -8 -10 -20 3 -38Z'),'#E7B96F');fossil(c,'meganeura',0,11,f?62:68,f?46:52,w*(f?.75:.7),false);fs(c,svg('M-27 4C-25 -4 -18 -11 -11 -16'),0,w*1.3,CREAM)},
 screenshot:(c,w,f)=>{const P=[sm([-9,36,-13,20,-10,6,-5,-12,-4,-24,0,-38,5,-24,6,-12,10,6,13,20,9,36,0,40],1),sm([-6,30,-18,16,-26,2,-32,-16,-20,-8,-10,4,0,16],1),sm([6,30,18,16,26,2,32,-16,20,-8,10,4,0,16],1)];merged(c,P,B,w*1.05);
   if(f)fs(c,svg('M0 -20V-4M-20 0L-13 9M20 0L13 9M-5 26Q0 30 5 26'),0,w*.8,R);fs(c,svg('M-46 -30V-44H-32M46 -30V-44H32M-46 30V44H-32M46 30V44H32'),0,w*1.4)},
 power:(c,w,f)=>{const t=[[-2,-14,-.62,64,9,A],[8,0,-.5,52,8,C],[-16,-20,-.78,50,7,C]];for(const[x,y,a,l,k,col]of t)fs(c,leaf(x,y,a,l,k*(f?1:1.2)),col,w*.9);
   fs(c,sm([-42,8,-38,-10,-24,-19,-6,-18,8,-8,13,10,8,28,-6,39,-24,40,-38,28],1),B,w*1.25);
   fs(c,svg('M-24.500 -.5A15 15 0 1 0 -4.500 -.5'),0,w*(f?1.7:1.5),PALE);fs(c,svg('M-14.500 -6V9'),0,w*(f?1.7:1.5),PALE);if(f){dot(c,-33,26,2.4,R);dot(c,2,28,3,R);dot(c,-32,-6,2.6,R);dot(c,4,2,1.8,R)}},
 recent:(c,w,f)=>{fs(c,sm([0,-46,20,-42,38,-27,46,-4,42,20,26,40,2,46,-22,42,-40,26,-46,2,-41,-22,-22,-41],1),B,w*1.25);fs(c,sm([0,-38,17,-34,31,-22,38,-3,34,17,21,32,1,38,-18,34,-33,21,-38,1,-34,-18,-18,-34],1),'#E3C79A',w*.7);
   for(const k of f?[.8,.62,.44,.27]:[.66])fs(c,sm([0,-37,16,-34,30,-22,37,-3,34,16,21,31,1,37,-18,33,-32,21,-37,1,-33,-18,-18,-33].map(v=>v*k),1),0,w*(f?.75:.7),A);
   fs(c,svg('M0 -25V0L17 10'),0,w*(f?2:1.7));dot(c,0,0,f?4:6,D);if(f)fs(c,svg('M30 24L42 34M-31 -23L-41 -31'),0,w*.9)},
 logout:(c,w,f)=>{for(const[x,y,q]of f?[[-32,16,.42],[4,8,.42],[17,-31,.42]]:[[-21,20,.56],[19,-16,.56]])at(c,x,y,q,.78,()=>{const P=[sm([-9,36,-13,20,-10,6,-5,-12,-4,-24,0,-38,5,-24,6,-12,10,6,13,20,9,36,0,40],1),sm([-6,30,-18,16,-26,2,-32,-16,-20,-8,-10,4,0,16],1),sm([6,30,18,16,26,2,32,-16,20,-8,10,4,0,16],1)];merged(c,P,B,w/q*.9)});if(f)fs(c,svg('M18 40H40M29 33L40 40L29 47'),0,w*1.3)},
 reboot:(c,w,f)=>{at(c,0,2,f?.56:.6,0,()=>DRAW.software(c,w/(f?.56:.6)*.85,false));fs(c,svg('M-30 -30A43 43 0 0 1 40 -14M30 32A43 43 0 0 1 -40 16'),0,w*2);fs(c,svg('M44 -30L42 -10L25 -19ZM-44 32L-42 12L-25 21Z'),D,w*.6)},
 suspend:(c,w,f)=>{fs(c,svg('M20 -46A19 19 0 1 0 44 -22A16 16 0 0 1 20 -46Z'),'#E7B96F',w*1.1);const o=new Path2D();o.ellipse(-8,12,36,31);fs(c,o,A);c.save();c.clip(o);fs(c,svg('M-46 24C-34 -2 -14 -14 14 -20L-10 -30L-50 -10Z'),C);
   fs(c,svg(f?'M-8 12C-20 -4 -26 -14 -24 -26M-8 12C-14 -6 -14 -16 -8 -26M-8 12C-6 -6 0 -16 10 -24M-8 12C2 -4 14 -10 26 -8M-8 12C6 4 20 6 34 12M-8 12C-24 4 -36 0 -46 2':'M-8 12C-20 -4 -26 -14 -24 -26M-8 12C-6 -6 0 -16 8 -24M-8 12C4 0 18 -2 34 4'),0,w);c.restore();
   fs(c,svg('M-43 20C-30 4 -10 8 -4 22C2 34 -6 43 -8 43C-28 43 -41 34 -43 20Z'),B,w*1.05);dot(c,-25,24,f?3:4.500,D);fs(c,o,0,w*1.25)},
 files:(c,w,f)=>{if(!f){at(c,-13,-13,.72,-.3,()=>scallop(c,w/.72,false,B,R));at(c,10,9,.84,.12,()=>scallop(c,w/.84,false));return}at(c,-17,-14,.62,-.38,()=>scallop(c,w/.62,false,A,B));at(c,20,-15,.62,.42,()=>scallop(c,w/.62,false,A,B));at(c,0,11,.78,0,()=>scallop(c,w/.78,f))},
 folder:folder(),
 trashfull:(c,w,f)=>{poop.forEach((d,i)=>fs(c,svg(d),[B,A,C][i],w*1.2));if(f){fs(c,svg('M-28 24C-18 29 -8 29 0 27M12 25C18 27 26 26 31 23M-18 4C-10 7 -2 7 4 5M-6 -14C0 -13 6 -15 9 -19'),0,w*.8,R);for(const[x,y]of[[18,30],[-34,28],[16,3],[-24,-1]])dot(c,x,y,1.8,D)}},
 trash:(c,w,f)=>{c.save();merged(c,poop.map(svg),'#CDB082',w*.01);c.dash=` stroke-dasharray="${f?'5 5.500':'9 9'}"`;fs(c,svg('M-37 36C-48 36 -47 17 -36 13.500C-38 4 -34 -5 -24 -7C-24 -18 -18 -23 -10 -24C-2 -25 2 -30 -2 -40C14 -38 24 -20 20 -7C34 -6 38 4 36 13.500C47 17 48 36 37 36Z'),0,w*1.1,B);c.restore()},
 drive:(c,w,f)=>{const o=svg('M-27 -34V35C-27 49 27 49 27 35V-34Z');fs(c,o,C);c.save();c.clip(o);[['#E1CAA1',-20],[A,-2],[C,8],[R,24],[B,34]].forEach(([k,y])=>fs(c,svg(`M-30 ${y}C-18 ${y+11} 18 ${y+11} 30 ${y}V60H-30Z`),k,w*.7));if(f)for(const[x,y]of[[-14,17],[8,19],[-4,6],[16,13]])dot(c,x,y,1.8,R);c.restore();fs(c,o,0,w*1.2);const e=new Path2D();e.ellipse(0,-34,27,11);fs(c,e,E,w*1.2);const h=new Path2D();h.ellipse(0,-34,8,3.4);fs(c,h,D)},
 usb:(c,w,f)=>{const p=new Path2D();p.roundRect(-13,-47,26,30,3);fs(c,p,CREAM,w*1.15);for(const x of[-5.5,5.5]){const q=new Path2D();q.roundRect(x-3,-38,6,7,1);fs(c,q,D)}
   fs(c,svg('M-20 -20Q0 -26 20 -20V12C20 28 8 42 0 50C-8 42 -20 28 -20 12Z'),C,w*1.2);fs(c,svg('M4 -22Q13 -22.500 18.500 -20V12C18.500 26 8 40 1 47C8 34 10 10 4 -22Z'),A);if(f)fs(c,svg('M-20 -8Q0 -14 20 -8M-13 2V16M-8 4V26'),0,w*.8,R);else fs(c,svg('M-20 -7Q0 -13 20 -7'),0,w*.8,R);fs(c,svg('M-20 -20Q0 -26 20 -20V12C20 28 8 42 0 50C-8 42 -20 28 -20 12Z'),0,w*1.2)},
};
for(const g of Object.keys(GLY))DRAW['folder-'+g]=folder(g);

// ---- Panel icons: no stone behind them, a dark line around pale shapes, so they read on light and dark panels ----
const OFF='#A98B62',RED='#C4512D',GOLD='#E7B96F';
const cross=(c,x,y,q,w)=>{const p=svg(`M${x-q} ${y-q}L${x+q} ${y+q}M${x+q} ${y-q}L${x-q} ${y+q}`);fs(c,p,0,w*3.6,D);fs(c,p,0,w*1.8,CREAM)};
// Wi-Fi: a scallop, whose growth bands fill up with the signal (0 to 4). lit picks single bands, for the connecting animation.
const wifi=(n,x,lit)=>(c,w)=>{c.save();c.translate(0,42);
  const ang=[-52,52].map(v=>v*Math.PI/180),wedge=(r0,r1)=>{const q=new Path2D(),N=20,P=(r,t)=>{const a=ang[0]+(ang[1]-ang[0])*t,k=1+.035*Math.cos(t*TAU*5+Math.PI);return[Math.sin(a)*r*k,-Math.cos(a)*r*k]};
    for(let i=0;i<=N;i++)i?q.lineTo(...P(r1,i/N)):q.moveTo(...P(r1,0));if(r0)for(let i=N;i>=0;i--)q.lineTo(...P(r0,i/N));else q.lineTo(0,0);q.closePath();return q};
  const R4=[[0,26],[26,48],[48,70],[70,92]];
  fs(c,wedge(0,92),0,w*3);R4.forEach(([a,b],i)=>fs(c,wedge(a,b),(lit?lit.includes(i):i<n)?[CREAM,PALE,E,GOLD][i]:R,w*1.1));
  fs(c,svg('M-15 -3L-11 8H11L15 -3Z'),C,w*1.2);c.restore();if(x)cross(c,27,24,15,w)};
// Sound: a horn-shaped shell with waves coming out of it
const horn=n=>(c,w)=>{const o=svg('M-52 6C-50 -6 -34 -10 -22 -13C-10 -17 -2 -28 6 -42C14 -30 16 -14 16 2C16 18 14 34 6 46C-2 32 -10 22 -22 18C-34 16 -50 16 -52 6Z');
  fs(c,o,0,w*3);fs(c,o,PALE,w*1.3);c.save();c.clip(o);fs(c,svg('M-60 -20H-40V30H-60ZM-31 -30H-20V30H-31ZM-9 -40H2V50H-9Z'),C);c.restore();fs(c,o,0,w*1.3);
  const m=new Path2D();m.ellipse(6,2,7,37);fs(c,m,B,w);
  const W=[svg('M26 -12Q33 2 26 16'),svg('M38 -24Q50 2 38 28'),svg('M50 -36Q66 2 50 40')];
  if(n<0){cross(c,38,2,12,w);return}for(let i=0;i<3;i++)if(i<n){fs(c,W[i],0,w*4,D);fs(c,W[i],0,w*2,CREAM)}};
// Battery: a straight nautiloid. Each chamber is a fifth of the charge.
const cell=(n,chg,miss)=>(c,w)=>{c.save();c.scale(.92,.92);const o=svg('M-50 -25Q-56 0 -50 25H30Q38 25 44 10H52V-10H44Q38 -25 30 -25Z');
  fs(c,o,0,w*3);fs(c,o,R,w);c.save();c.clip(o);const X=[-60,-34,-16,2,20,60],col=n<=1?RED:n===2?GOLD:CREAM;
  for(let i=0;i<5;i++)if(i<n)fs(c,svg(`M${X[i]} -40Q${X[i]-6} 0 ${X[i]} 40H${X[i+1]}Q${X[i+1]-6} 0 ${X[i+1]} -40Z`),i%2&&n>2?E:col);
  for(let i=1;i<5;i++)fs(c,svg(`M${X[i]} -40Q${X[i]-6} 0 ${X[i]} 40`),0,w*.9);c.restore();fs(c,o,0,w*1.3);
  if(chg){const b=svg('M4 -46L-24 6H-5L-12 46L22 -10H2Z');fs(c,b,0,w*3);fs(c,b,'#F0A83C',w*.8)}if(miss)cross(c,-6,0,14,w);c.restore()};
// Bluetooth: its rune, made of two bones, on a dark pebble
const rune=(on,x)=>(c,w)=>{const o=sm([0,-52,24,-44,34,-20,35,12,26,42,0,53,-26,42,-35,12,-34,-20,-24,-44],1);fs(c,o,0,w*2.4);fs(c,o,on?B:OFF,w);
  fs(c,svg('M-17 -17L17 17L0 34V-34L17 -17L-17 17'),0,w*(on===2?2.6:2),on===2?GOLD:on?CREAM:PALE);if(x)cross(c,24,28,13,w)};
// A network cable is a sea lily stem with a plug
const cable=x=>(c,w)=>{for(const p of['M-30 -44H30V-4H-30Z','M-12 -4H12V14H-12Z','M-17 14H17V28H-17Z','M-12 28H12V40H-12Z','M-17 40H17V52H-17Z'])fs(c,svg(p),0,w*3);
  fs(c,svg('M-12 -4H12V14H-12ZM-12 28H12V40H-12Z'),C,w);fs(c,svg('M-17 14H17V28H-17ZM-17 40H17V52H-17Z'),E,w);fs(c,svg('M-30 -44H30V-4H-30Z'),CREAM,w*1.2);fs(c,svg('M-15 -44V-26M0 -44V-26M15 -44V-26'),0,w*1.6);if(x)cross(c,26,26,14,w)};
const PANEL={};
for(let i=0;i<5;i++)PANEL['wifi-'+i]=wifi(i);
PANEL['wifi-off']=wifi(0,true);
[[0],[0,1],[0,1,2],[0,1,2,3],[1,2,3],[2,3],[3]].forEach((l,i)=>PANEL['wifi-busy-'+(i+1)]=wifi(0,false,l));
PANEL['cable']=cable();PANEL['cable-off']=cable(true);
['muted','low','medium','high'].forEach((n,i)=>PANEL['sound-'+n]=horn(i||-1));
for(let i=0;i<6;i++){PANEL['battery-'+i]=cell(i);PANEL['battery-'+i+'-charging']=cell(i,true)}
PANEL['battery-missing']=cell(0,false,true);
PANEL['bluetooth']=rune(1);PANEL['bluetooth-active']=rune(2);PANEL['bluetooth-off']=rune(0,true);
PANEL['plug']=(c,w)=>{const o=svg('M-26 -10H26V8C26 24 14 32 0 32C-14 32 -26 24 -26 8Z');for(const p of[svg('M-13 -40V-10M13 -40V-10'),svg('M0 32V52')]){fs(c,p,0,w*4.4);fs(c,p,0,w*2,PALE)}fs(c,o,0,w*3);fs(c,o,CREAM,w*1.2);fs(c,svg('M4 -4L-8 13H2L-3 26L12 7H2Z'),'#F0A83C',w*.7)};
function panelIcon(name){const c=new Ctx();c.translate(64,64);c.scale(1.12,1.12);PANEL[name](c,5);return c.svg()}

// ---- File types: a pale slab with a folded corner and one fossil or mark pressed into it ----
const slab=(c,w,col='#F3E8CF')=>{fs(c,svg('M-41 -58H17L41 -34V58H-41Z'),col,w*1.3);fs(c,svg('M17 -58V-34H41Z'),C,w*1.1)};
const lines=(c,w,ys,x0=-27,x1=27)=>fs(c,svg(ys.map(([y,k=1])=>`M${x0} ${y}H${x0+(x1-x0)*k}`).join('')),0,w*1.5,B);
const press=(name,s,x=0,y=8)=>(c,w,f)=>{slab(c,w);at(c,x,y,s,0,()=>DRAW[name](c,w/s*.85,f))};
const TYPES={
 'file-text':(c,w)=>{slab(c,w);lines(c,w,[[-24,.62],[-6],[12],[30],[46,.6]])},
 'file-generic':press('menu',.52,0,10),
 'file-image':(c,w,f)=>{slab(c,w);const p=new Path2D();p.roundRect(-30,-24,60,62,3);fs(c,p,'#D2B583',w);fossil(c,'archaeopteryx',0,7,54,50,w*.8,f)},
 'file-audio':press('music',.6),
 'file-video':press('video',.64),
 'file-package':press('archive',.66,0,8),
 'file-web':press('browser',.6),
 'file-script':(c,w)=>{slab(c,w,'#E8D5B2');fs(c,svg('M-26 -16L-8 2L-26 20M2 24H26'),0,w*2.2,D)},
 'file-program':press('settings',.6),
 'file-font':(c,w)=>{slab(c,w);fs(c,svg('M-24 38L0 -24L24 38M-15 18H15'),0,w*2.4,D);fs(c,svg('M-32 38H-16M16 38H32'),0,w*1.8,D)},
 'file-document':(c,w,f)=>{slab(c,w);fs(c,svg('M-41 -58H-29V58H-41Z'),B,w);lines(c,w,[[-22,.5],[-4],[14],[32],[48,.6]],-17,29)},
 'file-sheet':(c,w)=>{slab(c,w);fs(c,svg('M-28 -20H28V-4H-28Z'),C);fs(c,svg('M-28 -20H28V44H-28ZM-28 -4H28M-28 12H28M-28 28H28M-9 -20V44M9 -20V44'),0,w*.9)},
 'file-slides':(c,w)=>{slab(c,w);fs(c,svg('M-29 -20H29V22H-29Z'),E,w);fs(c,svg('M-18 12V2H-10V12ZM-4 12V-8H4V12ZM10 12V-14H18V12Z'),B,w*.6);fs(c,svg('M0 22V34M-14 46L0 34L14 46'),0,w*1.3)},
 'file-drawing':(c,w)=>{slab(c,w);const e=new Path2D();e.ellipse(-8,-2,17,17);fs(c,e,E,w);fs(c,svg('M8 0L30 40H-14Z'),C,w)},
 'file-pdf':(c,w,f)=>{slab(c,w);fs(c,svg('M-41 24H41V58H-41Z'),RED,w);fs(c,svg('M-26 51V32H-19A6 6 0 0 1 -19 44H-26M-5 32V51H0C12 51 12 32 0 32ZM17 51V32H28M17 41H26'),0,w*1.05,CREAM);at(c,0,-10,.4,0,()=>DRAW.menu(c,w/.4*.8,false))},
 'file-key':(c,w)=>{slab(c,w);lines(c,w,[[-24,.6],[-8]]);fs(c,svg('M-8 28L-14 52L0 44L14 52L8 28Z'),B,w);dot(c,0,20,17,D);dot(c,0,20,12,GOLD)},
};
function typeIcon(name,fine){const c=new Ctx();c.translate(64,64);TYPES[name](c,fine?2.6:4.8,fine);return c.svg()}

function hollow(c,fine,seed){const L=fine?[['#8C6440',61],['#C8A877',58.5],['#DABF92',52.5],['#EFE2C6',46.5]]:[['#7A5735',62],['#DABF92',56.5],['#F3E8CF',52]];
 L.forEach(([col,R0],i)=>{const p=[];for(let k=0;k<16;k++){const a=k/16*TAU,j=1+.012*Math.sin(a*2+seed)+.01*Math.sin(a*3+seed*2+i*.4),X=Math.cos(a),Y=Math.sin(a),e=.82;p.push(Math.sign(X)*Math.abs(X)**e*R0*j,Math.sign(Y)*Math.abs(Y)**e*R0*j)}fs(c,sm(p,1),col)})}
const LIGHT={menu:2.9,browser:3.2,settings:4,finder:2.6,monitor:4.2,help:3,lock:4.4,calculator:2.2,images:2.8,files:3.8};
function icon(name,fine){const c=new Ctx();c.translate(64,64);hollow(c,fine,[...name].reduce((a,x)=>a+x.charCodeAt(0),0)%7);const s=fine?.93:1.0;c.scale(s,s);DRAW[name](c,fine?2.5:(LIGHT[name]??4.6),fine);return c.svg()}
module.exports={icon,panelIcon,typeIcon,names:Object.keys(DRAW),panel:Object.keys(PANEL),types:Object.keys(TYPES)};
if(require.main===module){fsn.mkdirSync('svg/L',{recursive:true});fsn.mkdirSync('svg/S',{recursive:true});const M=module.exports,put=(n,big,small)=>{fsn.writeFileSync(`svg/L/${n}.svg`,big);fsn.writeFileSync(`svg/S/${n}.svg`,small)};
 for(const n of M.names)put(n,icon(n,true),icon(n,false));for(const n of M.panel)put(n,panelIcon(n),panelIcon(n));for(const n of M.types)put(n,typeIcon(n,true),typeIcon(n,false));
 console.log(M.names.length,M.panel.length,M.types.length)}
