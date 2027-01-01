// Prints the PERMITS list for calendars.py from the dates in later_guides.py. Run after changing a permit date: node scripts/permit-windows.mjs scripts/later_guides.py
import fs from 'fs';const t=fs.readFileSync(process.argv[2],'utf8');const i=t.indexOf("const L=[\n['Angels Landing"),j=t.indexOf('const now=new Date',i);
const src="const DAY=864e5,on=(m,d)=>Date.UTC(2027,m-1,d);"+t.slice(i,j).replace(/\\\\n/g,'\\n')+"return [L,B]";const [L,B]=new Function(src)();
const iso=x=>new Date(x).toISOString().slice(0,10),M='January February March April May June July August September October November December'.split(' '),o=[];
for(const [n,u,f] of L){const g=new Map;for(let m=3;m<13;m++){const w=f(m);if(w){const k=iso(w[0])+'|'+iso(w[1]);g.set(k,[...(g.get(k)||[]),m])}}for(const [k,ms] of g){const [a,b]=k.split('|');o.push([n,u,a,b,ms.length>1?M[ms[0]-1]+' to '+M[ms.at(-1)-1]:M[ms[0]-1]])}}
for(const [n,u,f] of B){const g=new Map;for(let m=3;m<13;m++){const w=f(m);if(w)g.set(iso(w),[...(g.get(iso(w))||[]),m])}for(const [a,ms] of g)o.push([n,u,a,'',ms.length>1?M[ms[0]-1]+' to '+M[ms.at(-1)-1]:M[ms[0]-1]])}
console.log(o.map(x=>'    '+'('+x.map(y=>"'"+y+"'").join(', ')+'),').join('\n'));
