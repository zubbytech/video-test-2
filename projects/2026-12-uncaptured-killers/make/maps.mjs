import fs from 'fs';import{geoMercator,geoPath}from'd3-geo';import*as T from'topojson-client';
const L=f=>JSON.parse(fs.readFileSync('/tmp/rt/node_modules/'+f));
const US=L('us-atlas/states-10m.json'),CT=L('us-atlas/counties-10m.json'),CA=L('datamaps/src/js/data/can.topo.json');
const n=f=>(f.properties||{}).name;
const M={
 i70:{b:[-99.5,36.2,-83.6,41.6],e:[[60,250],[1860,790]],t:US,o:'states',is:f=>['Kansas','Missouri','Indiana'].includes(n(f)),p:{indy:[-86.15,39.77],wichita:[-97.34,37.69],terre:[-87.41,39.47],charles:[-90.5,38.78],raytown:[-94.46,39.01],r0:[-106,39.7],r1:[-99.3,38.87],r2:[-97.6,38.85],r3:[-95.68,39.04],r4:[-94.58,39.1],r5:[-92.33,38.95],r6:[-90.5,38.79],r7:[-90.2,38.63],r8:[-88.5,39.12],r9:[-87.41,39.47],r10:[-86.15,39.77],r11:[-84.9,39.87],r12:[-83,39.96],r13:[-80.7,40.05]}},
 texas:{b:[-106.6,25.8,-84.8,41.8],e:[[820,40],[1860,1040]],t:US,o:'states',is:f=>['Texas','Indiana'].includes(n(f)),p:{fw:[-97.33,32.75],houston:[-95.37,29.76],terre:[-87.41,39.47]}},
 bc:{b:[-131.6,52.9,-121.4,56],e:[[60,215],[1860,800]],t:CA,o:null,is:f=>/British/.test(n(f)||''),p:{pr:[-130.32,54.32],terrace:[-128.6,54.52],kit:[-128.0,55.1],haz:[-127.6,55.25],smithers:[-127.17,54.78],houston:[-126.65,54.4],burns:[-125.76,54.23],fraser:[-124.85,54.06],vander:[-124.0,54.02],pg:[-122.75,53.92]}},
 li:{b:[-74.15,40.45,-72.4,41.15],e:[[200,200],[1860,790]],t:CT,o:'counties',is:f=>['36103','36059'].includes(String(f.id)),p:{gilgo:[-73.39,40.622],oak:[-73.29,40.64],jones:[-73.51,40.595],nyc:[-73.985,40.75],mass:[-73.455,40.68]}},
 va:{b:[-77.15,36.85,-76.25,37.55],e:[[760,50],[1860,1030]],t:CT,o:'counties',is:f=>String(f.id).startsWith('51'),p:{james:[-76.776,37.21],a:[-76.735,37.235],will:[-76.70,37.272],b:[-76.655,37.295],c:[-76.60,37.285],d:[-76.555,37.262],york:[-76.51,37.235],ragged:[-76.49,36.965],kent:[-77.0,37.46]}},
 mi:{b:[-87.2,41.6,-82.2,46],e:[[900,50],[1860,1030]],t:US,o:'states',is:f=>n(f)==='Michigan',p:{oak:[-83.38,42.66],detroit:[-83.05,42.33]}}};
const out={};
for(const[k,m]of Object.entries(M)){const[a,b,c,d]=m.b;const pr=geoMercator().fitExtent(m.e,{type:'MultiPoint',coordinates:[[a,b],[c,d],[a,d],[c,b]]}).clipExtent([[-60,-60],[1980,1140]]);
 const g=m.t.objects[m.o||Object.keys(m.t.objects)[0]];const G=g.geometries;
 const pa=geoPath(pr).digits(1);const hi=T.merge(m.t,G.filter(m.is));const lines=T.mesh(m.t,{type:'GeometryCollection',geometries:G},(x,y)=>x!==y);const rest=T.merge(m.t,G.filter(f=>!m.is(f)));
 out[k]={hi:pa(hi)||'',rest:pa(rest)||'',lines:pa(lines)||'',p:Object.fromEntries(Object.entries(m.p).map(([n,c])=>[n,pr(c).map(v=>+v.toFixed(1))]))};
 if(k==='mi'){const o=CT.objects.counties.geometries.filter(f=>String(f.id)==='26125');out[k].oak=pa(T.merge(CT,o));}
 if(k==='bc'){const st=US.objects.states.geometries.filter(f=>n(f)==='Alaska');out[k].rest+=pa(T.merge(US,st))||'';}
 console.log(k,out[k].hi.length,out[k].rest.length,out[k].lines.length,JSON.stringify(out[k].p));}
fs.writeFileSync(process.argv[2],JSON.stringify(out));
