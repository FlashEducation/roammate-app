from swaps import TABLE as SWAP_TABLE
from shares import table as SHARE
from say import APPS_TOOL, SAY_TOOL
"""A third set of guides: planning tools, common situations and more destinations. Same shape as more_guides.py."""

STEPS = [
    (120, 'Agree on dates, a place and a daily budget'), (110, 'Check passports: many countries want six months left on them'), (105, 'Check entry rules and visas on official sites'),
    (90, 'Book flights or trains'), (90, 'Book the one or two things that sell out'), (85, 'Book the first and last nights'), (75, 'Book travel insurance'), (60, 'Ask a doctor or travel clinic about vaccines and medicine'),
    (45, 'Book the rest of the rooms and the car'), (45, 'Driving abroad? Check if you need an International Driving Permit'), (21, 'Collect everyone’s emergency contact'), (14, 'Share the plan with someone at home'), (14, 'Refill prescriptions'),
    (10, 'Tell your bank, and check your phone plan abroad'), (7, 'Divide up the shared packing list'), (7, 'Copy your passport and bookings, and keep the copies apart'), (3, 'Check the weather and pack'), (3, 'Sort out the house: mail, pets, plants, trash'), (2, 'Save tickets and maps offline'), (1, 'Check in online and charge everything'), (0, 'Go'),
]
CHECKLIST = '''
<form class="tool" id="tool" aria-label="Trip planning checklist" data-keep>
 <label for="go">When do you leave?</label><input type="date" id="go">
 <ul class="checks" id="list" style="margin-top:18px">''' + ''.join(f'<li><label><input type="checkbox" data-d="{d}"><span>{t}</span></label></li>' for d, t in STEPS) + '''</ul>
 <p class="acts"><button type="button" class="btn dark" id="ics">Add the dates to my calendar</button><button type="button" class="btn plain" onclick="window.print()">Print</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),boxes=[...document.querySelectorAll('#list input')],el=(t,p={})=>Object.assign(document.createElement(t),p);
boxes.forEach(b=>{b.dataset.t=b.nextElementSibling.textContent});
const pad=n=>String(n).padStart(2,'0'),iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
const at=n=>{const [y,m,d]=$('go').value.split('-').map(Number);return y>1900?new Date(y,m-1,d-n):null};
const start=new Date();start.setDate(start.getDate()+120);$('go').value=iso(start);
function show(){const now=new Date();now.setHours(0,0,0,0);boxes.forEach(b=>{const d=at(+b.dataset.d),s=b.nextElementSibling;s.replaceChildren(b.dataset.t);if(d)s.append(el('small',{textContent:d<now?'Do this now':d.toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'})}))})}
$('ics').onclick=()=>{if(!at(0)){$('said').textContent='Choose the day you leave first.';return}
 const now=new Date();now.setHours(0,0,0,0);const day=d=>iso(d).split('-').join(''),stamp=new Date().toISOString().replace(/[-:]/g,'').slice(0,15)+'Z';
 const ev=boxes.filter(b=>!b.checked).map((b,i)=>{let d=at(+b.dataset.d);if(d<now)d=now;const e=new Date(d);e.setDate(e.getDate()+1);return['BEGIN:VEVENT','UID:'+b.dataset.d+'-'+i+'-'+day(at(0))+'@roamsquad.app','DTSTAMP:'+stamp,'DTSTART;VALUE=DATE:'+day(d),'DTEND;VALUE=DATE:'+day(e),'SUMMARY:Trip: '+b.dataset.t.replace(/([,;])/g,'\\\\$1'),'END:VEVENT'].join('\\r\\n')});
 const a=el('a',{href:URL.createObjectURL(new Blob([['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Roamsquad//Trip checklist//EN',...ev,'END:VCALENDAR',''].join('\\r\\n')],{type:'text/calendar'})),download:'trip-checklist.ics'});document.body.append(a);a.click();a.remove();$('said').textContent='Downloaded. Open the file to add the dates to your calendar.'};
$('go').onchange=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

ROOMS = '''
<form class="tool" id="tool" aria-label="Room split calculator">
 <div class="pair"><div><label for="total">Total price</label><input id="total" type="number" min="0" step="any" value="1200" inputmode="decimal"></div><div><label for="way">How to split</label><select id="way"><option value="person">By person</option><option value="room">By room</option></select></div></div>
 <label class="tick"><input type="checkbox" id="kids"> Kids are coming (they count as half)</label>
 <label class="tick"><input type="checkbox" id="part"> Someone’s staying fewer nights</label>
 <div id="rows"></div>
 <p class="acts"><button type="button" class="btn dark" id="more">Add a room</button></p>
 <div id="out" role="status"></div>
 <p class="acts"><button type="button" class="btn dark" id="copy">Copy for the group chat</button><span id="said" role="status"></span></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p);
const KIND=[['Best room',1.25],['Normal room',1],['Small room',.8],['Sofa bed or bunk',.6]];
const rooms=[{n:'Balcony room',p:2,k:0,c:0,t:3},{n:'Back bedroom',p:2,k:1,c:0,t:3},{n:'Living room',p:1,k:3,c:0,t:3}];
function rows(){$('rows').replaceChildren(...rooms.map((r,i)=>{const d=el('div',{className:'cost'});
 const n=el('input',{value:r.n,ariaLabel:'Room name'});n.oninput=()=>{r.n=n.value;show()};
 const k=el('select',{ariaLabel:'Kind of room, '+r.n});KIND.forEach(([t],j)=>k.append(el('option',{textContent:t,value:j,selected:j===r.k})));k.onchange=()=>{r.k=+k.value;show()};
 const x=el('button',{type:'button',className:'del',textContent:'Remove'});x.onclick=()=>{rooms.splice(i,1);rows()};d.style.gridTemplateColumns='1.2fr 1fr';d.append(n,k);
 const extra=(t,key,min,max)=>{const l=el('label',{textContent:t}),q=el('input',{type:'number',min,max,value:r[key],inputMode:'numeric'});q.oninput=()=>{r[key]=Math.min(max,Math.max(min,Math.floor(+q.value)||min));show()};l.append(q);return l};
 const kids=$('kids').checked,m=el('div',{className:'xt'});m.append(extra(kids?'Adults':'People','p',1,12));if(kids)m.append(extra('Kids','c',0,8));if($('part').checked)m.append(extra('Nights','t',1,60));m.append(x);d.append(m);return d}));show()}
const lines=()=>{const t=Math.max(0,+$('total').value||0),person=$('way').value==='person',c=r=>$('kids').checked?r.c:0,heads=r=>r.p+c(r)/2,w=r=>KIND[r.k][1]*(person?heads(r):1)*($('part').checked?r.t:1),all=rooms.reduce((a,r)=>a+w(r),0);
 return rooms.map(r=>{const m=t*w(r)/all,a=m/heads(r),kid=c(r),many=r.p+kid>1;return [(r.n||'Room')+': ',a.toFixed(2)+(kid?' per adult, '+(a/2).toFixed(2)+' per child':r.p>1?' each':'')+(many?' ('+m.toFixed(2)+' for the room)':'')]})};
const text=()=>'Who pays what for the house:\\n'+lines().map(l=>'• '+l.join('')).join('\\n')+'\\nWorked out at https://roamsquad.app/room-split-calculator/';
const copy=async()=>{const t=text();try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into your group chat.'}catch{const a=el('textarea',{value:t,rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren('Copy this: ',a);a.select()}};
function show(){const out=$('out');$('said').textContent='';$('copy').disabled=!rooms.length;
 if(!rooms.length){out.textContent='Add a room to start.';return}
 out.replaceChildren(...lines().map(([a,b])=>{const q=el('p');q.append(el('strong',{textContent:a}),b);return q}))}
$('total').oninput=$('way').onchange=show;$('kids').onchange=$('part').onchange=rows;$('copy').onclick=copy;$('more').onclick=()=>{rooms.push({n:'Room '+(rooms.length+1),p:2,k:1,c:0,t:3});rows()};$('tool').onsubmit=e=>e.preventDefault();rows();
}
</script>'''

ASKS = {
    'Dates and money': ['Which of these dates can you definitely do?', 'What could you spend per day, not counting flights?', 'What’s the most you’d pay for flights or trains?', 'By what date can you pay a deposit?'],
    'Where and how': ['City, beach, mountains or a bit of each?', 'How long would you spend traveling to get there?', 'Would you drive on this trip?', 'Own room, shared room or anything with a bed?'],
    'What you’re like': ['Early start or slow morning?', 'How many nights out would you want?', 'What’s the one thing you’d be sad to miss?', 'What do you not want to do?'],
    'Good to know': ['Any food you can’t or won’t eat?', 'Anything about health or access we should plan around? Only share what you’re comfortable with.', 'Is your passport valid for six months after the trip?', 'What would make you not come?'],
}
SURVEY = '<form class="tool" id="tool" aria-label="Group trip survey"><div id="make"><label for="trip">What’s the trip?</label><input id="trip" maxlength="60" placeholder="Lake weekend"><label for="dates" style="margin-top:16px">Dates to choose from</label><input id="dates" maxlength="120" placeholder="May 14 to 17, or May 21 to 24">' + ''.join(
    f'<h3>{h}</h3><ul class="checks pick">' + ''.join(f'<li><label><input type="checkbox"{" checked" if i == 0 or q.startswith("What would make you not") or q.startswith("What could you") else ""}><span>{q}</span></label></li>' for i, q in enumerate(qs)) + '</ul>' for h, qs in ASKS.items()) + '''
 <label for="own" style="margin-top:16px">Your own question</label><input id="own" maxlength="120" placeholder="Optional">
 <p class="acts"><button type="button" class="btn dark" id="share">Share a form to fill in</button><button type="submit" class="btn plain">Copy as plain questions</button></p></div>
 <div id="reply" hidden><h3 id="title"></h3><label for="me">Your name</label><input id="me" maxlength="30" autocomplete="given-name"><div id="qs"></div>
 <p class="acts"><button type="button" class="btn dark" id="answer">Copy my answers</button></p><p>Send them back to whoever sent you this. If you’d rather not share your budget with the group, send it privately. This page doesn’t save or send anything.</p></div>
 <p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),f=$('tool'),said=$('said'),boxes=[...f.querySelectorAll('.checks input')],q=b=>b.nextElementSibling.textContent,ask=(i,d)=>i===0?(d?q(boxes[0])+' ('+d+')':'Which dates can you definitely do?'):q(boxes[i]);
const put=async(t,ok)=>{try{await navigator.clipboard.writeText(t);said.textContent=ok}catch{const a=el('textarea',{value:t,rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';said.replaceChildren(a);a.select()}};
const PICK={1:['Under 50','50 to 100','100 to 200','Over 200','I’d rather tell you privately'],4:['City','Beach','Mountains','A bit of each'],5:['Up to 3 hours','Up to 6 hours','Any distance'],6:['Yes','Only short trips','No'],7:['My own room','A shared room','Anything with a bed'],8:['Early start','Slow morning','Depends on the day'],9:['None','One or two','Most nights'],14:['Yes','No','I’ll check']};
const days=d=>{const v=d.split(/\\s*(?:,\\s*or|[,;]|\\bor\\b)\\s*/i).map(x=>x.trim()).filter(Boolean);return v.length>1&&v.length<9&&v.every(x=>/[a-z]/i.test(x)&&/\\d/.test(x))?[...v,'None of them']:null};
const clean=(x,n)=>String(x==null?'':x).replace(/\\s+/g,' ').trim().slice(0,n);
let form=null;try{const h=new URLSearchParams(location.hash.slice(1)).get('s');if(h){const v=JSON.parse(h);if(Array.isArray(v)&&Array.isArray(v[2]))form={trip:clean(v[0],60),dates:clean(v[1],120),list:[...new Set(v[2])].filter(n=>Number.isInteger(n)&&boxes[n]),own:clean(v[3],120)}}}catch{}
if(form&&(form.list.length||form.own)){
 $('make').hidden=true;$('reply').hidden=false;$('title').textContent=form.trip?form.trip+': a few quick questions':'A few quick questions before we book';
 const asks=[...form.list.map(n=>ask(n,form.dates)),...(form.own?[form.own]:[])],picks=form.list.map(n=>n===0?days(form.dates):PICK[n]);
 $('qs').append(...asks.flatMap((t,i)=>{const l=el('label',{htmlFor:'a'+i,textContent:t});l.style.marginTop='16px';const w=el('input',{id:'a'+i,maxLength:300,autocomplete:'off'}),c=picks[i];if(!c)return[l,w];
  const many=form.list[i]===0,g=el('div',{id:'g'+i});g.setAttribute('role','group');g.setAttribute('aria-label',t);g.append(...c.map(x=>{const o=el('label',{className:'tick'}),b=el('input',{type:many?'checkbox':'radio',name:'g'+i,value:x});o.append(b,' '+x);return o}));w.placeholder='Anything to add?';return[l,g,w]}));
 $('answer').onclick=()=>{const n=clean($('me').value,30);if(!n){said.textContent='Add your name first.';return}const a=asks.map((t,i)=>{const on=[...document.querySelectorAll('#g'+i+' input:checked')].map(b=>b.value).join(', '),w=clean($('a'+i).value,300);return[t,on&&w?on+' ('+w+')':on||w]}).filter(x=>x[1]);if(!a.length){said.textContent='Answer at least one question.';return}
  put(n+(form.trip?' on '+form.trip:'')+':\\n'+a.map(([t,x])=>'• '+t+'\\n  '+x).join('\\n'),'Copied. Now send it back.')};
 f.onsubmit=e=>e.preventDefault();
}else{
 const picked=()=>boxes.flatMap((b,i)=>b.checked?[i]:[]),any=()=>picked().length||clean($('own').value,120)||(said.textContent='Tick at least one question.',0);
 $('share').onclick=async()=>{if(!any())return;const url=location.origin+location.pathname+'#s='+encodeURIComponent(JSON.stringify([clean($('trip').value,60),clean($('dates').value,120),picked(),clean($('own').value,120)])),t='Quick questions before we book. Takes two minutes:';
  if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({text:t,url});return}catch(e){if(e.name==='AbortError')return}}
  put(t+' '+url,'Link copied. Paste it into your group chat. Each person sends their answers back to you.')};
 f.onsubmit=e=>{e.preventDefault();if(any())put('Quick questions before we book:\\n'+[...picked().map(i=>ask(i,clean($('dates').value,120))),clean($('own').value,120)].filter(Boolean).map((t,i)=>(i+1)+'. '+t).join('\\n'),'Copied. Paste them into your group chat.')};
}
onhashchange=()=>location.reload();
}
</script>'''

DROPOUT = '''
<form class="tool" id="tool" aria-label="Trip cancellation share calculator">
 <div class="pair"><div><label for="cost">Shared bookings, total</label><input type="number" id="cost" min="0" step="any" value="1200" inputmode="decimal"></div><div><label for="n">People, counting them</label><input type="number" id="n" min="2" max="40" value="4" inputmode="numeric"></div>
 <div><label for="back">Refunded because they left</label><input type="number" id="back" min="0" step="any" value="0" inputmode="decimal"></div><div><label for="new">Paid by a replacement</label><input type="number" id="new" min="0" step="any" value="0" inputmode="decimal"></div></div>
 <div id="out" role="status"></div>
 <p class="acts"><button type="button" class="btn dark" id="copy">Copy a message to them</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p);
const val=i=>Math.max(0,+$(i).value||0),f=x=>x.toLocaleString('en-US',{minimumFractionDigits:x%1?2:0,maximumFractionDigits:2}),r=x=>Math.round(x*100)/100;
let msg='';
function show(){const n=Math.min(40,Math.max(2,Math.floor(+$('n').value)||2)),share=val('cost')/n,saved=val('back')+val('new'),owe=r(Math.max(0,share-saved)),more=r(owe/(n-1));
 $('said').textContent='';
 if(!val('cost')){msg='';$('copy').disabled=true;$('out').textContent='Put in what the shared bookings cost.';return}$('copy').disabled=false;
 $('out').replaceChildren(el('strong',{textContent:owe?'They’d owe '+f(owe):'They’d owe nothing'}),el('p',{textContent:owe?'If they pay it, nobody else pays more. If they don’t, everyone still going pays '+f(more)+' extra.':'The refund or the replacement covers their share, so nobody still going pays more.'}));
 msg=owe?'Sorry you can’t make it! Here are the numbers. The shared bookings are '+f(val('cost'))+', so your share is '+f(r(share))+'.'+(saved?' We’ve been able to recover '+f(saved)+'.':' None of it can be refunded so far.')+'\\nThat leaves '+f(owe)+'. If someone takes your place, or we get a refund, that comes off.':'Sorry you can’t make it! Your share of the bookings is covered, so you don’t owe anything.'}
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(msg);$('said').textContent='Copied. Change anything you like before you send it.'}catch{const a=el('textarea',{value:msg,rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
$('n').onchange=()=>{$('n').value=Math.min(40,Math.max(2,Math.floor(+$('n').value)||2));show()};$('tool').oninput=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

FIRST = [
    ('In the US', 'City', 'Chicago', 'Trains run from both airports into the center, and the lakefront is an easy walk by yourself.', 'an architecture tour on the river'),
    ('In the US', 'City', 'Boston', 'Small, old and walkable, with public transport from the airport.', 'a food walk in the North End'),
    ('In the US', 'Nature', 'Bar Harbor, Maine', 'Acadia National Park is next door, and a free bus runs from about June to mid-October, so you can manage without a car then. Check this year’s dates. You need a park pass.', 'a sunset boat trip'),
    ('In the US', 'Beach', 'San Diego', 'The airport is right by downtown, and there’s a trolley and plenty of beach to pick from.', 'a group surf lesson, or tacos at a counter'),
    ('Short flight', 'City', 'Montreal', 'A metro, long café mornings, and people who switch to English kindly.', 'a food tour in Mile End'),
    ('Short flight', 'City', 'Québec City', 'The old town is compact enough that getting lost takes effort.', 'an evening walking tour inside the walls'),
    ('Short flight', 'Nature', 'Banff, Canada', 'Shuttles run from Calgary airport and local buses reach many of the trails. You need a national park pass.', 'a small-group wildlife or hiking tour'),
    ('Short flight', 'Beach', 'San Juan, Puerto Rico', 'City and beach together, and US citizens don’t need a passport.', 'a salsa class for beginners'),
    ('Long flight', 'City', 'Edinburgh', 'A tram from the airport, one walkable center, and pubs where a solo dinner is ordinary.', 'a storytelling walk in the Old Town'),
    ('Long flight', 'City', 'Lisbon', 'A metro from the airport, and lots of other people traveling alone. Bring shoes for the hills.', 'a small-plates food tour'),
    ('Long flight', 'Nature', 'Reykjavik', 'Day tours collect you in town, so you see waterfalls without driving on ice.', 'an hour in a public hot pool, where people chat'),
    ('Long flight', 'Beach', 'Cascais, Portugal', 'A small seaside town on a direct train line from Lisbon.', 'a sunset walk along the seafront, then the train to Lisbon for dinner'),
]
FIRST_LIST = ''.join(f'<h3>{r}</h3><ul>' + ''.join(f'<li class="first" data-r="{r}" data-k="{k}"><strong>{n}.</strong> {w} First evening: {e}.</li>' for a, k, n, w, e in FIRST if a == r) + '</ul>' for r in dict.fromkeys(x[0] for x in FIRST))
FIRST_TOOL = '''
<form class="tool" id="tool" aria-label="First solo trip picker">
 <div class="pair"><div><label for="far">How far?</label><select id="far">''' + ''.join(f'<option>{r}</option>' for r in dict.fromkeys(x[0] for x in FIRST)) + '''</select></div><div><label for="kind">What sort of place?</label><select id="kind"><option>City</option><option>Nature</option><option>Beach</option></select></div></div>
 <div id="out" role="status"></div>
</form>
<script>
addEventListener('DOMContentLoaded',()=>{
const $=i=>document.getElementById(i);
const show=()=>{$('out').replaceChildren(...[...document.querySelectorAll('.first')].filter(l=>l.dataset.r===$('far').value&&l.dataset.k===$('kind').value).map(l=>{const p=document.createElement('p');p.append(...[...l.childNodes].map(n=>n.cloneNode(true)));return p}))};
$('far').onchange=$('kind').onchange=show;$('tool').onsubmit=e=>e.preventDefault();show();
});
</script>'''

PLANNING = [
('travel-buddy-apps', 'Best Travel Buddy Apps in 2027, Compared Honestly', 'Travel buddy apps compared',
 'Twenty places to find company, what each is for, and how to choose. We make one of them.',
 'Twenty travel buddy apps and sites compared by one of them: GAFFL, Workaway, Tourlina, NomadHer, Roamsquad and more. Plus what happened to TravBuddy.',
 'sunset', '''
<p class="lead">We make Roamsquad, so we’re not neutral. We’ve put what each service says about itself, linked to it, and told you when another one is the better choice. Checked on their own websites in December 2026 and on January 1, 2027.</p>
<h2>Which one is for you?</h2>''' + APPS_TOOL + '''
<h2>The short version</h2>
<ul><li><strong>You want a women-only space:</strong> NomadHer or Travel Ladies.</li><li><strong>You’re already there and want plans tonight:</strong> Nomadtable, or Hostelworld if you’re in a hostel.</li><li><strong>You want someone else to run the trip:</strong> WeRoad or JoinMyTrip. Here are <a href="../group-trips-in-your-30s-and-40s/">19 tour companies by age</a> and <a href="../solo-travel-groups-for-women/">15 with women-only trips</a>.</li><li><strong>You want company in your own city:</strong> Meetup.</li><li><strong>You want a buddy or a small group where both sides choose:</strong> Roamsquad, Tourlina or Mirotrip.</li><li><strong>You want the biggest crowd today:</strong> not us. Roamsquad is new, and the older ones have more people.</li></ul>
<h2>Apps for finding a person</h2>
<h3><a href="https://www.gogaffl.com/" rel="noopener">GAFFL</a></h3><p>Search a destination, look through trips, locals and nearby travelers, then connect and chat. It says it has had over 90,000 trips. Good for joining plans that already exist.</p>
<h3><a href="https://tourlina.com/" rel="noopener">Tourlina</a></h3><p>Enter a country and dates, then swipe. It began as a women-only app and says it has been open to men since 2024. It says its team checks every new user. Free to find a companion, with a paid upgrade.</p>
<h3><a href="https://nomadher.com/" rel="noopener">NomadHer</a></h3><p>Women only, with a camera check before anyone can send a message. It has travel buddy posts, meetups and paid experiences led by local women.</p>
<h3><a href="https://travelladies.app/" rel="noopener">Travel Ladies</a></h3><p>Women only. City chats for the places you’re going, travel buddies, and free stays with women who host.</p>
<h3><a href="https://www.womenwelcomewomen.org.uk/" rel="noopener">Women Welcome Women</a></h3><p>Women only, 18 and over, and older than the web: it began in Britain in 1984. Members visit each other at home, and a “Travel With Me” board is for finding someone to join a trip. It’s a membership, not an app. The suggested donation is £57 for the first year and £39 to renew.</p>
<h3><a href="https://nomadtable.app/" rel="noopener">Nomadtable</a></h3><p>Best for plans on the spot. Travelers near you post a dinner, a hike or a night out, and you tap join. You can also see who’ll be in a city on your dates and join its chat before you land. Women can make women-only plans. It says it has over two million users, which matters a lot for this kind of app.</p>
<h3><a href="https://www.workaway.info/en/community/travelbuddy" rel="noopener">Workaway</a></h3><p>Best for long, cheap trips. Members swap a few hours’ help for a bed, and thousands of them are also looking for a travel partner, which you can search by place. You need a membership to use it: $69 a year for one person.</p>
<h3><a href="https://us.trip.com/blog/travel-buddy/" rel="noopener">Trip.com Travel Buddies</a></h3><p>A free notice board inside the Trip.com booking app. Post a place, dates, budget and group size, or ask to join somebody’s plan. Everyone checks in with a phone number, and to post you need a flight booked with them. Good if you book there anyway.</p>
<h3><a href="https://www.hostelworld.com/blog/app-features/" rel="noopener">Hostelworld</a></h3><p>Best if you’re staying in hostels. Book a bed, and in the app you can join chats for your hostel and the whole city, free, from 14 days before you check in. Without a booking, you can pay for a Social Pass.</p>
<h3><a href="https://www.mirotrip.com/" rel="noopener">Mirotrip</a></h3><p>Post a trip with your dates, budget and pace, or see who’s going where. It says it’s free. You approve each person who asks to join, and people can show a badge for a checked ID. In December 2026 it said an Android app was still to come.</p>
<h3><a href="https://trespot.com/" rel="noopener">Trespot</a></h3><p>A travel dating and solo travel app, with city chats, meetups and an AI trip planner. Dating is for over-18s and stays off until you turn it on, so you can also use it to look for a travel buddy. You add a ticket or booking to get full access. Joining and matching are free.</p>
<h3><a href="https://www.fairytrail.app/" rel="noopener">Fairytrail</a></h3><p>A friend-making app for solo travelers and nomads, with a buddy finder and a meetup map. Free to start.</p>
<h3><a href="https://tripbff.com/" rel="noopener">TripBFF</a></h3><p>For solo travelers looking for friends. You add your interests and a wishlist of places, and it suggests people. There are groups, trip plans and nearby travelers too. Free, with paid subscriptions, and rated 18+.</p>
<h3><a href="https://goingsolo.app/" rel="noopener">Going Solo</a></h3><p>Location groups, a feed and shared trip plans, with buddy matching as a paid extra. It added identity checks in 2026. Rated 18+.</p>
<h3><a href="http://wesolo.com/" rel="noopener">We Solo</a></h3><p>Conversations by destination, plus trips you can invite people to. Its verified badge comes with paid membership, so a missing badge may only mean someone hasn’t paid. Rated 13+, so check ages.</p>
<h3><a href="https://backpackr.org/" rel="noopener">Backpackr</a></h3><p>An old name with new iPhone and Android apps. Its site offers a trips section for meeting people to travel with.</p>
<h3><a href="../">Roamsquad</a> (ours)</h3><p>Swipe on solo travelers and on open group trips. A trip has to like you back before you’re in, and nobody can message you until you’ve both said yes. Each trip has a group chat and shared costs. It’s free in the browser, with an optional paid plan. The weak spot: it’s new, so you may not find your destination yet, and there are no background checks.</p>
<h2>Services for joining a group</h2>
<h3><a href="https://www.joinmytrip.com/" rel="noopener">JoinMyTrip</a></h3><p>Small group trips led by “TripLeaders”, priced per trip. More choice than one tour company, and more structure than finding a stranger yourself.</p>
<h3><a href="https://www.weroad.com" rel="noopener">WeRoad</a></h3><p>Group tours by age range with a group leader, for people who mostly come alone. You pay a tour price and somebody else handles the details.</p>
<h3><a href="https://www.meetup.com/" rel="noopener">Meetup</a></h3><p>Not a travel app, but local hiking and travel groups are a great way to meet people before you go anywhere with them. Membership is free.</p>
<h2>Old names that have gone, or changed</h2>
<p>Lots of lists online still send you to these. We tried each one on January 1, 2027.</p>
<ul><li><strong>TravBuddy.</strong> Closed. It <a href="https://en.wikipedia.org/wiki/TravBuddy.com" rel="noopener">shut down on April 23, 2018</a>, and its address no longer opens.</li><li><strong>WAYN.</strong> Closed. <a href="https://en.wikipedia.org/wiki/WAYN_(website)" rel="noopener">Lastminute.com bought it in 2016</a>, and the old address now takes you there.</li><li><strong>Travel Buddies.</strong> The site at that name is now a travel blog with tour reviews. It doesn’t match people.</li><li><strong>Travello.</strong> Its address now opens a shop for tours and activities.</li><li><strong>Trip in Touch.</strong> The site is up, but it <a href="https://www.tripintouchapp.com/" rel="noopener">says it stopped its plans for an app</a>.</li><li><strong>Tripr, Globetrooper and Flip the Trip.</strong> None of their addresses opened for us.</li><li><strong>Wandermates.</strong> Its address is for sale.</li><li><strong>Travel Chums.</strong> Its address now opens a blog about small business.</li><li><strong>Travel Meet Date.</strong> Don’t visit it. The address now leads to a gambling site.</li></ul>
<h2>How to choose</h2>
<ol><li><strong>Search your real destination and month first,</strong> before you fill in a long profile. An app with nobody going to your place is no use to you, however nice it is. That includes ours.</li><li><strong>Check who can message you,</strong> and how you block someone.</li><li><strong>Read what “verified” means.</strong> A checked photo isn’t a background check.</li><li><strong>Look at what’s free.</strong> You should be able to see whether anyone suits you before you pay.</li></ol>
<p>Use two at once. Then, whichever finds your person, go through the <a href="../travel-buddy-safety/">safety checklist</a> and take the <a href="../travel-compatibility-quiz/">compatibility quiz</a> together.</p>''',
 [('What is the best app to find a travel buddy?', 'It depends on the trip. NomadHer is women-only, WeRoad and JoinMyTrip run group trips, Meetup is for local groups, and Roamsquad and Tourlina match you with people when both sides agree. Search your destination on two of them before you decide.'),
  ('Are travel buddy apps free?', 'Many let you look around and match for free and charge for extras. Group trips and tours charge per trip. Check the price inside the app before you sign up for anything paid.'),
  ('What happened to TravBuddy, and what can I use instead?', 'TravBuddy closed on April 23, 2018. It helped people find someone going to the same place at the same time. GAFFL works in a similar way today. Workaway has a travel partner search for its members, and Roamsquad matches you when both sides say yes.')],
 ('See whether anyone’s going your way. If not, post your trip and be the first.', 'Try Roamsquad free')),

('trip-planning-checklist', 'Trip Planning Checklist With Dates (Free, Printable)', 'Trip planning checklist',
 'Enter the day you leave and get a date for every job. Add it to your calendar.',
 'A free trip planning checklist with dates. Enter the day you leave, see what to do by when, then print it, add it to your calendar or open it in Excel or Sheets.',
 'canal', '''
<p class="lead">Put in the day you leave. Every job gets a date, and anything you should have done already says so. Add the lot to your calendar and stop thinking about it.</p>''' + CHECKLIST + '''
<p><strong>Planning with other people?</strong> <a href="../files/trip-planning-checklist.xlsx" download>Download the checklist for Excel and Google Sheets</a>. Change the day you leave and every date follows, with a column for whose job it is. Or <a href="../files/trip-planning-checklist.pdf">print it on one page</a>.</p>
<h2>The four that catch people out</h2>
<ul><li><strong>Passports.</strong> Some countries want six months left after you arrive, and renewing can take weeks. In the US it’s <a href="https://travel.state.gov/en/passports/apply/help/processing-time.html" rel="noopener">four to six weeks</a>, or two to three if you pay $60 more. The mail can add up to two weeks each way, so allow ten. Check everyone’s now, not only yours.</li><li><strong>Entry rules.</strong> A visa, an online form or neither, depending on your passport. Use the government’s own site. Lookalike sites charge for free forms. They change, too: Thailand cut its visa-free stay to 30 days in September 2026.</li><li><strong>Insurance.</strong> Buy it soon after you book, so you’re covered if you have to cancel. Check that it covers what you’ll actually do, scooters included.</li><li><strong>Driving.</strong> Many countries want an International Driving Permit as well as your license. Americans don’t need one for Canada or Mexico. In the US, <a href="https://www.usa.gov/international-drivers-license" rel="noopener">only AAA and AATA issue them</a>, and many other sites are scams.</li></ul>
<h2>Do you need an online permit?</h2>
<p>More countries now want a form before you fly, even if you don’t need a visa. Your airline can turn you away without it. These are the official sites and prices on January 1, 2027.</p>
<table><thead><tr><th>Going to</th><th>Form</th><th>Official price</th><th>Needed on a US passport?</th></tr></thead><tbody><tr><td>UK</td><td><a href="https://www.gov.uk/eta" rel="noopener">ETA</a></td><td>£20</td><td>Yes</td></tr><tr><td>United States</td><td><a href="https://esta.cbp.dhs.gov/" rel="noopener">ESTA</a></td><td>$40.62</td><td>No</td></tr><tr><td>Canada, by air</td><td><a href="https://www.canada.ca/en/immigration-refugees-citizenship/services/visit-canada/eta.html" rel="noopener">eTA</a></td><td>CAD 7</td><td>No</td></tr><tr><td>Australia</td><td><a href="https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/electronic-travel-authority-601" rel="noopener">ETA</a></td><td>AUD 20</td><td>Yes</td></tr><tr><td>New Zealand</td><td><a href="https://www.immigration.govt.nz/visas/new-zealand-electronic-travel-authority-nzeta/" rel="noopener">NZeTA</a></td><td>From NZD 17, plus a NZD 100 visitor levy</td><td>Yes</td></tr><tr><td>South Korea</td><td><a href="https://www.k-eta.go.kr/" rel="noopener">K-ETA</a></td><td>Waived for many</td><td>No, until the end of 2027</td></tr><tr><td>Thailand</td><td><a href="https://tdac.immigration.go.th/" rel="noopener">Arrival card</a></td><td>Free</td><td>Yes</td></tr><tr><td>Most of Europe</td><td><a href="../travel-buddy-for-europe/">ETIAS</a></td><td>€20 when it starts</td><td>Not yet</td></tr></tbody></table>
<ul><li><strong>Everyone needs their own.</strong> In the UK that includes babies. Ask the whole group for a screenshot of the approval.</li><li><strong>Apply before you book anything you can’t cancel.</strong> The UK says allow three working days, and New Zealand says 72 hours.</li><li><strong>Thailand’s is different.</strong> You fill it in during the three days before you arrive, so put it in your calendar.</li><li><strong>New passport?</strong> A Canadian eTA is tied to the old one, so you need a new one. Check the same for the others.</li></ul>
<p>Not on a US passport? The answer can be different for you, so start at the official link. If a site charges more than the price here, you’re probably on a lookalike.</p>
<h2>What to book early, and what can wait</h2>
<ul><li><strong>As soon as you know:</strong> anything with a limited number of places. Famous trails, small-group treks, a big house in school holidays, tickets for one particular night.</li><li><strong>Two to four months ahead:</strong> flights, the rental car, and the first and last nights.</li><li><strong>A month ahead:</strong> the rest of the rooms, most trains, and one good dinner.</li><li><strong>When you’re there:</strong> day trips, bikes, most museums, and anything that depends on the weather.</li></ul>
<p>If you’re not sure, book the version you can cancel and put the last free day in your calendar.</p>
<h2>Planning with a group</h2>
<p>Give each job one name, not “us”. Ask the awkward questions early with these <a href="../group-trip-survey-questions/">group trip survey questions</a>, agree on a number with the <a href="../group-trip-budget-template/">budget calculator</a>, and put the days in the <a href="../group-trip-itinerary-template/">itinerary template</a>.</p>
<h2>Changing planes in the Middle East?</h2>
<p>As of December 30, 2026, the <a href="https://www.gov.uk/foreign-travel-advice/japan" rel="noopener">British government’s travel advice</a> warns that trouble in the Middle East has closed airspace and delayed or canceled flights, even for people going somewhere else. Check the advice for every country you change planes in, ask your insurer what’s covered, and book the whole journey on one ticket if you can. Then a missed connection is the airline’s problem and not only yours.</p>
<h2>Leaving in two weeks?</h2>
<p>Do these five today: passport and entry rules, transport, the first night, insurance, and anything that sells out. Everything else can be worked out on the way.</p>''',
 [('How far in advance should I plan a trip?', 'Three to four months is comfortable for a trip abroad, mostly because of passports, visas and flight prices. A weekend away needs a week or two.'),
  ('What should I book first?', 'Check passports and entry rules, then book transport, then your first night. Those three fix the shape of the trip.'),
  ('Do Americans need an online permit to travel in 2027?', 'For the UK, Australia and New Zealand, yes. For Canada, no. South Korea has waived its K-ETA for Americans until December 31, 2027. Europe’s ETIAS hadn’t started on January 1, 2027. Apply only on the government’s own site.')],
 ('Jobs sorted. Is anyone coming with you?', 'Find travelers free')),

('room-split-calculator', 'Airbnb Split Calculator: Share the Cost by Room or Person', 'Room split calculator',
 'Best room, small room, sofa bed. See what each person should pay.',
 'Split an Airbnb, vacation rental or hotel fairly between couples and singles. Add your rooms and who’s in each, and see what each person should pay.',
 'lake', '''
<p class="lead">Two people get the balcony, one gets the sofa next to the fridge, and somebody suggests splitting the Airbnb evenly. Put the rooms in here instead.</p>''' + ROOMS + '''
<h2>By person or by room?</h2>
<ul><li><strong>By person</strong> suits a house you all share. Everyone pays for the kitchen, pool and living room, and pays a bit more or less for where they sleep.</li><li><strong>By room</strong> suits a hotel. A person alone in a double pays for the whole room, as they would at the front desk.</li></ul>
<h2>How the sum works</h2>
<p>A normal room counts as 1. The best room counts as 1.25, a small one 0.8 and a sofa bed 0.6. We multiply by the number of people if you split by person, then share out the total in those proportions. A child counts as half a person. If someone leaves early, we also multiply by the nights they stay. The weights are our suggestion, so talk about it if they don’t fit your house.</p>
<h2>An example, both ways</h2>
<p>A house costs 1,230. A couple takes the best room, one friend has a normal room, and another has the sofa bed.</p>
<ul><li><strong>By person:</strong> the couple pays 750 together, which is 375 each. The friend in the normal room pays 300, and the one on the sofa pays 180.</li><li><strong>By room:</strong> the couple pays 539 together, about 270 each. The normal room is 432, and the sofa is 259.</li></ul>
<p>It’s the same house and the same beds, and the person on the sofa pays 79 more. That’s why you choose the method before anybody sees the numbers.</p>
<h2>A deposit now, the rest later</h2>
<p>Split each payment the same way as the total. Say 410 of that 1,230 is due now, by person. That’s a third, so the couple pays 250 now and 500 later. The friend in the normal room pays 100, then 200. The one on the sofa pays 60, then 120. Put in the full price with cleaning, service fees and taxes, and leave out a deposit you’ll get back.</p>
<h2>If someone drops out</h2>
<p>Say the person on the sofa cancels and nothing is refunded. The couple goes from 750 to about 879, and the other friend from 300 to about 351. So decide before you book: does whoever leaves still owe their 180, or only if nobody takes the bed? Write it in a <a href="../group-trip-agreement/">group trip agreement</a>.</p>
<h2>A couple in one room, a friend alone in another</h2>
<p>This is the one that causes arguments. If you split by room, the friend pays double what each half of the couple does. If you split by person, the couple pays more for one bed. For a shared house, by person is usually kinder. For hotel rooms, by room is usually fairer. Pick before you see the prices.</p>
<h2>Settle it before you arrive</h2>
<p>Choose rooms and prices when you book, not in the hallway with your bags. If two people want the best room, let them bid for it. The extra comes off everyone else’s share. Four people in a 1,200 house pay 300 each. If one offers 60 more for the best room, they pay 360 and the others pay 280. For the rest of the trip, use the <a href="../split-trip-costs/">trip cost splitter</a>.</p>''',
 [('Should couples pay more for a shared vacation rental?', 'Each person using the house usually pays a share, so a couple pays two shares and may pay a little less each for sharing a bed. Agree on it before you book.'),
  ('How do you split a vacation rental with kids?', 'A common way is to count each child as half an adult, so a family of four counts as three. Babies in a travel crib often go free. Agree on the ages first, because a 16-year-old eats and showers like an adult.'),
  ('What if someone stays fewer nights?', 'Charge by the night: multiply each person’s share by the nights they stay. The people staying longer pay a bit more. If you only took the bigger house because of them, ask for a full share instead.'),
  ('How do you split a vacation rental with different rooms?', 'Rate each room, for example 1.25 for the best and 0.6 for a sofa bed, multiply by the people in it, and divide the total in those proportions. The calculator on this page does that.')],
 ('One more person makes every room cheaper.', 'Post your trip free')),

('group-trip-survey-questions', 'Group Trip Survey Template: 16 Questions and a Free Form', 'Group trip survey questions',
 'Tick the questions, share the form, and get answers back in the chat.',
 'A free group trip survey. Tick from 16 questions about dates, budget, rooms and pace, share the form with a link, and friends answer without an account.',
 'mountains', '''
<p class="lead">Ten minutes of questions now saves a week of “I’m easy, whatever everyone wants”. Nobody is easy. Tick the ones you need and share the link. Your friends get a short form, with no account and no app.</p>''' + SURVEY + '''
<h2>Ask for money answers in private</h2>
<p>Nobody wants to be first to say the hotel is too much. Ask for budgets one to one, then plan to the lowest number without saying whose it was.</p>
<h2>Give choices, not blank space</h2>
<p>The form does this for you. Most questions have answers to tap, and the dates you typed become choices. For your own questions, do the same. “Where shall we go?” gets silence. “Porto, Seville or neither?” gets an answer. Offer two or three options, and let people say none of them.</p>
<h2>Set a day for answers</h2>
<p>Say when you’ll decide, and then decide. “I’m booking on Sunday with whoever’s replied” works far better than a fourth reminder.</p>
<h2>Six questions are enough</h2>
<p>If you only ask six, ask these:</p>
<ol><li>Which of these dates can you definitely do?</li><li>What could you spend a day, not counting flights?</li><li>Would you share a room, and with whom?</li><li>Busy days, slow days or a bit of both?</li><li>What would you be sad to miss?</li><li>Is there anything I should know? Food, health, fear of boats.</li></ol>
<p>The last one matters more than it looks. People will write down what they’d never say in the group chat.</p>
<h2>What people really mean</h2>
<ul><li><strong>“I’m easy.”</strong> They have an opinion, and they’ll share it after you’ve booked. Ask them to pick between two.</li><li><strong>“Should be fine.”</strong> They haven’t asked for the time off.</li><li><strong>“How much is it roughly?”</strong> It’s probably too much. Follow up in private.</li><li><strong>“I’ll see closer to the time.”</strong> Count them out, kindly, and tell them they can join if there’s still a bed.</li></ul>
<h2>What to do with the answers</h2>
<ol><li>Cross out dates that don’t work for everyone who has to be there. The <a href="../find-a-date-that-works-for-everyone/">date finder</a> does it for you.</li><li>Take the lowest budget.</li><li>Plan one thing from everybody’s “sad to miss” list.</li><li>Put it in the <a href="../group-trip-itinerary-template/">itinerary template</a> and send that round.</li></ol>
<p>Want the fun version? Send the <a href="../travel-compatibility-quiz/">travel compatibility quiz</a> too.</p>''',
 [('What questions should I ask before a group trip?', 'Start with dates, daily budget, room type and pace. Then ask what each person would be sad to miss and what would make them not come.'),
  ('How do I get people to answer?', 'Keep it to five or six questions, offer choices, and set a day when you’ll book with whoever has replied.')],
 ('Half the group dropped out? Fill the seats with people who mean it.', 'Post your trip free')),

('how-to-travel-with-friends', 'How to Travel With Friends and Stay Friends: What to Say', 'How to travel with friends',
 'The small rules that save a friendship, and words for the awkward bits.',
 'How to travel with friends and stay friends, plus messages to copy: when they owe you money, are always late, cost too much or aren’t invited.',
 'santorini', '''
<p class="lead">You know your friends at dinner. You don’t know them at 6 a.m. in an airport with no coffee. Most trips that go wrong go wrong over small things nobody said out loud.</p>
<h2>What to say when it’s awkward</h2>
<p>Choose what’s happening, and copy a message you can send. Money and lateness can go in a text. For anything that might hurt, say it out loud and use this to plan your words.</p>''' + SAY_TOOL + '''
<h2>Before you book</h2>
<ul><li><strong>Say your number.</strong> Not “I don’t want to spend loads”, but 70 a day.</li><li><strong>Say your worst habit.</strong> “I’m slow in the morning” is charming in advance and infuriating on the day.</li><li><strong>Decide who decides.</strong> One person per day chooses. The others don’t complain, because tomorrow it’s them.</li><li><strong>Keep it small.</strong> Four is easy. Eight needs <a href="../group-trip-role-quiz/">an organizer</a> and a restaurant that takes bookings.</li></ul>
<h2>Put time apart in the plan</h2>
<p>Agree on one free afternoon every two or three days, before anyone needs it. When it’s in the plan, nobody is storming off. They’re going to look at a church.</p>
<h2>Handle money the same day</h2>
<p>Write every shared cost down when it happens, and settle at the end. Our <a href="../split-trip-costs/">trip cost splitter</a> does the sum. Don’t let one friend quietly pay for everything. They’re counting.</p>
<h2>When someone’s getting on your nerves</h2>
<ol><li>Eat something. Really.</li><li>Take two hours alone.</li><li>Say the small, specific thing: “Can we agree on a time to leave?” Leave their personality out of it.</li></ol>
<h2>The talk to have before you book</h2>
<p>Do it over a drink, in twenty minutes. Everybody answers, starting with whoever talks least.</p>
<ol><li>What would make this trip a good one for you? One thing.</li><li>What can you spend a day, without wincing?</li><li>When do you get up, honestly?</li><li>What do you really not want to do?</li><li>When did a trip annoy you before, and why?</li></ol>
<p>The last one is the most useful. People tell you exactly what they need, as a funny story.</p>
<h2>Friends who don’t know each other</h2>
<p>You’re the link, so you’ll feel responsible for everyone. Get them together once before you go, even on a call. Put people who’ve never met in the same car for the short drive and not the long one. Then stop hosting. By day two they’ll have a joke that you’re not in, and that’s what you wanted.</p>
<h2>When you’re home</h2>
<p>Settle the money within a week. Share the photos in one place. And if something did go wrong, say it once, kindly, before it turns into the reason you don’t go again.</p>
<h2>When it’s kinder to say no</h2>
<p>If one of you wants clubs and hostels and the other wants spas and silence, you can be great friends who don’t travel together. Do a long weekend, or meet for part of the trip. The <a href="../travel-compatibility-quiz/">compatibility quiz</a> is a painless way to find out.</p>''',
 [('How do I ask a friend to pay me back for a trip?', 'Privately, with the exact amount and a date: “Your share still open is $120. Could you send it by Friday?” Offer to check the sum together. If nothing happens, ask once more and suggest paying in parts.'),
  ('How do I tell a friend they’re not invited on a trip?', 'Tell them yourself, before they hear it from someone else. Keep it short, don’t list reasons, and suggest something you’d really like to do with them.'),
  ('Why do friends fall out on trips?', 'Usually money, pace and too much time together, and usually because nobody said what they wanted first. Agree on a daily budget and plan time apart.'),
  ('How many people is best for a trip with friends?', 'Three to five is easiest. You fit in one car, one table and one apartment, and it’s still possible to agree on dinner.')],
 ('Right trip, wrong friends? Meet people who want the same one.', 'Find travelers free')),

('friend-canceled-trip', 'Friend Backed Out of a Trip? Who Pays, Who Can Go', 'Your friend canceled the trip',
 'Work out their share, copy the message, and still go.',
 'Friend canceled or backed out of a trip? Work out their fair share, copy a kind message, and see which airlines and tours let someone else take their ticket.',
 'waterfall', '''
<p class="lead">First: that’s rotten, and you’re allowed to be annoyed. Second: don’t cancel anything tonight. You have more choices than it feels like. Start with the number. These amounts are only examples.</p>''' + DROPOUT + '''
<h2>In the first hour</h2>
<ol><li><strong>Find out what’s booked, and in whose name.</strong> Rooms, flights, car, tickets.</li><li><strong>Look up each cancellation deadline.</strong> Some rooms can still be canceled free until a day or two before.</li><li><strong>Don’t let them cancel a shared booking</strong> before you’ve checked it won’t cancel yours too.</li></ol>
<h2>Change it, don’t scrap it</h2>
<ul><li>Ask the hotel to switch two beds to one, or to move you to a smaller room.</li><li>Ask the airline about a name change or credit. Many tickets can’t be transferred, but asking is free.</li><li>If your friend is the main driver on the car, call the rental company before you arrive.</li><li>Read the insurance policy. Yours usually pays only if your friend’s reason is on its list, like a serious illness. A change of mind isn’t. And it pays your costs, not theirs.</li></ul>
''' + SWAP_TABLE + '''<h2>Booking by booking</h2>
<ul><li><strong>Their flight.</strong> On the big US airlines you usually can’t give a ticket to somebody else. Your friend may get a credit, usually in their own name. Southwest and JetBlue are kinder about that. Some low-cost airlines do sell name changes. Compare the fee with a new ticket first.</li><li><strong>The hotel.</strong> Often the easiest. If the room’s in your name, tell them who’s coming instead. If it’s in your friend’s, ask them to add your name before they do anything else, or you could arrive to no room.</li><li><strong>The vacation rental.</strong> Usually whoever booked it stays responsible, and some hosts want that person there. Check the site’s rules, and write to the host through it before you change who’s going.</li><li><strong>Concert and event tickets.</strong> Many can be sent to someone else in the app. Check whether the name is printed on them.</li><li><strong><a href="../group-trips-for-solo-travelers/">A group tour</a>.</strong> Read the terms for “transfer” or “substitute”. It depends where you booked. Some take a new person for a small fee up to a week before. Others treat a new name as canceling.</li></ul>
<h2>Who pays for what?</h2>
<p>A fair starting point: whoever drops out still covers their share of anything that can’t be refunded or refilled. If you find someone to take the place, that share comes off. If they’re ill or grieving, you may decide not to ask at all, and that’s for the group to agree on. Otherwise send the numbers, not a paragraph:</p>
<ul><li>“The room’s 240 and can’t be refunded, so your half is 120. If I find someone to take it, you won’t owe me anything.”</li></ul>
<h2>Go alone</h2>
<p>It’s often a better trip than you expect. Keep the plan, drop the bits that only they wanted, and book something with other people for the first evening. Here’s a gentle guide to a <a href="../first-solo-trip/">first solo trip</a>.</p>
<h2>Or fill the seat</h2>
<p>Post the exact trip: dates, place, what’s paid, what it costs to join. It’s easier to find someone for a real plan leaving soon than for a vague idea. Don’t skip the checks because you’re in a hurry. Have the video call, offer separate rooms, and use the <a href="../travel-buddy-safety/">safety checklist</a>.</p>
<h2>Next time</h2>
<p>Agree on a drop-out date before anyone pays (our <a href="../group-trip-agreement/">group trip agreement</a> has a line for it), and book rooms you can cancel. It’s the least fun sentence in the group chat, and the most useful.</p>''',
 [('Can I use my friend’s plane ticket if they cancel?', 'Usually not on the big US airlines, where tickets can’t be passed on. Frontier, Ryanair, easyJet, Jet2 and Wizz Air sell name changes. Compare the fee with a new ticket first.'),
  ('Should my friend pay if they cancel a trip?', 'It’s reasonable for them to cover their share of anything that can’t be refunded or refilled. If someone takes their place, that share should come off.'),
  ('Should I still go if my friend cancels?', 'If you feel safe and can afford the change in cost, often yes. Rework the rooms, drop what you don’t fancy alone, and plan company for the first evening.')],
 ('You’ve got a plan and an empty seat. Someone’s looking for exactly that.', 'Fill the seat free')),

('first-solo-trip', 'First Solo Trip: 12 Easy Places to Go and How to Start', 'Your first solo trip',
 'Twelve easy places, what to book, and what to do on the first evening.',
 'Where to go on your first solo trip: 12 easy places from the US, with a picker, what to do on the first evening, what to book and simple safety habits.',
 'canal', '''
<p class="lead">Nobody feels ready. You get ready at about lunchtime on day two, when you realize you’ve been fine for a whole day. The trick is making that first day easy.</p>''' + FIRST_TOOL + '''
<h2>Pick somewhere easy, not impressive</h2>
<p>Save the big adventure for trip three. Put it on your <a href="../travel-bucket-list/">bucket list</a> and leave it there for now. For the first one, look for:</p>
<ul><li>A direct journey that arrives in daylight.</li><li>A center you can walk around.</li><li>A language you can manage, or a place used to visitors. <a href="../travel-buddy-for-greece/">Greece</a> is a gentle start.</li><li>Three to five nights. Long enough to get over the wobble, short enough not to mind if you hate it.</li></ul>
<p>It can be a city two hours from home. That counts. If you’re going by air, here’s <a href="../flying-alone-first-time/">what happens at the airport, in order</a>.</p>
<h2>Twelve easy first trips from the US</h2>
<p>We picked these because you can get from the airport and around without driving, and because eating or touring alone is ordinary there. Check seasons, entry rules and prices before you book.</p>''' + FIRST_LIST + '''
<h2>What you need with a US passport</h2>
<ul><li><strong>Chicago, Boston, Bar Harbor, San Diego, San Juan:</strong> no passport.</li><li><strong>Montreal, Québec City, Banff:</strong> <a href="https://www.canada.ca/en/immigration-refugees-citizenship/services/visit-canada/entry-requirements-country.html" rel="noopener">a valid passport</a> if you fly.</li><li><strong>Edinburgh:</strong> a passport and a UK ETA, an online permit. It costs £20. You usually hear within a day, but allow three working days. Use <a href="https://www.gov.uk/eta/apply" rel="noopener">gov.uk</a>, not a lookalike site.</li><li><strong><a href="../travel-buddy-for-portugal/">Lisbon</a>, Cascais, <a href="../travel-buddy-for-iceland/">Reykjavik</a>:</strong> a passport. ETIAS, a new European permit, hadn’t started when we checked on January 1, 2027, and has no date yet. The <a href="../travel-buddy-for-europe/">Europe guide</a> has more.</li></ul>
<h2>Book four things and leave the rest</h2>
<ol><li>Transport there and back.</li><li>Every night, in one place, in a busy area with recent reviews.</li><li>How you get from the station or airport to the door.</li><li>One thing with other people on the first evening: a food tour, a class, <a href="../hostel-etiquette/">a hostel dinner</a>.</li></ol>
<h2>Eating alone</h2>
<p>It’s only strange the first time. Sit at the bar or by the window, bring something to read, and have your big meal at lunch, when half the room is on their own. Nobody is looking. They’re on their phones. Shy? These <a href="../solo-travel-tips/">solo travel tips</a> are for you.</p>
<h2>Small habits that keep you safe</h2>
<ul><li>Send someone at home your address and a daily hello.</li><li>Keep a second bank card and a little cash apart from your wallet.</li><li>Don’t announce that you’re alone. “I’m meeting a friend” is a fine answer.</li><li>If a place feels wrong, pay and go. You owe nobody a reason.</li></ul>
<p>Read your government’s advice for the place before you book.</p>
<h2>The wobble</h2>
<p>Most people have an hour, usually early evening, when they wonder why they came. Eat, walk somewhere busy, call someone. It passes. If it doesn’t, you can go home early, and that isn’t failing either.</p>
<h2>Solo doesn’t have to mean alone all day</h2>
<p>Plenty of people travel solo and share the good bits. You can do it at any age, too: here’s <a href="../solo-travel-over-50/">solo travel over 50</a>. Here’s <a href="../make-friends-while-traveling/">how to make friends while traveling</a>.</p>''',
 [('Where should I go for my first solo trip?', 'Somewhere easy to reach, walkable and used to visitors, for three to five nights. A city a couple of hours from home is a perfectly good first one. From the US, Chicago, Boston, Montreal, Edinburgh and Lisbon are all gentle starts.'),
  ('Is it normal to be nervous before a solo trip?', 'Yes. Most people are, especially the night before and on the first evening. Planning that evening in advance helps the most.')],
 ('Go solo, and still know someone when you land.', 'Meet travelers free')),

('travel-buddy-for-vietnam', 'Find a Travel Buddy for Vietnam: North, South or Both', 'Find a travel buddy for Vietnam',
 'Where to look, which region suits your month, and how to share the ride.',
 'Where to find a travel buddy for Vietnam, a post to copy, which region suits your month, a two-week route that’s easy to join, and motorbike rules.',
 'mountains', '''
<p class="lead">Vietnam is long and thin, so almost everyone is on the same road, going up it or down it. That makes it one of the easiest places to find someone, as long as you’re going the same way.</p>
<h2>Match your month to a region</h2>
<p>There isn’t one season for the whole country. Vietnam’s tourism board says <a href="https://vietnam.travel/things-to-do/weather-and-climate-vietnam/" rel="noopener">March to May has the best weather countrywide</a>. For other months, it suggests roughly:</p>
<ul><li><strong>Hanoi:</strong> April to June, or September to December.</li><li><strong>Hoi An:</strong> February to August. Storms can hit the central coast from about September.</li><li><strong>Ho Chi Minh City:</strong> December to April.</li></ul>
<p><strong>Watch out for Tết,</strong> the Lunar New Year. In 2027 it falls on Saturday, February 6, and <a href="https://www.vietnamtourism.com/en/tet-dates" rel="noopener">the official break runs from February 4 to 10</a>. Many shops and restaurants close, and trains and buses fill with people going home. It’s lovely if you’re settled in one place, and hard work if you’re moving every day.</p>
<h2 id="who">Where to find someone going to Vietnam</h2>
<ul><li><strong>Roamsquad.</strong> <a href="../">Put in Vietnam and your dates</a>. It’s free, and you only talk once you’ve both said yes.</li><li><strong>The chat for your first hostel.</strong> Book a bed through Hostelworld and its app lets you into <a href="https://www.hostelworld.com/blog/app-features/" rel="noopener">a chat for that hostel and one for the city</a>, from 14 days before you check in. Say “Hanoi, going south” or “Ho Chi Minh City, going north” first. It saves a lot of messages.</li><li><strong>A group where everyone came alone.</strong> G Adventures’ <a href="https://www.gadventures.com/trips/solo-ish-vietnam/AVHA/" rel="noopener">Solo-ish Vietnam</a> takes 11 days from Hanoi to Ho Chi Minh City, with a night on a boat and a night train. It’s for anyone 18 or over. You share with someone of the same sex, with no single supplement.</li></ul>
<p>Only want company for a morning? <a href="https://hanoikids.org/" rel="noopener">Hanoikids</a> is a club of students who show visitors around Hanoi for free. You pay for entry, food and any taxis, for them as well as you. Book on their site, and allow up to three days for a reply.</p>
<h2>Two weeks that are easy to join</h2>
<ol><li>Hanoi and Ha Long Bay, four nights.</li><li>Hue and Hoi An, five nights.</li><li>Ho Chi Minh City and the Mekong Delta, four nights.</li></ol>
<p>The night train or a short flight links them. Say clearly which way you’re going and where someone could hop on. People often join for just the middle.</p>
<h2>Talk about motorbikes first</h2>
<p>This is the question that splits groups here. The British government’s <a href="https://www.gov.uk/foreign-travel-advice/vietnam/safety-and-security" rel="noopener">travel advice</a> says not to hire one if you’re not an experienced rider, and that driving without third-party insurance is illegal. The license you need depends on where yours is from, so check before you pay for a bike. If one of you doesn’t want to ride, a driver or a day tour covers the same roads.</p>
<h2>What else to agree on</h2>
<ul><li>Night trains and sleeper buses: yes, or never again?</li><li>Hostels, homestays or hotels.</li><li>Ha Long Bay: day trip or a night on a boat. Cabins are usually priced for two, so this is where a buddy saves you money.</li><li>How long you’ll stop to have clothes made in Hoi An.</li></ul>
''' + SHARE('vietnam') + '''<h2>What’s worth sharing</h2>
<ul><li><strong>A night on a boat</strong> in Ha Long or Lan Ha Bay. The biggest saving, because cabins are sold for two.</li><li><strong>A driver over the Hai Van Pass,</strong> between Hue and Hoi An. You stop where you like, and it’s split by the car.</li><li><strong>The Ha Giang loop on the back of a bike.</strong> You each have your own rider. It’s three days of mountains, and you’ll want someone to talk to about it.</li><li><strong>A room with air conditioning.</strong> For two it’s barely more than two dorm beds.</li><li><strong>Dinner.</strong> Order four things and swap.</li></ul>
<h2>Before you go</h2>
<p>Whether you need a visa depends on your passport. Use your own government’s advice, and the official e-visa site it links to, because lookalikes charge more. Flying into Ho Chi Minh City? Vietnam now encourages everyone to fill in a digital arrival card before landing there. The British government’s <a href="https://www.gov.uk/foreign-travel-advice/vietnam/entry-requirements" rel="noopener">Vietnam page</a> said in December 2026 that it wasn’t compulsory yet, but could be. Then go through the <a href="../travel-buddy-safety/">safety checklist</a>.</p>
<h2 id="women">Is Vietnam safe for solo female travelers?</h2>
<p>Mostly yes, and women traveling alone are a common sight. The warnings are about getting home and walking alone at night. <a href="https://www.gov.uk/foreign-travel-advice/vietnam/safety-and-security" rel="noopener">The British government</a> says women have been groped while walking alone, and that serious assaults are often linked to unlicensed taxi drivers.</p>
<ul><li><strong>Book every ride in an app,</strong> Grab or XanhSM, for the whole journey. Don’t take one from someone who says they work for Grab.</li><li><strong>Save your hotel on your map</strong> before you go out, with the address in Vietnamese.</li><li><strong>Buy your own drinks</strong> and keep them in sight.</li><li><strong>Get hotels to call the taxi</strong> if your phone has died.</li></ul>''',
 [('Is Vietnam safe for solo female travelers?', 'Mostly yes, with care at night. The British government warns about unlicensed taxi drivers and about women being groped while walking alone. Use Grab or XanhSM for the whole trip, keep your drink in sight and save your hotel’s address on your phone.'),
  ('How do I find someone to travel to Vietnam with?', 'Decide your weeks and whether you’re going north to south or south to north. Then look on Roamsquad, or in the chat for your first hostel. Ask someone to join for one leg first, such as Hanoi to Hoi An, and carry on together if it works.'),
  ('How long do you need in Vietnam?', 'Two weeks covers the north, center and south at a fair pace. With one week, choose one region and stay there.'),
  ('Is Vietnam good for solo travelers?', 'Yes. The route is well worn, there are places to stay at every budget, and it’s easy to meet people going the same way. Traffic is the main thing to be careful about.')],
 ('Heading north or south? Post your dates and find someone going the same way.', 'Find a buddy for Vietnam')),

('travel-buddy-for-bali', 'Find a Travel Buddy for Bali: Areas, Seasons and Costs', 'Find a travel buddy for Bali',
 'Where to look, which area suits you both, and how to share a villa.',
 'Where to find a travel buddy for Bali, a post to copy, which area suits you both, when to go, and what to agree on before you share a villa.',
 'sunset', '''
<p class="lead">Two people can both say “let’s do Bali” and mean completely different islands: surf and bars, or rice fields and yoga. Sort that out first and you’re most of the way there.</p>
<h2 id="who">Where to find someone going to Bali</h2>
<ul><li><strong>Roamsquad.</strong> <a href="../">Put in Bali and your dates</a>. It’s free, and you only talk once you’ve both said yes. Name your area too, because “Bali” alone tells people very little.</li><li><strong>A surf camp, if you want company from the first morning.</strong> <a href="https://www.lapointcamps.com/surfcamp/bali/" rel="noopener">Lapoint in Canggu</a> says about 40% of its guests come alone, and most are between 18 and 35. It has four-bed dorms, takes beginners, and sells four-day stays as well as full weeks.</li><li><strong>A group where everyone came alone.</strong> G Adventures’ <a href="https://www.gadventures.com/trips/solo-ish-bali/AEUN/" rel="noopener">Solo-ish Bali</a> takes ten days from Ubud to Sanur, with a sunrise volcano walk and a few nights on Nusa Lembongan. It’s for anyone 18 or over. You share with someone of the same sex, with no single supplement, or pay more for your own room.</li><li><strong>The chat for your hostel.</strong> Book a bed through Hostelworld and its app lets you into <a href="https://www.hostelworld.com/blog/app-features/" rel="noopener">a chat for that hostel and one for the city</a>, from 14 days before you check in. Use it to fill the car when you hire a driver for the day.</li></ul>
<h2>Pick your Bali</h2>
<ul><li><strong>Canggu and Seminyak:</strong> surf, cafes, nights out, traffic.</li><li><strong>Ubud:</strong> rice fields, classes, waterfalls, early nights.</li><li><strong>Uluwatu:</strong> cliffs, beaches and stronger waves.</li><li><strong>Amed and the north:</strong> <a href="../find-a-dive-buddy/">diving</a>, quiet and not much else.</li><li><strong>Nusa Penida, Lembongan and the Gilis:</strong> a boat ride away, good for a few days.</li></ul>
<p>Two areas in a week is plenty. Distances look short on the map, and the roads aren’t.</p>
<h2>Ten days that two people can agree on</h2>
<ol><li><strong>Ubud, four nights.</strong> Start here, because it’s calmer. A cooking class, a waterfall, a rice-field walk before nine, and one day with a driver.</li><li><strong>Nusa Penida or Lembongan, two nights.</strong> Stay over, and see the cliffs after the day boats leave.</li><li><strong>Uluwatu or Canggu, three nights.</strong> Cliffs and sunsets, or surf lessons and people. This is where the two Balis meet, so toss a coin.</li><li><strong>Near the airport, one night,</strong> if you fly early. The traffic has made better people than you miss a plane.</li></ol>
''' + SHARE('bali') + '''<h2>What’s worth sharing</h2>
<ul><li><strong>A driver for the day.</strong> The price is for the car. For three or four people it’s less than a round of cocktails each.</li><li><strong>A villa.</strong> See below.</li><li><strong>The sunrise volcano walk,</strong> and mostly the being awake at two in the morning.</li><li><strong>Not the scooter,</strong> unless you both have the license, the helmet and the insurance.</li></ul>
<h2>When to go</h2>
<p>As a rule, it’s drier from about April to September and wetter from about October to March. July and August are the busiest. Bali also stops for one day a year, for Nyepi, the Balinese New Year, usually in March. The airport closes and everyone stays indoors, visitors too. In 2027 it’s on <strong>Monday, March 8</strong>, with <a href="https://bali.com/bali/travel-guide/culture/nyepi-balinese-new-year/" rel="noopener">no flights from 6 a.m. that day to 6 a.m. on March 9</a>. Some calendars list the 9th, so don’t fly in or out on either day. The night before, giant paper monsters are paraded through the streets, and that’s worth arriving early for.</p>
<h2>Entry rules in short</h2>
<p>Many visitors need a visa and an online arrival card, and Bali charges foreign tourists a levy of 150,000 rupiah. The British government’s <a href="https://www.gov.uk/foreign-travel-advice/indonesia/entry-requirements" rel="noopener">Indonesia page</a> explains all three and links to the official sites. Rules differ by passport, so check your own government’s page as well.</p>
<h2>Sharing a villa</h2>
<p>This is the best reason to have company. A villa with a pool, split four ways, can cost each of you about what a plain hotel room would. Before you book:</p>
<ul><li>Check it has as many real bedrooms as you need, and bathrooms.</li><li>Work out who gets which room with the <a href="../room-split-calculator/">room split calculator</a>.</li><li>Book your own room for the first nights if you haven’t met before.</li></ul>
<h2>Scooters</h2>
<p>Decide together, and don’t learn on a busy road. You need the right license, and many insurance policies won’t pay without it. Drivers for the day are easy to find and cheap to share.</p>
<h2 id="women">Is Bali safe for solo female travelers?</h2>
<p>It’s one of the easiest places in the world to be a woman on her own at breakfast. Nights out need more care. <a href="https://www.gov.uk/foreign-travel-advice/indonesia/safety-and-security" rel="noopener">The British government</a> says reported sexual assaults are high in Bali and Lombok, and that drinks have been spiked there and in the Gilis.</p>
<ul><li><strong>Ride with a known company.</strong> It names Bluebird taxis. With an app, check that the driver matches the photo, and share the trip with a friend.</li><li><strong>Watch your drink being made,</strong> and don’t take one from somebody you’ve just met.</li><li><strong>Be very careful with spirits.</strong> Drinks containing methanol have killed people in Indonesia, some of them bought in licensed bars. You can’t taste it. Canned or bottled beer is the simpler choice.</li><li><strong>Choose your area.</strong> Sanur and Ubud go to bed early. Canggu and Seminyak don’t.</li></ul>''',
 [('Is Bali safe for solo female travelers?', 'Lots of women travel there alone, and days are easy. Take more care at night: the British government says reported sexual assaults are high in Bali and Lombok, and warns about spiked drinks and methanol. Use known taxi companies or a ride app, watch your drink being made, and go out with people you trust.'),
  ('Is Bali good for solo travelers?', 'Yes, it’s one of the easiest places to meet people, especially through classes, surf lessons and shared stays in Canggu and Ubud. Take care on the roads and with your drinks.'),
  ('How do I find someone to travel to Bali with?', 'Choose your area and dates first, because Canggu and Ubud are very different trips. Then look on Roamsquad, or in the chat for your first hostel. Share a driver for a day before you agree to share a villa. If you’d rather have company arranged, try a surf camp or a group trip for solo travelers.'),
  ('How many days do you need in Bali?', 'Seven to ten days is comfortable for two areas and a small island. With less time, stay in one area.')],
 ('Canggu or Ubud? Say which, and find someone who agrees.', 'Find a buddy for Bali')),

('travel-buddy-for-iceland', 'Find a Travel Buddy for Iceland, and When F-Roads Open', 'Find a travel buddy for Iceland',
 'The country where an empty seat costs the most. Where to find someone to fill it.',
 'Where to find a travel buddy for Iceland, a post to copy, how to share the car and its costs, when the F-roads open, and a one-week plan.',
 'waterfall', '''
<p class="lead">Iceland might be the best argument for company there is. The waterfalls are free. The car, the fuel and the rooms are not, and they cost the same whether there’s one of you or four.</p>
<h2 id="who">Where to find someone going to Iceland</h2>
<ul><li><strong>Roamsquad.</strong> <a href="../">Put in Iceland and your dates</a>. It’s free, and you only talk once you’ve both said yes.</li><li><strong>Samferda, Iceland’s own ride board.</strong> <a href="https://samferda.net/en" rel="noopener">It’s free, it’s in English</a>, and people have used it since 2005 to share a car and the fuel. On January 2, 2027, most posts were from people who wanted a lift, many of them between Reykjavik and Akureyri. So if you’re the one with the car, post your empty seats. It’s for single drives, not whole trips.</li><li><strong>A group, sharing a room.</strong> G Adventures’ <a href="https://www.gadventures.com/trips/best-of-iceland/ELBI/" rel="noopener">Best of Iceland</a> goes around the country in seven days, and nobody in the group has to drive. Come alone and you share with someone of the same sex, with no single supplement. You can pay more for your own room.</li><li><strong>A group, with your own room.</strong> Just You’s <a href="https://www.justyou.co.uk/tours/europe/iceland/icelandic-splendours/" rel="noopener">Icelandic Splendours</a> is five days based in Reykjavik, only for people traveling alone, with no single supplement. It flies from the UK. March 2027 is sold out, and the next date is October 30.</li></ul>
<p>Getting in a car with someone from a ride board? Ask for their name and the number plate, send both to a friend, and sort out the fuel money before you set off.</p>
<h2>Start with the car</h2>
<p>Most of what people come for is along the roads, not in the capital. Try your own numbers in the <a href="../road-trip-gas-split-calculator/">gas split calculator</a>, first with one person and then with three. Then agree on:</p>
<ul><li>Who’s driving, and that they’re all on the rental contract.</li><li>Which insurance you’re taking. Gravel and wind both damage cars here.</li><li>Bags. Four people and four big suitcases don’t fit in a small car.</li></ul>
<h2>The cost people miss: the road tax</h2>
<p>Iceland charges a <a href="https://island.is/en/kilometer-fee" rel="noopener">fee for every kilometer driven</a>, and rental companies pass it on. It’s 8.05 krónur a kilometer for ordinary cars from January 1, 2027, up from 6.95 in 2026. The ring road is about 1,320 km, so that’s roughly 10,600 krónur before any detours, plus the company’s own handling fee.</p>
<p>Some companies charge by the kilometer and some a flat amount per day, and it’s often not in the price you see first. Ask before you book, and split it with the fuel.</p>
''' + SHARE('iceland') + '''<h2>Summer or winter?</h2>
<ul><li><strong>June to August:</strong> very long days, open roads, highest prices.</li><li><strong>September to March:</strong> a chance of northern lights, short days in midwinter, and roads that can close with little warning.</li></ul>
<p>Highland roads, marked with an F, are for four-wheel drives only and open for just part of the summer. In any season, check <a href="https://umferdin.is/en" rel="noopener">Iceland’s official road conditions</a> every morning before you set off, and be willing to stay put.</p>
<h2>When do the highland roads open?</h2>
<p>Nobody can give you a 2027 date yet. It depends on the snow, and on how wet the ground is. But Iceland’s road agency publishes <a href="https://www.vegagerdin.is/en/the-transportation-system/the-road-system/roads/opening-of-mountain-roads" rel="noopener">when each one opened from 2021 to 2025</a>, and that’s the best guide there is.</p>
<table><thead><tr><th>Road</th><th>Earliest</th><th>Latest</th></tr></thead><tbody><tr><td>Landmannalaugar, from Sigalda (F208)</td><td>May 23</td><td>June 23</td></tr><tr><td>Kjölur, Gullfoss to the north (35)</td><td>May 30</td><td>June 14</td></tr><tr><td>Landmannaleið (F225)</td><td>June 9</td><td>June 24</td></tr><tr><td>Lakagígar craters (F206)</td><td>June 12</td><td>July 1</td></tr><tr><td>Landmannalaugar to Eldgjá (F208)</td><td>June 16</td><td>July 6</td></tr><tr><td>Sprengisandur (F26)</td><td>June 21</td><td>July 13</td></tr><tr><td>Keldur to Hvanngil (F210)</td><td>June 23</td><td>July 15</td></tr></tbody></table>
<ul><li><strong>Want to be nearly sure?</strong> Go after mid-July. In those five years, every road here was open by July 15.</li><li><strong>Going in June?</strong> Plan a trip along the coast, and treat the highlands as a bonus.</li><li><strong>Check the car before you book.</strong> You need a four-wheel drive, and your rental contract has to allow F-roads. Ask what the insurance says about rivers.</li><li><strong>This is the place to share.</strong> A bigger car costs more, and two people are safer than one if it gets stuck.</li></ul>
<h2>Pick your month together</h2>
<ul><li><strong>February and March:</strong> snow, ice caves and northern lights, with more daylight than in December. Drive only if one of you is used to ice. If not, take day tours from Reykjavik.</li><li><strong>May and September:</strong> the sensible months. Open roads, lower prices and fewer buses at the waterfalls. In September you might get the lights as well.</li><li><strong>June and July:</strong> it hardly gets dark. You can walk to a waterfall at eleven at night and have it to yourselves. Bring an eye mask.</li></ul>
<p>Northern lights need darkness, a clear sky and luck. Don’t let anyone plan a week around one evening. Go for the rest of it, and be pleased if the sky joins in.</p>
<h2>One week, two ways</h2>
<ul><li><strong>South coast and back.</strong> Reykjavik, the Golden Circle, Vik and the glacier lagoon. Less driving, more stopping. Best for a first trip, and for winter.</li><li><strong>The whole ring road.</strong> Possible in a week in summer, but it’s a lot of car. Ten days is kinder, and only do it with people whose music you like.</li></ul>
<h2>What to agree on</h2>
<ul><li>How long you’ll drive in a day.</li><li>Cooking or eating out. Restaurants are expensive, so a kitchen saves a lot.</li><li>One paid thing each, such as a glacier walk or a hot spring.</li><li>Turning back. If either of you isn’t happy with the weather, you turn round. No vote.</li></ul>
<h2>At the airport</h2>
<p>Iceland isn’t in the EU, but it shares the same border rules. Most visitors from outside Europe now give fingerprints and a photo when they arrive, and the British government’s <a href="https://www.gov.uk/foreign-travel-advice/iceland/entry-requirements" rel="noopener">Iceland page</a> says to allow more time. If you land on different flights, don’t have the car waiting for the first one. Pick it up together the next morning, when you’ve both slept.</p>
<p>ETIAS, a new online permit, will cover Iceland too. It hadn’t started when we checked on January 1, 2027. The EU plans to begin between April and June, with no exact date yet, so don’t pay anyone for one. The <a href="../travel-buddy-for-europe/">Europe guide</a> has the details.</p>
<h2>Meet before you share a car</h2>
<p>You can’t easily walk away from a car in the middle of nowhere. Have a video call, spend a first night or two in Reykjavik in separate rooms, and go through the <a href="../travel-buddy-safety/">safety checklist</a> before you drive off together.</p>''',
 [('Is Iceland expensive for solo travelers?', 'Yes, mostly because cars and rooms cost nearly the same for one as for two. Sharing a car and cooking some meals makes the biggest difference.'),
  ('How do I find someone to share a car with in Iceland?', 'For a whole trip, post your dates and route on Roamsquad and have a video call before you book the car. For a single drive, use Samferda, Iceland’s free ride board, where drivers offer seats and passengers ask for lifts.'),
  ('When do F-roads open in Iceland?', 'Between late May and mid-July, depending on the road and the snow. From 2021 to 2025 the road to Landmannalaugar from Sigalda opened between May 23 and June 23, and Sprengisandur between June 21 and July 13. Check umferdin.is before you drive.'),
  ('Do you need a car in Iceland?', 'Not for Reykjavik, where day tours leave daily. For the south coast at your own pace or the ring road, a car is much easier, and cheaper when shared.')],
 ('Got a car booked for Iceland? Or need a seat in one?', 'Find a buddy for Iceland')),
]
