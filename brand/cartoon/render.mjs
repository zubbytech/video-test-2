// Turns drawings into see-through PNG pictures. node render.mjs <jobs.json> <font.woff2> [chrome]
import fs from 'fs';import path from 'path';import {createRequire} from 'module';
const p=createRequire(process.env.TOOLS||import.meta.url)('puppeteer-core');
const [,,jobs,font,chrome]=process.argv;const J=JSON.parse(fs.readFileSync(jobs));const f=fs.readFileSync(font).toString('base64');
const b=await p.launch({executablePath:chrome||process.env.HYPERFRAMES_BROWSER_PATH,headless:'shell',args:['--no-sandbox']});const g=await b.newPage();
await g.setContent(`<style>@font-face{font-family:"Schibsted Grotesk";src:url(data:font/woff2;base64,${f});font-weight:400 900}*{margin:0}body{background:transparent}svg{display:block}</style><span style="font:900 9px 'Schibsted Grotesk'">x</span><div id="a"></div>`);await g.evaluate(()=>document.fonts.ready);
const meta=fs.existsSync(J.meta)?JSON.parse(fs.readFileSync(J.meta)):{};
for(const s of J.sprites){
  const pad=s.edge===false?6:24;
  const bb=await g.evaluate((q,D)=>{const a=document.getElementById('a');a.innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10">${D}<g id="m">${q}</g></svg>`;const r=document.getElementById('m').getBBox({stroke:true});return [r.x,r.y,r.width,r.height]},s.svg,J.defs);
  const sw=s.sw??16;const x=Math.floor(bb[0]-pad-sw),y=Math.floor(bb[1]-pad-sw),w=Math.ceil(bb[2]+2*(pad+sw)),h=Math.ceil(bb[3]+2*(pad+sw)),k=s.k||2;
  await g.setViewport({width:Math.ceil(w*k),height:Math.ceil(h*k)});
  await g.evaluate((q,D,v,e)=>{document.querySelector('span')?.remove();document.getElementById('a').innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" width="${v[2]*v[4]}" height="${v[3]*v[4]}" viewBox="${v[0]} ${v[1]} ${v[2]} ${v[3]}">${D}<g ${e?'filter="url(#paper)"':''}>${q}</g></svg>`},s.svg,J.defs,[x,y,w,h,k],s.edge!==false);
  await g.screenshot({path:path.join(J.out,s.name+'.png'),omitBackground:true});meta[s.name]={x,y,w,h};
}
fs.writeFileSync(J.meta,JSON.stringify(meta));
await g.setViewport({width:1920,height:1080});
for(const s of J.sets||[]){await g.evaluate((q,D)=>{document.querySelector('span')?.remove();document.getElementById('a').innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">${D}${q}</svg>`},s.svg,J.defs);await g.screenshot({path:path.join(J.setout,s.name+'.jpg'),type:'jpeg',quality:92});}
await b.close();
