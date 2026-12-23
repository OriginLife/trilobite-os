// A tiny canvas that writes SVG
const r=n=>+n.toFixed(2);
class Path2D{constructor(s){this.d=s?[typeof s==='string'?s:s.d.join('')]:[];this.has=!!s}
 moveTo(x,y){this.d.push(`M${r(x)} ${r(y)}`);this.has=true}
 lineTo(x,y){this.d.push(`${this.has?'L':'M'}${r(x)} ${r(y)}`);this.has=true}
 quadraticCurveTo(a,b,x,y){this.d.push(`Q${r(a)} ${r(b)} ${r(x)} ${r(y)}`)}
 bezierCurveTo(a,b,e,f,x,y){this.d.push(`C${r(a)} ${r(b)} ${r(e)} ${r(f)} ${r(x)} ${r(y)}`)}
 closePath(){this.d.push('Z')}
 arc(x,y,R,a,b){const full=Math.abs(b-a)>=Math.PI*2-1e-6;const P=t=>[x+R*Math.cos(t),y+R*Math.sin(t)];
  if(full){const p=P(a),q=P(a+Math.PI);this.d.push(`M${r(p[0])} ${r(p[1])}A${r(R)} ${r(R)} 0 1 1 ${r(q[0])} ${r(q[1])}A${r(R)} ${r(R)} 0 1 1 ${r(p[0])} ${r(p[1])}Z`)}
  else{const p=P(a),q=P(b),big=(b-a)>Math.PI?1:0;this.d.push(`${this.has?'L':'M'}${r(p[0])} ${r(p[1])}A${r(R)} ${r(R)} 0 ${big} 1 ${r(q[0])} ${r(q[1])}`)}this.has=true}
 ellipse(x,y,a,b){this.d.push(`M${r(x-a)} ${r(y)}A${r(a)} ${r(b)} 0 1 1 ${r(x+a)} ${r(y)}A${r(a)} ${r(b)} 0 1 1 ${r(x-a)} ${r(y)}Z`);this.has=true}
 roundRect(x,y,w,h,R){R=Math.min(R,w/2,h/2);this.d.push(`M${r(x+R)} ${r(y)}H${r(x+w-R)}Q${r(x+w)} ${r(y)} ${r(x+w)} ${r(y+R)}V${r(y+h-R)}Q${r(x+w)} ${r(y+h)} ${r(x+w-R)} ${r(y+h)}H${r(x+R)}Q${r(x)} ${r(y+h)} ${r(x)} ${r(y+h-R)}V${r(y+R)}Q${r(x)} ${r(y)} ${r(x+R)} ${r(y)}Z`);this.has=true}
 toString(){return this.d.join('')}}
let uid=0;
class Ctx{constructor(){this.o=[];this.defs=[];this.m=[1,0,0,1,0,0];this.st=[];this.lineWidth=1;this.cl=null;this.dash=''}
 save(){this.st.push([this.m.slice(),this.cl,this.dash])}restore(){[this.m,this.cl,this.dash]=this.st.pop()}
 transform(a,b,c,d,e,f){const M=this.m;this.m=[M[0]*a+M[2]*b,M[1]*a+M[3]*b,M[0]*c+M[2]*d,M[1]*c+M[3]*d,M[0]*e+M[2]*f+M[4],M[1]*e+M[3]*f+M[5]]}
 translate(x,y){this.transform(1,0,0,1,x,y)}scale(x,y){this.transform(x,0,0,y,0,0)}rotate(a){const c=Math.cos(a),s=Math.sin(a);this.transform(c,s,-s,c,0,0)}
 t(){return `transform="matrix(${this.m.map(v=>+v.toFixed(4)).join(' ')})"`}
 put(s){this.o.push(this.cl?`<g clip-path="url(#${this.cl})">${s}</g>`:s)}
 clip(p){const id='c'+(++uid);this.defs.push(`<clipPath id="${id}"><path d="${p}" ${this.t()}/></clipPath>`);this.cl=id}
 beginPath(){this.p=new Path2D()}arc(...a){this.p.arc(...a)}moveTo(...a){this.p.moveTo(...a)}lineTo(...a){this.p.lineTo(...a)}
 fill(p){this.put(`<path d="${p||this.p}" fill="${this.fillStyle}" ${this.t()}/>`)}
 stroke(p){this.put(`<path d="${p||this.p}" fill="none" stroke="${this.strokeStyle}" stroke-width="${r(this.lineWidth)}" stroke-linecap="round" stroke-linejoin="round"${this.dash} ${this.t()}/>`)}
 svg(S=128){return `<svg xmlns="http://www.w3.org/2000/svg" width="${S}" height="${S}" viewBox="0 0 128 128">${this.defs.length?'<defs>'+this.defs.join('')+'</defs>':''}${this.o.join('')}</svg>`}}
module.exports={Path2D,Ctx};
