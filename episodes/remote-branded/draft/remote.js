import * as T from 'three';
import {RoundedBoxGeometry} from '/node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js';

// Editorial lettering shared by the physical keys and illustrative TV menu.
export function service(ctx,name,width){
  ctx.save();
  ctx.scale(width/100,width/100);
  ctx.textAlign='center';ctx.textBaseline='middle';
  ctx.fillStyle='#fff';
  if(name==='NETFLIX'){
    ctx.fillStyle='#df091b';ctx.font='31px Display';ctx.fillText(name,0,1,87);
  }else if(name==='YouTube'){
    ctx.fillStyle='#ed1223';ctx.beginPath();ctx.roundRect(-48,-10,28,20,5);ctx.fill();
    ctx.fillStyle='#fff';ctx.beginPath();ctx.moveTo(-37,-6);ctx.lineTo(-37,6);ctx.lineTo(-28,0);ctx.fill();
    ctx.font='24px Display';ctx.fillText(name,16,-1,61);
  }else if(name==='prime video'){
    ctx.font='bold 18px DM';ctx.fillText(name,0,-4,95);
    ctx.strokeStyle='#74ccff';ctx.lineWidth=2.5;ctx.beginPath();ctx.moveTo(-22,6);
    ctx.quadraticCurveTo(-3,17,19,6);ctx.stroke();
  }else{
    const hulu=name==='hulu';
    ctx.fillStyle=hulu?'#42ef94':'#fff';
    ctx.font=hulu?'bold 34px DM':'bold 22px DM';ctx.fillText(name,0,hulu?0:3,93);
    if(!hulu){
      ctx.strokeStyle='#79caff';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(-37,-8);
      ctx.quadraticCurveTo(-4,-30,32,-9);ctx.stroke();
    }
  }
  ctx.restore();
}

export function makeRemote(ratio=1){
  const r=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});
  r.setPixelRatio(ratio);
  r.setSize(1280,720);
  const scene=new T.Scene(),cam=new T.OrthographicCamera(-640,640,360,-360,1,4000);
  cam.position.z=1600;
  scene.add(new T.HemisphereLight(0xfff9e9,0x759197,1.9));
  for(const [color,pos,intensity] of [[0xffeed4,[-3,5,4],2.4],[0x74ddff,[5,2,-1],3.2],[0xf6b96d,[-2,-4,.2],1.8]]){
    const l=new T.DirectionalLight(color,intensity);l.position.set(...pos);scene.add(l);
  }
  const shell=new T.Group();scene.add(shell);
  function solid(parent,g,x,y,z,color,metal=.08){
    const o=new T.Mesh(g,new T.MeshStandardMaterial({color,metalness:metal,roughness:.49}));
    o.position.set(x,y,z);parent.add(o);return o;
  }
  const box=(p,x,y,z,w,h,d,b,c,m)=>solid(p,new RoundedBoxGeometry(w,h,d,4,b),x,y,z,c,m);
  const disc=(p,x,y,z,r,d,c)=>{
    const o=solid(p,new T.CylinderGeometry(r,r,d,64),x,y,z,c);
    o.rotation.x=Math.PI/2;return o;
  };
  const dark=0x071123,slate=0x162b4d,rim=0x284e85;
  box(shell,0,0,-15,198,560,54,26,dark);
  box(shell,0,0,10,197,559,8,4,0x060c12);
  box(shell,0,0,25,198,560,26,13,slate);
  box(shell,0,279,4,116,8,24,4,0x0a151c);
  box(shell,98,78,-2,13,98,22,6,0x587577);
  box(shell,98,1,-2,13,36,21,5,0xffaf49);
  function mark(p,x,y,z,txt,w,h,fill='#fff4de'){
    const c=document.createElement('canvas');c.width=w*6;c.height=h*6;
    const g=c.getContext('2d');g.scale(6,6);g.strokeStyle=g.fillStyle=fill;
    g.lineCap=g.lineJoin='round';g.lineWidth=2;
    g.translate(w/2,h/2);
    if(['NETFLIX','YouTube','prime video','Disney+','hulu'].includes(txt)){
      service(g,txt,w-4);
    }else if(txt==='HOME'){
      g.beginPath();g.moveTo(-12,0);g.lineTo(0,-11);g.lineTo(12,0);g.stroke();
      g.beginPath();g.moveTo(-9,-1);g.lineTo(-9,9);g.lineTo(-2,9);g.lineTo(-2,3);g.lineTo(2,3);g.lineTo(2,9);g.lineTo(9,9);g.lineTo(9,-1);g.stroke();
    }else if(txt==='POWER'){
      g.beginPath();g.arc(0,0,9,-1,4.14);g.stroke();g.fillRect(-1,-12,2,10);
    }else if(txt==='BACK'){
      g.beginPath();g.moveTo(-4,-8);g.lineTo(-12,0);g.lineTo(-4,8);g.moveTo(-12,0);g.lineTo(12,0);g.stroke();
    }else{
      g.font=`700 ${h*.77}px DM`;g.textAlign='center';g.textBaseline='middle';g.fillText(txt,0,1,w-3);
    }
    const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;
    const label=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map,transparent:true,depthWrite:false}));
    label.position.set(x,y,z);p.add(label);
  }
  function key(x,y,w,h,c,txt,ink,fs=21){
    box(shell,x,y,38,w+6,h+6,6,3,0x09131d);
    box(shell,x,y,41,w-5,h-5,3,1,0x121e24);
    const o=new T.Group();o.position.set(x,y,45);shell.add(o);
    box(o,0,0,0,w,h,15,7,c);
    mark(o,0,0,7.7,txt,w-6,fs,ink);return o;
  }
  disc(shell,-52,236,40,22,7,0x101b26);
  disc(shell,-52,236,46,19,11,0xcd573e);mark(shell,-52,236,52,'POWER',30,30);
  for(let i=0;i<6;i++)disc(shell,27+i*6,238,38,1.7,2,0x09131a);
  const home=key(47,180,66,41,rim,'HOME',undefined,29);
  key(-47,180,66,41,rim,'BACK',undefined,29);
  disc(shell,0,70,40,79,7,dark);disc(shell,0,70,45,75,13,0x1a63ae);
  disc(shell,0,70,52,40,4,0x0d294b);disc(shell,0,70,54,35,9,0x287ad3);
  mark(shell,0,70,59,'OK',44,25);
  for(let i=0;i<4;i++){
    const a=i*Math.PI/2;
    const o=disc(shell,56*Math.sin(a),70+56*Math.cos(a),52,4,1,0xe6f3da);
    o.scale.set(1,1,1);
  }
  for(let i=0;i<3;i++){
    key((i-1)*55,-46,45,33,rim,['−','+','•••'][i]);
    key((i-1)*55,-93,45,33,rim,['<<','II','>>'][i],undefined,17);
  }
  const hero=key(0,-145,162,49,0xfff9ee,'NETFLIX',undefined,48);
  for(const [i,name] of ['prime video','YouTube','Disney+','hulu'].entries()){
    key(i%2?42:-42,i<2?-196:-239,77,36,0x172435,name,undefined,30);
  }
  box(shell,0,-256,39,34,3,2,1,0x688184);
  const post=new T.Vector3();
  return function(ctx,x,y,scale,roll,tilt,turn,lift=0,press=0,homePress=0){
    shell.position.set(x-640,360-y,0);shell.scale.setScalar(scale);
    shell.rotation.set(tilt,turn,roll,'ZXY');
    hero.position.z=45+lift-press*6;home.position.z=45-homePress*6;
    hero.rotation.set(lift*.0016,lift*.002,lift*-.001);
    r.render(scene,cam);
    ctx.save();ctx.shadowColor='#000b11a8';ctx.shadowBlur=34*ratio;ctx.shadowOffsetY=20*ratio;
    ctx.drawImage(r.domElement,0,0,1280,720);ctx.restore();
    function loc(o){
      o.getWorldPosition(post);return [640+post.x,360-post.y];
    }
    return {app:loc(hero),home:loc(home)};
  };
}
