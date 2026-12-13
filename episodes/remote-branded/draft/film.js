import {makeRemote,service} from './remote.js';

const canvas=document.querySelector('canvas'),g=canvas.getContext('2d',{alpha:false});
const ink='#072044',night='#03132c',paper='#f4faff',gold='#ffc342',mint='#72c9ff',rust='#277acc';
const pi=Math.PI, sin=Math.sin,cos=Math.cos,clamp=v=>Math.max(0,Math.min(1,v));
const ease=v=>{v=clamp(v);return v*v*(3-2*v)};
let clock,remote,t,u,id,len,marks,grain;
export async function init(data){
  clock=data;
  for(const [i,name] of [[1,'Display'],[2,'Text'],[3,'DM']]){
    const face=new FontFace(name,`url(/art/${i}.ttf)`);
    document.fonts.add(await face.load());
  }
  const noise=document.createElement('canvas');noise.width=noise.height=200;
  const a=noise.getContext('2d'),d=a.createImageData(200,200);
  let seed=55;
  for(let k=0;k<d.data.length;k+=4){
    seed=16807*seed%2147483647;d.data.fill(seed%255,k,k+3);d.data[k+3]=10;
  }
  a.putImageData(d,0,0);grain=g.createPattern(noise,'repeat');
  const ratio=canvas.width/1280;
  g.setTransform(ratio,0,0,ratio,0,0);
  remote=makeRemote(ratio);
}
function group(x,y,s,fn,rot=0,alpha=1){
  g.save();g.translate(x,y);g.scale(s,s);g.rotate(rot);g.globalAlpha*=clamp(alpha);fn();g.restore();
}
function box(x,y,w,h,c,r=0){
  if(!r){g.fillStyle=c;g.fillRect(x,y,w,h);return}
  g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=c;g.fill();
}
function dot(x,y,r,c){g.beginPath();g.arc(x,y,r,0,2*pi);g.fillStyle=c;g.fill()}
function path(points,color,width=0){
  g.beginPath();for(let i=0;i<points.length;i+=2)g.lineTo(points[i],points[i+1]);
  if(width){g.strokeStyle=color;g.lineWidth=width;g.lineJoin=g.lineCap='round';g.stroke()}
  else{g.closePath();g.fillStyle=color;g.fill()}
}
function label(str,x,y,size,c=paper,align='left',font='DM',max=1120){
  g.font=`${size}px ${font}`;g.fillStyle=c;g.textAlign=align;g.textBaseline='middle';g.fillText(str,x,y,max);
}
function head(str,x,y,size,c=paper,max=1080,align='left'){label(str,x,y,size,c,align,'Display',max)}
function grad(x,y,X,Y,...colors){
  const f=g.createLinearGradient(x,y,X,Y);colors.forEach((c,i)=>f.addColorStop(i/(colors.length-1),c));return f;
}
function bg(){
  const x=810+170*sin(t*.68),f=g.createRadialGradient(x,300,20,x,300,940);
  f.addColorStop(0,'#124984');f.addColorStop(1,'#031633');box(0,0,1280,720,f);
}
const go=(a,d=.8)=>ease((u-a)/d);
const at=(j,d=.8)=>go(marks[j],d);
function flag(str,x=76,y=110,c=gold){
  box(x,y-9,5,18,c);label(str,x+16,y,19,c);
}
function credit(str){label(str,1200,618,16,'#cadbd4','right','Text')}
function caption(str,x,y,w,c=ink,fill=paper){
  box(x-w/2,y-22,w,44,fill,8);label(str,x,y,21,c,'center');
}
function pulse(x,y,s){
  if(s<0||s>1)return;
  g.save();g.globalAlpha=1-s;g.beginPath();g.arc(x,y,18+s*70,0,2*pi);g.strokeStyle=gold;g.lineWidth=5;g.stroke();g.restore();
}
function landscape(kind,time){
  const dusk=kind===0,train=kind===2;
  box(0,0,960,540,grad(0,0,0,400,...(dusk?['#082858','#2175bc','#acdcff']:train?['#08192a','#124582','#337dc5']:['#13569c','#67b2ea','#d0ecff'])));
  dot(685-3*time,166+time*2,train?48:84,train?'#fff7c4':'#ffe39a');
  for(let i=0;i<19;i++)box(((i*303+time*(6+i%3))%1200)-200,54+i*12,62+i*4,3+i%5,'#fff3ce39',6);
  for(let j=0;j<4;j++){
    const col=['#3378aa','#215e99','#103c77','#0b2650'][j];
    const pts=[-10,560];
    for(let x=-10;x<=980;x+=5){
      const h=x+time*(j+1)**2*1.8+210*j;
      const y=208+65*j+sin(h*.013)*61+cos(h*.025)*17+sin(h*.058)*4+sin(h*.21)*2;
      pts.push(x,y);
    }
    path([...pts,980,560],col);
    if(!dusk&&!train){
      for(let k=0;k<84;k++){
        const x=k*13-((time*6*(j+1))%13),y=pts[2*Math.max(1,Math.min(196,Math.floor((x+10)/5)))+1]+9;
        path([x-6,y,x,y-8-(k*7%13)-j*5,x+6,y],col);
      }
    }
  }
  if(dusk){
    box(0,363,960,177,grad(0,355,0,540,'#4079b9','#1b437a','#081838'));
    for(let i=0;i<100;i++)box(640+sin(i*4.41+time*.45)*(30+i*.95),364+i*1.64,10+32*(1+sin(i*37+time)),1+i%3,'#ffcd7b99');
    group(290+time*14,421+sin(time)*3,1,()=>{
      path([-53,0,55,0,36,14,-34,14],night);path([0,-117,-1,-10,-50,-10],paper);
      path([5,-81,40,-10,5,-10],gold);box(0,-124,3,132,ink);
    });
    for(let k=0;k<6;k++){const x=256+time*18+k*38,y=117+sin(k*6.8)*26;path([x-10,y,x,y+5*cos(time*3+k),x+10,y],night,2)}
  }else if(train){
    for(let i=0;i<6;i++)group(i*210+((time*100)%210)-210,355,1,()=>{
      box(0,0,207,79,rust,8);box(1,9,205,40,ink);box(0,54,207,4,gold);
      for(let k=0;k<7;k++)box(9+k*28,15,21,23,k===3?rust:paper,2);
    });
    box(0,428,960,112,night);for(let i=0;i<13;i++)box(i*90-(time*160%90),399,6,143,night);
  }else{
    path([0,505,960,57],ink,4);
    group(300+time*25,365-time*11.67,1,()=>{
      box(-4,-5,8,62,ink);box(-52,46,104,87,gold,18);box(-48,55,96,44,night,9);
      for(let i=-1;i<=1;i++)box(i*30-12,60,24,31,'#6a99a1',2);
      box(-35,112,70,4,gold);box(-13,-6,26,10,ink,4);
    });
  }
}
function view(x,y,w,draw,r=12){
  group(x,y,w/960,()=>{g.beginPath();g.roundRect(0,0,960,540,r);g.clip();draw()});
}
function menu(time,select,ad,arrival=1){
  box(0,0,960,540,grad(0,0,960,540,'#172f43','#091121'));
  label('Home',44,54,37);label('8:15 PM',914,54,21,paper,'right');
  view(42,93,876,()=>group(0,-161,1,()=>landscape(2,time)),20);
  box(42,94,876,285,grad(42,100,870,100,'#050c1bd9','#050c1b00'));
  group(70,151,arrival,()=>{
    caption('SPONSORED',72,0,144,night,gold);head('NIGHT LINE',0,90,86);
    label('Watch the premiere',0,151,24);
  },0,ad);
  box(0,364,960,176,'#0c1a2c');
  const titles=['prime video','YouTube','NETFLIX','Disney+','hulu'];
  for(const [i,name] of titles.entries()){
    box(41+178*i,397,164,106,[ink,'#1e2e44',paper,'#122757','#072833'][i],11);
    group(123+178*i,450,1,()=>service(g,name,146));
  }
  g.beginPath();g.roundRect(35+178*select,390,176,120,14);g.strokeStyle=gold;g.lineWidth=5;g.stroke();
}
function tv(x,y,w,draw){
  const h=w*9/16;
  path([x+48,y+h+26,x+98,y+h-2,x+w-98,y+h-2,x+w-48,y+h+26],'#070f14',10);
  g.save();g.shadowColor='#0009';g.shadowBlur=30;g.shadowOffsetY=12;
  box(x-13,y-13,w+26,h+26,'#040e15',15);g.restore();
  view(x,y,w,draw,5);dot(x+w/2,y+h+7,2,mint);
}
function room(store,time){
  bg();
  if(store){
    for(let j=-1;j<2;j++)for(let i=-2;i<=2;i++){
      const w=490+time*9,x=640-w/2+i*(w+53)+110*sin(time*.31);
      const y=362-w*.28125+j*(w*.5625+73);
      if(x>1280||x+w<0||y>720||y+w*.56<0)continue;
      tv(x,y,w,()=>landscape((j+i+6)%3,time));
      box(x+w-128,y+w*.5625+8,108,41,gold);label('4K    UHD',x+w-73,y+w*.5625+29,18,ink,'center');
    }
  }else{
    group(640,360,1+.006*time,()=>{
      g.translate(-640,-360);
      box(0,548,1280,172,'#071926');
      for(let i=0;i<11;i++)box(0,560+i*19,1280,1,'#243c44');
      box(65,64,190,382,night);
      view(74,74,645,()=>landscape(2,time),0);
      box(255,60,465,397,'#0c2b53');box(158,65,10,380,night);box(61,204,198,10,night);
      for(let i=0;i<2;i++)box(319+i*599,562,22,51,'#654233');
      box(295,492,680,83,ink,8);box(289,484,692,12,mint,5);
      for(let i=0;i<3;i++){box(302+i*220,500,215,65,'#21568d',4);box(389+220*i,517,39,4,ink)}
      box(1080,264,7,318,'#e2af6b');box(1035,581,93,12,night);
      const light=g.createRadialGradient(1084,225,18,1084,225,225);
      light.addColorStop(0,'#ffcd7aa1');light.addColorStop(1,'#ffb45000');box(852,0,428,480,light);
      path([1028,144,1138,144,1177,265,989,265],paper);
      tv(324,111,628,()=>id===5?landscape(0,time):menu(time,2,1));
      for(let i=0;i<2;i++)box(-36+i*689,605+i*15,695,180,'#20394a',68);
    });
  }
  box(0,653,1280,67,night);label('ILLUSTRATION',640,684,15,paper,'center');
}

// Each row starts on a spoken beat. Integers index sentence onsets, decimals are inserts.
const shots=[
  [[0,'near'],[1,'grab'],[2,'logos'],[3,'sold']],
  [[0,'wall'],[1,'box'],[4.1,'double'],[2,'bill']],
  [[0,'boat'],[1,'pause'],[2,'home']],
  [[0,'tiles'],[1,'promoted'],[2,'train']],
  [[0,'rewind'],[1,'room'],[2,'press'],[3,'netflix']],
  [[0,'missing'],[1,'skip']],
  [[0,'price'],[1,'date'],[6.4,'dollar'],[2,'old']],
  [[0,'coin'],[1,'grid'],[4.4,'multiply'],[2,'million']],
  [[0,'return'],[1,'train'],[2,'ad']],
  [[0,'catch'],[1,'jump'],[2,'both']],
  [[0,'signup'],[1,'receipt'],[4.3,'split'],[2,'calendar'],[10.1,'living']],
  [[0,'money'],[1,'name'],[2,'quarter'],[7.1,'hardware'],[3,'profit']],
  [[0,'sources'],[1,'unknown']],
  [[0,'who'],[1,'buyer'],[2,'deal'],[6.1,'value'],[3,'reason'],[4,'ads']],
  [[0,'wall'],[1,'aisle'],[4.4,'store'],[2,'sofa'],[9.4,'promoted'],[11.7,'boat']],
  [[0,'back'],[1,'shortcut'],[2,'options'],[6.4,'out']],
  [[0,'credits']]
];
let s,progress;
function big(text,y=350,size=134,color=paper){
  head(text,640,y+10*(1-ease(s/.22)),size,color,1110,'center');
}
function side(a,b){
  head(a,80,296,91,paper,524);head(b,80,393,98,gold,525);
}
function cap(x,y,w=212){
  const h=w*.45;
  box(x-w/2-8,y-h/2-5,w+16,h+32,night,w*.148);
  box(x-w/2,y-h/2+6,w,h+10,'#7691af',w*.1);
  box(x-w/2,y-h/2,w,h,grad(0,y-h/2,0,y+h/2,'#fff','#dee6f2'),w*.1);
  group(x,y,1,()=>service(g,'NETFLIX',w*.91));
}
function keyShot(angle,lift=0,press=0){
  const rot=angle+.08*sin(1.5*s);
  const k=remote(g,923+13*sin(s),-32+23*progress,2.15+.09*progress,rot,-.27,.15+.07*progress,lift,press);
  if(press>0)pulse(...k.app,s*2);
}
function screen(kind,time,scale=1){
  const w=925*scale;
  tv(640-w/2,350-w*.28125,w,()=>{
    if(kind==='menu')menu(time,2,1);
    else{
      landscape(kind,time);
      if(kind===1)group(101,66,1,()=>{box(-75,-30,150,60,paper,8);service(g,'NETFLIX',135)});
      if(kind===0){
        box(63,483,835,5,'#ffffff80');box(63,483,410+time*5,5,gold);dot(473+time*5,485,9,gold);
      }
    }
  });
}
function phoneMark(){label('ILLUSTRATION   /   NOT ACTUAL DEVICE FOOTAGE',640,661,17,mint,'center')}
function coin(x,y,r){
  group(x,y,r/100,()=>{
    dot(0,8,100,'#aa6419');dot(0,0,100,gold);dot(0,0,89,'#bf7c22');dot(0,0,83,'#ffda74');
    for(let i=0;i<36;i++)dot(94*cos(i*pi/18),94*sin(i*pi/18),2,'#fff5cc');
    head('$',0,-4,131,ink,140,'center');
  },sin(t*2)*.06);
}
function arrows(x,y,width,q){
  const end=x+width*q;
  path([x,y,end,y],mint,4);
  path([end-14,y-11,end+3,y,end-14,y+11],mint,5);
}
function bars(mode){
  const teaser=mode==='double',a=mode==='hardware'?ease(s/1.15):1;
  const b=mode==='hardware'?0:ease(s/.76);
  flag('VIZIO   /   Q3 2021',92,112);
  head('GROSS PROFIT',92,188,71);
  for(const [i,str] of ['Devices','Platform+'].entries()){
    const y=309+i*119,v=i?57.3:25.6,q=i?b:a;
    label(str,92,y,31,i?gold:paper);
    box(306,y-30,609,60,'#0a2447',8);
    const w=609*v*q/57.3;
    if(w>0)box(306,y-30,w,60,i?gold:mint,7);
    if(!teaser&&q>.3)head('$'+v.toFixed(1)+'M',330+w,y,52,paper,245);
  }
  if(mode!=='hardware')group(0,0,.99,()=>{
    head('2.24×',95,558,82,gold);label('as much gross profit',271,561,30);
  },0,ease((s-.62)/.35));
  credit('The Verge   /   Nov 2021');
}
function pathways(both){
  const a=ease(s/.66);
  for(const [i,y] of [247,492].entries()){
    view(92,y-77,266,()=>landscape(0,s+2));
    arrows(384,y,492,ease((s-i*.17)/.65));
    if(i===0)view(498,y-82,295,()=>menu(s,2,1));
    else cap(643,y-8,158);
    view(917,y-76,266,()=>landscape(1,s+3));
    if(both)coin(793,y-52,43*a);
  }
  flag(both?'TWO PAID PLACEMENTS':'HOME    /    SHORTCUT');
}
function repeatKeys(){
  for(let i=0;i<70;i++){
    const a=ease((s-.012*i)/.4);
    group(129+(i%10)*114,126+Math.floor(i/10)*77,a,()=>cap(0,0,83));
  }
}
function paint(name){
  const q=ease(s/.6),p=progress;
  bg();
  switch(name){
    case 'near':
      remote(g,905+42*q,364,1.55-.57*ease(s/1.5),-.63+.45*q,-.4,.5-.36*q);
      side('GOT YOUR','REMOTE?');break;
    case 'grab':
      remote(g,626,414-69*q,1.18+.38*q,-1.53+.17*p,-.38,.25);break;
    case 'logos':keyShot(-.18);side('SEE THOSE','LOGOS?');break;
    case 'sold':
      keyShot(.08,126*ease(s/.83));side('THAT SPOT','IS FOR SALE.');
      flag('BRANDED SHORTCUTS');break;
    case 'wall':case 'aisle':room(true,s*2);break;
    case 'box':screen(1,s,1.02-.27*q);caption('THE TV',640,563,144,ink,gold);break;
    case 'double':case 'hardware':case 'profit':bars(name);break;
    case 'bill':remote(g,902,350,.96,-.22,-.1,.1+.38*p);side('WHAT DID','YOU BUY?');break;
    case 'boat':screen(0,s,1+.13*p);break;
    case 'pause':
      screen(0,2.7,1.1);dot(640,350,66,night);box(619,325,14,50,paper);box(647,325,14,50,paper);break;
    case 'home':{
      const k=remote(g,822,679,2.14,-.32,-.19,.28,0,0,sin(pi*q));
      pulse(...k.home,s*1.3);head('HOME',79,350,133,gold);break;
    }
    case 'tiles':screen('menu',s,.96+.08*q);break;
    case 'promoted':case 'ad':
      group(640,319,1.07+.09*p,()=>{view(-480,-270,960,()=>menu(s*1.8,2,1))});
      if(name==='ad')group(865,296,.74+.26*q,()=>caption('PAID PLACEMENT',0,0,230,ink,gold));
      break;
    case 'train':screen(2,4*s,1.05+.1*p);break;
    case 'rewind':
      screen(s<.4?2:s<.86?'menu':0,8-s*7,1);
      for(let i=0;i<2;i++){const x=665-67*i;path([x-42,353,x+18,309,x+18,397],paper)}
      break;
    case 'room':case 'living':case 'sofa':room(false,s*2);break;
    case 'press':case 'shortcut':{
      const press=name==='press'?Math.max(0,s-(clock[4].press??1.89)):s;
      keyShot(-.12,0,sin(pi*ease(press/.45)));
      side('ONE','PRESS.');break;
    }
    case 'netflix':screen(1,s,1+.12*p);break;
    case 'missing':
      screen('menu',s,1-.75*ease(s/1.5));break;
    case 'skip':case 'both':pathways(name==='both');break;
    case 'price':
      keyShot(-.2,126*q);side('HOW MUCH','FOR ONE?');break;
    case 'date':
      big('2019',333,236,gold);label('Reported button pricing',640,515,34,paper,'center');break;
    case 'dollar':case 'old':
      flag('2019   /   REPORTED FEE');
      if(name==='dollar'){
        coin(263,350,122+13*q);head('$1',491,298,194,gold);label('per customer, per button',498,463,43);
      }else{
        keyShot(.04,103*q);head('2019 PRICE',77,280,97,gold);head('NOT TODAY’S RATE',77,395,67);
      }
      credit('Bloomberg, as reported by The Verge  /  2020');break;
    case 'coin':coin(640,353,128-65*p);break;
    case 'grid':repeatKeys();break;
    case 'multiply':case 'million':
      flag('EXAMPLE   /   HYPOTHETICAL');
      if(name==='multiply'){big('1,000,000',290,153);big('CUSTOMERS  ×  $1',439,73,gold)}
      else{
        big('$'+Math.round(1000000*ease(s/.52)).toLocaleString('en-US'),321,147,gold);
        big('ZERO PRESSES',491,62);
      }
      break;
    case 'return':screen('menu',s,1.11-.18*q);break;
    case 'catch':case 'jump':
      if(name==='catch')tv(96,186,578,()=>menu(s,2,1));
      else cap(365,341,353);
      arrows(707,351,201,q);coin(1034,351,82);
      label(name==='catch'?'Home screen ad':'Shortcut button',374,570,30,paper,'center');
      label('Platform',1034,570,30,paper,'center');break;
    case 'signup':
      screen(1,s,.95);caption('SUBSCRIBE',640,430,253,ink,gold);pulse(640,430,s*.85);break;
    case 'receipt':case 'split':
      flag('SUBSCRIPTION    /    THROUGH THE PLATFORM');
      coin(251,351,105);arrows(406,351,162,q);
      if(name==='receipt')head('MONTHLY BILL',629,350,74);
      else for(let i=0;i<2;i++){
        const y=351+(i?1:-1)*107*q;
        path([570,351,616,y,683,y],mint,4);
        label(i?'Platform share':'Streaming service',732,y,37,i?gold:paper);
      }
      credit('Illustration   /   Terms vary by agreement');break;
    case 'calendar':
      for(let k=0;k<4;k++)group(214+285*k,331,ease((s-k*.39)/.4),()=>{
        box(-117,-130,234,255,ink,20);box(-117,-130,234,55,rust,16);
        label(['JAN','FEB','MAR','APR'][k],0,-100,28,paper,'center');coin(0,21,54);
      });break;
    case 'money':big('WHAT DOES IT',278,99);big('ADD UP TO?',393,119,gold);break;
    case 'name':big('VIZIO',340,180);break;
    case 'quarter':big('Q3  2021',340,165,gold);big('JULY – SEPTEMBER',491,46);break;
    case 'sources':
      for(const [i,text] of ['ADS','SUBSCRIPTIONS','BUTTONS','MORE'].entries()){
        group(195+296*i,337,ease((s-.78*i)/.35),()=>{
          if(i===0)view(-120,-67,240,()=>landscape(2,s));
          else if(i===2)cap(0,-5,186);
          else if(i===1)coin(0,0,63);
          else head('+',0,-12,150,mint,130,'center');
          head(text,0,151,36,paper,261,'center');
        });
      }break;
    case 'unknown':
      cap(914,345+16*sin(2*s),322);
      side('BUTTONS','ALONE?');label('No separate figure disclosed.',82,511,29);break;
    case 'who':screen(1,s,.87);caption('WHO WANTED TO BUY VIZIO?',640,354,408,ink,gold);break;
    case 'buyer':big('Walmart',337,163);break;
    case 'deal':case 'value':
      flag('FEBRUARY 2024   /   DEAL ANNOUNCEMENT');
      if(name==='deal'){
        head('Walmart',85,349,94);arrows(488,355,229,q);head('VIZIO',819,349,102);
      }else{big('$2.3 BILLION',309,148,gold);big('APPROXIMATE EQUITY VALUE',458,46)}
      credit('Walmart   /   February 20, 2024');break;
    case 'reason':big('WHY?',357,163);break;
    case 'ads':big('ADVERTISING.',355,129,gold);break;
    case 'store':screen(0,s,.8+.19*p);caption('IN THE STORE',640,550,225,ink,gold);break;
    case 'back':remote(g,630,354,1,-.39+.36*q,-.2,.28);break;
    case 'options':
      for(let i=0;i<3;i++){
        const x=114+i*365;
        view(x,230,321,()=>landscape(i,s));
        if(i!==1)box(x,230,321,181,`rgba(3,22,51,${ease(s/2)})`);
      }
      cap(640,485,179);break;
    case 'out':keyShot(-.2,105*(1-ease(s/1.62)));side('ONE LESS','CHOICE.');break;
    case 'credits':
      flag('SOURCES   /   PRIVATE CUT');
      for(const [i,str] of ['The Verge   /   2020, citing Bloomberg (2019)','Roku   /   FY2025 annual report, p. 3','The Verge   /   Vizio Q3 2021 results','Walmart   /   February 2024 announcement'].entries())
        label(str,78,206+66*i,31);
      label('Original illustrations and score   /   '+(clock[0].narrator??'Local Kokoro read'),80,551,23,mint);
      break;
    default:throw Error(name);
  }
  if(['near','grab','logos','sold','home','tiles','promoted','press','netflix','rewind','catch','jump','shortcut','out','ad','return','skip','both','back','options','price'].includes(name))phoneMark();
}
function scheduleFor(c){
  return shots[c.id-1].map(([m,n])=>[c.inserts?.[n]??(Number.isInteger(m)?(m?c.marks[m]:0):m),n]);
}
export function editList(){
  return clock.flatMap(c=>scheduleFor(c).map(([offset,name])=>({
    beat:c.id,name,frame:Math.ceil((c.start+offset)*30)
  })));
}
export function thumbnail(choice){
  t=1;s=1;progress=.5;
  bg();
  if(choice==='A'){
    const key=remote(g,978,-220,3.38,-.24,-.32,.12,64).app;
    group(340,360,1,()=>{
      g.shadowBlur=44;g.shadowColor='#000915ac';g.shadowOffsetY=18;
      path([-273,-142,122,-142,252,-30,252,30,122,142,-273,142],gold);
      g.shadowColor='transparent';dot(203,0,20,night);dot(203,0,10,paper);
      head('SOLD',-60,-18,213,ink,370,'center');
      for(let i=0;i<68;i++)box(-235+5*i,94,1.5+(i*7%3),21,ink);
    },-.17);
    const [x,y]=[key[0]-103,key[1]+4];
    g.beginPath();g.moveTo(540,326);g.bezierCurveTo(548,211,640,285,x,y);
    g.strokeStyle=paper;g.lineWidth=8;g.stroke();
    dot(x,y,12,ink);dot(x,y,6,paper);
  }else if(choice==='B'){
    tv(472,114,735,()=>menu(2,2,1));
    head('SKIP',65,188,165);head('THIS',65,337,165,gold);
    group(407,522,1,()=>cap(0,0,363),-.2);
    g.beginPath();g.moveTo(606,534);g.quadraticCurveTo(1085,721,1085,329);
    g.strokeStyle=gold;g.lineWidth=24;g.lineCap='round';g.stroke();
    path([1018,352,1088,251,1148,362],gold);
  }else{
    for(const [i,who] of ['YOU','THE APP'].entries()){
      group(309+i*662,360,1,()=>{
        g.shadowColor='#00071399';g.shadowBlur=38;g.shadowOffsetY=18;
        box(-206,-236,412,453,paper,6);g.shadowColor='transparent';
        for(let k=0;k<16;k++)path([-206+k*25.75,215,-193+k*25.75,231,-180+k*25.75,215],paper);
        label('BUYER',0,-172,39,ink,'center');
        head(who,0,-77,114,ink,363,'center');
        g.setLineDash([12,9]);path([-165,1,165,1],rust,4);g.setLineDash([]);
        head(i?'BUTTON':'REMOTE',0,65,74,ink,346,'center');
        for(let k=0;k<61;k++)box(-154+k*5,136,1.5+(k*13%3),38,ink);
      },i?.115:-.115);
    }
    remote(g,640,340,1.22,-.14,-.2,.1,48);
  }
  box(0,0,1280,720,grain);
  return canvas.toDataURL('image/jpeg',.96);
}
export function frame(i){
  t=i/30;
  const c=clock.find(a=>t<a.end)||clock.at(-1);
  u=t-c.start;id=c.id;marks=c.marks;len=c.end-c.start;
  const schedule=scheduleFor(c);
  const j=schedule.findLastIndex(([a])=>a<=u);
  const [start,name]=schedule[j];s=u-start;
  progress=clamp(s/((schedule[j+1]?.[0]??len)-start));
  group(640,360,1+.035*progress,()=>{g.translate(-640,-360);paint(name)});
  box(0,0,1280,720,grain);
  return canvas.toDataURL('image/jpeg',.94);
}
