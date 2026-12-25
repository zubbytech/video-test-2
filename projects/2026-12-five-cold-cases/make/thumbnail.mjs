// Five stacked case folders, the top one open. Run: node thumbnail.mjs (needs puppeteer-core and Chrome)
import fs from 'fs';import p from 'puppeteer-core';
const D=process.argv[2];const b64=(f)=>fs.readFileSync(D+f).toString('base64');
const C='#F2E9D0',I='#101113';
const folder=(x,y,r,f,s,sw=5)=>`<g transform="translate(${x} ${y}) rotate(${r})"><path d="M-250 -176H-92L-66 -210H92L112 -176H250V190H-250Z" transform="scale(1.02)" fill="${f}" stroke="${s}" stroke-width="${sw}" stroke-linejoin="round"/></g>`;
const svg=`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1280" height="720" viewBox="0 0 1280 720" font-family="'Schibsted Grotesk'">
<defs><clipPath id="c"><rect x="-216" y="-160" width="432" height="300"/></clipPath></defs>
<rect width="1280" height="720" fill="${I}"/>
<g transform="translate(110 -46) scale(.9)">
${folder(985,470,-13,'#B9AF94',I)}${folder(1000,448,9,'#CFC5A8',I)}${folder(978,424,-6,'#B9AF94',I)}${folder(992,400,5,'#CFC5A8',I)}
<g transform="translate(985 372) rotate(-3)">
 <path d="M-262 -190H-96L-68 -228H100L122 -190H262V196H-262Z" fill="#DDD3B6" stroke="${I}" stroke-width="5" stroke-linejoin="round"/>
 <g transform="translate(0 -28) rotate(2.5)"><rect x="-232" y="-176" width="464" height="332" fill="#FFFDF4" stroke="${I}" stroke-width="4"/><image clip-path="url(#c)" href="data:image/jpeg;base64,${b64('edit/assets/art/footprints.jpg')}" x="-300" y="-200" width="640" height="360" preserveAspectRatio="xMidYMid slice"/></g>
 <path d="M-262 196L-300 92H224L262 196Z" fill="${C}" stroke="${I}" stroke-width="5" stroke-linejoin="round"/>
</g>
</g>
<g fill="${C}" font-weight="800" letter-spacing="-5"><text x="56" y="322" font-size="196">STILL</text><text x="56" y="466" font-size="126">UNSOLVED</text></g>
</svg>`;
const f=D+'graphics/thumbnail';fs.writeFileSync(f+'.svg',svg);
const b=await p.launch({executablePath:'/tmp/bin/chrome',headless:'shell',args:['--no-sandbox']});const g=await b.newPage();
await g.setViewport({width:1280,height:720});
await g.setContent(`<style>@font-face{font-family:"Schibsted Grotesk";src:url(data:font/woff2;base64,${b64('edit/assets/fonts/schibsted-grotesk.woff2')});font-weight:400 900}*{margin:0}svg{display:block}</style>`+svg);
await g.evaluate(()=>document.fonts.ready);await g.screenshot({path:f+'.png'});await b.close();
