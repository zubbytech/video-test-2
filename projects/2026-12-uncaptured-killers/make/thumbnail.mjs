// Two thumbnail choices. Run from a folder with puppeteer-core: node thumbnail.mjs <project folder>/
import fs from 'fs';import p from 'puppeteer-core';
const D=process.argv[2];const b64=f=>fs.readFileSync(D+f).toString('base64');const im=f=>'data:image/jpeg;base64,'+b64('edit/assets/art/'+f+'.jpg');
const C='#F2E9D0',I='#101113';
const words=(a,b,sa,sb,ya,yb)=>`<g fill="${C}" font-weight="800" letter-spacing="-5"><text x="48" y="${ya}" font-size="${sa}">${a}</text><text x="48" y="${yb}" font-size="${sb}">${b}</text></g>`;
const V={
 'thumbnail-a':`<image href="${im('crowd')}" x="-235" y="-330" width="1960" height="1102.5" opacity=".38"/><g mask="url(#m)"><image href="${im('crowd')}" x="-235" y="-330" width="1960" height="1102.5" filter="url(#hi)"/></g><rect width="860" height="720" fill="url(#g)"/>${words('WALKING','AMONG US',176,148,338,482)}`,
 'thumbnail-b':`<image href="${im('nightroad')}" x="-120" y="-150" width="1560" height="877.5" filter="url(#hi2)"/><rect width="1280" height="720" fill="url(#t)"/>${words('WHO GOT','AWAY?',176,250,186,392)}`};
const b=await p.launch({executablePath:'/tmp/bin/chrome',headless:'shell',args:['--no-sandbox']});
for(const[k,s]of Object.entries(V)){
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" font-family="'Schibsted Grotesk'"><defs><linearGradient id="g"><stop offset="0" stop-color="${I}" stop-opacity=".97"/><stop offset=".6" stop-color="${I}" stop-opacity=".8"/><stop offset="1" stop-color="${I}" stop-opacity="0"/></linearGradient><linearGradient id="t" x2="0" y2="1"><stop offset="0" stop-color="${I}" stop-opacity=".85"/><stop offset=".62" stop-color="${I}" stop-opacity="0"/></linearGradient><filter id="bl"><feGaussianBlur stdDeviation="26"/></filter><mask id="m"><ellipse cx="1050" cy="370" rx="112" ry="345" fill="#fff" filter="url(#bl)"/></mask><filter id="hi"><feComponentTransfer><feFuncR type="gamma" exponent=".62"/><feFuncG type="gamma" exponent=".62"/><feFuncB type="gamma" exponent=".62"/></feComponentTransfer></filter><filter id="hi2"><feComponentTransfer><feFuncR type="gamma" exponent=".75"/><feFuncG type="gamma" exponent=".75"/><feFuncB type="gamma" exponent=".75"/></feComponentTransfer></filter></defs><rect width="1280" height="720" fill="${I}"/>${s}</svg>`;
 const g=await b.newPage();await g.setViewport({width:1280,height:720});
 await g.setContent(`<style>@font-face{font-family:"Schibsted Grotesk";src:url(data:font/woff2;base64,${b64('edit/assets/fonts/schibsted-grotesk.woff2')});font-weight:400 900}*{margin:0}svg{display:block}</style>`+svg);
 await g.evaluate(()=>document.fonts.ready);await g.screenshot({path:D+'graphics/'+k+'.png'});}
await b.close();
