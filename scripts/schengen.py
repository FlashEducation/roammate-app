"""The 90 days in any 180 rule for short stays in the Schengen area, worked out day by day."""
COUNTRIES = 'Austria,Belgium,Bulgaria,Croatia,Czechia,Denmark,Estonia,Finland,France,Germany,Greece,Hungary,Iceland,Italy,Latvia,Liechtenstein,Lithuania,Luxembourg,Malta,Netherlands,Norway,Poland,Portugal,Romania,Slovakia,Slovenia,Spain,Sweden,Switzerland'.split(',')
assert len(COUNTRIES) == 29
SCHENGEN = r'''<form class="tool" id="tool" aria-label="Schengen 90/180 day calculator">
<h3 style="margin-top:0">Your trips to the Schengen area</h3><p>Add each trip from the last six months. Skip this if you haven’t been.</p>
<style>@media(max-width:420px){.trip{grid-template-columns:1fr!important}}@media(min-width:421px){.trip{grid-template-columns:1fr 1fr!important}}.trip{gap:10px!important;margin-top:14px}.trip input{padding-left:7px;padding-right:5px}</style><div id="trips"></div><p class="acts" style="margin-top:8px"><button type="button" class="btn plain" id="add">Add a trip</button></p>
<label for="go">When do you want to arrive next?</label><input type="date" id="go">
<div id="out" role="status"></div>
<p class="acts"><button type="submit" class="btn dark">Copy the answer</button><button type="button" class="btn plain" id="new">Clear it all</button></p><p id="said" role="status"></p></form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),K='roam-90',DAY=864e5;
const num=v=>/^\d{4}-\d\d-\d\d$/.test(v)?Math.round(Date.parse(v+'T00:00Z')/DAY):NaN,say=n=>new Date(n*DAY).toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric',year:'numeric',timeZone:'UTC'}),iso=n=>new Date(n*DAY).toISOString().slice(0,10);
const now=new Date(),today=Math.round(Date.UTC(now.getFullYear(),now.getMonth(),now.getDate())/DAY),days=n=>n+(n===1?' day':' days');
let text='';
const row=(a='',b='')=>{const d=el('div',{className:'pair trip'}),n=Math.random().toString(36).slice(2);[['Arrived',a],['Left',b]].forEach(([w,v],i)=>{const x=el('div'),p=el('input',{type:'date',value:v,id:n+i});x.append(el('label',{textContent:w,htmlFor:n+i}),p);d.append(x)});const r=el('button',{type:'button',className:'btn plain',textContent:'Remove',ariaLabel:'Remove this trip'});r.style.gridColumn='1/-1';r.onclick=()=>{d.remove();show()};d.append(r);$('trips').append(d)};
const used=(set,d)=>{let n=0;for(let i=d-179;i<=d;i++)if(set.has(i))n++;return n};
const longest=(set,d)=>{const s=new Set(set);let n=0;while(n<90){s.add(d+n);if(used(s,d+n)>90)break;n++}return n};
function show(){const go=num($('go').value),rows=[...document.querySelectorAll('.trip')].map(r=>[...r.querySelectorAll('input')].map(x=>x.value)),set=new Set(),out=$('out'),P=(t,c)=>el('p',{textContent:t,className:c||''}),bad=[],later=[];
 try{localStorage.setItem(K,JSON.stringify({g:$('go').value,r:rows}))}catch{}
 text='';out.replaceChildren();
 for(const [a,b] of rows){const x=num(a),y=num(b);if(!a&&!b)continue;if(isNaN(x)||isNaN(y)||y<x||y-x>3650){bad.push(1);continue}if(!isNaN(go)&&x>=go){later.push(1);continue}for(let i=x;i<=y;i++)set.add(i)}
 if(bad.length){out.append(P('One of your trips is missing a date, or ends before it starts.'));return}
 if(isNaN(go)){out.append(P('Choose the day you’d like to arrive.'));return}
 if(set.has(go)){out.append(P('You’d still be there from another trip on that day. Pick a later day to arrive.'));return}
 const over=[...set].filter(d=>used(set,d)>90).sort((a,b)=>a-b),n=longest(set,go),u=used(set,go);
 if(n){const s='Arrive on '+say(go)+' and you can stay '+days(n)+'.';out.append(el('strong',{className:'big',textContent:s}),P('Your last day would be '+say(go+n-1)+'. You’ve used '+days(u)+' of the 90 in the 180 days up to your arrival.'));text=s+' Last day: '+say(go+n-1)+'.'}
 else{let e=go;while(!longest(set,e)&&e<go+400)e++;const s='You can’t arrive on '+say(go)+'.';out.append(el('strong',{className:'big',textContent:s}),P('You’ve used all 90 days. The first day you could go back is '+say(e)+', for up to '+days(longest(set,e))+'.'));text=s+' First day back: '+say(e)+'.'}
 if(n&&n<90){let e=go;while(longest(set,e)<90&&e<go+400)e++;out.append(P('For a full 90 days, arrive on '+say(e)+' or later.'))}
 if(over.length)out.append(P('Check your dates: the trips you’ve typed in go over 90 days from '+say(over[0])+'.'));
 if(later.length)out.append(P('We left out any trip that starts on or after the day you picked.'));
}
$('add').onclick=()=>{row();show()};
$('new').onclick=()=>{$('trips').replaceChildren();row();$('go').value=iso(today+30);$('said').textContent='';show()};
$('tool').addEventListener('input',()=>{$('said').textContent='';show()});
$('tool').onsubmit=async e=>{e.preventDefault();if(!text)return;const t=text+' Worked out on https://roamsquad.app/schengen-90-day-calculator/';try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Check it with the official calculator before you book.'}catch{$('said').textContent=t}};
let o=null;try{o=JSON.parse(localStorage.getItem(K))}catch{}
if(o&&Array.isArray(o.r)&&o.r.length){o.r.slice(0,40).forEach(r=>row(r[0],r[1]));$('go').value=num(o.g)>=today?o.g:iso(today+30)}else{row();$('go').value=iso(today+30)}
show();
}
</script>'''
