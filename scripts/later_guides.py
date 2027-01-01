"""New guides that wait for their day. build-pages.py leaves each one out until `day`, then the next publish includes it.
Pictures are made ahead in a copy of the repo, so nothing here is dated early: SHOW_LATER=1 scripts/share-pictures.py <slug> (and again with --pins), then copy them into docs/img.
group: heading in GROUPS. next: its four cards. mention: a line added to the end of older guides, so readers can find it."""

import json

from calendars import links as calendar_links
from plates import PLATES
from car_size import CAR_TOOL, GLANCE, TABLE as CAR_TABLE
from draw import DRAW
from beach_rules import TOWN_TOOL, TOWN_RULES, TOWN_COUNT
from taxi_split import TAXI
from bedroom_price import BEDROOM
from beach_dogs import DOG_TOOL, DOG_TABLE, DOG_COUNT, DOG_NEVER, DOG_ALWAYS
from beach_fires import FIRE_TOOL, FIRE_TABLE, FIRE_COUNT, FIRE_NO
from beach_drinks import DRINK_TOOL, DRINK_TABLE, DRINK_COUNT, DRINK_NO
from beach_shade import SHADE_TOOL, SHADE_TABLE, BEACH_COUNT, STATE_COUNT, BANNED
from hotel_or_house import HOUSE_OR_HOTEL
from where_quiz import WHERE_QUIZ, PLACE_COUNT
from arrivals import ARRIVALS
from schengen import SCHENGEN, COUNTRIES
from book_at_18 import TOOL as AGE_TOOL, table as ages
from crew_guides import BRIDE
from state_parks import TOOL as STATE_TOOL, TABLE as STATE_TABLE
from canada_parks import TOOL as CANADA_TOOL, TABLE as CANADA_TABLE, COUNT as CANADA_COUNT
from park_dates import TABLE as PARK_ENTRY, TOOL as PARK_TOOL
from post import post
from solo_stats import STATS
import school_dates as school
from checkin import H as BEACH_HOTELS

MEALS = '''
<form class="tool" id="tool" aria-label="Group trip meal planner">
 <label for="names">Who’s going?</label><input id="names" maxlength="300" value="Ana, Ben, Chloe, Dev, Ella, Finn">
 <div class="pair" style="margin-top:14px"><div><label for="start">First night</label><input type="date" id="start"></div><div><label for="nights">Nights</label><input type="number" id="nights" min="1" max="14" value="4" inputmode="numeric"></div>
 <div><label for="out-n">Nights eating out</label><input type="number" id="out-n" min="0" max="14" value="1" inputmode="numeric"></div><div><label for="food">Food</label><select id="food"><option value="0">Anything goes</option><option value="1">Everything vegetarian</option></select></div></div>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Copy for the group chat</button><button type="button" class="btn plain" id="again">Other dinners</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),pad=n=>String(n).padStart(2,'0');
const D=[['Tacos, everyone fills their own',0],['Pasta with tomato sauce, big salad',1],['Sheet-pan chicken and potatoes',0],['Vegetable curry and rice',1],['Burgers on the grill',0],['Homemade pizza night',1],['Chili and cornbread',0],['Bean chili with all the toppings',1],['Fried rice with whatever’s left',1],['Baked potatoes, choose your topping',1],['Big soup, bread and cheese',1],['Sausages, slaw and corn',0]];
let from=0;{const d=new Date();d.setDate(d.getDate()+30);$('start').value=d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())}
const plan=()=>{const w=[...new Set($('names').value.split(/[,\\n]/).map(x=>x.trim().slice(0,30)).filter(Boolean))].slice(0,20),n=Math.min(14,Math.max(1,Math.floor(+$('nights').value)||1)),o=Math.min(n,Math.max(0,Math.floor(+$('out-n').value)||0)),k=w.length>=4?2:1,dish=D.filter(d=>$('food').value==='0'||d[1]),[y,m,d]=$('start').value.split('-').map(Number);
 let turn=0;return Array.from({length:n},(_,i)=>{const day=y?new Date(y,m-1,d+i).toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'}):'Night '+(i+1);
  if(i>=n-o)return{day,dinner:'Eating out'};
  const pick=j=>w.length?[...new Set(Array.from({length:k},(_,x)=>w[(turn*k+j*k+x)%w.length]))]:[],r={day,dinner:dish[(from+turn)%dish.length][0],cook:pick(0),wash:w.length>1?pick(1):[]};turn++;return r})};
const and=a=>a.join(' and ');
const show=()=>{$('said').textContent='';$('out').replaceChildren(...plan().map(r=>{const p=el('p');p.append(el('strong',{textContent:r.day+': '}),r.dinner,...(r.cook&&r.cook.length?[el('br'),'Cooking: '+and(r.cook)+(r.wash.length?'. Washing up: '+and(r.wash):'')]:[]));return p}))};
$('again').onclick=()=>{from+=5;show()};$('tool').oninput=show;
$('tool').onsubmit=async e=>{e.preventDefault();const t='Who’s cooking:\\n'+plan().map(r=>'• '+r.day+': '+r.dinner+(r.cook&&r.cook.length?' (cooking: '+and(r.cook)+(r.wash.length?'; washing up: '+and(r.wash):'')+')':'')).join('\\n')+'\\nSwap with each other if you like. Made at https://roamsquad.app/group-trip-meal-planner/';
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into your group chat.'}catch{const a=el('textarea',{value:t,rows:8,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};show();
}
</script>'''

PAIRS = '''
<form class="tool" id="tool" aria-label="Couples and singles cost split calculator">
 <div class="pair"><div><label for="cost">House or rooms, total</label><input type="number" id="cost" min="0" step="any" value="1800" inputmode="decimal"></div><div><label for="c">Couples</label><input type="number" id="c" min="0" max="20" value="2" inputmode="numeric"></div>
 <div><label for="s">Singles, own room</label><input type="number" id="s" min="0" max="40" value="1" inputmode="numeric"></div><div><label for="t">Friends sharing in twos</label><input type="number" id="t" min="0" max="20" value="0" inputmode="numeric" aria-describedby="th"></div></div>
 <p id="th" style="font-size:15px">For friends sharing, count pairs: one shared room is 1.</p>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Copy all three for the group</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),n=(i,m)=>Math.min(m,Math.max(0,Math.floor(+$(i).value)||0)),f=x=>Math.round(x).toLocaleString('en-US');
const sum=()=>{const cost=Math.max(0,+$('cost').value||0),c=n('c',20),s=n('s',40),t=n('t',20),people=2*c+s+2*t,rooms=c+s+t;if(!people)return null;
 const head=cost/people,room=cost/rooms,own=w=>cost/2/rooms/w+cost/2/people;
 return{c,s,t,ways:[['By person','Everyone pays the same',head,head],['By room','Each room pays the same',room/2,room],['Half and half','Half the cost by room, half by person',own(2),own(1)]]}};
const line=(r,w)=>[r.c||r.t?'sharing a room '+f(w[2])+' each':'',r.s?'own room '+f(w[3]):''].filter(Boolean).join(', ');
const show=()=>{const r=sum();$('said').textContent='';if(!r){$('out').textContent='Add at least one person.';return}
 $('out').replaceChildren(...r.ways.map(w=>{const p=el('p');p.append(el('strong',{textContent:w[0]+': '}),line(r,w),el('br'),w[1]+'.');return p}))};
$('tool').oninput=show;$('tool').onsubmit=async e=>{e.preventDefault();const r=sum();if(!r)return;const t='Three ways to split the house. Which feels fair to you?\\n'+r.ways.map((w,i)=>(i+1)+'. '+w[0]+': '+line(r,w)).join('\\n')+'\\nWorked out at https://roamsquad.app/split-costs-couples-and-singles/';
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Let everyone choose before you book.'}catch{const a=el('textarea',{value:t,rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};show();
}
</script>'''

CAMINO = '''
<form class="tool" id="tool" aria-label="Camino dates and post for walking company">
 <div class="pair"><div><label for="from">Starting from</label><select id="from"><option value="115">Sarria</option><option value="120">Tui</option><option value="112">Ferrol</option><option value="260">Porto, by the coast</option><option value="310">León</option><option value="770">Saint-Jean-Pied-de-Port</option></select></div><div><label for="start">First day walking</label><input type="date" id="start"></div>
 <div><label for="km">Kilometers a day</label><input type="number" id="km" min="8" max="45" value="20" inputmode="numeric"></div><div><label for="rest">Rest days</label><input type="number" id="rest" min="0" max="30" value="0" inputmode="numeric"></div>
 <div><label for="kind">I’d like</label><select id="kind"><option value="to walk together each day, with our own beds">Company all day</option><option value="to walk alone in the day and meet for dinner">Company at dinner</option><option value="company for the first few days, then we’ll see">Just the first few days</option></select></div><div><label for="bed">Sleeping in</label><select id="bed"><option value="hostels">Pilgrim hostels</option><option value="private rooms">Private rooms</option><option value="a mix of hostels and private rooms">A mix</option></select></div></div>
 <div id="out" role="status"></div><blockquote id="post"></blockquote>
 <p class="acts"><button type="submit" class="btn dark">Copy my post</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),pad=n=>String(n).padStart(2,'0'),say=d=>d.toLocaleDateString('en-US',{month:'long',day:'numeric'});
{const d=new Date(2027,4,3),now=new Date();if(d<now){d.setTime(now.getTime());d.setDate(d.getDate()+60)}$('start').value=d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())}
const plan=()=>{const [y,m,d]=$('start').value.split('-').map(Number),km=Math.min(45,Math.max(8,+$('km').value||20)),dist=+$('from').value,walk=Math.ceil(dist/km),rest=Math.min(30,Math.max(0,Math.floor(+$('rest').value)||0));if(!(y>2000))return null;
 return{km,dist,walk,rest,a:new Date(y,m-1,d),b:new Date(y,m-1,d+walk+rest-1)}};
const text=()=>{const p=plan();return p?'Walking the Camino from '+$('from').selectedOptions[0].text.replace(/, by.*/,'')+', starting '+say(p.a)+' and arriving in Santiago around '+say(p.b)+'. About '+p.km+' km a day, sleeping in '+$('bed').value+'. I’d like '+$('kind').value+'. Anyone going the same week? Happy to have a video call first.':''};
const show=()=>{const p=plan();$('said').textContent='';if(!p){$('out').textContent='Choose the day you start.';$('post').hidden=true;return}$('post').hidden=false;
 $('out').replaceChildren(el('strong',{textContent:'You’d arrive around '+say(p.b)}),el('p',{textContent:'About '+p.dist+' km in '+p.walk+' walking days'+(p.rest?' and '+p.rest+(p.rest===1?' rest day':' rest days'):'')+'. Towns don’t sit exactly '+p.km+' km apart, so allow a day more.'}));$('post').textContent=text()};
$('tool').oninput=show;$('tool').onsubmit=async e=>{e.preventDefault();if(!plan())return;try{await navigator.clipboard.writeText(text());$('said').textContent='Copied.'}catch{getSelection().selectAllChildren($('post'));$('said').textContent='Selected. Copy it from the menu.'}};show();
}
</script>'''

COLLECT = '''
<form class="tool" id="tool" aria-label="Group trip payment schedule and tracker">
 <div class="pair"><div><label for="total">Total from each person</label><input type="number" id="total" min="0" step="any" value="750" inputmode="decimal"></div><div><label for="dep">Deposit</label><input type="number" id="dep" min="0" step="any" value="150" inputmode="decimal"></div>
 <div><label for="first">Deposit due</label><input type="date" id="first"></div><div><label for="last">Last payment due</label><input type="date" id="last"></div>
 <div><label for="n">Payments, with the deposit</label><input type="number" id="n" min="1" max="8" value="4" inputmode="numeric"></div><div><label for="where">Send it to</label><input id="where" maxlength="80" placeholder="How you want to be paid"></div></div>
 <p style="margin-top:14px"><label for="names">Who’s paying?</label><input id="names" maxlength="400" value="Ana, Ben, Chloe, Dev"></p>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Copy the plan</button></p>
 <h3>Who has paid?</h3><p>Saved in this browser, for you only.</p><div id="track"></div>
 <p class="acts"><button type="button" class="btn plain" id="nudge">Copy a reminder</button><button type="button" class="del" id="clear">Start again</button></p><p id="said" role="status"></p>
</form>
<script>
{
const KEY='rm-collect',$=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),pad=n=>String(n).padStart(2,'0'),iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate()),F=['total','dep','first','last','n','where','names'],f=x=>x.toLocaleString('en-US',{maximumFractionDigits:2}),say=d=>d.toLocaleDateString('en-US',{month:'long',day:'numeric'});
const later=n=>{const d=new Date();d.setDate(d.getDate()+n);return iso(d)},start=()=>{F.forEach(i=>$(i).value=$(i).defaultValue);$('first').value=later(7);$('last').value=later(97)};
let paid={};start();try{const v=JSON.parse(localStorage.getItem(KEY));if(v&&v.f){F.forEach(i=>{if(typeof v.f[i]==='string')$(i).value=v.f[i]});if(v.paid&&typeof v.paid==='object')paid=v.paid}}catch{}
const names=()=>[...new Set($('names').value.split(',').map(x=>x.trim().slice(0,30)).filter(Boolean))].slice(0,30);
const plan=()=>{const all=Math.max(0,+$('total').value||0),n=Math.min(8,Math.max(1,Math.floor(+$('n').value)||1)),dep=n===1?all:Math.min(all,Math.max(0,+$('dep').value||0)),D=i=>{const [y,m,d]=$(i).value.split('-').map(Number);return y>2000?new Date(y,m-1,d):null},a=D('first'),b=D('last');if(!a||(n>1&&(!b||b<=a)))return null;
 const each=n>1?Math.floor((all-dep)/(n-1)):0,days=n>1?Math.round((b-a)/864e5):0;return Array.from({length:n},(_,i)=>({name:i?(i===n-1?'Last payment':'Payment '+(i+1)):n===1?'Payment':'Deposit',sum:i?(i===n-1?Math.round((all-dep-each*(n-2))*100)/100:each):dep,by:new Date(a.getFullYear(),a.getMonth(),a.getDate()+Math.round(days*i/Math.max(1,n-1)))}))};
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify({f:Object.fromEntries(F.map(i=>[i,$(i).value])),paid}))}catch{}};
const show=()=>{const p=plan();$('said').textContent='';$('track').replaceChildren();if(!p){$('out').textContent='The last payment has to be after the deposit.';return}
 $('out').replaceChildren(...p.map(x=>{const q=el('p');q.append(el('strong',{textContent:say(x.by)+': '}),f(x.sum)+' ('+x.name.toLowerCase()+')');return q}));
 $('track').append(...names().map(w=>{const q=el('p');q.append(el('strong',{textContent:w}),el('br'));p.forEach((x,i)=>{const l=el('label',{className:'tick'}),b=el('input',{type:'checkbox',checked:!!(Object.hasOwn(paid,w)&&paid[w][i])});b.onchange=e=>{e.stopPropagation();const row=Object.hasOwn(paid,w)&&Array.isArray(paid[w])?paid[w]:[];row[i]=b.checked;paid[w]=row;save()};l.append(b,' '+x.name+': '+f(x.sum));q.append(l,' ')});return q}))};
const put=async(t,ok)=>{try{await navigator.clipboard.writeText(t);$('said').textContent=ok}catch{const a=el('textarea',{value:t,rows:7,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}},to=()=>{const w=$('where').value.trim();return w?'\\nSend it to: '+w:''};
$('tool').oninput=e=>{if(e.target.type==='checkbox')return;show();save()};
$('tool').onsubmit=e=>{e.preventDefault();const p=plan();if(p)put('Paying for the trip, '+f(p.reduce((a,x)=>a+x.sum,0))+' each:\\n'+p.map(x=>'• '+f(x.sum)+' by '+say(x.by)).join('\\n')+to()+'\\nI’ll book once everyone’s deposit is in. If you drop out, you get back whatever we can recover.\\n\\nHow I split it: https://roamsquad.app/collect-money-for-a-group-trip/','Copied. Paste it into your group chat.')};
$('nudge').onclick=()=>{const p=plan();if(!p)return;const now=new Date();let i=p.findIndex((x,i)=>names().some(w=>!(Object.hasOwn(paid,w)&&paid[w][i])));if(i<0){$('said').textContent='Everyone has paid everything. Go and enjoy it.';return}
 put('Hi! A quick reminder that '+f(p[i].sum)+' for the trip '+(p[i].by<now?'was due on ':'is due by ')+say(p[i].by)+'.'+to()+'\\nIf that date’s hard for you, tell me and we’ll sort something out.','Copied. Still open: '+names().filter(w=>!(Object.hasOwn(paid,w)&&paid[w][i])).join(', ')+'. Send it to them privately.')};
$('clear').onclick=()=>{paid={};try{localStorage.removeItem(KEY)}catch{}start();show()};show();
}
</script>'''

REUNION = '''
<form class="tool" id="tool" aria-label="Family reunion trip cost by household">
 <div class="pair"><div><label for="cost">Shared costs, total</label><input type="number" id="cost" min="0" step="any" value="4800" inputmode="decimal"></div><div><label for="kid">A child counts as</label><select id="kid"><option value="0.5">Half an adult</option><option value="1">One adult</option><option value="0">Free</option></select></div></div>
 <h3>Households</h3><div id="rows"></div>
 <p class="acts"><button type="button" class="btn plain" id="add">Add a household</button></p>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Copy for the family chat</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),f=x=>Math.ceil(x-1e-9).toLocaleString('en-US'),whole=(n,m)=>Math.min(m,Math.max(0,Math.floor(+n.value)||0));
const add=(name,a,k)=>{const r=el('div',{className:'pair'});r.style.gridTemplateColumns='minmax(0,2fr) minmax(0,1fr) minmax(0,1fr)';const cell=(t,p)=>{const d=el('div'),l=el('label'),i=el('input',p);l.append(t,i);d.append(l);r.append(d);return i};r.w=cell('Who',{value:name,maxLength:30});r.a=cell('Adults',{type:'number',min:0,max:20,value:a,inputMode:'numeric'});r.k=cell('Kids',{type:'number',min:0,max:20,value:k,inputMode:'numeric'});r.style.marginBottom='10px';$('rows').append(r)};
add('Grandma and Grandpa',2,0);add('The Riveras',2,2);add('Aunt June',1,0);
const plan=()=>{const w=+$('kid').value,rows=[...$('rows').children].map((r,i)=>({name:r.w.value.trim()||'Household '+(i+1),a:whole(r.a,20),k:whole(r.k,20)})).filter(r=>r.a+r.k),all=rows.reduce((t,r)=>t+r.a+r.k*w,0),cost=Math.max(0,+$('cost').value||0);return all?rows.map(r=>({...r,pay:cost*(r.a+r.k*w)/all})):null};
const show=()=>{const p=plan();$('said').textContent='';if(!p){$('out').textContent='Add at least one adult.';return}const n=p.reduce((t,r)=>t+r.a+r.k,0);$('out').replaceChildren(el('strong',{textContent:n+(n===1?' person, ':' people, ')+p.length+(p.length===1?' household':' households')}),...p.map(r=>el('p',{textContent:r.name+': '+f(r.pay)})))};
$('add').onclick=()=>{if($('rows').children.length<15)add('',2,0);show();$('rows').lastElementChild.w.focus()};$('tool').oninput=show;
$('tool').onsubmit=async e=>{e.preventDefault();const p=plan();if(!p)return;const t='Our reunion, shared costs by household:\\n'+p.map(r=>'• '+r.name+': '+f(r.pay)).join('\\n')+'\\nIf that’s difficult for anyone, tell me privately and we’ll adjust it.\\nWorked out at https://roamsquad.app/family-reunion-trip-planner/';
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into the family chat.'}catch{const a=el('textarea',{value:t,rows:7,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};show();
}
</script>'''

ECLIPSE = '''
<form class="tool" id="tool" aria-label="Eclipse trip planner and post writer">
 <label for="spot">Where would you watch it?</label><select id="spot"></select>
 <div class="pair" style="margin-top:14px"><div><label for="in">Arriving</label><input type="date" id="in" value="2027-07-30" min="2027-07-01" max="2027-08-02"></div><div><label for="off">Leaving</label><input type="date" id="off" value="2027-08-05" min="2027-08-02" max="2027-08-31"></div>
 <div><label for="need">I need</label><select id="need"><option value="someone to share a room with, separate beds">Someone to share a room</option><option value="people to share a car and the driving">People to share a car</option><option value="company for the day itself">Company for the day</option><option value="one or two people for the whole trip">Company for the whole trip</option></select></div><div><label for="cost">Budget a night</label><input id="cost" maxlength="20" value="$90"></div></div>
 <div id="out" role="status"></div><blockquote id="post"></blockquote>
 <p class="acts"><button type="submit" class="btn dark">Copy my post</button></p><p id="said" role="status"></p>
</form>
<script>
{
const S=[['Tarifa, Spain','a little over 4½ minutes','about 10:45 in the morning','The longest you’ll get in mainland Spain. A small windy town, so beds are the problem.'],['Cádiz, Spain','almost 3 minutes','about 10:45 in the morning','An old city on the sea, with a train station and more places to stay.'],['Marbella, Spain','about 3 minutes 20 seconds','about 10:48 in the morning','Near Málaga airport, and dark for longer than Málaga. August is high season, so book early.'],['Málaga, Spain','almost 2 minutes','about 10:49 in the morning','The easiest airport. Go west along the coast for the day and it lasts longer.'],['Gibraltar','almost 4½ minutes','about 10:47 in the morning','Small and busy, next to the Spanish border. Bring your passport.'],['Ceuta, Spain','about 4 minutes 49 seconds','about 10:47 in the morning','A Spanish city on the African coast, with ferries from Algeciras. Longer than anywhere in mainland Spain.'],['Melilla, Spain','about 4½ minutes','about 10:50 in the morning','Spain’s other city in North Africa. Farther from the crowds, and farther from everything else.'],['Tangier, Morocco','nearly 5 minutes','in the morning','Ferries cross from Tarifa. Bring your passport, and don’t leave the crossing until the day.'],['Luxor, Egypt','more than 6 minutes','about 1 in the afternoon','The longest on this list, and very hot. Many tours were already filling up in 2026.'],['Sfax, Tunisia','about 5 minutes 40 seconds','about 10:11 in the morning','A working city and not a resort. Read your government’s travel advice before you book.'],['Jeddah, Saudi Arabia','almost 6 minutes','about 1:25 in the afternoon','Long, with a big airport. The heat in August is serious.']];
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),say=i=>{const [y,m,d]=$(i).value.split('-').map(Number);return y>2000?new Date(y,m-1,d).toLocaleDateString('en-US',{month:'long',day:'numeric'}):''};
S.forEach((s,i)=>$('spot').append(new Option(s[0],i)));
const text=()=>'Going to see the total eclipse on August 2, 2027, from '+S[$('spot').value][0]+(say('in')&&say('off')?', there '+say('in')+' to '+say('off'):'')+'. Looking for '+$('need').value+($('cost').value.trim()?'. Budget about '+$('cost').value.trim()+' a night':'')+'. Happy to have a video call first. Who’s in?';
const show=()=>{const s=S[$('spot').value];$('out').replaceChildren(el('strong',{textContent:'Dark for '+s[1]}),el('p',{textContent:s[2][0].toUpperCase()+s[2].slice(1)+', local time. '+s[3]}));$('post').textContent=text();$('said').textContent=''};
$('tool').oninput=show;$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText(text());$('said').textContent='Copied.'}catch{getSelection().selectAllChildren($('post'));$('said').textContent='Selected. Copy it from the menu.'}};show();
}
</script>'''

NIGHTS = '''
<form class="tool" id="tool" aria-label="Split a rental by nights stayed">
 <div class="pair"><div><label for="rent">Rent for the whole stay</label><input type="number" id="rent" min="0" step="any" value="1500" inputmode="decimal"></div><div><label for="fee">Cleaning and other fees</label><input type="number" id="fee" min="0" step="any" value="180" inputmode="decimal"></div>
 <div><label for="n">Nights booked</label><input type="number" id="n" min="1" max="60" value="5" inputmode="numeric"></div><div><label for="how">Split each night</label><select id="how"><option value="night">Between whoever’s there</option><option value="share">By nights stayed</option></select></div></div>
 <h3>Who stays which nights?</h3><p>Untick the nights someone isn’t there.</p><div id="rows"></div>
 <div class="add"><input id="who" maxlength="24" aria-label="Name" placeholder="Name"><button type="button" class="btn plain" id="add">Add</button></div>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Copy for the group chat</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),f=x=>Math.ceil(x-1e-9).toLocaleString('en-US'),N=()=>Math.min(60,Math.max(1,Math.floor(+$('n').value)||1));
let P=[{w:'Ana',off:[]},{w:'Ben',off:[]},{w:'Chloe',off:[1,2]},{w:'Dev',off:[4,5]}];
const sum=()=>{const n=N(),rent=Math.max(0,+$('rent').value||0),fee=Math.max(0,+$('fee').value||0),on=P.map(p=>Array.from({length:n},(_,i)=>!p.off.includes(i+1))),days=on.map(a=>a.filter(Boolean).length),all=days.reduce((a,b)=>a+b,0),here=days.filter(Boolean).length;if(!all)return null;
 const pay=P.map(()=>0);if($('how').value==='share')days.forEach((d,i)=>{pay[i]=rent*d/all});else{const used=Array.from({length:n},(_,k)=>on.filter(a=>a[k]).length),live=used.filter(Boolean).length;used.forEach((u,k)=>{if(u)on.forEach((a,i)=>{if(a[k])pay[i]+=rent/live/u})})}
 return P.map((p,i)=>({w:p.w,d:days[i],pay:days[i]?pay[i]+fee/here:0}))};
const show=()=>{const r=sum();$('said').textContent='';$('out').replaceChildren(...(r?r.map(x=>{const p=el('p');p.append(el('strong',{textContent:x.w+': '+f(x.pay)}),' for '+x.d+(x.d===1?' night':' nights'));return p}):[el('p',{textContent:'Tick at least one night.'})]))};
const draw=()=>{$('rows').replaceChildren(...P.map((p,i)=>{const d=el('div'),h=el('p'),x=el('button',{type:'button',className:'del',textContent:'Remove',ariaLabel:'Remove '+p.w});h.style.cssText='display:flex;justify-content:space-between;align-items:center;margin:12px 0 0';x.onclick=()=>{P.splice(i,1);draw()};h.append(el('strong',{textContent:p.w}),x);const b=el('div');b.style.cssText='display:flex;flex-wrap:wrap;gap:4px 14px';for(let k=1;k<=N();k++){const l=el('label',{className:'tick'}),c=el('input',{type:'checkbox',checked:!p.off.includes(k),ariaLabel:p.w+', night '+k});c.onchange=()=>{p.off=c.checked?p.off.filter(v=>v!==k):[...p.off,k];show()};l.append(c,' '+k);b.append(l)}d.append(h,b);return d}));show()};
const add=()=>{const w=$('who').value.trim();if(!w||P.length>19)return;P.push({w,off:[]});$('who').value='';draw();$('who').focus()};
$('add').onclick=add;$('who').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();add()}};$('n').oninput=draw;$('rent').oninput=$('fee').oninput=$('how').onchange=show;
$('tool').onsubmit=async e=>{e.preventDefault();const r=sum();if(!r)return;const t='The house, split by who’s there each night:\\n'+r.map(x=>'• '+x.w+': '+f(x.pay)+' ('+x.d+(x.d===1?' night)':' nights)')).join('\\n')+'\\nFees are shared equally. Worked out at https://roamsquad.app/split-rental-by-nights/';
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into your group chat.'}catch{const a=el('textarea',{value:t,rows:7,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};draw();
}
</script>'''

# (place, length: w weekend, l long, m mood, budget 1 to 3, why, guide)
SPIN = [
 ('Chicago', 'w', 'city', 2, 'Architecture by boat, deep-dish arguments, a lake that looks like a sea.', ''), ('New Orleans', 'w', 'city', 2, 'Music in the street before lunch.', ''), ('Philadelphia', 'w', 'city', 1, 'History, murals and a market you’ll eat your way through.', ''), ('Montreal', 'w', 'city', 2, 'Bagels, late dinners and a bit of French.', ''), ('Mexico City', 'w', 'city', 1, 'Museums, markets and tacos at midnight.', ''), ('San Antonio', 'w', 'city', 1, 'A river walk, old missions and breakfast tacos.', ''),
 ('Asheville', 'w', 'outdoors', 2, 'Mountain trails by day, breweries by night.', ''), ('Acadia, Maine', 'w', 'outdoors', 2, 'Granite, ocean and popovers. Go from June to October.', ''), ('Moab, Utah', 'w', 'outdoors', 2, 'Two national parks and a lot of red rock. Skip midsummer.', ''), ('Great Smoky Mountains', 'w', 'outdoors', 1, 'Free to enter, and full of waterfalls. You pay to park.', ''), ('Lake Tahoe', 'w', 'outdoors', 3, 'Swim in summer, ski in winter.', ''),
 ('San Diego', 'w', 'beach', 2, 'Surf lessons, tacos and easy weather.', ''), ('Outer Banks', 'w', 'beach', 2, 'Long beaches, lighthouses and wild horses.', ''), ('Gulf Shores, Alabama', 'w', 'beach', 1, 'White sand and fried shrimp.', ''), ('Key West', 'w', 'beach', 3, 'Bikes, sunsets and key lime pie.', ''),
 ('Portland, Oregon', 'w', 'food', 2, 'Food carts, coffee and a very big bookshop.', ''), ('Charleston', 'w', 'food', 3, 'Pretty streets and serious dinners.', ''), ('Kansas City', 'w', 'food', 1, 'Barbecue, twice a day if you’re brave.', ''), ('Québec City', 'w', 'food', 2, 'Old walls, warm bread and snow in the right season.', ''),
 ('Lisbon and the coast', 'l', 'city', 1, 'Trams, tiles and a beach by train.', 'travel-buddy-for-portugal'), ('Tokyo and Kyoto', 'l', 'city', 3, 'Noodles, temples and trains on time.', 'travel-buddy-for-japan'), ('Berlin, Prague and Vienna', 'l', 'city', 2, 'Three capitals on one train line.', 'travel-buddy-for-europe'), ('Marrakech and Fes', 'l', 'city', 1, 'Get lost in two medinas.', 'travel-buddy-for-morocco'), ('Buenos Aires', 'l', 'city', 1, 'Late dinners, long walks and tango you can just watch.', ''),
 ('Iceland by car', 'l', 'outdoors', 3, 'Waterfalls, hot pools and weather with opinions.', 'travel-buddy-for-iceland'), ('New Zealand’s South Island', 'l', 'outdoors', 3, 'Lakes and mountains, best with a campervan.', 'travel-buddy-for-new-zealand'), ('Costa Rica', 'l', 'outdoors', 2, 'Sloths, a volcano and a warm sea.', 'travel-buddy-for-costa-rica'), ('The Dolomites', 'l', 'outdoors', 2, 'Mountain huts that serve proper pasta.', ''), ('The Caucasus, Georgia', 'l', 'outdoors', 1, 'Mountain villages, stone towers and enormous dinners. Go in summer.', ''), ('Slovenia', 'l', 'outdoors', 2, 'Lakes, caves and a small capital on a green river.', ''),
 ('Naxos and Santorini', 'l', 'beach', 2, 'One island for swimming, one for staring.', 'travel-buddy-for-greece'), ('Thailand’s islands', 'l', 'beach', 1, 'Pick one coast and stay a while.', 'travel-buddy-for-thailand'), ('Bali', 'l', 'beach', 1, 'Rice fields, surf lessons and temples.', 'travel-buddy-for-bali'), ('The Yucatán', 'l', 'beach', 2, 'Swim in a cenote, climb nothing, eat everything.', ''),
 ('Hanoi to Hoi An', 'l', 'food', 1, 'Follow the soup south.', 'travel-buddy-for-vietnam'), ('Oaxaca', 'l', 'food', 1, 'Seven moles, and a reason for each.', ''), ('Bologna and around', 'l', 'food', 2, 'Where the pasta sauce comes from. Easy by train.', ''), ('San Sebastián and Bilbao', 'l', 'food', 3, 'Small plates, one bar at a time.', ''), ('Penang, Malaysia', 'l', 'food', 1, 'Street food worth planning a day around.', ''),
]
PICKER = '''
<form class="tool" id="tool" aria-label="Random trip picker">
 <div class="pair"><div><label for="long">How long?</label><select id="long"><option value="">I don’t mind</option><option value="w">A long weekend</option><option value="l">A week or more</option></select></div><div><label for="mood">In the mood for</label><select id="mood"><option value="">Surprise me</option><option value="city">A city</option><option value="outdoors">Outdoors</option><option value="beach">A beach</option><option value="food">Food</option></select></div>
 <div><label for="cash">Spending</label><select id="cash"><option value="3">Whatever it takes</option><option value="2">Not too much</option><option value="1">As little as possible</option></select></div></div>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Pick a trip</button><button type="button" class="btn plain" id="copy">Send it to a friend</button></p><p id="said" role="status"></p>
</form>
<script>
{
const S=SPIN_DATA,$=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p);let now=null,seen=[];
const pool=()=>S.filter(x=>(!$('long').value||x[1]===$('long').value)&&(!$('mood').value||x[2]===$('mood').value)&&x[3]<=+$('cash').value);
const pick=()=>{const all=pool();$('said').textContent='';if(!all.length){now=null;$('out').replaceChildren(el('p',{textContent:'Nothing fits all three. Change one and try again.'}));return}
 let left=all.filter(x=>!seen.includes(x[0]));if(!left.length){seen=now?[now[0]]:[];left=all.filter(x=>!seen.includes(x[0]));if(!left.length)left=all}
 now=left[Math.floor(Math.random()*left.length)];seen.push(now[0]);const p=el('p',{textContent:now[4]});$('out').replaceChildren(el('strong',{className:'count',textContent:now[0]}),p);if(now[5])$('out').append(el('p'));if(now[5])$('out').lastChild.append(el('a',{href:'../'+now[5]+'/',textContent:'See a route, and find someone to go with'}))};
$('tool').onchange=()=>{seen=[];pick()};$('tool').onsubmit=e=>{e.preventDefault();pick()};
$('copy').onclick=async()=>{if(!now)return;const t='The internet says we’re going to '+now[0]+'. '+now[4]+' Are you in? You get one veto: https://roamsquad.app/random-trip-picker/';if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({text:t});return}catch(e){if(e.name==='AbortError')return}}
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Send it before you change your mind.'}catch{const a=el('textarea',{value:t,rows:4,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};pick();
}
</script>'''.replace('SPIN_DATA', json.dumps(SPIN, ensure_ascii=False))

HIKE = '''
<form class="tool" id="tool" aria-label="Hiking time and turn-around calculator">
 <div class="pair"><div><label for="unit">Units</label><select id="unit"><option value="mi">Miles and feet</option><option value="km">Kilometers and meters</option></select></div><div><label for="kind">The route</label><select id="kind"><option value="back">Out and back</option><option value="loop">A loop or one way</option></select></div>
 <div><label for="dist">Whole distance, <span id="du">miles</span></label><input type="number" id="dist" min="0" step="any" value="8" inputmode="decimal"></div><div><label for="up">Total climb, <span id="uu">feet</span></label><input type="number" id="up" min="0" step="any" value="2000" inputmode="decimal"></div>
 <div><label for="pace">The slower one’s pace</label><select id="pace"><option value="2">Gentle</option><option value="2.5" selected>Steady</option><option value="3">Quick</option></select></div><div><label for="rest">Breaks</label><select id="rest"><option value="5">Hardly any</option><option value="10" selected>10 minutes an hour</option><option value="20">Lots, and lunch</option></select></div>
 <div><label for="go">Start walking</label><input type="time" id="go" value="09:00"></div><div><label for="dark">It gets dark at</label><input type="time" id="dark" value="18:00"></div></div>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Copy the plan</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),mins=i=>{const m=/^(\\d+):(\\d+)/.exec($(i).value);return m?+m[1]*60+ +m[2]:null},clock=m=>{m=Math.round(m/5)*5;return (Math.floor(m/60)%12||12)+':'+String(m%60).padStart(2,'0')+(m%1440<720?' a.m.':' p.m.')},span=m=>{m=Math.round(m/5)*5;const h=Math.floor(m/60);return (h?h+(h===1?' hour':' hours'):'')+(h&&m%60?' ':'')+(m%60?m%60+' minutes':'')||'no time'};
let lines=[];
const show=()=>{const km=$('unit').value==='km',mph=+$('pace').value*(km?5/3:1),d=Math.max(0,+$('dist').value||0),climb=Math.max(0,+$('up').value||0)/(km?600:2000)*60,r=1+$('rest').value/60,go=mins('go'),dark=mins('dark'),back=$('kind').value==='back';$('du').textContent=km?'km':'miles';$('uu').textContent=km?'meters':'feet';$('said').textContent='';
 if(!d||go===null||dark===null||dark<=go){lines=[];$('out').replaceChildren(el('p',{textContent:!d?'Put in the distance.':'Choose a start time that’s before dark.'}));return}
 const total=(d/mph*60+climb)*r,home=back?d/2/mph*60*r:0,end=go+total,safe=dark-60;
 lines=['About '+span(total)+', breaks included.'];
 if(end<=safe)lines.push('Start at '+clock(go)+' and you’re done around '+clock(end)+'.');else lines.push('That’s too late a start. You’d finish around '+(end<1440?clock(end):'midnight or later')+', and it’s dark at '+clock(dark)+'.');
 const last=safe-total;if(last>=240)lines.push('Latest start, with an hour to spare: '+clock(Math.floor(last/5)*5)+'.');else lines.push('It’s too long for one day at this pace. Pick a shorter route.');
 if(back&&last>=240&&safe-home>go)lines.push('Turn around by '+clock(Math.floor((safe-home)/5)*5)+', wherever you are.');
 lines=lines.map(x=>x.replace(/\\.\\.$/,'.'));
 $('out').replaceChildren(el('strong',{textContent:lines[0]}),...lines.slice(1).map(t=>el('p',{textContent:t})))};
$('unit').onchange=()=>{const km=$('unit').value==='km',f=(i,k)=>{$(i).value=Math.round(+$(i).value*k*10)/10};f('dist',km?1.609:1/1.609);$('up').value=Math.round($('up').value*(km?.3048:1/.3048)/10)*10;show()};
$('tool').oninput=e=>{if(e.target.id!=='unit')show()};$('tool').onsubmit=async e=>{e.preventDefault();if(!lines.length)return;const t='Our hike: '+$('dist').value+' '+$('du').textContent+', '+$('up').value+' '+$('uu').textContent+' of climbing.\\n'+lines.map(x=>'• '+x).join('\\n')+'\\nWorked out at https://roamsquad.app/hiking-time-calculator/';
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Send it to your buddy, and to someone at home.'}catch{const a=el('textarea',{value:t,rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};show();
}
</script>'''

LEAVE = '''
<form class="tool" id="tool" aria-label="Vacation day planner for 2027">
 <div class="pair"><div><label for="n">Days of leave you can use</label><input type="number" id="n" min="1" max="30" value="10" inputmode="numeric"></div><div><label for="c">Holidays in</label><select id="c"><option value="us">United States</option><option value="ca">Canada</option><option value="uk">England and Wales</option><option value="sc">Scotland</option><option value="ni">Northern Ireland</option><option value="ie">Ireland</option><option value="nz">New Zealand</option><option value="sg">Singapore</option><option value="hk">Hong Kong</option><option value="za">South Africa</option><option value="ph">Philippines</option><optgroup label="Australia"><option value="nsw">New South Wales</option><option value="vic">Victoria</option><option value="qld">Queensland</option><option value="wa">Western Australia</option><option value="sa">South Australia</option><option value="tas">Tasmania</option><option value="act">ACT</option><option value="nt">Northern Territory</option></optgroup></select></div></div>
 <p style="margin-top:14px"><label for="w">What would you like?</label><select id="w"><option value="l">Lots of long weekends</option><option value="k">Trips of about a week</option><option value="b">One big trip</option></select></p>
 <details class="for" style="margin-top:14px"><summary>Which holidays does your job give you?</summary><div id="hs" style="margin-top:10px"></div></details>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Ask my friends</button> <button type="button" class="btn" id="cal">Add to my calendar</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),M=['Jan','Feb','March','April','May','June','July','Aug','Sept','Oct','Nov','Dec'],DAY=864e5,at=s=>Date.parse(s+'T00:00Z'),d=t=>new Date(t),md=t=>M[d(t).getUTCMonth()]+' '+d(t).getUTCDate(),days=k=>k+(k===1?' day':' days');
/* date, name, 1 if most jobs give it */
const H={us:[['2027-01-01','New Year’s Day',1],['2027-01-18','Martin Luther King Jr. Day',0],['2027-02-15','Presidents’ Day',0],['2027-03-26','Good Friday',0],['2027-05-31','Memorial Day',1],['2027-06-18','Juneteenth',0],['2027-07-05','Independence Day',1],['2027-09-06','Labor Day',1],['2027-10-11','Columbus Day',0],['2027-11-11','Veterans Day',0],['2027-11-25','Thanksgiving',1],['2027-11-26','the day after Thanksgiving',1],['2027-12-24','Christmas',1],['2027-12-31','New Year’s Eve',0]],
ca:[['2027-01-01','New Year’s Day',1],['2027-02-15','Family Day',1],['2027-03-26','Good Friday',1],['2027-03-29','Easter Monday',0],['2027-05-24','Victoria Day',1],['2027-06-24','Saint-Jean-Baptiste Day',0],['2027-07-01','Canada Day',1],['2027-08-02','the August holiday',0],['2027-09-06','Labour Day',1],['2027-09-30','Truth and Reconciliation Day',0],['2027-10-11','Thanksgiving',1],['2027-11-11','Remembrance Day',0],['2027-12-27','Christmas',1],['2027-12-28','Boxing Day',0],['2028-01-03','New Year',1]],
ie:[['2027-01-01','New Year’s Day',1],['2027-02-01','St Brigid’s Day',1],['2027-03-17','St Patrick’s Day',1],['2027-03-26','Good Friday',0],['2027-03-29','Easter Monday',1],['2027-05-03','the May holiday',1],['2027-06-07','the June holiday',1],['2027-08-02','the August holiday',1],['2027-10-25','the October holiday',1],['2027-12-27','Christmas',0],['2027-12-28','St Stephen’s Day',0],['2028-01-03','New Year',0]],
uk:[['2027-01-01','New Year’s Day',1],['2027-03-26','Good Friday',1],['2027-03-29','Easter Monday',1],['2027-05-03','the early May holiday',1],['2027-05-31','the late May holiday',1],['2027-08-30','the August holiday',1],['2027-12-27','Christmas',1],['2027-12-28','Boxing Day',1],['2028-01-03','New Year',1]],
sc:[['2027-01-01','New Year’s Day',1],['2027-01-04','January 2',1],['2027-03-26','Good Friday',1],['2027-05-03','the early May holiday',1],['2027-05-31','the late May holiday',1],['2027-08-02','the August holiday',1],['2027-11-30','St Andrew’s Day',0],['2027-12-27','Christmas',1],['2027-12-28','Boxing Day',1],['2028-01-03','New Year',1],['2028-01-04','January 2, 2028',1]],
ni:[['2027-01-01','New Year’s Day',1],['2027-03-17','St Patrick’s Day',1],['2027-03-26','Good Friday',1],['2027-03-29','Easter Monday',1],['2027-05-03','the early May holiday',1],['2027-05-31','the late May holiday',1],['2027-07-12','the July 12 holiday',1],['2027-08-30','the August holiday',1],['2027-12-27','Christmas',1],['2027-12-28','Boxing Day',1],['2028-01-03','New Year',1]]};
H.nz=[['2027-01-01','New Year’s Day',1],['2027-01-04','January 2',1],['2027-02-08','Waitangi Day',1],['2027-03-26','Good Friday',1],['2027-03-29','Easter Monday',1],['2027-04-26','Anzac Day',1],['2027-06-07','King’s Birthday',1],['2027-06-25','Matariki',1],['2027-10-25','Labour Day',1],['2027-12-27','Christmas',1],['2027-12-28','Boxing Day',1],['2028-01-03','New Year',1],['2028-01-04','January 2, 2028',1]];
/* Weekdays only. A holiday on a Saturday gives a five-day week nothing extra here. */
H.sg=[['2027-01-01','New Year’s Day',1],['2027-02-08','Chinese New Year',1],['2027-03-10','Hari Raya Puasa',1],['2027-03-26','Good Friday',1],['2027-05-17','Hari Raya Haji',1],['2027-05-20','Vesak Day',1],['2027-08-09','National Day',1],['2027-10-28','Deepavali',1]];
H.hk=[['2027-01-01','New Year’s Day',1],['2027-02-08','Lunar New Year',1],['2027-02-09','the fourth day of Lunar New Year',1],['2027-03-26','Good Friday',1],['2027-03-29','Easter Monday',1],['2027-04-05','Ching Ming',1],['2027-05-13','the Buddha’s Birthday',1],['2027-06-09','Tuen Ng',1],['2027-07-01','HKSAR Establishment Day',1],['2027-09-16','the day after Mid-Autumn',1],['2027-10-01','National Day',1],['2027-10-08','Chung Yeung',1],['2027-12-27','Christmas',1]];
H.za=[['2027-01-01','New Year’s Day',1],['2027-03-22','Human Rights Day',1],['2027-03-26','Good Friday',1],['2027-03-29','Family Day',1],['2027-04-27','Freedom Day',1],['2027-06-16','Youth Day',1],['2027-08-09','National Women’s Day',1],['2027-09-24','Heritage Day',1],['2027-12-16','the Day of Reconciliation',1],['2027-12-27','the Day of Goodwill',1]];
H.ph=[['2027-01-01','New Year’s Day',1],['2027-03-25','Maundy Thursday',1],['2027-03-26','Good Friday',1],['2027-04-09','Araw ng Kagitingan',1],['2027-08-30','National Heroes Day',1],['2027-11-01','All Saints’ Day',1],['2027-11-02','All Souls’ Day',1],['2027-11-30','Bonifacio Day',1],['2027-12-08','the Immaculate Conception',1],['2027-12-24','Christmas Eve',1],['2027-12-30','Rizal Day',1],['2027-12-31','the last day of the year',1]];
/* Australia: the days every state has, then each state's own. */
const anzac=['2027-04-26','Anzac Day',1],king=['2027-06-14','King’s Birthday',1],AU={nsw:[anzac,king,['2027-10-04','Labour Day',1]],vic:[['2027-03-08','Labour Day',1],king,['2027-11-02','Melbourne Cup Day',1]],qld:[anzac,['2027-05-03','Labour Day',1],['2027-08-11','the Brisbane show holiday',0],['2027-10-04','King’s Birthday',1]],wa:[['2027-03-01','Labour Day',1],anzac,['2027-06-07','Western Australia Day',1],['2027-09-27','King’s Birthday',1]],sa:[['2027-03-08','Adelaide Cup Day',1],king,['2027-10-04','Labour Day',1]],tas:[['2027-02-08','the Hobart Regatta',0],['2027-03-08','Eight Hours Day',1],king,['2027-10-21','the Hobart Show',0],['2027-11-01','Recreation Day',0]],act:[['2027-03-08','Canberra Day',1],anzac,['2027-05-31','Reconciliation Day',1],king,['2027-10-04','Labour Day',1]],nt:[anzac,['2027-05-03','May Day',1],king,['2027-08-02','Picnic Day',1]]};
for(const k in AU)H[k]=[['2027-01-01','New Year’s Day',1],['2027-01-26','Australia Day',1],['2027-03-26','Good Friday',1],['2027-03-29','Easter Monday',1],...AU[k],['2027-12-27','Christmas',1],['2027-12-28',k==='sa'?'Proclamation Day':'Boxing Day',1],['2028-01-03','New Year',1]].sort((a,b)=>a[0]<b[0]?-1:1);
/* Where the year starts and stops: the first day after the New Year holiday, and the last day of the next one. */
const ENDS={us:['2027-01-04','2028-01-02'],ca:['2027-01-04','2028-01-03'],ie:['2027-01-04','2028-01-03'],uk:['2027-01-04','2028-01-03'],sc:['2027-01-05','2028-01-04'],ni:['2027-01-04','2028-01-03'],nz:['2027-01-05','2028-01-04']};for(const k in AU)ENDS[k]=ENDS.uk;for(const k of ['sg','hk','za','ph'])ENDS[k]=ENDS.us;
const range=(a,b)=>a===b?md(a):md(a)+' to '+(d(a).getUTCMonth()===d(b).getUTCMonth()?d(b).getUTCDate():md(b));
/* Every stretch from the first day off to the last, with what it costs. */
const windows=(off,from,to,min,max)=>{const w=[];for(let s=from;s<=to;s+=DAY){if(off(s-DAY)&&s>from)continue;let cost=0;for(let e=s,n=1;e<=to&&n<=max;e+=DAY,n++){if(!off(e))cost++;if(n>=min&&!off(e+DAY)&&cost)w.push({s,e,n,cost})}}return w};
const pick=(w,N,gap)=>{const best=new Map,go=(i,b)=>{while(i<w.length&&w[i].cost>b)i++;if(i>=w.length)return{v:0,l:[]};const k=i+'/'+b;if(best.has(k))return best.get(k);let r=go(i+1,b),j=i+1;while(j<w.length&&w[j].s<=w[i].e+gap*DAY)j++;const t=go(j,b-w[i].cost),v=w[i].n*100-w[i].cost*110+t.v;if(v>=r.v)r={v,l:[w[i],...t.l]};best.set(k,r);return r};return go(0,N).l};
/* Spend what's left where the year is emptiest. */
const fill=(plan,w,left,from,to)=>{for(;;){let top=null,far=0;for(const x of w){if(x.cost>left)continue;const g=Math.min(x.s-from,to-x.e,...plan.map(p=>x.s>p.e?x.s-p.e:x.e<p.s?p.s-x.e:0))/DAY;if(g>=14&&(!top||x.cost<top.cost||x.cost===top.cost&&g>far)){top=x;far=g}}if(!top)return plan.sort((a,b)=>a.s-b.s);plan.push(top);left-=top.cost}};
let plan=[],head='',big=false;
const ticks=()=>$('hs').replaceChildren(...H[$('c').value].filter(h=>h[0]>=ENDS[$('c').value][0]).map(h=>{const l=el('label',{className:'tick'}),i=el('input',{type:'checkbox',checked:!!h[2],value:h[0]});l.append(i,' '+h[1][0].toUpperCase()+h[1].slice(1)+', '+md(at(h[0])));return l}));
const show=()=>{$('said').textContent='';const N=Math.min(30,Math.floor(+$('n').value||0)),on=[...$('hs').querySelectorAll('input')].filter(i=>i.checked).map(i=>i.value),[first,last]=ENDS[$('c').value],set=new Set([...on,...H[$('c').value].map(h=>h[0]).filter(x=>x<first)].map(at)),names=new Map(H[$('c').value].map(h=>[at(h[0]),h[1]])),off=t=>[0,6].includes(d(t).getUTCDay())||set.has(t);
 const now=new Date,today=Date.UTC(now.getFullYear(),now.getMonth(),now.getDate()),from=Math.max(at(first),today+DAY),to=at(last);plan=[];big=$('w').value==='b';
 if(N<1)head='Put in how many days you can take.';
 else{if(big){const w=windows(off,from,to,1,70).filter(x=>x.cost<=N).sort((a,b)=>b.n-a.n||a.cost-b.cost||a.s-b.s);for(const x of w)if(plan.length<3&&plan.every(p=>x.s>p.e+21*DAY||x.e<p.s-21*DAY))plan.push(x);plan.sort((a,b)=>a.s-b.s)}
  else{const short=windows(off,from,to,4,5),cheap=short.filter(x=>x.cost===1).filter((x,i,a)=>!a.some(y=>y.s<x.s&&y.e>=x.s)),long=$('w').value==='l',left=()=>N-plan.reduce((a,x)=>a+x.cost,0);
   plan=long?pick(cheap,N,12):pick(windows(off,from,to,9,['sc','nz'].includes($('c').value)?11:10),N,28);plan=fill(plan,long?[...cheap,...short.filter(x=>x.cost===2&&x.n===4&&d(x.s).getUTCDay()===5)]:cheap,left(),from,to)}
  const used=plan.reduce((a,x)=>a+x.cost,0),got=plan.reduce((a,x)=>a+x.n,0);
  head=!plan.length?(big||$('w').value==='l'?'Nothing fits in what’s left of the year.':'A whole week off takes four or five days of leave. Try long weekends.'):big?'Up to '+days(Math.max(...plan.map(x=>x.n)))+' off in a row. Pick one.':days(used)+' of leave, '+days(got)+' off.'+(used<N?' You’d have '+days(N-used)+' left.':'')}
 $('out').replaceChildren(el('strong',{textContent:head}),el('ol',{}));
 $('out').lastChild.append(...plan.map(x=>{const li=el('li'),book=[],hol=[];for(let t=x.s;t<=x.e;t+=DAY){if(set.has(t)&&![0,6].includes(d(t).getUTCDay()))hol.push(names.get(t));if(!off(t)){const l=book[book.length-1];l&&l[1]===t-DAY?l[1]=t:book.push([t,t])}}
  x.text=range(x.s,x.e);x.why=days(x.n)+' off'+(hol.length?', around '+hol[0]:'');li.append(el('strong',{textContent:x.text}),': '+x.why+'. Book '+book.map(b=>range(...b)).join(', ')+'.');return li}))};
$('c').onchange=()=>{ticks();show()};$('tool').oninput=e=>{if(e.target.id!=='c')show()};
$('tool').onsubmit=async e=>{e.preventDefault();if(!plan.length)return;const t='I’m working out my days off for 2027. '+(big?'I could do one of these:':'I’d be free:')+'\\n'+plan.slice(0,12).map(x=>'• '+x.text+' ('+days(x.n)+')').join('\\n')+'\\nWhich one are you coming on?\\n\\nWork out yours: https://roamsquad.app/vacation-day-planner/';
 if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({text:t})}catch{}return}
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into the group chat.'}catch{const a=el('textarea',{value:t,rows:8,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
$('cal').onclick=()=>{if(!plan.length)return;const f=t=>d(t).toISOString().slice(0,10).replace(/-/g,''),a=el('a',{href:URL.createObjectURL(new Blob([['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Roamsquad//Days off//EN',...plan.flatMap(x=>['BEGIN:VEVENT','UID:off-'+f(x.s)+'-'+x.n+'@roamsquad.app','DTSTAMP:'+f(Date.now())+'T000000Z','DTSTART;VALUE=DATE:'+f(x.s),'DTEND;VALUE=DATE:'+f(x.e+DAY),'SUMMARY:'+(big?'Possible trip':'Days off')+' ('+x.cost+' of leave)','TRANSP:TRANSPARENT','END:VEVENT']),'END:VCALENDAR'].join('\\r\\n')],{type:'text/calendar'})),download:'days-off-2027.ics'});a.click();$('said').textContent=big?'All the options are in the file. Delete the ones you don’t want.':'Open the file to add them.'};
ticks();show();
}
</script>
'''

AMTRAK = '''
<form class="tool" id="tool" aria-label="Amtrak group discount calculator">
 <div class="pair"><div><label for="n">How many of you</label><input type="number" id="n" min="1" max="14" value="5" inputmode="numeric"></div><div><label for="f">Normal coach fare for one, $</label><input type="number" id="f" min="0" step="any" value="80" inputmode="decimal"></div>
 <div><label for="d">Cost of driving, whole group, $</label><input type="number" id="d" min="0" step="any" inputmode="decimal"></div></div>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Copy for the group chat</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),usd=x=>'$'+(Math.round(x*100)/100).toLocaleString('en-US',{minimumFractionDigits:Math.round(x*100)%100?2:0,maximumFractionDigits:2});
const OFF=[0,0,0,15,25,37,47,54,60],pay=k=>k*(100-OFF[k])/100,people=k=>k===1?'one person':k+' people';
/* The cheapest way to put n people on bookings of eight or fewer. */
const best=[{c:0,g:[]}];for(let n=1;n<=14;n++){best[n]={c:1e9};for(let k=Math.min(8,n);k;k--){const c=best[n-k].c+pay(k);if(c<best[n].c-1e-9)best[n]={c,g:[k,...best[n-k].g]}}best[n].g.sort((a,b)=>b-a)}
let lines=[];
const show=()=>{const n=Math.floor(+$('n').value||0),f=Math.max(0,+$('f').value||0),d=Math.max(0,+$('d').value||0);$('said').textContent='';
 if(n<1)lines=['Put in how many of you are going.'];
 else if(n>14)lines=['With 15 or more, ask Amtrak for a group price instead. This discount is for up to eight people on one booking.'];
 else if(!f)lines=['Put in the normal fare for one person.'];
 else{const b=best[n],t=b.c*f,full=n*f;
  lines=[n<3?'No discount yet. It starts with three people.':'About '+usd(t/n)+' each, instead of '+usd(f)+'.',n===1?'You’d pay '+usd(t)+'.':'That’s '+usd(t)+' in total'+(n>2?', and you save '+usd(full-t)+'.':'.')];
  if(b.g.length>1)lines.push('Book separately: '+b.g.map(people).join(', then ')+'. One booking takes eight at most. Amtrak asks groups of nine to 14 to call 1-800-USA-RAIL, so check the price with them.');
  if(n===1)lines.push('Bring two friends and it would be about '+usd(best[3].c*f/3)+' each.');
  else if(n<8){const more=best[n+1],x=more.c*f-t;lines.push(x<f*.1?'Bring one more person and the total barely changes. It would be about '+usd(more.c*f/(n+1))+' each.':'With one more person it would be about '+usd(more.c*f/(n+1))+' each.')}
  if(d)lines.push(Math.abs(t-d)<1?'Driving costs about the same.':t<d?'The train is about '+usd(d-t)+' cheaper than driving.':'Driving is about '+usd(t-d)+' cheaper, before you count anybody’s time.')}
 $('out').replaceChildren(el('strong',{textContent:lines[0]}),...lines.slice(1).map(t=>el('p',{textContent:t})))};
$('tool').oninput=show;$('tool').onsubmit=async e=>{e.preventDefault();const t='The train, '+Math.floor(+$('n').value||0)+' of us:\\n'+lines.map(x=>'• '+x).join('\\n')+'\\nWorked out at https://roamsquad.app/amtrak-group-discount-calculator/';try{await navigator.clipboard.writeText(t);$('said').textContent='Copied.'}catch{const a=el('textarea',{value:t,rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};show();
}
</script>'''

PARKS = '''
<form class="tool" id="tool" aria-label="National park pass calculator for visitors to the US">
 <div class="pair"><div><label for="v">Visitors from abroad, 16 or over</label><input type="number" id="v" min="0" max="15" value="4" inputmode="numeric"></div><div><label for="u">People who live in the US</label><input type="number" id="u" min="0" max="14" value="0" inputmode="numeric"></div>
 <div><label for="b">How many of the 11 big parks</label><input type="number" id="b" min="0" max="11" value="3" inputmode="numeric"></div><div><label for="o">Other parks with a fee</label><input type="number" id="o" min="0" max="60" value="1" inputmode="numeric"></div>
 <div><label for="f">Usual fee per car, $</label><input type="number" id="f" min="0" step="any" value="35" inputmode="decimal"></div></div>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Copy for the group chat</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),num=(i,m)=>Math.min(m,Math.max(0,Math.floor(+$(i).value||0))),usd=x=>'$'+(Math.round(x*100)/100).toLocaleString('en-US',{minimumFractionDigits:Math.round(x*100)%100?2:0,maximumFractionDigits:2});
let lines=[];
const show=()=>{const v=num('v',15),u=num('u',14),b=num('b',11),o=num('o',60),f=Math.max(0,+$('f').value||0),n=v+u,gate=b*(f+100*v)+o*f,cost=u?80:250;$('said').textContent='';
 if(!n||!(b+o))lines=[!n?'Put in how many of you are going.':'Put in at least one park.'];
 else if(n>15)lines=['That’s more than one car. The pass covers up to 15 people in one private vehicle, so work out each car separately.'];
 else{const pass=cost<gate,name=u?'one US resident’s $80 pass':'one $250 pass';lines=[pass?(u?'Use ':n>1?'Share ':'Buy ')+name+'. You save '+usd(gate-cost)+'.':gate===cost?'It costs the same either way.':'Pay at the gate this time. It’s '+usd(cost-gate)+' cheaper than a pass.',(n>1?usd((pass?cost:gate)/n)+' each':usd(pass?cost:gate)+' for you')+(pass?', instead of '+usd(gate/n)+'.':'.'),'Without a pass: '+usd(gate)+' in total. With one: '+usd(cost)+'.'];
  if(u)lines.push(v?'The pass must belong to someone who lives in the US. They need to be in the car, with photo ID.':'You all live in the US, so nobody pays the $100 fee.');
  if(!pass&&b&&gate<cost){const more=Math.floor((cost-gate)/(f+100*v))+1;lines.push('With '+(more===1?'one more big park':more+' more big parks')+', the pass would be cheaper.')}}
 $('out').replaceChildren(el('strong',{textContent:lines[0]}),...lines.slice(1).map(t=>el('p',{textContent:t})))};
$('tool').oninput=show;$('tool').onsubmit=async e=>{e.preventDefault();const t='US national parks, '+(num('v',15)+num('u',14))+' of us:\\n'+lines.map(x=>'• '+x).join('\\n')+'\\nWorked out at https://roamsquad.app/share-a-us-national-park-pass/';try{await navigator.clipboard.writeText(t);$('said').textContent='Copied.'}catch{const a=el('textarea',{value:t,rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};show();
}
</script>'''

TERM = '''
<form class="tool" id="tool" aria-label="How many weekend trips can I afford this semester">
 <div class="pair"><div><label for="pot">Trip money, whole semester</label><input type="number" id="pot" min="0" step="any" value="1500" inputmode="decimal"></div><div><label for="free">Free weekends</label><input type="number" id="free" min="0" max="30" value="9" inputmode="numeric"></div>
 <div><label for="ride">Getting there and back</label><input type="number" id="ride" min="0" step="any" value="90" inputmode="decimal"></div><div><label for="n">Nights away</label><input type="number" id="n" min="1" max="10" value="2" inputmode="numeric"></div>
 <div><label for="room">Room, per night</label><input type="number" id="room" min="0" step="any" value="100" inputmode="decimal"></div><div><label for="who">People sharing it</label><input type="number" id="who" min="1" max="12" value="2" inputmode="numeric"></div>
 <div><label for="day">Food and fun, per day</label><input type="number" id="day" min="0" step="any" value="45" inputmode="decimal"></div></div>
 <div id="out" role="status"></div>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),v=i=>Math.max(0,+$(i).value||0),f=x=>Math.round(x).toLocaleString('en-US'),many=(n,w)=>n+' '+w+(n===1?'':'s');
const show=()=>{const n=Math.max(1,Math.floor(v('n'))),who=Math.max(1,Math.floor(v('who'))),free=Math.floor(v('free')),one=v('ride')+n*v('room')/who+(n+1)*v('day');if(!one){$('out').replaceChildren(el('p',{textContent:'Put in what a trip costs.'}));return}
 const can=Math.floor(v('pot')/one+1e-9),go=Math.min(can,free),left=v('pot')-go*one,out=[el('strong',{textContent:go?'You can afford '+many(go,'trip')+' like that':free?'That’s more than your trip money':'You’ve no free weekends'}),el('p',{textContent:'Each one costs you about '+f(one)+(go?', and you’d have '+f(left)+' left over.':free?'. Try one night, somewhere closer, or a shared room.':'.')})];
 if(go&&free>go)out.push(el('p',{textContent:'You have '+many(free,'free weekend')+', so stay in town for the other '+(free-go)+'. You came to live there, after all.'}));if(can>free&&free)out.push(el('p',{textContent:'You’ll run out of weekends before money. Add a night, or eat better.'}));
 if(who===1&&v('room')){const two=v('ride')+n*v('room')/2+(n+1)*v('day');out.push(el('p',{textContent:'Share the room with one person and it’s about '+f(two)+' each'+(Math.min(free,Math.floor(v('pot')/two+1e-9))>go?', which makes it '+many(Math.min(free,Math.floor(v('pot')/two+1e-9)),'trip')+'.':'.')}))}
 $('out').replaceChildren(...out)};
$('tool').oninput=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

PERMITS = '''
<form class="tool" id="tool" aria-label="Hiking permit lottery dates for 2027">
 <p><label for="m">When do you want to hike?</label><select id="m"></select></p>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Ask who’s in</button> <button type="button" class="btn" id="cal">Add reminders to my calendar</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),M=['January','February','March','April','May','June','July','August','September','October','November','December'],DAY=864e5,on=(m,d)=>Date.UTC(2027,m-1,d),md=t=>M[new Date(t).getUTCMonth()]+' '+new Date(t).getUTCDate();
/* Changed a date here? Run permit-windows.mjs and update calendars.py too. */
/* name, page, first and last day to enter for a hiking month, what to know, what to do if it has closed */
const L=[
['Angels Landing, Zion','https://www.nps.gov/zion/planyourvisit/angels-landing-hiking-permits.htm',m=>m<3?0:m<6?[on(1,1),on(1,20)]:m<9?[on(4,1),on(4,20)]:m<12?[on(7,1),on(7,20)]:[on(10,1),on(10,20)],m=>'Up to 6 people on one entry, and up to seven choices of day.'+(m===4?' No permits for April 19 to 22.':''),'There’s another draw every day, for the next day.'],
['The Wave, Arizona','https://www.recreation.gov/permits/274309',m=>[on(m-4,1),on(m-3,1)-DAY],'Up to 6 people. The draw is on the first of the next month.','There’s a daily draw too, but you have to be nearby to enter.'],
['Camping in the Grand Canyon','https://www.recreation.gov/permits/4675337',m=>({4:[on(-1,16),on(0,1)],5:[on(0,16),on(1,1)],6:[on(1,16),on(2,1)],7:[on(2,15),on(2,28)],8:[on(3,16),on(4,1)],9:[on(4,13),on(5,3)],10:[on(5,12),on(6,1)],11:[on(6,15),on(7,1)],12:[on(7,14),on(8,2)]})[m],'For trips that start in this month. Closes at 5 p.m. Arizona time.','Look for places that are left on Recreation.gov.'],
['Mount Whitney, California','https://www.recreation.gov/permits/445860',m=>m>4&&m<11?[on(2,1),on(3,1)]:0,'Results are out on March 15.','Dates nobody claimed open on April 22.'],
['The Subway, Zion','https://www.nps.gov/zion/planyourvisit/thesubway.htm',m=>m<4?0:m<7?[on(2,1),on(2,25)]:m<10?[on(5,1),on(5,25)]:[on(8,1),on(8,25)],'The route from the top needs ropes and cold swims.','There’s a daily draw, two days ahead.'],
['Half Dome, Yosemite','https://www.nps.gov/yose/planyourvisit/hdpermits.htm',m=>m>5&&m<11?[on(3,1),on(3,31)]:0,'Up to 6 people. The cables come down in the middle of October.','There’s a daily draw, two days ahead.'],
['Camping in the Enchantments, Washington','https://www.recreation.gov/permits/233273',m=>m>4&&m<11?[on(2,15),on(3,1)]:0,'For nights from May 15 to October 31. Day hikes don’t need the draw.','Dates nobody claimed open on April 1, and there’s a daily draw.'],
['Camping on the Wonderland Trail, Mount Rainier','https://www.recreation.gov/permits/4675317',m=>m>5&&m<10?[on(2,10),on(3,3)]:0,'Win and you get an early time to book, from March 21.','What’s left goes on sale on April 25.'],
['Camping in Yellowstone’s backcountry','https://www.recreation.gov/permits/4675323',m=>m>4&&m<11?[on(3,1),on(3,20)]:0,'For trips from May 15. Win and you get an early time to book, in April.','Everyone else can book from April 26.'],
['Camping in the North Cascades, Washington','https://www.recreation.gov/permits/4675322',m=>m>4&&m<11?[on(3,1),on(3,12)]:0,'For trips from May 14 to October 9. Win and you get an early time to book, from March 23.','Everyone else can book from April 29.']];
/* no draw: whoever books first. name, page, first day to book for a hiking month, what to know */
const B=[
['Camping in Grand Teton, and the Teton Crest Trail','https://www.recreation.gov/permits/4675342',m=>m>4&&m<11?on(1,11):0,'8 a.m. Mountain Time, for May to October.'],
['Camping in Rocky Mountain','https://www.nps.gov/romo/planyourvisit/wild_guide.htm',m=>m>4&&m<11?on(3,1):0,'8 a.m. Mountain Time, for May to October.'],
['Coyote Buttes South, Arizona','https://www.recreation.gov/permits/16851',m=>on(m-3,1),'Noon Mountain Time. Near The Wave, for the day only. The road in is deep sand.'],
['Camping in Paria Canyon, Utah and Arizona','https://www.recreation.gov/permits/74984',m=>on(m-3,1),'Noon Mountain Time. Only 20 people a day.']];
const now=new Date,today=Date.UTC(now.getFullYear(),now.getMonth(),now.getDate());let rows=[],book=[],month=6;
for(let m=3;m<13;m++)$('m').append(el('option',{value:m,textContent:M[m-1]+' 2027',selected:m===6}));
const show=()=>{month=+$('m').value;$('said').textContent='';
 rows=L.map(([n,u,f,k,x])=>({n,u,w:f(month),k:k.call?k(month):k,x})).filter(r=>r.w).map(r=>({...r,shut:today>r.w[1],open:today>=r.w[0]&&today<=r.w[1],when:md(r.w[0])+' to '+md(r.w[1])})).sort((a,b)=>a.shut-b.shut||b.open-a.open||(a.open?a.w[1]-b.w[1]:a.w[0]-b.w[0]||a.w[1]-b.w[1]));
 book=B.map(([n,u,f,k])=>({n,u,k,w:f(month)})).filter(r=>r.w).sort((a,b)=>a.w-b.w);
 const next=rows.find(r=>!r.shut);
 $('out').replaceChildren(el('strong',{textContent:!next?'The main draws for '+M[month-1]+' have closed.':next.open?next.n+' is open now. It closes on '+md(next.w[1])+'.':'Next: '+next.n+', from '+md(next.w[0])+'.'}),el('ul'));
 $('out').lastChild.append(...rows.map(r=>{const li=el('li');li.append(el('a',{href:r.u,textContent:r.n,rel:'noopener'}),': ',el('strong',{textContent:r.shut?'closed on '+md(r.w[1]):'enter '+r.when}),'. '+(r.shut?r.x:r.k));return li}));
 if(book.length){$('out').append(el('p',{textContent:'No draw for these. Whoever books first gets them:'}),el('ul'));$('out').lastChild.append(...book.map(r=>{const li=el('li');li.append(el('a',{href:r.u,textContent:r.n,rel:'noopener'}),': ',el('strong',{textContent:r.w<=today?'open since '+md(r.w):'opens '+md(r.w)}),'. '+r.k);return li}))}};
$('m').onchange=show;
$('tool').onsubmit=async e=>{e.preventDefault();const o=rows.filter(r=>!r.shut),t='I want to hike something big in '+M[month-1]+' 2027, and you need a permit first.'+(o.length?'\\n'+o.map(r=>'• '+r.n+': enter '+r.when).join('\\n'):'')+(book.length?'\\nNo draw, just book early:\\n'+book.map(r=>'• '+r.n+': '+(r.w<=today?'open now':'opens '+md(r.w))).join('\\n'):'')+'\\nWho’s in? I need names before I enter.\\n\\nAll the dates: https://roamsquad.app/hiking-permit-lottery-dates/';
 if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({text:t})}catch{}return}
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into the group chat.'}catch{const a=el('textarea',{value:t,rows:8,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
$('cal').onclick=()=>{const o=rows.filter(r=>!r.shut),later=book.filter(r=>r.w>today);if(!o.length&&!later.length){$('said').textContent='Nothing left to enter for this month. Try a later one.';return}
 const f=t=>new Date(t).toISOString().slice(0,10).replace(/-/g,''),ev=(t,s,r)=>['BEGIN:VEVENT','UID:permit-'+f(t)+'-'+[...L,...B].findIndex(l=>l[0]===r.n)+'-'+month+'@roamsquad.app','DTSTAMP:'+f(Date.now())+'T000000Z','DTSTART;VALUE=DATE:'+f(t),'DTEND;VALUE=DATE:'+f(t+DAY),'SUMMARY:'+s.replace(/,/g,'\\\\,'),'URL:'+r.u,'TRANSP:TRANSPARENT','END:VEVENT'];
 const a=el('a',{href:URL.createObjectURL(new Blob([['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Roamsquad//Permits//EN',...o.flatMap(r=>[...(r.open?[]:ev(r.w[0],'Permit draw opens: '+r.n,r)),...ev(Math.max(today,r.w[1]-2*DAY),'Closes '+md(r.w[1])+': '+r.n+' permit draw',r)]),...later.flatMap(r=>ev(r.w,'Booking opens: '+r.n,r)),'END:VCALENDAR'].join('\\r\\n')],{type:'text/calendar'})),download:'permit-draws-2027.ics'});a.click();$('said').textContent='Open the file to add them.'};
show();
}
</script>'''

def swap(text, *pairs):
    for a, b in pairs:
        assert a in text, a
        text = text.replace(a, b)
    return text

# The bachelorette calculator, for the other half.
GROOM = swap(BRIDE, ('Bachelorette', 'Bachelor party'), ('bachelorette trip', 'bachelor party'), ('the bride', 'the groom'), ('The bride', 'The groom'), ('Her room', 'His room'), ('Her activities', 'His activities'), ('Her dinners', 'His dinners'), ('except her travel', 'except his travel'),
    ('Decorations and extras, total', 'Rides, drinks for the house, extras, total'), ('dinners and decorations', 'dinners, rides and extras'), ('value="1200"', 'value="1400"'), ('value="90"', 'value="120"'), ('value="140"', 'value="280"'), ('for the guests', 'for the group'), ('Hi everyone! Here’s', 'Right, here’s'), ('/bachelorette-trip-planning/', '/bachelor-party-cost-calculator/'))

LATER = [
 dict(day='2026-12-31', group='Free tools for planning together',
  next=['find-a-date-that-works-for-everyone', 'group-trip-ideas', 'no-one-to-travel-with', 'trip-planning-checklist'],
  mention={
   'find-a-date-that-works-for-everyone': 'Not sure which days to offer? The <a href="../vacation-day-planner/">vacation day planner</a> finds the weeks that cost you the least leave.',
   'group-trip-ideas': 'Short on leave? See <a href="../vacation-day-planner/">which 2027 breaks give you the most days off</a>.',
   'no-one-to-travel-with': 'Haven’t picked your dates? Start with the <a href="../vacation-day-planner/">2027 vacation day planner</a>.',
   'group-trips-in-your-30s-and-40s': 'Counting every day of leave? The <a href="../vacation-day-planner/">vacation day planner</a> makes ten of them go further.'},
  guide=('vacation-day-planner', '2027 Vacation Day Planner: Make the Most of Your PTO', '2027 vacation day planner',
 'Turn nine days of leave into 29 days off. See which to book, and ask your friends.',
 'Which days to book off in 2027 for the longest breaks. Turn nine vacation days into 29 days off, in the US, UK, Canada, Australia, Singapore and seven more places.',
 'beach', '''
<p class="lead">Ten days of leave sounds like two weeks. Put them next to the right holidays and you get seven long weekends, or 18 days in a row. Tell it what you’ve got, and it’ll tell you what to ask your boss for.</p>''' + LEAVE + '''
<h2>The best days to book in 2027, in the US</h2>
<p>Each of these takes one day of leave, if your job gives you the holiday:</p>
<ul><li><strong>Friday, May 28:</strong> four days off with Memorial Day.</li><li><strong>Friday, July 2:</strong> four days off, because July 4 is a Sunday and the holiday moves to Monday.</li><li><strong>Friday, September 3:</strong> four days off with Labor Day.</li><li><strong>Wednesday, November 24:</strong> five days off with Thanksgiving and the Friday after it.</li><li><strong>Thursday, December 23:</strong> four days off, because Christmas is a Saturday and the holiday moves to Friday.</li></ul>
<p>The best value of the year is Thanksgiving week. Book Monday to Wednesday, November 22 to 24, and you’re off for nine days. If you get all the <a href="https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/" rel="noopener">federal holidays</a>, add January 15, February 12, June 17, October 8 and November 12 to the list.</p>
<h2>The best days to book in Canada</h2>
<ul><li><strong>February 12, May 21, September 3 and October 8:</strong> one day each, for a four-day weekend. The February one needs Family Day, or your province’s holiday on the same Monday.</li><li><strong>March 25:</strong> one day, four days off with Good Friday.</li><li><strong>July 2:</strong> one day, four days off, because Canada Day is a Thursday. In Quebec, June 25 does the same with Saint-Jean-Baptiste Day.</li><li><strong>December 28 to 31:</strong> four days of leave, ten days off, if you get the Mondays after Christmas and New Year. Both holidays fall on a Saturday.</li></ul>
<p>Holidays change by province. We ticked the common ones, so tick Easter Monday, the August holiday, September 30, November 11 or Boxing Day if you get them. Dates are from the <a href="https://www.canada.ca/en/revenue-agency/services/tax/public-holidays.html" rel="noopener">Canada Revenue Agency</a>, and Family Day’s is from <a href="https://www2.gov.bc.ca/gov/content/employment-business/employment-standards-advice/employment-standards/statutory-holidays" rel="noopener">British Columbia</a>.</p>
<h2>The best days to book in England and Wales</h2>
<ul><li><strong>March 22 to 25:</strong> four days of leave, ten days off, up to Easter Monday.</li><li><strong>April 30, May 28 and August 27:</strong> one day each, for a four-day weekend.</li><li><strong>December 29 to 31:</strong> three days of leave, ten days off, because Christmas and New Year both fall on weekends and <a href="https://www.gov.uk/bank-holidays" rel="noopener">the bank holidays move</a>.</li></ul>
<h2>The best days to book in Scotland</h2>
<ul><li><strong>April 30, May 28 and July 30:</strong> one day each, for a four-day weekend. The August holiday is August 2, four weeks before England’s.</li><li><strong>March 22 to 25:</strong> four days of leave, nine days off. Easter Monday isn’t a bank holiday in Scotland.</li><li><strong>November 29:</strong> one day, four days off, if your job gives you St Andrew’s Day on the Tuesday.</li><li><strong>December 29 to 31:</strong> three days of leave, 11 days off, because January 2 is a holiday too and moves to Tuesday, January 4.</li></ul>
<h2>The best days to book in Northern Ireland</h2>
<ul><li><strong>March 18 to 25:</strong> six days of leave, 13 days off, from St Patrick’s Day to Easter Monday.</li><li><strong>July 9:</strong> one day, four days off, because July 12 is a Monday.</li><li><strong>April 30, May 28 and August 27:</strong> one day each, for a four-day weekend.</li><li><strong>December 29 to 31:</strong> three days of leave, ten days off.</li></ul>
<h2>The best days to book in Ireland</h2>
<ul><li><strong>January 29, April 30, June 4, July 30 and October 22:</strong> one day each, for a four-day weekend.</li><li><strong>March 18 and 19:</strong> two days of leave, five days off, because St Patrick’s Day is a Wednesday.</li><li><strong>March 18 to 26:</strong> seven days of leave, 13 days off, up to Easter Monday. Good Friday isn’t a public holiday, so it’s one of the seven.</li></ul>
<p>Watch Christmas. It falls on a Saturday and St Stephen’s Day on a Sunday, and the <a href="https://www.workplacerelations.ie/en/what_you_should_know/public-holidays/" rel="noopener">Workplace Relations Commission</a> says you have no legal right to the next working day off. Your employer can give you another day or extra pay instead. Ask which, then tick December 27 and 28 if they’re yours.</p>
<h2>The best days to book in Australia</h2>
<ul><li><strong>January 25:</strong> one day, four days off in every state, because Australia Day is a Tuesday.</li><li><strong>March 22 to 25:</strong> four days of leave, ten days off, up to Easter Monday.</li><li><strong>December 29 to 31:</strong> three days of leave, ten days off, because Christmas and New Year both fall on weekends.</li><li><strong>April 23:</strong> one day, four days off, where Anzac Day gives you Monday, April 26. That’s New South Wales, Queensland, Western Australia, the ACT and the Northern Territory.</li><li><strong>June 11:</strong> one day, four days off with the King’s Birthday. In Queensland and Western Australia it’s on another date.</li><li><strong>November 1:</strong> one day, four days off in Melbourne, because the Cup is on a Tuesday.</li></ul>
<p>Pick your state in the planner and it uses your own holidays, from the <a href="https://www.fairwork.gov.au/employment-conditions/public-holidays/2027-public-holidays" rel="noopener">Fair Work Ombudsman’s list</a>. Three things to check: the Friday before the AFL Grand Final has no date yet, so it isn’t in there. Local show days aren’t either, apart from Brisbane’s and Hobart’s. And look up January 3, 2028, in New South Wales and the Northern Territory, because we couldn’t find it on their lists yet.</p>
<h2>The best days to book in New Zealand</h2>
<ul><li><strong>February 5, April 23, June 4 and October 22:</strong> one day each, for a four-day weekend with Waitangi Day, Anzac Day, King’s Birthday and Labour Day.</li><li><strong>June 24:</strong> one day, four days off, because Matariki is on a Friday.</li><li><strong>March 22 to 25:</strong> four days of leave, ten days off, up to Easter Monday.</li><li><strong>December 29 to 31:</strong> three days of leave, 11 days off, because January 2 is a holiday too and moves to Tuesday, January 4.</li></ul>
<p>Dates are from <a href="https://www.employment.govt.nz/leave-and-holidays/public-holidays/public-holidays-and-anniversary-dates" rel="noopener">Employment New Zealand</a>. Your region’s anniversary day is extra. It isn’t in the planner, so look for it on the same page.</p>
<h2>The best days to book in Singapore</h2>
<ul><li><strong>May 18, 19 and 21:</strong> three days of leave, nine days off. Hari Raya Haji is on the Monday and Vesak Day on the Thursday of the same week. It’s the best deal of the year.</li><li><strong>October 29:</strong> one day, four days off, because Deepavali is a Thursday.</li><li><strong>February 9 to 12:</strong> four days of leave, nine days off after Chinese New Year.</li><li><strong>Free long weekends:</strong> February 6 to 8, March 26 to 28, May 15 to 17 and August 7 to 9.</li></ul>
<p>Labour Day and Christmas fall on Saturdays. If Saturday is your day off anyway, ask about a day in lieu. Dates are from the <a href="https://www.mom.gov.sg/newsroom/press-releases/2026/0618-public-holidays-for-2027" rel="noopener">Ministry of Manpower</a>.</p>
<h2>The best days to book in Hong Kong</h2>
<ul><li><strong>February 10 to 12:</strong> three days of leave, nine days off with Lunar New Year.</li><li><strong>March 30 to April 2:</strong> four days of leave, 11 days off, from Good Friday to Ching Ming.</li><li><strong>October 4 to 7:</strong> four days of leave, ten days off, from National Day to Chung Yeung.</li><li><strong>May 14, July 2 and September 17:</strong> one day each, for a four-day weekend.</li></ul>
<p>These are the 17 <a href="https://www.gov.hk/en/about/abouthk/holiday/2027.htm" rel="noopener">general holidays</a>. If your job only gives you the statutory ones, untick the rest.</p>
<h2>The best days to book in South Africa</h2>
<ul><li><strong>March 23 to 25:</strong> three days of leave, ten days off. Human Rights Day is a Sunday, so you get Monday, March 22, and then Good Friday and Family Day follow.</li><li><strong>April 26:</strong> one day, four days off, because Freedom Day is a Tuesday. Public schools are closed that Monday too.</li><li><strong>December 17:</strong> one day, four days off with the Day of Reconciliation.</li><li><strong>June 14, 15, 17 and 18:</strong> four days of leave, nine days off around Youth Day.</li></ul>
<p>Dates are from <a href="https://www.gov.za/about-sa/public-holidays" rel="noopener">the government’s list</a>. When a holiday falls on a Sunday, the Monday is a holiday too. When it’s a Saturday, like Workers’ Day and Christmas in 2027, it isn’t.</p>
<h2>The best days to book in the Philippines</h2>
<ul><li><strong>December 27 to 29:</strong> three days of leave, ten days off, from Christmas Eve to January 2.</li><li><strong>March 22 to 24:</strong> three days of leave, nine days off in Holy Week.</li><li><strong>November 3 to 5:</strong> three days of leave, nine days off after All Saints’ and All Souls’ Day.</li><li><strong>November 29:</strong> one day, four days off with Bonifacio Day.</li></ul>
<p>Dates are from <a href="https://pco.gov.ph/news_releases/pbbm-declares-2027-regular-and-special-holidays/" rel="noopener">the president’s proclamation</a>. The two Eid holidays are announced later, so they aren’t in the planner. Some of these are special non-working days, and your pay can be different on those.</p>
<p>A public holiday isn’t always a day off. Your job decides, so check your contract, then untick any you don’t get.</p>
<h2>How to ask for the days</h2>
<ul><li><strong>Ask in January.</strong> Everybody at work can see the same calendar. The first person to ask usually gets Thanksgiving week.</li><li><strong>Offer something back.</strong> “I’d like July 2. I can cover the Friday before Labor Day.”</li><li><strong>Check two rules.</strong> How many days carry over to next year, and whether there are weeks when nobody can be off.</li><li><strong>Don’t spend it all.</strong> Keep a day or two for the plumber, a funeral or a Tuesday when you can’t face it.</li></ul>
<h2>The cheap weeks aren’t always the easy ones</h2>
<p>Holiday weekends save you leave, and they cost more in flights and rooms, because everyone else is off too. If money’s tighter than time, spend two ordinary days in March, late April or October. The planner does this with whatever’s left over.</p>
<h2>Now find out who’s coming</h2>
<p>Press “Ask my friends” and send your breaks to the group chat before their calendars fill up. When two or three dates look possible, settle it with the <a href="../find-a-date-that-works-for-everyone/">date finder</a>. If the answer is silence, <a href="../no-one-to-travel-with/">here’s how to go anyway</a>. And if you have the days but not the place, start a <a href="../travel-bucket-list/">travel bucket list</a>.</p>''',
 [('How can I get the most days off in 2027?', 'Book the days beside a public holiday. In the US, one day of leave next to Memorial Day, July 4, Labor Day, Thanksgiving and Christmas gives you 21 days off for five days of leave.'),
  ('Which week in 2027 gives the most time off for the least leave?', 'In the US, Thanksgiving week: three days of leave, November 22 to 24, give you nine days off if your job gives you the Friday. In England and Wales, December 29 to 31 give you ten. In Scotland the same three days give you 11.'),
  ('How do I get the most out of annual leave in Australia in 2027?', 'Book Monday, January 25 for four days off with Australia Day. Book March 22 to 25 for ten days off up to Easter Monday, and December 29 to 31 for ten days off over New Year. That’s eight days of leave for 24 days off.'),
  ('When are the long weekends in Singapore in 2027?', 'February 6 to 8, March 26 to 28, May 15 to 17 and August 7 to 9. One day of leave on May 21 or October 29 makes a four-day weekend, and May 18, 19 and 21 give you nine days off.'),
  ('When are the long weekends in South Africa in 2027?', 'March 20 to 22, March 26 to 29, August 7 to 9, September 24 to 26 and December 25 to 27. Take April 26 or December 17 for two more, of four days each.'),
  ('How many bank holidays are there in the UK in 2027?', 'Eight in England and Wales, nine in Scotland and ten in Northern Ireland. Christmas Day and Boxing Day fall on a weekend, so those holidays move to Monday, December 27 and Tuesday, December 28.'),
  ('How many public holidays are there in Ireland in 2027?', 'Ten. The first long weekend is St Brigid’s Day on Monday, February 1. Christmas Day and St Stephen’s Day fall on a weekend, and you don’t automatically get the Monday and Tuesday off.'),
  ('Does the planner save my answers?', 'No. It works in your browser and nothing is sent to us. Copy your breaks or add them to your calendar to keep them.')],
 ('Days booked. Now, who’s coming?', 'Find a travel buddy free'))),

 dict(day='2027-01-07', group='Company for one kind of trip',
  next=['travel-buddy-for-morocco', 'festival-buddy', 'road-trip-buddy', 'find-a-travel-buddy'],
  mention={
   'travel-buddy-for-morocco': 'Tangier goes dark for nearly five minutes on August 2, 2027. Here’s <a href="../find-an-eclipse-buddy/">how to find someone for the eclipse</a>.',
   'festival-buddy': 'Going for the sky instead? See <a href="../find-an-eclipse-buddy/">how to find an eclipse buddy for August 2027</a>.',
   'travel-bucket-list': 'One for the list: <a href="../find-an-eclipse-buddy/">the total solar eclipse of August 2, 2027</a>.',
   'travel-buddy-for-europe': 'Southern Spain sees a total eclipse on August 2, 2027. Here’s <a href="../find-an-eclipse-buddy/">how to find company for it</a>.'},
  guide=('find-an-eclipse-buddy', 'Find a Travel Buddy for the August 2027 Solar Eclipse', 'Find an eclipse buddy for August 2, 2027',
 'Compare eleven places, write your post, and share the room or the car.',
 'Going to the total solar eclipse on August 2, 2027? Compare how long it lasts in eleven places, from Tarifa to Luxor, then find a travel buddy.',
 'dunes', '''
<p class="lead">On August 2, 2027, the day goes dark over southern Spain, North Africa and Egypt. Your friends think it’s a long way to go for a few minutes. Somebody out there has already asked for the week off.</p>''' + ECLIPSE + '''
<p>Times are rounded from <a href="https://www.timeanddate.com/eclipse/in/egypt/luxor?iso=20270802" rel="noopener">timeanddate.com</a> and <a href="https://nationaleclipse.com/" rel="noopener">National Eclipse</a>. A few miles change them, so look up your exact spot on <a href="https://eclipse.gsfc.nasa.gov/SEgoogle/SEgoogle2001/SE2027Aug02Tgoogle.html" rel="noopener">NASA’s map</a>.</p>
<h2>How long it goes dark</h2>
<table><thead><tr><th>Place</th><th>Fully dark for</th></tr></thead><tbody><tr><td>Luxor, Egypt</td><td>6 min 22 s</td></tr><tr><td>Jeddah, Saudi Arabia</td><td>5 min 54 s</td></tr><tr><td>Sfax, Tunisia</td><td>5 min 40 s</td></tr><tr><td>Tangier, Morocco</td><td>4 min 51 s</td></tr><tr><td>Ceuta, Spain</td><td>4 min 49 s</td></tr><tr><td>Tarifa, Spain</td><td>4 min 39 s</td></tr><tr><td>Melilla, Spain</td><td>4 min 33 s</td></tr><tr><td>Gibraltar</td><td>4 min 28 s</td></tr><tr><td>Marbella, Spain</td><td>3 min 20 s</td></tr><tr><td>Cádiz, Spain</td><td>2 min 55 s</td></tr><tr><td>Málaga, Spain</td><td>1 min 55 s</td></tr></tbody></table>
<h2>Close isn’t enough</h2>
<p>You have to be inside the path. Just outside it, the sun is almost covered and the sky stays light. Seville and Granada are both great cities, and neither is the place to stand that morning. Almería is right on the edge, and timeanddate.com says the city just misses it. Check the map before you book anything.</p>
<h2>What’s worth sharing</h2>
<ul><li><strong>The room.</strong> Beds inside the path are the hard part. Two people can take a twin that one can’t afford.</li><li><strong>The car.</strong> If there’s cloud on the coast, a car lets you move early that morning. Leave hours before, because everyone else has the same idea.</li><li><strong>The waiting.</strong> The moon takes over an hour to cover the sun. It’s better with someone to be nervous with.</li></ul>
<h2>Where to find people</h2>
<ul><li><strong>Astronomy clubs.</strong> Yours may be organizing a trip, or know who is.</li><li><strong>Group tours.</strong> <a href="https://nationaleclipse.com/events/2027-total-solar-eclipse-tours.html" rel="noopener">National Eclipse</a> keeps a list by country. Ask whether you’d share a room or pay the single supplement.</li><li><strong>Eclipse groups online.</strong> Say your town and your nights, not just “Spain”.</li><li><strong>A travel buddy app.</strong> Put the date in the first line.</li></ul>
<h2>Agree on this before you book</h2>
<ol><li>If the forecast is bad the night before, do we drive or stay?</li><li>What time do we leave in the morning?</li><li>Is anyone taking photos, and will they want quiet?</li><li>What can each of us cancel, and until when?</li></ol>
<h2>Eyes and heat</h2>
<p>You need proper eclipse glasses for every moment the sun isn’t completely covered. Sunglasses don’t count. Read <a href="https://science.nasa.gov/eclipses/safety/" rel="noopener">NASA’s safety page</a>, and buy the glasses at home. It’s August, so take water, a hat and some shade, most of all in Egypt. Check your government’s travel advice for the country before you pay.</p>
<h2>Meeting someone new</h2>
<p>Have a video call first, meet somewhere public, and keep your own booking and way home. Popular dates attract scams too, so don’t send money to a stranger for a room you can’t check. The <a href="../travel-buddy-safety/">safety checklist</a> has the rest.</p>''',
 [('Where is the best place to see the 2027 eclipse?', 'Of the places we compare, Luxor in Egypt has the longest darkness, more than six minutes. Tarifa has the longest in mainland Spain, a little over four and a half. Spain is easier to reach for many people, and cooler.'),
  ('What time is the eclipse on August 2, 2027, in Spain?', 'In Cádiz, Tarifa and Málaga the sun is fully covered at about 10:45 in the morning, local time. The partial part begins about an hour earlier.'),
  ('Will Granada or Seville see the total eclipse in 2027?', 'No. Both cities are just outside the path, so they get a deep partial eclipse and the sky stays light. Málaga, Marbella and Cádiz are inside it.'),
  ('Can I go to see the eclipse alone?', 'Yes. You’ll be among crowds of people who came for the same thing. A buddy mainly helps with the price of a room and a car.')],
 ('August 2, 2027. Someone else needs half a room.', 'Find an eclipse buddy free'))),

 dict(day='2027-01-11', group='Company for one kind of trip',
  next=['find-a-hiking-buddy', 'find-a-backpacking-buddy', 'travel-with-strangers', 'solo-travel-packing-list'],
  mention={
   'find-a-hiking-buddy': 'Walking to Santiago in 2027? See <a href="../find-a-camino-buddy/">how to find a Camino buddy</a>.',
   'find-a-backpacking-buddy': 'For a long walk with company built in, look at <a href="../find-a-camino-buddy/">the Camino de Santiago</a>.',
   'solo-travel-over-50': 'Want to walk? Plenty of people do <a href="../find-a-camino-buddy/">the Camino</a> alone, at their own pace, and eat with others.',
   'travel-buddy-for-portugal': 'You can also walk from Porto to Santiago. Here’s <a href="../find-a-camino-buddy/">how to find someone for the Camino</a>.'},
  guide=('find-a-camino-buddy', 'Find a Camino Buddy: Walk the Camino de Santiago in 2027', 'Find a Camino buddy',
 'Work out your dates, write your post, and find someone to walk with.',
 'How to find a Camino de Santiago walking partner for 2027, a Holy Year: work out when you’d arrive, copy a post, where to ask, and what to agree on first.',
 'mountains', '''
<p class="lead">You can start the Camino by yourself and rarely eat alone. Even so, the first morning is easier with someone beside you. Work out your dates, then find a person who’s starting the same week.</p>''' + CAMINO + '''
<p>Distances are rounded. Routes differ by a few kilometers.</p>
<h2>2027 is a Holy Year, so plan earlier</h2>
<p>When July 25, the feast of St. James, falls on a Sunday, the cathedral keeps a Holy Year. That’s 2027, and <a href="https://caminoways.com/holy-door-santiago-2027" rel="noopener">the next one after it is 2032</a>. Expect more people, most of all in the last 100 km, around Easter (March 28) and in late July. If you want private rooms then, book them early. If you want quiet, look at spring or fall, or at a less-walked route.</p>
<h2>Where to find someone</h2>
<ul><li><strong>People near you.</strong> <a href="https://americanpilgrims.org/local-chapters/" rel="noopener">American Pilgrims on the Camino</a> has more than 60 local chapters in the US. They walk together and know who’s going. Many other countries have an association too.</li><li><strong>Camino forums and groups.</strong> Post your start town and date, not just “sometime in May”.</li><li><strong>A travel buddy app.</strong> Say your start, your daily distance and whether you want company all day or only at dinner.</li><li><strong>The first evening.</strong> Sit at the shared table. The people you meet on day one tend to turn up again on day four.</li></ul>
<h2>Agree on these before you set off</h2>
<ol><li><strong>How far a day.</strong> The difference between 15 km and 28 km is a different trip.</li><li><strong>Whether you walk together at all.</strong> Lots of pairs split up in the morning and meet at the next town. It’s the easiest way to stay friends.</li><li><strong>What time you start.</strong></li><li><strong>What happens if one of you gets blisters.</strong> Does the other wait, or walk on?</li><li><strong>That either of you can leave.</strong> No reason needed, no hard feelings.</li></ol>
<h2>If you want the certificate</h2>
<p>The cathedral’s certificate, the Compostela, needs at least the <a href="https://oficinadelperegrino.com/en/pilgrimage/the-compostela/" rel="noopener">last 100 km on foot</a>, or the last 200 km by bicycle. Carry the cathedral’s own pilgrim’s passport, the credencial, and get <a href="https://oficinadelperegrino.com/en/faqs/" rel="noopener">at least two stamps a day</a> on that part. Each of you needs your own. Check the Pilgrim’s Office pages again before you go, because rules do change.</p>
<h2>Walking with someone new</h2>
<p>Have a video call first, meet in a town and not on a trail, and book your own beds. Carry your own passport, card, phone, water and first-aid kit, so neither of you depends on the other. The <a href="../travel-buddy-safety/">safety checklist</a> has the rest, and a note to leave with someone at home.</p>''',
 [('Can I walk the Camino alone?', 'Yes, and many people do. The popular routes have towns, hostels and other walkers every day, so you can be alone while you walk and have company in the evening.'),
  ('Where should I start if I only have a week?', 'Sarria, Tui and Ferrol are all a little over 100 km from Santiago, which is about six days at 20 km a day. Sarria is on the busiest route.'),
  ('Is 2027 a Holy Year on the Camino?', 'Yes. July 25, the feast of St. James, is a Sunday in 2027. More people than usual are expected, so book beds early for Easter and July.')],
 ('Starting the same week? Find out before you fly.', 'Find a Camino buddy free'))),

 dict(day='2027-01-06', group='Free tools for planning together',
  next=['national-park-reservation-dates', 'hiking-permit-lottery-dates', 'road-trip-buddy', 'group-trip-packing-list'],
  mention={
   'national-park-reservation-dates': 'National park full? State parks have their own booking days. See <a href="../state-park-reservation-dates/">when each state opens</a>.',
   'road-trip-buddy': 'Camping on the way? Look up <a href="../state-park-reservation-dates/">how early each state’s parks open for booking</a>.',
   'group-trip-ideas': 'A state park campsite is the cheapest group trip there is. Check <a href="../state-park-reservation-dates/">the morning yours goes on sale</a>.',
   'hiking-permit-lottery-dates': 'No luck in a draw? Try <a href="../state-park-reservation-dates/">a state park campsite</a> nearby.'},
  guide=('state-park-reservation-dates', 'State Park Camping Reservations: When Each State Opens', 'When state park campsites open for booking',
 'Pick a state and your first night. See the morning its campsites go on sale.',
 'How far ahead you can book a state park campsite in all 50 states, from 90 days to 14 months. Pick your state and your first night to get the exact day.',
 'lake', '''
<p class="lead">In California, you can book a state park campsite six months ahead. In Texas it’s five months, in Iowa three, and in South Carolina thirteen. Miss the morning and the good sites are gone. Tell it where and when, and it tells you which day to be ready.</p>''' + STATE_TOOL + '''
<p>We read each state’s own pages on January 1, 2027. We couldn’t find a rule for Arkansas, Mississippi, Oklahoma or West Virginia, and the table says so.</p>
<h2>Every state’s booking rule</h2>
<p>The last column is an example, for a group arriving on the first Friday of August.</p>''' + STATE_TABLE + '''
<h2>Three states to watch this winter</h2>
<ul><li><strong>Maine</strong> opens its whole summer at once. <a href="https://www.maine.gov/dacf/parks/camping/reservations/reservation_tips.shtml" rel="noopener">Sebago Lake and Lily Bay</a> go first, on Monday, February 1, at 9 a.m. Every other park opens on Thursday, February 4. If you book Sebago in February, you have to stay at least four nights.</li><li><strong>Rhode Island</strong> has <a href="https://riparks.ri.gov/campgrounds" rel="noopener">put 2027 bookings on hold</a> while it changes its booking site. It hadn’t given a date when we looked.</li><li><strong>Alaska</strong> moved to <a href="https://dnr.alaska.gov/parks/" rel="noopener">a new booking site</a> in October 2026. Sign in before you need it, to check your old account came across.</li></ul>
<h2>How to get two sites next to each other</h2>
<ol><li><strong>Get the yeses first.</strong> How many people, how many tents, how many cars. Most sites have a limit on all three, and it’s on the park’s page.</li><li><strong>Choose the sites on the map the night before.</strong> Write down three pairs that touch.</li><li><strong>Two of you book at the same time.</strong> One site each, on two accounts. Stay on the phone.</li><li><strong>Look at group sites too.</strong> For ten or more, one group site can be cheaper than three small ones. They often open on a different day.</li><li><strong>Share the cost that morning.</strong> Put it in the <a href="../split-trip-costs/">trip cost splitter</a>, so two people aren’t left out of pocket.</li></ol>
<h2>Don’t book extra nights to cut later</h2>
<p>Some people book a long stay on the first morning, then drop the nights they don’t want. States have caught on. In <a href="https://www.vtstateparks.com/reservations" rel="noopener">Vermont</a>, a first-day booking can’t be changed for 22 days. If your stay runs past the edge of the window, it’s locked for 21 days in <a href="https://www.dnr.state.mn.us/reserve-faq/index.html" rel="noopener">Minnesota</a>, 18 in <a href="https://parksandrecreation.idaho.gov/discounts-policies-info/" rel="noopener">Idaho</a> and 12 in <a href="https://fwp.mt.gov/stateparks/fees-and-general-information" rel="noopener">Montana</a>.</p>
<h2>If it’s already full</h2>
<ul><li><strong>Go Sunday to Thursday.</strong> Weekends fill first, nearly everywhere.</li><li><strong>Look again about two weeks before.</strong> Plans change, and in Minnesota, say, <a href="https://www.dnr.state.mn.us/reserve-faq/index.html" rel="noopener">canceling is free</a> until then.</li><li><strong>Try the state next door.</strong> If yours opens nine months ahead and theirs opens three, you may still be early.</li><li><strong>Try a national park or forest.</strong> Those have <a href="../national-park-reservation-dates/">their own booking days</a>.</li></ul>''',
 [('How far ahead can you book a California state park campsite?', 'Six months, to the day. New dates open each morning at 8 a.m. Pacific. So for a first night of August 6, 2027, you book on February 6. A few of the busiest campgrounds use a draw instead.'),
  ('How far ahead can you book a Texas state park campsite?', 'Up to five months, and the window opens at 8 a.m. Hueco Tanks is different: three months.'),
  ('How far ahead can you book a Florida state park campsite?', 'Eleven months if you live in Florida, and ten months if you don’t. New dates open at 8 a.m. Eastern.'),
  ('Which state lets you book campsites the earliest?', 'Georgia, if you live there: 14 months. For everyone else it’s 13 months, in Georgia, South Carolina and Louisiana.'),
  ('When do Maine state park reservations open for 2027?', 'Sebago Lake and Lily Bay open on Monday, February 1, 2027, at 9 a.m. Eastern. All the other parks open on Thursday, February 4, at 9 a.m.')],
 ('Got the campsite, and a spare place by the fire?', 'Find a road trip buddy free'))),

 dict(day='2027-01-05', group='Free tools for planning together',
  next=['national-park-reservation-dates', 'hiking-permit-lottery-dates', 'find-a-hiking-buddy', 'road-trip-buddy'],
  mention={
   'hiking-permit-lottery-dates': 'Camping in Canada? See <a href="../parks-canada-reservation-dates/">every Parks Canada booking morning, on your clock</a>.',
   'national-park-reservation-dates': 'Going north? Here are the <a href="../parks-canada-reservation-dates/">2027 booking dates for Canada’s parks</a>.',
   'find-a-backpacking-buddy': 'Banff or the West Coast Trail? Check <a href="../parks-canada-reservation-dates/">the morning its permits open</a>.',
   'road-trip-buddy': 'Driving the Rockies? See <a href="../parks-canada-reservation-dates/">when Banff and Jasper campsites open</a>.'},
  guide=('parks-canada-reservation-dates', 'Parks Canada Reservation Dates 2027: Banff, Jasper and More', 'Parks Canada reservation dates for 2027',
 'Pick your park and your city. Get the exact hour booking opens on your clock.',
 'When Parks Canada bookings open for 2027: Banff January 22, Jasper January 26, West Coast Trail January 18, and the rest. See the right hour where you live.',
 'mountains', '''
<p class="lead">Each of Canada’s parks opens its whole 2027 season on one morning. Banff’s campsites are on January 22, and Jasper’s on January 26. And this year there’s a trap: 8 a.m. there may not be 8 a.m. where you are, even if it always was before.</p>''' + CANADA_TOOL + '''
<p>The dates come from <a href="https://parks.canada.ca/voyage-travel/reserve" rel="noopener">Parks Canada’s own list</a>, read on January 1, 2027. Check it again the day before.</p>
<h2>The clock trap in 2027</h2>
<p>In 2026, <a href="https://www2.gov.bc.ca/gov/content/governments/celebrating-british-columbia/daylight-saving-time" rel="noopener">British Columbia</a>, <a href="https://www.alberta.ca/albertas-new-time-system-abt" rel="noopener">Alberta</a> and <a href="https://gov.mb.ca/timechange/index.html" rel="noopener">Manitoba</a> stopped turning their clocks back. So this winter they’re an hour ahead of the US states below them. If you’re in Seattle and you sign in at 8, you’re an hour late.</p>
<table><thead><tr><th scope="col">When it’s 8 a.m. in</th><th scope="col">Seattle</th><th scope="col">Denver</th><th scope="col">Chicago</th><th scope="col">New York</th></tr></thead><tbody><tr><th scope="row">BC</th><td>7</td><td>8</td><td>9</td><td>10</td></tr><tr><th scope="row">Alberta</th><td>6</td><td>7</td><td>8</td><td>9</td></tr><tr><th scope="row">Manitoba</th><td>5</td><td>6</td><td>7</td><td>8</td></tr></tbody></table>
<p>All of those are in the morning, in January and February. Some older phones and calendars haven’t caught up with the change, so don’t count on them to work it out. Kootenay and Yoho are in BC, but they open on Alberta’s clock.</p>
<h2>Every 2027 opening date</h2>''' + CANADA_TABLE + '''
<h2>How the waiting line works</h2>
<p>The busiest parks use one: Banff, Jasper, Yoho, Kootenay, Waterton Lakes, Elk Island, Wood Buffalo and Pacific Rim, with the West Coast Trail. <a href="https://parks.canada.ca/voyage-travel/reserve/instructions" rel="noopener">Parks Canada explains it</a> like this:</p>
<ol><li><strong>Half an hour before,</strong> anyone on the booking site is moved to a waiting page.</li><li><strong>At exactly 8 a.m.,</strong> everyone there gets a random place in line. Coming at 7:31 is no better than 7:59.</li><li><strong>After 8,</strong> you join at the back.</li><li><strong>When it’s your turn,</strong> you have 30 minutes to go in.</li></ol>
<p>Make your account a few days before. If you haven’t booked since March 2023, you need a new one.</p>
<h2>Do it with friends</h2>
<ul><li><strong>Get everybody’s yes first.</strong> Dates, number of tents, and who pays. Nobody can think about it at 8 a.m.</li><li><strong>All of you join the line.</strong> Places are random, so four of you have four chances at a good one. Agree that whoever gets in first does the booking, and says so at once.</li><li><strong>Bring three choices.</strong> Same dates at another campground, or the same campground from Sunday to Wednesday.</li><li><strong>Split it the same day.</strong> Put it in the <a href="../split-trip-costs/">trip cost splitter</a> while people are still happy.</li></ul>
<h2>Lake O’Hara is different</h2>
<p>The campground opens on January 21 like the others. The day bus is a draw: you can enter until March 22. One Parks Canada page says it starts on March 1, and <a href="https://parks.canada.ca/pn-np/bc/yoho/activ/randonnee-hike/ohara" rel="noopener">another says March 2</a>. In a draw, there’s nothing to gain from being first.</p>
<h2>If you miss out</h2>
<p>Save a search on the booking site, and it’ll email you when a place comes free. People cancel all spring. And if you’d rather sleep in a town and drive in, all you’d book here is the Moraine Lake shuttle. It opens on April 15. In 2026, 60% of the seats were kept back until two days before, so it’s worth a second try.</p>''',
 [('When do Banff campsites open for 2027?', 'On Friday, January 22, 2027, at 8 a.m. Alberta time. That’s 7 a.m. in Denver, 9 a.m. in New York and 7 a.m. in Vancouver. Backcountry camping opens on Monday, January 25.'),
  ('When do Jasper campsites open for 2027?', 'Campsites open on Tuesday, January 26, and backcountry camping on Wednesday, January 27, both at 8 a.m. Alberta time.'),
  ('When do West Coast Trail reservations open for 2027?', 'On Monday, January 18, at 8 a.m. British Columbia time. That’s 7 a.m. in Seattle and 10 a.m. in New York.'),
  ('When can I book the Moraine Lake shuttle for 2027?', 'From Thursday, April 15, at 8 a.m. Alberta time. By then Denver’s clocks have changed too, so it’s 8 a.m. there as well.'),
  ('When does Bruce Peninsula open for 2027 bookings?', 'On Wednesday, February 3, at 8 a.m. Eastern. That covers Cyprus Lake, the backcountry sites, and parking for the Grotto.')],
 ('Got the site, short one tent-mate?', 'Find a hiking buddy free'))),

 dict(day='2027-01-04', group='Free tools for planning together',
  next=['hiking-permit-lottery-dates', 'road-trip-buddy', 'find-a-hiking-buddy', 'share-a-us-national-park-pass'],
  mention={
   'road-trip-buddy': 'Parks on the route? See <a href="../national-park-reservation-dates/">which day each park campground opens for booking</a>.',
   'find-a-hiking-buddy': 'Sleeping in the park? Check <a href="../national-park-reservation-dates/">when its campsites go on sale</a>.',
   'hiking-permit-lottery-dates': 'You’ll need somewhere to sleep too. Here’s <a href="../national-park-reservation-dates/">when park campsites open for 2027</a>.',
   'group-trip-ideas': 'Camping in a national park this summer? Here are the <a href="../national-park-reservation-dates/">2027 booking days</a>.'},
  guide=('national-park-reservation-dates', 'National Park Reservations 2027: Entry Rules and Camping Dates', '2027 national park reservation dates',
 'Pick your first night. See the day each campground opens, and ask who’s in.',
 'Which national parks need a reservation in 2027, and the exact day campsites open at Yosemite, Yellowstone, Acadia, Zion and more. Pick a date, set a reminder.',
 'mountains', '''
<p class="lead">A summer campsite in Yosemite can be gone in minutes, on a morning in winter when nobody’s thinking about tents. Tell it your first night. It tells you which morning to set the alarm for.</p>''' + PARK_TOOL + '''
<p>The rules come from each park’s own page and Recreation.gov, read on January 1, 2027. Most campgrounds on Recreation.gov open at 10 a.m. Eastern. Seasons and sites change, so open the link a few days before your date.</p>
<h2>Which national parks need a reservation to get in?</h2>
<p>Fewer than you’d think. Several haven’t said yet.</p>''' + PARK_ENTRY + '''
<p>“Not announced” means we found nothing on the park’s own pages on January 1, 2027. Look again in late February, and once more the week before you drive.</p>
<h2>Yosemite camping: the four mornings that matter</h2>
<p>Upper Pines, Lower Pines and North Pines open at 7 a.m. Pacific on the 15th, about five months ahead. This is <a href="https://www.nps.gov/yose/planyourvisit/camping.htm" rel="noopener">the park’s own table</a>:</p>
<table><thead><tr><th scope="col">First night</th><th scope="col">Book on</th></tr></thead><tbody><tr><td>May 15 to June 14</td><td>January 15</td></tr><tr><td>June 15 to July 14</td><td>February 15</td></tr><tr><td>July 15 to August 14</td><td>March 15</td></tr><tr><td>August 15 to September 14</td><td>April 15</td></tr></tbody></table>
<p>Missed it? Camp 4 opens seven days ahead. Half of Tuolumne Meadows opens two months ahead, on the 15th, and the other half two weeks ahead.</p>
<h2>What’s new at Yellowstone</h2>
<p>For summer 2027, Canyon, Madison, Grant, Bridge Bay and Fishing Bridge RV Park have moved to Recreation.gov. The <a href="https://www.yellowstonenationalparklodges.com/stay/plan/reservations/" rel="noopener">lodge company that runs them</a> says new dates open on the 5th of each month. The <a href="https://www.nps.gov/yell/planyourvisit/campgrounds.htm" rel="noopener">park’s page</a> says exactly six months before your stay. Be there for the earlier one.</p>
<h2>Want a bed instead?</h2>
<ul><li><strong>Yellowstone lodges:</strong> <a href="https://www.yellowstonenationalparklodges.com/stay/plan/reservations/" rel="noopener">13 months ahead</a>, on the 5th of each month.</li><li><strong>Grand Canyon South Rim:</strong> <a href="https://www.grandcanyonlodges.com/lodging/reservation-policies/" rel="noopener">13 months ahead</a>.</li><li><strong>Many Glacier Hotel and Lake McDonald Lodge:</strong> <a href="https://www.glaciernationalparklodges.com/plan-your-trip/faqs/" rel="noopener">13 months ahead</a>.</li><li><strong>Yosemite:</strong> <a href="https://www.nps.gov/yose/planyourvisit/lodging.htm" rel="noopener">366 days ahead</a>.</li></ul>
<p>So summer 2027 has been on sale for months. Look anyway. Plans fall through, and rooms come back.</p>
<h2>How to do it with friends</h2>
<ul><li><strong>Get a yes before the morning.</strong> You won’t have time to ask who’s coming while the sites are going.</li><li><strong>Two people, two screens.</strong> Agree who tries for which campground, so you don’t both book the same nights.</li><li><strong>Pick three sites each.</strong> Write the numbers down the night before.</li><li><strong>Check how many people and cars one site takes.</strong> It’s on the campground’s page. Six friends in three cars may need two sites.</li><li><strong>Check whose name goes on it.</strong> See whether the person who booked has to be there, before you pick the friend who always cancels.</li></ul>
<p>Hiking something famous while you’re there? Some trails need a permit as well. Here are the <a href="../hiking-permit-lottery-dates/">2027 permit lottery dates</a>. Visiting from abroad? See <a href="../share-a-us-national-park-pass/">whether to share a pass</a>.</p>
<h2>Free national park days in 2027</h2>
<p>There are five this year, half as many as in 2026. US residents don’t pay to get in on <a href="https://www.doi.gov/pressreleases/interior-department-announces-2027-fee-free-days-national-parks-us-residents" rel="noopener">February 15, June 14, August 25, October 27 and November 11</a>. You still pay for camping, and for any entry time you have to book. Martin Luther King Jr. Day and Juneteenth aren’t on the list.</p>
<p>National forests have <a href="https://www.recreation.gov/articles/location-spotlight/Visit-Your-Public-Lands-on-these-Fee-Free-Days/1166" rel="noopener">their own free days</a>, and there are seven: January 18, February 15, May 31, June 5, September 25, October 27 and November 11. They cover day-use fees, such as parking at a trailhead. Check the forest’s own page, because not every place takes part.</p>''',
 [('Do you need a reservation for Glacier National Park in 2027?', 'Not to drive in. The park says no vehicle reservations are needed anywhere in summer 2027. The Logan Pass shuttle needs a $1 ticket for each person, on sale from June 7.'),
  ('When are national parks free in 2027?', 'For US residents, on February 15, June 14, August 25, October 27 and November 11. Entrance is free on those days, but camping and timed-entry fees still apply.'),
  ('Do you need a reservation for Yosemite in 2027?', 'The park hadn’t announced one when we looked on January 1, 2027, and it didn’t use one in 2026. You do need to book a campsite or a room.'),
  ('When can I book Yosemite camping for July 2027?', 'For a first night up to July 14, on February 15. From July 15, on March 15. Both open at 7 a.m. Pacific on Recreation.gov.'),
  ('How far ahead can you book national park campsites?', 'Often six months to the day. Yosemite Valley opens five months ahead on the 15th, and Acadia opens a whole month at a time on the 1st.')],
 ('Site booked. Two sleeping bags short.', 'Find a hiking buddy free'))),

 dict(day='2027-01-12', group='Where to go',
  next=['find-a-hiking-buddy', 'find-a-backpacking-buddy', 'travel-buddy-for-costa-rica', 'travel-buddy-safety'],
  mention={
   'find-a-hiking-buddy': 'Dreaming of Machu Picchu? Permits are going now. Here’s <a href="../travel-buddy-for-peru/">finding an Inca Trail buddy</a>.',
   'find-a-backpacking-buddy': 'Heading for South America? See <a href="../travel-buddy-for-peru/">a travel buddy for Peru</a>.',
   'travel-buddy-for-costa-rica': 'Going further south? Here’s <a href="../travel-buddy-for-peru/">finding a buddy for Peru</a>.'},
  guide=('travel-buddy-for-peru', 'Find a Travel Buddy for Peru and the Inca Trail in 2027', 'Find a travel buddy for Peru',
 'Trail permits carry your name, so find your person before you book.',
 'How to find a travel buddy for Peru or an Inca Trail hiking partner in 2027: permits, altitude, an easy two-week route, a post to copy, and what to agree on.',
 'mountains', '''
<p class="lead">On most trips you can book now and find company later. The Inca Trail doesn’t work like that. Every permit has a name on it, so your buddy needs one too, for the same day.</p>
<h2>Write your post</h2>
<p>Say trek or no trek, and which week. It’s the first thing anyone will ask.</p>''' + post('Peru', 'May', 'two weeks', 'Cusco, the Inca Trail or a shorter walk, a few very long lunches', 'rushing up to altitude') + '''
<h2>If you want the Inca Trail</h2>
<p>These rules are from Peru’s Ministry of Culture, as of January 1, 2027. Ask your operator to confirm them.</p>
<ul><li><strong>You can’t walk it by yourselves.</strong> You book through a licensed operator, and they get the permit.</li><li><strong>There are <a href="https://www.gob.pe/institucion/cultura/normas-legales/7375645-294-2025-mc" rel="noopener">500 places a day</a> on the classic route,</strong> and guides, cooks and porters use them too. <a href="https://www.atlasandboots.com/travel-blog/inca-trail-permits-2027-everything-you-need-to-know/" rel="noopener">About 200</a> are left for hikers.</li><li><strong>The short route from kilometer 104 has its own 250.</strong> It’s one day of walking, and most tours then sleep in a hotel. Try it if your dates are gone, or if one of you won’t camp.</li><li><strong>You can now buy a year ahead.</strong> Permits for 2027 <a href="https://www.gob.pe/institucion/cultura/noticias/1485799-desde-el-15-de-diciembre-se-inicia-la-venta-de-boletos-de-ingreso-a-machupicchu-y-camino-inka-para-el-2027-segun-cronograma" rel="noopener">went on sale between December 15 and 25</a>. Since January 1, new dates open up to 365 days before the walk, so there’s no single opening day to wait for.</li><li><strong>It closes every February.</strong> No permits are <a href="https://busquedas.elperuano.pe/dispositivo/EX/2581617-1" rel="noopener">sold for those days</a>.</li><li><strong>A permit is only good for the person and date on it.</strong> Under <a href="https://busquedas.elperuano.pe/dispositivo/EX/2553922-1" rel="noopener">Peru’s rules</a> you can’t move it to another day either, except in a proven emergency. If one of you drops out, you can’t put a friend in the space.</li></ul>
<p>So do it in this order. Agree on a date and two spare ones. Choose one operator. Send both sets of passport details on the same day. Don’t book flights that can’t be refunded until each of you has the permit confirmed in writing.</p>
<h2>If it’s sold out, or you’d rather not</h2>
<p>There’s a shorter version of the trail with its own daily limit, and other treks near Cusco. Or take the train to Machu Picchu and keep your knees. Entry to Machu Picchu itself is a separate ticket for a set time and route, so buy the same one as each other.</p>
<h2>Two weeks that are easy to share</h2>
<ol><li><strong>Lima, two nights.</strong> Sea level, wonderful food, and lots of flights. Meet here.</li><li><strong>The Sacred Valley, three nights.</strong> Lower than Cusco, so it’s a gentler place to get used to the height.</li><li><strong>Machu Picchu,</strong> by train or on foot.</li><li><strong>Cusco, three nights.</strong> Markets, ruins and good coffee.</li><li><strong>Arequipa or Lake Titicaca</strong> with the days you have left. The lake is higher than Cusco.</li></ol>
<p>May to September is the dry season around Cusco, with cold nights. It’s also the busiest.</p>
<h2>Plan the height together</h2>
<p>The British government calls altitude sickness <a href="{GOV}peru/health" rel="noopener">a serious risk</a> in Cusco and Puno. The <a href="https://wwwnc.cdc.gov/travel/page/travel-to-high-altitudes" rel="noopener">CDC’s advice</a> is to go up gradually, and to skip alcohol and hard exercise for the first 48 hours. See a doctor before you go if you have a health condition.</p>
<p>It has nothing to do with who’s fitter. Agree now that if one of you feels bad, you both stop going up. It’s much easier to say in Lima than on a mountain.</p>
<h2>What else to agree on</h2>
<ul><li>Trek, train, or one of each and meet at the top?</li><li>A tent for two with someone you’ve just met, or pay for your own?</li><li>What happens to the deposit if one of you cancels?</li><li>Taxis: book through an app or your hotel. The same government <a href="{GOV}peru/safety-and-security" rel="noopener">warns about fake ones</a>, and says protests can stop the trains.</li></ul>
<p>Go for a long walk together before you share a tent. If you live far apart, have a video call, and go through the <a href="../travel-buddy-safety/">safety checklist</a>.</p>'''.replace('{GOV}', 'https://www.gov.uk/foreign-travel-advice/'),
 [('Can you hike the Inca Trail alone?', 'Not independently. You need a permit and a licensed operator. You can join a group on your own, though, and many people do.'),
  ('How do I find a hiking partner for the Inca Trail?', 'Post your exact dates in a hiking club or on a travel buddy app, agree on one operator, and book on the same day. Permits are in each person’s name and can’t simply be transferred.'),
  ('How far ahead should I book the Inca Trail?', 'Several months for the dry season, from May to September. Permits are on sale up to 365 days before the walk, and the trail closes every February.')],
 ('Same week, same operator, same mountain.', 'Find a buddy for Peru'))),

 dict(day='2027-01-13', group='Free tools for planning together',
  next=['group-trip-packing-list', 'split-trip-costs', 'group-trip-itinerary-template', 'vacation-with-another-family'],
  mention={
   'group-trip-packing-list': 'Cooking at the house? The <a href="../group-trip-meal-planner/">group trip meal planner</a> shares out the dinners and the washing up.',
   'vacation-with-another-family': 'Let the <a href="../group-trip-meal-planner/">meal planner</a> decide who cooks each night, so nobody has to ask.',
   'ski-trip-with-friends': 'Eating in saves the most on a ski trip. Share the cooking with the <a href="../group-trip-meal-planner/">group meal planner</a>.'},
  guide=('group-trip-meal-planner', 'Group Trip Meal Planner: Who Cooks, Who Washes Up', 'Group trip meal planner',
 'Add names and nights. Get dinners, cooks and washers-up for each one.',
 'A free meal planner for a group trip or vacation house. Add names and nights, get a fair cooking and washing-up plan with easy dinners, and copy it to the chat.',
 'table', '''
<p class="lead">On every house trip, two people cook all week and one person says “just tell me if you need help”. Share it out before you arrive, and nobody has to be told.</p>''' + MEALS + '''
<p><strong>Rather use a shared sheet?</strong> <a href="../files/group-trip-meal-planner.xlsx" download>Download it for Excel and Google Sheets</a>. It has a page for dinners, one for shopping, and one for what people can’t eat.</p>
<h2>How the turns work</h2>
<p>With four or more people, two cook and two others wash up, and it moves along the list every night. Whoever cooks never washes up the same evening. If someone truly can’t cook, let them swap a dinner for two rounds of washing up.</p>
<h2>Before anyone goes shopping</h2>
<ul><li><strong>Ask about food first.</strong> Allergies, things people don’t eat, and things they can’t stand. An allergy needs a real conversation, not a line in a chat.</li><li><strong>Look at the kitchen.</strong> Ask the host how big the biggest pan is, and if there’s a grill. Six people’s pasta doesn’t fit in a small pot.</li><li><strong>Each pair buys for its own dinner,</strong> or one pair does a single big shop. Both work. Everyone buying “a few bits” doesn’t.</li><li><strong>Put receipts in one place.</strong> The <a href="../split-trip-costs/">trip cost splitter</a> can leave out whoever skipped a meal.</li></ul>
<h2>Keep the first night easy</h2>
<p>Someone’s flight will be late, and nobody will know where the salt is. Bring one dinner that only needs heating, or order in. Save the ambitious one for the second night.</p>
<h2>Breakfast and lunch</h2>
<p>Don’t organize them. Buy bread, eggs, fruit, coffee and something for sandwiches, and let people get up when they like. One shared meal a day is plenty.</p>
<h2>Eat out on the last night</h2>
<p>That’s why the plan above puts it there. The fridge is empty, the kitchen’s clean, and you don’t leave a sink full of pans on the morning you check out.</p>
<h2 id="women">Is Peru safe for solo female travelers?</h2>
<p>Many women do the trek and the train alone. <a href="https://www.gov.uk/foreign-travel-advice/peru/safety-and-security" rel="noopener">The British government</a> says sexual assaults are infrequent but do happen, mostly around Cusco and Arequipa, and that dishonest tour agents in Cusco have targeted young women traveling alone.</p>
<ul><li><strong>Book tours from an office, and not from someone in the square.</strong> The free iPeru offices can tell you who’s registered.</li><li><strong>Don’t hail taxis on the street.</strong> Use an app, or have your hotel call one. At Lima airport, use the desks just outside the baggage hall.</li><li><strong>Keep your drink in sight,</strong> and think hard about ayahuasca ceremonies. They’re far from help, people have died, and assaults have been reported.</li></ul>''',
 [('Is Peru safe for solo female travelers?', 'Many women travel there alone. The British government says sexual assaults are infrequent but do happen, mostly around Cusco and Arequipa. Book tours from a proper office, don’t hail taxis on the street and keep your drink in sight.'),
  ('How do you split cooking on a group trip?', 'Give each dinner to two people and the washing up to two others, then move along the list each night. Agree on it before you arrive, and let people swap.'),
  ('What are easy meals for a big group on vacation?', 'Things people finish themselves: tacos, baked potatoes, pizza, burgers, or a big pot of chili or curry with rice. They cope with fussy eaters and late arrivals.')],
 ('There’s a spare chair at dinner. Find someone who’d like it.', 'Post your trip free'))),

 dict(day='2027-01-08', group='Free tools for planning together',
  next=['solo-spring-break', 'first-solo-trip', 'group-trips-for-solo-travelers', 'hostel-etiquette'],
  mention={
   'solo-spring-break': 'Under 21? See <a href="../what-can-you-book-at-18/">which cruises, hotels and rental cars you can book</a>.',
   'cruise-buddy': 'Are either of you under 21? Check <a href="../what-can-you-book-at-18/">which cruise lines let you sail without someone older</a>.',
   'first-solo-trip': 'Is it your first trip at 18 or 19? Here’s <a href="../what-can-you-book-at-18/">what you can book on your own</a>.',
   'road-trip-buddy': 'If the driver’s under 25, look up <a href="../what-can-you-book-at-18/">the age rules for rental cars</a> first.'},
  guide=('what-can-you-book-at-18', 'Can You Get a Hotel at 18? Airbnb, Cruise and Car Rules Too', 'What can you book at 18, 19 or 20?',
 'Pick your age. See which cruises, hotels, hostels and cars will take you.',
 'Can an 18-year-old check into a hotel, rent an Airbnb, book a cruise or rent a car? The age rules of 27 companies, with a link to each, and what to do if it’s no.',
 'beach', '''
<p class="lead">You can vote, sign a contract and join the army. Then a hotel desk tells you to come back with your mom. Pick your age and see who’ll take you before you pay.</p>''' + AGE_TOOL + '''
<h2>Can you book a cruise at 18?</h2>
<p>From the US, mostly not without someone who’s 21. Virgin Voyages, Margaritaville at Sea and Disney are the exceptions we found. And some lines that say 21 in Florida say 18 in Barcelona.</p>''' + ages('Cruises') + '''
<p>Carnival, Royal Caribbean, Celebrity and Norwegian make exceptions for married couples and people in the US or Canadian military, with proof. Your age counts on the day you sail. On most ships that leave from the US, you have to be 21 to drink as well.</p>
<h2>Can an 18-year-old rent a hotel room or an Airbnb?</h2>
<p>Often, yes. There’s no single rule for hotels. Many chains let each hotel choose, so two with the same sign outside can want different ages. <a href="https://www.woodspring.com/policies" rel="noopener">WoodSpring Suites</a> tells you to ask the one you want. Beach and party towns are the strictest.</p>''' + ages('Places to stay') + '''
<p>For any other hotel, search its page for “minimum check-in age” before you book. Going for spring break? We looked up <a href="../solo-spring-break/#checkin">''' + f'{len(BEACH_HOTELS)} hotels in spring break towns</a>, and {sum(h[2] == 18 for h in BEACH_HOTELS)}' + ''' of them take you at 18. In Mexico and the Dominican Republic, <a href="../solo-spring-break/#checkin">some resorts also want someone over 30 in each student room</a>.</p>
<h2>Can you rent a car at 18?</h2>
<p>In New York and Michigan, yes. In most other states, you’ll wait until 20 or 21. Expect to pay extra each day until you’re 25.</p>''' + ages('Rental cars, US') + '''
<p>Work out the daily fee for the whole trip before you choose a driver. If one of you is 25, let them drive.</p>
<h2>Group tours for 18 and up</h2>
<p>These are made for your age, so nobody asks where your parents are. The rooms, the bus and the company are sorted.</p>''' + ages('Group tours') + '''
<h2>Trains and buses</h2>
''' + ages('Trains and buses') + '''
<h2>If they say no</h2>
<ul><li><strong>Call the hotel, not the booking site.</strong> Ask, “I’m 19. Can I check in on my own on March 12?” Then ask for the answer by email.</li><li><strong>Put the oldest friend’s name on it.</strong> They have to be there at check-in, with the card and the ID.</li><li><strong>Try a hostel.</strong> Most of the people in the kitchen will be your age.</li><li><strong>Don’t lie about it.</strong> They check ID at the desk, and you could lose the room and the money.</li></ul>
<h2>Going with someone you met online?</h2>
<p>Have a video call, meet somewhere public first, and keep your own booking. The <a href="../travel-buddy-safety/">safety checklist</a> takes five minutes. Roamsquad is for people of 18 and over.</p>
<p>We read these rules on each company’s own site on January 1, 2027. They do change, so open the link before you pay.</p>''',
 [('Can an 18-year-old check into a hotel?', 'At many hotels, yes, but each one sets its own age. Motel 6 says 18, with 19 to 21 at some locations. In beach and party towns, 21 is common and a few say 25. Check the hotel’s own page before you pay.'),
  ('Can you stay at an all-inclusive in Mexico at 18?', 'At some. Krystal Cancún, Sunscape Cancún and Casa Dorada in Cabo San Lucas check you in at 18. Hard Rock wants someone over 30 in each student room, and RIU takes spring break groups from 21, at five of its hotels only. Ask for the student policy before you pay.'),
  ('Can you stay at Disney World or Universal at 18?', 'Disney World’s 2025 package terms say you have to be 18 to check in. Universal Orlando’s hotels want someone who’s 21, or active military ID.'),
  ('Can you rent an Airbnb at 18?', 'Yes. Airbnb’s minimum age for an account is 18. In the US, a host can set a minimum age of up to 25, but only for the person who books, and they have to tell you before you book.'),
  ('Can you go on a cruise at 18 without your parents?', 'On Virgin Voyages, Margaritaville at Sea and Disney Cruise Line, yes. Royal Caribbean and Celebrity say 21 from North America and 18 from Europe. Norwegian, Princess and Holland America want someone of 21 with you, and Carnival wants a parent, guardian, husband or wife, or a relative of 25 or over.'),
  ('Can you rent a car at 18 in the US?', 'In New York and Michigan, yes, for a large daily fee. Hertz starts at 20 in most other states, and Enterprise, Avis and Budget at 21.')],
 ('Old enough to go. Nobody free to come.', 'Find a travel buddy free'))),

 dict(day='2027-01-09', group='Free tools for planning together',
  next=['room-split-calculator', 'split-trip-costs', 'group-trip-agreement', 'group-trip-budget-template'],
  mention={
   'room-split-calculator': 'Couples and singles in one house? <a href="../split-costs-couples-and-singles/">Compare three fair ways to split it</a>.',
   'split-trip-costs': 'Is one of you single and the rest in couples? See <a href="../split-costs-couples-and-singles/">how to split the house fairly</a>.',
   'how-to-travel-with-friends': 'If some of you are couples, agree early on <a href="../split-costs-couples-and-singles/">how you’ll split the house</a>.'},
  guide=('split-costs-couples-and-singles', 'Splitting Trip Costs Between Couples and Singles Fairly', 'Splitting costs between couples and singles',
 'See three fair ways side by side, then let the group choose.',
 'How should couples and singles split a vacation rental? Compare paying by person, by room or half and half with a free calculator, then send it to the group.',
 'beach', '''
<p class="lead">Two couples and one single friend rent a house. Should the single friend pay a third or a fifth? Both answers sound fair to whoever’s saying them. Put the numbers side by side and choose together.</p>''' + PAIRS + '''
<h2>What each way says</h2>
<ul><li><strong>By person.</strong> Everybody uses the kitchen, the pool and the view the same. It’s kindest to the single friend, who gets a whole room for it.</li><li><strong>By room.</strong> You pay for the door you close at night. It’s kindest to couples, and it can raise the single friend’s bill a lot.</li><li><strong>Half and half.</strong> Half the price is for the bedrooms and half is for the house you all share. It lands in the middle, and it’s the one we’d start with.</li></ul>
<h2>When to change the numbers</h2>
<ul><li><strong>The single friend gets the sofa bed</strong> or the tiny room. Then paying by person is already plenty, and less is fair. The <a href="../room-split-calculator/">room split calculator</a> prices each room by itself.</li><li><strong>Someone stays fewer nights.</strong> Count nights, not people.</li><li><strong>One room is far better.</strong> Whoever wants it pays more, couple or not.</li></ul>
<h2>Everything that isn’t the house</h2>
<p>Food, tickets and taxis go by person, always. A couple is two people at dinner. That’s where single friends quietly pay too much: “let’s split it three ways” between two couples and one person means one of them is paying for a third of everything.</p>
<h2>How to bring it up</h2>
<p>Do it before you book, in the group, with numbers: “Here are three ways to split it. Which feels fair?” It’s much harder for a single friend to say it alone after everyone’s agreed. If you’re half of a couple, be the one who asks.</p>''',
 [('Should couples pay more for a vacation rental?', 'A couple should usually pay more in total than a single person, because two people are using the house. Per person, they often pay a little less, because they share a room. Splitting half the cost by room and half by person is a good middle.'),
  ('How do you split an Airbnb with one couple and one single person?', 'By person, each pays a third. By room, the couple pays half between them and the single person pays half. Half and half puts the single person at about 42% and each of the couple at about 29%.')],
 ('Tired of being the odd one out? Meet other people going solo.', 'Find travelers free'))),

 dict(day='2027-01-22', group='Free tools for planning together',
  next=['friend-canceled-trip', 'group-trip-agreement', 'group-trip-budget-template', 'split-costs-couples-and-singles'],
  mention={
   'organize-a-group-trip': 'Collect before you book. This <a href="../collect-money-for-a-group-trip/">payment schedule and tracker</a> keeps it friendly.',
   'group-trip-budget-template': 'Know the number? <a href="../collect-money-for-a-group-trip/">Turn it into a payment plan</a> and keep track of who has paid.',
   'bachelorette-trip-planning': 'To get the money in without chasing everyone, use a <a href="../collect-money-for-a-group-trip/">payment schedule</a>.',
   'friend-canceled-trip': 'Next time, take deposits first. Here’s <a href="../collect-money-for-a-group-trip/">how to collect money for a group trip</a>.'},
  guide=('collect-money-for-a-group-trip', 'How to Collect Money for a Group Trip (Free Payment Plan)', 'How to collect money for a group trip',
 'Make a payment schedule, copy it to the chat, and tick off who has paid.',
 'Collect money for a group trip without chasing friends: a free payment schedule with dates, a tracker for who has paid, and a kind reminder you can copy.',
 'plane', '''
<p class="lead">The person who books is the person who’s out of pocket. Don’t be a bank for your friends. Agree on dates and amounts first, collect the deposit, and only then press “book”.</p>''' + COLLECT + '''
<p><strong>Rather use a spreadsheet?</strong> <a href="../files/group-trip-payment-tracker.xlsx" download>Get the payment tracker for Excel and Google Sheets</a>. Type in what each person sends, and it shows who still owes what.</p>
<h2>Three rules that save you</h2>
<ol><li><strong>No deposit, no place.</strong> “I’m definitely in” isn’t a payment. A small deposit tells you who’s really coming before you book for that number.</li><li><strong>Your last date comes before theirs.</strong> If the house wants its final payment on the 30th, ask your friends for the 20th.</li><li><strong>Say the refund rule at the start.</strong> The simplest one: if you drop out, you get back whatever can be recovered, or whatever your replacement pays.</li></ol>
<h2>Where to keep the money</h2>
<ul><li><strong>Let people pay the provider directly</strong> whenever that’s possible. Many tours and some hotels take separate payments, and then there’s nothing to collect.</li><li><strong>Keep trip money apart from your own.</strong> A separate account or savings pot makes it easy to see what’s there.</li><li><strong>Know what a friends payment covers.</strong> Venmo, for example, says its Purchase Protection <a href="https://venmo.com/purchaseprotection" rel="noopener">doesn’t cover payments to friends and family</a>. That’s fine for someone you know well. It’s a poor way to pay a stranger.</li></ul>
<h2>When someone doesn’t pay</h2>
<p>Remind them once, privately, and assume they forgot. If the date passes again, call. There may be a reason they don’t want to type. Offer smaller payments if you can afford to, and give them a day after which you’ll offer their place to someone else. Then do it. Here are <a href="../how-to-travel-with-friends/">words for that message</a>.</p>
<h2>If you’re paying someone you’ve only met online</h2>
<p>Don’t send trip money to a person you haven’t met. Book your own bed and ticket in your own name, and split shared things when you’re there. More in the <a href="../travel-buddy-safety/">safety checklist</a>.</p>''',
 [('How much deposit should I ask for on a group trip?', 'Enough to cover each person’s share of anything you can’t get refunded in the first booking. That way a dropout doesn’t cost you or the others money.'),
  ('How do I ask friends to pay for a trip upfront?', 'Give the full price, the dates and the reason together: “It’s 750 each, 150 by Friday to hold the house. I’ll book once everyone’s deposit is in.”')],
 ('A place opened up? Offer it to someone who wants to go.', 'Post your trip free'))),

 dict(day='2027-01-30', group='Trips for your kind of group',
  next=['vacation-with-another-family', 'group-trip-meal-planner', 'find-a-date-that-works-for-everyone', 'collect-money-for-a-group-trip'],
  mention={
   'vacation-with-another-family': 'Bringing three generations? See the <a href="../family-reunion-trip-planner/">family reunion trip planner</a>.',
   'birthday-trip-ideas': 'If the whole family’s coming, split it by household with the <a href="../family-reunion-trip-planner/">family reunion trip planner</a>.',
   'group-trip-ideas': 'Planning for grandparents and toddlers at once? Start with the <a href="../family-reunion-trip-planner/">family reunion trip planner</a>.'},
  guide=('family-reunion-trip-planner', 'Family Reunion Trip Planner: Costs by Household and Timeline', 'Family reunion trip planner',
 'Split the cost by household, then follow a timeline from a year out.',
 'Plan a family reunion trip: a free calculator that splits shared costs by household, with children counted your way, plus a timeline and how to share the jobs.',
 'lake', '''
<p class="lead">Your aunt wants a cruise, your brother has three kids and no money, and Grandma only wants everybody in one room. You can do this. Start with what it costs each household.</p>''' + REUNION + '''
<p><strong>Rather use a spreadsheet?</strong> <a href="../files/family-reunion-budget.xlsx" download>Get the reunion budget for Excel and Google Sheets</a>. It splits the costs by household and keeps track of who’s paid, with a page for jobs and one for who’s coming.</p>
<h2>A fair way to split it</h2>
<p>Splitting by household sounds simple, but then Aunt June pays the same as a family of five. Splitting by person charges a baby like a grown-up. Counting children as half is a good place to start. If some relatives earn far more than others, someone may want to put in extra. Let them offer, quietly.</p>
<h2>When to do what</h2>
<ul><li><strong>A year before:</strong> choose the date. Offer two or three weekends and let people mark them in the <a href="../find-a-date-that-works-for-everyone/">date finder</a>. School holidays decide most of it.</li><li><strong>Nine months before:</strong> choose the place and set a price limit. Big houses for a dozen people go early.</li><li><strong>Six months before:</strong> collect deposits, then book.</li><li><strong>Three months before:</strong> ask about food, stairs, wheelchairs, cots and medicine.</li><li><strong>One month before:</strong> share the plan, the rooms and the <a href="../group-trip-meal-planner/">cooking turns</a>.</li><li><strong>The week before:</strong> send one message with the address, the arrival times and one phone number to call.</li></ul>
<h2>Choosing the place</h2>
<ul><li><strong>Closest for the people who find travel hardest.</strong> That’s usually the oldest and the youngest.</li><li><strong>One big shared room.</strong> It matters more than a pool. It’s where the reunion happens.</li><li><strong>A bedroom and bathroom downstairs,</strong> with no steps to the front door.</li><li><strong>Several small places next to each other</strong> can beat one huge house. Everybody gets their own door to close.</li></ul>
<h2>Plan one thing a day</h2>
<p>One meal or one outing with everyone, and the rest is free. Take the big family photo on the first full day, while people are still clean and all there. Ask one person to record the oldest relatives telling a story. In ten years, that’s what you’ll be glad you did.</p>
<h2>Don’t do it all yourself</h2>
<p>Hand out jobs by name: one for money, one for food, one for the children’s games, one for rides from the airport. “Can everyone help?” means nobody will.</p>''',
 [('How do you split the cost of a family reunion?', 'Count each adult as one and each child as half, divide the shared costs by the total, and charge each household for its people. Check privately whether anyone needs a lower price.'),
  ('How far ahead should you plan a family reunion trip?', 'About a year if people are traveling or you need a large house. The date is the hardest part, so settle that first.')],
 ('For the trips your family won’t come on.', 'Find a travel buddy free'))),

 dict(day='2027-02-16', group='Where to go',
  next=['travel-buddy-for-greece', 'travel-buddy-for-europe', 'travel-buddy-for-portugal', 'find-a-travel-buddy'],
  mention={
   'travel-buddy-for-europe': 'Only want one country, with trains between the famous cities? See <a href="../travel-buddy-for-italy/">finding a travel buddy for Italy</a>.',
   'travel-buddy-for-greece': 'Going on to Italy? Here’s <a href="../travel-buddy-for-italy/">how to find a travel buddy for Italy</a>.',
   'travel-buddy-for-portugal': 'Choosing between the two? Compare it with <a href="../travel-buddy-for-italy/">Italy with a travel buddy</a>.'},
  guide=('travel-buddy-for-italy', 'Find a Travel Buddy for Italy: Trains, Costs and Venice Rules', 'Find a travel buddy for Italy',
 'An easy route by train, what’s cheaper for two, and the Venice day fee.',
 'How to find a travel buddy for Italy: write your post, follow an easy train route, see what’s cheaper shared, and check the 2027 Venice day-visitor fee.',
 'train', '''
<p class="lead">Italy is easy alone until dinner. Half the menu is made for sharing, and the boat, the driver and the good room are all priced for two. It’s a very good country to have one other person in.</p>
<h2>Write your post</h2>
<p>Change anything, then copy it to wherever you’re asking: a group chat, a forum or <a href="../">Roamsquad</a>.</p>''' + post('Italy', 'early October', '10 days', 'Rome, Florence and Venice by train, long lunches, one museum a day', 'five cities in a week') + '''
<h2>A route two people can agree on</h2>
<ul><li><strong>Rome, 4 nights.</strong> Enough for the big sights and one day of doing nothing useful.</li><li><strong>Florence, 3 nights.</strong> About an hour and a half from Rome by fast train. Go into the hills for a day.</li><li><strong>Venice, 2 or 3 nights.</strong> About two hours more. Stay the night, because it’s a different city once the day visitors leave.</li></ul>
<p>Prefer the south? Naples is a little over an hour from Rome by fast train, and it’s the way in to Pompeii and the Amalfi Coast. Choose north or south. Both in ten days is mostly luggage.</p>
<h2>What’s cheaper with a buddy</h2>
<ul><li><strong>Rooms.</strong> A twin often costs little more than a single. Say “two beds” when you book, because a “double” means one.</li><li><strong>A car in Tuscany.</strong> Split it for two or three days, not the whole trip. Many old towns keep cars out of the center and fine you by camera, so ask your hotel where to park.</li><li><strong>A driver or a boat on the Amalfi Coast.</strong> Painful for one, reasonable for three or four.</li><li><strong>Dinner.</strong> One starter, one pasta, one main, two forks.</li></ul>
<p>Trains and museum tickets cost the same alone, so book your own and keep your own.</p>
<h2>The Venice day fee in 2027</h2>
<p>Day visitors pay to enter Venice’s old city on 72 days between March 26 and August 15, 2027, from 8:30 to 16:30. The city has said it’s 5 euros if you pay at least ten days ahead, and 10 euros after that. The <a href="https://cda.ve.it/en" rel="noopener">official booking site</a> lists the days. The city hadn’t published every detail when we checked in December 2026, including how overnight guests register, so look at the <a href="https://live.comune.venezia.it/it/2026/10/contributo-di-accesso-la-giunta-approva-il-calendario-2027-72-giornate-da-venerdi-santo" rel="noopener">city’s announcement</a> (in Italian) and the <a href="https://cda.veneziaunica.it/en" rel="noopener">official booking site</a> before you go.</p>
<h2>When to go</h2>
<p>April to early June and September to October are kindest: warm, busy but bearable. July and August are hot and crowded. Around August 15 many Italians are on holiday, so some family restaurants in the cities close.</p>
<h2>Ask each other first</h2>
<ol><li>How many churches and museums a day before you’ve had enough?</li><li>Is lunch a sandwich on a step, or two hours at a table?</li><li>Will you book the big sights ahead, or queue?</li><li>What does dinner cost on a normal night?</li><li>Is an afternoon apart fine? (Say yes.)</li></ol>
<h2>Meeting someone new</h2>
<p>Have a video call before you book anything. Meet in a busy square in the daytime, start with your own rooms, and keep your own tickets. Go through the <a href="../travel-buddy-safety/">safety checklist</a> together, and see whether you’d get along with the <a href="../travel-compatibility-quiz/">compatibility quiz</a>.</p>''',
 [('Is Italy good for solo travelers?', 'Yes. Trains link the main cities, the centers are walkable, and there are walking tours and food classes to meet people. A buddy mostly helps with room prices, cars, boats and dinner.'),
  ('How many days do you need in Italy with a friend?', 'Nine or ten days suits Rome, Florence and Venice at a pace two people can enjoy. With a week, choose two cities.')],
 ('Someone else is looking at the same train times.', 'Find an Italy buddy free'))),

 dict(day='2027-01-10', group='Company for one kind of trip',
  next=['festival-buddy', 'find-a-travel-buddy', 'solo-travel-groups-for-women', 'travel-with-strangers'],
  mention={
   'festival-buddy': 'Prefer football to bands? Here’s <a href="../womens-world-cup-2027-travel-buddy/">finding company for the 2027 Women’s World Cup</a>.',
   'girls-trip-ideas': 'Or build it around the football: <a href="../womens-world-cup-2027-travel-buddy/">the Women’s World Cup in Brazil, summer 2027</a>.',
   'solo-travel-groups-for-women': 'Going to Brazil in summer 2027? See <a href="../womens-world-cup-2027-travel-buddy/">how to find a buddy for the Women’s World Cup</a>.'},
  guide=('womens-world-cup-2027-travel-buddy', 'Women’s World Cup 2027 in Brazil: Find a Travel Buddy', 'Find a buddy for the 2027 Women’s World Cup',
 'Dates, host cities, how far apart they are, and a post to copy.',
 'Going to the 2027 Women’s World Cup in Brazil? Find a travel buddy, see the eight host cities and dates, plan flights between them, and check the visa.',
 'festival', '''
<p class="lead">Eight cities, one enormous country, and a month of football from June 24 to July 25, 2027. Your friends will watch it on TV. You’d like to be there. So would plenty of other people without anyone to go with.</p>
<h2>Write your post</h2>
<p>Add your team and your cities. That’s what makes the right person answer.</p>''' + post('Brazil for the Women’s World Cup', 'late June', '10 days', 'two or three group games, one or two cities, a couple of beach days', 'a new city every night') + '''
<h2>Choose cities, not just games</h2>
<p><a href="https://www.fifa.com/en/tournaments/womens/womensworldcup/brazil-2027/articles/everything-you-need-to-know" rel="noopener">FIFA lists</a> eight host cities. They’re a long way apart, so think of them in groups:</p>
<ul><li><strong>Southeast:</strong> Rio de Janeiro, São Paulo and Belo Horizonte. The easiest three to combine.</li><li><strong>Northeast:</strong> Salvador, Recife and Fortaleza. Warm and by the sea, but June and July are rainy months in Salvador and Recife.</li><li><strong>South:</strong> Porto Alegre. It’s winter there, so take a proper jacket.</li><li><strong>In the middle:</strong> Brasília, the capital, usually reached by plane.</li></ul>
<p>Pick one group and stay in it. Following a team can mean a flight between every game, so agree on what you’ll do if yours is sent across the country.</p>
<h2>Sort these out early</h2>
<ul><li><strong>Tickets.</strong> General tickets and supporter tickets are on sale now, and <a href="https://www.fifa.com/en/tournaments/womens/womensworldcup/brazil-2027/articles/womens-world-cup-2027-sales-phases" rel="noopener">this sale closes on March 23</a>, at 10:00 in Rio. A last-minute sale comes after it, with no dates yet. Buy only from FIFA, and each keep your own.</li><li><strong>A visa.</strong> Visitors from the US, Canada and Australia need an electronic one. Start from the <a href="https://www.gov.br/mre/pt-br/consulado-miami/information-about-visas-in-english/electronic-visitor-visa-e-visa" rel="noopener">Brazilian consulate’s page</a>, because copycat sites charge more.</li><li><strong>Beds near a metro or a safe ride home.</strong> Night games finish late.</li><li><strong>Flights inside Brazil,</strong> once you know your cities.</li></ul>
<h2>Where to find people</h2>
<ul><li><strong>Your team’s supporters’ group.</strong> They often travel together and know who has a spare bed.</li><li><strong>Your local women’s team.</strong> Ask at the next home game.</li><li><strong>A travel buddy app.</strong> Put the team, the cities and the dates in the first line.</li></ul>
<h2>Agree before you book</h2>
<ol><li>How many games, and how much for a ticket?</li><li>If your team goes out, do we stay or go?</li><li>Do we share a room, with separate beds?</li><li>How do we get back after a night game?</li></ol>
<p>Have a video call first and meet somewhere public. Read your government’s advice for Brazil, and leave the note from our <a href="../travel-buddy-safety/">safety checklist</a> with someone at home.</p>''',
 [('When and where is the 2027 Women’s World Cup?', 'It runs from June 24 to July 25, 2027, in eight Brazilian cities: Rio de Janeiro, São Paulo, Belo Horizonte, Brasília, Salvador, Recife, Fortaleza and Porto Alegre.'),
  ('Do Americans need a visa for the Women’s World Cup in Brazil?', 'Yes, as of January 1, 2027. US, Canadian and Australian visitors need an electronic visa, and it costs US$80.90. Check the consulate’s page before you book.'),
  ('Can I go to the Women’s World Cup alone?', 'Yes, and supporters’ groups make it easy to meet people. A travel buddy helps most with the cost of rooms and with getting home after night games.')],
 ('Same team, same city, one spare bed.', 'Find a World Cup buddy free'))),

 dict(day='2027-01-16', group='Free tools for planning together',
  next=['travel-buddy-for-europe', 'find-a-backpacking-buddy', 'travel-buddy-for-greece', 'travel-buddy-for-portugal'],
  mention={
   'travel-buddy-for-europe': 'Staying a while, or going back soon? The <a href="../schengen-90-day-calculator/">90-day calculator</a> shows how long you can stay.',
   'find-a-backpacking-buddy': 'A long loop around Europe? Check your <a href="../schengen-90-day-calculator/">90 days in 180</a> first.',
   'travel-buddy-for-greece': 'Been elsewhere in Europe this year? See <a href="../schengen-90-day-calculator/">how many of your 90 days are left</a>.',
   'travel-buddy-for-portugal': 'Here for a few months? The <a href="../schengen-90-day-calculator/">90-day calculator</a> gives you your last day.'},
  guide=('schengen-90-day-calculator', 'Schengen 90/180 Day Calculator: How Long Can You Stay in Europe?', 'Schengen 90/180 day calculator',
 'Put in your past trips and the day you’d like to arrive. See your last day.',
 'A free Schengen calculator for the 90/180-day rule. Add your past trips and your next arrival, and see how long you can stay, your last day and when you can go back.',
 'canal', '''
<p class="lead">Most visitors from outside the EU can spend 90 days in any 180 in the Schengen area. It’s one total for 29 countries, and it moves every day, which is why nobody can do it in their head. Put in your trips and this does it for you.</p>''' + SCHENGEN + '''
<p>Your dates stay on this device. We don’t see them. This is a guide and not legal advice, so before you book, check your answer with the <a href="https://home-affairs.ec.europa.eu/policies/schengen/schengen-visas/short-stay-calculator_en" rel="noopener">EU’s own calculator</a>.</p>
<h2>How the 90/180-day rule works</h2>
<ol><li>Pick any day you’re there.</li><li>Count back 180 days, with that day as the first.</li><li>Add up the days you were in the Schengen area. The total can’t be more than 90.</li><li>It has to be true for every single day of your stay, not only the first.</li></ol>
<p>The day you arrive and the day you leave both count, even if you land at 11:50 at night.</p>
<h2>Three examples</h2>
<ul><li><strong>You’ve never been, and arrive on June 1, 2027.</strong> You can stay until August 29. That’s 90 days.</li><li><strong>You spent all 90 days there, and left on August 29.</strong> You can go back on November 28, for another 90 if you like.</li><li><strong>You were there for 30 days in April, and want to come back on July 1.</strong> You can stay 60 days, until August 29.</li></ul>
<h2>Which countries count?</h2>
<p>There are <a href="https://home-affairs.ec.europa.eu/policies/schengen/schengen-area_en" rel="noopener">29 in the Schengen area</a>: ''' + ', '.join(COUNTRIES[:-1]) + ' and ' + COUNTRIES[-1] + '''.</p>
<p><strong>These don’t count toward it:</strong> the United Kingdom, Ireland, Albania, Bosnia and Herzegovina, Montenegro, North Macedonia, Serbia and Turkey. Each has its own limit, so look it up before you plan a long stop there. Cyprus is in the EU but wasn’t in the Schengen area when we checked on January 1, 2027. The European Commission <a href="https://home-affairs.ec.europa.eu/document/communication-full-application-schengen-acquis-cyprus_en" rel="noopener">has asked for it to join</a>, so look again before you go.</p>
<h2>What people get wrong</h2>
<ul><li><strong>“I’ll leave for a weekend and it starts again.”</strong> It doesn’t. Old days only drop off 180 days later.</li><li><strong>“It’s 90 days for each country.”</strong> It’s one total for all of them.</li><li><strong>“It’s three months.”</strong> July 1 to September 30 is 92 days. That’s two too many.</li><li><strong>“Nobody checks.”</strong> The EU’s Entry/Exit System now keeps a digital record of when you come and go.</li></ul>
<h2>When this isn’t for you</h2>
<ul><li><strong>You have an EU passport.</strong> The rule is for visitors from outside.</li><li><strong>Your visa says fewer days.</strong> Go by the number printed on it.</li><li><strong>You have a residence permit or a long-stay visa.</strong> The EU says days spent on one don’t count, so leave them out.</li></ul>
<h2>Traveling with other people?</h2>
<p>Work it out for each person. Your friend who spent March in Spain has fewer days left than you, and it’s better to find out now than at the airport. If somebody has to leave early, plan the last stretch in a country that doesn’t count, or <a href="../find-a-travel-buddy/">find someone else for the rest</a>.</p>''',
 [('How many days can I stay in Europe without a visa?', 'If your passport lets you visit without one, up to 90 days in any 180 across the whole Schengen area. That’s 29 countries with one total. The UK, Ireland and some others have their own limits.'),
  ('Do arrival and departure days count toward the 90 days?', 'Yes, both do. A trip from Friday to Sunday uses three days.'),
  ('When does my 90 days reset?', 'There’s no reset date. Each day you spent there stops counting once it’s more than 180 days back. If you used all 90 in one go, you can return 91 days after you left.')],
 ('Three months in Europe, and nobody to split a room with?', 'Find a travel buddy free'))),

 dict(day='2027-02-06', group='Free tools for planning together',
  next=['room-split-calculator', 'split-costs-couples-and-singles', 'split-trip-costs', 'group-trip-meal-planner'],
  mention={
   'room-split-calculator': 'If people come and go, use the calculator that <a href="../split-rental-by-nights/">splits a rental by nights stayed</a>.',
   'split-trip-costs': 'Somebody only there for two nights? <a href="../split-rental-by-nights/">Split the house by nights</a> first.',
   'ski-trip-with-friends': 'If someone’s joining late, <a href="../split-rental-by-nights/">split the rental by nights stayed</a>.'},
  guide=('split-rental-by-nights', 'Split an Airbnb by Nights Stayed: Free Calculator', 'Split a rental by nights stayed',
 'Someone’s arriving late? Tick who’s there each night and see who pays what.',
 'Split an Airbnb or vacation rental when people stay different nights. Tick who’s there each night, share the cleaning fee, and copy the result to the chat.',
 'camp', '''
<p class="lead">Chloe can’t come till Friday. Dev has to leave on Sunday. Nobody wants to do the sum, so someone overpays and says it’s fine. Tick the nights instead.</p>''' + NIGHTS + '''
<h2>Two ways to count a night</h2>
<ul><li><strong>Between whoever’s there.</strong> Each night costs the same, and the people in the house that night share it. If two of you have the place to yourselves on Thursday, you pay more for Thursday.</li><li><strong>By nights stayed.</strong> Add up everyone’s nights and charge the same for each one. It’s simpler, and kinder to whoever has to be there on the quiet nights.</li></ul>
<p>Choose the first if people picked their own dates. Choose the second if somebody arrived early to do the group a favor, such as collecting the keys.</p>
<h2>Why the cleaning fee is separate</h2>
<p>It costs the same whether you stay one night or five, so everyone who sleeps there pays an equal part. If someone only comes for one night, you could leave them out of it. Say so before they ask.</p>
<h2>Was the bigger house for them?</h2>
<p>If you booked a fourth bedroom because Dev said he was coming, then the fourth bedroom is there all week, whether Dev is or not. It’s fair to ask for more than two nights’ worth. Agree on it when you book, not at checkout.</p>
<h2>And if the rooms aren’t equal</h2>
<p>Use the <a href="../room-split-calculator/">room split calculator</a> to price a sofa bed below the big room with the balcony. For food and taxis, the <a href="../split-trip-costs/">trip cost splitter</a> can leave out whoever wasn’t there.</p>''',
 [('How do you split an Airbnb if someone stays fewer nights?', 'Divide the rent by the number of nights, then split each night between the people who were there. Share the cleaning fee equally between everyone who stayed.'),
  ('Should someone who stays one night pay the cleaning fee?', 'Usually yes, an equal part, because the place needs the same cleaning. Many groups let a one-night guest off. Decide before the trip.')],
 ('Someone left early? There’s a bed going spare.', 'Post your trip free'))),

 dict(day='2027-01-29', group='Free tools for planning together',
  next=['can-you-drink-on-the-beach', 'beach-canopy-rules', 'group-trip-packing-list', 'vacation-with-another-family'],
  mention={
   'can-you-drink-on-the-beach': 'Want a fire as well? See <a href="../beach-bonfire-rules/">which beaches allow a bonfire</a>.',
   'beach-canopy-rules': 'Staying for the evening? Check <a href="../beach-bonfire-rules/">whether you can light a fire</a>.',
   'vacation-with-another-family': 'Marshmallows on the beach? <a href="../beach-bonfire-rules/">Look up the bonfire rules</a> first.',
   'girls-trip-ideas': 'For one good evening, here’s <a href="../beach-bonfire-rules/">where you can have a beach bonfire</a>.'},
  guide=('beach-bonfire-rules', f'Can You Have a Bonfire on the Beach? Rules for {FIRE_COUNT} US Beaches', 'Can you have a bonfire on the beach?',
 f'{FIRE_COUNT} beaches: where you can just light one, where you need a permit, and where it’s banned.',
 f'Beach bonfire rules for {FIRE_COUNT} places in the US: where you can light a fire without a permit, what permits cost, and where it’s banned. With sources.',
 'camp', f'''
<p class="lead">It’s the evening everybody remembers, and it takes some planning. Some beaches let you light a small fire and that’s it. Others want a permit, their own fire ring, or $150. At {FIRE_NO} of the {FIRE_COUNT} we checked, the answer’s no.</p>''' + FIRE_TOOL + f'''
<h2>Bonfire rules, beach by beach</h2>
<p>We used each place’s own website or its official visitor site, on January 1, 2027. Prices and dates move, and dry weather can ban every fire in the county overnight. Look at the link again on the day.</p>''' + FIRE_TABLE + '''
<h2>How to get one organized with a group</h2>
<ol><li><strong>Pick the night early, and keep a spare.</strong> Wind can cancel a beach fire as easily as rain can. Put both nights in the group chat.</li><li><strong>One person gets the permit.</strong> They usually have to be there all evening, so don’t pick the one who goes to bed at nine.</li><li><strong>Buy the wood near the beach.</strong> Dry, plain firewood. Pallets are banned nearly everywhere because of the nails, and carrying wood between states can spread pests.</li><li><strong>Bring two big buckets.</strong> One for water, one for the ashes. It’s the thing everyone forgets.</li><li><strong>Get there before sunset.</strong> The rings go first, and it’s easier to dig when you can see.</li></ol>
<h2>Put it out with water, not sand</h2>
<p>Sand looks tidy and keeps the coals hot for hours. Somebody’s kid walks over it barefoot the next morning. Pour water, stir, pour again, and feel it with the back of your hand. Then take everything with you, including the burned bits.</p>
<h2>On the turtle coast</h2>
<p>From North Carolina round to Texas, sea turtles nest in the warm months, and light confuses them. That’s why many southern beaches ban fires in summer, or set an early finish. If you see a marked nest, move well away.</p>
<h2>If fires are banned where you’re staying</h2>
<ul><li><strong>Look for a rental with a fire pit.</strong> Search for it before you book, and read the house rules for quiet hours.</li><li><strong>Ask about propane.</strong> Some places ban wood and allow a small gas fire pit. Others count it as the same thing.</li><li><strong>Hire it.</strong> In South Walton and Panama City Beach, companies bring the fire, the chairs and the permit. Split between eight people it can be reasonable, so <a href="../split-trip-costs/">work out each share</a> first.</li></ul>''',
 [('Do you need a permit for a bonfire on the beach?', 'Often. Cape Cod National Seashore and Cape Hatteras give them out free, Truro charges $10, Fenwick Island $100 and South Walton $150 for wood. Oregon’s and Washington’s ocean beaches, Port Aransas and Corpus Christi let you light a small one without a permit.'),
  ('Can you have a bonfire on the beach in the Outer Banks?', 'In Nags Head, with a permit you ask for that evening, and on the Cape Hatteras National Seashore, with a free permit. Duck and the Corolla beaches don’t allow fires.'),
  ('Can you have a bonfire on the beach in Florida?', 'In some places. Volusia County, which includes Daytona Beach, has fire rings you can book from November 1 to April 23, and none in turtle season. South Walton and Panama City Beach need a permit. Destin, Clearwater Beach and Pensacola Beach don’t allow bonfires.'),
  ('Which California beaches allow bonfires?', 'Of the ones we checked, Huntington Beach, Dockweiler Beach, Coronado, San Diego’s city beaches and San Francisco’s Ocean Beach have fire rings. You can’t build a fire outside the rings.')],
 ('Got a fire and nobody to sit round it with?', 'Find a travel buddy free'))),

 dict(day='2027-02-05', group='For the car and the group chat',
  next=['travel-bucket-list', 'group-trip-ideas', 'trip-countdown', 'no-one-to-travel-with'],
  mention={
   'travel-bucket-list': 'Can’t choose? Let the <a href="../random-trip-picker/">random trip picker</a> do it.',
   'group-trip-ideas': 'Nobody can decide? Give everyone one veto and use the <a href="../random-trip-picker/">random trip picker</a>.',
   'would-you-rather-travel-questions': 'Next, let chance choose the trip with the <a href="../random-trip-picker/">random trip picker</a>.',
   'no-one-to-travel-with': 'Not sure where to go? Try the <a href="../random-trip-picker/">random trip picker</a>.'},
  guide=('random-trip-picker', 'Random Trip Generator: Where Should We Go Next?', 'Random trip picker',
 'Choose how long and what mood. Get one place, and send it to a friend.',
 'A free random trip generator. Choose a weekend or longer, a mood and a budget, get one real idea at a time, and send it to the friend who can’t decide.',
 'plane', '''
<p class="lead">You’ve had the same nine tabs open since Tuesday. Close them. Say how long you’ve got and what you’re in the mood for, and we’ll pick.</p>''' + PICKER + '''
<h2>The one-veto rule</h2>
<p>Everyone in the group gets one veto. Press the button, and if nobody uses theirs, that’s where you’re going. It works because a real place gets a real reaction. “Where do you want to go?” gets “I don’t mind”.</p>
<h2>What to do with an answer you like</h2>
<ol><li><strong>Check the season.</strong> The picker doesn’t know what month it is. Search the place with your month before you fall in love.</li><li><strong>Look at the price of getting there.</strong> “As little as possible” is about costs once you arrive. The flight is up to where you live.</li><li><strong>Read your government’s travel advice</strong> if it’s another country.</li><li><strong>Give it dates.</strong> Send three weekends round with the <a href="../find-a-date-that-works-for-everyone/">date finder</a>.</li></ol>
<h2>If you hated every answer</h2>
<p>Good, you’ve learned something. What did you hope it would say? That’s your trip. Put it on your <a href="../travel-bucket-list/">bucket list</a>, or just book it.</p>
<h2>If you’ve nobody to send it to</h2>
<p>Plenty of people have the place and not the person. Here’s <a href="../no-one-to-travel-with/">what to do when you’ve no one to travel with</a>.</p>''',
 [('How does the random trip picker work?', 'It has a list of places we chose, each marked by length, mood and rough cost. It picks one at random from those that fit your answers, and doesn’t repeat until you’ve seen them all.'),
  ('How do you decide where to go with friends?', 'Give everyone one veto, then pick at random from places that fit your time and budget. The first place nobody vetoes wins.')],
 ('You’ve got the place. Now find the person.', 'Find a travel buddy free'))),

 dict(day='2027-02-15', group='Free tools for planning together',
  next=['find-a-hiking-buddy', 'travel-buddy-for-peru', 'find-a-backpacking-buddy', 'trip-planning-checklist'],
  mention={
   'find-a-hiking-buddy': 'Not sure how long it’ll take the two of you? Use the <a href="../hiking-time-calculator/">hiking time calculator</a>.',
   'find-a-backpacking-buddy': 'Planning a day on foot? The <a href="../hiking-time-calculator/">hiking time calculator</a> gives you a turn-around time.',
   'travel-buddy-for-new-zealand': 'For day walks, work out a turn-around time with the <a href="../hiking-time-calculator/">hiking time calculator</a>.'},
  guide=('hiking-time-calculator', 'Hiking Time Calculator With a Turn-Around Time', 'Hiking time calculator',
 'How long it takes at the slower one’s pace, and when to turn around.',
 'Free hiking time calculator for two or more. Enter distance and climb, use the slower walker’s pace, and get a finish time, latest start and turn-around time.',
 'mountains', '''
<p class="lead">One of you says four hours. The other says “same as last time”, which was seven. Put the route in, and use the slower person’s pace, because that’s the speed you’ll be going.</p>''' + HIKE + '''
<h2>How it works it out</h2>
<p>It starts from <a href="https://en.wikipedia.org/wiki/Naismith%27s_rule" rel="noopener">Naismith’s rule</a>, which Scottish hill walkers have used since 1892: an hour for every 3 miles (5 km), plus an hour for every 2,000 feet (600 m) you climb. That rule is for fit people who don’t stop. So “steady” here is slower, and breaks are added on top.</p>
<p>It’s still a guess. Snow, mud, scrambling, heat, height and a heavy pack all make it longer. If the trail sign or a ranger says something else, believe them.</p>
<h2>Why you need a turn-around time</h2>
<p>The top always looks twenty minutes away. If you’ve picked the time at breakfast, nobody has to be the one who ruins it. The <a href="https://www.nps.gov/articles/hiking-safety.htm" rel="noopener">US National Park Service</a> says the same: set a time, and stick to it. It also says to let the slowest hiker set the pace and walk near the front.</p>
<p>In a canyon it works backward. The easy half comes first, and the climb is on the way home. This calculator puts the climb in the first half, so for a canyon choose “a loop or one way”, and turn around when a third of your time has gone.</p>
<h2>If your paces don’t match</h2>
<ul><li>Pick a route the slower one will enjoy, not survive.</li><li>Give the faster one the heavier bag. It’s only fair.</li><li>Meet at junctions, never after them.</li><li>Stay together when the weather turns or the light goes.</li></ul>
<h2>Before you set off</h2>
<p>Send the plan to someone who isn’t coming, with the trail’s name and the time to start worrying. Each carry a light, water and a warm layer. Walking with someone new? Read <a href="../find-a-hiking-buddy/">how to find a hiking buddy</a> first.</p>''',
 [('How do you calculate hiking time?', 'Allow an hour for every 3 miles (5 km) and another hour for every 2,000 feet (600 m) of climbing. Then add breaks, and more time for rough ground or a slower walker.'),
  ('How long does it take to hike 5 miles?', 'On fairly flat ground, about two to two and a half hours for most people, with short breaks. Each 1,000 feet of climbing adds around half an hour.'),
  ('What is a turn-around time in hiking?', 'The time you’ll head back even if you haven’t reached the top. Take the time it gets dark, leave an hour spare, and subtract how long the way back takes.')],
 ('Got the route, but nobody to walk it with?', 'Find a hiking buddy free'))),

 dict(day='2027-02-07', group='Trips for your kind of group',
  next=['travel-buddy-for-europe', 'find-a-date-that-works-for-everyone', 'hostel-etiquette', 'solo-spring-break'],
  mention={
   'travel-buddy-for-europe': 'Studying there this semester? See <a href="../study-abroad-weekend-trips/">weekend trips while you study abroad</a>.',
   'solo-spring-break': 'Already abroad for the semester? Work out <a href="../study-abroad-weekend-trips/">how many weekend trips you can afford</a>.',
   'hostel-etiquette': 'Away for the semester? Here’s how to plan <a href="../study-abroad-weekend-trips/">weekend trips while you study abroad</a>.'},
  guide=('study-abroad-weekend-trips', 'Study Abroad Weekend Trips: Plan, Budget and Find Company', 'Weekend trips while you study abroad',
 'How many you can afford, who to go with, and the classes you’ll still make.',
 'Plan weekend trips while you study abroad: work out how many you can afford this semester, find people to go with, and check visas, passports and class dates.',
 'canal', '''
<p class="lead">In week one everybody’s going everywhere. By week six half the group is broke and the other half is asleep. Work out your number now, and spend it on the trips you’ll remember.</p>''' + TERM + '''
<p>The amounts are examples in any currency. Put in your own.</p>
<h2>Choose the weekends first</h2>
<ol><li><strong>Get the exam and deadline dates</strong> and cross those weekends out.</li><li><strong>Keep the first two weekends at home.</strong> That’s when people make friends.</li><li><strong>Save the far places for long weekends,</strong> and the near ones for normal ones.</li><li><strong>Book the last bus back with a spare one after it,</strong> especially if there’s class on Monday.</li></ol>
<h2>Find two or three people, not twelve</h2>
<p>A trip with twelve people is a trip to one restaurant that can seat twelve. Three or four can share a room, agree on dinner and still get on a train together.</p>
<ul><li><strong>Ask the quiet ones in your program.</strong> They want to go too, and nobody’s asked them.</li><li><strong>Ask local students.</strong> They know the town where their own family goes on holiday.</li><li><strong>Offer one date and one place.</strong> “Ghent on the 14th, back Sunday, about 150 each. In?” gets an answer. If you need choices, use the <a href="../find-a-date-that-works-for-everyone/">date finder</a>.</li><li><strong>Nobody free?</strong> Go for one night by yourself. <a href="../first-solo-trip/">Here’s how to start</a>.</li></ul>
<h2>Check before you cross a border</h2>
<ul><li><strong>Your visa or residence permit.</strong> Ask your program office whether you can leave and come back in, and whether it covers other countries. If your permit hasn’t arrived yet, ask before you book anything.</li><li><strong>Your passport.</strong> Take the real one, even inside Europe. You’ll need it at hotels and airports.</li><li><strong>Your insurance.</strong> Ask if it works outside the country you’re studying in, and if it covers things like skiing.</li><li><strong>Your program’s rules.</strong> Some want you to tell them when you’re away overnight.</li></ul>
<p>Our <a href="../travel-buddy-for-europe/">Europe guide</a> has easy train routes and the 90-day rule.</p>
<h2>Make it cost less</h2>
<ul><li>Travel on Saturday morning, not Friday night, when everyone else is going.</li><li>Look up what your student card gets you. In a lot of cities, museums are cheaper or free for students.</li><li>Compare the whole price. A cheap flight with a bag fee and a bus from a far airport may lose to the train.</li><li>One person pays and everybody settles on Sunday night, with the <a href="../split-trip-costs/">cost splitter</a>. Not in June.</li></ul>
<h2>Stay a person people want to travel with</h2>
<p>Agree on money and bedtime before you go, and don’t leave anyone to walk home alone. If you’re meeting someone from outside your program, read the <a href="../travel-buddy-safety/">safety checklist</a>, and tell a friend where you’ll be.</p>''',
 [('How many trips should I take while studying abroad?', 'Enough to use the money you set aside, and no more than about every other weekend. That leaves time for classes and for getting to know the place you came to live in.'),
  ('Can I travel to other countries on a student visa?', 'Often, but it depends on your visa and passport. Ask your program office before you book, above all if you’re still waiting for a residence permit.'),
  ('How do I find people to travel with while studying abroad?', 'Suggest one place and one date to two or three people from your program. Local students, clubs and a travel buddy app for people 18 and over are the next places to ask.')],
 ('One place, one weekend, two spare beds.', 'Post your weekend free'))),

 dict(day='2027-01-15', group='Where to go',
  next=['travel-buddy-for-europe', 'travel-buddy-for-portugal', 'travel-buddy-for-morocco', 'find-a-camino-buddy'],
  mention={
   'travel-buddy-for-portugal': 'Carrying on over the border? See <a href="../travel-buddy-for-spain/">finding a buddy for Spain</a>.',
   'travel-buddy-for-morocco': 'Taking the ferry from Spain? Here’s <a href="../travel-buddy-for-spain/">a travel buddy for Spain</a> first.',
   'travel-buddy-for-europe': 'Just Spain? We have <a href="../travel-buddy-for-spain/">a guide for that</a>.'},
  guide=('travel-buddy-for-spain', 'Find a Travel Buddy for Spain: A Route, Trains and Late Nights', 'Find a travel buddy for Spain',
 'Dinner at ten? Agree on that first. Then a train route and a post to copy.',
 'How to find a travel buddy for Spain: a ten-day route by train, the Alhambra ticket catch, late dinners, group fares, staying safe, and a post to copy.',
 'train', '''
<p class="lead">In Spain the kitchen opens when other countries are brushing their teeth. If one of you is starving at six and the other wakes up at ten at night, you’ll want to know before you book.</p>
<h2>Write your post</h2>''' + post('Spain', 'May', 'ten days', 'Madrid, Seville and Granada by train, long lunches, one flamenco show', 'a car or a different city every night') + '''
<h2>Ten days by train</h2>
<ol><li><strong>Madrid, three nights.</strong> Lots of flights, so it’s easy to meet here. Museums by day, small plates by night.</li><li><strong>Seville, three nights.</strong> Orange trees, tiles and flamenco. Fiercely hot in July and August.</li><li><strong>Granada, two nights,</strong> for the Alhambra.</li><li><strong>Barcelona, or a beach near Málaga, two nights.</strong> Vote on it.</li></ol>
<p>Fast trains link the big cities, and booking early usually costs less. If you end up as four or more, look at group fares. In December 2026 the <a href="https://www.renfe.com/es/en" rel="noopener">national railway</a> was offering 8% off for groups of 4 to 9.</p>
<h2>The Alhambra catch</h2>
<p>Tickets carry the visitor’s name and a time for the palaces, and people are asked for ID at the door. So you can’t buy two and find someone later. Agree on the day, then book both at once on the <a href="https://tickets.alhambra-patronato.es/en/" rel="noopener">official ticket site</a>, as early as you can.</p>
<h2>What to agree on</h2>
<ul><li><strong>When you eat.</strong> Lunch around two is the big meal, and often the best value. Dinner starts at nine or later. A snack at seven saves friendships.</li><li><strong>How late is late.</strong> Going home separately is fine if you’ve planned it.</li><li><strong>One big museum a day,</strong> or none.</li><li><strong>Your own rooms</strong> for the first nights if you’ve only met online.</li></ul>
<h2>Staying safe together</h2>
<p>The British government’s <a href="https://www.gov.uk/foreign-travel-advice/spain/safety-and-security" rel="noopener">Spain advice</a> says to watch your drinks, not to split up from your friends on a night out, and to be careful of thieves who pretend to be police. It also says drinking in the street is illegal in some areas. Before you go, read our <a href="../travel-buddy-safety/">safety checklist</a>.</p>
<h2>When to go</h2>
<p>April to June, and September to October, are kinder for walking around cities. In August, many people who live in the big cities leave for the coast, and some small restaurants close. On August 2, 2027, part of the south goes dark in the middle of the morning for <a href="../find-an-eclipse-buddy/">a total eclipse</a>, and rooms there will be scarce.</p>''',
 [('Is Spain good for solo travelers?', 'Yes. Trains are easy, bars are comfortable places to eat alone, and hostels are sociable. Late dinners take some getting used to.'),
  ('How many days do you need in Spain?', 'Ten days fits Madrid, Seville and Granada, with a couple of nights in Barcelona or by the sea. With a week, choose either the south or Barcelona and its coast.'),
  ('How do I find someone to travel to Spain with?', 'Post your dates, your cities and what time you like to eat. Then have a video call, agree on a budget, and book the named tickets together.')],
 ('Late dinner in Seville is better with company.', 'Find a buddy for Spain'))),

 dict(day='2027-01-19', group='Company for one kind of trip',
  next=['womens-world-cup-2027-travel-buddy', 'travel-buddy-for-new-zealand', 'festival-buddy', 'find-a-travel-buddy'],
  mention={
   'travel-buddy-for-new-zealand': 'Coming for the rugby in October 2027? See <a href="../rugby-world-cup-2027-travel-buddy/">finding a Rugby World Cup buddy</a>.',
   'guys-trip-ideas': 'Or go big: <a href="../rugby-world-cup-2027-travel-buddy/">the Rugby World Cup in Australia, October 2027</a>.',
   'festival-buddy': 'Rather watch rugby? Here’s <a href="../rugby-world-cup-2027-travel-buddy/">finding company for the 2027 Rugby World Cup</a>.'},
  guide=('rugby-world-cup-2027-travel-buddy', 'Rugby World Cup 2027 in Australia: Find a Travel Buddy', 'Find a buddy for the 2027 Rugby World Cup',
 'Dates, seven host cities, how far apart they are, and a post to copy.',
 'Going to the 2027 Rugby World Cup in Australia? Find a travel buddy or a group, see the dates and host cities, plan the distances, and copy a post.',
 'beach', '''
<p class="lead">It’s six weeks long, on the other side of the world for most of us, and your mates have all said “definitely” in a way that means no. Here’s how to go anyway, with someone who’ll actually buy the ticket.</p>
<h2>Write your post</h2>
<p>Put your team first. It saves everybody time.</p>''' + post('Australia for the Rugby World Cup', 'October', 'two weeks', 'two pool games, Sydney, a few days at the beach', 'flying across the country for every game') + '''
<h2>The basics</h2>
<ul><li><strong>Dates:</strong> October 1 to November 13, 2027.</li><li><strong>Teams:</strong> 24, for the first time.</li><li><strong>Host cities:</strong> <a href="https://www.rugbyworldcup.com/2027/en/host-cities" rel="noopener">seven of them</a>. Adelaide, Brisbane, Melbourne, Newcastle, Perth, Sydney and Townsville.</li><li><strong>Tickets:</strong> on sale now at the <a href="https://www.rugbyworldcup.com/2027/en/tickets" rel="noopener">official site</a>, which said in December 2026 that every match was available as a package with a hotel or hospitality. Check there for ordinary tickets.</li></ul>
<h2>Look at the map before the fixtures</h2>
<ul><li><strong>Sydney and Newcastle</strong> are a train ride apart. Easiest pair to share.</li><li><strong>Melbourne and Adelaide</strong> are a flight, or a slow and lovely drive along the coast.</li><li><strong>Brisbane and Townsville</strong> are in the same state and still a flight apart. Townsville is hot by then, and close to the reef.</li><li><strong>Perth</strong> is nearly as far from Sydney as Los Angeles is from New York. Go for a week or not at all.</li></ul>
<p>Pick one side of the country. Two games you enjoyed are better than five airports.</p>
<h2>A cheaper way to do it</h2>
<ul><li>Go for the pool games. There are more of them, and everyone still has hope.</li><li>Share a small apartment with a kitchen, with a bedroom each.</li><li>Stay near a train line and not next to the stadium.</li><li>Split a campervan between games if you’ve both got a license and some patience.</li></ul>
<h2>Sort out early</h2>
<ul><li><strong>Permission to enter.</strong> Nearly every visitor needs a visa or an electronic authority. Many passports can use Australia’s own <a href="https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/electronic-travel-authority-601" rel="noopener">ETA app</a>, which charges AUD 20. Use the official one.</li><li><strong>Your own ticket.</strong> Each buy yours, so a fallout doesn’t cost you a game.</li><li><strong>Insurance</strong> that covers a trip this long and this far.</li></ul>
<h2>Where to find people</h2>
<ul><li><strong>Your own club.</strong> Somebody’s already planning it, usually a prop.</li><li><strong>Supporters’ groups</strong> for your national team.</li><li><strong>A travel buddy app.</strong> Say your team, cities and dates.</li></ul>
<p>Agree on the budget, the beers and what happens if your team goes home early. Then read the <a href="../travel-buddy-safety/">safety checklist</a> before you share a room.</p>''',
 [('When and where is the 2027 Rugby World Cup?', 'The men’s tournament runs from October 1 to November 13, 2027, in seven Australian cities: Adelaide, Brisbane, Melbourne, Newcastle, Perth, Sydney and Townsville.'),
  ('Can I go to the Rugby World Cup on my own?', 'Yes. Crowds are friendly, and supporters’ groups are easy to join. A travel buddy mostly helps with the cost of rooms, cars and long distances.'),
  ('How long should I stay for the Rugby World Cup?', 'Two weeks is enough for two or three games on one side of the country, with time to get over the flight and see something other than a stadium.')],
 ('Your mates said maybe. Someone else said yes.', 'Find a rugby buddy free'))),

 dict(day='2027-01-02', group='Trips for your kind of group',
  next=['vacation-with-another-family', 'solo-spring-break', 'find-a-date-that-works-for-everyone', 'group-trip-packing-list'],
  mention={
   'solo-spring-break': 'Is anyone coming with school-age children? Here are <a href="../school-spring-break-dates/">2027 spring break dates for schools</a>.',
   'girls-trip-ideas': 'Moms in the group? Check <a href="../school-spring-break-dates/">when each school has spring break</a> before you pick a week.',
   'find-a-date-that-works-for-everyone': 'Children in the group? Look up <a href="../school-spring-break-dates/">your schools’ spring break dates</a> first.',
   'group-trip-packing-list': 'Going in spring break? See <a href="../school-spring-break-dates/">which week each school district is off</a>.'},
  guide=('school-spring-break-dates', f'Spring Break 2027 School Dates: {school.N} Districts by State', 'Spring break 2027 dates for schools',
 'Pick two school districts and see if you’re off together. Every date links to the official calendar.',
 f'When is spring break 2027? Dates for {school.N} school districts by state, each from an official calendar. Pick two districts to see if your families are off together.',
 'beach', f'''
<p class="lead">There’s no national spring break. Each school district picks its own, so your week and your cousins’ week can be a month apart. Pick two districts below and find out.</p>
<h2 id="schools">Are your schools off at the same time?</h2>
{school.S.TOOL}
<h2>Which week is the busiest?</h2>
<p>The weeks of {school.say(school.TOP[0])} and {school.say(school.TOP[1])} are popular in the most states. Of the {school.US} US districts we checked, {school.WEEK[school.TOP[0]]} are off in the first and {school.WEEK[school.TOP[1]]} in the second. Book early if you’re traveling then. The week of April 5 looks busy too, but most of those districts are in Washington State.</p>
{school.weeks()}
<p>We count a district if it’s off for at least three days that week. Most colleges go earlier: see <a href="../solo-spring-break/">spring break dates for {school.COLLEGES} colleges</a>.</p>
<h2>School spring break dates by state</h2>
<p>These are the first and last weekdays off. Add the weekends on each side.</p>
{school.JUMP}
{school.LISTS}
<p>In Washington State but not on the list? The state’s education office has <a href="https://ospi.k12.wa.us/about-ospi/about-school-districts/2026-27-school-breaks" rel="noopener">every district’s breaks in one table</a>.</p>
<h2>Is spring break always at Easter?</h2>
<p>No. Easter is March 28 in 2027. Of our {school.US} US districts, {school.S.EASTER} are off in the week before it or the week after. The rest don’t move their break to match, though many still close for Good Friday, March 26.</p>
<h2>Before you book anything</h2>
<ul><li><strong>Open the district’s own calendar.</strong> Every name above links to one. We read them on January 1, 2027, and districts do change them.</li><li><strong>Ask about snow days.</strong> Some districts take days back from the break to make up for a bad winter.</li><li><strong>Check your own school.</strong> Charter, private and year-round schools often keep different dates.</li></ul>
<h2>Different weeks? You still have options</h2>
<ul><li><strong>Share the weekend in between.</strong> If one break ends as the other starts, meet halfway for two nights.</li><li><strong>Use a long weekend.</strong> Memorial Day is May 31, so most schools are off May 29 to 31.</li><li><strong>Wait for summer</strong> and <a href="../vacation-with-another-family/">plan the vacation with the other family</a> properly, costs and bedtimes included.</li></ul>
<p>Want to use the list? <a href="../data/spring-break-2027-school-districts.csv" download>Download it as a spreadsheet</a>. Use it anywhere, and please link back here.</p>''',
 [('When is spring break 2027 for schools?', f'There’s no single date. Of the {school.US} US school districts we checked, the weeks of {school.say(school.TOP[0])} and {school.say(school.TOP[1])} are popular in the most states. Breaks run from early March to late April.'),
  school.ask('FL', 'Florida'), school.ask('TX', 'Texas'), school.ask('CA', 'California'),
  ('When is spring break 2027 in Washington State?', 'Mostly April 5 to 9, in Tacoma, Kent, Bellingham, Vancouver and Yakima, for example. Seattle, Spokane, Lake Washington and Issaquah go a week later, April 12 to 16. The state’s education office lists every district.'),
  ('When is March break 2027 in Canada?', 'Ontario is off March 15 to 19, Nova Scotia March 8 to 12, and New Brunswick and Montreal’s CSSDM schools March 1 to 5. Vancouver is off March 15 to 29, and Manitoba March 26 to April 2.')],
 ('The kids have plans for spring break. Do you?', 'Find a travel buddy'))),

 dict(day='2027-01-03', group='Free tools for planning together',
  next=['road-trip-buddy', 'road-trip-gas-split-calculator', 'find-a-hiking-buddy', 'group-trip-budget-template'],
  mention={
   'road-trip-gas-split-calculator': 'Visiting US national parks from abroad? See if <a href="../share-a-us-national-park-pass/">sharing one pass</a> is cheaper.',
   'find-a-hiking-buddy': 'Coming to the US to hike? One <a href="../share-a-us-national-park-pass/">national park pass</a> can cover everyone in the car.',
   'group-trip-budget-template': 'US national parks on the list? Work out <a href="../share-a-us-national-park-pass/">whether to share a pass</a>.'},
  guide=('share-a-us-national-park-pass', 'Can You Share a US National Park Pass? 2027 Visitor Fees', 'Can you share a US national park pass?',
 'Visitors pay $100 each at 11 parks. One $250 pass can cover the whole car.',
 'Visiting US national parks from abroad in 2027? See when one $250 pass covers everyone in the car, which 11 parks charge $100 each, and what you’d each pay.',
 'mountains', '''
<p class="lead">Yes, if you’re in the same car. That matters now, because visitors from abroad pay an extra $100 each at eleven of the most famous parks. Four friends at the Grand Canyon could pay $435 at the gate, or $62.50 each for a pass that lasts a year. And if one of you lives in the US, it can be $80 for the whole car.</p>''' + PARKS + '''
<h2>The rules, in short</h2>
<p>These come from the <a href="https://www.nps.gov/planyourvisit/passes.htm" rel="noopener">National Park Service</a>, and its <a href="https://home.nps.gov/aboutus/nonresident-fees.htm" rel="noopener">questions and answers</a> on the visitor fee, checked on December 31, 2026. The prices <a href="https://www.doi.gov/pressreleases/department-interior-announces-2026-national-park-entrance-fee-policies-continue-2027" rel="noopener">stay the same in 2027</a>.</p>
<ul><li>People who don’t live in the US and are 16 or over pay <strong>$100 each</strong>, on top of the normal entrance fee, at 11 parks.</li><li>The <strong>Non-Resident Annual Pass costs $250</strong>. It covers the entrance fee and the $100 fee for the pass holder and the passengers in one private vehicle, up to 15 people.</li><li>Where a park charges per person and not per car, it covers the holder and three more people aged 16 or over.</li><li>A <strong>US resident’s pass, $80,</strong> does the same for everyone in their car, including visitors from abroad.</li><li>Children of 15 and under don’t pay.</li></ul>
<h2>The 11 parks</h2>
<p>Acadia, Bryce Canyon, Everglades, Glacier, Grand Canyon, Grand Teton, Rocky Mountain, Sequoia and Kings Canyon, Yellowstone, Yosemite, and Zion. At other parks you pay only the normal fee, if there is one.</p>
<h2>What catches people out</h2>
<ul><li><strong>Tours are different.</strong> The Park Service’s <a href="https://www.nps.gov/aboutus/commercial-tours-and-nonresident-fees.htm" rel="noopener">page on tours</a> says the $250 pass doesn’t cover the $100 on a commercial tour by road. Its <a href="https://www.nps.gov/planyourvisit/passes.htm" rel="noopener">main page on passes</a>, and a government announcement on December 24, say it does. Ask the tour company what you’ll pay before you book.</li><li><strong>It’s one car.</strong> Two cars need two passes.</li><li><strong>The holder has to be there.</strong> You can’t lend it to a friend for the day, so give it to the person who’s staying for the whole trip. They’ll need photo ID each time.</li><li><strong>Posting takes weeks.</strong> A pass ordered by mail can take three. Buy a digital one on <a href="https://www.recreation.gov/pass" rel="noopener">Recreation.gov</a>, which works right away, or a card at the park.</li><li><strong>It isn’t a reservation.</strong> Some parks also make you book a time to drive in during busy months. Check each park’s own page.</li><li><strong>Free days aren’t free for you.</strong> They’re only for US citizens and permanent residents.</li></ul>
<h2>If one of you lives in the US</h2>
<p>Use their pass. The Park Service says any valid America the Beautiful pass covers the entrance fee and the $100 fee for the holder and the passengers in one private vehicle. For someone who lives in the US, that’s the $80 one. They have to buy it themselves, show proof that they live there, and be in the car.</p>
<p>Only going to one park? Many parks sell their own annual pass, and it covers the car in the same way. At the <a href="https://www.nps.gov/grca/planyourvisit/fees.htm" rel="noopener">Grand Canyon</a>, Yellowstone and Zion it’s $70. Those are for US citizens and residents too, so visitors can’t buy one.</p>
<h2>How to split it with people you’ve just met</h2>
<p>Buy it together on the first day, and write down who paid with the <a href="../split-trip-costs/">cost splitter</a>. Whoever’s name is on it keeps it, so it’s fair if they put in a little more, especially if they’ll use it again this year.</p>
<p>And if there are only two of you, two more people make every park cheaper, and the car and the gas too. Here’s <a href="../road-trip-buddy/">how to find a road trip buddy</a>, with what to check before you share a drive.</p>''',
 [('Does one national park pass cover everyone in the car?', 'Yes, in one private vehicle. The $250 Non-Resident Annual Pass covers the entrance fee and the $100 visitor fee for the holder and the passengers, up to 15 people. Commercial tours are different.'),
  ('Can a US resident’s park pass cover foreign visitors?', 'Yes, in the same private vehicle. The National Park Service says a valid America the Beautiful pass covers the entrance fee and the $100 visitor fee for the holder and the passengers. The resident must be there with photo ID.'),
  ('Which US national parks charge foreign visitors $100?', 'Acadia, Bryce Canyon, Everglades, Glacier, Grand Canyon, Grand Teton, Rocky Mountain, Sequoia and Kings Canyon, Yellowstone, Yosemite, and Zion.'),
  ('Is the $250 pass worth it for two people?', 'For one of the 11 parks, usually not: two people pay about $235 at the gate. From the second big park on, the pass is much cheaper.')],
 ('Fill the car, and split the pass.', 'Find a road trip buddy free'))),

 dict(day='2027-01-18', group='Where to go',
  next=['share-a-us-national-park-pass', 'road-trip-buddy', 'road-trip-gas-split-calculator', 'find-a-travel-buddy'],
  mention={
   'road-trip-buddy': 'Flying in from abroad for it? Start with <a href="../travel-buddy-for-the-usa/">a travel buddy for the USA</a>.',
   'travel-buddy-for-new-zealand': 'Prefer deserts and diners? See <a href="../travel-buddy-for-the-usa/">finding a buddy for the USA</a>.',
   'travel-buddy-for-costa-rica': 'Flying through the States? Here’s <a href="../travel-buddy-for-the-usa/">a travel buddy for the USA</a>.'},
  guide=('travel-buddy-for-the-usa', 'Find a Travel Buddy for the USA: Routes, Parks and Costs', 'Find a travel buddy for the USA',
 'Two easy routes, what a shared car saves, and a post to copy.',
 'Visiting the USA and don’t want to go alone? Find a travel buddy, pick a road or train route, see what sharing a car and a park pass saves, and copy a post.',
 'road', '''
<p class="lead">America is built for a full car. Motel rooms are often the same price for one as for two, the gas is the same for one as for four, and diner portions were clearly designed for a group.</p>
<h2>Write your post</h2>''' + post('Nevada, Utah and Arizona', 'May', 'eight days', 'Las Vegas, Zion, Bryce Canyon and the Grand Canyon, short walks, motels and one great dinner', 'ten-hour driving days or a week in casinos') + '''
<h2>Two routes that are easy to share</h2>
<p><strong>The big parks loop, eight days, by car.</strong> Las Vegas, Zion, Bryce Canyon, Page, the Grand Canyon and back to Las Vegas. Fly in and out of the same place, and nobody pays to leave the car somewhere else. The Grand Canyon’s rim is about 7,000 feet up, so it’s cool in spring when Las Vegas is hot.</p>
<p><strong>The cities, eight days, by train.</strong> Boston, New York, Philadelphia and Washington are on one line. Nobody has to drive, and a car would only get in the way. Book trains early, because the price goes up.</p>
<p>Look at the distances before you add California. The country is about 2,800 miles wide, and it takes four or five long days to cross.</p>
<h2>What company saves you</h2>
<ul><li><strong>The parks.</strong> Visitors from abroad pay an extra $100 each at 11 big parks. One $250 pass can cover everybody in the car, and if one of you lives in the US, their $80 pass can. For the loop above, that’s three of the eleven. See <a href="../share-a-us-national-park-pass/">what you’d each pay</a>.</li><li><strong>The room.</strong> Two double beds are normal in motels. Check the bed type before you book, and say so if you’d like your own room.</li><li><strong>The gas.</strong> Put your route into the <a href="../road-trip-gas-split-calculator/">gas split calculator</a>.</li></ul>
<p>Not driving? Amtrak’s <a href="https://www.amtrak.com/sharefares" rel="noopener">Share Fares</a> take about 15% off the total for three people on one booking, 25% for four, and up to 60% for eight. Some routes and sleeper rooms aren’t included.</p>
<h2>Before you book</h2>
<ul><li><strong>ESTA or a visa.</strong> Which one depends on your passport. The British government’s <a href="https://www.gov.uk/foreign-travel-advice/usa/entry-requirements" rel="noopener">USA page</a> explains both, and says neither one guarantees you’ll be let in. Apply for ESTA only on <a href="https://esta.cbp.dhs.gov/" rel="noopener">the official site</a>, because lookalikes charge more.</li><li><strong>Insurance.</strong> Medical care is very expensive. Both of you need cover, not one of you.</li><li><strong>Drivers.</strong> Rental companies often charge more for drivers under 25, and for a second one. Get the full price first.</li><li><strong>Tips and tax.</strong> Neither is in the price on the menu. Agree how you’ll split them, or do it with the <a href="../split-trip-costs/">cost splitter</a>.</li></ul>
<h2>What to agree on</h2>
<ul><li>How many hours you’ll drive in a day. Four is pleasant. Eight isn’t.</li><li>Sunrise at the viewpoint, or breakfast.</li><li>One famous sight a day, and time to stop at the odd ones.</li><li>What happens if one of you wants to stay somewhere longer.</li></ul>
<p>Meet in the first city, spend a day there in your own rooms, and look at each other’s license before you share a car. The <a href="../travel-buddy-safety/">safety checklist</a> has the rest.</p>''',
 [('How do I find someone to travel the USA with?', 'Post your route, dates and whose car it is. Try hostels in the city you land in, clubs back home and travel buddy apps, then have a video call before you book anything together.'),
  ('Can you travel the USA without a car?', 'In the northeast, easily: trains link Boston, New York, Philadelphia and Washington. For the national parks in the west, a shared car or a small group tour is much simpler.'),
  ('How long do you need in the USA?', 'Eight to ten days is enough for one region, such as the southwest parks or the northeast cities. Leave a coast-to-coast trip for when you have a month.')],
 ('One car, three empty seats, eleven big parks.', 'Find a buddy for the USA'))),

 dict(day='2027-02-14', group='Where to go',
  next=['travel-buddy-for-japan', 'travel-buddy-for-vietnam', 'solo-travel-tips', 'make-friends-while-traveling'],
  mention={
   'travel-buddy-for-japan': 'Adding Seoul? It’s a short flight. See <a href="../travel-buddy-for-south-korea/">a travel buddy for South Korea</a>.',
   'travel-buddy-for-vietnam': 'Going on to Seoul? Here’s <a href="../travel-buddy-for-south-korea/">a travel buddy for South Korea</a>.',
   'travel-buddy-for-thailand': 'Want barbecue for two instead? See <a href="../travel-buddy-for-south-korea/">South Korea</a>.'},
  guide=('travel-buddy-for-south-korea', 'Find a Travel Buddy for South Korea: Seoul, Busan and Jeju', 'Find a travel buddy for South Korea',
 'Barbecue is made for two. A ten-day route, 2027 holidays and a post to copy.',
 'Find a travel buddy for South Korea: a ten-day route through Seoul, Gyeongju, Busan and Jeju, 2027 holiday dates to avoid, entry rules, and a post to copy.',
 'city', '''
<p class="lead">You can eat very well alone in Seoul. But the best thing on the menu, meat you grill at your own table, often has a minimum order of two. That’s reason enough to find somebody.</p>
<h2>Write your post</h2>''' + post('South Korea', 'October', 'ten days', 'Seoul, Busan, barbecue, one big hike, a night market', 'a K-pop filming location every single day, or none at all') + '''
<h2>Ten days that are easy to share</h2>
<ol><li><strong>Seoul, four nights.</strong> Palaces, markets, late nights, and mountains you can reach by subway. Start here, in your own rooms.</li><li><strong>Gyeongju, one night.</strong> Grassy royal tombs in the middle of town. Rent bikes.</li><li><strong>Busan, three nights.</strong> Beaches, seafood, and houses in every color up the hill.</li><li><strong>Jeju, two nights.</strong> A volcanic island with coast walks. This is the one place a shared car helps.</li></ol>
<p>Fast trains join Seoul, Gyeongju and Busan, and Jeju is a short flight. Someone could join for only half of it, so say which half.</p>
<h2>Dates to avoid in 2027</h2>
<ul><li><strong>Seollal, the Lunar New Year:</strong> February 6 to 9.</li><li><strong>Chuseok, the harvest holiday:</strong> September 14 to 16.</li></ul>
<p>The whole country goes home to see family, so trains sell out and smaller places close. The <a href="https://www.officeholidays.com/countries/south-korea/2027" rel="noopener">full list of holidays</a> is worth a look. April to early June, and late September to November, are the easiest months to be outside.</p>
<h2>Getting in</h2>
<p>South Korea has an online permit called K-ETA, but travelers from some countries, the US and UK among them, <a href="https://www.mofa.go.kr/ca-en/brd/m_5231/view.do?seq=761822" rel="noopener">don’t need it until December 31, 2027</a>. Check whether yours is on the list, especially if you and your buddy have different passports. You’ll each fill in an arrival card. It’s free, online in the three days before you land or on paper when you arrive. The <a href="https://www.e-arrivalcard.go.kr/" rel="noopener">online one</a> is closed for repairs until about January 25, 2027, so use paper until it’s back.</p>
<h2>Things to sort out as a pair</h2>
<ul><li><strong>Maps.</strong> Get Naver Map or KakaoMap, which is what people there use.</li><li><strong>Addresses.</strong> Save your hotel’s name in Korean. Taxi drivers may not speak English.</li><li><strong>Spice.</strong> Be honest about how much you can take. One of you will lie.</li><li><strong>Nights.</strong> Going out until four, or up at seven for a mountain? You can do both, though not together.</li><li><strong>Drinks.</strong> Keep yours in sight, and use proper taxis or public transport to get home.</li></ul>
<p>If you haven’t met before, start with our <a href="../travel-buddy-safety/">safety checklist</a>.</p>''',
 [('Is South Korea good for solo travelers?', 'Yes. It’s easy to get around and there’s plenty to eat alone. Some restaurants, above all barbecue places, want at least two people, so it helps to find company for dinner.'),
  ('How many days do you need in South Korea?', 'Ten days fits Seoul, Gyeongju, Busan and Jeju without rushing. With five or six, do Seoul and Busan.'),
  ('How do I find a travel buddy for South Korea?', 'Post your dates, your cities and one thing you’d never miss. Have a video call, meet in Seoul in a public place, and keep your own room at the start.')],
 ('The grill takes two. Find the other one.', 'Find a buddy for Korea'))),

 dict(day='2027-01-20', group='Where to go',
  next=['rugby-world-cup-2027-travel-buddy', 'travel-buddy-for-new-zealand', 'find-a-backpacking-buddy', 'road-trip-buddy'],
  mention={
   'travel-buddy-for-new-zealand': 'Doing both countries? See <a href="../travel-buddy-for-australia/">a travel buddy for Australia</a>.',
   'travel-buddy-for-bali': 'Lots of people carry on to Australia. Here’s <a href="../travel-buddy-for-australia/">how to find a buddy there</a>.',
   'find-a-backpacking-buddy': 'Working holiday coming up? Try <a href="../travel-buddy-for-australia/">a travel buddy for Australia</a>.'},
  guide=('travel-buddy-for-australia', 'Find a Travel Buddy for Australia: East Coast or Outback', 'Find a travel buddy for Australia',
 'Pick a coast, share a car or campervan, and don’t swim where locals don’t.',
 'Find a travel buddy for Australia: an east coast route, sharing a campervan, visas, outback and beach safety, and a post to copy for a trip or working holiday.',
 'beach', '''
<p class="lead">Everyone draws a line around the whole country on the first evening of planning. Then somebody checks the distance. Sydney to Perth is further than London to Moscow, so choose a side and find someone who chose the same one.</p>
<h2>Write your post</h2>''' + post('eastern Australia', 'September', 'three weeks', 'Sydney to Cairns, surf lessons, the reef, a few nights camping', 'driving every day or partying every night') + '''
<h2>Pick a side</h2>
<ul><li><strong>The east coast, two to four weeks.</strong> Sydney, Byron Bay, Brisbane, Noosa, the Whitsundays and Cairns. Buses run all the way, and hostels are full of people doing the same thing. The easiest place to find company.</li><li><strong>Melbourne and the south, one week.</strong> The Great Ocean Road and wildlife. Best with a shared car.</li><li><strong>The Red Centre, four or five days.</strong> Uluru and the desert. Fly in, and join a small group or share a car.</li><li><strong>The west, two weeks.</strong> Perth up to Ningaloo Reef. Emptier, wilder, and hard work alone.</li></ul>
<h2>When to go</h2>
<p>The seasons are upside down if you’re from the north, and the top of the country does its own thing. The south is best from about October to April. The tropical north is easier from about May to October, before the heat, storms and stinging jellyfish.</p>
<h2>Sharing a campervan</h2>
<p>It’s the classic way to do it, and a fast way to fall out. Agree on these first: who’s on the insurance, who pays if it’s damaged, how many nights you’ll pay for a proper campsite, and who sleeps next to the fridge. If you’re buying one together, write down who owns how much, and what happens when one of you goes home first.</p>
<h2>Three things that really matter</h2>
<ul><li><strong>The sea.</strong> The British government’s <a href="https://www.gov.uk/foreign-travel-advice/australia/safety-and-security" rel="noopener">Australia advice</a> calls rip currents the main hazard for every swimmer. Swim between the red and yellow flags, where the lifeguards are. In the far north, ask about crocodiles before you go near any water.</li><li><strong>The outback.</strong> The same page says to take two spare tires, and extra food, water and fuel, and to tell someone your route. It’s no place for a first drive with a stranger.</li><li><strong>Fires.</strong> They’re a risk above all from November to February. Check the local fire service’s app or site each morning.</li></ul>
<h2>Getting in</h2>
<p>Nearly every visitor needs a visa of some kind. British and many European travelers can use the eVisitor, which has no charge. Some others, including Americans, use the ETA app, which <a href="https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/electronic-travel-authority-601" rel="noopener">costs AUD 20</a>. Neither lets you work, so for that you’ll need a working holiday visa. Declare any food you bring, even an apple. The fines are real.</p>
<p>Coming for the rugby in October 2027? We have <a href="../rugby-world-cup-2027-travel-buddy/">a guide for that</a>. Meeting someone new? Read the <a href="../travel-buddy-safety/">safety checklist</a> first.</p>''',
 [('Is Australia good for solo travelers?', 'Yes, above all the east coast, where hostels, buses and surf lessons make it easy to meet people. Company saves the most on cars, campervans and remote areas.'),
  ('How do I find someone to share a campervan with in Australia?', 'Ask in hostels and working holiday groups, or post your dates and route on a travel buddy app. Do a two-night trip in a rented van before you buy or book anything longer.'),
  ('How long do you need in Australia?', 'Two weeks is enough for one stretch, such as Sydney to Brisbane plus the reef. For the whole east coast, allow three or four.')],
 ('Pick a side of the country. Someone else did too.', 'Find a buddy for Australia'))),

 dict(day='2027-02-10', group='Free tools for planning together',
  next=['road-trip-gas-split-calculator', 'group-trip-ideas', 'organize-a-group-trip', 'split-trip-costs'],
  mention={
   'road-trip-gas-split-calculator': 'Could you take the train? Three or more friends <a href="../amtrak-group-discount-calculator/">pay less each on Amtrak</a>.',
   'organize-a-group-trip': 'Going by train? See <a href="../amtrak-group-discount-calculator/">what each of you would pay on Amtrak</a>.',
   'group-trip-ideas': 'No car? Work out <a href="../amtrak-group-discount-calculator/">the Amtrak price for your group</a>.'},
  guide=('amtrak-group-discount-calculator', 'Amtrak Group Discount Calculator: Share Fares for 3 to 8', 'Amtrak group discount calculator',
 'Three friends save 15%. Eight save 60%. See what each of you would pay.',
 'Work out what your group would pay on Amtrak with Share Fares: 15% off for three people, up to 60% off for eight. Compare it with driving. Free, no sign-up.',
 'train', '''
<p class="lead">Amtrak has a discount for friends that gets a bit silly at the end. Eight people together pay about the same as five. So if five of you are going, three more can come along for almost nothing.</p>''' + AMTRAK + '''
<h2>How much you save</h2>
<p>It’s called <a href="https://www.amtrak.com/sharefares" rel="noopener">Share Fares</a>. These are the discounts for everybody on one booking, as published on December 31, 2026:</p>
<ul><li><strong>One or two people:</strong> no discount.</li><li><strong>Three:</strong> 15% off.</li><li><strong>Four:</strong> 25% off.</li><li><strong>Five:</strong> 37% off.</li><li><strong>Six:</strong> 47% off.</li><li><strong>Seven:</strong> 54% off.</li><li><strong>Eight:</strong> 60% off.</li></ul>
<p>Put another way, three people pay for about two and a half tickets, five pay for a little over three, and so do eight.</p>
<h2>The rules</h2>
<ul><li>Everyone has to be on the same booking, for the same trains there and back.</li><li>Book at least two days ahead.</li><li>It’s for coach seats on most routes, such as the Northeast Regional, the Downeaster and the Palmetto, and for Business Class on Acela. Sleeper rooms aren’t included.</li><li><strong>Some well-known trains are left out:</strong> the California Zephyr, Empire Builder, Southwest Chief, Lake Shore Limited, City of New Orleans, Hiawatha, Borealis, Capitol Corridor and Pacific Surfliner. So are the Canadian parts of some routes.</li><li>Start from the Share Fares page, or use the code V291 in Amtrak’s app.</li></ul>
<h2>Check these before you book</h2>
<ul><li><strong>The fare may go up with your group.</strong> Train prices rise as the cheap seats sell. If only four are left at $49, a group of six may be quoted more. Look at the fare for one, then for all of you, and use the second number here.</li><li><strong>Try another discount.</strong> Students, seniors and children have their own, and you usually can’t combine them. A family with small children may do better with the child fare.</li><li><strong>Ask <a href="../friend-canceled-trip/">what happens if somebody drops out</a>.</strong> Everyone else’s discount depends on them, so <a href="../group-trip-agreement/">agree who pays the difference</a> before you book.</li></ul>
<h2>Train or car?</h2>
<p>Work out the drive with the <a href="../road-trip-gas-split-calculator/">gas split calculator</a>, add parking and tolls, and put the total in the last box above. For a city such as New York, Boston or Chicago, parking alone can decide it. For a cabin in the woods, take the car.</p>
<h2>Good trips for five to eight people</h2>
<ul><li><strong>A city weekend on the Northeast Corridor.</strong> Boston, New York, Philadelphia or Washington, with friends getting together from the same station.</li><li><strong>Chicago for food and music.</strong> Trains arrive from all over the Midwest, right in the center. Check yours first, because several Chicago trains don’t take this discount.</li><li><strong>Part of a long route.</strong> A day by the window on the Palmetto from New York to Savannah, for example. Bring snacks and a card game.</li></ul>
<p>One person pays for the whole booking, so put it in the <a href="../split-trip-costs/">cost splitter</a> the same day.</p>
<p>We aren’t part of Amtrak, and these are estimates. The price Amtrak shows you is the one that counts.</p>''',
 [('Does Amtrak have a discount for groups of friends?', 'Yes. Share Fares take 15% off for three people on one booking, 25% for four, 37% for five, 47% for six, 54% for seven and 60% for eight. Book at least two days ahead.'),
  ('Do two people get a group discount on Amtrak?', 'No. Share Fares start with three people. With two, look at the student, senior or child discounts, or find one more friend.'),
  ('What if there are more than eight of us?', 'One Share Fares booking takes up to eight, and Amtrak asks groups of nine to 14 to call 1-800-USA-RAIL. Ask whether two smaller bookings would cost less. With 15 or more, ask for a group price.')],
 ('Three seats booked, five to fill?', 'Find people to come free'))),

 dict(day='2027-02-03', group='Free tools for planning together',
  next=['organize-a-group-trip', 'split-trip-costs', 'group-trip-itinerary-template', 'rental-car-size-calculator'],
  mention={
   'organize-a-group-trip': 'Everybody on different flights? The <a href="../airport-meetup-planner/">airport meet-up planner</a> works out who shares a ride.',
   'group-trip-itinerary-template': 'For day one, see <a href="../airport-meetup-planner/">who should wait for whom at the airport</a>.',
   'bachelorette-trip-planning': 'Six friends, five flights? <a href="../airport-meetup-planner/">Plan the airport rides</a> before you get there.',
   'travel-with-strangers': 'Landing at different times? <a href="../airport-meetup-planner/">See if it’s worth sharing a ride</a>.'},
  guide=('airport-meetup-planner', 'Friends Landing at Different Times? Plan the Airport Rides', 'Airport meet-up planner',
 'Put in everyone’s flights. See who shares a ride, and who waits how long.',
 'Friends on different flights? Put in each landing time and see who should share a ride from the airport, how long anyone waits, and what it costs each.',
 'canal', '''
<p class="lead">Five friends, four flights, one group chat asking “so are we waiting for Dee?” Type in when everyone lands and how long you’re willing to wait. This sorts people into rides and tells you the price.</p>''' + ARRIVALS + '''
<p>It makes as few groups as it can without anyone waiting longer than you said. If a flight is late, change the time and it works it out again.</p>
<h2>Wait or go ahead?</h2>
<ul><li><strong>Under an hour:</strong> wait. By the time you’ve found a bathroom and a coffee, they’re there.</li><li><strong>An hour or two:</strong> look at the price. If a second ride costs each of you less than lunch at the airport, go.</li><li><strong>More than two hours:</strong> go ahead, buy food for the house and get the beds sorted. That’s worth more than company at a baggage belt.</li><li><strong>Somebody’s nervous, or it’s the middle of the night:</strong> wait, whatever the math says.</li></ul>
<h2>How long from landing to the door?</h2>
<p>The time on a ticket is when the plane lands, and not when your friend walks out. We start at 45 minutes. Make it shorter for a small airport and a carry-on. Make it longer if they’ve got a checked bag, a passport line or a very big airport. If in doubt, ask the person who’s been there.</p>
<h2>Pick a meeting place that works</h2>
<ul><li><strong>Say which terminal.</strong> Some airports have several, and walking between them can take longer than the wait.</li><li><strong>Choose something outside security.</strong> Once you’ve walked out, you can’t go back in to meet someone.</li><li><strong>Name a thing, not an area.</strong> “The coffee place by door 4” beats “arrivals”.</li><li><strong>Have a plan for no signal.</strong> “If you can’t reach us by 4, go to the house. Here’s the address.”</li></ul>
<h2>Before anyone flies</h2>
<ol><li>Get every flight number in one message, and not only the time.</li><li>Decide who books the ride and how you’ll split it. The <a href="../split-trip-costs/">cost splitter</a> keeps track.</li><li>Count bags as well as people. Six people with six suitcases don’t fit in most <a href="../rental-car-size-calculator/">seven-seat cars</a>.</li><li>Send the door code to everyone, and not only to the first to arrive.</li></ol>
<p>Meeting someone for the first time? Meet in the arrivals hall, in daylight if you can, and have a look at the <a href="../travel-buddy-safety/">safety checklist</a> first.</p>''',
 [('How do you coordinate a group arriving on different flights?', 'List every landing time, agree on the longest anyone should wait, and group the flights that fit inside it. Each group leaves when its last person is out. The planner above does this for you and gives the cost for each person.'),
  ('Should we wait at the airport for everyone to arrive?', 'For up to about an hour, usually yes. After that, compare the price of a second ride with the time you’d spend waiting. Going ahead also gets the shopping done and the beds sorted.'),
  ('How long does it take to get out of an airport after landing?', 'It depends on the airport, the line for passports and whether you checked a bag. We start at 45 minutes, and you can change it.')],
 ('Same flight, same week, nobody to share the ride?', 'Find a travel buddy free'))),

 dict(day='2027-02-13', group='Free tools for planning together',
  next=['room-split-calculator', 'how-to-travel-with-friends', 'group-trip-agreement', 'vacation-with-another-family'],
  mention={
   'room-split-calculator': 'All paying the same? Then do it by luck, with a <a href="../vacation-house-room-draw/">bedroom draw</a>.',
   'how-to-travel-with-friends': 'Nobody wants to fight over the good room. Let the <a href="../vacation-house-room-draw/">bedroom draw</a> decide.',
   'girls-trip-ideas': 'Everyone wants the room with the bath? <a href="../vacation-house-room-draw/">Draw for it</a>.',
   'vacation-with-another-family': 'Still arguing about the big bedroom? <a href="../vacation-house-room-draw/">Draw for it</a> before you go.'},
  guide=('vacation-house-room-draw', 'Who Gets Which Bedroom? A Free Room Draw for Group Trips', 'Who gets which bedroom?',
 'Put in the people and the rooms, and draw. Nobody can say it was fixed.',
 'Who gets which bedroom in the vacation house? Put in the people and the rooms and draw at random, or draw who picks first. Free, with a result to send the group.',
 'lake', '''
<p class="lead">Every shared house has one good bedroom and one with a boiler in it. If you’re all paying the same, the fairest way to choose is luck. Draw before you go, send the result, and nobody has to run up the stairs with a suitcase.</p>''' + DRAW + '''
<p>Each room is as likely as any other for each line of people. The names stay on this device.</p>
<h2>Sort this out before you draw</h2>
<ol><li><strong>Who needs a certain room?</strong> Bad knees get the ground floor. A baby gets the quiet one. Give those out first and leave them off the list.</li><li><strong>Who’s sharing?</strong> Put couples, and friends who’ve agreed to share, on one line.</li><li><strong>Which rooms have the right beds?</strong> Two friends and one double bed is a conversation to have now.</li><li><strong>Are swaps allowed?</strong> Say yes. Two people who both want to swap is the best thing that can happen.</li></ol>
<h2>Draw rooms, or draw who picks first?</h2>
<ul><li><strong>Draw rooms</strong> when you want it over in ten seconds.</li><li><strong>Draw who picks first</strong> when people like different things. One wants the view, another wants to be far from the kitchen. More people end up happy, and it takes a bit longer.</li><li><strong>Going again next year?</strong> Turn the order round. Whoever picked last picks first.</li></ul>
<h2>When luck isn’t the fair way</h2>
<p>If one room has a bath and a balcony and another is a sofa bed in a hallway, a draw only decides who’s annoyed. Charge more for the good one. The <a href="../room-split-calculator/">room split calculator</a> gives a price for each room. Then people choose by what they’d like to pay, and the sofa bed starts looking pretty good.</p>
<h2>Other ways people do it</h2>
<ul><li><strong>First to arrive chooses.</strong> Simple, and unfair to whoever’s working on Friday.</li><li><strong>The person who booked chooses.</strong> Quite right too. They’ve done all the work.</li><li><strong>The birthday person, or the couple with the baby, gets the big one.</strong> If everybody agrees, you’re done.</li><li><strong>Whoever needs the least gets the bunk room.</strong> In practice, this is the same nice person every year. Don’t do that to them.</li></ul>''',
 [('How do you decide who gets which bedroom in a vacation rental?', 'If you’re paying equal shares, draw at random or draw who picks first. If the rooms are very different, put a price on each one instead. Give out any room someone needs, such as the ground floor for bad knees, before you start.'),
  ('Should the couple get the master bedroom?', 'Only if they pay for it or everybody agrees. Two people do need a double bed, but that doesn’t have to be the best room.'),
  ('Is the draw really random?', 'Yes. It uses your browser’s secure random numbers, and every room is equally likely. If you draw again, it says so in the message you copy.')],
 ('There’s still a bed free in the bunk room.', 'Find someone to fill it'))),

 dict(day='2027-01-31', group='Free tools for planning together',
  next=['beach-canopy-rules', 'can-you-drink-on-the-beach', 'beach-bonfire-rules', 'vacation-with-another-family'],
  mention={
   'beach-canopy-rules': 'Bringing the dog? Check <a href="../dogs-on-the-beach/">whether dogs are allowed that day</a>.',
   'can-you-drink-on-the-beach': 'Coming with a dog? Here’s <a href="../dogs-on-the-beach/">which beaches allow dogs, and when</a>.',
   'beach-bonfire-rules': 'Is the dog coming too? See <a href="../dogs-on-the-beach/">the dog rules for each beach</a>.',
   'vacation-with-another-family': 'If one family’s bringing a dog, look up <a href="../dogs-on-the-beach/">the beach’s dog rules</a> before you book.'},
  guide=('dogs-on-the-beach', f'Are Dogs Allowed on the Beach? Rules for {DOG_COUNT} US Beaches', 'Are dogs allowed on the beach?',
 f'Pick your day and see which of {DOG_COUNT} beaches will let your dog in, and at what time.',
 f'Dog rules for {DOG_COUNT} US beaches. Pick your date to see where dogs are allowed that day, at what hours, and where they’re never allowed. With official sources.',
 'beach', f'''
<p class="lead">In January your dog can run along most of these beaches. In July the same sand can mean a fine. Nearly every town changes its rules for summer, and no two pick the same dates. Put in your day.</p>''' + DOG_TOOL + f'''
<h2>Dog rules, beach by beach</h2>
<p>We used each place’s own website or its official visitor site, on January 1, 2027. Of these {DOG_COUNT}, {DOG_ALWAYS} take dogs all year and {DOG_NEVER} never do. Towns often change the dates in spring, so open the link before you drive. Service dogs have their own rules and are allowed in many places where pets aren’t.</p>''' + DOG_TABLE + '''
<h2>If one of you is bringing a dog</h2>
<ul><li><strong>Check the beach before you book the house.</strong> “Dog friendly” in a rental listing is about the house. The beach across the road may ban dogs until October.</li><li><strong>Ask everyone first.</strong> Somebody may be allergic, or scared and too polite to say so.</li><li><strong>The pet fee belongs to the owner.</strong> So does the extra cleaning. Leave both out when you <a href="../split-trip-costs/">split the costs</a>.</li><li><strong>Decide who stays behind.</strong> If dogs are banned from nine to five, somebody’s going home at nine. Take turns, or plan a cool room and a long nap.</li></ul>
<h2>Before nine is better anyway</h2>
<p>Dry sand in the middle of a summer day can burn a dog’s feet. Put the back of your hand on it. If you can’t hold it there for a few seconds, walk on the wet part or come back later. Bring fresh water and a bowl, because a dog that drinks the sea will be sick, usually in the car.</p>
<h2>Why so many beaches say no</h2>
<p>It isn’t only about mess. Small birds such as plovers nest right on the sand in spring and early summer, and to them every dog is a fox. Sea turtles use the same beaches in the South. When you see string or signs around a patch of sand, go well round it with the leash on.</p>''',
 [('Are dogs allowed on the beach in summer?', f'Often only early and late. Myrtle Beach, for example, allows them before 10 a.m. and after 5 p.m. from May 1 to Labor Day. Some towns ban them all day, such as Rehoboth Beach from May 15 to September 15.'),
  ('Which beaches allow dogs all year?', 'Carmel in California, Duck and Nags Head in North Carolina, Isle of Palms in South Carolina, Port Aransas in Texas and the ocean beaches in Washington are among those that do. Most want a leash.'),
  ('Are dogs allowed on beaches in Florida?', 'On few of the ones we checked, and mostly in marked places. Volusia County, Miami Beach, Fort Lauderdale, Panama City Beach and Pensacola Beach have dog beaches. Clearwater Beach says no. On 30A, only people who live or own a home in the county can get a permit.'),
  ('Are dogs allowed on the beach in the Outer Banks?', 'Yes, with different rules in each town. Duck lets them off the leash, Nags Head wants a leash, and Southern Shores and Kill Devil Hills only allow them before 9 a.m. and after 6 p.m. in summer.')],
 ('Want company for the trip, with or without a tail?', 'Find a travel buddy free'))),

 dict(day='2027-02-09', group='For the car and the group chat',
  next=['random-trip-picker', 'find-a-date-that-works-for-everyone', 'travel-compatibility-quiz', 'group-trip-ideas'],
  mention={
   'group-trip-ideas': 'Everyone wants something different? Take the <a href="../where-should-we-go-quiz/">where should we go quiz</a> together.',
   'organize-a-group-trip': 'Stuck on the place? Send round the <a href="../where-should-we-go-quiz/">where should we go quiz</a>.',
   'travel-compatibility-quiz': 'You match. Now pick the place with the <a href="../where-should-we-go-quiz/">where should we go quiz</a>.',
   'group-trip-survey-questions': 'Only need the place? The <a href="../where-should-we-go-quiz/">where should we go quiz</a> adds up everyone’s answers.'},
  guide=('where-should-we-go-quiz', 'Where Should We Go? A Trip Quiz for Friends and Couples', 'Where should we go?',
 'Everyone answers. It finds the place that leaves nobody out.',
 f'A free quiz for friends and couples. Everyone says what they want, what they can spend and what would spoil it. It picks from {PLACE_COUNT} places, so nobody is left out.',
 'canal', f'''
<p class="lead">One wants a beach. One wants a museum. One says “I’m easy” and then turns down everything. Most quizzes ask one person. This one asks all of you, and picks the place where everybody gets something.</p>''' + WHERE_QUIZ + f'''
<p>It works for one person too. Add your answers and stop there.</p>
<h2>How it chooses</h2>
<ol><li><strong>It throws out what can’t work.</strong> Wrong month, too few days, more than the person with the least can spend, or something one of you said would spoil it.</li><li><strong>It looks at whoever gets the least.</strong> A place where everybody gets one wish beats a place where two people get three and one gets none.</li><li><strong>Then it adds up the rest.</strong></li></ol>
<p>There are {PLACE_COUNT} places in it, and we chose the months by weather and season. “Spend” means once you’re there. Flights depend on where you live, so look those up before you fall in love.</p>
<h2>If somebody hates the answer</h2>
<p>Good, now you know something. Ask what’s wrong with it, and change one answer. Nobody gets to say “not that” without saying what instead. Still stuck? Give everyone one veto and use the <a href="../random-trip-picker/">random trip picker</a>.</p>
<h2>Once you’ve got a place</h2>
<ol><li>Find the week with the <a href="../find-a-date-that-works-for-everyone/">date finder</a>.</li><li>Agree on a number with the <a href="../group-trip-budget-template/">budget calculator</a>.</li><li>Check the entry rules and your government’s travel advice.</li><li>Book one thing today, even a small one. It’s a plan now.</li></ol>''',
 [('How do you choose a destination with a group?', 'Ask everybody the same few things: what they want most, what they can spend and what would spoil it. Remove the places that break someone’s rule, then pick the one where the person who gets the least still gets something. The quiz on this page does that for up to twelve people.'),
  ('Do my friends need to sign up?', 'No. You send a link, they add their answers and send it on. The answers are inside the link, and we don’t keep a copy.'),
  ('Can two people use it?', 'Yes, it works well for couples. You each answer, and it finds the place that suits you both.')],
 ('Got the place, and a seat to fill?', 'Find a travel buddy free'))),

 dict(day='2027-01-17', group='Free tools for planning together',
  next=['room-split-calculator', 'group-trip-budget-template', 'split-trip-costs', 'group-trip-meal-planner'],
  mention={
   'room-split-calculator': 'Still choosing? Compare <a href="../airbnb-or-hotel-for-a-group/">one house with a few hotel rooms</a> first.',
   'group-trip-budget-template': 'House or hotel? <a href="../airbnb-or-hotel-for-a-group/">See which is cheaper for your group</a>.',
   'organize-a-group-trip': 'One house or four hotel rooms? <a href="../airbnb-or-hotel-for-a-group/">Work out which is cheaper</a>.',
   'vacation-with-another-family': 'Not sure about sharing one house? <a href="../airbnb-or-hotel-for-a-group/">Compare it with hotel rooms</a>.'},
  guide=('airbnb-or-hotel-for-a-group', 'Airbnb or Hotel for a Group? See Which Is Cheaper', 'Airbnb or hotel for a group?',
 'One house or several rooms? See what each of you pays, and when the house wins.',
 'Is an Airbnb cheaper than a hotel for a group? Put in both prices and see what each person pays, what cooking saves, and how many nights it takes for a house to win.',
 'lake', '''
<p class="lead">A house looks expensive until you divide it by eight. Then it looks like a bargain until you reach the cleaning fee. Put both prices in and see what each of you would really pay.</p>''' + HOUSE_OR_HOTEL + '''
<p>The numbers in there are only examples. Use real prices for your dates, and either include the tax in both or leave it out of both.</p>
<h2>Why the number of nights matters so much</h2>
<p>A hotel charges by the night. A house charges by the night, and then once more for cleaning. Spread $250 over seven nights and nobody notices. Spread it over one and you’ve paid for another room. So short trips favor hotels, and long ones with a full house favor the rental.</p>
<h2>What’s changed about the fees</h2>
<ul><li><strong>US prices have to include the fees now.</strong> Since May 2025, a federal rule says hotels and rentals <a href="https://www.ftc.gov/business-guidance/resources/rule-unfair-or-deceptive-fees-frequently-asked-questions" rel="noopener">must show a total with every fee you can’t avoid</a>, such as a resort fee or a cleaning fee. They can still leave the tax out until later.</li><li><strong>Most Airbnb homes no longer add a guest service fee.</strong> In 2026 Airbnb moved almost all home hosts to <a href="https://www.airbnb.com/help/article/1857" rel="noopener">one fee that the host pays</a>, usually 15.5%. The host may have raised the price to cover it. Older articles still tell you to add about 14% on top.</li><li><strong>Elsewhere, look at the last screen.</strong> Rules differ by country, and the only price that matters is the one just before you pay.</li></ul>
<h2>When a house is better</h2>
<ul><li>You’re staying three nights or more, and every bed will be used.</li><li>You want somewhere to sit together after dinner that isn’t one person’s bed.</li><li>There are children who need to sleep while the adults talk.</li><li>Somebody will cook. Be honest about this one.</li></ul>
<h2>When hotel rooms are better</h2>
<ul><li>It’s one or two nights.</li><li>People arrive on different days, or someone might cancel. You can often cancel one room. You can’t cancel a fifth of a house.</li><li>Not everybody knows each other. A door that locks is worth a lot.</li><li>You’ll be out from breakfast until midnight anyway.</li></ul>
<h2>Or do both</h2>
<p>Rent a house that fits most of you, and book a hotel room nearby for the light sleeper, the couple, or whoever decides in the last week. Before you pick the house, see <a href="../room-split-calculator/">what each bedroom should cost</a>, because the one with the bath isn’t worth the same as the bunk beds.</p>''',
 [('Is an Airbnb cheaper than a hotel for a group?', 'Often, for three nights or more with every bed in use. For one or two nights, the cleaning fee usually makes hotel rooms cheaper. Put your own prices into the calculator on this page, because it depends on the place and the week.'),
  ('Does Airbnb still charge guests a service fee?', 'Mostly not as a separate line. During 2026 Airbnb moved almost all home hosts to a single fee that the host pays, usually 15.5%. Hosts may have put their prices up to cover it. Compare the total on the last screen.'),
  ('How many hotel rooms does a group of six need?', 'Three if you sleep two to a room, which is how we count it here. Two can work if each has two double beds and everybody’s happy to share one.')],
 ('One bed short of a good price? Fill it.', 'Post your trip free'))),

 dict(day='2027-01-14', group='Free tools for planning together',
  next=['group-trip-packing-list', 'solo-spring-break', 'vacation-with-another-family', 'room-split-calculator'],
  mention={
   'group-trip-packing-list': 'Check before you pack shade: <a href="../beach-canopy-rules/">which beaches allow a canopy</a>.',
   'solo-spring-break': 'Bringing a pop-up canopy? <a href="../beach-canopy-rules/">Some beaches ban them</a>.',
   'vacation-with-another-family': 'Beach week? See <a href="../beach-canopy-rules/">where canopies are allowed</a> before you buy one.',
   'girls-trip-ideas': 'Going to the beach? <a href="../beach-canopy-rules/">Check the canopy rules</a> first.'},
  guide=('beach-canopy-rules', f'Are Canopies Allowed on the Beach? Rules for {BEACH_COUNT} US Beaches', 'Are canopies allowed on the beach?',
 f'{BEACH_COUNT} beaches, what size each allows, and where you’ll be told to take it down.',
 f'Beach canopy and tent rules for {BEACH_COUNT} US beaches: where a 10x10 or 12x12 is allowed, where only umbrellas are, and when it has to come down. With sources.',
 'beach', f'''
<p class="lead">Somebody in the group owns a canopy and is very proud of it. At {BANNED} of these {BEACH_COUNT} beaches, they’d be told to take it down in summer. Two towns next to each other can have opposite rules, so check before it goes in the car.</p>''' + SHADE_TOOL + f'''
<h2>Canopy and tent rules, beach by beach</h2>
<p>We used each town’s, county’s or park’s own rules, on January 1, 2027. Most were written for summer 2026, and towns often change them in spring, so open the link before you go. “Yes” without a size means we found no size limit there.</p>''' + SHADE_TABLE + '''
<h2>Rules that are nearly the same everywhere</h2>
<ul><li><strong>Take it down every evening.</strong> A canopy left overnight gets in the way of beach patrols and, in the South, nesting sea turtles. Many towns throw it away.</li><li><strong>Don’t block the lifeguards.</strong> Set up behind the stands, never between a guard and the water.</li><li><strong>Keep your ropes inside your own roof.</strong> Several towns count ropes and sandbags as part of the size.</li><li><strong>Leave room for a truck.</strong> The bare strip near the dunes is often the emergency lane.</li><li><strong>If it’s windy, take it down.</strong> A flying canopy can really hurt someone.</li></ul>
<h2>What to bring if canopies are banned</h2>
<ul><li><strong>Umbrellas, one for two people.</strong> The limit is often 7½ or 8 feet across, and only 6 in Belmar and Asbury Park. A big 9-foot patio umbrella can be too wide.</li><li><strong>A proper sand anchor.</strong> Pushing the pole in isn’t enough.</li><li><strong>A baby tent, if you’ve got a baby.</strong> Nearly every town that bans canopies allows one, usually about 3 feet each way.</li><li><strong>Rent there.</strong> The people renting umbrellas know the rule, and you don’t have to carry anything.</li></ul>
<h2>“But it isn’t a tent, it’s a…”</h2>
<p>Towns have thought of that. Rehoboth’s ban also covers tarps, cabanas, pavilions and sports umbrellas. Those floaty shades on one pole that need wind get their own rules: Ocean Isle Beach bans canopies but allows them near the dunes. If yours has an unusual shape, ring the beach patrol and ask.</p>
<p>Packing for the whole group? The <a href="../group-trip-packing-list/">packing list</a> has a beach house version, so you bring one wagon and not five.</p>''',
 [('Are canopies allowed on Myrtle Beach?', 'Not in summer. From Memorial Day until the day after Labor Day, the city allows only umbrellas up to 7½ feet across, plus small baby tents. The rest of the year, canopies smaller than 12 by 12 feet are fine. Horry County’s beaches nearby ban them all year.'),
  ('Can you use a canopy on the Outer Banks?', 'Yes, in the towns we checked. Duck, Kill Devil Hills and Nags Head allow up to 12 by 12 feet. We found no size limit for Kitty Hawk. Take it down every evening.'),
  ('Does Ocean City allow beach canopies?', 'Both do. Ocean City, Maryland allows canopies that are open on every side, up to 15 by 15 feet on its ordinance page, and bans tents with walls. Ocean City, New Jersey allows tents and canopies up to 10 by 10 feet.'),
  ('Are beach canopies banned in California?', 'Not across the state. Newport Beach now allows nothing over 6 by 6 feet, and Laguna Beach keeps canopies to marked zones at Main Beach and Aliso. Huntington Beach and Del Mar allow up to 10 by 10 feet. San Diego wants at least two open sides and somebody with it.'),
  ('Can you put up a canopy on a Florida beach?', 'It depends on the town. Fort Lauderdale and Miami Beach ban them. Cocoa Beach, Okaloosa County’s beach parks and Walton County, which includes 30A, allow up to 10 by 10 feet. Clearwater Beach, Destin, Panama City Beach and Pensacola Beach allow them, and we found no size limit.'),
  ('Which beaches only allow umbrellas?', 'Of the ones we checked: Rehoboth Beach and Bethany Beach in Delaware, Asbury Park, Avon-by-the-Sea, Manasquan, Beach Haven and the swimming area at Island Beach State Park in New Jersey, Ocean Isle Beach in North Carolina, and Horry County in South Carolina, all year. Belmar, Myrtle Beach and North Myrtle Beach do the same in summer.')],
 ('Room under the umbrella for one more?', 'Find a travel buddy free'))),

 dict(day='2027-01-21', group='Free tools for planning together',
  next=['beach-canopy-rules', 'solo-spring-break', 'vacation-with-another-family', 'group-trip-packing-list'],
  mention={
   'beach-canopy-rules': 'Bringing a cooler too? See <a href="../can-you-drink-on-the-beach/">which beaches allow alcohol</a>.',
   'solo-spring-break': 'Before you fill a cooler, check <a href="../can-you-drink-on-the-beach/">whether you can drink on that beach</a>.',
   'bachelorette-trip-planning': 'Beach weekend? <a href="../can-you-drink-on-the-beach/">Most beaches we checked ban alcohol</a>, so look first.',
   'vacation-with-another-family': 'Beach house with friends? See <a href="../can-you-drink-on-the-beach/">which beaches allow a drink</a>.',
   'girls-trip-ideas': 'Picking a beach? Here’s <a href="../can-you-drink-on-the-beach/">where you can have a drink on the sand</a>.'},
  guide=('can-you-drink-on-the-beach', f'Can You Drink on the Beach? Alcohol Rules for {DRINK_COUNT} US Beaches', 'Can you drink on the beach?',
 f'{DRINK_COUNT} beaches, which ones allow a drink, and the ones that fine you for it.',
 f'Can you drink alcohol on the beach? Rules for {DRINK_COUNT} US beaches, from Panama City Beach to Myrtle Beach, San Diego and the Jersey Shore, each with its source.',
 'sunset', f'''
<p class="lead">Usually not. Of the {DRINK_COUNT} beaches and stretches of coast we checked, {DRINK_NO} ban it all year. A few say yes, a few say yes except around spring break, and nearly all of them hate glass. Look before somebody fills the cooler.</p>''' + DRINK_TOOL + f'''
<h2>Alcohol rules, beach by beach</h2>
<p>These come from each place’s own website, or its official visitor site, read on January 1, 2027. Towns often add rules for spring break and holiday weekends, so open the link the week you go. “No” in the table means all year.</p>''' + DRINK_TABLE + '''
<h2>Two we couldn’t settle</h2>
<p><strong>Destin and Tybee Island.</strong> Travel sites say you can drink on both, but they don’t agree on the details, and we didn’t find a clear, current answer on either city’s own site. Destin does say no glass. Call city hall, or ask whoever’s renting you the house.</p>
<h2>Where it is allowed, the small print</h2>
<ul><li><strong>You have to be 21.</strong> In every state. Bring your ID, because they do check in spring.</li><li><strong>No glass.</strong> That’s wine bottles too. Pour it into something plastic before you leave the house.</li><li><strong>The sand isn’t the sidewalk.</strong> Some towns allow a drink on the beach and not on the path that takes you there. Keep it closed until you sit down.</li><li><strong>State parks are different.</strong> South Walton allows drinks on the beach, but not in the state parks along it.</li><li><strong>A quiet cup is still a drink.</strong> Several towns ban having alcohol with you, opened or not.</li></ul>
<h2>If your beach says no</h2>
<ul><li><strong>Have the drinks at the house.</strong> When you’re choosing a rental, a deck or a pool matters more than being ten steps closer to the sand.</li><li><strong>Find the bar with its feet in the sand.</strong> Some beachfront bars and hotels have a license for their own patch.</li><li><strong>Do beach first, drinks after.</strong> It’s cheaper, and nobody has to carry the cooler back.</li></ul>
<p>Drinking and swimming don’t mix, in any state. If you’ve had a few, stay out of the water, and keep one person sober enough to count heads and drive.</p>
<p>Splitting the drinks? Not everyone’s having them, so <a href="../split-trip-costs/">split that bill separately</a>.</p>''',
 [('Can you drink on the beach in Florida?', 'It depends on the town. Of the ones we checked, Madeira Beach, Pensacola Beach and South Walton allow it, without glass, and so does Panama City Beach except in March. Miami Beach, Fort Lauderdale, Clearwater, Daytona and Jacksonville Beach don’t.'),
  ('Can you drink on the beach in Myrtle Beach?', 'No. The city bans having or drinking alcohol on the beach, with a fine of up to $500, 30 days in jail, or both. All eight South Carolina beaches we checked ban it, including Hilton Head, Folly Beach and Isle of Palms.'),
  ('Can you drink on the beach in California?', 'Not at any of the six places we checked: San Diego, Coronado, Laguna Beach, Newport Beach, Huntington Beach and the Los Angeles County beaches.'),
  ('Can you drink on the beach in North Carolina?', 'In some towns. Emerald Isle and North Topsail Beach allow beer and wine but not spirits, and Cape Hatteras follows the same state law. Carolina Beach, Kure Beach, Ocean Isle Beach and Wrightsville Beach don’t allow alcohol.')],
 ('Found a beach that says yes?', 'Find a travel buddy free'))),

 dict(day='2027-02-08', group='Free tools for planning together',
  next=['road-trip-games', 'road-trip-questions', 'road-trip-gas-split-calculator', 'road-trip-buddy'],
  mention={
   'road-trip-games': 'Long drive? Tap the states as you see them in the <a href="../license-plate-game/">license plate game</a>, or print the sheet.',
   'road-trip-questions': 'Run out of questions? Play the <a href="../license-plate-game/">license plate game</a>.',
   'road-trip-buddy': 'For the boring stretch, there’s the <a href="../license-plate-game/">license plate game</a>.',
   'vacation-with-another-family': 'Two cars? Give each one the <a href="../license-plate-game/">license plate game</a> and compare at lunch.'},
  guide=('license-plate-game', 'License Plate Game: Play Online Free or Print the Sheet', 'The license plate game',
 'Tap each state when you see its plate, or print the sheet for the back seat.',
 'Play the license plate game on your phone or print a free sheet. All 50 states, DC and Canada, rules for kids, teens and adults, and your score is saved.',
 'road', '''
<p class="lead">See a plate, shout the state, tap the box. It’s kept the back seat quiet for generations, apart from the shouting.</p>''' + PLATES + '''
<p>Your plates stay on this phone, so you can close the page at lunch and carry on after. We don’t see them.</p>
<h2>The rules</h2>
<ol><li><strong>Everyone looks.</strong> The driver can call one out, but never taps.</li><li><strong>First to say it gets it.</strong> Each state counts once.</li><li><strong>Somebody else has to see it too.</strong> This rule is there because of one person. You know who.</li><li><strong>Moving cars and parked cars both count.</strong> Trucks too, which is how you’ll find the far-off states.</li><li><strong>Stop when you arrive,</strong> or keep the sheet going all vacation.</li></ol>
<h2>Six ways to play</h2>
<ul><li><strong>Together.</strong> The whole car against the map. Best with young kids, because nobody loses.</li><li><strong>Two teams.</strong> Left side against right side. Swap at every stop, because one side always gets the parking lots.</li><li><strong>Far from home.</strong> One point for a neighbor state, two for anywhere further, five for Alaska and ten for Hawaii.</li><li><strong>A to Z.</strong> Forget the states. Find the letters of the alphabet in order, on plates only. You’ll be on Q for an hour.</li><li><strong>Make a sentence.</strong> Take the letters on a plate and turn them into words. BMK is “Bring more ketchup”. Best one wins.</li><li><strong>Two cars.</strong> Give each car the sheet and compare at lunch. Loser buys the ice cream.</li></ul>
<h2>For little kids, and for teens</h2>
<ul><li><strong>Under six:</strong> skip the states. Look for a color, a number or the first letter of their name.</li><li><strong>Six to ten:</strong> print the sheet and give them a clipboard and a pen. Being in charge of it is half the fun.</li><li><strong>Teens:</strong> play for something real, such as the front seat, the music or the first shower.</li><li><strong>Adults:</strong> whoever finds the last state picks dinner.</li></ul>
<h2>Where to find the rare ones</h2>
<ul><li>The parking lot of a national park, a theme park or a big beach.</li><li>Rest areas on the interstate, above all the truck side. Look from your own car, and don’t let kids walk between trucks.</li><li>Airport rental lots and hotel garages.</li></ul>
<p>Bored of plates? Here are <a href="../road-trip-games/">30 more games</a> and a bingo card, and <a href="../road-trip-questions/">questions for the quiet bit</a>.</p>''',
 [('How do you play the license plate game?', 'Look for plates from as many different states as you can. The first person to call one out gets it, and each state counts once. Tap it on the page or cross it off a printed sheet. The driver doesn’t keep score.'),
  ('Is there a printable license plate game?', 'Yes. Press “Print the sheet” for a page with all 50 states, Washington DC and Canada’s provinces and territories, with a box beside each. It’s free and there’s no sign-up.'),
  ('Can you play the license plate game online?', 'Yes. Tap each state when you see it. Your list is saved on your phone, so you can close the page and come back to it.')],
 ('Four hours of highway and an empty seat.', 'Find someone to ride with'))),

 dict(day='2027-02-02', group='Where to go',
  next=['find-an-eclipse-buddy', 'travel-buddy-for-morocco', 'travel-buddy-safety', 'find-a-dive-buddy'],
  mention={
   'travel-buddy-for-morocco': 'Drawn to pyramids as well as dunes? See <a href="../travel-buddy-for-egypt/">a travel buddy for Egypt</a>.',
   'find-a-dive-buddy': 'Thinking of the Red Sea? Read <a href="../travel-buddy-for-egypt/">finding a buddy for Egypt</a> first.',
   'travel-buddy-for-greece': 'Going on to Cairo? Here’s <a href="../travel-buddy-for-egypt/">a travel buddy for Egypt</a>.'},
  guide=('travel-buddy-for-egypt', 'Find a Travel Buddy for Egypt: Cairo, Luxor and the Nile', 'Find a travel buddy for Egypt',
 'An eight-day route, sharing a guide and driver, 2027 dates and a post to copy.',
 'Find a travel buddy for Egypt: an eight-day route from Cairo to Luxor and Aswan, sharing a guide and driver, visa costs, 2027 dates, and a post to copy.',
 'dunes', '''
<p class="lead">Somebody at the pyramids will offer you a camel, a scarf and his cousin’s perfume shop, all before nine in the morning. It’s funny when there are two of you. Alone, it’s a long day.</p>
<h2>Write your post</h2>''' + post('Egypt', 'November', 'eight days', 'Cairo, the night train or a flight south, Luxor, a felucca at sunset', 'a big coach group or a resort all week') + '''
<h2>Eight days that are easy to share</h2>
<ol><li><strong>Cairo, three nights.</strong> The pyramids at Giza one day, the museums and the old city the next. Meet here.</li><li><strong>Luxor, three nights.</strong> Karnak, then the Valley of the Kings early, before the heat. Rent bikes on the west bank if it’s cool enough.</li><li><strong>Aswan, two nights.</strong> Slower and prettier. Boats, islands, and the trip to Abu Simbel if you can face the early start.</li></ol>
<p>You can also join up only for the south, and let one of you go on to the Red Sea.</p>
<h2>What company saves you</h2>
<ul><li><strong>A guide and a driver.</strong> You usually pay for the car and the day, not for each person. Two people halve it.</li><li><strong>A boat.</strong> A felucca costs the same with one passenger or five.</li><li><strong>Your patience.</strong> One of you can say “no, thank you” while the other looks at the temple.</li></ul>
<p>There’s a serious side. The British government’s <a href="https://www.gov.uk/foreign-travel-advice/egypt/safety-and-security" rel="noopener">Egypt advice</a> says women should be careful when traveling alone, above all at night and in taxis, and to avoid taking a taxi alone if you can. If you must, share the driver’s details and your live location with a friend.</p>
<h2>When to go in 2027</h2>
<ul><li><strong>October to April</strong> is the comfortable time for temples. Summer in Luxor and Aswan is fiercely hot.</li><li><strong>Ramadan</strong> is expected from about February 8 to March 9. Some places open for fewer hours, and it’s polite not to eat, drink or smoke in the street in daylight. Evenings are lovely.</li><li><strong>August 2</strong> is the total solar eclipse, and Luxor gets more than six minutes of darkness. Rooms will be scarce and the heat is serious. Here’s <a href="../find-an-eclipse-buddy/">how to find an eclipse buddy</a>.</li></ul>
<h2>Getting in</h2>
<p>Most visitors need a visa. For British travelers it’s <a href="https://www.gov.uk/foreign-travel-advice/egypt/entry-requirements" rel="noopener">$30 in cash on arrival</a> for up to 30 days, or you can apply online first. At Cairo airport you can also pay by card, for $36. With cash, you buy it at the bank kiosk before passport control, so you don’t need the agents who offer to help. Other passports have other rules, so each of you should check your own.</p>
<h2>Before you go, together</h2>
<ul><li><strong>Look at the map of warnings.</strong> Cairo, Luxor, Aswan and the main Red Sea resorts are where most people go. The UK advises against travel to some other areas, such as North Sinai and parts of the Western Desert, and going there can cancel your insurance.</li><li><strong>Leave the drone at home.</strong> Bringing one without permission can mean prison.</li><li><strong>Ask before you photograph people.</strong> British travel advice says you need an Egyptian’s <a href="https://www.gov.uk/foreign-travel-advice/egypt/safety-and-security" rel="noopener">permission in writing</a>. Don’t photograph children, police or anything military.</li><li><strong>Dress for the place.</strong> Shoulders and knees covered, for both of you, away from the beach resorts.</li><li><strong>Diving?</strong> Boat standards vary a lot. Choose a company for its safety, not its price, and ask for a safety talk before you sail.</li></ul>
<h2>What to agree on</h2>
<ul><li>How many temples in a day. Two is plenty.</li><li>Haggling. One of you will love it and one will want to pay and leave.</li><li>Tips. They’re part of daily life, so keep a shared envelope of small notes.</li><li>Your own rooms at the start, if you haven’t met before.</li></ul>
<p>Have a video call first, and go through the <a href="../travel-buddy-safety/">safety checklist</a> together.</p>''',
 [('Is Egypt safe for solo female travelers?', 'Many women visit, but it takes planning. The British government tells women to be careful when traveling alone, above all at night and in taxis, and says most reported assaults were in Red Sea resorts, often by someone the person had already met, such as hotel or tour staff. Don’t let staff into your room when you’re alone.'),
  ('Is Egypt good for solo travelers?', 'Yes, if you plan it. Many people visit Cairo, Luxor and Aswan without trouble, but sellers can be tiring, and women are advised not to take taxis alone. A buddy or a local guide makes it easier.'),
  ('How many days do you need in Egypt?', 'Eight days is enough for Cairo, Luxor and Aswan. Add three or four for the Red Sea.'),
  ('Do I need a visa for Egypt?', 'Most visitors do. Many can buy one on arrival for $30 or apply online before they fly. Check the rule for your own passport.')],
 ('One guide, one car, one empty seat.', 'Find a buddy for Egypt'))),

 dict(day='2027-02-01', group='Free tools for planning together',
  next=['road-trip-gas-split-calculator', 'group-trip-packing-list', 'road-trip-buddy', 'split-trip-costs'],
  mention={
   'road-trip-gas-split-calculator': 'Still choosing the car? See <a href="../rental-car-size-calculator/">what size you need for your people and bags</a>.',
   'group-trip-packing-list': 'Will it all fit? Check <a href="../rental-car-size-calculator/">which rental car holds your bags</a>.',
   'road-trip-buddy': 'Renting together? Work out <a href="../rental-car-size-calculator/">what size car you need</a>.',
   'vacation-with-another-family': 'One minivan or two cars? <a href="../rental-car-size-calculator/">Check the bags before you book</a>.'},
  guide=('rental-car-size-calculator', 'What Size Rental Car for 5, 6, 7 or 8 People? Count Bags Too', 'What size rental car do you need?',
 'A 7-seat minivan is listed for two large bags. See what fits your group.',
 'What size rental car do you need for 5, 6, 7 or 8 people and their bags? Put in your numbers, see what fits, and compare one big car with two smaller ones.',
 'road', '''
<p class="lead">A minivan has seven seats. Avis and Budget both list it for two large bags and three small ones. So seven people fit, and then somebody’s holding a suitcase. Put in your people and your bags before you book.</p>''' + CAR_TOOL + '''
<p>This uses the numbers <a href="https://www.avis.com/en/cars/vehicles/us" rel="noopener">Avis</a> and <a href="https://www.budget.com/en/cars/vehicles/us" rel="noopener">Budget</a> give for their US cars, read on January 1, 2027. They’re the same at both. You book a class and not a model, so you may get a different car. If it’s tight, ask the desk before you pay.</p>
<h2>The quick answer</h2>''' + GLANCE + '''
<p>A small bag is a carry-on or a soft weekend bag. That one change, from large to small, is often the difference between one car and two.</p>
<h2>Every size, with its bags</h2>''' + CAR_TABLE + '''
<h2>What the numbers don’t tell you</h2>
<ul><li><strong>Empty seats are space.</strong> The companies don’t say if their bag numbers are with every seat taken. With four people in a seven-seater, fold the back row down and you’ll get more in.</li><li><strong>A bigger van isn’t a bigger trunk.</strong> The 15-seat van is listed for one large bag and one small one. It’s all seats.</li><li><strong>Soft bags squash.</strong> Hard suitcases don’t, and two of them can waste a whole trunk.</li><li><strong>The back row is small.</strong> Put the shortest people there, and swap at every stop.</li></ul>
<h2>One big car or two smaller ones?</h2>
<ul><li><strong>One is better</strong> when you’re all going to the same place, parking costs money, or only one or two of you want to drive.</li><li><strong>Two is better</strong> when people arrive on different flights, when half of you will want to go home early, or when everybody packed like it’s a month.</li><li><strong>Two cars means at least two drivers,</strong> and nobody gets a day off from it. Agree on who before you pay.</li><li><strong>Count the gas as well.</strong> Budget lists its minivan at 16 to 21 miles a gallon and its Camry at 22 to 30. The <a href="../road-trip-gas-split-calculator/">gas calculator</a> does the rest.</li></ul>
<h2>Before you book</h2>
<ol><li>Ask everyone how many bags they’re bringing, and how big. Don’t guess.</li><li>Choose the class that fits the bags, then check it has the seats.</li><li>Look up the company’s rules on age, extra drivers and child seats. Big vans often have rules of their own.</li><li>Put the cost in the <a href="../split-trip-costs/">cost splitter</a>, so the person with the credit card isn’t left with the bill.</li></ol>''',
 [('What size rental car do I need for 6 people?', 'You need seven seats: a seven-seat SUV or a minivan. Avis and Budget list the minivan for two large bags and three small ones. With a small bag each, go for a premium SUV, or take two cars.'),
  ('Can 7 people and luggage fit in a minivan?', 'Seven people, yes. Seven suitcases, no. Avis and Budget list a minivan for two large bags and three small ones, so for a small bag each you need a premium SUV or a second car.'),
  ('What size rental car do I need for 5 people?', 'A full-size car has five seats and is listed for two large bags and two small ones. If all five of you have a bag, take a minivan.'),
  ('Is it cheaper to rent one minivan or two cars?', 'It depends on the week and the place, so get both prices. Two cars can cost less to rent, but you pay for parking and gas twice. Put your quotes in the calculator above to see the price for each person.')],
 ('Got a spare seat? Somebody’s going your way.', 'Find a road trip buddy free'))),

 dict(day='2027-01-23', group='Where to go',
  next=['travel-buddy-for-costa-rica', 'travel-buddy-for-peru', 'travel-buddy-safety', 'girls-trip-ideas'],
  mention={
   'travel-buddy-for-costa-rica': 'Rather have cities and tacos? See <a href="../travel-buddy-for-mexico/">a travel buddy for Mexico</a>.',
   'solo-spring-break': 'Thinking of Cancún? Read <a href="../travel-buddy-for-mexico/">finding a travel buddy for Mexico</a> before you book.',
   'find-a-backpacking-buddy': 'Starting in Mexico City? Here’s <a href="../travel-buddy-for-mexico/">a travel buddy for Mexico</a>.'},
  guide=('travel-buddy-for-mexico', 'Find a Travel Buddy for Mexico: City, Oaxaca or Yucatán', 'Find a travel buddy for Mexico',
 'Two easy routes, Day of the Dead dates, sensible safety, and a post to copy.',
 'Find a travel buddy for Mexico: Mexico City and Oaxaca, or the Yucatán by bus, Day of the Dead dates for 2027, how to get around safely, and a post to copy.',
 'city', '''
<p class="lead">A taco stand is the best place in the world to eat alone. But mole for one is a waste, the driver to the ruins costs the same for four, and somebody has to hold the table while you get the salsa.</p>
<h2>Write your post</h2>''' + post('Mexico', 'November', 'nine days', 'Mexico City, Oaxaca, markets, one cooking class, a lot of tacos', 'an all-inclusive or bars until four every night') + '''
<h2>Two routes that are easy to share</h2>
<p><strong>City and south, nine days.</strong> Mexico City for four nights: museums, Coyoacán, the pyramids at Teotihuacan. Then fly or take a first-class bus to Oaxaca for five: food, markets, villages that weave and carve, and Monte Albán above the town.</p>
<p><strong>The Yucatán, eight days.</strong> Mérida, Valladolid, Chichén Itzá first thing in the morning, swimming in cenotes, then a few nights by the sea. Distances are short, and there are good buses and a train.</p>
<p>Don’t try to do both in a week. Mexico is about eight times the size of the United Kingdom.</p>
<h2>What company saves you</h2>
<ul><li><strong>Day trips.</strong> A driver for the ruins or the mezcal villages is priced by the car.</li><li><strong>Dinner.</strong> Two people can order four things.</li><li><strong>Getting home at night.</strong> One ride, two people, and someone who notices if you’re not back.</li></ul>
<h2>Getting around safely</h2>
<p>Millions of people have a wonderful time in Mexico, and some parts of the country are dangerous. Both are true. Read your government’s advice for the exact states on your route. The British government’s <a href="https://www.gov.uk/foreign-travel-advice/mexico/regional-risks" rel="noopener">list of regions</a> names the ones to avoid. From <a href="https://www.gov.uk/foreign-travel-advice/mexico/safety-and-security" rel="noopener">the same advice</a>:</p>
<ul><li>Travel by day. Choose first-class buses that use the toll roads.</li><li>Don’t hail taxis in the street. Take one from an official rank, or ask your hotel to call one. At the airport, use the prepaid desk.</li><li>Use cash machines inside shops or malls, in daylight.</li><li>Don’t leave a drink on the table. Some have been spiked, and some alcohol has contained methanol.</li><li>Be careful after dark in the centers of Cancún, Tulum and Playa del Carmen. Stay on the busy streets.</li></ul>
<h2>When to go in 2027</h2>
<ul><li><strong>November to April</strong> is drier, and the busiest by the sea.</li><li><strong>Day of the Dead</strong> is November 1 and 2, a Monday and Tuesday in 2027. Oaxaca is one of the most loved places to see it, so book months ahead. You’ll be a guest at something that matters to families: ask before you take photos in a cemetery.</li><li><strong>June to October</strong> is wetter and cheaper. It’s hurricane season on both coasts.</li></ul>
<h2>Getting in</h2>
<p>Americans, Canadians and most Europeans don’t need a visa for a vacation. <a href="https://www.gov.uk/foreign-travel-advice/mexico/entry-requirements" rel="noopener">Your stamp shows how many days you can stay</a>, so look at it before you walk away, and don’t assume you both got the same. If you go through an e-gate, keep the printed ticket, because you’ll need it to leave. Cancún, Tulum and Playa del Carmen are in Quintana Roo, which charges visitors an entry tax. Keep the proof that you paid, for the airport. Flying through the US? You may each need an ESTA or a visa for that as well.</p>
<h2>What to agree on</h2>
<ul><li>Street food from day one, or not until day three.</li><li>Ruins at eight in the morning. It’s cooler, and it’s quiet.</li><li>How late, how often, and how you’ll both get back.</li><li>Cash. Keep a shared purse for buses, tips and snacks, and use the <a href="../split-trip-costs/">cost splitter</a> for the rest.</li></ul>
<p>Never met? Have a video call, book your own rooms for the first nights, and read the <a href="../travel-buddy-safety/">safety checklist</a>.</p>
<h2 id="women">Is Mexico safe for solo female travelers?</h2>
<p>It depends a lot on where, and on how you get around. Check your government’s map of states first. <a href="https://www.gov.uk/foreign-travel-advice/mexico/safety-and-security" rel="noopener">The British government</a> says sexual offenses have been reported in tourist areas, even close to hotels, and that women alone have been harassed and robbed on public transport.</p>
<ul><li><strong>Get taxis from an official rank (a “sitio”)</strong> or have the hotel call one. At the airport, use the prepaid desk.</li><li><strong>For long distances, take a first-class bus</strong> on the toll road, by day.</li><li><strong>Take care after dark,</strong> even on the short walk back to the hotel.</li></ul>''',
 [('Is Mexico safe for solo female travelers?', 'It depends on the area, so start with your government’s advice for each state. The British government says offenses have been reported in tourist areas, and warns women alone about public transport. Use official taxi ranks, first-class buses by day, and take care after dark.'),
  ('Is Mexico safe to visit with someone you met online?', 'Treat them as two questions. Check your government’s advice for each state you’ll visit, and check the person with a video call, a public first meeting and your own room.'),
  ('When is Day of the Dead in 2027?', 'November 1 and 2, a Monday and a Tuesday. Many places have events in the days before as well. Book Oaxaca and Mexico City months ahead.'),
  ('How many days do you need in Mexico?', 'Eight or nine for one area, such as Mexico City and Oaxaca, or the Yucatán. Give yourself two weeks or more to join them up.')],
 ('Two people can order four things.', 'Find a buddy for Mexico'))),

 dict(day='2027-01-24', group='Where to go',
  next=['find-a-hiking-buddy', 'road-trip-buddy', 'travel-buddy-for-the-usa', 'parks-canada-reservation-dates'],
  mention={
   'find-a-hiking-buddy': 'Dreaming of the Rockies? See <a href="../travel-buddy-for-canada/">a travel buddy for Canada</a>.',
   'travel-buddy-for-new-zealand': 'Like mountains and lakes? Try <a href="../travel-buddy-for-canada/">Canada</a> too.',
   'travel-buddy-for-iceland': 'Rather have bears than geysers? See <a href="../travel-buddy-for-canada/">finding a buddy for Canada</a>.'},
  guide=('travel-buddy-for-canada', 'Find a Travel Buddy for Canada: Banff, Jasper and Costs', 'Find a travel buddy for Canada',
 'An eight-day Rockies route, who pays at the parks in 2027, and a post to copy.',
 'Find a travel buddy for Canada: an eight-day route through Banff and Jasper, sharing a car and one park fee, who gets in free in 2027, and a post to copy.',
 'mountains', '''
<p class="lead">The road from Banff to Jasper has glaciers on both sides and nowhere much to stop for lunch. It’s better with somebody to drive, somebody to look, and somebody who remembered sandwiches.</p>
<h2>Write your post</h2>''' + post('Banff and Jasper', 'September', 'eight days', 'the Icefields Parkway, two proper hikes, a lake at sunrise', 'skiing, luxury lodges or driving after dark') + '''
<h2>Eight days that are easy to share</h2>
<ol><li><strong>Calgary, one night.</strong> Most people fly here. Meet, look at each other’s licenses, and pick up the car.</li><li><strong>Banff or Canmore, three nights.</strong> Canmore is a short drive outside the park and often cheaper.</li><li><strong>Lake Louise, one night.</strong> Go early or go late.</li><li><strong>Jasper, two nights.</strong> Take a whole day for the Icefields Parkway on the way. It’s about 145 miles, and you’ll stop twenty times.</li><li><strong>Back to Calgary, one night.</strong></li></ol>
<h2>Who pays at the parks in 2027?</h2>
<p>Older guides may tell you that Canada’s national parks are free in summer. In 2027 that’s only for Canadian citizens and permanent residents, from June 18 to September 6. <a href="https://parks.canada.ca/voyage-travel/admission" rel="noopener">Parks Canada says</a> visitors from abroad pay the normal fee.</p>
<p>That’s where company helps. Banff’s <a href="https://parks.canada.ca/pn-np/ab/banff/visit/tarifs-fees" rel="noopener">listed fees</a> in December 2026 were:</p>
<ul><li><strong>One adult:</strong> 12.25 Canadian dollars a day, or 83.50 for a yearly Discovery Pass.</li><li><strong>A group of up to seven in one vehicle:</strong> 24.50 a day, or 167.50 for the pass.</li></ul>
<p>So two people pay the same either way, and from the third person on it’s free. If you’re staying seven days or more in the parks, the yearly pass costs less than paying by the day.</p>
<h2>You can’t drive to Moraine Lake</h2>
<p>It’s the lake on every poster, and <a href="https://parks.canada.ca/pn-np/ab/banff/visit/parkbus/louise" rel="noopener">its road is closed to private cars</a> all year. You take a Parks Canada shuttle, the local bus or a licensed tour. Shuttle seats have to be reserved. For 2027 they open on April 15 at 8 a.m. Alberta time. In 2026, 40% went on sale that morning for the whole season, and the other 60% came out at 8 a.m. two days before each date. Campsites open earlier: see the <a href="../parks-canada-reservation-dates/">2027 booking mornings</a>. Put one of you in charge of that.</p>
<h2>When to go</h2>
<ul><li><strong>Late June to August:</strong> the trails are open and the rooms are full. Book months ahead.</li><li><strong>September:</strong> cooler, golden and a bit quieter. The best month to share.</li><li><strong>October to May:</strong> winter, more or less. Lovely if you ski, hard work if you wanted turquoise lakes, which stay frozen into about June.</li></ul>
<h2>Bears, honestly</h2>
<p>Another reason not to walk alone. Hike in a group, make noise, and carry bear spray where you can reach it. Parks Canada has <a href="https://parks.canada.ca/pn-np/mtn/ours-bears/securite-safety" rel="noopener">more on bear safety</a>. Buy it there, since you can’t take it on a plane. Agree before you set off that nobody walks ahead with headphones in.</p>
<h2>Getting in</h2>
<p>Most people need either a visa or an electronic permit called an eTA to fly to Canada. Americans with a US passport need neither. Apply only on <a href="https://www.canada.ca/en/immigration-refugees-citizenship/services/visit-canada/eta.html" rel="noopener">the Canadian government’s site</a>, because copies of it charge more. Flying through the US first? Check what each of you needs for that too.</p>
<h2>What to agree on</h2>
<ul><li>How far you’ll walk in a day, in hours and not in kilometers.</li><li>Sunrise or breakfast.</li><li>Hotel, hostel or tent. Campsites book up early as well.</li><li>Who drives, and who pays if there’s a chip in the windscreen.</li></ul>
<p>Not met yet? Have a video call and read the <a href="../travel-buddy-safety/">safety checklist</a> first.</p>''',
 [('Are Canada’s national parks free in 2027?', 'From June 18 to September 6, 2027, for Canadian citizens and permanent residents. Visitors from other countries pay the normal admission. A group of up to seven people in one vehicle shares a single group fee.'),
  ('Do you need a car for Banff?', 'Not for Banff, Lake Louise and Moraine Lake, where buses and shuttles run. For the Icefields Parkway and Jasper a shared car is much easier.'),
  ('How do I find a travel buddy for Canada?', 'Post your dates, your route and how far you like to walk. Have a video call, meet in Calgary in a public place, and take a short walk together before the long drive.')],
 ('Up to seven people, one park fee.', 'Find a buddy for Canada'))),

 dict(day='2027-01-25', group='Where to go',
  next=['road-trip-buddy', 'find-a-hiking-buddy', 'travel-buddy-for-iceland', 'festival-buddy'],
  mention={
   'travel-buddy-for-iceland': 'Similar weather, more whisky: see <a href="../travel-buddy-for-scotland/">a travel buddy for Scotland</a>.',
   'festival-buddy': 'Going to the Edinburgh Fringe? It’s August 6 to 30 in 2027. Here’s <a href="../travel-buddy-for-scotland/">a travel buddy for Scotland</a>.',
   'find-a-hiking-buddy': 'Walking the West Highland Way? See <a href="../travel-buddy-for-scotland/">a travel buddy for Scotland</a>.'},
  guide=('travel-buddy-for-scotland', 'Find a Travel Buddy for Scotland: NC500, Skye and Walks', 'Find a travel buddy for Scotland',
 'Share the drive on the NC500, walk a long trail or do the Fringe together.',
 'Find a travel buddy for Scotland: share a car on the North Coast 500, walk the West Highland Way or do the Edinburgh Fringe, plus 2027 costs and a post to copy.',
 'lake', '''
<p class="lead">Single-track roads, sheep with right of way, and rain that comes in sideways. In Scotland the best seat is the passenger’s, so take turns.</p>
<h2>Write your post</h2>''' + post('the Scottish Highlands', 'May', 'eight days', 'the North Coast 500 by car, empty beaches, short walks, one distillery', 'rushing round it in three days') + '''
<h2>Three trips that suit two to four people</h2>
<ul><li><strong>The North Coast 500, seven to ten days, by car.</strong> A loop of <a href="https://www.northcoast500.com/" rel="noopener">516 miles</a> from Inverness, round the top of the country. The roads are narrow, so two drivers and an early dinner booking make all the difference.</li><li><strong>The West Highland Way, about a week, on foot.</strong> 96 miles from near Glasgow to Fort William. Companies will move your bag for you. You can walk with different people each day and meet the same ones every evening.</li><li><strong>Edinburgh and Skye, six days.</strong> Two in the city, then a car and three or four on the island.</li></ul>
<h2>What company saves you</h2>
<ul><li><strong>The car.</strong> There are few buses in the far north, and a small car costs the same for three as for one. Try the <a href="../road-trip-gas-split-calculator/">gas split calculator</a>.</li><li><strong>The room.</strong> Many guesthouses have only doubles and twins, and charge nearly the full price for one person.</li><li><strong>The concentration.</strong> Someone has to spot the passing places.</li></ul>
<h2>Driving there</h2>
<ul><li>Drive on the left. If neither of you has done it before, start outside a city.</li><li>Passing places are for letting others by, behind you as well as ahead. They’re not for parking or photos.</li><li>Fill up when you see fuel. The next pump may be closed on a Sunday.</li><li>The limit for alcohol is lower than in England, and one drink can put you over. The driver has none, and the distillery will give them a bottle to take away.</li></ul>
<h2>When to go in 2027</h2>
<ul><li><strong>May and early June:</strong> long evenings, often drier, and fewer midges. The best time to share a car.</li><li><strong>July and August:</strong> warmest and busiest, with midges on still evenings in the west. Small flies, big opinions.</li><li><strong>August 6 to 30:</strong> the <a href="https://www.edfringe.com/" rel="noopener">Edinburgh Festival Fringe</a>, its 80th edition. A great place to go alone and find company, if you book a bed by spring.</li><li><strong>September:</strong> quieter, with purple hills at the start.</li></ul>
<h2>Two costs people miss</h2>
<ul><li><strong>The ETA.</strong> Most visitors who don’t need a visa need this online permit. <a href="https://www.gov.uk/eta" rel="noopener">It costs £20</a> each on the official site. Other sites charge more.</li><li><strong>Edinburgh’s visitor levy.</strong> Since July 24, 2026 the city adds <a href="https://www.edinburgh.gov.uk/visitor-levy-summary" rel="noopener">5% to the price of your room</a>, for up to five nights in a row. Check whether your booking includes it.</li></ul>
<h2>What to agree on</h2>
<ul><li>Hours of driving in a day. Three feels like five on those roads.</li><li>What you’ll do when it rains all day. It will, once.</li><li>Camping, hostels or guesthouses. On the north coast in summer, book them all before you go.</li><li>Your own rooms if you haven’t met. Start with the <a href="../travel-buddy-safety/">safety checklist</a>.</li></ul>''',
 [('Can you do the North Coast 500 alone?', 'Yes, and people do. Sharing it means someone can watch the road while the other enjoys the view, and the car and rooms cost each of you about half.'),
  ('How many days do you need for the NC500?', 'Seven to ten. You can drive it faster, but the roads are narrow and slow, and the good parts are the stops.'),
  ('Do I need an ETA for Scotland?', 'Scotland uses the UK rules. Most visitors who don’t need a visa need an ETA, which costs £20 on the official site. British and Irish citizens don’t need one.')],
 ('One narrow road, one empty passenger seat.', 'Find a buddy for Scotland'))),

 dict(day='2027-01-01', group='Free tools for planning together',
  next=['find-a-hiking-buddy', 'find-a-backpacking-buddy', 'road-trip-buddy', 'group-trip-ideas'],
  mention={
   'find-a-hiking-buddy': 'Pick your month and see <a href="../hiking-permit-lottery-dates/">every permit lottery to enter in 2027</a>.',
   'find-a-backpacking-buddy': 'Heading for the Grand Canyon or Zion? Check the <a href="../hiking-permit-lottery-dates/">2027 permit lottery dates</a>.',
   'group-trip-ideas': 'Want a famous trail? You may have to win it. See the <a href="../hiking-permit-lottery-dates/">2027 permit lottery dates</a>.',
   'travel-bucket-list': 'The Wave and Angels Landing need a permit. Here are the <a href="../hiking-permit-lottery-dates/">2027 lottery dates</a>.'},
  guide=('hiking-permit-lottery-dates', '2027 Hiking Permit Lottery Dates: Angels Landing, Half Dome', '2027 hiking permit lottery dates',
 'Pick your month. See which draws to enter, when they close, and who’s in.',
 'When to enter the 2027 permit lotteries for Angels Landing, The Wave, Half Dome, Mount Whitney, the Wonderland Trail, Yosemite and Yellowstone. Plus your odds.',
 'mountains', '''
<p class="lead">Some of the best trails in America start with a form, months before you lace a boot. Pick when you want to go, and see what to enter and when it closes.</p>''' + PERMITS + calendar_links('hiking-permits-2027') + '''
<p><strong>Want it on the fridge?</strong> <a href="../files/hiking-permit-dates-2027.pdf">Print the 2027 dates for 14 places on one page</a>, month by month, with boxes to tick.</p>
<p>Dates come from the National Park Service, the Forest Service, Montana State Parks and Recreation.gov, checked between December 30, 2026 and January 1, 2027. They can change, so open the link before you count on one.</p>
<h2>The dates by month</h2>
<ul><li><strong>January 1 to 20:</strong> Angels Landing, for hikes from March to May.</li><li><strong>January 1 to 31:</strong> The Wave, for May. After that it’s always four months ahead: enter in February for June, in March for July.</li><li><strong>January 16 to February 1:</strong> camping in the Grand Canyon, for trips that start in June. There’s a new draw every month, and the days shift a little. For July it’s February 15 to 28.</li><li><strong>February 1 to 25:</strong> the Subway in Zion, for April to June.</li><li><strong>February 1 to March 1:</strong> Mount Whitney, for the whole season.</li><li><strong>February 15 to March 1:</strong> camping in the Enchantments in Washington, from May 15 to October 31.</li><li><strong>February 10 to March 3:</strong> the early draw for Mount Rainier and the Wonderland Trail, for June to September.</li><li><strong>March 1 to 12:</strong> the early draw for the North Cascades in Washington, from May 14 to October 9.</li><li><strong>March 1 to 20:</strong> the early draw for camping in Yellowstone’s backcountry, from May 15 to October 31.</li><li><strong>March 1 to 31:</strong> Half Dome, for the whole season.</li><li><strong>April 1 to 20:</strong> Angels Landing, for June to August.</li></ul>
<h2>Canada: the mornings to set an alarm for</h2>
<p>Parks Canada’s bookings mostly go to whoever gets through first. Each of these opens at 8 a.m. at the park, and has an <a href="https://parks.canada.ca/voyage-travel/reserve" rel="noopener">official waiting line</a>:</p>
<ul><li><strong>January 18: the West Coast Trail,</strong> for the whole season. That’s 7 a.m. in Seattle.</li><li><strong>January 25: backcountry camping in Banff, Kootenay and Yoho.</strong> 7 a.m. in Denver.</li><li><strong>January 27: backcountry camping in Jasper.</strong> 7 a.m. in Denver.</li><li><strong>March 1 to 22: the Lake O’Hara day bus.</strong> This one is a draw. Another Parks Canada page says it starts on March 2.</li></ul>
<p><strong>Watch the clock.</strong> <a href="https://www2.gov.bc.ca/gov/content/governments/celebrating-british-columbia/daylight-saving-time" rel="noopener">British Columbia</a> and <a href="https://www.alberta.ca/albertas-new-time-system-abt" rel="noopener">Alberta</a> stopped changing theirs in 2026, so this winter they’re an hour ahead of the US states below them. Be on the site half an hour early. At opening, everyone who’s waiting gets a random place, and anyone later goes to the back.</p>
<h2>Havasu Falls: watch for the sale</h2>
<p>The <a href="https://www.havasupaireservations.com/" rel="noopener">Havasupai Tribe</a> sells these permits itself, and it’s a sale, not a draw. We found no 2027 date on its site on January 1. In 2026, people who paid extra could book from January 21 to 31, and everyone else from February 1 at 8 a.m. Arizona time. So look at its site this week, and have your dates ready.</p>
<ul><li><strong>Every booking is three nights.</strong> In 2026 the campground cost <a href="https://help.havasupaireservations.com/hc/en-us/articles/12133761690004-What-are-the-permit-prices-to-visit-Havasupai" rel="noopener">$455 each</a>, and a lodge room for up to four was $2,277.</li><li><strong>Name your stand-ins when you book.</strong> You can add <a href="https://help.havasupaireservations.com/hc/en-us/articles/8809069662228-Things-To-Know-Before-Making-a-Booking" rel="noopener">one or two other leaders</a>, and you can’t add them later. If none of you turns up with ID, nobody gets in.</li><li><strong>Fill your group before you pay.</strong> The tribe bans offering or asking for places in public, on social media or a forum, and can cancel the whole booking for it. So go with people you already know.</li><li><strong>Cancel early or lose it.</strong> You get half back up to 90 days before, and nothing after that.</li></ul>
<h2>Fireflies that flash together: late April</h2>
<p>For about a week, the fireflies at Elkmont in the Great Smoky Mountains all light up at once. You need to win a parking place to see it. The <a href="https://www.nps.gov/grsm/learn/nature/fireflies.htm" rel="noopener">park’s plan for 2027</a>:</p>
<ul><li><strong>Week of April 19:</strong> it announces the nights.</li><li><strong>Week of April 27:</strong> the draw is open. Each entry costs $1, and you choose two nights.</li><li><strong>Early May:</strong> you hear. If you win, it’s another $29 for the car.</li><li><strong>Late May to early June:</strong> eight nights of fireflies.</li></ul>
<p>It’s one place for each car, so fill the seats. Or book a campsite at Elkmont for those nights, and you can walk in without the draw. Congaree, in South Carolina, runs <a href="https://www.nps.gov/cong/learn/nature/synchronous-fireflies-at-congaree.htm" rel="noopener">a smaller draw</a> for its own. In 2026 that was from April 7 to 14. It hadn’t given a 2027 date when we looked.</p>
<h2>Yosemite overnight permits, week by week</h2>
<p>To camp in Yosemite’s backcountry, or start the John Muir Trail there, you need a wilderness permit. There’s a new draw every week, so look for the week you’d start walking. Each one opens on a Sunday at 12:01 a.m. and closes on the Saturday at 11:59 p.m.</p>
<table><thead><tr><th>Start walking</th><th>Enter</th><th>You hear</th></tr></thead><tbody><tr><td>Jun 20 to 26</td><td>Dec 27 to Jan 2</td><td>Jan 4</td></tr><tr><td>Jun 27 to Jul 3</td><td>Jan 3 to 9</td><td>Jan 11</td></tr><tr><td>Jul 4 to 10</td><td>Jan 10 to 16</td><td>Jan 18</td></tr><tr><td>Jul 11 to 17</td><td>Jan 17 to 23</td><td>Jan 25</td></tr><tr><td>Jul 18 to 24</td><td>Jan 24 to 30</td><td>Feb 1</td></tr><tr><td>Jul 25 to 31</td><td>Jan 31 to Feb 6</td><td>Feb 8</td></tr><tr><td>Aug 1 to 7</td><td>Feb 7 to 13</td><td>Feb 15</td></tr><tr><td>Aug 8 to 14</td><td>Feb 14 to 20</td><td>Feb 22</td></tr><tr><td>Aug 15 to 21</td><td>Feb 21 to 27</td><td>Mar 1</td></tr><tr><td>Aug 22 to 28</td><td>Feb 28 to Mar 6</td><td>Mar 8</td></tr><tr><td>Aug 29 to Sep 4</td><td>Mar 7 to 13</td><td>Mar 15</td></tr><tr><td>Sep 5 to 11</td><td>Mar 14 to 20</td><td>Mar 22</td></tr><tr><td>Sep 12 to 18</td><td>Mar 21 to 27</td><td>Mar 29</td></tr><tr><td>Sep 19 to 25</td><td>Mar 28 to Apr 3</td><td>Apr 5</td></tr><tr><td>Sep 26 to Oct 2</td><td>Apr 4 to 10</td><td>Apr 12</td></tr><tr><td>Oct 3 to 9</td><td>Apr 11 to 17</td><td>Apr 19</td></tr><tr><td>Oct 10 to 16</td><td>Apr 18 to 24</td><td>Apr 26</td></tr><tr><td>Oct 17 to 24</td><td>Apr 25 to May 1</td><td>May 3</td></tr></tbody></table>
<p>It costs $10 to enter, and $5 each if you win. You have until that Thursday night to accept. What’s left is released on the Friday at 9 a.m. The dates are from the <a href="https://www.nps.gov/yose/planyourvisit/wildpermitdates.htm" rel="noopener">park’s own table</a>, read on December 31, 2026.</p>
<h2>More to put in your calendar</h2>
<ul><li><strong>Until January 31: four wild rivers.</strong> The draw for running the <a href="https://www.recreation.gov/permits/234625" rel="noopener">Snake River in Hells Canyon</a> without a guide opened on December 1. It’s part of the Four Rivers draw, with the Selway, the Salmon and its Middle Fork.</li><li><strong>Until January 31: the Green and Yampa rivers.</strong> This is the <a href="https://www.recreation.gov/permits/250014" rel="noopener">draw for Dinosaur National Monument</a>, for trips in the busy season. You hear on February 12.</li><li><strong>Until February 15: the Smith River, Montana.</strong> It’s 59 miles, with one place to get on and one to get off. <a href="https://fwp.mt.gov/stateparks/smith-river" rel="noopener">Montana’s draw</a> opened on January 1.</li><li><strong>March: Glacier.</strong> In 2026 the <a href="https://www.nps.gov/glac/planyourvisit/backcountry-reservations.htm" rel="noopener">draws</a> lasted one day each: March 1 for groups of 9 to 12, and March 15 for everyone else. The 2027 dates weren’t out when we looked.</li></ul>
<h2>Book early: no draw for these</h2>
<ul><li><strong>January 11, 8 a.m. Mountain Time: Grand Teton.</strong> This is the one you need for the Teton Crest Trail. <a href="https://www.recreation.gov/permits/4675342" rel="noopener">Nights from May 1 to October 31</a> all open at once, for up to six people. The park has <a href="https://www.nps.gov/grte/planyourvisit/bcres.htm" rel="noopener">building work in 2027</a>: Death Canyon Trailhead is closed until June 19 and may close again after September 8, and Taggart Lake Trailhead all summer.</li><li><strong>March 1, 8 a.m. Mountain Time: Rocky Mountain.</strong> <a href="https://www.nps.gov/romo/planyourvisit/wild_guide.htm" rel="noopener">Camping places for May to October</a> go to whoever books first, for $36 a trip.</li><li><strong>The 1st of every month, noon Mountain Time: Coyote Buttes South and Paria Canyon.</strong> Both open for the third month ahead, so April opened on January 1 and May opens on February 1. <a href="https://www.recreation.gov/permits/16851" rel="noopener">Coyote Buttes South</a> is near The Wave. You’ll need a 4x4 for most of it, because the roads are deep sand. To sleep in <a href="https://www.recreation.gov/permits/74984" rel="noopener">Paria Canyon</a>, you need the overnight permit.</li><li><strong>The 1st of every month, 7 a.m. Pacific Time: Mount St. Helens.</strong> You need a <a href="https://www.recreation.gov/permits/4675309" rel="noopener">climbing permit</a> from April to October, and each month goes on sale on the 1st of the month before. So April opens on March 1. It’s $20 each, plus $6 for the booking.</li><li><strong>Every day, 7 a.m. Pacific Time: Sequoia and Kings Canyon.</strong> This is the one for the Rae Lakes Loop. Places open <a href="https://www.nps.gov/seki/planyourvisit/wilderness_permits.htm" rel="noopener">up to six months ahead</a>, one day at a time, for trips from May 28 to September 25. It’s $15 a trip, plus $5 each.</li><li><strong>April 15, 7 a.m. Pacific Time: Olympic, Washington.</strong> Wilderness camping for <a href="https://www.nps.gov/olym/planyourvisit/wilderness-reservations.htm" rel="noopener">May 15 to October 15</a> opens all at once. The park’s page doesn’t name the year, so check it in early April. It’s $8 a night for each adult, plus $6 for the booking.</li></ul>
<h2>What are your chances?</h2>
<ul><li><strong>Half Dome: about one in five.</strong> In 2024, <a href="https://www.nps.gov/yose/planyourvisit/hdpermitsapps.htm" rel="noopener">22% of the 35,289 entries</a> in the main draw won something. In the daily draw it was 22% on weekdays and 14% at weekends.</li><li><strong>Angels Landing: about one in two.</strong> That’s the <a href="https://www.nps.gov/zion/learn/news/zion-national-park-marks-two-years-of-the-angels-landing-pilot-permit-program.htm" rel="noopener">park’s average for its first two years</a>. It ran from 8% on the Sunday of Memorial Day weekend to 100% on some days in the middle of the week.</li></ul>
<h2>What it costs, and when you’ll hear</h2>
<p>You pay a small fee to enter, and you don’t get it back. If you win, there’s usually a fee for each person too. Here’s what four friends would pay if they win:</p>
<ul><li><strong><a href="https://www.nps.gov/zion/planyourvisit/angels-landing-hiking-permits.htm" rel="noopener">Angels Landing</a>: $18.</strong> That’s $6 to enter and $3 each. You hear on January 25 for spring, April 25 for summer and July 25 for fall. Don’t pick April 19 to 22: the trail is being repaired, and there are no permits for those days.</li><li><strong><a href="https://www.nps.gov/yose/planyourvisit/hdpermits.htm" rel="noopener">Half Dome</a>: $50.</strong> $10 to enter and $10 each. You hear in the middle of April. If you cancel by the night before, you get the $10 each back.</li><li><strong><a href="https://www.recreation.gov/permits/445860" rel="noopener">Mount Whitney</a>: $66.</strong> $6 for the booking and $15 each. You hear on March 15, and you have to accept and pay by April 21 or you lose it.</li><li><strong><a href="https://www.nps.gov/grca/planyourvisit/backcountry-permit.htm" rel="noopener">Three nights in the Grand Canyon</a>, below the rim: $190.</strong> $10 to enter, then $15 each a night. You hear the day after the draw closes. That wins you a time to book, so have your route ready. Bright Angel and Cottonwood campgrounds were closed until further notice when we looked, so check <a href="https://www.recreation.gov/permits/4675337" rel="noopener">what’s open</a> first.</li><li><strong><a href="https://www.recreation.gov/permits/274309" rel="noopener">The Wave</a>: $34.</strong> $6 to enter and $7 each. You hear on the first of the next month, and you have to pay by the 15th.</li><li><strong><a href="https://www.nps.gov/zion/planyourvisit/thesubway.htm" rel="noopener">The Subway</a>: $46.</strong> $6 to enter and $10 each. You hear on the 27th of the month you entered, and you have two weeks to claim it.</li><li><strong><a href="https://www.recreation.gov/permits/233273" rel="noopener">The Enchantments</a>: $6 to enter, then $5 each a day.</strong> You hear on March 15, and you have to accept and pay by March 31.</li></ul>
<p>Park entry is extra. One person usually pays for everyone, so agree on it first and put it in the <a href="../split-trip-costs/">trip cost splitter</a>.</p>
<h2>Decide who’s coming first</h2>
<p>One entry usually covers a small group, and you have to say how many you are. Win for two and you can’t bring a third. Win for six and you’ve taken places from somebody else. So get a real yes, with dates, before anyone fills in the form.</p>
<ul><li><strong>Read the rule on names.</strong> For Half Dome and The Wave, being on a friend’s entry as the second leader uses up your turn. Two entries with the same name on them can both be thrown out. Mount Whitney is stricter: one entry for the whole group, or you can all be turned down.</li><li><strong>Name a second leader.</strong> Where the form lets you, do. If the main person gets the flu, a permit with one name on it may be useless.</li><li><strong>Agree on what happens if you lose.</strong> Same dates, different trail is the usual answer.</li></ul>
<h2>How to improve your chances</h2>
<ul><li><strong>Offer more dates.</strong> Fill in every choice you’re allowed: three dates for The Wave, four for the Subway, up to ten extra for Mount Whitney.</li><li><strong>Go on a Tuesday.</strong> Everybody asks for Saturday.</li><li><strong>Keep the group small.</strong> There has to be room for all of you on the same day.</li><li><strong>Don’t rush.</strong> In these draws, entering in the first minute gives you no better chance than entering on the last day.</li></ul>
<h2>The big one: rafting the Grand Canyon yourselves</h2>
<p>Each February the park holds a draw for private river trips in the following year. The trips last 12 to 25 days, so this is one for a group of friends with patient bosses. The draw for 2027 is over, but dates people give back are offered again in smaller draws. The <a href="https://www.nps.gov/grca/learn/news/noncommercial-river-lottery-announced-2027.htm" rel="noopener">park suggests</a> making an account now, so you hear about those and about the next February draw by email.</p>
<h2>If you don’t win</h2>
<p>Angels Landing, Half Dome, the Subway and The Wave all hold daily draws in the season. If you’re already nearby with a free day, enter. Zion lets you walk up to Scout Lookout with no permit, and it’s most of the view with none of the chains.</p>
<h2>If you win and your friends can’t go</h2>
<p>Look for someone who’s done something like it before, and do an easier walk together first. Check that the permit allows a change to your group. The Wave lets you swap a friend up to 30 days before, but never the people who hold the permit. Here’s <a href="../find-a-hiking-buddy/">how to find a hiking buddy</a>, with five questions to ask.</p>''',
 [('When can you get Wonderland Trail permits for 2027?', 'Mount Rainier’s early draw runs from February 10 at 7 a.m. to March 3 at 7 p.m., Pacific Time. Winners book from March 21. What’s left goes on sale on April 25 at 7 a.m.'),
  ('When do Teton Crest Trail permits open for 2027?', 'On January 11 at 8 a.m. Mountain Time, on Recreation.gov, for nights from May 1 to October 31. There’s no draw. Whoever books first gets the site.'),
  ('When is the 2027 Smoky Mountains firefly lottery?', 'The park plans to open it in the week of April 27, 2027, after announcing the nights in the week of April 19. It costs $1 to enter and $29 more if you win, and you hear in early May.'),
  ('When do Havasu Falls permits go on sale for 2027?', 'The Havasupai Tribe hadn’t announced it on its website when we looked on January 1, 2027. In 2026 there was an early sale with an extra fee from January 21 to 31, and the main sale began on February 1 at 8 a.m. Arizona time.'),
  ('When do West Coast Trail reservations open for 2027?', 'On Monday, January 18, at 8 a.m. British Columbia time. That’s 7 a.m. in Seattle and 10 a.m. in New York, because BC no longer changes its clocks.'),
  ('What are the odds of winning the Half Dome lottery?', 'In 2024, 22% of entries in the main draw won, and 19% in the daily draw. Weekdays were better than weekends.'),
  ('When does the Angels Landing lottery open for 2027?', 'For hikes from March 1 to May 31, it opens on January 1 at 8 a.m. Mountain Time and closes on January 20. Later seasons open on April 1, July 1 and October 1.'),
  ('When is the Mount Whitney lottery?', 'You can enter from February 1 to March 1. Results are posted on March 15, and dates nobody claimed open on April 22.'),
  ('When is the Enchantments permit lottery in 2027?', 'From February 15 at 7 a.m. to March 1 at 11:59 p.m., Pacific Time. Results come out on March 15, and you have until March 31 to accept. It’s for camping overnight between May 15 and October 31.'),
  ('How far ahead do you apply for The Wave?', 'Four months. Enter at any time in January for a permit in May. The draw is on the first of the next month. There’s also a daily draw for people already in the area.'),
  ('Can friends each enter the same lottery?', 'Often yes, but one person usually can’t be on two entries. Mount Whitney allows only one entry for each group. Read the rules for that trail before you name a second leader.')],
 ('Got a permit and an empty place?', 'Find a hiking buddy free'))),

 dict(day='2027-01-26', group='Where to go',
  next=['travel-buddy-safety', 'solo-travel-groups-for-women', 'travel-buddy-for-thailand', 'find-a-backpacking-buddy'],
  mention={
   'solo-travel-groups-for-women': 'Thinking about India? See <a href="../travel-buddy-for-india/">how to find a travel buddy for India</a>.',
   'travel-buddy-for-thailand': 'Want something louder? Here’s <a href="../travel-buddy-for-india/">a travel buddy for India</a>.',
   'find-a-backpacking-buddy': 'For the overnight trains, see <a href="../travel-buddy-for-india/">finding a buddy for India</a>.',
   'travel-buddy-for-morocco': 'If you love the markets, look at <a href="../travel-buddy-for-india/">India</a> next.'},
  guide=('travel-buddy-for-india', 'Find a Travel Buddy for India: Route, Trains and Safety', 'Find a travel buddy for India',
 'A two-week route to share, how the trains work, and honest advice on safety.',
 'Find a travel buddy for India: a two-week route through Delhi, Agra and Rajasthan, sharing drivers and trains, 2027 festival dates and honest safety advice.',
 'dunes', '''
<p class="lead">India is wonderful and a lot, often in the same minute. With two of you, one can argue about the fare while the other guards the bags and finds the tea.</p>
<h2>Write your post</h2>''' + post('Delhi, Agra and Rajasthan', 'November', 'two weeks', 'forts, food, slow mornings, one night in the desert', 'rushing to a new city every day') + '''
<h2>Two weeks that are easy to share</h2>
<ol><li><strong>Delhi, two nights.</strong> Land, sleep, and do one thing. The city can wait until you’ve had breakfast.</li><li><strong>Agra, one night.</strong> See the Taj Mahal when it opens in the morning. It’s closed on Fridays, so plan around that.</li><li><strong>Jaipur, three nights.</strong> Forts, block-printed cloth and rooftop dinners.</li><li><strong>Pushkar or Bundi, two nights.</strong> Somewhere small, to get your breath back.</li><li><strong>Udaipur, three nights.</strong> Lakes and quiet lanes.</li><li><strong>Jodhpur, two nights,</strong> then a flight back to Delhi.</li></ol>
<p>Not your India? In Kerala you’d share a boat on the backwaters, and in Ladakh a jeep over the passes. Say which one you mean in the first line, because they’re completely different trips.</p>
<h2>What’s worth sharing</h2>
<ul><li><strong>A car with a driver.</strong> The usual way around Rajasthan, and priced for the car. Three people pay a third each.</li><li><strong>Train tickets.</strong> Good trains sell out weeks ahead. Book as soon as you’ve agreed on dates, and ask for berths together. Air-conditioned classes are the easy choice for a first night train.</li><li><strong>Rooms.</strong> Old mansions turned into hotels often have big family rooms. Two people in one is a bargain.</li><li><strong>Guides.</strong> Pay for one at the big forts, and split it.</li><li><strong>Dinner.</strong> Four people can order eight things.</li></ul>
<h2>Safety, honestly</h2>
<p>Most visits go well, and people are often very kind. Women also get stared at, followed and harassed, and there have been serious attacks on Indian and foreign women. The <a href="https://www.gov.uk/foreign-travel-advice/india/safety-and-security" rel="noopener">British government’s advice</a> says so plainly and is worth reading before you decide. Company helps, if it’s the right company.</p>
<ul><li>Arrive in daylight, or book the hotel’s own pickup for the first night.</li><li>Use app taxis, and share the trip with each other and with someone at home.</li><li>Don’t take unlit streets or empty beaches, even as two.</li><li>Save 112, the national emergency number.</li><li><strong>Check your buddy as carefully as the place.</strong> Don’t choose somebody because you’re nervous. Have a video call, book your own room, and use the <a href="../travel-buddy-safety/">safety checklist</a>. Some women prefer <a href="../solo-travel-groups-for-women/">a women’s group</a> for a first trip.</li></ul>
<h2>Scams you’ll meet by day two</h2>
<p>“Your hotel has burned down.” “The ticket office is closed today, come with me.” “My cousin has a shop.” Smile, keep walking, and check with your hotel by phone. It’s much easier with someone beside you to say “hm”.</p>
<h2>When to go</h2>
<ul><li><strong>October to March:</strong> dry and pleasant in the north and in Rajasthan. December and January nights are colder than you’d think, and fog in Delhi delays trains and flights.</li><li><strong>April to June:</strong> very hot.</li><li><strong>June to September:</strong> the monsoon in most of the country. Ladakh is at its best.</li><li><strong>Holi, March 22 or 23, 2027,</strong> depending on the state, with bonfires the night before. Ask your hotel which day it is there. Colored powder everywhere. Go with a group you trust or to a hotel’s own party, because street crowds can get rough, most of all for women.</li><li><strong>Diwali, October 29, 2027.</strong> Lamps, sweets and fireworks. Trains and rooms fill up early.</li></ul>
<h2>Visa and health</h2>
<p>Most visitors need a visa before they fly. Tourists from many countries can apply online, for 30 days, one year or five years. Use only <a href="https://indianvisaonline.gov.in/evisa/tvoa.html" rel="noopener">the Indian government’s site</a>, because there are many copies of it. You’ll each also <a href="https://www.gov.uk/foreign-travel-advice/india/entry-requirements" rel="noopener">fill in an online arrival card</a> in the three days before you land. It isn’t a visa, so you need both. See a travel clinic a couple of months before. Bring something for an upset stomach, and drink water you know is safe. You’ll each be grateful to the other one at least once.</p>
<h2>What to agree on</h2>
<ul><li>How many days in each place. Three stops in a week is plenty.</li><li>What you do when one of you has had enough. An afternoon in a cool room isn’t giving up.</li><li>Who does the bargaining, and when to stop. Fifty rupees isn’t worth twenty minutes.</li><li>Street food or restaurants, and whether you’re both eating meat.</li></ul>''',
 [('Is India safe for solo female travelers?', 'Many women travel there alone and love it, and harassment is common. Plan your arrival, use app taxis, stay somewhere well reviewed by women, and read your government’s advice. For a first trip, a good companion or a women’s group makes it easier.'),
  ('How do I find a travel buddy for India?', 'Post your dates, your route and your pace. Have a video call, book separate rooms at first, and meet at your hotel in Delhi or in another public place in daylight.'),
  ('How long do you need for the Golden Triangle?', 'Delhi, Agra and Jaipur take five to seven days without rushing. Two weeks gives you time for more of Rajasthan.')],
 ('Two of you, one driver, eight dishes.', 'Find a buddy for India'))),

 dict(day='2027-01-27', group='Company for one kind of trip',
  next=['festival-buddy', 'travel-buddy-safety', 'road-trip-buddy', 'make-friends-while-traveling'],
  mention={
   'festival-buddy': 'One night and not a whole weekend? See <a href="../find-a-concert-buddy/">how to find a concert buddy</a>.',
   'no-one-to-travel-with': 'Only need company for one night? Here’s <a href="../find-a-concert-buddy/">how to find someone to go to a concert with</a>.',
   'make-friends-while-traveling': 'A gig is an easy first plan. See <a href="../find-a-concert-buddy/">finding a concert buddy</a>.',
   'solo-travel-tips': 'Got tickets and nobody to go with? Try <a href="../find-a-concert-buddy/">finding a concert buddy</a>.'},
  guide=('find-a-concert-buddy', 'Find a Concert Buddy: Someone to Go to a Concert With', 'Find someone to go to a concert with',
 'Got two tickets, or just one? Where to ask, what to say, and how to meet safely.',
 'How to find a concert buddy when nobody you know is free: where to ask, a post to copy, passing on a spare ticket safely, and what to do if you go alone.',
 'festival', '''
<p class="lead">You bought two tickets because surely someone would come. It’s now three weeks away, and your best offer is “who are they again?” Around you in that room will be hundreds of people who know every word. You need one of them, slightly earlier.</p>
<h2>Write your post</h2>''' + post('Chicago', 'June', 'one night', 'the Saturday show on the 12th, the support act, singing badly, food afterwards', 'standing at the very front, or getting very drunk') + '''
<h2>Where to ask</h2>
<ul><li><strong>The artist’s fan groups.</strong> Look for a thread for your date, or start one: “Going alone on the 12th, who else?” You’ll be surprised.</li><li><strong>Your own wider circle.</strong> Post one line where coworkers, cousins and old classmates will see it. Someone you haven’t spoken to since school knows every B-side.</li><li><strong><a href="https://apps.apple.com/us/app/radiate-festivals-edm-events/id939284774" rel="noopener">Radiate</a>,</strong> if it’s dance music. It’s a free app that shows who else is going.</li><li><strong>The venue’s event page.</strong> The comments are full of people selling tickets, and also of people going on their own.</li><li><strong>Local meetup groups for live music.</strong> Good if you go often, because you’ll see the same people again.</li><li><strong>A travel buddy app,</strong> if the show’s in another city. Post the date and what you’d share: the drive, the room or just the evening.</li></ul>
<h2>Say these four things</h2>
<ol><li>The artist, the date and the city.</li><li>Whether you’ve got a spare ticket, or they need their own.</li><li>Seated or standing, and where you like to be.</li><li>What happens after: straight home, or food and an argument about the set list.</li></ol>
<h2>If you’ve got a spare ticket</h2>
<ul><li><strong>Say the price, and make it what you paid.</strong> A free ticket brings strange messages. A fair one brings fans.</li><li><strong>Pass it on through the ticket company.</strong> On Ticketmaster, <a href="https://help.ticketmaster.com/hc/en-us/articles/9786975926673-What-is-Ticket-Transfer" rel="noopener">you send it from your account</a> to theirs. <a href="https://help.ticketmaster.com/hc/en-us/articles/40903015045905-Why-can-t-I-transfer-my-tickets" rel="noopener">The organizer decides</a> whether and when you can do it, so check before you promise it to anyone.</li><li><strong>Get paid before you send it.</strong> In most cases you can’t take a ticket back once they’ve accepted it.</li><li><strong>Or keep both on your phone,</strong> and walk in together. Then neither of you is trusting a stranger with a ticket.</li></ul>
<h2>If someone’s selling to you</h2>
<p>A “fan” with a spare seat and a sad story is the oldest trick there is. Ask for a transfer inside the official app, not a screenshot. Pay in a way that lets you dispute it. If they hurry you, let the ticket go. There’s nearly always official resale, and prices often drop on the day.</p>
<h2>Meeting up</h2>
<ul><li>Talk first. Ten minutes on a call is enough for one evening.</li><li>Meet somewhere busy near the venue, an hour before the doors. If it’s awkward, you’ve still got a concert.</li><li>Agree where you’ll find each other if you split up. “By the bar” is not a place.</li><li>Have your own way home, and charge your phone. Tell a friend who you’re with.</li><li>If you’re traveling for it, book your own room. The <a href="../travel-buddy-safety/">safety checklist</a> covers the rest.</li></ul>
<h2>Or go alone. Really.</h2>
<p>It’s dark, it’s loud, and everybody’s looking the other way. You can stand exactly where you like and leave when you like. Get there for the support act, because that’s when people chat. “Have you seen them before?” is all you need, and in that room it always works.</p>''',
 [('Is it weird to go to a concert alone?', 'No. Plenty of people do it, and once the lights go down nobody can tell. If you’d like to talk to someone, arrive early and chat while you wait.'),
  ('How do I find someone to go to a concert with?', 'Ask in the artist’s fan groups with your exact date, post one line to your wider circle, and use a travel buddy app if the show’s in another city. Say whether you have a spare ticket and what you’re like at a gig.'),
  ('How do I give my spare ticket to somebody else safely?', 'Use the transfer in the ticket company’s own app, after you’ve been paid. Or keep both tickets on your phone and go in together. Never send screenshots.')],
 ('Same band, same night, no company?', 'Find a concert buddy free'))),

 dict(day='2027-01-28', group='Trips for your kind of group',
  next=['guys-trip-ideas', 'group-trip-names', 'collect-money-for-a-group-trip', 'room-split-calculator'],
  mention={
   'guys-trip-ideas': 'Is somebody getting married? Use the <a href="../bachelor-party-cost-calculator/">bachelor party cost calculator</a>.',
   'bachelorette-trip-planning': 'Know who’s planning the other one? Send them the <a href="../bachelor-party-cost-calculator/">bachelor party cost calculator</a>.',
   'split-trip-costs': 'Best man? Work out the number first with the <a href="../bachelor-party-cost-calculator/">bachelor party cost calculator</a>.',
   'group-trip-names': 'If it’s for a wedding, here’s <a href="../bachelor-party-cost-calculator/">what a bachelor party costs each of you</a>.'},
  guide=('bachelor-party-cost-calculator', 'Bachelor Party Cost Calculator: Who Pays for the Groom?', 'Bachelor party cost calculator',
 'What each of you pays with the groom covered, and how to get the money in.',
 'Work out what a bachelor party costs each person, with the groom’s share covered or not. Then copy the message, collect deposits, and plan the weekend.',
 'sunset', '''
<p class="lead">Being best man is one speech and forty text messages about money. Do the number first, send it once, and enjoy the rest. The amounts below are only examples, in any currency.</p>''' + GROOM + '''
<p><strong>Rather use a spreadsheet?</strong> <a href="../files/bachelor-party-budget.xlsx" download>Get the bachelor party budget for Excel and Google Sheets</a>. It splits the groom’s share, keeps track of who’s paid, and has a page for the weekend.</p>
<h2>Who pays for the groom?</h2>
<p>There’s no law. In the US, the group usually covers his room and his share of the big activity, and he pays for his own travel. Three other ways that nobody minds:</p>
<ul><li><strong>Just the night out.</strong> He pays for his bed, and doesn’t open his wallet on Saturday.</li><li><strong>One round each.</strong> Works for a local night with no hotel.</li><li><strong>He pays his way.</strong> Normal if he’s picked somewhere expensive. Then the group buys him one good dinner.</li></ul>
<p>Tell him which it is. Otherwise he’ll spend the weekend trying to pay for things.</p>
<h2>Get the money before you book</h2>
<p>The best man who puts a house on his own card is an unpaid bank with a hangover. Do it in this order:</p>
<ol><li>Ask the three people who have to be there for their dates. Ignore everybody else for now.</li><li>Send the whole number, with one date to say yes by.</li><li>Collect a deposit from each person. Whoever pays is coming. Whoever says “100% in” and doesn’t pay isn’t.</li><li>Book the house, with the number of people who’ve paid.</li></ol>
<p>Say in the first message <a href="../friend-canceled-trip/">what happens if somebody drops out</a>. The fair version is that the deposit stays in, unless someone takes the place. The <a href="../group-trip-agreement/">group agreement</a> has the wording.</p>
<h2>Ask him these four things</h2>
<ol><li>Who has to be there, and is there anyone who shouldn’t be in the same room?</li><li>What do you really not want? Believe the answer. “Surprise me” isn’t permission for a strip club.</li><li>One big night, or a weekend of doing something?</li><li>Is your father coming? Your brother-in-law? It changes the plan.</li></ol>
<h2>A weekend that works</h2>
<ul><li><strong>Friday:</strong> arrive, eat, one place, bed at a silly but survivable hour.</li><li><strong>Saturday morning:</strong> nothing. Someone makes eggs.</li><li><strong>Saturday afternoon:</strong> the thing. Go-karts, a boat, a round of golf, a game. Book it for two o’clock and not ten.</li><li><strong>Saturday night:</strong> a table booked for all of you, then see.</li><li><strong>Sunday:</strong> one long breakfast, then go home while everybody still likes each other.</li></ul>
<p>Short of ideas? Here are <a href="../guys-trip-ideas/">places to vote on</a>.</p>
<h2>Bring him back in one piece</h2>
<ul><li>Book the rides before the first drink. A van with a driver costs less than you’d think, split by eight.</li><li>Nobody drives. Nobody goes home alone.</li><li>If it’s a boat, a quad bike or a gun range, do it sober and first.</li><li>No photos online until he’s seen them.</li><li>Don’t hold it the night before the wedding. Two weeks to two months ahead is kinder to his face.</li></ul>
<h2>If someone can’t afford it</h2>
<p>Someone can’t, and he won’t say. Offer a cheaper way in with the first message: “Come for Saturday only”, or “there’ll be drinks at home on the 20th as well”. Then he can choose it without explaining himself.</p>''',
 [('Who pays for a bachelor party?', 'There’s no fixed rule. In the US, the group usually splits the groom’s room and main activity, and he pays for his own travel. Agree on it before anyone books.'),
  ('Does the best man pay for the bachelor party?', 'No. The best man organizes it, and the cost is shared by everyone who comes. Collect deposits first, so he isn’t lending money to the whole group.'),
  ('How far in advance should you plan a bachelor party?', 'Four to six months for a weekend away, so people can get the time off and pay in parts. A local night needs about a month.')],
 ('Next trip, no wedding required.', 'Find travelers free'))),
 dict(day='2027-02-11', group='Trips for your kind of group',
  next=['split-costs-couples-and-singles', 'vacation-with-another-family', 'travel-compatibility-quiz', 'group-trip-ideas'],
  mention={
   'vacation-with-another-family': 'No kids coming? Here’s the version for <a href="../vacation-with-another-couple/">two couples sharing a house</a>.',
   'room-split-calculator': 'Just two couples and two bedrooms? <a href="../vacation-with-another-couple/">Name a secret price for the better one</a>.',
   'how-to-travel-with-friends': 'Going as a four? See <a href="../vacation-with-another-couple/">going on vacation with another couple</a>.',
   'split-trip-costs': 'Two couples, one good bedroom? <a href="../vacation-with-another-couple/">Settle it with a secret price</a>.'},
  guide=('vacation-with-another-couple', 'Vacation With Another Couple: Who Gets the Big Bedroom?', 'Going on vacation with another couple',
 'Each couple names a secret price for the better bedroom. We work out who gets it.',
 'Sharing a house with another couple? Each name a secret price for the better bedroom, and see who gets it and what you each pay. Plus what to settle first.',
 'table', '''
<p class="lead">There’s always one good bedroom. Somebody says “honestly, we don’t mind”, and they do. So settle it here. Each couple types a secret number, and you both end up with a deal at least as good as the one you asked for. The names and amounts are only examples.</p>''' + BEDROOM + '''
<h2>Why this is fair</h2>
<p>Say the house costs 1,600. Ana and Ben would pay 300 more to have the good room. Chris and Dee would pay 100 more. Ana and Ben care more, so they get it, and the two rooms end up 200 apart, which is halfway. They pay 900, and Chris and Dee pay 700.</p>
<p>Ana and Ben got the room for less than they were willing to pay. Chris and Dee saved more than the room was worth to them. Nobody had to pretend not to mind.</p>
<p>Put your real number. A high number just to win means paying more for the room than it’s worth to you. And yes, anyone who’s good at math can work out what the other couple said.</p>
<h2>Talk about these before you book</h2>
<ul><li><strong>The budget for a dinner.</strong> Not “nice places”. A number. This is where couples differ most, and it comes up every single night.</li><li><strong>How much time together.</strong> All day, or just the evenings?</li><li><strong>Mornings.</strong> If two of you are up at six and two at ten, don’t wait for each other.</li><li><strong>Who drives,</strong> and who’s allowed to comment on it.</li><li><strong>Cooking.</strong> One couple cooks, the other washes up. Swap the next night.</li><li><strong>Who books.</strong> If it’s always the same person, say thank you, and take the next job.</li></ul>
<p>Each of the four of you can take the <a href="../travel-compatibility-quiz/">travel compatibility quiz</a> and compare. Couples are often surprised by the person they came with.</p>
<h2>Splitting everything else</h2>
<ul><li><strong>The house, the car and the gas:</strong> in half, apart from the bedroom.</li><li><strong>Groceries:</strong> in half. Don’t count the yogurts.</li><li><strong>Restaurants:</strong> in half if you eat and drink about the same. If one couple doesn’t drink, take the wine off first, without being asked.</li><li><strong>Trips and tickets:</strong> each couple pays for what it does.</li></ul>
<p>Keep a list as you go with the <a href="../split-trip-costs/">cost splitter</a>, and pay each other once, at the end. Is a single friend coming as well? Then <a href="../split-costs-couples-and-singles/">halves don’t work, but this does</a>.</p>
<h2>Plan a day apart</h2>
<p>Do it before you go, so it isn’t about anything. “Wednesday we each do our own thing, and meet for dinner.” You’ll have something to talk about, and it’s usually the day everyone remembers kindly.</p>
<h2>When it gets tense</h2>
<ul><li><strong>If the other couple argue,</strong> go for a walk. A long one. Don’t take sides, and don’t bring it up at breakfast.</li><li><strong>If you two argue,</strong> do it in your room or after the trip.</li><li><strong>If one of them is driving you mad,</strong> tell your own partner once, not every night.</li><li><strong>If money’s the problem,</strong> say it early and plainly: “We’d like to eat in tonight.” No reasons needed.</li></ul>
<h2>If they cancel</h2>
<p>You’d be left with a whole house. Before you pay, agree that whoever drops out still pays their half unless someone takes their place. Put it in the <a href="../group-trip-agreement/">group agreement</a>, which takes two minutes. If it’s already happened, here’s <a href="../friend-canceled-trip/">what to do now</a>.</p>
<h2>A first trip that’s hard to ruin</h2>
<p>Go for three nights, not ten. Pick a place with two bathrooms if you can, and two bedrooms that don’t share a wall. Choose somewhere you can walk to dinner, so nobody has to stay sober to drive. If you’re all still talking on Sunday, book the big one.</p>''',
 [('How do two couples split a vacation rental with one better bedroom?', 'Each couple secretly says how much more they’d pay to have the better room. Whoever says more gets it, and the difference between the two rooms is the amount halfway between your numbers.'),
  ('How do couples split costs on a trip together?', 'In half for the house, the car and groceries. Each couple pays for its own activities. Keep a list and settle up once, at the end.'),
  ('How long should a first vacation with another couple be?', 'Three or four nights. It’s long enough to find out if you travel well together, and short enough to laugh about if you don’t.')],
 ('Your four could be a six.', 'Find travelers free'))),
 dict(day='2027-02-12', group='For the car and the group chat',
  next=['airport-meetup-planner', 'road-trip-gas-split-calculator', 'split-trip-costs', 'travel-buddy-safety'],
  mention={
   'split-trip-costs': 'Shared a cab and got out at different places? Use the <a href="../split-taxi-fare/">taxi fare splitter</a>.',
   'road-trip-gas-split-calculator': 'It was a taxi, not your car? Here’s how to <a href="../split-taxi-fare/">split a fare with different stops</a>.',
   'flying-alone-first-time': 'Sharing a ride into town with someone from your flight? <a href="../split-taxi-fare/">Split the fare by stop</a>.',
   'solo-travel-tips': 'Share the airport taxi with someone going your way, and <a href="../split-taxi-fare/">split it fairly</a>.'},
  guide=('split-taxi-fare', 'Split a Taxi or Uber Fare When You Get Out at Different Stops', 'Split a taxi fare with different stops',
 'Say who got out where. See what each person owes, and copy it to the chat.',
 'Shared a taxi or Uber and got out at different stops? Put in the fare and the distance to each stop, and see what each person owes. Free, with no sign-up.',
 'city', '''
<p class="lead">Ana got out after ten minutes. Chris rode to the far side of town. Splitting it three ways is easy, and Ana will think about it all night. This is the fair way. The names and amounts are only examples, in any currency.</p>''' + TAXI + '''
<h2>How it works</h2>
<p>Each stretch of road is shared by whoever’s still in the car. Take a 54 fare with stops at 10, 20 and 30 miles:</p>
<table><thead><tr><th scope="col">Stretch</th><th scope="col">Costs</th><th scope="col">Who shares it</th></tr></thead><tbody><tr><td>Start to mile 10</td><td>18</td><td>All three, 6 each</td></tr><tr><td>Mile 10 to 20</td><td>18</td><td>Ben and Chris, 9 each</td></tr><tr><td>Mile 20 to 30</td><td>18</td><td>Chris alone</td></tr></tbody></table>
<p>So Ana pays 6, Ben pays 15, and Chris pays 33. If all the stops are on the way, everyone pays less than they would alone.</p>
<h2>Does Uber do this for you?</h2>
<p>No. Uber’s <a href="https://www.uber.com/us/en/ride/how-it-works/split-fare/" rel="noopener">Split Fare</a> divides the ride equally between the people who accept, and charges each of them 25 cents. You also have to do it before the ride ends. If you’re all going to the same place, that’s fine. If you’re not, let one person pay, and send them your share from here.</p>
<h2>When equal is better</h2>
<ul><li><strong>You’re all going to the same place.</strong></li><li><strong>The stops are a few minutes apart.</strong> Nobody wants to discuss 80 cents.</li><li><strong>It’s the same people every night.</strong> Take turns paying, and it evens out.</li></ul>
<h2>The awkward cases</h2>
<ul><li><strong>A detour.</strong> If one stop took you out of the way, that person pays for the extra miles. Tick the box.</li><li><strong>A flat airport fare.</strong> It works the same. Put in the flat price and the distances.</li><li><strong>A couple.</strong> Two people took two seats, so they count as two.</li><li><strong>Waiting.</strong> If everyone sat in the car while one person ran in for snacks, that person gets the tip.</li><li><strong>Surge pricing.</strong> Everybody shares it. It was nobody’s fault.</li><li><strong>Huge suitcases.</strong> If you only needed the bigger car because of one person’s skis, they should offer. If they don’t, let it go.</li></ul>
<h2>Sharing with someone you’ve just met</h2>
<p>A shared airport taxi is a cheap way to start a trip. Keep it simple:</p>
<ol><li>Agree on the price and the order of stops before you get in.</li><li>Use a licensed taxi or a ride app. Don’t get in a private car someone offers you in the arrivals hall.</li><li>Send the plate number or the live ride to somebody at home.</li><li>Say the name of a nearby corner, not your hotel, if you’d rather they didn’t know.</li><li>Keep your bag with you, and pay your share before you get out.</li></ol>
<p>The <a href="../travel-buddy-safety/">safety checklist</a> has more. Is your whole group landing at different times? Use the <a href="../airport-meetup-planner/">airport meet-up planner</a> to see who should share a ride.</p>''',
 [('How do you split a taxi fare fairly with different stops?', 'Share each stretch between the people still in the car. The first person out pays only for a part of the first stretch, and the last person pays for the final stretch alone.'),
  ('Can Uber split a fare by distance?', 'No. Uber’s Split Fare divides the cost equally between the riders who accept, and charges each of them 25 cents. To split by distance, one person pays and the others send their share.'),
  ('Who pays the tip in a shared taxi?', 'Everyone. Add it to the fare before you split it, so each person pays a part that matches how far they rode.')],
 ('Same flight, same side of town?', 'Find someone to share with'))),
 dict(day='2027-02-04', group='For the car and the group chat',
  next=['beach-canopy-rules', 'can-you-drink-on-the-beach', 'beach-bonfire-rules', 'dogs-on-the-beach'],
  mention={
   'beach-canopy-rules': 'Want every rule for one town? See <a href="../beach-rules-by-town/">beach rules by town</a>.',
   'can-you-drink-on-the-beach': 'Canopy, fire and dogs too? See <a href="../beach-rules-by-town/">all the rules for your beach</a>.',
   'beach-bonfire-rules': 'Look up your town’s other rules in <a href="../beach-rules-by-town/">beach rules by town</a>.',
   'dogs-on-the-beach': 'Going for the week? Here are <a href="../beach-rules-by-town/">all the rules, town by town</a>.',
   'solo-spring-break': 'Read <a href="../beach-rules-by-town/">your beach’s rules</a> before you pack the cooler.'},
  guide=('beach-rules-by-town', 'Beach Rules by Town: Canopies, Alcohol, Fires and Dogs', 'Beach rules by town',
 f'Pick your beach. See if you can bring the canopy, the cooler, the firewood and the dog.',
 f'Myrtle Beach, Gulf Shores, Hilton Head and {TOWN_COUNT - 3} more: can you bring a canopy, drink, light a fire or take the dog? Every answer links to the official rule.',
 'sunset', f'''
<p class="lead">Eight people, two cars, one canopy, a cooler, a bundle of firewood and a dog. At some beaches all of it’s fine. At others you’d be fined for most of it. Pick yours, and send the answer to whoever’s packing.</p>''' + TOWN_TOOL + f'''
<h2>The rules at all {TOWN_COUNT} beaches</h2>
<p>These come from each town’s, county’s or park’s own rules, or its official visitor site, on January 1, 2027. Press the name of a rule to read the original. Most were written for summer 2026, and towns often change them in spring, so look again before you go. Where we couldn’t find a rule, we say so.</p>''' + TOWN_RULES + '''
<h2>Spring break can be different</h2>
<p>Some towns add rules for those weeks only. Panama City Beach bans alcohol on the sand for all of March. Gulf Shores bans it for about two months. Port Aransas stops it at 6 p.m. Going then? Check <a href="../solo-spring-break/">which colleges are off in your week</a>, too.</p>
<h2>Fine nearly everywhere, and not fine nearly everywhere</h2>
<ul><li><strong>An umbrella on one pole</strong> is the safe choice for shade.</li><li><strong>Glass</strong> is the quickest way to annoy everybody. Bring cans.</li><li><strong>Anything left overnight</strong> is likely to be thrown away.</li><li><strong>Holes.</strong> Fill them in before you leave. People and turtles fall into them.</li><li><strong>The dunes.</strong> Use the path.</li></ul>
<h2>Is your beach missing?</h2>
<p>The single pages cover more places: <a href="../beach-canopy-rules/">canopies</a>, <a href="../can-you-drink-on-the-beach/">alcohol</a>, <a href="../beach-bonfire-rules/">bonfires</a> and <a href="../dogs-on-the-beach/">dogs</a>. If it isn’t there either, search for the town’s name with “beach ordinance”, and open the result that ends in .gov.</p>''',
 [('What are the rules at Myrtle Beach?', 'In summer, umbrellas only, up to 7½ feet across. No alcohol and no fires at any time of year. From May 1 to Labor Day, dogs can come before 10 a.m. and after 5 p.m., on a leash.'),
  ('What can’t you bring to the beach in Gulf Shores?', 'No dogs, fires or grills. Canopies can be up to 7 by 7 feet, and bigger ones only go in a marked area at Gulf Place. Alcohol is banned for spring break, and the city sets the dates each winter.'),
  ('Which of these beaches allow both alcohol and dogs?', 'Assateague Island, on the Maryland side, and Cape Hatteras for beer and wine. Port Aransas and East Beach in Galveston do too, apart from spring break evenings in Port Aransas. Keep the dog on a leash at all of them. Some other towns have a dog beach, so look yours up.')],
 ('Eight people is easier than two.', 'Find travelers free'))),
 STATS,
]
