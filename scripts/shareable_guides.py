import json
from say import ASK_TOOL
"""Guides built around something to use and pass on. Same shape as more_guides.py."""

QUIZ = '''
<form class="tool" id="tool" aria-label="Travel compatibility quiz">
 <p id="hello" hidden></p>
 <div id="qs"></div>
 <button type="submit" class="btn dark">See my result</button>
 <p id="miss" role="alert"></p>
 <div id="out" tabindex="-1" hidden></div>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p);
// Question, short name, answers from one end to the other, how much a difference matters.
const Q=[['What time does a good day start?','Mornings',['Up before the sun','Around nine','When I wake up'],1],
['How much do you plan?','Planning',['Every day has a plan','One thing a day','I decide on the day'],2],
['How do you like to spend?','Budget',['As little as I can','Somewhere in the middle','It’s a holiday, treat myself'],3],
['Where do you want to sleep?','Rooms',['A dorm is fine','Sharing a room is fine','I need my own room'],2],
['What’s dinner?','Food',['Street food and snacks','A good local place','A table I booked weeks ago'],1],
['And after dinner?','Evenings',['Bed','A drink or a walk','Out until late'],2],
['How much walking is too much?','Pace',['There’s no such thing','A few hours is plenty','I’d rather take a taxi'],2],
['How much time together?','Time together',['All day, every day','Meals and some days','Mostly do our own thing'],2]];
const TALK={Mornings:'Agree that whoever is up first goes out alone and you meet at a set time.',Planning:'Let the planner book the big things and leave every other afternoon open.',Budget:'Say a daily number out loud before you book anything. This one ends trips.',Rooms:'Price separate rooms now, so nobody feels trapped later.',Food:'Pick one special dinner together and keep the rest cheap and flexible.',Evenings:'Agree that going home early, or staying out, never needs a reason.',Pace:'Choose one big walk together and split up on the other days.','Time together':'Plan your days apart in advance, so they don’t feel like a falling-out.'};
const m=/^#with=([012]{8})$/.exec(location.hash),them=m&&[...m[1]].map(Number);
if(them){$('hello').hidden=false;$('hello').append(el('strong',{textContent:'Someone wants to know if you’d travel well together.'}),' Answer the eight questions and you’ll see how you match.')}
Q.forEach(([q,,a],i)=>{const f=el('fieldset',{className:'q'});f.append(el('legend',{textContent:(i+1)+'. '+q}));a.forEach((t,v)=>{const l=el('label');l.append(el('input',{type:'radio',name:'q'+i,value:v}),el('span',{textContent:t}));f.append(l)});$('qs').append(f)});
const kind=a=>{const fast=a[0]+a[6]<=1,plan=a[1]===0||(a[1]===1&&a[4]===2);
 return fast?(plan?['The Expedition Leader','You’re up early, you’ve got the tickets, and you’ve already found the good viewpoint. You travel best with people who are happy to follow a plan.']:['The Free Runner','You’ll walk all day, and you’ll work out where on the way. You travel best with people who don’t need to know what’s next.'])
 :(plan?['The Unhurried Planner','You like things booked and you like them calm. You travel best with people who’d rather do one thing well than five things fast.']:['The Wanderer','No alarm, no list, one very long lunch. You travel best with people who can sit still.'])};
$('tool').onsubmit=e=>{e.preventDefault();const a=Q.map((_,i)=>{const c=document.querySelector('[name=q'+i+']:checked');return c?+c.value:-1});
 const gap=a.indexOf(-1);if(gap>=0){$('miss').textContent='Question '+(gap+1)+' still needs an answer.';document.querySelector('[name=q'+gap+']').focus();return}$('miss').textContent='';
 const out=$('out'),k=kind(a),link='https://roamsquad.app/travel-compatibility-quiz/#with='+a.join('');out.hidden=false;out.replaceChildren();
 if(them){const top=Q.reduce((s,q)=>s+q[3]*4,0),off=Q.reduce((s,q,i)=>s+q[3]*(a[i]-them[i])**2,0),pct=Math.round(100-100*off/top);
  const far=Q.filter((_,i)=>Math.abs(a[i]-them[i])===2),same=Q.filter((_,i)=>a[i]===them[i]);
  out.append(el('strong',{className:'big',textContent:pct+'% travel match'}),el('p',{textContent:pct>=80&&!far.length?'Book something. You want very nearly the same trip.':pct>=55?'This works, as long as you talk first.':'Try a weekend before you try two weeks.'}));
  if(same.length)out.append(el('p',{textContent:'You agree on: '+same.map(q=>q[1].toLowerCase()).join(', ')+'.'}));
  if(far.length){out.append(el('h3',{textContent:'Talk about this before you book'}));const u=el('ul');far.forEach(q=>{const l=el('li');l.append(el('strong',{textContent:q[1]+'. '}),TALK[q[1]]);u.append(l)});out.append(u)}
  out.append(el('p',{textContent:'And you, on your own: '+k[0]+'. '+k[1]}))}
 else out.append(el('strong',{className:'big',textContent:k[0]}),el('p',{textContent:k[1]}));
 const say=el('p',{role:'status'}),row=el('p',{className:'acts'}),text='I got '+k[0]+'. Would we travel well together? Take the quiz and find out:';
 out.append(el('h3',{textContent:them?'Try it with someone else':'Now see who you match'}),el('p',{textContent:'Send your answers to a friend. When they finish, they’ll see your match and what to talk about first.'}));
 const wa=el('a',{className:'btn dark',textContent:'Send on WhatsApp',href:'https://wa.me/?text='+encodeURIComponent(text+' '+link),target:'_blank',rel:'noopener'});
 const cp=el('button',{type:'button',className:'btn plain',textContent:'Copy my link'});cp.onclick=async()=>{try{await navigator.clipboard.writeText(link);say.textContent='Copied. Paste it to a friend.'}catch{say.textContent=link}};
 row.append(wa,cp);if(navigator.share&&matchMedia('(pointer:coarse)').matches){const s=el('button',{type:'button',className:'btn plain',textContent:'Share'});s.onclick=()=>navigator.share({text,url:link}).catch(()=>{});row.append(s)}
 out.append(row,say);out.focus({preventScroll:true});out.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:'start'})};
}
</script>'''

GAS = '''
<form class="tool" id="tool" aria-label="Road trip gas split calculator">
 <div class="pair"><div><label for="unit">Units</label><select id="unit"><option value="us">Miles, MPG, gallons</option><option value="km">Kilometers, L/100 km, liters</option></select></div><div><label for="how">Work it out from</label><select id="how"><option value="gas">The price of gas</option><option value="rate">One rate for the car</option><option value="each">A rate each passenger pays</option></select></div><div id="brate" hidden><label for="rate" id="lrate"></label><input id="rate" type="number" min="0" step="any" value="0.30" inputmode="decimal"></div><div><label for="people">People in the car</label><input id="people" type="number" min="1" max="20" value="4" inputmode="numeric"></div>
 <div><label for="dist" id="ldist"></label><input id="dist" type="number" min="0" step="any" value="350" inputmode="decimal"></div><div id="beff"><label for="eff" id="leff"></label><input id="eff" type="number" min="0" step="any" value="28" inputmode="decimal"></div>
 <div id="bprice"><label for="price" id="lprice"></label><input id="price" type="number" min="0" step="any" value="3.50" inputmode="decimal"></div><div><label for="tolls">Tolls and parking</label><input id="tolls" type="number" min="0" step="any" value="40" inputmode="decimal"></div>
 <div><label for="car">Rental car, if any</label><input id="car" type="number" min="0" step="any" value="0" inputmode="decimal"></div><div id="bwear"><label for="wear" id="lwear"></label><input id="wear" type="number" min="0" step="any" value="0" inputmode="decimal"></div></div>
 <label class="tick"><input type="checkbox" id="back" checked> Drive there and back</label>
 <label class="tick"><input type="checkbox" id="free"> The driver doesn’t pay for gas</label>
 <label class="tick"><input type="checkbox" id="part"> Someone’s only riding part of the way</label>
 <div id="riders"></div>
 <div id="out" role="status"></div>
 <p class="acts"><button type="button" class="btn dark" id="copy">Copy for the group chat</button><span id="said" role="status"></span></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),v=i=>Math.max(0,+$(i).value||0),f=x=>x.toFixed(2);
function label(){const k=$('unit').value==='km';$('ldist').textContent=k?'One-way distance, km':'One-way distance, miles';$('leff').textContent=k?'Fuel use, L/100 km':'Fuel economy, MPG';$('lprice').textContent=k?'Fuel price per liter':'Gas price per gallon';$('lwear').textContent=k?'Wear on the car, per km':'Wear on the car, per mile';$('lrate').textContent=($('how').value==='each'?'Each passenger pays, per ':'Rate for the car, per ')+(k?'km':'mile')}
const who=[];
function riders(d,k,p){const box=$('riders');if(!$('part').checked||p<2){box.replaceChildren();return}
 while(who.length<p)who.push({n:who.length?'Person '+(who.length+1):'Driver',a:null,b:null});
 const key=[p,k,d].join();if(box.dataset.key===key&&box.children.length)return;box.dataset.key=key;
 const u=k?'km':'mile';box.replaceChildren(el('p',{textContent:`The whole drive is ${Math.round(d)} ${k?'km':'miles'}. Say where each person got in and got out. The driver’s in the car all the way.`}),...who.slice(0,p).map((w,i)=>{const r=el('div',{className:'xt'});
 const box2=(t,val,set,num)=>{const l=el('label',{textContent:t}),q=el('input',{value:val});if(!num)l.style.flex='1.35';else Object.assign(q,{type:'number',min:0,step:'any',inputMode:'decimal'});q.oninput=()=>set(q.value);l.append(q);return l};
 r.append(box2(i?'Name':'Driver',w.n,v=>w.n=v));if(i)r.append(box2('In at '+u,w.a??0,v=>w.a=v===''?null:+v,1),box2('Out at '+u,w.b??Math.round(d),v=>w.b=v===''?null:+v,1));return r}))}
const spans=(d,p)=>who.slice(0,p).map((w,i)=>{const a=i?Math.min(d,Math.max(0,w.a??0)):0,b=i&&w.b!=null&&w.b<Math.round(d)?Math.min(d,Math.max(0,w.b)):d;return [Math.min(a,b),Math.max(a,b)]}),ridden=(d,p)=>spans(d,p).map(x=>x[1]-x[0]);
function legs(d,p,fuel,other,free){const on=spans(d,p),owe=on.map(()=>other/p),cut=[...new Set([0,d,...on.flat()])].sort((x,y)=>x-y);
 for(let j=1;j<cut.length;j++){const a=cut[j-1],b=cut[j],here=on.map((_,i)=>i).filter(i=>on[i][0]<=a&&on[i][1]>=b),pay=free&&here.length>1?here.filter(i=>i):here;pay.forEach(i=>owe[i]+=fuel*(b-a)/d/pay.length)}return owe}
let said='';
const text=()=>said+'\\nWorked out at https://roamsquad.app/road-trip-gas-split-calculator/';
const copy=async()=>{const t=text();try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into your group chat.'}catch{const a=el('textarea',{value:t,rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren('Copy this: ',a);a.select()}};
function show(){$('said').textContent='';const k=$('unit').value==='km',p=Math.min(20,Math.max(1,Math.floor(+$('people').value)||1)),d=v('dist')*($('back').checked?2:1),e=v('eff'),out=$('out');
 const each=$('how').value==='each',flat=each||$('how').value==='rate';label();$('free').parentNode.hidden=each;$('brate').hidden=!flat;for(const b of ['beff','bprice','bwear'])$(b).hidden=flat;riders(d,k,p);$('copy').disabled=!flat&&!e;if(!flat&&!e){out.textContent='Add how much fuel your car uses.';return}
 const used=flat?0:k?d*e/100:d/e,gas=each?v('rate')*d*(p-1):flat?v('rate')*d:used*v('price'),wear=flat?0:v('wear')*d,fuel=gas+wear,other=v('tolls')+v('car'),free=(each||$('free').checked)&&p>1,rider=(free?fuel/(p-1):fuel/p)+other/p,driver=(free?0:fuel/p)+other/p;
 const miles=Math.round(d).toLocaleString('en-US')+(k?' km':' miles'),got=each&&$('part').checked&&p>1?ridden(d,p).slice(1).reduce((a,m)=>a+m*v('rate'),0):gas,sum=flat?`${miles} at ${+v('rate').toFixed(3)} a ${k?'km':'mile'}${each?' from each passenger. The driver gets '+f(got)+(other?', plus the shares of anything else they paid.':'.'):'. Driving '+f(gas)+', everything '+f(fuel+other)+'.'}`:`${miles}, about ${used.toFixed(1)} ${k?'liters':'gallons'}. Gas ${f(gas)}${wear?', wear '+f(wear):''}, everything ${f(fuel+other)}.`;
 if($('part').checked&&p>1&&d){const o=each?ridden(d,p).map((m,i)=>(i?v('rate')*m:0)+other/p):legs(d,p,fuel,other,free);said='Who owes what for the drive:\\n'+o.map((x,i)=>'• '+(who[i].n||'Person '+(i+1))+': '+f(x)).join('\\n')+'\\n'+sum;out.replaceChildren(...o.map((x,i)=>{const q=el('p');q.append(el('strong',{textContent:(who[i].n||'Person '+(i+1))+': '}),f(x));return q}),el('p',{textContent:sum}));return}
 const head=free?`Each passenger pays ${f(rider)}, the driver pays ${f(driver)}`:`Each person pays ${f(rider)}`;said='The drive: '+head+'.\\n'+sum;out.replaceChildren(el('strong',{textContent:head}),el('p',{textContent:sum}))}
$('unit').onchange=()=>{const k=$('unit').value==='km';$('dist').value=k?560:350;$('eff').value=k?7.5:28;$('price').value=k?1.7:3.5;for(const i of ['wear','rate'])$(i).value=+(v(i)*(k?1/1.609:1.609)).toFixed(2);label();show()};
$('copy').onclick=copy;$('tool').oninput=show;$('tool').onsubmit=e=>e.preventDefault();const q=new URLSearchParams(location.search);if(q.get('unit')==='km'){$('unit').value='km';$('unit').onchange()}for(const i of ['rate','each'])if(+q.get(i)>0){$('how').value=i;$('rate').value=+q.get(i);$('tolls').value=0}if(+q.get('wear')>0){$('wear').value=+q.get('wear');$('tolls').value=0}label();show();
}
</script>'''

NAMES = {
    'Funny': ['We Should Do This More Often', 'Someone Has the Tickets, Right?', 'Lost but Making Good Time', 'The Group Chat Finally Happened', 'Who Booked This?', 'Ten Minutes Away (We’re Not)', 'Sorry, I Was in the Shower', 'Budget Airline Survivors', 'Carry-On Only', 'Snacks Before Sights', 'Adults, Allegedly', 'No Refunds', 'Group Decision Pending', 'It Was Cheaper in March'],
    'Short, one or two words': ['Wanderlost', 'Jet Lagged', 'Gate Changed', 'Mostly Lost', 'Bag Drop', 'Aisle Be There', 'Plane Crazy', 'Loose Itinerary', 'Overpacked', 'Hangry Abroad', 'Delayed Again', 'Map Quitters', 'Roam Alone-ish', 'Tripod'],
    'Friends': ['It Left the Group Chat', 'Five Opinions, One Car', 'Friends With Baggage', 'Who Invited the Spreadsheet?', 'Still Waiting on Dave', 'Trip Happens', 'We Said Yes by Accident', 'Same Friends, New Airport'],
    'Beach': ['Vitamin Sea Committee', 'Sand in Everything', 'High Tide, Low Effort', 'SPF 50 and Friends', 'The Salty Ones', 'Out of Office, In the Water', 'Shell Company', 'Tan Lines and Deadlines'],
    'Road trip': ['Are We There Yet?', 'Shotgun Was Taken', 'One More Gas Station', 'The Aux Cord Dispute', 'Wrong Turn Club', 'Windows Down', 'Miles and Miles of Snacks', 'Recalculating'],
    'Hiking and camping': ['It’s Just Over This Ridge', 'Blister Sisters and Misters', 'Peak Performance', 'Tents Situation', 'Trail Mixed Emotions', 'False Summit Society', 'Happy Campers, Mostly', 'Switchback Street Boys'],
    'Ski': ['Apres Before Ski', 'Powder Hungry', 'Pizza, French Fries', 'Last Run, We Promise', 'Chairlift Confessions', 'Slope Dopes', 'Snow Plans', 'Black Diamond, Blue Knees'],
    'Girls’ trip': ['Main Characters Only', 'No Boys, One Itinerary', 'Getting Ready for Two Hours', 'The Outfit Meeting', 'Brunch Then Decisions', 'What Happens in the Chat', 'Matching Hats Optional', 'She Has the Passports'],
    'Guys’ trip': ['One Bag, Three Shirts', 'Nobody Booked Dinner', 'Grill Seekers', 'The Bad Knees Tour', 'Dads on the Loose', 'We Don’t Need a Map', 'Back by Sunday, Probably', 'Fishing for Compliments'],
    'Family': ['Are You All Packed?', 'Three Generations, One Bath', 'Mom Has the Snacks', 'Dad’s Shortcut', 'Cousins at Large', 'The Loud Table', 'Who’s Got Grandma?', 'Related, Unfortunately'],
    'Sisters and cousins': ['Mom Likes Me Best', 'First Cousins, Last Call', 'Cousin Nobody Mentions', 'Sister Act, No Singing', 'Same Nose Tour', 'We Share a Grandma', 'The Kids’ Table, Grown Up', 'Don’t Tell Your Mother'],
    'Family reunion': ['How Are We Related?', 'Aunt Linda’s Itinerary', 'Forty People, One Grill', 'The Whole Tree', 'Name Tags Required', 'Nobody Mention 2019', 'Roots and Potato Salad', 'Which Kid Is Yours?'],
    'Couples’ trip': ['Plus Ones', 'Four Tickets, Two Snorers', 'Double Date, Long Haul', 'Two Kings and a Sofa', 'His, Hers and the Map', 'Better Halves Abroad', 'Split It Two Ways', 'Dinner for Eight Again'],
    'Las Vegas': ['Up Forty, Down Four Hundred', 'Buffet of Bad Ideas', 'Let It Ride Home', 'The House Always Wins', 'Sunrise Was an Accident', 'Bets and Regrets', 'Meet at the Fountain', 'One Last Hand, 3 A.M.'],
    'Lake house': ['Lake It Easy', 'Dock Around the Clock', 'Who Has the Key?', 'Nine People, One Canoe', 'Pontoon Tycoons', 'Cannonball Committee', 'S’more Problems', 'Get Off the Wi-Fi'],
    'Spring break': ['Syllabus? Never Met Her', 'Extra Credit in Sunburn', 'Six to a Room', 'Professor, I Can Explain', 'Broke by Wednesday', 'GPA on Airplane Mode', 'Spring, Broke', 'Due Sunday, 11:59'],
    'Birthday': ['Older, Not Wiser', 'Cake by the Ocean View', 'Aging on Location', 'Thirty, Flirty, Tired', 'Forty and Fully Booked', 'Candles and Carry-Ons', 'Another Lap of the Sun', 'We Came for the Cake'],
    'Bachelorette': ['Last Fling, Good Shoes', 'Bride and Seek', 'The Veil Dwellers', 'She Said Yes, We Said Go', 'Maids of Dishonor', 'Something Borrowed: Money', 'Till Brunch Do Us Part', 'Vows and Views'],
    'Cruise': ['Ship Happens', 'Buffet Before Bed', 'Deck of Friends', 'Which Way Is Our Cabin?', 'Knot Working', 'Seas the Buffet', 'Overboard, Under Budget', 'Port and Starboard Only'],
    'City break': ['20,000 Steps Later', 'One More Museum', 'Lost Near the Station', 'Coffee, Walk, Repeat', 'It’s a Short Walk', 'Tiny Hotel, Big Plans', 'The Wrong Metro', 'Window Seat Society'],
    'With your destination': ['{place} or Bust', 'Meet Me in {place}', '{place} Has No Idea', 'Ready for {place}, Packed Nothing', 'Out of Office, In {place}', 'The {place} Situation', '{place}, Eventually', 'Lost in {place}', 'The {place} Committee', '{place} on a Budget'],
}
NAME_COUNT = sum(map(len, NAMES.values()))
NAME_LISTS = ''.join(f'<h3>{k}</h3><ul class="names" data-kind="{k}">' + ''.join(f'<li>{n.replace("{place}", "Lisbon")}</li>' for n in v) + '</ul>' for k, v in NAMES.items())
NAMER = '''
<form class="tool" id="tool" aria-label="Group trip name generator">
 <div class="pair"><div><label for="place">Where are you going?</label><input id="place" value="Lisbon" autocomplete="off" maxlength="40"></div><div><label for="kind">Kind of trip</label><select id="kind"><option>Any</option>''' + ''.join(f'<option>{k}</option>' for k in NAMES) + '''</select></div></div>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Another one</button><button type="button" class="btn plain" id="copy">Copy</button></p><p id="said" role="status"></p>
</form>
<script>
addEventListener('DOMContentLoaded',()=>{
const $=i=>document.getElementById(i),own=''' + json.dumps(NAMES['With your destination']) + ''';
const lists=[...document.querySelectorAll('.names')],last=lists.find(l=>l.dataset.kind==='With your destination');let now='';
const fill=()=>{const p=$('place').value.trim()||'Lisbon';[...last.children].forEach((l,i)=>l.textContent=own[i].split('{place}').join(p))};
const pick=()=>{fill();const k=$('kind').value,all=lists.filter(l=>k==='Any'||l.dataset.kind===k).flatMap(l=>[...l.children].map(x=>x.textContent)).filter(x=>x!==now);now=all[Math.floor(Math.random()*all.length)];$('out').replaceChildren(Object.assign(document.createElement('strong'),{className:'big',textContent:now}));$('said').textContent=''};
$('tool').onsubmit=e=>{e.preventDefault();pick()};$('kind').onchange=pick;$('place').oninput=fill;
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(now);$('said').textContent='Copied.'}catch{$('said').textContent=now}};pick();
});
</script>'''

SHAREABLE = [
('travel-compatibility-quiz', 'Travel Compatibility Quiz: Would You Travel Well Together?', 'Travel compatibility quiz',
 'Eight questions. Send your answers to a friend and see how well you’d travel together.',
 'A free travel compatibility quiz. Answer eight questions, send your link to a friend or travel buddy, and see your match and what to talk about first.',
 'santorini', '''
<p class="lead">You can love someone and still not want to share a rental car with them. Eight questions, about a minute. Then send your link and find out before you book. No sign-up, and we don’t save your answers.</p>''' + QUIZ + '''
<h2>What actually makes people compatible on a trip</h2>
<p>It’s rarely shared interests. It’s money, pace and sleep. Two people who like completely different museums will be fine if they both want to spend the same and leave at the same time. That’s why budget counts most in your score.</p>
<h2>What your score means</h2>
<ul><li><strong>80% and up.</strong> You want nearly the same trip. If the quiz lists a big difference, talk about that first. Then agree on dates and go.</li><li><strong>55 to 79%.</strong> Normal for friends. Sort out the one or two big differences before you book.</li><li><strong>Under 55%.</strong> Not a no. Try a weekend, book separate rooms, and plan time apart.</li></ul>
<p>It’s a conversation starter and not a science. A low score you’ve talked about beats a high one you haven’t.</p>
<h2>How to handle each difference</h2>
<ul><li><strong>Budget.</strong> Plan to the lower number, together, and let the other person add things on their own. If neither of you can live with that, this one is a reason to pick a different trip.</li><li><strong>Mornings.</strong> The early one goes out alone and comes back with coffee. Meet at ten. It’s a gift to you both.</li><li><strong>Pace.</strong> One fixed thing a day, chosen in turns. The rest is optional, and nobody has to explain.</li><li><strong>Rooms.</strong> Two rooms cost less than a week of being furious. If you can’t, bring earplugs, and agree when the light goes off.</li><li><strong>Food.</strong> One dinner somewhere good, one from a market stall. Split the bill by what you ate.</li><li><strong>Planning.</strong> The planner books the first night, the last night and anything that sells out. The other one gets a whole day with no plan at all.</li><li><strong>Evenings.</strong> Have dinner together, then let one go out and one go to bed. Agree how the late one gets home, and that they don’t turn on the big light.</li><li><strong>Time together.</strong> Put time apart in the calendar before you leave. An afternoon off isn’t a fight if it was always Thursday.</li></ul>
<h2>Friends, partners and people you’ve just met</h2>
<ul><li><strong>An old friend.</strong> You know their stories, and not their alarm clock. Pay most attention to money and mornings.</li><li><strong>A new partner.</strong> Your first trip together is meant to be short. Two or three nights, with an easy way home.</li><li><strong>Someone you met online.</strong> A high score says you’d have a good time. It says nothing about whether they’re safe or honest. Have a video call, meet in public, and use the <a href="../travel-buddy-safety/">safety checklist</a>.</li><li><strong>A group.</strong> Get everyone to take it, and look at the two people furthest apart. Those two shouldn’t share a room.</li></ul>
<h2>How the score works</h2>
<p>Each question has three answers in order. The further apart two people are, the more it takes off, and budget weighs more than breakfast time. Your answers travel inside the link you send, so only share it with people you’re happy to show them to.</p>
<h2>Haven’t got anyone to send it to?</h2>
<p>Start with <a href="../no-one-to-travel-with/">what to do when there’s no one to travel with</a>, or read <a href="../find-a-travel-buddy/">how to find a travel buddy</a>.</p>''',
 [('How do you know if you’re compatible with a travel partner?', 'Compare budget, pace, sleep and how much time you want together. If you’re close on those, different interests rarely matter. A short first trip tells you the rest.'),
  ('What questions should you ask before traveling with someone?', 'Ask what they want to spend a day, when they get up, how much they plan, how they sleep, how much time apart they like, and what would spoil the trip for them.'),
  ('What if we get a low score?', 'Talk through the biggest differences the quiz lists, then try a weekend with separate rooms before committing to a longer trip.')],
 ('Know how you travel? Meet people who travel the same way.', 'Find your match free')),

('road-trip-gas-split-calculator', 'Gas Split Calculator for Road Trips and Carpools', 'Road trip gas split calculator',
 'Distance, fuel and people in. What each person owes out.',
 'Split gas on a road trip or carpool, by gas price or by a rate per mile. See what each person pays and what 25 clubs suggest, or get a free road trip planner.',
 'canal', '''
<p class="lead">Put in the drive and the car, and get what each person owes. It works in miles or kilometers. The prices are only examples, so use what your pump says.</p>''' + GAS + '''
<p><strong>More than one day of driving?</strong> <a href="../files/road-trip-planner.xlsx" download>Get the road trip planner for Excel and Google Sheets</a>. Type in each leg, and it works out the hours, the gas and the rooms, for everyone and for each of you.</p>
<h2>How to split gas fairly</h2>
<ul><li><strong>Rental car.</strong> Split everything evenly: car, gas, tolls, parking. Nobody’s car is wearing out.</li><li><strong>Someone’s own car.</strong> Many groups let the driver off the gas, because tires, servicing and the driving aren’t free. Tick the box above to see it. Or put in an amount per mile for wear.</li><li><strong>Someone joins halfway.</strong> Tick “part of the way” and say where each person got in and out. Every mile is shared by whoever was in the car for it.</li></ul>
<h2>How much for wear on the car?</h2>
<p>Outdoor clubs have been working this out for years, because they carpool every weekend. The <a href="https://www.wasatchmountainclub.org/carpool-rates-and-guidelines" rel="noopener">Wasatch Mountain Club</a> in Utah suggests 15 to 20 cents a mile on the highway, plus the fuel, split by everyone in the car. On rougher roads it suggests more. To use that, put 0.15 in the wear box.</p>
<p>The driver’s own share of it isn’t money anyone hands over. It’s what the drive costs them. Whatever you choose, say it before you leave, not at the last gas stop.</p>
<h2>What 25 outdoor clubs suggest</h2>
<p>There are two ways to do it. Some clubs set a rate for the car and everyone in it splits the total, the driver too. Others have each passenger pay a small amount per mile, so the driver gets more when the car is full.</p>
<h3>US and Canada</h3>
<table><thead><tr><th scope="col">Club</th><th scope="col">What it suggests</th></tr></thead><tbody>
<tr><th scope="row"><a href="https://www.cmc.org/community/front-range-groups/denver/trip-leader-school-info/mileage-reimbursement-recommendation" rel="noopener">Colorado Mountain Club, Denver</a></th><td>42 to 56 cents a mile for the car, depending on the gas price, split by everyone in it</td></tr>
<tr><th scope="row"><a href="https://www.wasatchmountainclub.org/carpool-rates-and-guidelines" rel="noopener">Wasatch Mountain Club, Utah</a></th><td>15 to 20 cents a mile for the car on highways, plus the fuel, split by everyone in it</td></tr>
<tr><th scope="row"><a href="https://www.happyhikersclub.org/faq" rel="noopener">Happy Hikers Club, Colorado</a></th><td>7 cents a mile from each passenger</td></tr>
<tr><th scope="row"><a href="https://www.smhclub.org/Hike-Carpooling" rel="noopener">Smoky Mountains Hiking Club</a></th><td>7 cents a mile for the round trip, from riders to the driver</td></tr>
<tr><th scope="row"><a href="https://www.nmmountainclub.org/climb-policies" rel="noopener">New Mexico Mountain Club</a></th><td>15 cents a mile from each passenger, on climbing trips</td></tr>
<tr><th scope="row"><a href="https://accvancouver.ca/wp-content/uploads/2021/04/Driving_Expense_Guideline.pdf" rel="noopener">Alpine Club of Canada, Vancouver</a></th><td>34 Canadian cents a km for the car, split by everyone in it</td></tr>
<tr><th scope="row"><a href="https://alpineclubmontreal.ca/carpooling/?lang=en" rel="noopener">Alpine Club of Canada, Montreal</a></th><td>30 to 35 Canadian cents a km for the car, fuel included, split by everyone in it</td></tr>
<tr><th scope="row"><a href="https://kamloopshikingclub.ca/khc-info/guidelines-and-expectations/" rel="noopener">Kamloops Hiking Club, Canada</a></th><td>5 Canadian dollars from each passenger for every 30 minutes of driving, on day trips</td></tr>
<tr><th scope="row"><a href="https://bcmc.ca/driver-compensation-guidelines" rel="noopener">British Columbia Mountaineering Club</a></th><td>About 14 Canadian cents a km from each passenger. With three or more passengers, they share the cost of two</td></tr>
<tr><th scope="row"><a href="https://outdoorclubofeastyork.wildapricot.org/FAQ" rel="noopener">Outdoor Club of East York, Toronto</a></th><td>The gas plus 10 Canadian cents a km, split by everyone in the car</td></tr>
<tr><th scope="row"><a href="https://www.albertaadventuremountainclub.ca/Car-Pooling" rel="noopener">Alberta Adventure Mountain Club</a></th><td>The gas split by everyone in the car. Drivers can add 10 Canadian cents a km for running costs</td></tr>
</tbody></table>
<h3>Australia and New Zealand</h3>
<table><thead><tr><th scope="col">Club</th><th scope="col">What it suggests</th></tr></thead><tbody>
<tr><th scope="row"><a href="https://www.hobartwalkingclub.org.au/about/becoming-a-member/" rel="noopener">Hobart Walking Club</a></th><td>Up to 15 cents a km from each passenger</td></tr>
<tr><th scope="row"><a href="https://mbw.org.au/mbw_activities/walks/MBW_walks_intro.php" rel="noopener">Melbourne Bushwalkers</a></th><td>20 cents a km from each passenger, for an average car on good roads</td></tr>
<tr><th scope="row"><a href="https://www.brisbanebushwalkers.org.au/carpooling" rel="noopener">Brisbane Bushwalkers</a></th><td>20 dollars for a 100 km round trip, 25 to 30 for 200 km, 50 to 60 for 400 km</td></tr>
<tr><th scope="row"><a href="https://vnpa.org.au/explore/bushwalking-and-activities-everything/" rel="noopener">Victorian National Parks Association</a></th><td>40 cents a km for the car, plus tolls, split by everyone in it</td></tr>
<tr><th scope="row"><a href="https://ttc.org.nz/TripInformation/TripTransport" rel="noopener">Tararua Tramping Club, Wellington</a></th><td>45 New Zealand cents a km for the car</td></tr>
</tbody></table>
<h3>UK</h3>
<table><thead><tr><th scope="col">Club</th><th scope="col">What it suggests</th></tr></thead><tbody>
<tr><th scope="row"><a href="https://www.cheltenhamramblingclub.org.uk/news/" rel="noopener">Cheltenham Rambling Club</a></th><td>20p a mile from a passenger. It was 10p until fuel prices went up</td></tr>
<tr><th scope="row"><a href="https://oxford-hf-rambling.org.uk/WEBSITE%20PROGRAMME.pdf" rel="noopener">Oxford and District HF Rambling Club</a></th><td>At least 20p a mile from each person</td></tr>
<tr><th scope="row"><a href="https://www.bearsdenandmilngavieramblers.org.uk/advice/walk-grading-and-car-sharing-costs/" rel="noopener">Bearsden and Milngavie Ramblers</a></th><td>12p a mile from each passenger</td></tr>
<tr><th scope="row"><a href="https://severnside-ramblers.org.uk/walks/car-share.html" rel="noopener">Severnside Ramblers</a></th><td>10p a mile from each passenger, plus parking and tolls</td></tr>
<tr><th scope="row"><a href="https://www.stainesramblers.org.uk/information/19-car-sharing.html" rel="noopener">Staines Ramblers</a></th><td>10p a mile, for the whole journey</td></tr>
<tr><th scope="row"><a href="https://www.eastwood-ramblers.org.uk/about-eastwood/car-sharing.html" rel="noopener">Eastwood Ramblers</a></th><td>40p a mile for each car, and the total is split by everyone on the walk</td></tr>
<tr><th scope="row"><a href="https://next.ramblers-oxon.org.uk/patrick/walks-guidance/105-car-sharing.html" rel="noopener">Oxfordshire Ramblers</a></th><td>10p a mile from anyone getting a lift</td></tr>
<tr><th scope="row"><a href="https://www.plymouthramblers.org.uk/about-our-walks/car-share.html" rel="noopener">Plymouth Ramblers</a></th><td>35p a mile for the car, plus parking, ferries and tolls, split by everyone in it</td></tr>
<tr><th scope="row"><a href="https://harrogateramblingclub.org.uk/walk-information/" rel="noopener">Harrogate Rambling Club</a></th><td>30p a mile for the car, split by everyone in it</td></tr>
</tbody></table>
<p>From their own pages, December 31, 2026. Most of them say it’s voluntary. The calculator does both kinds: choose “One rate for the car” or “A rate each passenger pays”.</p>
<p>In the UK, share the cost and no more. <a href="https://liftshare.com/uk/trust-and-safety" rel="noopener">Liftshare</a> says normal car insurance isn’t affected as long as the driver makes no profit and carries no more than eight people. Check your own policy if you’re not sure.</p>
<h2>Run a club? Put your rate in it</h2>
<p>Add your rate to the link and the calculator opens with it filled in. Members need no account.</p>
<ul><li><strong>A rate for the car:</strong> <a href="?rate=0.50">roamsquad.app/road-trip-gas-split-calculator/?rate=0.50</a></li><li><strong>A rate from each passenger:</strong> <a href="?each=0.20">roamsquad.app/road-trip-gas-split-calculator/?each=0.20</a></li><li><strong>The gas, plus an amount for wear:</strong> <a href="?wear=0.15">roamsquad.app/road-trip-gas-split-calculator/?wear=0.15</a></li><li><strong>In kilometers:</strong> put <a href="?unit=km&amp;rate=0.33">unit=km&amp;</a> before the rate.</li></ul>
<p>If your rate changes, or you’d like your club listed, the address is on our <a href="../privacy.html">privacy page</a>.</p>
<h2>Should you use the IRS mileage rate?</h2>
<p>The US tax office sets a rate every year for people who use their own car for work. For 2027 it’s <a href="https://www.irs.gov/newsroom/irs-sets-an-increase-in-the-business-standard-mileage-rate-to-76-point-5-cents-per-mile-for-2027" rel="noopener">76.5 cents a mile</a>. It already includes the fuel, along with insurance, repairs and the car losing value.</p>
<p>So on a 300-mile weekend it comes to $229.50, or about $57 each for four people. That’s what the drive really costs an owner. It’s a lot to ask of friends, because the driver owns the car anyway.</p>
<p>There’s a fairer number in the same announcement. The rate for medical trips, 22.5 cents a mile, is based only on the costs that go up as you drive. The same weekend is then $67.50, or about $17 each. Whichever you use, don’t add gas on top, or you’ll pay for the fuel twice.</p>
<h2>The sum, if you want to do it yourself</h2>
<p>In miles: distance divided by MPG, times the price per gallon, divided by the number of people. In kilometers: distance times L/100 km, divided by 100, times the price per liter, divided by the number of people.</p>
<h2>Leave some room</h2>
<p>A full car with bags on the roof uses more than the number in the brochure, and so do mountains and air conditioning. Add about 10%, plus whatever you’ll spend getting lost.</p>
<h2>Is it cheaper than the train?</h2>
<p>For one person, often not. With three or four, usually. An empty seat is the most expensive thing in the car, so if you’re two, think about <a href="../organize-a-group-trip/">finding two more</a>. For everything else on the trip, use the <a href="../split-trip-costs/">trip cost splitter</a>.</p>''',
 [('How much should I pay a friend per mile for driving?', 'Splitting the gas is the usual way. For a fixed amount, the 2027 IRS rate based on running costs is 22.5 cents a mile, fuel included, shared by everyone in the car. The full business rate of 76.5 cents also covers owning the car.'),
  ('Should the driver pay for gas?', 'It’s up to the group. In a rental, splitting evenly is simplest. If it’s the driver’s own car, many groups cover the driver’s share of gas to make up for wear and the driving.'),
  ('How do you split gas when someone rides only part of the way?', 'Share each stretch between the people who were in the car for it. If three people share the first 100 miles and two share the next 100, the third person pays a third of the first stretch and nothing for the second. The calculator does this for you.'),
  ('How much should passengers pay for wear and tear?', 'There’s no fixed rule. One outdoor club suggests 15 to 20 cents a mile on the highway, on top of fuel, split between everyone in the car. Agree on it before the trip.'),
  ('How do I work out gas cost per person?', 'Divide the distance by your MPG, multiply by the price of a gallon, then divide by the number of people paying.')],
 ('Got a spare seat? Fill it and everyone pays less.', 'Post your road trip free')),

('group-trip-names', f'{NAME_COUNT} Funny Trip Names for Your Travel Group Chat', 'Group trip names',
 'Funny names for the group chat, by kind of trip, with a generator.',
 'Funny trip names and travel group names: short ones, friends, family, girls’ and guys’ trips, beach and Vegas, plus a generator that uses your destination.',
 'sunset', '''
<p class="lead">A trip isn’t real until the group chat has a name. Here are ''' + str(NAME_COUNT) + ''' funny trip names, short ones included. Type in where you’re going and keep pressing until somebody laughs.</p>''' + NAMER + '''
<h2>Every name, by kind of trip</h2>''' + NAME_LISTS + '''
<h2>How to come up with your own</h2>
<ul><li>Use the thing that already went wrong. It’ll be funnier in ten years than any pun.</li><li>Use the one friend who’s always late. They know.</li><li>Keep it under about 25 letters, or your phone will cut it off.</li></ul>
<h2>Now give the chat something to do</h2>
<p>Named chats still die if nobody picks a date. Post a plan with the <a href="../group-trip-itinerary-template/">itinerary template</a>, or find out who should share a room with the <a href="../travel-compatibility-quiz/">compatibility quiz</a>. When you’re home, there are <a href="../travel-captions/">captions for the photos</a>.</p>''',
 [('What’s a good name for a travel group chat?', 'Something short that only your group finds funny: an in-joke, your destination, or the person who’s always late. Under about 25 letters fits on most phone screens.'),
  ('What’s a good name for a family vacation group chat?', 'Something everyone from eight to eighty can say out loud: Three Generations, One Bath, Which Kid Is Yours? or your surname and “on the loose”. There are separate lists here for cousins and family reunions.'),
  ('How do I name a trip for a WhatsApp group?', 'Open the group’s info, tap the name and type the new one. Depending on the group’s settings, only admins may be able to change it.')],
 ('Great name. Still need people? Post the trip and choose who joins.', 'Post your trip free')),

('no-one-to-travel-with', 'No One to Travel With? What to Do Instead of Waiting', 'No one to travel with?',
 'Friends broke, busy or not interested? Five ways to go anyway.',
 'No one to travel with? Five ways to go anyway, how to ask people so they answer, and 25 clubs in the US and UK that take trips together.',
 'mountains', '''
<p class="lead">You’ve got the days off and the tabs open. Everyone else has a wedding, a baby or no money. It isn’t about you. Getting several adults free, solvent and keen in the same week is just hard. Here’s how to go anyway.</p>
<h2>First, ask in a way people can answer</h2>
<p>“We should go somewhere” gets a heart and nothing else. Fill this in and send it:</p>''' + ASK_TOOL + '''
<p>It has a place, dates, a price and a deadline. Some people will say no. Good, now you know, and you’re still going.</p>
<h2>Five ways to go anyway</h2>
<ol><li><strong>Go alone, somewhere easy.</strong> Three or four nights in a walkable city. Book something for the first evening, because that’s when it feels strangest. These <a href="../solo-travel-tips/">solo travel tips</a> are written for shy people too.</li><li><strong>Go alone to something with people in it.</strong> A course, a retreat, a guided walk. You travel solo and eat with others. Students, here’s <a href="../solo-spring-break/">spring break on your own</a>.</li><li><strong>Join a small tour.</strong> More expensive, and someone else has done the planning. Some are <a href="../solo-travel-groups-for-women/">for women only</a>, and some suit <a href="../group-trips-in-your-30s-and-40s/">people in their 30s and 40s</a>.</li><li><strong>Join another traveler’s trip.</strong> Plenty of people have a plan and an empty seat. See <a href="../group-trips-for-solo-travelers/">group trips for solo travelers</a>.</li><li><strong>Find one person.</strong> You don’t need a group. One travel buddy with the same dates is enough. Going with <a href="../travel-with-strangers/">someone you’ve just met</a> is more normal than it sounds.</li></ol>
<h2>Which one suits you?</h2>
<ul><li><strong>You like people but hate planning:</strong> a small tour.</li><li><strong>You like planning but hate eating alone:</strong> post your own trip and let one or two people join.</li><li><strong>You’ve got a strange idea nobody shares:</strong> find the club for it. There are people who travel only for trains, lighthouses or cheese.</li><li><strong>You’ve got little money:</strong> one travel buddy. Book separate rooms for the first nights, then share a twin if you both want to. It’s the biggest saving there is.</li><li><strong>You’re not sure you’d like it:</strong> two nights alone, two hours from home. It’s a test, and it’s cheap to fail.</li></ul>
<h2>What friends mean when they say “maybe”</h2>
<p>Often it’s money, and nobody likes to say so. Offer a smaller version: two nights and not seven, a train and not a flight. Sometimes it’s that they’ve never wanted to go to Japan and don’t know how to tell you. Let them off. “No pressure, I’m going either way” is the kindest sentence in travel, and it makes a surprising number of people say yes.</p>
<h2>Widen who you’re asking</h2>
<p>Your closest friends are about five people. The friend of a friend who also has nobody to go with isn’t in that chat. Post your dates where more people can see them, and ask friends to pass it on. Then check you’d get along with the <a href="../travel-compatibility-quiz/">travel compatibility quiz</a>.</p>
<h2 id="clubs">Local clubs that travel together: 21 in the US, four in the UK</h2>
<p>In these US clubs, members run the trips, not tour companies. Most began as ski clubs, and many bike, hike, paddle and eat out together when there’s no snow. You meet people near home first, so by the time there’s a trip, you know who you’re going with.</p>
<ul class="dates"><li><strong>Ann Arbor, Michigan:</strong> <a href="https://annarborskiclub.wildapricot.org/" rel="noopener">Ann Arbor Ski Club</a>, week-long trips, with Whistler in March.</li><li><strong>Atlanta:</strong> <a href="https://www.atlantaskiclub.org" rel="noopener">Atlanta Ski and Snowboard Club</a>, week-long trips, with Zermatt in January.</li><li><strong>Boca Raton, Florida:</strong> <a href="https://bocaskiclub.com/" rel="noopener">Boca Ski Club</a>, welcomes single people and non-skiers, $35 a year.</li><li><strong>Chicago:</strong> <a href="https://lpsc.clubexpress.com/" rel="noopener">Lincoln Park Ski Club</a>, all year round, with ski trips out west.</li><li><strong>Colorado Springs:</strong> <a href="https://snojetsski.clubexpress.com/" rel="noopener">Sno-Jets</a>, for 21 and over, with a $15 summer membership to try it.</li><li><strong>Dayton, Ohio:</strong> <a href="https://dsbc.clubexpress.com/" rel="noopener">Dayton Ski &amp; Board Club</a>, matches roommates when it can, and goes to Japan in February.</li><li><strong>Detroit:</strong> <a href="https://www.jimdandyskiclub.com" rel="noopener">Jim Dandy Ski Club</a>, weekend trips you drive to.</li><li><strong>Fresno, California:</strong> <a href="https://fresnoskiclub.clubexpress.com/" rel="noopener">Fresno Ski Club</a>, Snowmass in January, Mammoth in March.</li><li><strong>Houston:</strong> <a href="https://spacecity.clubexpress.com/" rel="noopener">Space City Ski &amp; Adventure Club</a>, 8 to 12 winter and summer trips a year, $45 a season for one person.</li><li><strong>Indianapolis:</strong> <a href="https://indyskiclub.clubexpress.com/" rel="noopener">Indianapolis Ski Club</a>, five or more trips in 2027, one of them to Japan.</li><li><strong>Kansas City:</strong> <a href="https://kcsc.clubexpress.com/" rel="noopener">Kansas City Ski Club</a>, guests can come to any club event before they join.</li><li><strong>Milwaukee:</strong> <a href="https://www.sitzmark.org" rel="noopener">Sitzmark</a>, trips and monthly meetings.</li><li><strong>Minneapolis and St. Paul:</strong> <a href="https://mnskihawks.wildapricot.org/" rel="noopener">Minnesota Ski Hawks</a>, events all year for single people and couples, from $30 a year.</li><li><strong>Nashville:</strong> <a href="https://nsc.clubexpress.com/" rel="noopener">Nashville Ski Club</a>, guests are welcome at its meetings.</li><li><strong>New Jersey:</strong> <a href="https://centraljerseyskiclub.wildapricot.org/" rel="noopener">Central Jersey Ski &amp; Snowboard Club</a>, has its own lodge, and many members come alone.</li><li><strong>Philadelphia:</strong> <a href="https://mlsc.clubexpress.com/" rel="noopener">Main Line Ski Club</a>, tennis, hiking and theater too. Most members are over 40.</li><li><strong>Sarasota, Florida:</strong> <a href="https://singlesonthego.wildapricot.org/" rel="noopener">Singles on the Go</a>, a travel club for anyone who travels solo. No skis needed.</li><li><strong>Seattle:</strong> <a href="https://snojokers.clubexpress.com/" rel="noopener">S’no Joke Ski Club</a>, trips near home, across the US and in Europe.</li><li><strong>South Jersey:</strong> <a href="https://southjerseyskiclub.wildapricot.org/" rel="noopener">South Jersey Ski Club</a>, many members join only for what it does outside the ski season.</li><li><strong>Texas:</strong> <a href="https://www.texasskirangers.org" rel="noopener">Texas Ski Rangers</a>, going to a big ski summit in Whistler in March.</li><li><strong>Washington, DC:</strong> <a href="https://scwdc.wildapricot.org/" rel="noopener">Ski &amp; Sports Club of Washington, DC</a>, finds you a roommate if you come alone.</li></ul>
<h3>In the UK</h3>
<ul class="dates"><li><strong>Across the UK:</strong> <a href="https://www.spice-social.co.uk/" rel="noopener">Spice Social</a>, hosted meals, walks, theater trips and weekends away. Come on your own or with a friend.</li><li><strong>Across the UK:</strong> <a href="https://www.oddfellows.co.uk/" rel="noopener">The Oddfellows</a>, a friendship society with local branches and group holidays. There’s an online open day on January 14.</li><li><strong>London:</strong> <a href="https://www.londonivc.com/" rel="noopener">London IVC</a>, walks, quizzes, culture and holidays. £25 a year, after a trial.</li><li><strong>Skiers:</strong> <a href="https://www.skiclub.co.uk/holidays/" rel="noopener">Ski Club of Great Britain</a>, which says 85% of the people on its holidays book alone.</li></ul>
<p>Every one had 2026 to 2027 trips or events on its own site on January 1, 2027. Go to one meeting before you pay for anything. Your city isn’t here? Search its name with “ski club” or “outing club”, even if you don’t ski. Or <a href="../find-a-hiking-buddy/">try a hiking club</a>.</p>
<h2>If the lonely part worries you</h2>
<p>The evenings are the hard bit, so plan those and leave the days open. A food tour, a class or <a href="../hostel-etiquette/">a hostel dinner</a> on night one helps. So does telling one person at home about your day. If you’ve been feeling low for a while, a trip may be lovely and still not fix it. Talk to someone you trust as well.</p>
<h2>Don’t wait for next year</h2>
<p>Next year they’ll be busy too. Pick the dates, then see who turns up. If you meet people online, go through the <a href="../travel-buddy-safety/">safety checklist</a> first.</p>''',
 [('Is it normal to have no one to travel with?', 'Yes, very. Work, money and family rarely line up between friends. At Contiki 57% of travelers come on their own, and at Topdeck it’s over 70%. Many people travel alone, join a group or meet a travel buddy for exactly this reason.'),
  ('How do I find someone to travel with?', 'Fix your dates, place and budget first, then share them widely: friends of friends, clubs, travel communities and travel buddy apps. Have a video call before you agree to anything.')],
 ('You’re not the only one with the tabs open. See who else wants to go.', 'Find someone to go with')),
]
