"""Friends landing at different times: who shares a ride, who waits, and how many rides that makes."""
ARRIVALS = '''<form class="tool" id="tool" aria-label="Airport meet-up planner">
<h3 style="margin-top:0">Who lands when?</h3><style>.fl{display:grid;grid-template-columns:1fr 1fr;gap:8px 12px;padding:12px 0;border-bottom:1px solid #94a3b8}.fl input[type=time]{padding-left:8px;padding-right:4px}.fl .tick{margin:0;align-self:center}</style>
<div id="fl"></div><p class="acts" style="margin-top:12px"><button type="button" class="btn plain" id="add">Add a flight</button></p>
<div class="pair"><div><label for="out1">Minutes from landing to the exit</label><input type="number" id="out1" min="0" max="240" value="45" inputmode="numeric"></div><div><label for="max">Longest anyone should wait, minutes</label><input type="number" id="max" min="0" max="720" value="90" inputmode="numeric"></div></div>
<div class="pair"><div><label for="ride">Price of one ride, $</label><input type="number" id="ride" min="0" value="60" inputmode="decimal"></div><div><label for="seats">People in one ride</label><input type="number" id="seats" min="1" max="60" value="6" inputmode="numeric"></div></div>
<div id="out" role="status"></div>
<p class="acts"><button type="submit" class="btn dark">Copy the plan</button></p><p id="said" role="status"></p></form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),K='roam-land',num=(i,a,b)=>Math.min(b,Math.max(a,+$(i).value||0)),clock=m=>{const d=Math.floor(m/1440),h=Math.floor(m%1440/60),x=String(m%60).padStart(2,'0');return (h%12||12)+':'+x+(h<12?' a.m.':' p.m.')+(d?' the next day':'')},mins=m=>m<60?m+' min':Math.floor(m/60)+' h'+(m%60?' '+m%60+' min':''),money=n=>'$'+n.toLocaleString('en-US',{minimumFractionDigits:n%1?2:0,maximumFractionDigits:2}),names=a=>a.length<2?a[0]:a.slice(0,-1).join(', ')+' and '+a.at(-1);
let text='';
const row=(n='',t='',c=1,x=false)=>{const d=el('div',{className:'fl'}),k=Math.random().toString(36).slice(2),f=(l,p)=>{const b=el('div');p.id=k+l;b.append(el('label',{textContent:l,htmlFor:p.id}),p);return b};const tick=el('label',{className:'tick'});tick.append(el('input',{type:'checkbox',checked:x}),' Next day');const rm=el('button',{type:'button',className:'btn plain',textContent:'Remove'});rm.onclick=()=>{d.remove();show()};
 d.append(f('Name',el('input',{value:n,maxLength:30,autocomplete:'off'})),f('Lands at',el('input',{type:'time',value:t})),f('People',el('input',{type:'number',min:1,max:20,value:c,inputMode:'numeric'})),tick,rm);rm.style.gridColumn='1/-1';$('fl').append(d)};
function show(){const raw=[...document.querySelectorAll('.fl')].map(d=>{const i=d.querySelectorAll('input');return [i[0].value.trim(),i[1].value,Math.max(1,Math.min(20,Math.floor(+i[2].value)||1)),i[3].checked]}),outM=Math.round(num('out1',0,240)),max=num('max',0,720),price=num('ride',0,1e5),seats=Math.max(1,Math.floor(num('seats',1,60)));
 try{localStorage.setItem(K,JSON.stringify({r:raw,o:outM,m:max,p:price,s:seats}))}catch{}
 const f=raw.filter(r=>/^\\d\\d:\\d\\d/.test(r[1])).map((r,i)=>({n:r[0]||'Flight '+(i+1),c:r[2],t:+r[1].slice(0,2)*60+ +r[1].slice(3,5)+(r[3]?1440:0)+outM})).sort((a,b)=>a.t-b.t),o=$('out');text='';
 if(f.length<2){o.replaceChildren(el('p',{textContent:'Add at least two flights with a landing time.'}));return}
 const g=[];for(const x of f){const l=g.at(-1);if(l&&x.t-l[0].t<=max)l.push(x);else g.push([x])}
 const ppl=a=>a.reduce((s,x)=>s+x.c,0),rides=a=>Math.ceil(ppl(a)/seats),all=ppl(f),R=g.reduce((s,a)=>s+rides(a),0),one=rides(f),ul=el('ul'),L=[];
 g.forEach(a=>{const go=a.at(-1).t,w=a.filter(x=>go>x.t).map(x=>x.n+' '+mins(go-x.t)),k=rides(a),s=names(a.map(x=>x.n)),li=el('li');li.append(el('strong',{textContent:'Leave at '+clock(go)+': '}),s+'.'+(w.length?' Waiting: '+w.join(', ')+'.':' No waiting.')+(k>1?' You need '+k+' rides.':''));ul.append(li);L.push(li.textContent)});
 const big=R===1?'One ride for everyone.':R+' rides.',cost='That’s '+money(R*price)+', or '+money(Math.round(R*price/all*100)/100)+' each.',far=f.at(-1).t-f[0].t;
 o.replaceChildren(el('strong',{className:'big',textContent:big}),ul,el('p',{textContent:cost}));
 if(g.length>1)o.append(el('p',{textContent:'If everybody waited for the last flight: '+(one===1?'1 ride':one+' rides')+', '+money(one*price)+' in all, and '+f[0].n+' would wait '+mins(far)+'.'}));
 text=big+'\\n'+L.join('\\n')+'\\n'+cost+'\\nPlanned on https://roamsquad.app/airport-meetup-planner/'}
$('add').onclick=()=>{row();show()};$('tool').addEventListener('input',()=>{$('said').textContent='';show()});
$('tool').onsubmit=async e=>{e.preventDefault();if(!text)return;try{await navigator.clipboard.writeText(text);$('said').textContent='Copied. Pin it in the group chat.'}catch{$('said').textContent=text}};
let o=null;try{o=JSON.parse(localStorage.getItem(K))}catch{}
if(o&&Array.isArray(o.r)&&o.r.length){o.r.slice(0,30).forEach(r=>row(...r));$('out1').value=o.o;$('max').value=o.m;$('ride').value=o.p;$('seats').value=o.s}else{row('Ana','10:15');row('Ben and Chris','11:20',2);row('Dee','15:05')}
show();
}
</script>'''
