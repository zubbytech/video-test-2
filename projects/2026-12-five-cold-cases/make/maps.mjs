import fs from 'fs';import{geoMercator,geoPath}from'd3-geo';import*as T from'topojson-client';
const L=f=>JSON.parse(fs.readFileSync('/tmp/rt/node_modules/'+f));
const W50=L('world-atlas/countries-50m.json'),US=L('us-atlas/states-10m.json'),CT=L('us-atlas/counties-10m.json');
const M={
 germany:{b:[5.5,47,15.2,55.2],e:[[980,50],[1880,1030]],t:W50,o:'countries',hi:['Germany'],p:{munich:[11.575,48.137],farm:[11.32,48.58],berlin:[13.4,52.52]}},
 australia:{b:[112,-44,154,-10],e:[[840,70],[1860,1010]],t:W50,o:'countries',hi:['Australia'],p:{adelaide:[138.6,-34.93],melbourne:[144.96,-37.81],somerton:[138.51,-34.99]}},
 nw:{b:[-124.9,44.2,-117,49],e:[[760,60],[1880,1020]],t:US,o:'states',hi:['Washington','Oregon'],p:{portland:[-122.6,45.59],seattle:[-122.31,47.45],jump:[-122.55,45.95],tena:[-122.76,45.72],south:[-122.9,43.2]}},
 bay:{b:[-123.1,37.55,-121.6,38.75],e:[[860,60],[1880,1020]],t:CT,o:'counties',hi:['06'],p:{lake:[-122.1444,38.0949],blue:[-122.1908,38.1262],berry:[-122.2313,38.5637],sf:[-122.4571,37.7887]}},
 ca:{b:[-124.5,32.4,-114.2,42],e:[[960,50],[1880,1030]],t:US,o:'states',hi:['California'],p:{bay:[-122.3,38.0],vista:[-117.24,33.2]}},
 wv:{b:[-82.8,37.1,-77.6,40.7],e:[[900,70],[1860,1010]],t:US,o:'states',hi:['West Virginia'],p:{fay:[-81.1,38.05]}}};
const out={};
for(const[k,m]of Object.entries(M)){const[a,b,c,d]=m.b;const pr=geoMercator().fitExtent(m.e,{type:'MultiPoint',coordinates:[[a,b],[c,d],[a,d],[c,b]]}).clipExtent([[-60,-60],[1980,1140]]);
 const g=m.t.objects[m.o];const is=f=>k==='bay'?String(f.id).startsWith('06'):m.hi.includes(f.properties.name);
 const pa=geoPath(pr).digits(1);const hi=T.merge(m.t,g.geometries.filter(is));
 const sub={type:'GeometryCollection',geometries:g.geometries};
 const lines=T.mesh(m.t,sub,(x,y)=>x!==y);const rest=T.merge(m.t,g.geometries.filter(f=>!is(f)));
 out[k]={hi:pa(hi)||'',rest:pa(rest)||'',lines:pa(lines)||'',p:Object.fromEntries(Object.entries(m.p).map(([n,c])=>[n,pr(c).map(v=>+v.toFixed(1))]))};
 console.log(k,out[k].hi.length,out[k].rest.length,out[k].lines.length,JSON.stringify(out[k].p));}
fs.writeFileSync(process.argv[2],JSON.stringify(out));
