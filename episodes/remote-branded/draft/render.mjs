import {chromium} from 'playwright-core';
import fs from 'node:fs';
import path from 'node:path';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {fileURLToPath} from 'node:url';

process.chdir(path.dirname(fileURLToPath(import.meta.url)));
const mode=process.argv[2];
const jordan=mode==='jordan';
const hd=jordan||mode==='hd'||mode==='thumbs';
const output=jordan?'../production/natural/':hd?'hd/':'';
const audio=jordan?output:'';
if(hd)fs.mkdirSync('hd',{recursive:true});
const width=hd?1920:1280,height=hd?1080:720;
const clock=JSON.parse(fs.readFileSync(audio+'clock.json'));
const total=Math.round(clock.at(-1).end*30);
if(total>9000)throw Error('Five minute limit');
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']});
try{
  const page=await browser.newPage({viewport:{width,height}});
  page.on('pageerror',e=>console.error(e.message));
  page.on('console',m=>{if(m.type()==='error')console.error(m.text().slice(0,300))});
  await page.route('**/*',route=>{
    const url=new URL(route.request().url());
    if(url.origin!=='http://studio.test')return route.abort();
    const name=url.pathname.slice(1);
    if(!name)return route.fulfill({contentType:'text/html',body:`<!DOCTYPE html>
      <script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js"}}</script>
      <canvas width="${width}" height="${height}"></canvas>`});
    if(!/^(art\/|node_modules\/three\/|film.js$|remote.js$)/.test(name))return route.abort();
    return route.fulfill({path:path.resolve(name)});
  });
  await page.goto('http://studio.test/');
  await Promise.race([
    page.evaluate(async data=>{window.film=await import('/film.js');await film.init(data)},clock),
    new Promise((_,reject)=>setTimeout(()=>reject(Error('Browser initialization timeout')),20000).unref())
  ]);
  async function draw(i){
    const jpg=await page.evaluate(i=>film.frame(i),i);
    return Buffer.from(jpg.split(',')[1],'base64');
  }
  if(mode==='thumbs'){
    for(const choice of ['A','B','C']){
      const jpg=await page.evaluate(c=>film.thumbnail(c),choice);
      fs.writeFileSync(`${output}Thumbnail-${choice}.jpg`,Buffer.from(jpg.split(',')[1],'base64'));
    }
  }else if(!['all','hd','jordan'].includes(mode)){
    fs.mkdirSync('proof',{recursive:true});
    for(const t of process.argv.slice(2))fs.writeFileSync(`proof/${t}.jpg`,await draw(Math.round(+t*30)));
  }else{
    const edits=await page.evaluate(()=>film.editList());
    if(edits.some(({frame},i)=>!Number.isInteger(frame)||frame>=total||frame<=(edits[i-1]?.frame??-1)))
      throw Error('Bad shot order or missing voice cue');
    fs.writeFileSync(output+'edits.json',JSON.stringify(edits,null,2));
    const args=['-n','-loglevel','error','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','pipe:0',
      '-i',audio+'Mix.wav','-i',jordan?audio+'Jordan-aligned.wav':'Local-voice.wav','-i',audio+'English.srt','-i',audio+'chapters.txt',
      '-map','0:v','-map','1:a','-map','2:a','-map','3:s','-map_chapters','4',
      '-metadata','title=Who Bought the Buttons on Your TV Remote? | Private workprint',
      '-metadata:s:a:0',jordan?'handler_name=Documentary mix':'handler_name=Documentary mix - local draft',
      '-metadata:s:a:1',jordan?'handler_name=Jordan only - original samples':'handler_name=Local narration only',
      '-metadata:s:s:0','language=eng','-disposition:a:0','default','-disposition:a:1','0','-disposition:s:0','0',
      '-c:v','libx264','-preset','veryfast','-crf','15','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-c:a:0','aac','-b:a:0',jordan?'256k':'160k','-c:a:1','alac','-c:s','mov_text','-movflags','+faststart',output+(jordan?'review.mp4':'First-Press.mp4')];
    const ff=spawn('ffmpeg',args,{stdio:['pipe','inherit','inherit']});
    const done=once(ff,'close');
    try{
      for(let i=0;i<total;i++){
        if(!ff.stdin.write(await draw(i)))await once(ff.stdin,'drain');
        if(i%600===0)console.log(i,total,new Date().toISOString());
      }
    }finally{ff.stdin.end()}
    if((await done)[0]!==0)throw Error('Encoder stopped');
  }
}finally{await browser.close()}
