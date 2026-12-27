import * as THREE from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

// v3b: prop pivot moved forward to x=D on the base rail; prop is nearly perpendicular to the ramp at 45/60 deg.
const H0=3.25,D=31,L=27,TAU=Math.PI*2;
const holeS=t=>{if(t===0)return D-L;const r=t*Math.PI/180;return D*Math.cos(r)+Math.sqrt(L*L-D*D*Math.sin(r)**2)};
const propAngle=t=>{const s=holeS(t),r=t*Math.PI/180;return Math.atan2(s*Math.sin(r),s*Math.cos(r)-D)};

const host=document.getElementById('view');
const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;
host.appendChild(renderer.domElement);
const ov=document.getElementById('ov'),octx=ov.getContext('2d');

const scene=new THREE.Scene();scene.background=new THREE.Color(0xeceff1);
const camera=new THREE.PerspectiveCamera(32,1,1,600);
camera.position.set(88,52,92);
const controls=new OrbitControls(camera,renderer.domElement);
controls.target.set(26,17,0);controls.enableDamping=true;controls.maxPolarAngle=Math.PI/2-0.02;controls.minDistance=40;controls.maxDistance=260;

scene.add(new THREE.HemisphereLight(0xffffff,0xb8b2a8,1.0));
const sun=new THREE.DirectionalLight(0xffffff,2.2);sun.position.set(60,110,70);sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-70,right:70,top:70,bottom:-70,near:10,far:300});
sun.shadow.bias=-0.0004;sun.shadow.radius=4;scene.add(sun);
const fl=new THREE.Mesh(new THREE.PlaneGeometry(600,600),new THREE.MeshStandardMaterial({color:0xdcdcd6,roughness:1}));
fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;scene.add(fl);
const grid=new THREE.GridHelper(240,40,0xbdbdb5,0xcfcfc8);grid.position.y=0.01;scene.add(grid);

// ---------- materials ----------
function grainTex(){const c=document.createElement('canvas');c.width=512;c.height=128;const g=c.getContext('2d');
  g.fillStyle='#dcb67f';g.fillRect(0,0,512,128);
  for(let i=0;i<110;i++){g.strokeStyle=`rgba(125,82,40,${.05+Math.random()*.11})`;g.lineWidth=.4+Math.random()*1.6;
    const y=Math.random()*128;g.beginPath();g.moveTo(0,y);g.bezierCurveTo(150,y+(Math.random()-.5)*9,350,y+(Math.random()-.5)*9,512,y+(Math.random()-.5)*7);g.stroke()}
  const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t}
const tex=grainTex();
const wood=(col)=>new THREE.MeshStandardMaterial({map:tex,color:col,roughness:.82});
const mR=wood(0xd9a96e),mB=wood(0xf0d3a4),mU=wood(0xffe6c0),mX=wood(0xe8c48e),mS=wood(0xb9915e);
const mPly=new THREE.MeshStandardMaterial({color:0xe6cfa0,roughness:.9});
const mFoam=new THREE.MeshStandardMaterial({color:0x22333f,roughness:.55});
const mMetal=new THREE.MeshStandardMaterial({color:0x9aa0a8,metalness:.85,roughness:.35});
const mHole=new THREE.MeshStandardMaterial({color:0x111111});

// ---------- builders ----------
function plank({x0,x1,y0,y1,e0='sq',e1='sq',holes=[],z0,z1}){
  const h=y1-y0,m=(y0+y1)/2,c=.12,sh=new THREE.Shape();
  const a0=e0==='rd'?h/2:c,a1=e1==='rd'?h/2:c;
  sh.moveTo(x0+a0,y0);sh.lineTo(x1-a1,y0);
  if(e1==='rd')sh.absarc(x1-h/2,m,h/2,-Math.PI/2,Math.PI/2,false);else{sh.quadraticCurveTo(x1,y0,x1,y0+c);sh.lineTo(x1,y1-c);sh.quadraticCurveTo(x1,y1,x1-c,y1)}
  sh.lineTo(x0+a0,y1);
  if(e0==='rd')sh.absarc(x0+h/2,m,h/2,Math.PI/2,Math.PI*1.5,false);else{sh.quadraticCurveTo(x0,y1,x0,y1-c);sh.lineTo(x0,y0+c);sh.quadraticCurveTo(x0,y0,x0+c,y0)}
  for(const [hx,hy] of holes){const p=new THREE.Path();p.absarc(hx,hy,.36,0,TAU,true);sh.holes.push(p)}
  const g=new THREE.ExtrudeGeometry(sh,{depth:(z1-z0)-.08,bevelEnabled:true,bevelSize:.04,bevelThickness:.04,bevelSegments:1,curveSegments:28});
  g.translate(0,0,z0+.04);
  const uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)/36,uv.getY(i)/4);
  return g}
function mesh(g,m,parent){const o=new THREE.Mesh(g,m);o.castShadow=o.receiveShadow=true;parent.add(o);return o}
function box(parent,mat,x0,x1,y0,y1,z0,z1,r=.12){
  const g=new RoundedBoxGeometry(x1-x0,y1-y0,z1-z0,2,r);
  const o=mesh(g,mat,parent);o.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);return o}
function bolt(parent,x,y,zIn,zOut,sg,tail=.8,showNut=true){
  const g=new THREE.Group();g.position.set(x,y,0);parent.add(g);
  const zs=zIn-sg*.45,ze=zOut+sg*tail;
  const sh=new THREE.CylinderGeometry(.3125,.3125,Math.abs(ze-zs),20);sh.rotateX(Math.PI/2);
  const s=mesh(sh,mMetal,g);s.position.z=(zs+ze)/2;
  const head=mesh(new THREE.CylinderGeometry(.56,.56,.4,6).rotateX(Math.PI/2),mMetal,g);head.position.z=zIn-sg*.3;
  const w1=mesh(new THREE.CylinderGeometry(1,1,.1,28).rotateX(Math.PI/2),mMetal,g);w1.position.z=zIn-sg*.05;
  const w2=mesh(new THREE.CylinderGeometry(1,1,.1,28).rotateX(Math.PI/2),mMetal,g);w2.position.z=zOut+sg*.05;
  const nut=mesh(new THREE.CylinderGeometry(.56,.56,.5,6).rotateX(Math.PI/2),mMetal,g);nut.position.z=zOut+sg*.35;
  nut.visible=w2.visible=showNut;
  g.userData={head,w1,s,nut,w2};return g}

// ---------- model ----------
const bench=new THREE.Group();scene.add(bench);
const hw=new THREE.Group(),padsG=new THREE.Group();bench.add(hw);
const ramp=new THREE.Group();ramp.position.set(0,H0,0);bench.add(ramp);
const rampPads=new THREE.Group();ramp.add(rampPads);
const rampHW=new THREE.Group();ramp.add(rampHW);
const props=[new THREE.Group(),new THREE.Group()];props.forEach(p=>bench.add(p));
const propHW=new THREE.Group();
const footBolts=[];

// feet
box(bench,mB,-2,1.5,0,1.5,-15,15,.15);box(bench,mB,48.5,52,0,1.5,-15,15,.15);
for(const sg of [1,-1]){
  // layers, centre outward: ramp rail | prop | base rail
  const zr=sg>0?[9,10.5]:[-10.5,-9],zu=sg>0?[10.5,12]:[-12,-10.5],zb=sg>0?[12,13.5]:[-13.5,-12];
  // base rail: rear pivot, prop pivot, stow hole
  mesh(plank({x0:-2,x1:52,y0:1.5,y1:5,holes:[[0,H0],[D,H0],[holeS(0),H0]],z0:zb[0],z1:zb[1]}),mB,bench);
  // ramp rail: rear pivot + three angle holes (60, 45, flat)
  mesh(plank({x0:-2.5,x1:51.5,y0:-1.75,y1:1.75,e0:'rd',holes:[[0,0],[holeS(60),0],[holeS(45),0],[holeS(0),0]],z0:zr[0],z1:zr[1]}),mR,ramp);
  // pivot spacer: a 3.5" disc between ramp rail and base rail at the rear pivot
  const sp=mesh(new THREE.CylinderGeometry(1.75,1.75,1.5,32).rotateX(Math.PI/2),mS,bench);sp.position.set(0,H0,(zu[0]+zu[1])/2);
  // prop (local +x runs from its base-rail pivot up to the ramp hole)
  const p=props[sg>0?0:1];
  mesh(plank({x0:-2,x1:L+2,y0:-1.75,y1:1.75,e0:'rd',e1:'rd',holes:[[0,0],[L,0]],z0:zu[0],z1:zu[1]}),mU,p);
  // bolts
  bolt(hw,0,H0,sg*8.9,sg*13.5,sg);                           // rear pivot: ramp, spacer, base
  const pl=sg>0?[13.5,13.62]:[-13.62,-13.5];box(bench,mMetal,D-4,D+4,H0-.75,H0+.75,pl[0],pl[1],.02);   // steel bearing strap
  bolt(hw,D,H0,sg*13.62,sg*10.5,-sg,-.25,false);              // prop pivot: head outside, T-nut flush in prop
  const fb=bolt(p,L,0,sg*8.9,sg*12,sg);footBolts.push({g:fb,sg});   // angle bolt: ramp + prop (+ base when flat)
}
function setFootBolt(flat){
  for(const {g,sg} of footBolts){
    const {nut,w2,s}=g.userData,zIn=sg*8.9,zOut=sg*(flat?13.5:12),zs=zIn-sg*.45,ze=zOut+sg*.8;
    w2.position.z=zOut+sg*.05;nut.position.z=zOut+sg*.35;s.scale.y=Math.abs(ze-zs)/s.geometry.parameters.height;s.position.z=(zs+ze)/2}}
// pads and carriage (ramp frame)
const R=rampPads;
const calfG=new THREE.Group();R.add(calfG);
const calfHW=new THREE.Group();ramp.add(calfHW);
// hip pad: two crossbars bolted down through the ramp rails, plywood, foam
box(R,mX,39.25,42.75,1.75,3.25,-10.5,10.5);box(R,mX,46.75,50.25,1.75,3.25,-10.5,10.5);
mesh(new RoundedBoxGeometry(13.5,.75,20,2,.1),mPly,R).position.set(44.75,3.625,0);
mesh(new RoundedBoxGeometry(13.5,2.5,19.5,3,.9),mFoam,R).position.set(44.75,5.25,0);
// foot carriage: rear crossbar (s=7), deck, cleat + foot board
box(R,mX,5.25,8.75,1.75,3.25,-10.5,10.5);
mesh(new RoundedBoxGeometry(9.75,.75,21.5,2,.08),mPly,R).position.set(2+9.75/2,3.625,0);   // deck s 2..11.75
box(R,mX,2,3.5,4,7.5,-10.75,10.75,.1);                                                         // cleat, on edge, behind the board
mesh(new RoundedBoxGeometry(.75,12,22,2,.08),mPly,R).position.set(3.875,10,0);                 // foot board
// centred calf post: front crossbar (2x6 on edge, s=14) bolted down through both ramp rails, one 2x4 post in the middle
box(R,mX,13.25,14.75,1.75,5.25,-10.5,10.5);
box(R,mX,14.75,16.25,1.75,20.75,-1.75,1.75,.08);
const mkv=(x,ytop,ybot,sg,len)=>{ // vertical bolt: head on top, nut under the ramp rail
  const s=mesh(new THREE.CylinderGeometry(.3125,.3125,ytop-ybot,16),mMetal,calfHW);s.position.set(x,(ytop+ybot)/2,sg*9.75);
  const h=mesh(new THREE.CylinderGeometry(.56,.56,.4,6),mMetal,calfHW);h.position.set(x,ytop-.2+.3,sg*9.75);
  const w=mesh(new THREE.CylinderGeometry(1,1,.1,24),mMetal,calfHW);w.position.set(x,ytop-.2,sg*9.75);
  const w2=mesh(new THREE.CylinderGeometry(1,1,.1,24),mMetal,calfHW);w2.position.set(x,-1.8,sg*9.75);
  const n=mesh(new THREE.CylinderGeometry(.56,.56,.5,6),mMetal,calfHW);n.position.set(x,-2.1,sg*9.75)};
for(const sg of [1,-1]){mkv(7,4.7,-3.1,sg);mkv(14,5.65,-3.1,sg)}
for(const y of [2.6,4.4]){   // post-to-crossbar bolts, along s
  const s=mesh(new THREE.CylinderGeometry(.3125,.3125,3.9,16).rotateZ(Math.PI/2),mMetal,calfHW);s.position.set(14.75,y,0);
  const h=mesh(new THREE.CylinderGeometry(.56,.56,.4,6).rotateZ(Math.PI/2),mMetal,calfHW);h.position.set(12.9,y,0);
  const w=mesh(new THREE.CylinderGeometry(1,1,.1,24).rotateZ(Math.PI/2),mMetal,calfHW);w.position.set(13.15,y,0);
  const w2=mesh(new THREE.CylinderGeometry(1,1,.1,24).rotateZ(Math.PI/2),mMetal,calfHW);w2.position.set(16.3,y,0);
  const nu=mesh(new THREE.CylinderGeometry(.56,.56,.5,6).rotateZ(Math.PI/2),mMetal,calfHW);nu.position.set(16.6,y,0)}
// calf bar (2x6 on edge), foam and spacer layers follow the foot-block count n
function updateCalf(n){
  while(calfG.children.length)calfG.remove(calfG.children[0]);
  const bx=16.25+1.5*n;
  for(let i=0;i<n;i++)box(calfG,i%2?mB:mX,16.25+1.5*i,16.25+1.5*(i+1),13.5,17,-1.75,1.75,.06);
  box(calfG,mX,bx,bx+1.5,13.5,17,-10,10,.1);
  mesh(new RoundedBoxGeometry(5,2.2,16,3,.8),mFoam,calfG).position.set(bx+.75,12.4,0);
  for(const y of [14.25,16.25]){
    const len=1.5+1.5*n+1.5+1.1,s=mesh(new THREE.CylinderGeometry(.3125,.3125,len,16).rotateZ(Math.PI/2),mMetal,calfG);
    s.position.set(14.4+len/2,y,0);
    const h=mesh(new THREE.CylinderGeometry(.56,.56,.4,6).rotateZ(Math.PI/2),mMetal,calfG);h.position.set(14.35,y,0);
    const w=mesh(new THREE.CylinderGeometry(1,1,.1,24).rotateZ(Math.PI/2),mMetal,calfG);w.position.set(bx+1.55,y,0);
    const nu=mesh(new THREE.CylinderGeometry(.56,.56,.5,6).rotateZ(Math.PI/2),mMetal,calfG);nu.position.set(bx+1.85,y,0)}
  calfG.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true});
}
updateCalf(0);
// ---- foot blocks (stackable 2x6 offcuts) + optional wedge, on the foot board's front face ----
const blocksG=new THREE.Group();R.add(blocksG);
function updateBlocks(n,wedge){
  while(blocksG.children.length)blocksG.remove(blocksG.children[0]);
  const x0=4.25,yb=4,yt=9.5;
  for(const zc of [5.5,-5.5]){
    for(let i=0;i<n;i++)box(blocksG,i%2?mB:mX,x0+1.5*i,x0+1.5*(i+1),yb,yt,zc-3.5,zc+3.5,.08);
    let xe=x0+1.5*n;
    if(wedge){
      const sh=new THREE.Shape();sh.moveTo(xe,yb);sh.lineTo(xe+1.5,yb);sh.lineTo(xe,yt);sh.closePath();
      const g=new THREE.ExtrudeGeometry(sh,{depth:7,bevelEnabled:false});g.translate(0,0,zc-3.5);
      const uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)/36,uv.getY(i)/4);
      mesh(g,mS,blocksG);xe+=1.5;
    }
    if(n>0||wedge){
      const len=xe+.9-3.4,s=mesh(new THREE.CylinderGeometry(.3125,.3125,len,16).rotateZ(Math.PI/2),mMetal,blocksG);
      s.position.set(3.4+len/2,6.75,zc);
      const head=mesh(new THREE.SphereGeometry(.7,16,8,0,TAU,0,Math.PI/2).rotateZ(Math.PI/2),mMetal,blocksG);head.position.set(3.3,6.75,zc);
      const w=mesh(new THREE.CylinderGeometry(1,1,.1,24).rotateZ(Math.PI/2),mMetal,blocksG);w.position.set(xe+.05,6.75,zc);
      const wing=mesh(new RoundedBoxGeometry(.6,.9,2.2,2,.15),mMetal,blocksG);wing.position.set(xe+.45,6.75,zc);
    }
  }
}
updateBlocks(0,false);
R.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true}});

// ---------- pose ----------
let theta=45,alpha=propAngle(45);
function setPose(t,a){
  const r=t*Math.PI/180;ramp.rotation.z=r;
  props.forEach(p=>{p.position.set(D,H0,0);p.rotation.z=a});
}
setPose(theta,alpha);setFootBolt(false);

let anim=null;
function goto(t){
  const a0=alpha,t0=theta,a1=propAngle(t);anim={t0,t1:t,a0,a1,start:performance.now(),dur:1100,to:t};
  setFootBolt(false);
}
function ease(x){return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}
function step(){
  if(anim){const k=Math.min(1,(performance.now()-anim.start)/anim.dur),e=ease(k);
    theta=anim.t0+(anim.t1-anim.t0)*e;alpha=anim.a0+(anim.a1-anim.a0)*e;setPose(theta,alpha);
    if(k>=1){theta=anim.t1;alpha=anim.a1;setPose(theta,alpha);setFootBolt(theta===0);anim=null;updateInfo()}}
}

// ---------- labels ----------
const labelsOn=()=>document.getElementById('lb').checked;
function Rw(x,y,z){const r=theta*Math.PI/180,c=Math.cos(r),s=Math.sin(r);return new THREE.Vector3(x*c-y*s,H0+x*s+y*c,z)}
function labelList(){
  const T=new THREE.Vector3(D+L*Math.cos(alpha),H0+L*Math.sin(alpha),0);   // prop top = angle bolt
  const mid=new THREE.Vector3((D+T.x)/2,(H0+T.y)/2,11.25);
  return [
   ['Base rail',new THREE.Vector3(30,5,12.75)],['Ramp rail',Rw(22,1.75,-9.75)],['Prop',mid],
   ['Pivot spacer',new THREE.Vector3(0,H0+1.75,11.25)],['Feet',new THREE.Vector3(50.5,1.5,15)],
   ['Rear pivot',new THREE.Vector3(0,H0,14.1)],['Prop pivot',new THREE.Vector3(D,H0,14.1)],
   ['Angle holes (60° · 45° · flat)',Rw(holeS(45),1.75,-9.75)],['Angle bolt',new THREE.Vector3(T.x,T.y,12.4)],
   ['Hip pad',Rw(44.75,6.5,0)],['Hip pad crossbars',Rw(41,3.25,10.5)],
   ['Foot board',Rw(3.9,16,0)],['Foot carriage crossbars',Rw(7,3.25,10.5)],
   ['Calf post (centre)',Rw(15.5,20.5,0)],['Calf bar',Rw(17,16.5,9)],['Calf pad',Rw(17,12.4,-8)],['Front crossbar (2x4)',Rw(14,4,10.5)],['Foot board cleat',Rw(2.8,7,10.5)],['Steel strap',new THREE.Vector3(D,H0+.8,13.7)],
   ['Foot end (rear)',Rw(-2.5,0,-9.75)],['Head end (front)',Rw(51.5,0,-9.75)]];
}
function drawLabels(w,h){
  octx.clearRect(0,0,w,h);if(!labelsOn())return;
  const items=labelList().map(([t,p])=>{const v=p.clone().project(camera);return {t,x:(v.x+1)/2*w,y:(1-v.y)/2*h}});
  octx.font='12px system-ui,sans-serif';octx.textBaseline='middle';
  const mid=w/2;
  for(const side of [0,1]){
    const g=items.filter(i=>(i.x<mid)===!side).sort((a,b)=>a.y-b.y);
    let last=-99;for(const i of g){i.ty=Math.max(i.y,last+18,14);last=i.ty}
    const over=last-(h-14);if(over>0)g.forEach(i=>i.ty-=over);
    for(const i of g){
      const tx=side?w-10:10,tw=octx.measureText(i.t).width,ex=side?tx-tw-8:tx+tw+8;
      octx.strokeStyle='rgba(30,30,30,.45)';octx.lineWidth=1;octx.beginPath();octx.moveTo(i.x,i.y);octx.lineTo(ex,i.ty);octx.stroke();
      octx.fillStyle='#fff';octx.strokeStyle='#222';octx.beginPath();octx.arc(i.x,i.y,3,0,7);octx.fill();octx.stroke();
      octx.fillStyle='rgba(255,255,255,.9)';octx.fillRect(side?tx-tw-5:tx-5,i.ty-9,tw+10,18);
      octx.fillStyle='#111';octx.textAlign=side?'right':'left';octx.fillText(i.t,tx,i.ty)}}
}

// ---------- ui ----------
function updateInfo(){
  const el=document.getElementById('info'),t=theta,r=t*Math.PI/180;
  el.innerHTML=t===0?`<b>Flat / stored:</b> prop lies along the base rail; the stow bolt passes through ramp rail, base rail and prop at the 6&Prime; hole. ~54&Prime; &times; 30&Prime; footprint.`
   :`<b>${t}&deg;:</b> angle bolt goes through the ramp-rail hole <b>${(holeS(t)+2.5).toFixed(1)}&Prime;</b> from the ramp rail's rear end, into the top of the prop. Hip pad top ~${(H0+38*Math.sin(r)+6.5*Math.cos(r)).toFixed(0)}&Prime; (rear edge) to ~${(H0+51.5*Math.sin(r)+6.5*Math.cos(r)).toFixed(0)}&Prime; (front) off the floor.`}
const bw=document.getElementById('btns');
[[0,'Flat (storage)'],[45,'45°'],[60,'60°']].forEach(([a,t])=>{const b=document.createElement('button');b.textContent=t;
  b.onclick=()=>{[...bw.children].forEach(c=>c.classList.toggle('on',c===b));goto(a);updateInfo()};if(a===45)b.className='on';bw.appendChild(b)});
document.getElementById('hw').onchange=e=>{hw.visible=rampHW.visible=calfHW.visible=e.target.checked;props.forEach(p=>p.traverse(o=>{if(o.parent&&o.parent.userData&&o.parent.userData.head)o.visible=e.target.checked}));footBolts.forEach(f=>f.g.visible=e.target.checked)};
function fbChange(){const n=+document.getElementById('fb').value,wg=document.getElementById('wg').checked;updateBlocks(n,wg);updateCalf(n);
  document.getElementById('fbinfo').innerHTML=`Foot face is <b>${(1.5*n+(wg?0.75:0)).toFixed(1)}&Prime;</b> forward of the base position${wg?' (wedge counted at its average thickness)':''} &mdash; roughly ${(3*n)}&Prime; of user height taller-to-shorter. 0 blocks fits the tallest user (~6'3&Prime;); 3 blocks ~5'6&Prime;. Estimates, test with a real person.`}
document.getElementById('fb').onchange=fbChange;document.getElementById('wg').onchange=fbChange;fbChange();
document.getElementById('pads').onchange=e=>{rampPads.visible=e.target.checked};
function resize(){const w=host.clientWidth,h=host.clientHeight;renderer.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix();ov.width=w*devicePixelRatio;ov.height=h*devicePixelRatio;ov.style.width=w+'px';ov.style.height=h+'px';octx.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0)}
new ResizeObserver(resize).observe(host);resize();updateInfo();
renderer.setAnimationLoop(()=>{step();controls.update();renderer.render(scene,camera);drawLabels(host.clientWidth,host.clientHeight)});
window.__bench={goto,get theta(){return theta}};
