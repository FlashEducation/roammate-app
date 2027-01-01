from hens import COUNT as HEN_COUNT, TABLE as HEN_TABLE
from calendars import links as calendar_links
from sports import COUNT as GAME_COUNT, TABLE as GAME_TABLE
from hop import COUNT as HOP_COUNT, TABLE as HOP_TABLE
from birthdays import COUNT as GIFT_COUNT, TABLE as GIFT_TABLE
from districts import TABLE as SCHOOL_TABLE, COUNT as SCHOOL_COUNT, EASTER as SCHOOL_EASTER, US as SCHOOL_US
from kids import COUNT as KID_COUNT, TABLE as KID_TABLE
"""A seventh set of guides: trips for a particular crew, and finding a date. Same shape as more_guides.py."""

from say import ARRIVE_TOOL
from vote import vote

BRIDE = '''
<form class="tool" id="tool" aria-label="Bachelorette trip cost calculator">
 <div class="pair"><div><label for="g">Guests, not counting the bride</label><input type="number" id="g" min="1" max="40" value="7" inputmode="numeric"></div><div><label for="room">House or rooms, total</label><input type="number" id="room" min="0" step="any" value="1200" inputmode="decimal"></div>
 <div><label for="act">Activities, per person</label><input type="number" id="act" min="0" step="any" value="90" inputmode="decimal"></div><div><label for="food">Group dinners, per person</label><input type="number" id="food" min="0" step="any" value="100" inputmode="decimal"></div>
 <div><label for="deco">Decorations and extras, total</label><input type="number" id="deco" min="0" step="any" value="140" inputmode="decimal"></div></div>
 <h3>What are the guests covering for the bride?</h3>
 <p><label class="tick"><input type="checkbox" id="c-room" checked> Her room</label> <label class="tick"><input type="checkbox" id="c-act" checked> Her activities</label> <label class="tick"><input type="checkbox" id="c-food" checked> Her dinners</label></p>
 <div id="out" role="status"></div>
 <p class="acts"><button type="button" class="btn dark" id="copy">Copy a message for the guests</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),val=i=>Math.max(0,+$(i).value||0),f=x=>Math.ceil(x-1e-9).toLocaleString('en-US');
let msg='';
function show(){const g=Math.min(40,Math.max(1,Math.floor(+$('g').value)||1)),parts=[['room',val('room')/(g+1)],['act',val('act')],['food',val('food')]];
 const own=parts.reduce((a,p)=>a+p[1],0)+val('deco')/g,gift=parts.filter(([k])=>$('c-'+k).checked).reduce((a,p)=>a+p[1],0),bride=parts.filter(([k])=>!$('c-'+k).checked).reduce((a,p)=>a+p[1],0),each=own+gift/g;
 $('out').replaceChildren(el('strong',{textContent:'Each guest pays about '+f(each)}),el('p',{textContent:gift?'That includes '+f(gift/g)+' each toward the bride.':'Nothing in that is for the bride.'}),el('p',{textContent:bride?'The bride pays about '+f(bride)+'.':'The bride pays nothing except her travel.'}),el('p',{textContent:'Travel there isn’t included.'}));
 $('said').textContent='';
 msg='Hi everyone! Here’s the bachelorette trip in one number: about '+f(each)+' each, plus getting there.\\nThat covers the place we’re staying, activities, group dinners and decorations'+(gift?', and our share of treating the bride.':'.')+'\\nIf it’s not doable, no explanation needed. Just message me. Can you tell me by Friday?\\n\\nHow I got the number: https://roamsquad.app/bachelorette-trip-planning/'}
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(msg);$('said').textContent='Copied. Change anything you like before you send it.'}catch{const a=el('textarea',{value:msg,rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
$('g').onchange=()=>{$('g').value=Math.min(40,Math.max(1,Math.floor(+$('g').value)||1));show()};$('tool').oninput=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

FAMILIES = '''
<form class="tool" id="tool" aria-label="Family vacation cost splitter">
 <div class="pair"><div><label for="house">House, total</label><input type="number" id="house" min="0" step="any" value="2400" inputmode="decimal"></div><div><label for="food">Shared groceries, total</label><input type="number" id="food" min="0" step="any" value="600" inputmode="decimal"></div></div>
 <h3>Your family</h3><div class="pair"><div><label for="a1">Adults</label><input type="number" id="a1" min="0" max="20" value="2" inputmode="numeric"></div><div><label for="k1">Children</label><input type="number" id="k1" min="0" max="20" value="1" inputmode="numeric"></div></div>
 <h3>Their family</h3><div class="pair"><div><label for="a2">Adults</label><input type="number" id="a2" min="0" max="20" value="2" inputmode="numeric"></div><div><label for="k2">Children</label><input type="number" id="k2" min="0" max="20" value="3" inputmode="numeric"></div></div>
 <div id="out" role="status"></div>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),val=i=>Math.max(0,+$(i).value||0),f=x=>Math.round(x).toLocaleString('en-US');
function show(){const all=val('house')+val('food'),one=val('a1')+val('k1')/2,two=val('a2')+val('k2')/2,sum=one+two;
 if(!one||!two){$('out').replaceChildren(el('p',{textContent:'Add at least one person to each family.'}));return}
 const mix=val('house')/2+val('food')*one/sum,line=(t,x)=>el('p',{textContent:t+': you pay '+f(x)+', they pay '+f(all-x)});
 $('out').replaceChildren(el('strong',{textContent:'Three fair ways to split '+f(all)}),line('Half each',all/2),line('Children count as half',all*one/sum),line('House in half, groceries by who’s eating',mix),el('p',{textContent:'Agree on one before you see the bill.'}))}
$('tool').oninput=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

DATES = '''
<form class="tool" id="tool" aria-label="Find a date that works for everyone">
 <div id="ask-dates">
  <label for="trip">What’s the trip?</label><input id="trip" maxlength="60" placeholder="Lake weekend">
  <h3>1. Add the dates you’re thinking of</h3>
  <div class="add"><input id="opt" maxlength="40" aria-label="A date or weekend" placeholder="Fri 14 to Mon 17 May"><button type="button" class="btn dark" id="addopt">Add</button></div>
  <p id="longs" style="margin-top:10px"><label for="long">Or add a US long weekend</label><select id="long"><option value="">Choose one</option></select></p>
  <div id="opts"></div>
  <h3>2. Send this to everyone</h3>
  <p class="acts"><button type="button" class="btn dark" id="send">Share the link</button><button type="button" class="btn dark" id="copy">Copy the link</button></p>
  <h3>3. Paste their answers here</h3>
  <label for="back">One answer per line</label><textarea id="back" rows="5" style="width:100%;border:1px solid #94a3b8;border-radius:12px;padding:12px;font:inherit" placeholder="Sam | Fri 14 to Mon 17 May: yes | Fri 21 to Mon 24 May: no"></textarea>
 </div>
 <div id="reply" hidden>
  <h3 id="title"></h3>
  <label for="me">Your name</label><input id="me" maxlength="30" autocomplete="given-name">
  <div id="votes" style="margin-top:20px"></div>
  <p class="acts"><button type="button" class="btn dark" id="answer">Copy my answer</button></p>
  <p>Paste it into the chat, or send it to whoever sent you this. Nothing is sent from this page.</p>
 </div>
 <div id="out" role="status"></div>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={},...k)=>{const e=Object.assign(document.createElement(t),p);e.append(...k);return e},KEY='rm-dates';
const clean=(s,n)=>String(s==null?'':s).replace(/[|\\n\\r]/g,' ').trim().slice(0,n);
let plan={t:'',d:[],b:''},theirs=null;
try{const h=new URLSearchParams(location.hash.slice(1)).get('d');if(h){const v=JSON.parse(h);if(Array.isArray(v)&&v.length>1)theirs={t:clean(v[0],60),d:[...new Set(v.slice(1,13).map(x=>clean(x,40)).filter(Boolean))]}}}catch{}
try{const v=JSON.parse(localStorage.getItem(KEY));if(v&&Array.isArray(v.d))plan={t:clean(v.t,60),d:v.d.map(x=>clean(x,40)).filter(Boolean).slice(0,12),b:String(v.b||'').slice(0,9000)}}catch{}
const say=t=>{$('out').replaceChildren(el('p',{textContent:t}))};
const put=async(t,ok)=>{try{await navigator.clipboard.writeText(t);say(ok)}catch{const a=el('textarea',{value:t,rows:4,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('out').replaceChildren(el('p',{textContent:'Copy this:'}),a);a.select()}};
if(theirs&&theirs.d.length){
 $('ask-dates').hidden=true;$('reply').hidden=false;$('title').textContent=theirs.t?theirs.t+': when can you make it?':'When can you make it?';
 $('votes').append(...theirs.d.map((d,i)=>{const f=el('fieldset',{className:'q'},el('legend',{textContent:d}));for(const a of ['Yes','If I have to','No'])f.append(el('label',{},el('input',{type:'radio',name:'v'+i,value:a}),' '+a));return f}));
 $('answer').onclick=()=>{const n=clean($('me').value,30).replace(/:/g,' '),v=theirs.d.map((d,i)=>document.querySelector('[name=v'+i+']:checked'));if(!n)return say('Add your name first.');if(v.some(x=>!x))return say('Pick an answer for every date.');put([n,...theirs.d.map((d,i)=>d+': '+v[i].value.toLowerCase())].join(' | '),'Copied. Now paste it into the chat.')};
}else{
 const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(plan))}catch{}};
 const link=()=>location.origin+location.pathname+'#d='+encodeURIComponent(JSON.stringify([plan.t,...plan.d]));
 const tally=()=>{save();const who=new Map();for(const line of plan.b.split('\\n')){const p=line.split('|').map(x=>x.trim());if(p.length<2)continue;const n=p[0].split(': ').pop().trim();if(!n)continue;const a=new Map();for(const s of p.slice(1)){const k=s.lastIndexOf(':');if(k>0)a.set(s.slice(0,k).trim(),s.slice(k+1).trim().toLowerCase())}who.set(n,a)}
  const o=$('out');if(!who.size){o.replaceChildren();return}
  const rank=plan.d.map(d=>{const g={yes:[],maybe:[],no:[],quiet:[]};for(const [n,a] of who){const v=a.get(d);g[v==='yes'?'yes':v==='no'?'no':v==='if i have to'?'maybe':'quiet'].push(n)}return{d,...g}}).sort((x,y)=>x.no.length+x.quiet.length-y.no.length-y.quiet.length||y.yes.length-x.yes.length);
  if(!rank.length){o.replaceChildren();return}
  const b=rank[0],miss=[...b.no,...b.quiet];
  o.replaceChildren(el('h3',{textContent:miss.length?'Best so far: '+b.d:b.d+' works for everyone'}),...rank.map(r=>el('p',{},el('strong',{textContent:r.d+': '}),[r.yes.length&&'yes '+r.yes.join(', '),r.maybe.length&&'if they have to '+r.maybe.join(', '),r.no.length&&'no '+r.no.join(', '),r.quiet.length&&'no answer '+r.quiet.join(', ')].filter(Boolean).join('; '))))};
 const draw=()=>{$('opts').replaceChildren(...plan.d.map((d,i)=>{const x=el('button',{type:'button',className:'del',textContent:'Remove',ariaLabel:'Remove '+d});x.onclick=()=>{plan.d.splice(i,1);draw()};return el('div',{className:'row'},el('label',{textContent:d}),x)}));tally()};
 const add=()=>{const v=clean($('opt').value,40);if(!v)return;if(plan.d.length>11)return say('Twelve dates is plenty. Remove one first.');if(!plan.d.includes(v))plan.d.push(v);$('opt').value='';draw();$('opt').focus()};
 const ready=()=>plan.d.length>1||(say('Add at least two dates first.'),false);
 $('trip').value=plan.t;$('back').value=plan.b;$('trip').oninput=()=>{plan.t=clean($('trip').value,60);save()};$('back').oninput=()=>{plan.b=$('back').value;tally()};
 const LONG=[['2027-01-15','Jan 15 to 18, MLK weekend'],['2027-02-12','Feb 12 to 15, Presidents’ Day'],['2027-05-28','May 28 to 31, Memorial Day'],['2027-06-18','June 18 to 20, Juneteenth'],['2027-07-02','July 2 to 5, Fourth of July'],['2027-09-03','Sept 3 to 6, Labor Day'],['2027-10-08','Oct 8 to 11, Columbus Day'],['2027-11-25','Nov 25 to 28, Thanksgiving']].filter(x=>new Date(x[0])>new Date());
 if(!LONG.length)$('longs').remove();else{$('long').append(...LONG.map(x=>new Option(x[1])));$('long').onchange=()=>{const v=$('long').value;if(!v)return;$('opt').value=v;add();$('long').value='';$('long').focus()}}
 $('addopt').onclick=add;$('opt').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();add()}};
 $('copy').onclick=()=>{if(ready())put(link(),'Copied. Send it to everyone who might come.')};
 if(!navigator.share)$('send').remove();else $('send').onclick=()=>{if(ready())navigator.share({title:plan.t||'When can you make it?',text:'When can you make it? Tap your answers and send them back.',url:link()}).catch(()=>{})};
 draw();
}
addEventListener('hashchange',()=>location.reload());$('tool').onsubmit=e=>e.preventDefault();
}
</script>'''

GIRLS = [
    ('Going out', 'Nashville', 'Live music from lunchtime. Stay near downtown so nobody has to drive.'),
    ('Going out', 'New Orleans', 'Music, cocktails and breakfast at noon. Avoid <a href="../festival-buddy/">big festival weekends</a> unless that’s the plan.'),
    ('Going out', 'Austin', 'Bands, tacos and a swim at Barton Springs the next morning.'),
    ('Resting', 'Palm Springs', 'A house with a pool and mountains behind it. Fiercely hot in summer, so go in spring or fall.'),
    ('Resting', 'Sedona', 'Red rocks, gentle trails and a lot of spas. Someone will need to drive.'),
    ('Resting', 'Santa Fe', 'Adobe streets, galleries, green chile and hot tubs under the stars.'),
    ('Eating and wandering', 'Charleston', 'Pretty streets, serious dinners, and a beach close by. Book tables early.'),
    ('Eating and wandering', 'Portland, Maine', 'Oysters, bakeries and lighthouses. At its best from June to October.'),
    ('Eating and wandering', 'Mexico City', 'Markets, museums and some of the best food anywhere, often for less than a US city.'),
    ('Fresh air', 'Asheville', 'Mountain walks by day, breweries and small restaurants by night.'),
    ('Fresh air', 'Mackinac Island', 'No cars, just bikes, horses and fudge. Most of it closes for winter.'),
    ('Fresh air', 'Lake Tahoe', 'Swim in summer, ski in winter, and split a cabin either way. <a href="../group-trip-ideas/#bighouse">These take the whole group</a>.'),
]
GUYS = [
    ('Food and beer', 'Kansas City', 'Barbecue arguments that last all weekend, and usually a game on.'),
    ('Food and beer', 'Milwaukee', 'Breweries, a big lake and a ballpark, for less than Chicago.'),
    ('Food and beer', 'Austin and Lockhart', 'Music in town, then half an hour or so out for brisket on butcher paper.'),
    ('Outdoors', 'Moab, Utah', 'Bikes, rafts and two national parks. Skip midsummer. It’s an oven.'),
    ('Outdoors', 'Boundary Waters, Minnesota', 'Canoes, fishing and no phone signal. You need a permit, and the ones for summer 2027 go on sale on January 27.'),
    ('Outdoors', 'Bend, Oregon', 'Mountain biking, river floating, skiing, and a brewery at the end of each.'),
    ('Outdoors', 'Florida Keys', 'Charter a fishing boat for the day and eat what you catch.'),
    ('Games and noise', 'Chicago', 'Several big teams, great food, and trains so nobody drives.'),
    ('Games and noise', 'Las Vegas', 'Obvious, and still easy. Set a gambling limit before you land.'),
    ('Games and noise', 'Indianapolis', 'Racing in May, basketball in winter, and a walkable downtown.'),
]
BIRTHDAYS = [
    ('21st', 'Las Vegas', 'Take the friends who are 21 already. Everybody gets asked for ID.'),
    ('21st', 'Austin', 'Live music every night, tacos at two in the morning, and a river for the day after.'),
    ('21st', 'San Juan, Puerto Rico', 'Beach by day, music by night. Americans don’t need a passport.'),
    ('30th', 'New Orleans', 'Easy to reach, hard to go to bed. Good for a mixed group who haven’t met.'),
    ('30th', 'Montreal', 'Feels further away than it is, with late dinners and later bars.'),
    ('30th', 'Lisbon', 'Sun, rooftops, and good food at every budget.'),
    ('40th', 'Sonoma or Napa', 'One house, one long lunch, and a driver you’ve booked.'),
    ('40th', 'Palm Springs', 'A pool, mountains and nobody asking what time it is.'),
    ('40th', 'Tuscany', 'A farmhouse for a week. Split between eight, it can cost less than you’d think.'),
    ('50th', 'Santa Fe', 'Art, desert light and dinners worth dressing for.'),
    ('60th and up', 'A river cruise', 'Unpack once, see six towns, and everyone’s together at dinner.'),
    ('50th', 'Kyoto', 'The trip you kept putting off. Go in spring or fall and book very early.'),
    ('50th', 'A cooking week in Italy', 'Cook in the morning, eat it at lunch, and do very little after that.'),
    ('60th and up', 'The Canadian Rockies', 'Big mountains you can see from a train, a car or a hotel bath.'),
    ('60th and up', 'A house by a lake', 'Three generations, a long table, and somebody else doing the cooking one night.'),
    ('Just you', 'Québec City', 'Old streets, good restaurants, and small enough to feel at home by day two.'),
    ('Just you', 'Edinburgh', 'A castle, a hill to climb before breakfast, and pubs that are kind to one.'),
]

CREW = [
('find-a-date-that-works-for-everyone', 'Find a Date That Works for Everyone: Free, No Sign-Up', 'Find a date that works for everyone',
 'Send a link, friends tap yes or no, and see the best weekend. No sign-up.',
 'Free tool to find a date that works for everyone. Add a few weekends, send the link, and see which one most people can make. No sign-up or email needed.',
 'table', '''
<p class="lead">“When’s everyone free?” has never once been answered. Offer three weekends instead, and let people tap yes or no. No sign-up for you or for them.</p>''' + DATES + '''
<h2>How it works</h2>
<ol><li>You add two or more dates and send the link.</li><li>Each friend taps yes, no or “if I have to”, then copies their answer into your chat.</li><li>You paste the answers above. The best date goes to the top.</li></ol>
<p>The dates travel inside the link and your list stays on this device, so there’s no account and nothing is saved on our side.</p>
<h2>Offer three or four dates, not ten</h2>
<p>With ten dates, people put off answering. Before you ask, take out the weekends that don’t work for whoever has to be there, such as <a href="../birthday-trip-ideas/">the birthday person</a> or the only driver.</p>
<h2>This, Rallly or When2meet?</h2>
<ul><li><strong>This page</strong> is for choosing between whole weekends or weeks. Answers come back in your own chat, so nobody has to open an account or check another site. You do have to paste them in.</li><li><strong><a href="https://rallly.co/" rel="noopener">Rallly</a></strong> collects the votes for you. It’s free, and you can make a poll without an account. Better for a big group.</li><li><strong><a href="https://www.when2meet.com/" rel="noopener">When2meet</a></strong> is best for finding an hour, such as your planning call, and not a weekend.</li></ul>
<h2>Set a day to decide</h2>
<p>Send it with a deadline: “I’m booking Sunday night with whichever date wins.” People answer when something’s about to happen without them.</p>
<h2>When no date works for everyone</h2>
<ul><li><strong>Go with the most yeses.</strong> A trip with five people beats a perfect one with eight that never happens.</li><li><strong>Shorten it.</strong> Two nights fit where four don’t.</li><li><strong>Let people come for part of it.</strong> Stay in one place, so arriving on Saturday is easy.</li><li><strong>Ask one person privately.</strong> Sometimes a “no” is really about the money. A <a href="../group-trip-survey-questions/">short survey</a> brings that out.</li></ul>
<p>Got your date? Put it in the <a href="../group-trip-itinerary-template/">itinerary template</a> before anyone changes their mind.</p>''',
 [('Is there a free Doodle alternative for a group trip?', 'Yes. This page lets friends say yes or no to whole weekends without an account. For a large group, Rallly is free too and counts the votes by itself.'),
  ('What is the best way to find a date that works for everyone?', 'Offer three or four specific dates, let people answer yes, no or “if I have to”, and set a day when you’ll book the one with the most yeses.'),
  ('Is this date finder free?', 'Yes. There’s no sign-up for you or your friends. The dates are inside the link, and answers come back to you through your own chat.')],
 ('Picked a date and still short of people? Fill the trip.', 'Post your trip free')),

('girls-trip-ideas', 'Girls Trip Ideas: 12 Places and 12 Kinds of Weekend', 'Girls trip ideas',
 'Twelve places to vote on, twelve kinds of weekend, and how to choose.',
 'Where to go on a girls trip: 12 places by mood, from Nashville to Sedona, plus cheap weekend ideas. Tick your favorites and send the group a vote.',
 'beach', '''
<p class="lead">Every group has one who wants a spa, one who wants to dance and one who’s already asleep. A good girls trip gives each of them a few hours, and nobody a schedule. Tick a few places and let the group vote.</p>''' + vote('girls-trip-ideas', 'Girls trip places to vote on', GIRLS) + '''
<h2>When money’s tight</h2>
<ul><li><strong>The swap weekend.</strong> Stay at whoever lives in the nicest place. Everyone brings one meal.</li><li><strong>A cabin with a fire.</strong> Split four or six ways, cook in, walk, talk until two.</li><li><strong>Off-season beach town.</strong> Sweaters, fries, empty sand, half the price.</li></ul>
<h2>When you need a rest</h2>
<ul><li><strong>Hot springs or a spa town.</strong> One day of water and doing nothing. Book treatments early, because groups fill the list.</li><li><strong>A house with a pool.</strong> Nobody has to leave. In the US, look around Palm Springs or Texas Hill Country.</li><li><strong>A yoga or cooking weekend.</strong> Somebody else has the plan, and you just turn up.</li></ul>
<h2>When you want to go out</h2>
<ul><li><strong>A music city.</strong> Nashville, New Orleans or Austin. Stay where you can walk home.</li><li><strong>A food city.</strong> Mexico City, Porto, San Sebastián. One great dinner, and grazing the rest. Porto fan? Here’s <a href="../travel-buddy-for-portugal/">the Portugal guide</a>.</li><li><strong>A show weekend.</strong> Buy the tickets first, then plan around them.</li></ul>
<h2>When you want a story</h2>
<ul><li><strong>Learn something badly together.</strong> Surfing, sailing or skiing.</li><li><strong>A three-day walk</strong> with your bags carried ahead.</li><li><strong>A road trip with a theme.</strong> Every roadside pie. Every outlet mall. Every ex’s home town.</li></ul>
<h2>Two days that keep everyone happy</h2>
<ul><li><strong>Friday:</strong> arrive when you can. Something easy to eat, pajamas allowed.</li><li><strong>Saturday morning:</strong> split up. A walk, a class or bed.</li><li><strong>Saturday afternoon:</strong> the one thing you booked, all together.</li><li><strong>Saturday night:</strong> dinner at seven. After that there are two plans, going out and staying in, and neither gets teased.</li><li><strong>Sunday:</strong> a long breakfast, and pick the date for next year before anyone gets in a car.</li></ul>
<h2>Girls trips over 40, 50 and 60</h2>
<ul><li><strong>Everyone gets a real bed.</strong> The sofa bed years are over. Count beds before you count bedrooms.</li><li><strong>Go midweek if you can.</strong> If some of you have stopped work, Monday to Thursday is quieter and often cheaper.</li><li><strong>Pick a place with a gentle option.</strong> A walk with a café halfway suits good knees and bad ones.</li><li><strong>Try a small ship or a garden tour.</strong> You unpack once, and nobody has to drive. Short of one person? See <a href="../cruise-buddy/">how to find a cruise buddy</a>.</li><li><strong>Friends can’t come?</strong> Some groups are <a href="../solo-travel-groups-for-women/">for women only</a>, and you can join on your own.</li></ul>
<h2>Mothers, daughters and sisters</h2>
<ul><li><strong>Two rooms.</strong> You love each other more with a wall in between.</li><li><strong>Let each person choose one day.</strong> Yes, even the day with the quilt museum.</li><li><strong>Go back to somewhere from before.</strong> The town where she grew up, or the beach in the old photos.</li></ul>
<h2>Girls trip packing list</h2>
<ul><li><strong>One each:</strong> shoes you’ve already walked in, something warm, a swimsuit, one outfit for the good dinner, medicine, a charger.</li><li><strong>One between you:</strong> hair dryer, straightener, steamer, speaker, first aid kit, sunscreen, corkscrew.</li><li><strong>Nobody remembers:</strong> a phone stand for group photos, a pen, earplugs, and snacks for the first night.</li></ul>
<p>Put a name beside each shared thing with the <a href="../group-trip-packing-list/">group packing list</a>, or you’ll arrive with five hair dryers.</p>
<h2>When someone’s life has changed</h2>
<p>By thirty-five, one of you has a baby, one has a new job, one’s getting divorced and one’s broke. The trip still works if there’s a way in for each of them: a night and not the whole weekend, a house within two hours, a room where a baby can sleep, a plan that costs nothing. Ask what would make it possible, not whether they’re coming.</p>
<h2>Choose one this week</h2>
<ol><li>Ask everyone for their top budget, privately.</li><li>Pick three ideas that fit the lowest one, and vote.</li><li>Use the <a href="../find-a-date-that-works-for-everyone/">date finder</a> to settle the weekend. To spend fewer days off, look at <a href="../vacation-day-planner/">the long weekends of 2027</a> first.</li><li>Book the place the same day.</li></ol>
<h2>Keep the peace</h2>
<ul><li>Decide who’s in which room before you arrive. The <a href="../room-split-calculator/">room split calculator</a> sets a fair price for each.</li><li>One thing together a day. The rest is optional, including the 7 a.m. yoga. If it’s before a wedding, <a href="../bachelorette-trip-planning/">plan it around the bride</a>.</li><li>Not everyone drinks. Put drinks on their own bill. There’s more on this in <a href="../how-to-travel-with-friends/">how to travel with friends and still like them</a>.</li><li>Agree what can be posted, and what stays in the house.</li><li>Going out? Leave together, or say clearly who’s staying and with whom.</li></ul>''',
 [('Where should we go for a girls trip?', 'Choose the mood first: rest, going out or an adventure. A rented house suits mixed budgets, a music or food city suits a short weekend, and a class or walk suits friends who don’t all know each other.'),
  ('What should I pack for a girls trip?', 'Shoes you’ve already walked in, something warm, a swimsuit and one good outfit. Then share the bulky things: one hair dryer, one straightener, one steamer and one speaker between you.'),
  ('How do you plan a girls trip on a budget?', 'Share a house, cook most meals, travel outside school holidays and pay for one good thing together. Ask everyone’s top budget privately and plan to the lowest.')],
 ('Half the group chat gone quiet? Find women who mean it.', 'Find travelers free')),

('guys-trip-ideas', f'Guys Trip Ideas, and {GAME_COUNT} Big Sports Weekends in 2027', 'Guys trip ideas',
 f'Ten places to vote on, {GAME_COUNT} sports weekends, and how to get a date picked.',
 f'Guys trip ideas beyond the same old bar: ten places to vote on, {GAME_COUNT} sports weekends with 2027 dates and ticket prices, and how to get everyone to commit.',
 'camp', '''
<p class="lead">You’ve said “we should do something” at two weddings and a funeral. Most men will happily go on a trip. Almost none of them will organize it. That’s you now. Sorry. Tick a few places and make them vote.</p>''' + vote('guys-trip-ideas', 'Guys trip places to vote on', GUYS) + '''
''' + GAME_TABLE + calendar_links('sports-weekends-2027') + '''<h2>Cheap and easy</h2>
<ul><li><strong>Camping with one good meal.</strong> Forget the gear. Bring a grill and one person who can cook.</li><li><strong>A house and a tournament.</strong> Cards, darts, video games, a terrible trophy. Works in any weather.</li><li><strong>Somebody’s home town.</strong> A tour of where he went wrong, by the man himself.</li></ul>
<h2>Outdoors</h2>
<ul><li><strong>Fishing.</strong> Hire a boat with a guide for a day. Check who needs a license.</li><li><strong>Two-day hike with a hut or cabin.</strong> Big enough to feel earned, short enough for bad knees. <a href="../group-trip-ideas/#bighouse">These lodges and huts</a> take the whole group. Want a famous one? <a href="../hiking-permit-lottery-dates/">Enter the 2027 permit draws</a> together.</li><li><strong>Ski or bike weekend.</strong> Best when people can split up by level. Here’s <a href="../ski-trip-with-friends/">how to plan the ski version</a>.</li><li><strong>Rafting.</strong> A guide, a helmet and a reason to shout.</li></ul>
<h2>Something to talk about</h2>
<ul><li><strong>An away game.</strong> Here are <a href="#gamebox">the big weekends of 2027</a>. Tickets first, then rooms you can walk back to.</li><li><strong>A food route.</strong> Texas barbecue, Kansas City, or four towns and one dish.</li><li><strong>The Bourbon Trail, Kentucky.</strong> Book the distilleries first. Many <a href="https://kybourbontrail.com/know-before-you-go/" rel="noopener">open their tours 6 to 12 weeks ahead</a>. Do three a day at most, and hire a driver.</li><li><strong>A race.</strong> Watch one, or enter a 10K together and regret it.</li><li><strong>A track or karting day.</strong> Settles arguments that began in 2009.</li><li><strong>The big one.</strong> <a href="../travel-buddy-for-japan/">Japan</a> by train, or a road trip in a country none of you has driven in. Say a year ahead, and let people save.</li></ul>
<h2>Guys trips over 40 and 50</h2>
<ul><li><strong>Two nights beats four.</strong> More of them will be allowed out, and all of them will recover.</li><li><strong>One hard thing, one soft thing.</strong> A long hike, then a hot tub. A round of golf, then a nap nobody mentions.</li><li><strong>A bed each.</strong> Somebody snores now. You know who, and so does he.</li></ul>
<h2>Father and son trips</h2>
<ul><li><strong>Do the thing he used to do.</strong> His old fishing spot, his team’s stadium, the road he always talks about.</li><li><strong>Let the younger one plan it.</strong> Dad gets to complain about somebody else’s route for once.</li><li><strong>Choose something side by side.</strong> Driving, fishing and walking all make it easier to talk than sitting across a table.</li><li><strong>Ask about one story.</strong> Record it on your phone, if he’s happy with that. You’ll be glad you did.</li></ul>
<h2>How to make it happen</h2>
<ol><li>Pick two ideas and three weekends yourself. Don’t ask an open question.</li><li>Send the <a href="../find-a-date-that-works-for-everyone/">date finder</a>, and say you’re booking on Sunday.</li><li>Ask for a deposit. It’s amazing how free people become once they’ve paid.</li><li>Put one name beside each job: car, food, tickets. The <a href="../group-trip-role-quiz/">role quiz</a> will tell you who should never hold the tickets.</li></ol>
<h2>Leave room for the point of it</h2>
<p>Some of these friends haven’t had a proper talk in a year. It tends to happen on a walk, in a car or washing up, and not in a loud bar. Leave a slow morning. Don’t make a thing of it.</p>
<h2>Money and drink</h2>
<p>Somebody’s earning less than he lets on. Say the full price early, let people skip the expensive bit, and use the <a href="../split-trip-costs/">cost splitter</a>. If someone isn’t drinking, nobody needs to ask why.</p>''',
 [('What do guys do on a guys trip?', 'Pick one shared activity a day, such as fishing, a hike, a game or a tournament, and leave the evenings loose. A house works better than separate hotel rooms.'),
  ('What’s a good father and son trip?', 'Something you do side by side, such as fishing, a long drive, a ball game or a two-day walk. A weekend is plenty, and his old favorite place is a good start.'),
  ('How do you plan a guys trip people actually turn up to?', 'Offer two ideas and three dates, set a booking day, and collect a deposit. People commit to a plan, not to a question.')],
 ('A man down? Fill the spot with someone who’ll turn up.', 'Post your trip free')),

('birthday-trip-ideas', f'Birthday Trip Ideas: 21st to 60th, Solo, and {GIFT_COUNT} Birthday Treats', 'Birthday trip ideas',
 'By group size and season, and where your birthday gets you in free.',
 f'Birthday trip ideas for a 21st, 30th, 40th, 50th, 60th or a solo trip. Plus {GIFT_COUNT} places with something free or cheaper on your birthday.',
 'festival', '''
<p class="lead">A birthday trip solves the party problem: no hall, no speeches, and only people you’d share a bathroom with. Choose the size first and the place second. Here are some places to start with. Tick a few and send them round.</p>''' + vote('birthday-trip-ideas', 'Birthday trip places to vote on', BIRTHDAYS) + '''
<h2>Solo birthday trips</h2>
<ul><li>Two nights in a city you’ve always liked the sound of, with one very good dinner. Tell them it’s your birthday. There’ll be cake.</li><li>A class that ends with something to show: a pot, a knife, a painting.</li><li>A train with a bed in it.</li></ul>
<p>Never been away alone? <a href="../first-solo-trip/">Start here</a>.</p>
<h2>21st birthday trips</h2>
<ul><li><strong>Count the people who are 20.</strong> In the US, bars won’t let them in, so plan things they can do too.</li><li><strong>Check the hotel’s minimum age.</strong> Some want the person checking in to be 21, and a few say 25.</li><li><strong>On a budget?</strong> One night out, one big breakfast, and a room you share four ways. Sunday to Tuesday costs less than a weekend.</li></ul>
<h2>60th birthday trips</h2>
<ul><li><strong>Ask what they’d hate.</strong> A surprise party in a hired castle is somebody else’s dream.</li><li><strong>Think about stairs.</strong> If a parent or a bad knee is coming, book somewhere with an elevator and a bath.</li><li><strong>Give people a shorter way in.</strong> The family comes for the weekend. The two of you stay on for the week.</li></ul>
<h2>Two to four people</h2>
<ul><li>A small house with a view and a long lunch.</li><li>The place you nearly went when you were twenty-one.</li><li>One day of something you’ve been scared of, with people who’ll film it.</li></ul>
<h2>Six or more</h2>
<ul><li>One big house, one hired cook for one night. <a href="../group-trip-ideas/#bighouse">These take the whole group</a>. Cheaper than eight restaurant bills, and nobody has to book a table.</li><li>A lake, a boat for a day, and a playlist everyone adds to.</li><li>A home-town reunion, for friends who’ve never met each other.</li></ul>
<h2>By season</h2>
<ul><li><strong>December and January:</strong> prices jump around the holidays and drop soon after. Move the party to the middle of January, somewhere with a fire or somewhere with sun.</li><li><strong>February and March:</strong> snow, or a city break when museums are quieter.</li><li><strong>April to June, and September:</strong> nearly everything’s open and it isn’t too hot. The easiest months to please a group.</li><li><strong>July and August:</strong> book early, go north or go high.</li></ul>
''' + GIFT_TABLE + '''<h2>Who pays for the birthday person?</h2>
<p>There’s no rule, so say it in the invitation. Three fair versions:</p>
<ul><li><strong>They invited everyone to something expensive:</strong> they pay their own way, and maybe for one dinner.</li><li><strong>Friends planned it as a surprise:</strong> friends cover their room.</li><li><strong>In between:</strong> everyone pays their own way, and the group buys the birthday dinner.</li></ul>
<h2>Invite people kindly</h2>
<p>Give the whole price, not only the room. Then give an easy way out: “Come for all of it, for Saturday dinner, or not at all, and I’ll love you the same.” Some people can’t afford your birthday. Make that a comfortable thing to say. You can use the <a href="../find-a-date-that-works-for-everyone/">date finder</a> for the weekend and the <a href="../group-trip-budget-template/">budget calculator</a> for the number.</p>''',
 [('Where can I go for my birthday as an adult?', 'Choose by group size. Alone or as a pair, a city with one great dinner works well. For six or more, rent one house, because it’s cheaper and everyone can come and go.'),
  ('Is it OK to travel alone on my birthday?', 'Yes, and lots of people love it. Book one thing to look forward to on the day, and plan a call with someone at home.')],
 ('Turning something with a zero in it? Find people to go with.', 'Find travelers free')),

('bachelorette-trip-planning', 'Bachelorette Trip Cost Calculator, and Real 2027 Prices', 'Planning a bachelorette trip',
 'See what each guest pays, with or without covering the bride.',
 f'Who pays for a bachelorette trip? Work out each guest’s share, see what {HEN_COUNT} activities cost in 13 cities, and get a free budget sheet.',
 'santorini', '''
<p class="lead">You’ve been put in charge of one person’s happiness and nine people’s bank accounts. The hard part isn’t the matching shirts. It’s the money, so do that first. The amounts below are only examples, in any currency.</p>''' + BRIDE + '''
<p><strong>Want it as a spreadsheet?</strong> <a href="../files/bachelorette-trip-budget.xlsx" download>Download the bachelorette budget for Excel and Google Sheets</a>. It splits the bride’s share for you, keeps track of who’s paid, and has a page to plan the weekend.</p>
<h2>Start with the bride</h2>
<p>Ask her four things, and believe the answers:</p>
<ol><li>Who has to be there?</li><li>What would you hate? (Strippers, sashes, surprises.)</li><li>Rest, party or both?</li><li>Is anyone on the list short of money, pregnant or not drinking?</li></ol>
<h2>Who pays for what?</h2>
<p>There isn’t a rule, whatever anyone’s cousin says. What’s common in the US is that guests pay their own way and split the bride’s share of the room and the activities. She often pays for her own flight. If that makes it too expensive, do it differently:</p>
<ul><li>Everyone treats her to one dinner, and she pays for the rest herself.</li><li>Those who can put more in do it quietly, through you.</li><li>Choose a cheaper trip. This one fixes most problems.</li></ul>
<h2>Say the whole number</h2>
<p>Before you book, send one total for each person: room, activities, group dinners, decorations, the bride’s share. Leave flights as a separate line. The calculator above does the sum. The <a href="../files/bachelorette-trip-budget.xlsx" download>spreadsheet</a> does too, and keeps it. Settle up afterward with the <a href="../split-trip-costs/">cost splitter</a>.</p>
''' + HEN_TABLE + '''<h2>What do people usually spend?</h2>
<p>Zola, a wedding website, <a href="https://www.zola.com/expert-advice/bachelorette-party-checklist" rel="noopener">asked 1,500 couples</a> in September 2024. The most common answer was $375 a person. Zola puts the average at $745, though the answers it lists work out at nearer $620. Don’t treat any of them as a target.</p>
<p><strong>How long?</strong> Two nights is plenty if people can drive. If most are flying, a third night makes the fare worth it.</p>
<h2>A message you can copy</h2>
<ul><li>“Hi everyone! We’re planning a weekend for Ana, 14 to 16 May. It’ll be about 380 each plus travel, including her share. If that’s not doable, no explanation needed: message me, and come to the dinner at home on the 22nd instead. Can you tell me by Friday?”</li></ul>
<p>The second plan at home matters. It turns “I can’t afford it” into “see you on the 22nd”.</p>
<h2>A simple timeline</h2>
<ul><li><strong>Four to six months before:</strong> guest list, date and budget. The <a href="../find-a-date-that-works-for-everyone/">date finder</a> helps.</li><li><strong>Three to four months:</strong> collect deposits, then book the house. In that order.</li><li><strong>Two months:</strong> one big activity, one big dinner.</li><li><strong>Two weeks:</strong> rooms, rides, allergies, who’s bringing what.</li><li><strong>The week after:</strong> final sums and photos in one place.</li></ul>
<h2>On the weekend</h2>
<ul><li>One plan per half day. People will be tired, and one of them will be crying happily in the bathroom.</li><li>Introduce people who don’t know each other before the first drink.</li><li>Sort out rides home before you go out. Nobody walks back alone.</li><li>Keep a quiet hour each day, for the bride most of all.</li></ul>
<p>Many people hold this two or three weeks before a wedding, or earlier. Not the night before.</p>''',
 [('Who pays for a bachelorette trip?', 'There’s no fixed rule. Commonly in the US, each guest pays their own way and the group splits the bride’s share of the room and activities, while she often covers her own flight. Agree on it before booking.'),
  ('How much should a bachelorette trip cost?', 'Whatever the guest with the least to spend can manage. In a 2024 survey by Zola, a wedding website, the most common answer was $375 a person, and answers ran from $50 to several thousand. Ask privately, set the total per person before you book, and offer a cheaper event at home for anyone who can’t come.')],
 ('Planning a trip of your own after this one?', 'Find travelers free')),

('vacation-with-another-family', 'Vacation With Another Family: Split Costs, Match School Breaks', 'Going on vacation with another family',
 'Split the bill fairly, see if your school breaks match, and where kids go free.',
 f'How to go on vacation with another family: split costs fairly, check if your 2027 school breaks match, and see {KID_COUNT} places where children go free.',
 'lake', '''
<p class="lead">The dream is that the children entertain each other while the adults finish a sentence. It really can be like that. It takes one slightly awkward conversation before you book. Here’s the money part of it. The amounts are only examples.</p>''' + FAMILIES + '''
''' + SCHOOL_TABLE + '''<h2>Try a weekend first</h2>
<p>You know them from school pickup. You don’t know what happens at bedtime. Two nights somewhere close will tell you more than a year of barbecues.</p>
<h2>Eight things to ask before you book</h2>
<ol><li>What do you want to spend, all in?</li><li>What time do your children sleep and wake up?</li><li>Screens: when and how much?</li><li>Sweets, sodas, snacks?</li><li>Can I tell your child to stop, and can you tell mine?</li><li>Naps: do we plan around them, or split up?</li><li>How do you feel about us doing separate days?</li><li>Allergies, pets, fear of water?</li></ol>
<h2>Splitting the bill</h2>
<ul><li><strong>The house:</strong> two families of a similar size usually go half and half. If one has four people and the other has six, split by bedroom, or count each child as half a person. Pick one before you see the price.</li><li><strong>Groceries:</strong> put money in at the start, and buy wine separately.</li><li><strong>Eating out:</strong> each family pays its own. It saves so much arithmetic.</li></ul>
<p>The <a href="../room-split-calculator/">room split calculator</a> and the <a href="../split-trip-costs/">cost splitter</a> do the sums.</p>
''' + KID_TABLE + '''<h2>Choose the right house</h2>
<ul><li>A bathroom for each family. This is the one to pay for.</li><li>A door between where children sleep and where adults talk.</li><li>Two places to sit, so one of them can be quiet.</li><li>If there’s water, ask how it’s fenced.</li></ul>
<h2>Around water, name one person</h2>
<p>With four adults there, everyone thinks someone else is watching. Take turns, fifteen or twenty minutes each, out loud: “I’ve got them.” No phone, no drink, no book. Then hand over just as clearly.</p>
<h2>Swap evenings off</h2>
<p>Night one, they go out and you stay in. Night two, the other way round. It’s worth more than the pool.</p>
<h2>Plan a day apart</h2>
<p>Put it in the plan from the start, around the middle. Your own children need you to themselves, and you need a day of not being polite.</p>
<h2>If your child is going without you</h2>
<p>Give the other parents a signed letter of permission, a copy of the insurance and any medical details, and your numbers. For travel abroad, border officers may ask for the letter. The US government suggests <a href="https://www.usa.gov/travel-documents-children" rel="noopener">a letter in English, and notarized</a>, saying that you know your child is traveling with that adult and that you give permission. If there are two parents, both should sign it. Some countries have stricter rules, so ask the embassy of the place you’re visiting, and the airline, a few weeks ahead.</p>''',
 [('How do you split costs when two families vacation together?', 'Families of a similar size usually halve the house and shared groceries, and pay their own way at restaurants. If sizes differ, split by bedroom or count each child as half a person.'),
  ('When is spring break 2027 for schools?', f'Each district decides. Of the {len(SCHOOL_US)} US districts we checked, {SCHOOL_EASTER} are off in the week before or after Easter, which is March 28. Texas mostly goes March 8 to 19, and Cobb County, near Atlanta, waits until April 5 to 9.'),
  ('When is spring break 2027 for Florida schools?', 'It depends on the county. Miami-Dade, Hillsborough (Tampa) and Pasco are off March 22 to 26, and have Monday, March 29 off too. Orange County (Orlando) and Polk go a week earlier, March 15 to 19.'),
  ('When is spring break 2027 for Texas schools?', 'Of the districts we checked, North East and Northside in San Antonio are off March 8 to 12. Austin, Arlington and Frisco are off March 15 to 19.'),
  ('When is March break 2027 in Canada?', 'Ontario is off March 15 to 19, Nova Scotia March 8 to 12, and New Brunswick and Montreal’s CSSDM schools March 1 to 5. Vancouver is off March 15 to 29, and Manitoba March 26 to April 2.'),
  ('How do you vacation with another family without falling out?', 'Agree on budget, bedtimes and house rules before you book, get a bathroom for each family, and plan at least one day apart.')],
 ('A trip without the children for once? Find people to go with.', 'Find travelers free')),

('solo-travel-tips', 'Solo Travel Tips for Introverts, Beginners and Women', 'Solo travel tips',
 'Twenty small things that make going alone easier, from people-shy to pro.',
 'Twenty solo travel tips, the best places for introverts, safety advice for women country by country, and a card to fill in for your first hour. No “just go!”',
 'mountains', '''
<p class="lead">Most solo travel advice is “just go!”, usually from somebody who’d talk to a lamp post. These are for everyone else.</p>
<h2>Before you leave</h2>
<ol><li><strong>Arrive in daylight.</strong> Everything’s easier to find, and it’s friendlier.</li><li><strong>Book the first two nights,</strong> somewhere central. Leave the rest looser if you like.</li><li><strong>Write out your first hour.</strong> Airport, train, door. After that you’ll be fine.</li><li><strong>Pack less.</strong> You’ll carry it on every staircase. Here’s <a href="../solo-travel-packing-list/">a list</a>.</li><li><strong>Give one person your plan,</strong> and agree when you’ll message.</li></ol>
<h2>Your first hour, on one card</h2>
<p>Fill in what you know. The gaps are what to look up tonight.</p>''' + ARRIVE_TOOL + '''
<h2>If you’re an introvert</h2>
<ol start="6"><li><strong>Choose things with a task.</strong> A cooking class gives you something to do with your hands and a reason to talk.</li><li><strong>Go early.</strong> You can always leave a hostel dinner after forty minutes. Nobody’s counting.</li><li><strong>Get a private room in a sociable place.</strong> People when you want them, a door when you don’t.</li><li><strong>One social thing a day is enough.</strong> Zero is fine too.</li><li><strong>Carry a book or a sketchpad.</strong> It’s a shield, and also what people ask about.</li></ol>
<h2>Good places to go alone if you’re an introvert</h2>
<p>You don’t need an empty place. You need one where being alone looks normal and you can stop talking whenever you like.</p>
<ul><li><strong>Japan.</strong> Counter seats made for one, quiet trains, and ramen places where you order from a machine. Here’s <a href="../travel-buddy-for-japan/">how to plan it</a>.</li><li><strong>Iceland.</strong> Join a day tour and you’ll spend most of it looking out of a window. In the evening, sit in a hot pool with your eyes shut. Nobody minds.</li><li><strong>Switzerland by train.</strong> A window seat, a mountain and a sandwich. It’s expensive, so go for a few days.</li><li><strong>A small town beside a national park,</strong> like Bar Harbor in Maine. You walk all day, nod at people, and that’s the talking done.</li><li><strong>A walking route where a company moves your bag.</strong> You have a path to follow, a room each night, and the same few faces at breakfast. <a href="../find-a-hiking-buddy/">Walking clubs</a> are good for practice at home.</li><li><strong>A museum city in winter.</strong> Edinburgh, Copenhagen or Chicago in February. Warm rooms, short lines, and a reason to be quiet.</li></ul>
<p>What to skip the first time: party islands, hostels with a bar crawl, and anywhere you’d need to haggle before coffee.</p>
<h2>Eating alone</h2>
<ol start="11"><li><strong>Make lunch the big meal.</strong> It’s cheaper, and full of people on their own.</li><li><strong>Ask for the bar or the window.</strong></li><li><strong>Markets and food halls</strong> solve it completely.</li></ol>
<h2>Staying safe</h2>
<ol start="14"><li><strong>Keep a second card and some cash apart</strong> from your wallet.</li><li><strong>Look up directions indoors,</strong> then walk as if you live there.</li><li><strong>Don’t tell strangers where you’re staying</strong> or that you’re alone.</li><li><strong>Trust the uncomfortable feeling.</strong> You can be rude. You’ll never see them again.</li></ol>
<h2>Traveling alone as a woman</h2>
<p>Most trips are fine, and some places take more care than others. We read the British government’s current advice for women and wrote down what it says, with what to do about it:</p>
<ul><li><a href="../travel-buddy-for-japan/#women">Japan</a>: rare trouble, apart from packed commuter trains.</li><li><a href="../travel-buddy-for-thailand/#women">Thailand</a>: take care at full moon parties and late-night bars.</li><li><a href="../travel-buddy-for-vietnam/#women">Vietnam</a>: book every ride in an app.</li><li><a href="../travel-buddy-for-bali/#women">Bali</a>: easy days, more care at night, and a real warning about spirits.</li><li><a href="../travel-buddy-for-costa-rica/#women">Costa Rica</a>: official taxis, and back before dark.</li><li><a href="../travel-buddy-for-morocco/#women">Morocco</a>: a lot of unwanted attention, mostly in the medinas.</li></ul>
<p>Three habits work anywhere. Book the ride home before you go out. Ask for a room that isn’t on the ground floor. And tell one person where you are each evening. Rather not go alone the first time? These <a href="../solo-travel-groups-for-women/">companies run trips just for women</a>.</p>
<h2>What to say when people ask</h2>
<ul><li><strong>“Just the one?”</strong> “Yes, by the window, please.”</li><li><strong>“Are you here on your own?”</strong> from someone nice: “For today, yes. How about you?”</li><li><strong>“Are you here on your own?”</strong> from someone who isn’t: “No, I’m meeting a friend.” You don’t owe anybody the truth about that.</li><li><strong>“Aren’t you scared?”</strong> from your aunt: “A bit. I’ll send you a photo when I get there.”</li></ul>
<h2>Small things nobody tells you</h2>
<ul><li>There’s nobody to watch your bag. Pick a small one that fits in the bathroom with you.</li><li>Take your own photo by asking someone who’s just asked you to take theirs.</li><li>Lock up your passport and carry a photo of it, unless the law there says to carry the real one.</li><li>Learn “no, thank you” first, then “please”, then “delicious”.</li><li>If you get sick, tell the front desk. You need one person in the building who knows.</li></ul>
<h2>Money and energy</h2>
<ol start="18"><li><strong>Stay longer in fewer places.</strong> Cheaper, calmer, and people start to say hello.</li><li><strong>Plan one lazy day in every four.</strong> Being the only one who decides is tiring.</li><li><strong>Share the expensive bits.</strong> A taxi, a boat, a day’s car. Ask at breakfast, or find a <a href="../find-a-travel-buddy/">travel buddy</a> for just that part.</li></ol>
<h2>When you feel lonely</h2>
<p>You probably will, for an hour or so, around the second evening. It doesn’t mean you’ve made a mistake. Eat something warm, go where there are lights and people, and message a friend. By morning you’ll wonder what that was about.</p>
<p>Nervous about the airport? Read <a href="../flying-alone-first-time/">flying alone for the first time</a>.</p>''',
 [('Where should an introvert travel alone?', 'Somewhere being alone looks normal and you can stop talking when you like. Japan, Iceland, Switzerland by train, a small town beside a national park, or a museum city in winter all work well.'),
  ('How do I start traveling alone?', 'Pick a walkable place that’s easy to reach, go for three to five nights, arrive in daylight, and book your room and one activity with other people.'),
  ('Is solo travel good for introverts?', 'Often it’s ideal. You choose when to be with people and when to stop. A private room in a sociable guesthouse gives you both.')],
 ('Company when you want it, and none when you don’t.', 'Meet travelers free')),

('find-a-backpacking-buddy', f'Find a Backpacking Buddy, and {HOP_COUNT} Backpacker Buses and Groups', 'Find a backpacking buddy',
 f'Company for one leg or the whole route, and {HOP_COUNT} buses and groups.',
 f'How to find a backpacking buddy for a leg, a trek or a longer trip, and {HOP_COUNT} hop-on buses, groups and travel passes compared by price and age.',
 'dunes', '''
<p class="lead">You don’t need one person for three months. You need someone for the night bus, someone for the trek and someone for that expensive island. They needn’t be the same someone.</p>
<p>Mean backpacking with a tent, on a trail? You want the <a href="../find-a-hiking-buddy/">hiking buddy guide</a>, which has clubs and partner boards.</p>
<h2>Look for a leg, not a life partner</h2>
<p>“Anyone backpacking Asia this year?” is too big to answer. This isn’t:</p>
<ul><li>“Luang Prabang to Hanoi, about 3 to 12 February, slow boats and buses, dorms, around 35 a day. Want to share the route?”</li></ul>
<h2>Where to find people</h2>
<ul><li><strong>The hostel kitchen, two days before you leave.</strong> Half the people there are going the same way.</li><li><strong>Hostel noticeboards and group chats.</strong> Ask at the desk if there’s one.</li><li><strong>Multi-day treks and boat trips.</strong> You’ll come out of it with a group.</li><li><strong>Travel buddy apps, before you fly.</strong> Useful for the first week, when you know nobody.</li></ul>
<h2>Routes where you’ll never be short of company</h2>
<ul><li><strong>Thailand, Laos and Vietnam, one to three months.</strong> The most walked path there is. Here’s <a href="../travel-buddy-for-thailand/">how to share a trip in Thailand</a>. Drier in most places from November to March, though central Vietnam stays wet into December. Good first legs to share: the slow boat from the Thai border to Luang Prabang, and <a href="../travel-buddy-for-vietnam/">Vietnam from end to end</a>.</li><li><strong>The Balkans, two to five weeks.</strong> Slovenia down to Albania, by bus. Few trains, cheap rooms, and the same faces in every hostel. May, June and September.</li><li><strong>Central America, one to two months.</strong> Mexico to <a href="../travel-buddy-for-costa-rica/">Costa Rica</a> or the other way. Dry from about December to April. Share the shuttles and the volcano hikes.</li><li><strong>Peru and Bolivia, three to five weeks.</strong> Best from May to September. Go up slowly, with someone who’ll notice if you’re not well.</li><li><strong>Europe by rail, two to six weeks.</strong> Night trains are priced by the bed, and four of you can fill a four-bed compartment.</li></ul>
''' + HOP_TABLE + '''<h2>What you’ll save, and what you won’t</h2>
<p>Dorm beds, buses and noodles cost the same for two as for one. You save on private rooms, taxis from the bus station at midnight, hired boats, scooters with two helmets, and guides who charge by the day. On a cheap route that’s a few dollars here and there. In Europe or Costa Rica it’s much more. <a href="../travel-buddy-for-costa-rica/#share">Here are real Costa Rica prices</a> for one, two and four.</p>
<h2>Five questions for the bus stop</h2>
<ol><li>What do you spend a day, honestly?</li><li>Dorms, or a room between us?</li><li>Do you book ahead or turn up?</li><li>How often do you drink?</li><li>Where do you need to be, and by when?</li></ol>
<h2>Money between people who’ve just met</h2>
<ul><li>Pay your own way wherever you can. Take turns for small things.</li><li>If you share a room or a car, settle the same day.</li><li>Don’t lend large amounts, don’t hold anyone’s passport, and don’t let them hold yours.</li><li>Never carry a bag or parcel over a border for anybody.</li></ul>
<h2>How to split up nicely</h2>
<p>Say at the start: “Let’s do it as far as Hanoi, and then see.” Now there’s a natural end. If it isn’t working before that, you don’t need a reason: “I’m going to do the next bit on my own. It’s been great.” You’ll run into each other again two towns later. Everybody does.</p>
<h2>Stay able to leave</h2>
<p>Keep your own money, phone, documents and ticket out. Tell somebody at home who you’re with now, and send a photo of the two of you. It’s a nice picture and a useful one. The <a href="../travel-buddy-safety/">safety checklist</a> has the rest.</p>
<p>Heading for the hills? See <a href="../find-a-hiking-buddy/">how to find a hiking buddy</a>.</p>''',
 [('How do I find a backpacking partner?', 'Ask for company on one specific leg, with dates and a daily budget. Hostels two days before you move on, group treks and travel buddy apps are the easiest places to find it.'),
  ('Is it better to backpack alone or with someone?', 'Mix them. Go alone for the freedom, and join people for treks, night journeys and expensive places. It’s easy to do when you agree on one leg at a time.')],
 ('Name the leg and the week. Find someone on the same bus.', 'Find a backpacking buddy')),
]
