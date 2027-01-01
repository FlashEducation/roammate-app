from citytax import TABLE as TAX_TABLE
from shares import table as SHARE
from meetups import COUNT as JOIN_COUNT, TABLE as JOIN_TABLE
from say import CALL_TOOL, LINES_TOOL, tour
from ages import COUNT as AGE_COUNT, TABLE as AGE_TABLE
"""More guide pages for build-pages.py: planning tools, kinds of traveler, and destinations.

Each entry: slug, browser title, heading, card text, description, photo, body, questions.
"""

ITINERARY = '''
<form class="tool" id="tool" aria-label="Group trip itinerary builder">
 <div class="pair"><div><label for="start">First day</label><input type="date" id="start"></div><div><label for="days">How many days</label><input type="number" id="days" min="1" max="30" value="5" inputmode="numeric"></div></div>
 <p id="egs" style="margin-top:14px"><label for="eg">Or start from an example</label><select id="eg"><option value="">Choose one</option></select></p>
 <div id="rows"></div>
 <p class="acts"><button type="button" class="btn dark" id="csv">Download for Google Sheets or Excel</button><button type="button" class="btn plain" id="link">Share a link to this plan</button><button type="button" class="btn plain" id="copy">Copy for the group chat</button><button type="button" class="btn plain" id="print">Print</button><button type="button" class="del" id="clear">Start again</button></p>
 <p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),KEY='rm-itinerary';
const cols=[['place','Where'],['plan','The one thing we’re doing'],['stay','Where we sleep'],['who','Who’s booking it']];
const first=()=>({place:'Lisbon',plan:'Arrive, easy dinner near the hotel',stay:'',who:''});let data=[first()];
const d=new Date();d.setDate(d.getDate()+60);const soon=[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');$('start').value=soon;
try{const v=JSON.parse(localStorage.getItem(KEY));if(v&&Array.isArray(v.data)){$('start').value=/^[0-9-]{10}$/.test(v.start)?v.start:'';$('days').value=+v.days||5;data=v.data.slice(0,30).map(r=>Object.fromEntries(cols.map(([k])=>[k,String(r&&r[k]||'')])))}}catch{}
const EG={'City weekend, 3 days':[['Lisbon','Arrive, walk to the river, early dinner','',''],['Lisbon','Old town in the morning, free afternoon, one booked dinner','','Book dinner for the group'],['Lisbon','Long breakfast, last market, airport','','Ask about leaving bags']],
 'Beach week, 7 days':[['Naxos','Arrive in turns, meet for dinner at eight','','Order the supermarket shop'],['Naxos','Beach day, nothing else','',''],['Naxos','Boat trip','','Book the boat'],['Naxos','Free day, dinner together','',''],['Naxos','Village walk, long lunch','','Book the car'],['Naxos','Last beach day, settle the money','','Send round the totals'],['Athens','Ferry and flights','','Buy ferry tickets']],
 'Road trip, 5 days':[['San Francisco','Pick up the car, short first drive','','Rent the car, add the second driver'],['Monterey','Coast road, stop when it’s pretty','','Book two rooms'],['Big Sur','Morning hike, slow afternoon','','Check the road’s open'],['San Luis Obispo','Coast road south, early dinner','','Book somewhere with parking'],['Los Angeles','Longest drive, swap drivers halfway, last dinner','','Fill the tank, return the car']],
 'Cabin weekend, 3 days':[['The cabin','Arrive before dark, easy dinner','','Collect the keys, bring dinner'],['The cabin','Walk or ski, big dinner','','Cook, with two helpers'],['The cabin','Clean up together, lunch on the way home','','Take out the trash']]};
let shared=false,before=null;
const pack=()=>{const n=count(),b=new TextEncoder().encode(JSON.stringify([$('start').value,...Array.from({length:n},(_,i)=>cols.map(([k])=>(data[i]||{})[k]||''))]));let t='';b.forEach(x=>t+=String.fromCharCode(x));return btoa(t).replace(/\\+/g,'-').replace(/\\//g,'_').replace(/=+$/,'')};
const address=()=>location.origin+location.pathname+'#p='+pack();
const open=()=>{const m=/^#p=([\\w-]{8,80000})$/.exec(location.hash);if(!m)return;try{const v=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(m[1].replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0))));if(!Array.isArray(v)||v.length<2)return;$('start').value=/^\\d{4}-\\d\\d-\\d\\d$/.test(v[0])?v[0]:'';data=v.slice(1,31).map(r=>Object.fromEntries(cols.map(([k],i)=>[k,String((Array.isArray(r)&&r[i])||'').slice(0,160)])));$('days').value=data.length;shared=true;$('egs').hidden=true}catch{}};
const save=()=>{$('said').textContent='';if(shared){history.replaceState(null,'',address());return}try{localStorage.setItem(KEY,JSON.stringify({start:$('start').value,days:count(),data}))}catch{}};
const count=()=>Math.min(30,Math.max(1,Math.floor(+$('days').value)||1));
const name=i=>{const [y,m,x]=$('start').value.split('-').map(Number);return y?new Date(y,m-1,x+i).toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'}):'Day '+(i+1)};
function rows(){$('rows').replaceChildren(...Array.from({length:count()},(_,i)=>{data[i]=data[i]||{place:'',plan:'',stay:'',who:''};
 const r=el('fieldset',{className:'day'});r.append(el('legend',{textContent:name(i)}));
 cols.forEach(([k,t])=>{const n=el('input',{value:data[i][k],maxLength:160,placeholder:t,ariaLabel:t+', '+name(i)});n.oninput=()=>{data[i][k]=n.value;save()};r.append(n)});return r}))}
const cell=s=>{s=String(s);if(/^[=+\\-@]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"'};
const sheet=[[],['Who arrives when','Arrives (day, time, flight or train)','Leaves','Needs a ride?'],[],[],[],['Where we’re staying','Address','Check-in and check-out','Booked under'],[],[],['Bookings','Day and time','Booked by','Paid or still to pay'],[],[],['If something goes wrong'],['Local emergency number'],['Nearest hospital'],['Someone at home for each person'],['Who has the insurance details']];
$('csv').onclick=()=>{const lines=[['Day',...cols.map(c=>c[1])],...Array.from({length:count()},(_,i)=>[name(i),...cols.map(([k])=>data[i][k])]),...sheet].map(r=>r.map(cell).join(','));
 const a=el('a',{href:URL.createObjectURL(new Blob(['\\ufeff'+lines.join('\\r\\n')],{type:'text/csv'})),download:'group-trip-itinerary.csv'});document.body.append(a);a.click();a.remove();$('said').textContent='Downloaded. In Google Sheets, choose File, then Import.'};
const text=()=>Array.from({length:count()},(_,i)=>{const r=data[i];return name(i)+': '+([r.place,r.plan,r.stay&&'sleep: '+r.stay,r.who&&'booking: '+r.who].filter(Boolean).join(' · ')||'nothing planned yet')}).join('\\n')+'\\nMade at https://roamsquad.app/group-trip-itinerary-template/';
Object.keys(EG).forEach(k=>$('eg').append(new Option(k)));
$('eg').onchange=()=>{const e=EG[$('eg').value];if(!e)return;before={data:data.map(x=>({...x})),days:$('days').value};data=e.map(x=>Object.fromEntries(cols.map(([k],i)=>[k,x[i]])));$('days').value=e.length;$('eg').value='';rows();save();const u=el('button',{type:'button',className:'del',textContent:'Put mine back'});u.onclick=()=>{data=before.data;$('days').value=before.days;rows();save()};$('said').replaceChildren('Example loaded. Change anything. ',u)};
$('link').onclick=async()=>{const u=address();if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({title:'Our trip plan',text:'Here’s the plan so far. Change it and send it back.',url:u});return}catch(e){if(e.name==='AbortError')return}}
 try{await navigator.clipboard.writeText(u);$('said').textContent='Link copied. Anyone who opens it sees this plan, and can change their copy and send it back.'}catch{const a=el('textarea',{value:u,rows:4,readOnly:true,ariaLabel:'Copy this link'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(text());$('said').textContent='Copied. Paste it into your group chat.'}catch{const a=el('textarea',{value:text(),rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
let sure=0;$('clear').onclick=()=>{if(!sure){sure=1;$('clear').textContent='Clear every day?';setTimeout(()=>{sure=0;$('clear').textContent='Start again'},4000);return}sure=0;$('clear').textContent='Start again';data=[first()];$('start').value=soon;$('days').value=5;if(shared)save();else try{localStorage.removeItem(KEY)}catch{}rows()};
$('print').onclick=()=>window.print();$('start').onchange=$('days').oninput=()=>{rows();save()};$('tool').onsubmit=e=>e.preventDefault();open();rows();if(shared)$('said').textContent='Someone sent you this plan. Change what you like, then share your link to send it back. Your own saved plan is untouched.';addEventListener('hashchange',()=>location.reload());
}
</script>'''

BUDGET = '''
<form class="tool" id="tool" aria-label="Group trip budget calculator">
 <div class="pair"><div><label for="people">People</label><input type="number" id="people" min="1" max="50" value="4" inputmode="numeric"></div><div><label for="nights">Nights</label><input type="number" id="nights" min="1" max="90" value="6" inputmode="numeric"></div></div>
 <h3>Shared by the group</h3><div class="pair" id="shared"></div>
 <h3>Each person pays</h3><div class="pair" id="own"></div>
 <div id="out" role="status"></div>
 <p class="acts"><button type="button" class="btn dark" id="csv">Download for Google Sheets or Excel</button><button type="button" class="btn plain" id="copy">Copy for the group chat</button><button type="button" class="btn plain" id="link">Send it as a link</button><button type="button" class="del" id="clear">Start again</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p);
const shared=[['Places to stay, per night',180,'n'],['Car or van, whole trip',320,''],['Fuel, tolls and parking',90,''],['Groceries and shared extras',120,'']];
const own=[['Flights or trains',250,''],['Food and drinks, per day',45,'d'],['Tickets and activities',110,''],['Insurance',35,'']];
const KEY='rm-budget',val=i=>Math.max(0,+$(i).value||0),whole=(i,m)=>Math.min(m,Math.max(1,Math.floor(+$(i).value)||1));
const put=(box,list,p)=>list.forEach(([t,v],i)=>{const d=el('div');d.append(el('label',{htmlFor:p+i,textContent:t}),el('input',{id:p+i,type:'number',min:0,step:'any',defaultValue:v,inputMode:'decimal'}));$(box).append(d)});
put('shared',shared,'s');put('own',own,'o');
const all=[...$('tool').querySelectorAll('input')];
try{const v=JSON.parse(localStorage.getItem(KEY));if(v)all.forEach(n=>{if(typeof v[n.id]==='string')n.value=v[n.id]})}catch{}
let shared2=false;const m=/^#b=([0-9.,]{3,300})$/.exec(location.hash);if(m){const v=m[1].split(',');if(v.length===all.length){all.forEach((n,i)=>n.value=v[i]);shared2=true}}
const address=()=>location.origin+location.pathname+'#b='+all.map(n=>Math.max(0,+n.value||0)).join(',');
$('link').onclick=async()=>{const u=address();if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({title:'Our trip budget',text:'Here’s what I think it’ll cost. Change anything that looks wrong.',url:u});return}catch(e){if(e.name==='AbortError')return}}
 try{await navigator.clipboard.writeText(u);$('said').textContent='Link copied. Whoever opens it sees these numbers, and can try their own.'}catch{const a=el('textarea',{value:u,rows:3,readOnly:true,ariaLabel:'Copy this link'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
function sum(){const p=whole('people',50),n=whole('nights',90),times=k=>k==='n'?n:k==='d'?n+1:1;
 const lines=[...shared.map(([t,,k],i)=>[t,val('s'+i)*times(k),val('s'+i)*times(k)/p]),...own.map(([t,,k],i)=>[t,val('o'+i)*times(k)*p,val('o'+i)*times(k)])];
 const each=lines.reduce((a,l)=>a+l[2],0),cushion=each*.1;return{p,n,lines,each,cushion}}
const f=x=>Math.round(x).toLocaleString('en-US');
function show(){const r=sum();$('said').textContent='';$('out').replaceChildren(el('strong',{textContent:`About ${f(r.each)} each`}),el('p',{textContent:`Plan for ${f(r.each+r.cushion)} with a 10% cushion. The whole group: ${f(r.each*r.p)}.`}))}
$('csv').onclick=()=>{const r=sum(),q=s=>'"'+String(s).replace(/"/g,'""')+'"';
 const t=[['Cost','Whole group','Each person'],...r.lines.map(l=>[l[0],l[1].toFixed(2),l[2].toFixed(2)]),['Total',(r.each*r.p).toFixed(2),r.each.toFixed(2)],['With a 10% cushion',((r.each+r.cushion)*r.p).toFixed(2),(r.each+r.cushion).toFixed(2)]].map(l=>l.map(q).join(','));
 const a=el('a',{href:URL.createObjectURL(new Blob(['\\ufeff'+t.join('\\r\\n')],{type:'text/csv'})),download:'group-trip-budget.csv'});document.body.append(a);a.click();a.remove()};
$('copy').onclick=async()=>{const r=sum(),t='Trip budget for '+r.p+(r.p===1?' person, ':' people, ')+r.n+(r.n===1?' night':' nights')+', for each of us:\\n'+r.lines.filter(l=>l[2]).map(l=>'• '+l[0].replace(/, (per|whole) .*/,'')+': '+f(l[2])).join('\\n')+'\\nTotal: about '+f(r.each)+'. Plan for '+f(r.each+r.cushion)+' to be safe.\\nWorked out at https://roamsquad.app/group-trip-budget-template/';
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into your group chat.'}catch{const a=el('textarea',{value:t,rows:8,readOnly:true});a.setAttribute('aria-label','Copy this');a.style.width='100%';$('said').replaceChildren(a);a.select()}};
['people','nights'].forEach((i,k)=>$(i).onchange=()=>{$(i).value=whole(i,k?90:50);show()});
$('clear').onclick=()=>{if(shared2)history.replaceState(null,'',location.pathname);else try{localStorage.removeItem(KEY)}catch{}all.forEach(n=>n.value=n.defaultValue);show()};
$('tool').oninput=()=>{show();if(shared2){history.replaceState(null,'',address());return}try{localStorage.setItem(KEY,JSON.stringify(Object.fromEntries(all.map(n=>[n.id,n.value]))))}catch{}};$('tool').onsubmit=e=>e.preventDefault();show();if(shared2)$('said').textContent='Someone sent you this budget. Try your own numbers, then send your link back.';addEventListener('hashchange',()=>location.reload());
}
</script>'''


def checks(title, items):
    return f'<h3>{title}</h3><ul class="checks">' + ''.join(f'<li><label><input type="checkbox"> {i}</label></li>' for i in items) + '</ul>'


SHARED = ['First aid kit', 'Plug adapter with several sockets', 'Laundry soap or sheets', 'Portable speaker, if everyone wants one', 'Playing cards', 'Sunscreen, large', 'Corkscrew and a sharp folding knife (checked bag only)', 'Phone mount and charger for the rental car']
PLACES = [('any', 'Anywhere'), ('house', 'An Airbnb or house in town'), ('cabin', 'A cabin'), ('lake', 'A lake house'), ('beach', 'A beach house'), ('ski', 'A ski trip'), ('camp', 'A campsite')]
# What each kind of place adds. Only ever add to the end: saved lists and shared links go by position.
EXTRA = [('Paper towels, toilet paper and trash bags', 'house cabin lake beach ski camp'), ('Coffee, and filters to go with it', 'house cabin lake beach ski camp'), ('Dish soap, sponge and dishwasher tablets', 'house cabin lake beach ski camp'), ('Cooking oil, salt and pepper', 'house cabin lake beach ski camp'), ('Foil and food bags', 'house cabin lake beach ski camp'), ('A sharp kitchen knife (never in a carry-on)', 'house cabin lake beach ski camp'),
 ('Cooler and ice packs', 'cabin lake beach camp'), ('Charcoal and a lighter (buy there if you’re flying)', 'cabin lake beach camp'), ('Bug spray', 'cabin lake beach camp'), ('Flashlight or lantern', 'cabin lake camp'), ('Board games for a wet day', 'cabin lake beach ski'),
 ('Floats, and a pump', 'lake'), ('Life jackets, if the house has none', 'lake'), ('Beach umbrella or canopy', 'beach'), ('Wagon, or big bags to carry it all', 'beach'), ('Ice scraper and snow brush for the car', 'ski'), ('Ski tuning bits, tape and a small screwdriver', 'ski'), ('Tent, poles, pegs and mallet', 'camp'), ('Stove, fuel and a pan', 'camp'), ('Water containers', 'camp')]
OWN = [('Sheets and a pillowcase, if the house doesn’t supply them', 'house cabin lake beach ski'), ('Bath towel, if they’re not supplied', 'house cabin lake beach ski camp'), ('Shampoo and soap', 'house cabin lake beach ski camp'), ('Beach towel', 'lake beach'), ('Water shoes', 'lake beach'), ('Hat and sunglasses', 'lake beach ski camp'), ('Slippers or thick socks', 'cabin ski'), ('Headlamp', 'cabin camp'),
 ('Helmet and goggles', 'ski'), ('Gloves, and a spare pair', 'ski'), ('Ski socks and base layers', 'ski'), ('Ski pass, loaded before you go', 'ski'), ('Sleeping bag and pad', 'camp'), ('Plate, bowl, mug and fork', 'camp')]
def own(items):
    return ''.join(f'<li data-at="{p}" hidden><label><input type="checkbox"> {t}</label></li>' for t, p in items)


PACKING = '<form class="tool" id="tool" aria-label="Group trip packing list" data-keep onsubmit="return false">' + \
    '<label for="where">Where are you staying?</label><select id="where">' + ''.join(f'<option value="{v}">{t}</option>' for v, t in PLACES) + '</select><h3>One for the whole group</h3><p>Write who’s bringing each one.</p><div id="shared">' + ''.join(f'<div class="bring"><label for="b{i}">{t}</label><input id="b{i}" maxlength="24" autocomplete="off" placeholder="Name"></div>' for i, t in enumerate(SHARED)) + ''.join(f'<div class="bring" data-at="{p}" hidden><label for="b{i}">{t}</label><input id="b{i}" maxlength="24" autocomplete="off" placeholder="Name"></div>' for i, (t, p) in enumerate(EXTRA, len(SHARED))) + '</div><p class="acts"><button type="button" class="btn dark" id="copy">Copy who’s bringing what</button><button type="button" class="btn plain" id="link">Send it round as a link</button></p><p id="said" role="status"></p>' + \
    checks('One each', ['Passport or ID, and a copy kept somewhere else', 'Bank card and a second one kept apart', 'Insurance details', 'Your own medicine, in its original packaging', 'Phone, cable and power bank', 'Refillable water bottle', 'Shoes you have already walked in', 'Rain jacket', 'Earplugs and an eye mask', 'Small day bag', 'Swimwear', 'A warm layer, even for hot places']).replace('</ul>', own(OWN) + '</ul>') + \
    checks('On your phone before you leave', ['Everyone’s number and an emergency contact for each person', 'Offline map of the area', 'Address of the first night, in the local language', 'Tickets and bookings saved offline', 'Who is on which flight']) + \
    '<p class="acts"><button type="button" class="btn dark" onclick="window.print()">Print the list</button></p></form>' + '''
<script>
{
const $=i=>document.getElementById(i),KEY='rm-bring',rows=[...document.querySelectorAll('.bring')].map(r=>[r.querySelector('label').textContent,r.querySelector('input'),r]),W=$('where'),isPlace=p=>[...W.options].some(o=>o.value===p),place=()=>document.querySelectorAll('#tool [data-at]').forEach(x=>x.hidden=!x.dataset.at.split(' ').includes(W.value)),shown=()=>rows.filter(r=>!r[2].hidden);
try{const p=localStorage.getItem('rm-where');if(isPlace(p))W.value=p}catch{}
try{const v=JSON.parse(localStorage.getItem(KEY));if(Array.isArray(v))rows.forEach((r,i)=>r[1].value=String(v[i]||''))}catch{}
let given=false;const enc=()=>{let t='';new TextEncoder().encode(JSON.stringify(rows.map(r=>r[1].value.trim()))).forEach(x=>t+=String.fromCharCode(x));return btoa(t).replace(/[+]/g,'-').replace(/[/]/g,'_').replace(/=+$/,'')},address=()=>location.origin+location.pathname+'#w='+enc()+'&p='+W.value;
const m=/^#w=([A-Za-z0-9_-]{8,6000})(?:&p=([a-z]+))?$/.exec(location.hash);if(m)try{const v=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(m[1].replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0))));if(Array.isArray(v)){rows.forEach((r,i)=>r[1].value=String(v[i]||'').slice(0,24));given=true;W.value=isPlace(m[2])?m[2]:'any';$('said').textContent='Someone sent you this list. Put your name beside something, then send your link back.'}}catch{}
place();W.onchange=()=>{place();$('said').textContent='';if(given)history.replaceState(null,'',address());else try{localStorage.setItem('rm-where',W.value)}catch{}};
addEventListener('hashchange',()=>location.reload());
$('link').onclick=async()=>{const u=address();if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({title:'Who’s bringing what',text:'Put your name beside something, then send it on.',url:u});return}catch(e){if(e.name==='AbortError')return}}
 try{await navigator.clipboard.writeText(u);$('said').textContent='Link copied. Whoever opens it can add their name and send it on.'}catch{const a=Object.assign(document.createElement('textarea'),{value:u,rows:3,readOnly:true,ariaLabel:'Copy this link'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
$('shared').oninput=()=>{$('said').textContent='';if(given){history.replaceState(null,'',address());return}try{localStorage.setItem(KEY,JSON.stringify(rows.map(r=>r[1].value)))}catch{}};
$('copy').onclick=async()=>{const has=shown().filter(r=>r[1].value.trim()),free=shown().filter(r=>!r[1].value.trim());
 const t=['Who’s bringing what:',...has.map(r=>'• '+r[0]+': '+r[1].value.trim()),...(free.length?['','Still needed. Reply to claim one:',...free.map(r=>'• '+r[0])]:[]),'','List from https://roamsquad.app/group-trip-packing-list/'].join('\\n');
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into your group chat.'}catch{const a=Object.assign(document.createElement('textarea'),{value:t,rows:8,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
}
</script>'''

MORE = [
('group-trip-itinerary-template', 'Group Trip Itinerary Template: Google Sheets, Excel, Word, PDF', 'Group trip itinerary template',
 'Start from an example, share the plan by link, or download it for Google Sheets.',
 'A free group trip itinerary template with examples. Fill it in and share it by link, or download it for Google Sheets, Excel, Word or Google Docs. No sign-up.',
 'canal', '''
<p class="lead">A group itinerary needs less than you think: where you are, one thing you’re doing, where you sleep, and whose job it is to book it. Fill it in below. It’s saved in this browser, so you can come back to it. If you share a link, the plan travels inside the link, and we don’t keep a copy.</p>''' + ITINERARY + '''
<p><strong>Want a blank one to keep?</strong> <a href="../files/group-trip-itinerary-template.xlsx" download>Excel and Google Sheets</a> or <a href="../files/group-trip-itinerary-template.docx" download>Word and Google Docs</a> or <a href="../files/group-trip-itinerary-template.pdf">a PDF to print</a>. Change the first day in the sheet and every date follows. It also has pages for who arrives when, bookings, and what to do if something goes wrong.</p>
<h2>Plan one thing a day</h2>
<p>With two people you can fit in three sights before lunch. With six, someone is always in the shower. Pick one thing the group does together each day, give it a time, and leave the rest open. People fill the gaps themselves, and nobody resents the schedule.</p>
<h2>An example: three days, six friends</h2>
<ul><li><strong>Friday.</strong> Everyone arrives at different times, so plan nothing before dinner. Together: a relaxed dinner near the house at 8. Owner: whoever lands first.</li><li><strong>Saturday.</strong> Together: the one big thing, booked for 11 and not 9. Afternoon free. Dinner reserved for six. Owner: the person who suggested the big thing.</li><li><strong>Sunday.</strong> Together: brunch at 10, bags already packed. Then settle the money before the first person leaves. Owner: the one with the last flight.</li></ul>
<p>That’s one fixed thing a day and three owners. It looks thin on paper and feels full when you’re there. Longer trip? Repeat Saturday, and leave every third day empty.</p>
<h2>Give every booking an owner</h2>
<p>“We should book that” means nobody will. Put a name beside each booking and a date it has to be done by. The same person pays, and it goes straight into the <a href="../split-trip-costs/">shared costs</a>.</p>
<h2>The details people ask for at the airport</h2>
<p>The download has a second part, ready to fill in. If you’re only using the group chat, send these four:</p>
<ul><li><strong>Who arrives when:</strong> day, time, flight or train, and who needs a ride.</li><li><strong>Where you’re staying:</strong> the address, check-in time, and whose name it’s under.</li><li><strong>Bookings:</strong> what, when, who booked it, and whether it’s paid.</li><li><strong>If something goes wrong:</strong> the local emergency number, the nearest hospital, and one person at home for each of you.</li></ul>
<p>Keep passport numbers, door codes and card details out of a shared plan. Send those to one person directly.</p>
<h2>Leave these out of the first draft</h2>
<ul><li><strong>Restaurants for every meal.</strong> Book one good dinner. Large tables are the thing that sells out.</li><li><strong>Back-to-back travel days.</strong> A group takes about twice as long as one person to leave a hotel.</li><li><strong>Anything only one person wants.</strong> Mark it as optional and let them go with whoever’s keen.</li></ul>
<h2>Send it before people book flights</h2>
<p>Share the draft while it’s still easy to change, and ask one question: “What would make you not come?” You’ll hear about the 5 a.m. bus now and not at 5 a.m.</p>''',
 [('How do I open the template in Google Sheets?', 'Download it, open a new Google Sheet, then choose File, Import and Upload. It opens as a normal sheet you can share with your group.'),
  ('Can my friends see and change the itinerary?', 'Yes. Press Share a link to this plan. Whoever opens it sees your plan, can change their own copy, and can send you a new link. Nobody needs an account.'),
  ('How detailed should a group itinerary be?', 'One shared activity a day, plus transport and where you’re sleeping. More than that tends to fall apart by day two.')],
 ('Itinerary ready, but short on people? Post the trip and choose who joins.', 'Post your trip free')),

('group-trip-budget-template', 'Group Trip Budget Template: Excel, Google Sheets, Calculator', 'Group trip budget template',
 'See what a trip costs each person, then download it as a spreadsheet.',
 'A free group trip budget template and calculator. See the price per person, download it, and work out the 2027 hotel tax in 22 places.',
 'mountains', '''
<p class="lead">Money ends more group trips than bad weather does, usually because nobody said a number out loud. Change the figures below to get one. The amounts are only examples, in any currency you like.</p>''' + BUDGET + '''
<p><strong>Want a blank one to keep?</strong> <a href="../files/group-trip-budget-template.xlsx" download>Download it for Excel and Google Sheets</a>. The sums are built in, and there’s a second page for who paid what.</p>
<h2>Agree on the daily number first</h2>
<p>Ask everyone privately what they’re comfortable spending per day, not counting flights. Plan to the lowest answer. The people with more can always order dessert, but the person with less can’t undo a hotel you already booked.</p>
<h2>No idea what to put in? Start with these</h2>
<p>The US government works out what a hotel room and a day’s food cost in each city, so it knows what to pay its own staff. <a href="https://www.gsa.gov/travel/plan-book/per-diem-rates" rel="noopener">Anyone can look it up</a>. These are its numbers up to September 2027.</p>
<table><thead><tr><th>Where</th><th>Room a night, cheapest</th><th>Room a night, dearest</th><th>Food a day, each</th></tr></thead><tbody><tr><td>Austin</td><td>$184 all year</td><td>The same</td><td>$80</td></tr><tr><td>Charleston</td><td>$218, Nov to Feb</td><td>$288, March to May</td><td>$92</td></tr><tr><td>Chicago</td><td>$148, Dec to March</td><td>$238, April to June</td><td>$92</td></tr><tr><td>Denver</td><td>$170, Nov to March</td><td>$227, April to Oct</td><td>$92</td></tr><tr><td>Las Vegas</td><td>$120, April to Aug</td><td>$173, Jan to March</td><td>$86</td></tr><tr><td>Miami</td><td>$151, May to Nov</td><td>$244, Feb and March</td><td>$92</td></tr><tr><td>Nashville</td><td>$230 all year</td><td>The same</td><td>$86</td></tr><tr><td>New Orleans</td><td>$138, June to Aug</td><td>$188, Feb to May</td><td>$80</td></tr><tr><td>New York City</td><td>$189, Jan and Feb</td><td>$358, Sept to Dec</td><td>$92</td></tr><tr><td>San Diego</td><td>$208, most months</td><td>$249, June and July</td><td>$86</td></tr><tr><td>Savannah</td><td>$153, most months</td><td>$186, March and April</td><td>$80</td></tr><tr><td>Scottsdale and Phoenix</td><td>$122, June to Aug</td><td>$232, Feb and March</td><td>$86</td></tr><tr><td>Most other places</td><td>$113 all year</td><td>The same</td><td>$68</td></tr></tbody></table>
<ul><li><strong>The month can matter more than the city.</strong> Four friends in two rooms for three nights in Scottsdale: $348 each in March, $183 each in July. It’s also very hot in July, which is why.</li><li><strong>Treat it as a middle number.</strong> It’s for an ordinary hotel, before tax. A Saturday, a festival or a room with a view can cost a lot more, so check real prices for your dates.</li><li><strong>The food number is three meals out and $5 for tips.</strong> Cook breakfast and you’ll beat it. It doesn’t cover a night of drinks.</li></ul>
<p>Planning a bachelorette? <a href="../bachelorette-trip-planning/">Work out each person’s share, bride’s included</a>.</p>
<h2>Split what’s shared, and nothing else</h2>
<ul><li><strong>Shared:</strong> rooms, the car, fuel, tolls, groceries.</li><li><strong>Personal:</strong> flights, drinks, souvenirs, the spa.</li><li><strong>Decide out loud:</strong> restaurant bills. Either split evenly every time or never. Switching halfway is where it gets awkward.</li></ul>
<p>If the rooms aren’t equal, the prices shouldn’t be either. Let whoever wants the balcony pay for it.</p>
<h2>The costs people forget</h2>
<ul><li><strong>Getting to and from the airport,</strong> at both ends. For four people a taxi may beat the train.</li><li><strong>Checked bags and seats.</strong> Often as much as the cheap flight.</li><li><strong>Fees on the rental.</strong> Cleaning, service, <a href="#citytax">a city tax</a>, and a deposit that sits on one person’s card.</li><li><strong>The extra driver.</strong> Many car companies charge by the day for a second name.</li><li><strong>Parking and tolls.</strong> A city hotel can charge more for the car than for breakfast.</li><li><strong>The first shop.</strong> Oil, salt, coffee, trash bags. It’s always more than you think.</li><li><strong>Tips, phone data and insurance.</strong> Small each day, not small by the end.</li></ul>
''' + TAX_TABLE + '''<h2>When budgets are far apart</h2>
<p>You don’t need the same budget. You need the same shared part. Keep the house and groceries at a price everybody can manage, then make every expensive thing a choice: the boat, the tasting menu, the spa. Say on day one that skipping something is normal. If the gap’s about rooms, <a href="../room-split-calculator/">charge more for the better one</a>.</p>
<h2>Know what happens if someone drops out</h2>
<p>Four people sharing a house is a different price from three. Before anyone pays, agree on a date after which you still owe your share of the rooms and the car, unless someone takes your place. Then book what can be canceled for free wherever you can.</p>
<h2>Keep track while you travel</h2>
<p>Write costs down the day they happen. Our <a href="../split-trip-costs/">trip cost splitter</a> works out who pays whom at the end.</p>''',
 [('How much should I budget for a group trip?', 'Add your share of rooms, car and groceries to your own flights, food and tickets, then add about 10% for surprises. The calculator on this page does it for you.'),
  ('How much should I budget per day for food on a trip?', 'In the US, the government allows its own staff $68 a day in most places and $80 to $92 in big cities, up to September 2027. That covers breakfast, lunch, dinner and $5 for tips. Cooking one meal a day brings it down.'),
  ('Is it cheaper to travel in a group?', 'Often, because rooms, cars and fuel are divided. Flights, food and tickets cost the same per person however many of you go.')],
 ('An empty seat costs everyone more. Fill it with someone who wants the same trip.', 'Post your trip free')),

('group-trip-packing-list', 'Printable Packing List for a Cabin, Lake House or Ski Trip', 'Group trip packing list',
 'What the group needs one of, what everyone needs, and what to save offline.',
 'A free packing list for a cabin, lake house, beach house, Airbnb or ski trip with friends. See who brings what, print it, or download it for Excel and Google Sheets.',
 'lake', '''
<p class="lead">Six people don’t need six first aid kits. Most of the weight in a group’s bags is the same thing packed over and over. Choose where you’re staying, put names beside the shared things, send it to the chat, then tick off your own.</p>''' + PACKING + '''
<p><strong>Rather use a shared sheet?</strong> <a href="../files/group-trip-packing-list.xlsx" download>Download it for Excel and Google Sheets</a>. Everyone puts a name beside one thing, and there’s a page for your own bag. On paper, <a href="../files/group-trip-packing-list.pdf">this one-page PDF</a> has both.</p>
<h2>What an Airbnb gives you, and what it doesn’t</h2>
<p>Airbnb <a href="https://www.airbnb.com/help/article/2343" rel="noopener">“strongly encourages” hosts</a> to provide five things: toilet paper, soap, one towel each, one pillow each, and sheets for the beds. It doesn’t say must. So look for “Essentials” in the listing’s amenities. A host who ticks that and doesn’t provide them can be penalized.</p>
<p>One towel each is fine until somebody gets in the hot tub. And one roll of paper towels won’t last eight people past breakfast. Send the host one message before you shop:</p>
<blockquote><p>“Hi! There are eight of us for four nights. Are sheets and towels included? Is there coffee, a filter machine or pods, and dishwasher tablets? And is the grill gas or charcoal?”</p></blockquote>
<h2>What to bring to a cabin</h2>
<p>The nearest shop may be forty minutes away, and shut. Bring the boring things: trash bags, paper towels, coffee, oil, salt, and something to start a fire with. Add a flashlight, slippers, and games that don’t need a signal.</p>
<p><strong>Don’t bring firewood from home.</strong> It can carry insects that kill trees, even when it looks clean. <a href="https://www.dontmovefirewood.org/how-to-help/" rel="noopener">Buy it near where you’ll burn it</a>, within about 50 miles, or buy a heat-treated bundle.</p>
<h2>What to bring to a lake house</h2>
<p>Ask what’s on the dock before you pack the car. Many houses have kayaks and life jackets, and some have one of each. Bring water shoes, because lake floors are rocks and weeds, and one pump for everybody’s floats. Pack a beach towel each. The house towels usually aren’t meant to go outside.</p>
<h2>What to bring to a beach house</h2>
<p>Don’t assume there are sheets. On North Carolina’s Outer Banks, for example, the rental company Twiddy has <a href="https://www.twiddy.com/outer-banks/guests/twiddy-traditional/" rel="noopener">“Traditional Homes”</a> where sheets and towels aren’t included. You bring them or rent them. Before you buy a canopy, check the town’s beach rules, because some don’t allow them. One wagon saves six people two trips each.</p>
<h2>What to bring on a ski trip</h2>
<p>Everything that touches your skin should be yours: gloves, socks, goggles, helmet. Skis and boots can be rented. Bring a second pair of gloves, since the first will still be wet in the morning. Load your pass before you leave home, and put an ice scraper in the rental car. Still choosing where and when? See <a href="../ski-trip-with-friends/">how to plan a ski trip with friends</a>.</p>
<h2>Put a name beside each shared thing</h2>
<p>Send the link round in turn, one person at a time, and each of you adds a name. Or copy it: that gives you the shared list with names, and asks for volunteers for the rest. Anything unclaimed two days before you leave gets bought or skipped.</p>
<h2>Pack for the car, not for the house</h2>
<p>If you’re sharing a car, bags are usually the limit and not seats. Five people with five big suitcases don’t fit in a five-seat car. Agree on one soft bag and one day bag each, and check the trunk size when you book.</p>
<h2>Plan to do laundry</h2>
<p>For anything over a week, pack for five or six days and wash once. Book one place with a washing machine around the middle of the trip.</p>
<h2>Check the rules for your destination</h2>
<ul><li><strong>Power banks and spare batteries go in your carry-on,</strong> never in a checked bag. That’s <a href="https://www.faa.gov/hazmat/packsafe/lithium-batteries" rel="noopener">the rule in the US</a>, and most airlines say the same. Many now allow only two each, and some only one, so don’t give one friend everybody’s.</li><li><strong>Big shared liquids go in a checked bag.</strong> If nobody’s checking one, buy the sunscreen there.</li><li><strong>Knives and corkscrews with blades</strong> have to be checked too.</li><li><strong>Medicine</strong> that’s ordinary at home can be restricted elsewhere. Check the destination’s official site, and carry your own, in its box.</li></ul>
<h2>One checked bag between four</h2>
<p>If your fare only includes a small bag, don’t pay for four big ones. Pay for one checked bag, put in the shared things, the liquids and the boots, and split the fee. Leave some room for the way home, because somebody always buys a bowl. The person whose name is on it shouldn’t be the one with the tightest connection.</p>''',
 [('What should I bring to a cabin or lake house with friends?', 'For the group: paper towels, trash bags, coffee and filters, dish soap, cooking oil, a cooler and bug spray. For yourself: a towel and sheets if the house doesn’t supply them, warm layers, water shoes for a lake, and a headlamp. Ask the host what’s there before you shop.'),
  ('Do Airbnbs provide towels and sheets?', 'Usually, but they don’t have to. Airbnb strongly encourages hosts to provide toilet paper, soap, a towel and a pillow for each guest, and bed linens. Check that the listing shows “Essentials”, and ask the host if you’re not sure.'),
  ('What do people forget most on group trips?', 'Usually the boring things: a plug adapter, earplugs for shared rooms, a second bank card, and saving the first address offline.'),
  ('How do you decide who brings what?', 'List everything the group needs only one of, post it in the group chat and let people claim items by name.')],
 ('Bags packed, seats empty? Find people going the same way.', 'Find travelers free')),

('group-trips-in-your-30s-and-40s', f'Group Trips in Your 30s and 40s: {AGE_COUNT} Companies by Age', 'Group trips in your 30s and 40s',
 'Put in your age and see which of 19 companies take you.',
 f'Want a group trip in your 30s or 40s without the party hostel? See which of {AGE_COUNT} companies take your age, who really comes, and if you’d share a room.',
 'santorini', '''
<p class="lead">At 24, someone was always free. Now getting four friends into the same week takes a spreadsheet and a miracle. Going with people you haven’t met yet isn’t a backup plan. For a lot of people it’s the only way the trip happens.</p>
<h2>Know what you’re trying to avoid</h2>
<p>When people ask for a group “in their 30s and 40s” they rarely mean the birthday. They mean: a proper bed, dinner you can hear each other at, and no pub crawl. Search for those things directly, because a group’s style tells you more than its average age.</p>
<h2>Three ways to go</h2>
<ul><li><strong><a href="../group-trips-for-solo-travelers/">Small-group tours</a>.</strong> Many companies run departures for an age range. There’s an email with what to ask further down.</li><li><strong>Trips built around one thing.</strong> A walking route, a dive course, a cooking week. You arrive with something to talk about, and ages mix easily.</li><li><strong>Traveler-led trips.</strong> Three to six people who like the same plan and share the cost. You get your own room and your own say.</li></ul>
<h2>Which companies take people your age?</h2>
<p>Put in your age. Flash Pack is the only one here with trips just for people of 30 to 49. The others mix ages, so the second column matters most.</p>''' + AGE_TABLE + '''
<p>Details are from the companies’ own sites on January 1, 2027. We don’t earn anything from these links, and we haven’t traveled with these companies. Most of them expect you to share a room. If you’d rather not, see <a href="../single-supplement/">what your own room costs at 34 companies</a>.</p>
<h2>What to ask before you pay</h2>
<p>Tick your questions, copy the email, and send it to two or three companies.</p>''' + tour(0, 1, 2, 3, 9) + '''
<h2>Say these things before you book</h2>
<ul><li>Your real budget, including that you want your own room.</li><li>How many days of leave you have. Ten days with travel is eight.</li><li>Whether you need to be reachable for work or family.</li><li>What time you’d like to be asleep.</li></ul>
<h2>Start with a long weekend</h2>
<p>You don’t have to spend your whole year’s leave on people you’ve just met. Do three nights somewhere easy to reach. If it works, you’ve found your group for the big one.</p>
<p>Or start even smaller, with people who live near you. <a href="../no-one-to-travel-with/#clubs">These 21 local clubs</a> take trips together, and you can go to a meeting before you decide.</p>
<h2>Or be the one who sets the date</h2>
<p>Pick the week you can get off, a place and a budget, and invite people into that. Our guide to <a href="../organize-a-group-trip/">organizing a group trip</a> goes step by step.</p>''',
 [('Am I too old for a group trip?', 'No. Look at the style of the trip and not just the age range: the rooms, the pace and what happens in the evenings.'),
  ('Are there group trips for people in their 30s who are single?', 'Yes. Some tour companies run departures for solo travelers in an age range, and traveler-led trips are often made up of people who came alone. Not everyone will be single, so ask if it matters to you.')],
 ('Set your dates, your budget and your pace, and find people who want the same.', 'Find your group free')),

('solo-travel-groups-for-women', 'Solo Travel Groups for Women: 15 Companies Compared', 'Solo travel groups for women',
 '15 companies with women-only trips, and what to ask before you say yes.',
 'Women-only group trips compared: ages, group size and rooms at 15 companies. Plus seven 2027 hiking trips for beginners, and what to ask before you book.',
 'waterfall', '''
<p class="lead">Wanting company and wanting to feel safe are the same search for a lot of women. A group can give you both, as long as you check who’s in it and keep your own way out.</p>
<h2>What kinds of group there are</h2>
<ul><li><strong>Women-only tours.</strong> Run by companies, with a guide and fixed dates. You pay for the planning and for someone being responsible.</li><li><strong>Women’s travel communities.</strong> Useful for honest advice about a place and for meeting up once you’re there. Good ones check who joins. One of the oldest is <a href="https://www.womenwelcomewomen.org.uk/" rel="noopener">Women Welcome Women</a>, started in Britain in 1984. Its members visit each other, and ask each other along on trips.</li><li><strong>Small groups you put together.</strong> Two or three women with the same dates. The cheapest and most flexible, and you do the checking yourself.</li></ul>
<h2>15 companies with women-only trips</h2>
<p>“They pair you” means you’d share with another woman on the trip, normally at no extra cost.</p><table><thead><tr><th scope="col">Company and trips</th><th scope="col">Ages and group size</th><th scope="col">Rooms</th></tr></thead><tbody><tr><th scope="row"><a href="https://adventuresingoodcompany.com/faqs" rel="noopener">Adventures in Good Company</a><br><span style="font-weight:400">Hiking, paddling and rafting</span></th><td>Usually 10 to 14</td><td>They pair you, and change roommates at each stop. Your own room costs extra</td></tr><tr><th scope="row"><a href="https://adventurewomen.com/frequently-asked-questions/" rel="noopener">AdventureWomen</a><br><span style="font-weight:400">Active trips, safaris and the polar regions</span></th><td>Mostly 45 to 70. Up to 15</td><td>They pair you. Your own room usually costs extra, but it’s free on some trips</td></tr><tr><th scope="row"><a href="https://www.backroads.com/award-winning-tours/womens-adventures" rel="noopener">Backroads</a><br><span style="font-weight:400">Hiking and walking, on its Women’s Adventures</span></th><td>18 and over</td><td>They try to pair you. If they can’t, you pay for your own room</td></tr><tr><th scope="row"><a href="https://damesly.com/pages/faq" rel="noopener">Damesly</a><br><span style="font-weight:400">Small culture and nature trips</span></th><td>Mostly 40s to 60s. 4 to 12</td><td>They pair you. Many trips have private rooms</td></tr><tr><th scope="row"><a href="https://explorerchick.com/faqs/" rel="noopener">Explorer Chick</a><br><span style="font-weight:400">National parks, hiking and climbs</span></th><td>Mostly 30s to 60s</td><td>They pair you, with no fee. Most trips have a few paid upgrades</td></tr><tr><th scope="row"><a href="https://gutsywomentravel.com/a/faqs" rel="noopener">Gutsy Women Travel</a><br><span style="font-weight:400">Guided tours and cruises</span></th><td>10 to 16</td><td><strong>Your own room is the normal price.</strong> $100 off if you share. Some trips take men too, so ask</td></tr><tr><th scope="row"><a href="https://www.insightvacations.com/en-us/special-interest-tours/women-only-tours" rel="noopener">Insight Vacations</a><br><span style="font-weight:400">Hotel tours with a female director</span></th><td>Average 20, up to 24</td><td>Ask. It says there are plenty of single rooms</td></tr><tr><th scope="row"><a href="https://www.intrepidtravel.com/us/womens-expeditions" rel="noopener">Intrepid</a><br><span style="font-weight:400">Its Women’s Expeditions, led by local women</span></th><td>All ages. Up to 12</td><td>Your own room costs extra, and not every night has one</td></tr><tr><th scope="row"><a href="https://sisterhoodtravels.com/sisterhood-travels-faq/" rel="noopener">Sisterhood Travels</a><br><span style="font-weight:400">Culture tours and river cruises</span></th><td>Mostly 55 to 70. Often 10 to 24</td><td>They pair you. If they can’t, you can pay, find someone, or cancel without the deposit</td></tr><tr><th scope="row"><a href="https://tours.solofemaletravelers.club/frequently-asked-questions/" rel="noopener">Solo Female Travelers</a><br><span style="font-weight:400">Egypt, Japan, Bali, Iceland and more</span></th><td>Mostly 30 to 70</td><td>They pair you by age, interests and sleep. If you snore, you must book your own room</td></tr><tr><th scope="row"><a href="https://www.solosholidays.com/us/holiday-types/women-only-tours/" rel="noopener">Solos</a><br><span style="font-weight:400">Tours where everyone comes alone</span></th><td>Mostly 50s and 60s</td><td><strong>Your own room is always included</strong></td></tr><tr><th scope="row"><a href="https://www.venusadventures.travel/about" rel="noopener">Venus Adventures</a><br><span style="font-weight:400">Swiss Alps, Nepal, Bhutan, New Zealand</span></th><td>Mostly 50s to 70s. 6 to 12</td><td>Both prices are on each trip’s page</td></tr><tr><th scope="row"><a href="https://www.whoatravel.com/faq" rel="noopener">WHOA Travel</a><br><span style="font-weight:400">Big treks and mountains</span></th><td>Mixed ages. Size depends on the trip</td><td>They pair you, in rooms and tents</td></tr><tr><th scope="row"><a href="https://wildwomenexpeditions.com/faq/" rel="noopener">Wild Women Expeditions</a><br><span style="font-weight:400">Hiking, paddling, riding and safaris</span></th><td>18 to 80 and over. 6 to 16 on land</td><td>They pair you. Most trips have a paid upgrade</td></tr><tr><th scope="row"><a href="https://thewomenstravelgroup.com/faq/" rel="noopener">The Women’s Travel Group</a><br><span style="font-weight:400">Culture tours with hotels</span></th><td>30s to 80s. Usually 10 to 15</td><td>They pair you on some trips. A few single rooms</td></tr></tbody></table>
<p>The details are from the companies’ own sites, mostly checked on January 1, 2027. We don’t earn anything from these links, and we haven’t traveled with these companies. A private room often doesn’t cover huts, camps or night trains, so ask which nights you’d share. Here’s <a href="../single-supplement/">what other tour companies do about rooms</a>.</p>
<h2 id="beginners">Women’s hiking trips for beginners in 2027</h2>
<p>You don’t need to be fast, and you don’t need to bring anyone. Six of these are called gentle or moderate by the company, or let you choose a shorter walk. The Road Scholar week is a step up. You can book any of them as one person.</p>
<table><thead><tr><th scope="col">Trip</th><th scope="col">When, and price</th><th scope="col">How hard, and rooms</th></tr></thead><tbody><tr><th scope="row"><a href="https://www.hfholidays.co.uk/holidays-and-tours/3-night-navigation-for-women-holiday-in-the-brecon-beacons" rel="noopener">Navigation for Women</a><br><span style="font-weight:400">HF Holidays, Brecon Beacons, Wales</span></th><td>February 26 to March 1. From £529, or £589 for a single room</td><td>“Gentle walking”, 5 to 7 miles a day, and you learn to read a map. Leaders can be men.</td></tr><tr><th scope="row"><a href="https://www.adventuresingoodcompany.com/waterfalls-wildflowers-and-wineries" rel="noopener">Waterfalls, Wildflowers, and Wineries</a><br><span style="font-weight:400">Adventures in Good Company, Georgia, US</span></th><td>April 22 to 25. $2,495</td><td>“Moderate”. They pair you, and your own room costs extra.</td></tr><tr><th scope="row"><a href="https://explorerchick.com/trip/womens-smoky-mountain-boots-and-roots-hiking-trip/" rel="noopener">Smoky Mountains Boots and Roots</a><br><span style="font-weight:400">Explorer Chick, Tennessee</span></th><td>Four days, from April 22 to November. From $2,099</td><td>Level 2, “moderately active”, but one day is 8 miles. A few paid single rooms.</td></tr><tr><th scope="row"><a href="https://explorerchick.com/trip/womens-shenandoah-hiking-winery-and-sunsets-weekend/" rel="noopener">Shenandoah Hiking, Winery, and Sunsets</a><br><span style="font-weight:400">Explorer Chick, Virginia</span></th><td>Three days, from May 14 to November. From $2,499</td><td>Level 2. Short hikes, but steep and rocky. Three paid single rooms.</td></tr><tr><th scope="row"><a href="https://www.roadscholar.org/find-an-adventure/25143/Nature-Hiking-in-the-Southern-Appalachian-Mountains-For-Women/dates/" rel="noopener">Southern Appalachians for Women</a><br><span style="font-weight:400">Road Scholar, North Carolina</span></th><td>August 15 to 20. $1,899 sharing, $2,039 for your own room</td><td>The hardest here. Up to 6 miles a day, steep at times.</td></tr><tr><th scope="row"><a href="https://www.adventuresingoodcompany.com/blue-ridge-rambling" rel="noopener">Blue Ridge Rambling</a><br><span style="font-weight:400">Adventures in Good Company, North Carolina</span></th><td>October 3 to 8. $3,695</td><td>“Moderate”, plus a day of rafting. Everyone gets her own room.</td></tr><tr><th scope="row"><a href="https://www.backroads.com/trips/WPJIW/californias-palm-springs-joshua-tree-womens-hiking-walking-tour-4-day-getaway" rel="noopener">Palm Springs and Joshua Tree</a><br><span style="font-weight:400">Backroads, California</span></th><td>Four days, on several dates. From $3,449</td><td>You choose the distance each morning. Most days have one of 3 or 4 miles.</td></tr></tbody></table>
<p>Dates and prices are from each company’s own page on January 1, 2027. Flights aren’t included. Some trips only run if enough people book, so ask before you buy a flight. Want something free and close to home first? <a href="../find-a-hiking-buddy/">Try a local hiking club</a>.</p>
<h2>What to ask a tour company</h2>
<p>Tick what matters to you, and copy an email to send them. A good company answers all of it without fuss.</p>''' + tour(3, 4, 5, 10, 12) + '''
<h2>What to ask another traveler</h2>
<p>Have a video call before you agree to anything. Ask about her last trip, what she’d do if plans changed, and how she feels about splitting up for an afternoon. Someone who’s annoyed by careful questions has answered them.</p>
<h2>Keep your own exit</h2>
<ul><li>Hold your own passport, bank card and return ticket.</li><li>Book your own room for the first nights.</li><li>Tell someone at home where you are, and agree when you’ll check in.</li><li>Read your government’s advice for women in that country, and save the local emergency number.</li></ul>
<p>The full list is in our <a href="../travel-buddy-safety/">travel buddy safety checklist</a>. Traveling later in life? See <a href="../solo-travel-over-50/">solo travel over 50</a>.</p>
<h2>How Roamsquad works here</h2>
<p>Nobody can message you until you’ve both said yes, and you can block or report from any card or chat. An organizer can also turn on approvals, so nobody joins unless everyone aboard agrees. Roamsquad isn’t women-only and doesn’t run background checks, so please ask the questions above every time.</p>''',
 [('Are women-only group trips safer?', 'They can feel more comfortable, but women-only doesn’t mean checked. Ask how the group is run, who has verified the people in it, and what happens if you want to leave.'),
  ('Can I join a women’s group trip on my own?', 'Yes. Most women on these trips book alone. Ask about room sharing and the single supplement before you pay.'),
  ('Are there women’s hiking trips for beginners?', 'Yes. HF Holidays runs a map-reading trip for women in Wales from £529, at a gentle walking grade. In the US, Explorer Chick and Adventures in Good Company have moderate trips of three to six days from about $2,100. You can book all of them on your own.')],
 ('On Roamsquad, nobody can message you until you’ve both said yes.', 'Create a free profile')),

('travel-with-strangers', 'Traveling With Strangers: What to Expect and What to Ask', 'Traveling with strangers',
 'What the first day is like, and questions for your first call together.',
 'Thinking about traveling with strangers? What the first day is like, questions to ask on a first group call, and simple rules that keep a new group happy.',
 'mountains', '''
<p class="lead">For the first two hours it’s a bit awkward. Then somebody gets lost or orders the wrong thing, and it isn’t. Traveling with people you’ve just met is mostly a matter of choosing well and surviving that first dinner.</p>
<h2>Why people do it</h2>
<ul><li>Friends can’t get the same weeks off.</li><li>Rooms, cars and boats are cheaper shared.</li><li>You meet each other as you are now, not as you were at school.</li></ul>
<p>It’s also more normal than it feels. At the 10 group trip companies we found that publish a number, <a href="../group-trips-for-solo-travelers/">at least half of the travelers come alone</a>. At WeRoad it’s 95%.</p>
<h2>Four ways to do it, from easiest to bravest</h2>
<ol><li><strong>One day.</strong> A hike or a day trip near home. If it’s dull, you’re back for dinner.</li><li><strong><a href="../group-trips-for-solo-travelers/">An organized tour</a>.</strong> Someone else does the planning and deals with problems. It costs more, and you don’t choose the people.</li><li><strong>One leg of a longer trip.</strong> You’re both going to <a href="../travel-buddy-for-vietnam/">Vietnam</a> anyway, so you share a week of it.</li><li><strong>A whole trip you plan together.</strong> The cheapest and the most freedom. It needs the most talking first.</li></ol>
<p>Nervous? Do them in order. There’s no prize for starting at four.</p>
<h2>Pick the trip before the people</h2>
<p>Liking the same music won’t help when one of you wants to walk 20 km a day. Match on dates, budget and pace first. Then have one group call. You’re only checking two things: can everyone talk, and does anyone talk over everyone?</p>
<h2>Questions for your first call</h2>''' + CALL_TOOL + '''
<h2>Four rules worth agreeing on early</h2>
<ol><li><strong>Leaving time means leaving.</strong> Wait ten minutes, then go. They’ll catch up.</li><li><strong>Anyone can skip anything</strong> without explaining.</li><li><strong>Costs get written down the same day.</strong> Put them in the <a href="../split-trip-costs/">cost splitter</a> while you still remember who paid for the boat.</li><li><strong>Say the small thing early.</strong> “Could we have quiet after eleven?” is easy on day one and hard on day six.</li></ol>
<h2>The first day</h2>
<p>Meet somewhere public and easy to find. Do something with a built-in topic, such as a market or a walk, and eat early. Don’t plan anything important for the first morning. Everyone will be tired and too polite to say so.</p>
<h2>Good signs and bad signs</h2>
<ul><li><strong>Good:</strong> they ask about your budget, they’ve got questions about you, and they’re fine with a video call.</li><li><strong>Good:</strong> they say no to something. You’ll know their yes means yes.</li><li><strong>Bad:</strong> they won’t show their face, or the story changes.</li><li><strong>Bad:</strong> they want you to send money for a booking you can’t see.</li><li><strong>Bad:</strong> they push for one shared room when you’ve asked for two.</li></ul>
<p>One bad sign is enough. You don’t owe a stranger a reason.</p>
<h2>When it isn’t working</h2>
<p>Sometimes you just don’t click. Take a day apart, meet for dinner, and see. If something feels wrong and not merely annoying, leave. That’s easy if you kept your own room, money and ticket, which is why the <a href="../travel-buddy-safety/">safety checklist</a> starts there.</p>''',
 [('Is it weird to travel with strangers?', 'No. Ten group trip companies say half or more of their travelers book alone, up to 95% at WeRoad, so most people there are strangers on day one. The first day can be awkward, so plan something simple to do together.'),
  ('Is it safe to travel with strangers?', 'It carries real risk. Have a video call first, meet in public, book your own room at the start, keep your own money and documents, and tell someone at home your plans.')],
 ('See who’s going where you want to go. You only talk if you both say yes.', 'Meet travelers free')),

('make-friends-while-traveling', f'How to Make Friends While Traveling Solo: {JOIN_COUNT} Things to Join', 'How to make friends while traveling',
 f'{JOIN_COUNT} things to join on your own, and what to say first.',
 f'How to make friends while traveling alone: {JOIN_COUNT} clubs, walks and evenings you can join by yourself, 30 things to say first, and how to make a plan.',
 'sunset', '''
<p class="lead">You don’t need to be outgoing. You need to be in the same place, with the same people, more than once. Set that up, and most of the work is done.</p>
<h2>Choose places where talking is normal</h2>
<ul><li><strong>Hostels with a shared kitchen or a nightly dinner.</strong> Many have private rooms, so you can have company and sleep too. Look for “social” in the reviews, and learn <a href="../hostel-etiquette/">the dorm rules</a> first.</li><li><strong>Anything that takes several days.</strong> <a href="../find-a-dive-buddy/">A dive course</a>, a language class, a multi-day walk. You see the same faces, and that does more than any opening line. A <a href="../festival-buddy/">festival camp</a> works the same way.</li><li><strong>Free walking tours on your first morning.</strong> Everyone is new, and there’s an obvious next question: “Where are you eating?”</li><li><strong>Regular local meetups,</strong> such as running clubs, climbing gyms and language exchanges. <a href="#joinbox">Here’s a list</a>.</li></ul>
<h2>What to say first</h2>
<p>Ask for a small opinion, not a life story. Choose where you are, and borrow a line:</p>''' + LINES_TOOL + '''
<p>The ones that invite someone along work best: “I’m going to find dinner in twenty minutes. Want to come?” It’s specific, it’s soon, and it’s easy to say no to. If you get one-word answers, smile and leave it there.</p>
''' + JOIN_TABLE + '''<h2>If the first try goes nowhere</h2>
<p>It’s usually timing, not you. People are tired, on the phone to home, or half packed. Try again at a better moment: breakfast, while a pot boils, or in any line that isn’t moving. If one place feels quiet, change the place before you decide it’s you.</p>
<h2>Turn a chat into a plan</h2>
<p>“We should hang out” disappears. “I’m taking the 9:40 to the falls tomorrow, there’s room for you” doesn’t. Swap numbers while you’re still talking.</p>
<h2>Easy things to suggest</h2>
<ul><li>Dinner in twenty minutes, at the place around the corner.</li><li>Cooking together, with one person buying and one person chopping.</li><li>Sharing a taxi to the thing you’re both going to anyway.</li><li>Sunset somewhere high up, with snacks.</li><li>A market tomorrow morning, then you each go your own way.</li></ul>
<p>Keep the first one short and public, with an obvious end. If it goes well, you’ll both invent a reason to carry on. If anything feels off, you don’t need a reason to leave. Meet people in busy places and keep your own way home.</p>
<h2>Stay a little longer</h2>
<p>Two nights in each town means starting over every other day. Stay four or five in one place, and you’ll be the person who knows where the good coffee is.</p>
<h2>Keep in touch without the effort</h2>
<p>Make a small group chat on the last day and put one photo in it. Then send something a month later that only they’d understand. That’s the whole trick, and it’s how the next trip gets planned.</p>
<h2>Or meet someone before you go</h2>
<p>You can arrive with a plan already made. Look for people heading there in the same weeks, talk first, and meet for one day before you commit to more. Here’s <a href="../find-a-travel-buddy/">how to find a travel buddy</a>.</p>''',
 [('How do introverts make friends while traveling?', 'Choose something with a shared task and the same people each day, such as a course or a multi-day walk. You won’t have to start from nothing every evening.'),
  ('Is solo travel lonely?', 'It can be, especially in the evenings and the first few days. Staying longer in fewer places and planning one social thing each day helps a lot.')],
 ('Meet people heading to the same place, before you get there.', 'Find people going free')),

('travel-buddy-for-japan', 'Find a Travel Buddy for Japan, and 2027 Cherry Blossom Dates', 'Find a travel buddy for Japan',
 'Agree on pace and budget, plan the trains, and leave room to split up.',
 'Looking for a travel buddy for Japan? See the 2027 cherry blossom forecast for six cities, a simple first route, train and luggage tips, and what to agree on first.',
 'lake', '''
<p class="lead">Japan is one of the easiest countries to travel alone and one of the best to share: more dishes on the table, someone to read the platform signs with, and a friend for the karaoke room.</p>
<h2>Four things to agree on first</h2>
<ul><li><strong>Pace.</strong> Days here run on walking. Say honestly whether you mean 10,000 steps or 30,000.</li><li><strong>Food.</strong> Is it convenience-store breakfasts and one special dinner, or a reservation every night?</li><li><strong>Rooms.</strong> Budget hotel rooms are often very small. Two people with two suitcases may be happier in two singles.</li><li><strong>Interests.</strong> Temples, food, anime, hiking or trains. You only need one or two in common if you’re happy to split up.</li></ul>
<h2>A simple first route</h2>
<p>With ten to fourteen days, many first-timers go Tokyo, then Kyoto, then Osaka, with one quieter stop between, such as Hakone or Kanazawa. It’s easy to join for part of it. A buddy can meet you in Kyoto and leave from Osaka.</p>
<h2>Travel light, or plan for the big bag</h2>
<p>On some bullet train lines, a suitcase of 160 cm or more in total (length, width and height added together) needs a seat with reserved luggage space. Check <a href="https://global.jr-central.co.jp/en/info/oversized-baggage" rel="noopener">JR Central’s rules</a> before you book. Many travelers send big bags ahead by delivery service and carry a day bag.</p>
<h2>When to go together</h2>
<p>Cherry blossom season in spring and the autumn leaves are the famous times, so rooms go early and cost more. Golden Week is very busy with local travelers. In 2027 the <a href="https://www.nippon.com/en/japan-data/h02794/" rel="noopener">public holidays</a> are April 29 and May 3 to 5, and many people take the Friday off to make it seven days. Book trains and rooms well ahead, or stay in one city that week. If your dates can move, early summer and early December are calmer.</p>
<h2>Cherry blossom dates for 2027</h2>
<p>The first forecast is out, and it says the flowers will be early in most places. These dates are from the <a href="https://n-kishou.com/corp/news-contents/sakura/?lang=en" rel="noopener">Japan Meteorological Corporation</a>, published on December 17, 2026. It updates them through the winter, so look again before you book anything you can’t change.</p>
<table><thead><tr><th>Where</th><th>First flowers</th><th>Full bloom</th><th>Full bloom, against an average year</th></tr></thead><tbody><tr><td>Tokyo</td><td>March 19</td><td>March 27</td><td>4 days early</td></tr><tr><td>Hiroshima</td><td>March 21</td><td>March 31</td><td>3 days early</td></tr><tr><td>Osaka</td><td>March 24</td><td>March 31</td><td>4 days early</td></tr><tr><td>Kyoto</td><td>March 24</td><td>April 1</td><td>3 days early</td></tr><tr><td>Sendai</td><td>March 31</td><td>April 5</td><td>8 days early</td></tr><tr><td>Sapporo</td><td>April 20</td><td>April 23</td><td>13 days early</td></tr></tbody></table>
<ul><li><strong>Only got one week?</strong> On this forecast, March 27 to April 3 covers Tokyo, Kyoto and Osaka. Start in Tokyo and finish in Kyoto.</li><li><strong>Can’t go until April?</strong> Go north. Sendai is about a week behind Tokyo, and Sapporo is nearly four weeks behind.</li><li><strong>Leave room for it to be wrong.</strong> A warm or cold spell moves the dates, and rain can end it early. Choose a trip you’d enjoy without the flowers, and rooms you can cancel.</li><li><strong>Going with someone?</strong> Decide who moves if the forecast does. One of you may have fixed days off.</li></ul>
<h2>On in 2027: a six-month garden show near Tokyo</h2>
<p><a href="https://expo2027yokohama.or.jp/en/" rel="noopener">GREEN×EXPO 2027</a> runs in Yokohama from March 19 to September 26. An adult day ticket is <a href="https://expo2027yokohama.or.jp/en/tickets-index/" rel="noopener">5,500 yen</a>, and you reserve your date. If you like plants, go. If one of you doesn’t, it’s a perfect day to split up.</p>
<h2>What’s cheaper with two, and what isn’t</h2>
<ul><li><strong>Cheaper:</strong> twin rooms, traditional inns, taxis late at night, a rental car in the countryside, and dinners made for sharing.</li><li><strong>The same:</strong> trains, museums and noodles.</li><li><strong>The rail pass is per person,</strong> and it only pays off if you cover a lot of ground in one week. In December 2026 the seven-day pass was <a href="https://japanrailpass.net/en/purchase/price/" rel="noopener">50,000 yen on the official site and 53,000 through an agency</a>. Add up your single tickets first. For Tokyo, Kyoto and Osaka they usually cost less.</li></ul>
''' + SHARE('japan') + '''<h2>Two costs that changed in 2026</h2>
<ul><li><strong>Tax-free shopping.</strong> Since November 1, 2026, you <a href="https://www.mlit.go.jp/kankocho/tax-free/page01_000001_00028.html" rel="noopener">pay the full price in the shop</a> and get the tax back when you leave. You need to spend 5,000 yen or more, before tax, in one shop in one day, and leave within 90 days. At the airport, go to the tax-free machine <strong>before you check your bags</strong>, with everything you bought still with you.</li><li><strong>Kyoto’s hotel tax.</strong> It’s <a href="https://kyoto.travel/en/news/tax-change/" rel="noopener">per person, per night</a>, so sharing a room doesn’t halve it. Since March 2026 it’s 200 yen if your share of the room is under 6,000 yen, 400 yen up to 19,999 and 1,000 yen up to 49,999. Above that it’s 4,000 or more. Tokyo’s goes up in April 2027. <a href="../group-trip-budget-template/#citytax">Work out both for your dates</a>.</li></ul>
<h2>Plan to split up</h2>
<p>It’s a very good country to be apart in for a day. Choose a meeting point and a time, share your locations, and compare notes over ramen. You can fill in the immigration and customs forms online before you fly, with the Japanese government’s Visit Japan Web. It’s quicker than writing on your knee. Check your medicines before you pack, because <a href="https://www.gov.uk/foreign-travel-advice/japan/safety-and-security" rel="noopener">some common ones are illegal in Japan</a>. And expect to pay <a href="https://www.japan.travel/en/plan/international-tourist-tax/" rel="noopener">3,000 yen to leave</a>. It went up from 1,000 in July 2026. Check entry rules and travel advice on the <a href="https://www.japan.travel/en/plan/" rel="noopener">official Japan travel site</a>. Stopping somewhere on the way? Here’s <a href="../trip-planning-checklist/">which countries want an online permit</a>.</p>
<h2 id="women">Is Japan safe for solo female travelers?</h2>
<p>It’s about as easy as solo travel gets, and eating alone is completely normal. <a href="https://www.gov.uk/foreign-travel-advice/japan/safety-and-security" rel="noopener">The British government</a> says sexual assault is rare but can happen. What it does warn about is packed commuter trains, where women have been touched or filmed.</p>
<ul><li><strong>Look for the women-only cars.</strong> Many city lines have them at rush hour, marked on the platform.</li><li><strong>If someone touches you, shout.</strong> That’s what the police advise. Then ask another passenger to call the staff.</li><li><strong>In nightlife streets, don’t follow anybody who invites you into a bar.</strong> Spiked drinks and card fraud are reported more often now.</li></ul>''',
 [('Is Japan safe for solo female travelers?', 'Yes, it’s one of the easier places to travel alone as a woman. The British government says sexual assault is rare but can happen, and warns about touching on crowded commuter trains. Use the women-only cars at rush hour and avoid bars whose staff stop you in the street.'),
  ('When is cherry blossom season in Japan in 2027?', 'The first forecast, from December 17, 2026, has full bloom around March 27 in Tokyo, March 31 in Osaka and April 1 in Kyoto. Sapporo is around April 23. The Japan Meteorological Corporation updates it through the winter.'),
  ('Is Japan good for solo travelers?', 'Yes. Public transport is excellent and eating alone is completely normal. A buddy mostly adds shared dishes, shared rooms and company in the evenings.'),
  ('How do I find someone to travel to Japan with?', 'Fix your dates, a rough route and a daily budget, then look for people with the same weeks. Try a video call, and start with a few days together before you commit to the whole trip.')],
 ('Going to Japan? Post your dates and see who wants to come.', 'Find a buddy for Japan')),

('travel-buddy-for-thailand', 'Find a Travel Buddy for Thailand: Islands, Seasons, Safety', 'Find a travel buddy for Thailand',
 'Pick the right coast for your month, then find someone with the same plan.',
 'Looking for a travel buddy for Thailand? Which coast suits your dates, a two-week route, the new 30-day limit, the arrival card, and staying safe.',
 'sunset', '''
<p class="lead">Thailand is where a lot of people travel alone for the first time, and few stay alone for long. The trick is finding someone who wants the same Thailand: temples and night markets, quiet islands, or the full moon.</p>
<h2>Match your month to a coast</h2>
<p>The two sides of the south get their heaviest rain at different times. As a rough guide:</p>
<ul><li><strong>Andaman side</strong> (Phuket, Krabi, Koh Lanta): usually driest from about November to April.</li><li><strong>Gulf side</strong> (Koh Samui, Koh Phangan, Koh Tao): often wettest from about October to December.</li></ul>
<p>Around April 13 to 15 the whole country has a water fight for Songkran, the Thai New Year. It’s wonderful, and buses and rooms sell out. Weather varies from year to year, and some boats and hotels close in the wet months. Settle this with your buddy before anyone books an island.</p>
<h2>A two-week route that’s easy to share</h2>
<p>Bangkok for three nights, Chiang Mai for four, then one or two islands for a week. People often join for just the north or just the islands, so say which half you’re looking for company on. Here’s <a href="../find-a-backpacking-buddy/">how to find a backpacking buddy</a> for one leg.</p>
''' + SHARE('thailand') + '''<h2>What to agree on</h2>
<ul><li><strong>A daily number.</strong> <a href="https://www.nomadicmatt.com/travel-guides/thailand-travel-tips/" rel="noopener">Nomadic Matt’s guide</a> puts a backpacker’s day at about 1,750 baht and a mid-range one at 3,100, with islands costing more. A private room or a taxi is cheaper each when you split it. A dorm bed isn’t.</li><li>Hostel, guesthouse or resort.</li><li>Party nights: how many, if any.</li><li>Scooters. If one of you won’t ride, plan without them. Check your license and whether your insurance covers it.</li><li>Animals. Decide together what you’re comfortable visiting.</li></ul>
<h2>Check your days: 30, not 60</h2>
<p>Older guides may promise 60 days without a visa. That changed. The <a href="https://www.gov.uk/foreign-travel-advice/thailand/entry-requirements" rel="noopener">British government says</a> that from September 15, 2026, visitors using the visa exemption get up to 30 days, for tourism only. It also says that arriving by land that way is normally limited to two entries a year. That advice is written for British passports, so check the rule for yours. Here’s <a href="../trip-planning-checklist/">which countries want an online form, and what it costs</a>. If you and your buddy have different passports, check both before you plan a long trip.</p>
<h2>Going on to Cambodia?</h2>
<p>Don’t plan on the bus. When we checked on December 30, 2026, <a href="https://www.gov.uk/foreign-travel-advice/thailand" rel="noopener">the same advice</a> said that land crossings between Thailand and Cambodia were suspended after fighting along the border. It advised against all but essential travel within 20 km of it, and to some areas near the Malaysian border. Read the latest version before you book, because it can affect your insurance.</p>
<h2>2027 dates to plan around</h2>
<ul><li><strong>Songkran, April 13 to 15.</strong> The Thai New Year, and the biggest water fight on earth. Join in, with your phone in a sealed bag. Buses, trains and flights fill up for days on both sides, so book those first. Roads are at their most dangerous then, so it’s not the week for a scooter.</li><li><strong>Loy Krathong, in the middle of November.</strong> Little lights on the water. In Chiang Mai it comes with lanterns, and rooms go early.</li><li><strong>Christmas to early January.</strong> The islands cost the most, and many places ask for a minimum stay.</li></ul>
<h2>Before you fly</h2>
<p>Everyone who isn’t a Thai national has to register online with the Thailand Digital Arrival Card within three days before arriving. Use the official site, <a href="https://tdac.immigration.go.th" rel="noopener">tdac.immigration.go.th</a>, and check entry rules for your passport at the same time.</p>
<ul><li><strong>Leave your vape at home.</strong> They’re <a href="https://www.gov.uk/foreign-travel-advice/thailand/entry-requirements" rel="noopener">illegal in Thailand</a>, for visitors too, and you can be fined or held.</li><li><strong>A new visitor fee is coming.</strong> In December 2026 the <a href="https://prd.go.th/main/article/b67dcde1-107c-47f3-a6c2-c003eb4120e6" rel="noopener">Thai government approved</a> a charge of 450 baht each. It starts about six months after it’s formally published, for people arriving by air first. We couldn’t find a start date, so look again before you go.</li></ul>
<h2>Meet well</h2>
<p>Have a video call first, meet somewhere busy, and book your own first nights. Watch your drinks, especially at beach parties. Never leave your passport as a deposit for a scooter or a jet ski. Our <a href="../travel-buddy-safety/">safety checklist</a> has the rest.</p>
<p><strong>Save three numbers:</strong> 1155 for the Tourist Police, 191 for the police, and 1669 for an ambulance. They’re from the <a href="https://www.gov.uk/foreign-travel-advice/thailand/getting-help" rel="noopener">British government’s page</a>.</p>
<h2 id="women">Is Thailand safe for solo female travelers?</h2>
<p>It’s a classic first trip alone for good reason: people are used to you, and there’s company whenever you want it. <a href="https://www.gov.uk/foreign-travel-advice/thailand/safety-and-security" rel="noopener">The British government’s warnings</a> are about a few particular places and times. Assaults are most common at full moon parties and events like them, and near bars late at night.</p>
<ul><li><strong>Going to a full moon party?</strong> Go with people, and leave with them.</li><li><strong>Arrange your ride home before you go out,</strong> so you never have to accept a lift.</li><li><strong>Keep your drink with you,</strong> and expect bar drinks to be strong.</li><li><strong>Pick a women’s dorm or a small guesthouse</strong> for the first nights. Somebody there will be going where you’re going.</li></ul>''',
 [('Is Thailand safe for solo female travelers?', 'For most women, yes, and it’s a popular first solo trip. The British government says assaults are most common at full moon parties and near bars late at night. Go with people, plan your ride home first and keep your drink in sight.'),
  ('Is Thailand good for a first solo trip?', 'It’s one of the most popular choices: well-worn routes, lots of places to stay at every budget and plenty of other travelers. Take the usual care with money, drinks and scooters.'),
  ('How long do I need in Thailand?', 'Two weeks is comfortable for Bangkok, the north and one or two islands. With one week, choose either the north or the islands.')],
 ('Say which weeks and which coast, and find someone on the same plan.', 'Find a buddy for Thailand')),

('travel-buddy-for-portugal', 'Find a Travel Buddy for Portugal: Lisbon to the Algarve', 'Find a travel buddy for Portugal',
 'An easy eight-day route, train or car, and what to settle before you go.',
 'Looking for a travel buddy for Portugal? An easy eight-day route from Lisbon to the Algarve, train or rental car, and what to agree on first.',
 'waterfall', '''
<p class="lead">Portugal is small enough to share easily: a few days in a city, a drive along the coast, long lunches. It’s a good first trip with someone new, because you’re never far from a train back.</p>
<h2>An eight-day route</h2>
<ul><li><strong>Days 1 to 3, Lisbon.</strong> Hills, viewpoints and a day trip to Sintra. Separate rooms are easy here, so it’s a good place to meet.</li><li><strong>Days 4 and 5, the Alentejo coast.</strong> Quiet beaches and cliff walks. You’ll want a car.</li><li><strong>Days 6 to 8, the Algarve.</strong> Lagos for beaches and boats, or Tavira for something slower.</li></ul>
<p>If you’d rather have cities and wine, go north: Lisbon, Coimbra, Porto and the Douro valley, all by train.</p>
<h2>Train or car?</h2>
<p>Direct trains from Lisbon to Faro take about three hours on the faster service and three and a half on the Intercity, according to <a href="https://www.seat61.com/trains-and-routes/lisbon-to-faro-by-train.htm" rel="noopener">Seat 61</a>, which also explains the cheaper advance fares. Two people are fine by train. With three or more, or if you want the small beaches, a shared car starts to make sense. Many motorways have electronic tolls, so ask the rental company how they’re charged.</p>
''' + SHARE('portugal') + '''<h2>When to go</h2>
<p>July and August are hot, busy and at their most expensive on the south coast. Late spring and early autumn are easier for walking and for finding rooms together. The Atlantic is cold all year. Bring that up before someone plans five beach days.</p>
<h2>2027 dates to plan around</h2>
<ul><li><strong>Easter, March 26 to 28.</strong> Busy with visitors from Spain.</li><li><strong>June 12 and 13, Lisbon.</strong> St. Anthony’s night: grilled sardines, music and paper streamers in every old street. Book your room months before.</li><li><strong>June 23 and 24, Porto.</strong> St. John’s night, when strangers hit each other on the head with plastic hammers. It’s friendly. Go with somebody, or you’ll have nobody to hit.</li><li><strong>August.</strong> Portugal’s own holidays. The Algarve is full and dear, and some small city restaurants close.</li></ul>
<h2>Three things to know before you go</h2>
<ul><li><strong>You can answer the border questions early.</strong> Visitors from outside the EU now give fingerprints and a photo on arrival. Portugal is one of the few countries using the EU’s free <a href="https://travel-europe.europa.eu/en/ees/Travel-to-Europe-mobile-app" rel="noopener">Travel to Europe app</a> so far. Fill in the entry questions there in the 72 hours before you land. It’s optional, and you still go through the border check. The <a href="../travel-buddy-for-europe/">Europe guide</a> covers the 90-day limit and ETIAS, the online permit that hasn’t started yet.</li><li><strong>Pena Palace in Sintra sells tickets for a set date and time.</strong> Buy yours together on the <a href="https://www.parquesdesintra.pt/en/parks-monuments/park-and-national-palace-of-pena/" rel="noopener">official site</a>, and leave Lisbon earlier than feels necessary. Agree which ticket first: the €20 Essential Visit shows you only the newer part of the palace, and the €45 Complete Visit adds the old rooms. The park alone is €12, and you still get the view.</li><li><strong>The sea is stronger than it looks.</strong> The British government’s <a href="https://www.gov.uk/foreign-travel-advice/portugal/safety-and-security" rel="noopener">Portugal advice</a> says a red flag means stay out and a yellow one means only paddle. It also warns about rocks falling from cliffs, especially in the Algarve. Don’t put your towel underneath one.</li></ul>
<h2>What to settle first</h2>
<ul><li>Who drives, and that every driver is on the rental contract.</li><li>Surfing, hiking or lying down.</li><li>Late dinners. If one of you eats at six, say so.</li><li>Small extras, like Porto’s €3 each a night. <a href="../group-trip-budget-template/#citytax">Other cities charge too</a>.</li><li>How you’re splitting the car if someone joins halfway. The <a href="../split-trip-costs/">cost splitter</a> helps.</li></ul>''',
 [('Is Portugal good for solo travelers?', 'Yes. Lisbon, Porto and Lagos have plenty of places to stay with shared spaces, distances are short, and trains and buses link the main towns.'),
  ('Do you need a car in Portugal?', 'Not for Lisbon, Porto and the towns between them. For the Alentejo coast and small Algarve beaches, a car helps a lot, and it’s cheaper shared.')],
 ('Heading for Portugal? Post your dates and fill the car.', 'Find a buddy for Portugal')),
]
