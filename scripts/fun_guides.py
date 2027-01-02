from shares import table as SHARE
from seniors import COUNT as PERK_COUNT, TABLE as PERK_TABLE
from houses import COUNT as HOUSE_COUNT, TABLE as HOUSE_TABLE
from clubs import COUNT as CLUB_COUNT, TABLE as CLUB_TABLE
from ski_weeks import WEEKS as SKI_WEEKS
from say import tour
from ski_friends import TABLE as SKI_FRIENDS
"""A fourth set of guides: things to play and pass on, and more kinds of trip. Same shape as more_guides.py."""

COUNTDOWN = '''
<form class="tool" id="tool" aria-label="Trip countdown">
 <div id="out" role="status"></div>
 <div class="pair" style="margin-top:22px"><div><label for="where">Where to?</label><input id="where" maxlength="40" autocomplete="off" value="Lisbon"></div><div><label for="when">When do you leave?</label><input type="date" id="when"></div></div>
 <p class="acts"><a class="btn dark" id="wa" target="_blank" rel="noopener" href="https://wa.me/">Send to the group</a><button type="button" class="btn plain" id="copy">Copy the link</button><button type="button" class="btn plain" id="chart">Print a chart for kids</button></p><p id="said" role="status"></p>
 <style>#grid{display:none}@media print{#tool .pair,#jobs,#said{display:none!important}#grid{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-top:20px}#grid div{border:2px solid #0f172a;border-radius:10px;height:20mm;padding:4px 8px;break-inside:avoid;font-size:12px}#grid div:last-child{grid-column:1/-1}#out strong,#out p{display:none!important}#out span{font-size:40px;font-weight:800}#grid b{display:block;font-size:26px;line-height:1.2}}</style>
 <div id="grid"></div>
 <div id="jobs"><h3>Your dates</h3><ul id="dates"></ul><p class="acts"><button type="button" class="btn plain" id="cal">Add them to my calendar</button></p></div>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),pad=n=>String(n).padStart(2,'0');
const d=new Date();d.setDate(d.getDate()+60);$('when').value=d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
const read=()=>{const m=/^#(\\d{4}-\\d{2}-\\d{2})~(.{1,400})$/.exec(location.hash);if(!m)return;try{$('where').value=decodeURIComponent(m[2]).slice(0,40);$('when').value=m[1]}catch{}};
const link=()=>'https://roamsquad.app/trip-countdown/#'+$('when').value+'~'+encodeURIComponent($('where').value.trim()||'Our trip');
const JOB=[[90,'Check every passport date now, then book the thing that sells out.'],[30,'Agree on the days, and check the entry rules again.'],[14,'Time to divide up the packing list.'],[7,'Do your laundry. You know you’ll need it.'],[2,'Save the tickets offline and charge everything.'],[1,'Go to bed. You won’t sleep, but go to bed.']];
const TODO=[[180,'Check everyone’s passport dates'],[90,'Book flights and the thing that sells out'],[30,'Agree on the days and check entry rules'],[14,'Divide up the packing list'],[7,'Laundry, and tell your bank if it asks'],[2,'Save tickets offline and charge everything'],[0,'Leave!']];
let coming=[];
const plan=(y,m,x,days)=>{coming=days<0?[]:TODO.map(j=>[new Date(y,m-1,x-Math.min(j[0],days)),j[1]]);$('jobs').hidden=!coming.length;$('dates').replaceChildren(...coming.map(c=>{const li=el('li');li.append(el('strong',{textContent:c[0].toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric',year:'numeric'})}),': '+c[1]);return li}))};
$('cal').onclick=()=>{const esc=t=>t.replace(/[\\\\;,]/g,c=>'\\\\'+c),day=d=>d.getFullYear()+pad(d.getMonth()+1)+pad(d.getDate()),place=$('where').value.trim()||'Our trip',stamp=new Date().toISOString().replace(/[-:]|\\.\\d+/g,'');
 const ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Roamsquad//Trip countdown//EN',...coming.flatMap((c,i)=>['BEGIN:VEVENT','UID:'+stamp+'-'+i+'@roamsquad.app','DTSTAMP:'+stamp,'DTSTART;VALUE=DATE:'+day(c[0]),'SUMMARY:'+esc(place+': '+c[1]),'TRANSP:TRANSPARENT','END:VEVENT']),'END:VCALENDAR',''].join('\\r\\n');
 const a=el('a',{href:URL.createObjectURL(new Blob([ics],{type:'text/calendar'})),download:'trip-dates.ics'});document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),9000);$('said').textContent='Open the file to add '+(coming.length===1?'the date.':'all '+coming.length+' dates.')};
function show(){const out=$('out'),[y,m,x]=$('when').value.split('-').map(Number),place=$('where').value.trim()||'Our trip';
 if(!(y>1900)){out.textContent='Choose the day you leave.';$('jobs').hidden=true;return}
 const now=new Date(),days=Math.round((Date.UTC(y,m-1,x)-Date.UTC(now.getFullYear(),now.getMonth(),now.getDate()))/864e5);
 plan(y,m,x,days);
 const big=days>1?days+' days':days===1?'1 day':days===0?'Today!':'You’ve left',job=days>0?JOB.find(j=>days>=j[0]):null;
 out.replaceChildren(el('span',{textContent:place}),el('strong',{className:'count',textContent:big}),el('p',{textContent:days>0?(days>13?'That’s '+Math.floor(days/7)+' weeks'+(days%7?' and '+days%7+(days%7===1?' day':' days'):'')+'. ':'')+(job?job[1]:''):days===0?'Passport, phone, card. Go.':'Hope it was a good one. Where next?'}));
 $('wa').href='https://wa.me/?text='+encodeURIComponent((days>0?(days===1?'1 day':days+' days')+' until '+place+'! ':place+'! ')+link())}
const chart=()=>{const [y,m,x]=$('when').value.split('-').map(Number),now=new Date(),days=y>1900?Math.round((Date.UTC(y,m-1,x)-Date.UTC(now.getFullYear(),now.getMonth(),now.getDate()))/864e5):0,n=Math.min(days,30);
 $('grid').replaceChildren(...(n>0?Array.from({length:n+1},(_,i)=>{const c=el('div');c.append(el('b',{textContent:i===n?'GO!':n-i}),new Date(y,m-1,x-n+i).toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'}));return c}):[]));return [n,days,new Date(y,m-1,x-n)]};
addEventListener('beforeprint',chart);
$('chart').onclick=()=>{const [n,days,from]=chart();if(n<1){$('said').textContent='Choose a day that’s still to come first.';return}$('said').textContent=days>30?'The chart covers the last 30 days, so start crossing off on '+from.toLocaleDateString('en-US',{month:'long',day:'numeric'})+'.':'';print()};
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(link());$('said').textContent='Copied. Anyone who opens it sees your countdown.'}catch{$('said').textContent=link()}};
$('where').oninput=$('when').onchange=show;$('tool').onsubmit=e=>e.preventDefault();addEventListener('hashchange',()=>{read();show()});read();show();
}
</script>'''

ROAD = {
    'Easy ones': ['What’s the best meal you’ve ever had on a trip?', 'Which song do you never skip?', 'What did you want to be when you were eight?', 'What’s your worst travel story?', 'What’s a small thing that makes your day?', 'Which town have we passed that you’d actually live in?', 'What did you eat all the time as a kid?', 'What’s the best thing you own that cost almost nothing?', 'What’s your go-to order at a gas station?', 'Morning drive or night drive?', 'What’s the first trip you remember?', 'Which smell takes you straight back home?', 'What’s a place you’ve been that nobody’s heard of?', 'What was your first car, or the first one you remember?', 'Which day of the week are you at your best?', 'What do you cook when you can’t be bothered to cook?', 'What’s the last photo on your phone?', 'Which holiday from childhood would you do again exactly?', 'What’s a film you can quote from start to finish?', 'If we turned off at the next exit, what would you want to be there?'],
    'Funny ones': ['What’s the dumbest thing you’ve ever packed?', 'Who in this car would last longest on a desert island?', 'What’s your most useless talent?', 'What’s the worst haircut you’ve had, and is there a photo?', 'Which snack says the most about a person?', 'What have you pretended to like for years?', 'If this trip were a film, what would go wrong next?', 'What’s the pettiest thing you’re still annoyed about?', 'What would the title of your autobiography be, based on this week?', 'What’s the strangest thing you believed as a child?', 'Which of us would talk their way out of a parking ticket?', 'What’s the worst present you’ve ever given?', 'What’s a rule in your house that visitors find odd?', 'If your suitcase could talk, what would it complain about?', 'Which fictional character would be terrible on this trip?', 'What’s the longest you’ve gone without realizing something was on your face?', 'What would you be arrested for, if your friends had to guess?', 'What’s the most ridiculous argument you’ve won?', 'What do you do in an empty elevator?', 'Which animal would be the rudest if it could speak?'],
    'Deeper ones': ['When did you last change your mind about something big?', 'What’s something you’re glad didn’t work out?', 'Who taught you the most, outside your family?', 'What would you do with a year off and enough money?', 'What do people often get wrong about you?', 'What’s a decision you’d make again without thinking?', 'When do you feel most like yourself?', 'What are you looking forward to, apart from the next stop?', 'What did you believe at twenty that you don’t now?', 'What’s the kindest thing a stranger has done for you?', 'What are you better at than you let on?', 'Which friendship has surprised you most?', 'What would you tell yourself on the first day of your job?', 'What have you quit that you’re proud of quitting?', 'What do you miss that you didn’t expect to miss?', 'What’s worth being late for?', 'When were you last properly brave?', 'What’s something you want to be asked about more often?', 'What would your perfect ordinary Tuesday look like?', 'What do you hope people say after you’ve left the room?'],
    'For couples': ['What was your first impression of me, honestly?', 'Which of our trips would you do again tomorrow?', 'What do I do that always makes you laugh?', 'What’s something new you’d like us to try this year?', 'What’s your favorite ordinary day we’ve had?', 'Where should we be ten years from now?', 'When did you know this was going somewhere?', 'What did you tell your friends about me after the first date?', 'Which of my habits did you secretly pick up?', 'What’s one thing we should stop doing on trips?', 'What’s the best decision we’ve made together?', 'Where were we when you last laughed until it hurt?', 'What should we learn to do together?', 'Which of us is the better traveler, and what’s your evidence?', 'What would you like more of from me?', 'What’s a tiny thing I did that you still remember?', 'If we had a free weekend and no phones, what would we do?', 'Which place felt most like us?'],
    'For people who’ve just met': ['How did you end up on this trip?', 'What’s the longest you’ve been away from home?', 'What’s one thing you always do in a new city?', 'Are you a window or an aisle person, and why?', 'What would your friends warn us about?', 'What’s next after this trip?', 'What’s the best trip you’ve taken with people you didn’t know?', 'What do you do on the first evening in a new place?', 'What’s something people from your hometown always say?', 'What are you hoping we do on this trip?', 'What’s your thing: food, views, history or naps?', 'What do you need in the morning before you can talk?', 'Which place did you expect to love and didn’t?', 'What do you always end up bringing home?', 'Who’s the best person you’ve ever traveled with, and why?', 'What’s a skill you have that might come in useful this week?', 'What’s the furthest you’ve gone for a meal?', 'What should we know about you when you’re hungry?'],
    'For families': ['If you were in charge of today, what would we do?', 'What’s the best thing that’s happened in this car?', 'Which of us would make the best pirate?', 'What should we name the car?', 'What was Grandma or Grandpa like at your age?', 'Which animal would you bring on this trip?', 'What’s the best sandwich that could ever exist?', 'What’s something a grown-up here is bad at?'],
}
RATHER = {
    'Places': ['live a year by the sea|live a year in the mountains', 'visit every country once|visit one country a hundred times', 'see the northern lights|swim over a coral reef', 'have a week in a tiny village|have a week in the biggest city on earth', 'travel only in summer|travel only in winter', 'sleep in the desert|sleep in a treehouse', 'wake up to the sound of waves|wake up to complete silence', 'go back to your favorite place|go somewhere you’ve never heard of', 'stay in a castle with no heating|stay in a dull hotel with a perfect shower', 'have a great view and a bad bed|have a great bed and a view of a wall', 'spend a rainy week in Scotland|spend a boiling week in the desert', 'live out of a van for a year|live on a boat for a year', 'see a famous place with a crowd|see a lesser one completely alone', 'have a city to yourself for a day|have a beach to yourself for a week'],
    'On the way': ['take a 12-hour bus|take three flights with long waits', 'always have the middle seat|always have the last boarding group', 'lose your suitcase|lose your phone', 'arrive five hours early|arrive with five minutes to spare', 'drive the whole way|never touch the map or the music', 'have no wifi for two weeks|have no hot showers for two weeks', 'take the scenic road and arrive in the dark|take the highway and arrive for dinner', 'sit beside a crying baby|sit beside someone who wants to talk all the way', 'sleep in an airport|sleep on an overnight bus', 'carry everyone’s bags|carry everyone’s passports', 'miss your flight there|miss your flight home', 'walk an hour to dinner|pay too much for a taxi', 'go through security ten times|go through passport control once with no pen', 'have a window that won’t open|have a seat that won’t recline'],
    'With people': ['travel with someone who’s always late|travel with someone who plans every minute', 'share a room with a snorer|share a room with someone who sets six alarms', 'go with your best friend|go with five interesting strangers', 'eat every meal together|meet only for dinner', 'be the one who plans|be the one who follows', 'get lost with someone calm|find the way with someone cross', 'tell a friend they snore|say nothing and never sleep', 'travel with your boss|travel with your ex', 'share a tent with a stranger|share a bathroom with nine friends', 'be in every photo|be in none of them', 'go with one person for a month|go with ten people for a weekend', 'be the only one who speaks the language|be the only one who doesn’t', 'travel with someone who photographs everything|travel with someone who’s always on their phone', 'split every bill evenly|work it out to the cent'],
    'With kids': ['have a pool with a giant slide|have a beach with no one else on it', 'travel by submarine|travel by hot-air balloon', 'share a bed with a penguin|share a bed with a very small horse', 'eat ice cream for breakfast all week|stay up late all week', 'visit the dinosaurs|visit the moon', 'have a window seat next to a wizard|have an aisle seat next to a pirate', 'let your parents pick everything|have to pick everything yourself', 'sleep in a tent in the rain|sleep in a castle with a friendly ghost', 'ride an elephant-sized dog|ride a dog-sized elephant', 'swim with sea turtles|feed a giraffe', 'build the biggest sandcastle ever|find real treasure', 'forget your toothbrush|forget your pajamas', 'go to a theme park on the hottest day|go on the rainiest day with no lines', 'have a suitcase that follows you|have shoes that never get tired', 'only whisper all day|only sing all day', 'bring home a rock that talks|bring home a shell that sings', 'be the pilot|be the person who hands out the snacks', 'go on vacation with ten cousins|go with one best friend'],
    'Food': ['eat only street food|eat only in restaurants', 'try everything once|find one favorite and stick to it', 'give up coffee for the trip|give up dessert for the trip', 'cook together every night|never cook at all', 'eat the spiciest dish on the menu|eat the one nobody can translate', 'eat breakfast food all week|eat dessert first all week', 'have lunch with a view|have lunch that’s twice as good', 'eat one huge meal a day|eat six tiny ones', 'know what’s in it|find out afterward', 'queue an hour for the famous place|walk into the empty one next door', 'drink warm water all trip|eat cold food all trip'],
    'Money and time': ['have twice the money|have twice the days', 'fly first class to a hostel|fly economy to a palace', 'have one perfect day|have five good ones', 'get a free trip chosen by a friend|pay for one you chose yourself', 'leave tomorrow with no plan|leave in a year with a perfect one', 'spend it all on food|spend it all on the room', 'win a trip you must take alone|win one you must take with your whole family'],
}


def deck(kinds, label, lead):
    """A form that deals one card at a time from the lists printed further down the page."""
    return f'''
<form class="tool" id="tool" aria-label="{label}">
 <label for="kind">Which kind?</label><select id="kind"><option>All of them</option>''' + ''.join(f'<option>{k}</option>' for k in kinds) + f'''</select>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Next one</button><button type="button" class="btn plain" id="send">{lead}</button></p><p id="said" role="status"></p>
</form>
<script>
addEventListener('DOMContentLoaded',()=>{{
const $=i=>document.getElementById(i);let left=[],now='';
const cards=()=>[...document.querySelectorAll('.deck')].filter(l=>$('kind').value==='All of them'||l.dataset.kind===$('kind').value).flatMap(l=>[...l.children].map(x=>x.textContent));
const next=()=>{{if(!left.length)left=cards().filter(x=>x!==now);now=left.splice(Math.floor(Math.random()*left.length),1)[0];$('out').replaceChildren(Object.assign(document.createElement('strong'),{{className:'big',textContent:now}}));$('said').textContent=''}};
$('tool').onsubmit=e=>{{e.preventDefault();next()}};$('kind').onchange=()=>{{left=[];next()}};
$('send').onclick=async()=>{{const t=now+' '+document.querySelector('link[rel=canonical]').href;if(navigator.share&&matchMedia('(pointer:coarse)').matches){{navigator.share({{text:t}}).catch(()=>{{}});return}}try{{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it in the chat.'}}catch{{$('said').textContent=t}}}};next();
}});
</script>'''


ROAD_LISTS = ''.join(f'<h3>{k}</h3><ul class="deck" data-kind="{k}">' + ''.join(f'<li>{q}</li>' for q in v) + '</ul>' for k, v in ROAD.items())
RATHER_LISTS = ''.join(f'<h3>{k}</h3><ul class="deck" data-kind="{k}">' + ''.join('<li>Would you rather {} or {}?</li>'.format(*q.split('|')) for q in v) + '</ul>' for k, v in RATHER.items())
ROAD_N, RATHER_N = sum(map(len, ROAD.values())), sum(map(len, RATHER.values()))

IDEAS = [
    ('Rent one big house', 'Pick somewhere dull and pretty with a big kitchen. The house is the trip.', 'cheap', 'short', 'calm'),
    ('Walk an easy multi-day trail', 'Choose a route with luggage transfer, so you carry lunch and nothing else.', 'mid', 'week', 'active'),
    ('Food weekend in one city', 'One market, one cooking class, one long dinner. Walk between them.', 'mid', 'short', 'calm'),
    ('Cabin and hikes', 'A cabin near a trailhead. Whoever’s keen goes up, and whoever isn’t lights the fire.', 'cheap', 'short', 'active'),
    ('Road trip with three stops', 'Not seven stops. Three, with two nights in each.', 'mid', 'week', 'calm'),
    ('Surf or dive course', 'Everyone’s a beginner together, which is the fun of it.', 'mid', 'week', 'active'),
    ('Ski week in an apartment', 'Share the cooking and pick a resort with things to do off the slopes.', 'high', 'week', 'active'),
    ('Sail with a skipper', 'Split by cabin, a boat with a skipper can be closer to a hotel in price than you’d think.', 'high', 'week', 'calm'),
    ('Camp by a lake', 'One night if you’re unsure, two if you’re not. Borrow the tents.', 'cheap', 'short', 'active'),
    ('Night train to somewhere', 'The journey is half the trip, and it saves a night’s hotel.', 'mid', 'short', 'calm'),
    ('City swap', 'Stay with the friend who moved away. Bring dinner, and sleep on the floor.', 'cheap', 'short', 'calm'),
    ('Bike between towns', 'Flat, short days with a proper lunch. E-bikes keep everyone together.', 'mid', 'week', 'active'),
    ('Two weeks, one country', 'Go slowly enough that people can join for only half.', 'high', 'week', 'calm'),
    ('Volunteer or work week', 'Trail repair or a harvest. Useful, sociable and usually cheap.', 'cheap', 'week', 'active'),
    ('Rent a canal boat', 'Four miles an hour, everybody steers badly, and there’s a pub by every other lock.', 'mid', 'week', 'calm'),
    ('Go and see one big game', 'Any sport, any city. Buy the tickets first and plan everything else around them.', 'mid', 'short', 'active'),
    ('Off-season beach town', 'Half price, empty sand, sweaters and fries.', 'cheap', 'short', 'calm'),
    ('Hot springs and nothing else', 'A town with warm water and a good bakery. Book treatments early.', 'mid', 'short', 'calm'),
    ('A festival with proper beds', 'Rent a house nearby instead of a tent. You’ll outlast everyone.', 'high', 'short', 'active'),
    ('An island with one road', 'Rent scooters or bikes and swim at whatever’s next.', 'mid', 'week', 'active'),
    ('National park lodge', 'Book far ahead, stay inside the park, and be first on the trail.', 'high', 'short', 'active'),
    ('A house swap for a week', 'Trade homes with friends in another city. The stay is free and so is the kitchen.', 'cheap', 'week', 'calm'),
    ('Learn one thing together', 'Pottery, pasta, sailing, a language. Come home slightly less bad at it.', 'high', 'short', 'calm'),
    ('Someone’s home town', 'One friend plays guide. Every embarrassing landmark, every old bar.', 'cheap', 'short', 'active'),
]
IDEA_CARDS = ''.join(f'<li data-c="{c}" data-l="{n}" data-m="{m}"><label><input type="checkbox"><span><strong>{t}.</strong> {d}</span></label></li>' for t, d, c, n, m in IDEAS)
IDEA_TOOL = '''
<form class="tool" id="tool" aria-label="Group trip idea finder">
 <div class="pair"><div><label for="c">Budget</label><select id="c"><option value="">Any</option><option value="cheap">Low</option><option value="mid">Medium</option><option value="high">High</option></select></div><div><label for="l">How long</label><select id="l"><option value="">Any</option><option value="short">A weekend</option><option value="week">A week or more</option></select></div><div><label for="m">Mood</label><select id="m"><option value="">Any</option><option value="calm">Easygoing</option><option value="active">Active</option></select></div></div>
 <p id="n" role="status" style="margin-top:16px"></p><ul id="ideas" class="checks pick">''' + IDEA_CARDS + '''</ul>
 <p class="acts"><button type="button" class="btn dark" id="copy">Copy my picks as a vote</button></p><p id="said" role="status">Tick two to five ideas, then send them to the group.</p>
</form>
<script>
{
const $=i=>document.getElementById(i),all=[...$('ideas').children];
const show=()=>{let n=0;all.forEach(x=>{const ok=['c','l','m'].every(k=>!$(k).value||x.dataset[k]===$(k).value);x.hidden=!ok;n+=ok});$('n').textContent=n?n+(n===1?' idea':' ideas'):'Nothing fits all three. Change one of them.'};
$('copy').onclick=async()=>{const p=all.filter(x=>x.querySelector('input').checked);if(p.length<2){$('said').textContent='Tick at least two ideas first.';return}
 const t='Which trip? Reply with a number, and one you’d veto.\\n'+p.map((x,i)=>(i+1)+'. '+x.querySelector('strong').textContent.replace(/[.]$/,'')).join('\\n')+'\\nIdeas from https://roamsquad.app/group-trip-ideas/';
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into your group chat.'}catch{const a=Object.assign(document.createElement('textarea'),{value:t,rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
$('tool').onchange=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

SKI = '''
<form class="tool" id="tool" aria-label="Ski trip cost calculator">
 <h3>Shared by the group</h3>
 <div class="pair"><div><label for="n">People</label><input type="number" id="n" min="1" max="40" value="6" inputmode="numeric"></div><div><label for="house">Lodging, total</label><input type="number" id="house" min="0" step="any" value="1800" inputmode="decimal"></div>
 <div><label for="car">Cars or transfers, total</label><input type="number" id="car" min="0" step="any" value="300" inputmode="decimal"></div><div><label for="shop">Groceries, total</label><input type="number" id="shop" min="0" step="any" value="360" inputmode="decimal"></div></div>
 <h3>Each person</h3>
 <div class="pair"><div><label for="days">Days skiing</label><input type="number" id="days" min="0" max="30" value="3" inputmode="numeric"></div><div><label for="pass">Lift ticket, per day</label><input type="number" id="pass" min="0" step="any" value="120" inputmode="decimal"></div>
 <div><label for="hire">Rental gear, per day</label><input type="number" id="hire" min="0" step="any" value="55" inputmode="decimal"></div><div><label for="lesson">Beginner lessons, total</label><input type="number" id="lesson" min="0" step="any" value="150" inputmode="decimal"></div>
 <div><label for="fly">Getting there</label><input type="number" id="fly" min="0" step="any" value="200" inputmode="decimal"></div><div><label for="eat">Eating out</label><input type="number" id="eat" min="0" step="any" value="150" inputmode="decimal"></div></div>
 <div id="out" role="status"></div>
 <p class="acts"><button type="button" class="btn dark" id="copy">Copy for the group chat</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),val=i=>Math.max(0,+$(i).value||0),f=x=>Math.round(x).toLocaleString('en-US');
let msg='';
function show(){const n=Math.max(1,Math.floor(+$('n').value)||1),d=val('days'),base=(val('house')+val('car')+val('shop'))/n+val('fly')+val('eat'),lift=d*val('pass'),hire=d*val('hire');
 const rows=[['Beginner, with rental gear and lessons',base+lift+hire+val('lesson')],['Skier renting gear',base+lift+hire],['Skier with their own gear',base+lift],['Coming along, not skiing',base]];
 $('said').textContent='';$('out').replaceChildren(el('strong',{textContent:'From '+f(rows[3][1])+' to '+f(rows[0][1])+' each'}),...rows.map(([t,x])=>el('p',{textContent:t+': '+f(x)})));
 msg='Ski trip, the whole price for each person ('+n+' of us, '+d+(d===1?' day':' days')+' skiing):\\n'+rows.map(([t,x])=>'• '+t+': about '+f(x)).join('\\n')+'\\nIncludes lodging, getting there, food and lift tickets. In or out?\\nWorked out at https://roamsquad.app/ski-trip-with-friends/'}
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(msg);$('said').textContent='Copied. Paste it into your group chat.'}catch{const a=el('textarea',{value:msg,rows:8,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
$('tool').oninput=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

SUPPLEMENT = '''
<form class="tool" id="tool" aria-label="Single supplement calculator">
 <div class="pair"><div><label for="price">Price per person, two sharing</label><input type="number" id="price" min="0" step="any" value="1800" inputmode="decimal"></div><div><label for="extra">Single supplement</label><input type="number" id="extra" min="0" step="any" value="540" inputmode="decimal"></div>
 <div><label for="unit">The supplement is</label><select id="unit"><option value="a">Amount</option><option value="p">Percent</option></select></div><div><label for="n">Nights</label><input type="number" id="n" min="1" max="365" value="9" inputmode="numeric"></div></div>
 <div id="out" role="status"></div>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),val=i=>Math.max(0,+$(i).value||0),f=x=>Math.round(x).toLocaleString('en-US');
function show(){const p=val('price'),x=$('unit').value==='p'?p*val('extra')/100:val('extra'),n=Math.max(1,Math.floor(+$('n').value)||1);
 if(!p){$('out').replaceChildren(el('p',{textContent:'Add the price per person first.'}));return}
 $('out').replaceChildren(el('strong',{textContent:x?f(x/n)+' a night for your own room':'No extra to pay'}),el('p',{textContent:'You’d pay '+f(p+x)+' in total'+(x?', '+f(x/p*100)+'% more than someone sharing.':'.')}),...(x?[el('p',{textContent:'Compare that nightly figure with a private room booked separately. If you share, you keep '+f(x)+'.'})]:[]))}
$('unit').onchange=()=>{$('extra').value=$('unit').value==='p'?30:540;show()};$('tool').oninput=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

# Each row was read on the company's own page on December 31, 2026, or January 1, 2027.
ROOMS = [
 ('Contiki', 'https://www.contiki.com/en-us/travel-styles/solo-travel', 'Yes, with travelers of the same sex. Usually up to 6 in a room', 'Extra, on many trips. For travelers of 18 to 35'),
 ('EF Go Ahead', 'https://www.goaheadtours.com/travel-styles/solo-travel-tours', 'No need on its solo tours', '<strong>Included on its solo tours.</strong> Extra on the others'),
 ('EF Ultimate Break', 'https://www.efultimatebreak.com/trip-collections/solo-travel-trips', 'Yes, same gender. Often 2 to 6 in a room', 'Extra. Checkout shows the price. For travelers of 18 to 35'),
 ('Exodus', 'https://www.exodustravels.com/insights/solo-travel-room-sharing', 'Yes, same gender. <strong>No match? You get your own room free</strong>', 'Extra, in most places'),
 ('Explore Worldwide', 'https://www.exploreworldwide.com/experiences/holidays-for-solo-travellers', 'Yes, same sex', 'Extra, on most tours, though not always every night'),
 ('Flash Pack', 'https://www.flashpack.com/us/solo-travel/', 'Yes, they match you', 'Not stated on that page. Separate trips for 30 to 49 and 50 to 65'),
 ('G Adventures', 'https://www.gadventures.com/faqs/', 'Yes, same sex', 'Extra, called “My Own Room”. A few tours have a fee you can’t avoid'),
 ('Intrepid', 'https://www.intrepidtravel.com/us/solo-travel', 'Yes, by the gender on your passport. Some nights are shared by everyone', 'Extra, on most trips'),
 ('Just You', 'https://www.justyou.com/', 'No need', '<strong>No single supplement,</strong> it says'),
 ('Overseas Adventure Travel', 'https://www.oattravel.com/ways-to-save/leader-in-solo-travel', 'Yes, same gender. <strong>No match? You get your own room free</strong>', '<strong>Free for 92% of its solo places</strong>, it says. For travelers over 50'),
 ('Road Scholar', 'https://www.roadscholar.org/special-offers/singles-at-no-extra-cost/', 'Not stated on that page', '<strong>Free on certain dates</strong>, which it lists'),
 ('Solos', 'https://www.solosholidays.com/us/', 'No need', '<strong>Always included.</strong> Mostly people in their 50s and 60s'),
 ('Tauck', 'https://www.tauck.com/guest-travel/solo', 'Not stated on that page', '<strong>Free in Category 1 cabins on European river cruises.</strong> Savings on some other trips'),
 ('Topdeck', 'https://www.topdeck.travel/solo-travel', 'Yes, rooms for several people', 'Slightly more, it says. For travelers of 18 to 35'),
 ('Trafalgar', 'https://www.trafalgar.com/en-us/ways-to-go/solo-travel', 'If you ask, same gender. Not on trips in Asia, Africa or the Eastern Mediterranean', 'Extra, with discounts on some dates'),
 ('WeRoad', 'https://www.weroad.com/', 'Yes, same gender unless you’re fine with mixed. Usually 2 to 4 in a room', 'Extra, on some trips. For travelers of 18 to 53'),
 ('AdventureWomen', 'https://adventurewomen.com/frequently-asked-questions/', 'Yes. Roommates usually change when the hotel does', 'Extra, and only a few. Free on some trips. Women only'),
 ('Adventures Abroad', 'https://www.adventures-abroad.com/for-singles', 'Yes, same gender. <strong>No match? You get your own room free</strong>', 'Extra'),
 ('Backroads', 'https://www.backroads.com/faq/solo-travel-if-i-dont-want-or-need-private-room-will-you-find-me-roommate', 'They try, same gender. No match? You pay the extra', 'Extra, less on some dates'),
 ('Butterfield &amp; Robinson', 'https://www.butterfield.com/frequently-asked-questions', 'Not stated on that page', 'Extra. It depends on the hotel and season'),
 ('Classic Journeys', 'https://www.classicjourneys.com/terms-conditions/', 'Yes, same gender, on group trips. No match? You pay the extra', 'Extra, and only a few'),
 ('Collette', 'https://www.gocollette.com/en-us/travel-styles/solo-travel-tours', 'Not stated on that page', 'Available on its tours, at a single rate'),
 ('Friendship Travel (UK)', 'https://www.friendshiptravel.com/faqs/', 'No need. Some ski rooms can be shared', '<strong>Always included.</strong> From age 25, mostly 40 to 75'),
 ('Imprint Tours', 'https://www.imprinttours.com/faq/', 'They try, same gender. No match? You pay the extra', 'Extra'),
 ('Insight Vacations', 'https://www.insightvacations.com/en-us/frequently-asked-questions/before-your-tour', 'Yes, same sex', 'Extra, but less or free on some tours'),
 ('MT Sobek', 'https://www.mtsobek.com/solo-travelers/', 'They try, same gender. You pay half or all of the extra first, and get it back if they find someone', 'Extra'),
 ('National Geographic-Lindblad', 'https://www.expeditions.com/reservation-terms-conditions', 'On some ships. <strong>No match? You still pay the shared price</strong>', 'Extra'),
 ('Odysseys Unlimited', 'https://www.odysseys-unlimited.com/frequently-asked-questions/', 'No', 'Extra, and only a few'),
 ('One Traveller (UK)', 'https://www.onetraveller.co.uk/faqs', 'No need', '<strong>Always included.</strong> Aimed at over-50s'),
 ('Rick Steves’ Europe', 'https://www.ricksteves.com/travel-help/tours-faq', 'Not stated on that page', 'Extra, and only a few'),
 ('Saga (UK)', 'https://holiday.saga.co.uk/holidays/holiday-types/other/singles', 'No need', '<strong>Free at many hotels in Europe.</strong> Extra on some trips. For travelers over 50'),
 ('TruTravels', 'https://www.trutravels.com/support/get-help', 'Yes, same gender', 'Extra, on some trips. For travelers of 18 to 45'),
 ('Wild Frontiers', 'https://www.wildfrontierstravel.com/en_US/group-tours/solo-travel', 'Yes, same sex. No match? <strong>Sometimes you get the room free</strong>', 'Extra, on most tours'),
 ('Wild Women Expeditions', 'https://wildwomenexpeditions.com/faq/', 'Yes, in a room or a tent', 'Extra, on most trips. Women only'),
]
ROOMS.sort(key=lambda x: x[0].lower())
ROOM_TABLE = '<table><thead><tr><th scope="col">Company</th><th scope="col">Will they put you with someone?</th><th scope="col">Your own room</th></tr></thead><tbody>' + ''.join(f'<tr><th scope="row"><a href="{u}" rel="noopener">{n}</a></th><td>{a}</td><td>{b}</td></tr>' for n, u, a, b in ROOMS) + '</tbody></table>'

FUN = [
('trip-countdown', 'Vacation Countdown: Days Until Your Trip, to Share or Print', 'Trip countdown',
 'Count the days, then send the countdown to everyone who’s coming.',
 'A free vacation countdown. See how many days are left until your trip, send the live countdown to your group, or print a chart for kids to cross off.',
 'sunset', '''
<p class="lead">Type in the place and the day. Send the link, and everyone who opens it sees the same trip counting down.</p>''' + COUNTDOWN + '''
<h2>Keep it where you’ll see it</h2>
<ul><li><strong>iPhone:</strong> copy your link, open it in Safari, tap Share, then Add to Home Screen.</li><li><strong>Android:</strong> open your link in Chrome, tap the menu, then Add to Home screen.</li><li><strong>Group chat:</strong> pin the message with the link in it.</li></ul>
<p>The place and date are inside the link itself. We don’t store them.</p>
<h2>A countdown chart for kids</h2>
<p>Going to Disney, the beach or Grandma’s? Type it in and press “Print a chart for kids”. You get a sheet with a box for each of the last 30 days, and GO! in the last one.</p>
<ul><li>Stick it on the fridge, low enough for the smallest person to reach.</li><li>One sticker or one big X a day. If you’ve got two children, agree now who gets the odd days.</li><li>Give a few boxes a job: choose a toy for the plane, try on the swimsuits, pack your own bag.</li><li>Is the trip a surprise? Type “Something good” instead of the place.</li></ul>
<h2>What to send the group, and when</h2>
<ul><li><strong>100 days:</strong> “100 days. Whoever hasn’t booked a flight is buying the first round.”</li><li><strong>50 days:</strong> “Halfway. Everybody check your passport and send a thumbs up.”</li><li><strong>30 days:</strong> “A month. One thing each that you really want to do. One.”</li><li><strong>14 days:</strong> “Two weeks. Who’s bringing the speaker, and who’s bringing the first aid kit?”</li><li><strong>7 days:</strong> “A week. I’m sending the address and the plan tonight. Save them offline.”</li><li><strong>1 day:</strong> “Tomorrow. Charge everything. See you at the gate.”</li></ul>
<p>Each one gets a small job done while people are excited, which is the only time they’ll do it.</p>
<h2>Why passports come first</h2>
<p>A lot of countries want your passport to be valid for months after you arrive, and some ask for six. The US State Department keeps <a href="https://travel.state.gov/en/passports/apply/help/processing-time.html" rel="noopener">current passport waiting times</a>. If anyone in the group needs a new one, find out six months before, not six weeks. It’s the one job that can stop somebody at the airport.</p>
<h2>What to do while you wait</h2>
<ul><li>More than three months: use the <a href="../trip-planning-checklist/">trip planning checklist</a> to put a date on every job. No dates yet? See <a href="../vacation-day-planner/">how to turn your days off into longer trips</a>.</li><li>About a month: agree on the days with the <a href="../group-trip-itinerary-template/">itinerary template</a>.</li><li>Two weeks: divide up the <a href="../group-trip-packing-list/">packing list</a>.</li><li>In the car: have some <a href="../road-trip-questions/">road trip questions</a> ready.</li><li>On the first day: pick a <a href="../travel-captions/">caption for the group photo</a>.</li></ul>''',
 [('How do I share a trip countdown with friends?', 'Enter the place and date, then press Send to the group or Copy the link. Anyone who opens the link sees the same countdown, with no app or account.'),
  ('Is there a printable vacation countdown?', 'Yes, and it’s free. Enter the day you leave and press Print a chart for kids. It has a box for each of the last 30 days, with the date in it, ready to cross off or cover with stickers.'),
  ('Can I add the countdown to my calendar?', 'Yes. Press Add them to my calendar and open the file. It adds the day you leave and the jobs before it, such as checking passports and packing.'),
  ('Does the countdown include today?', 'It counts the days from today until the day you leave, so tomorrow shows as 1 day.')],
 ('Counting down alone? Someone else is going that week too.', 'See who’s going free')),

('road-trip-questions', f'{ROAD_N} Road Trip Questions for Friends, Couples and Families', 'Road trip questions',
 'Funny, easy and deeper questions for the car. One at a time or the whole list.',
 f'{ROAD_N} road trip questions for friends, couples, families and people who’ve just met: easy, funny, deeper. Deal them one at a time or read the whole list.',
 'canal', '''
<p class="lead">For the hour after the playlist runs out. The passenger reads them, the driver goes last, and anyone can pass.</p>''' + deck(ROAD, 'Road trip question cards', 'Send this one') + '''
<h2>The whole list</h2>''' + ROAD_LISTS + '''
<h2>How to not make it weird</h2>
<ul><li>Start with easy ones. Save the deeper ones for after dark, when nobody can see each other’s faces.</li><li>Whoever asks also answers.</li><li>“Pass” is a complete answer.</li><li>If a question starts a good story, forget the list.</li></ul>
<h2>Before the next stop</h2>
<p>Settle the fuel with the <a href="../road-trip-gas-split-calculator/">gas split calculator</a>, argue about <a href="../would-you-rather-travel-questions/">would you rather: travel edition</a>, or play one of these <a href="../road-trip-games/">30 road trip games</a>.</p>''',
 [('What are good road trip questions for people who don’t know each other well?', 'Ask about trips and small habits before anything personal: how they ended up on this trip, what they always do in a new city, or their worst travel story.'),
  ('How do you keep a long drive fun?', 'Switch the front seat, the music and the game every couple of hours, stop before people need to, and let someone sleep without teasing them.')],
 ('Good questions need good company. Fill the back seat.', 'Post your road trip free')),

('would-you-rather-travel-questions', f'{RATHER_N} Would You Rather Travel Questions, With a Set for Kids', 'Would you rather: travel edition',
 'Quick questions that tell you who you’re really going on holiday with.',
 f'{RATHER_N} would you rather travel questions about places, journeys, food, money and the people you go with, plus 18 for kids. Deal one at a time or read them all.',
 'santorini', '''
<p class="lead">It’s a silly game that tells you a lot. Someone who’d rather lose their phone than their suitcase is a different travel companion from someone who wouldn’t.</p>''' + deck(RATHER, 'Would you rather travel cards', 'Send this one') + '''
<h2>All the questions</h2>''' + RATHER_LISTS + '''
<h2>How to play</h2>
<ol><li>Read one out. Everyone points left or right on three.</li><li>Whoever’s in the smaller group has to explain.</li><li>No “it depends”.</li></ol>
<h2>Now the useful version</h2>
<p>If you’re planning a trip with these people, the <a href="../travel-compatibility-quiz/">travel compatibility quiz</a> asks the eight that matter and tells you what to talk about before you book.</p>''',
 [('What is a good would you rather question about travel?', 'One where both sides cost you something: travel with someone who’s always late, or with someone who plans every minute?'),
  ('What are good would you rather questions for kids on a trip?', 'Silly ones they can picture: would you rather visit the dinosaurs or visit the moon? Choose “With kids” to get only those, with nothing in them you’d have to explain.'),
  ('Can you play this with people you just met?', 'Yes. The questions are light, so it works well on a first evening or a long drive.')],
 ('Rather go with five interesting strangers? You can.', 'Meet travelers free')),

('group-trip-ideas', f'{len(IDEAS)} Group Trip Ideas, and {HOUSE_COUNT} Places for the Whole Group', 'Group trip ideas',
 'Sort them by budget, length and mood, then send your picks as a vote.',
 f'Group trip ideas for friends and adults, sorted by budget, length and mood. Plus {HOUSE_COUNT} lodges, huts and houseboats that take a whole group, with the price each.',
 'lake', '''
<p class="lead">The best group trip isn’t the most exciting place. It’s the one where nobody has to agree all day long. These are chosen for that. Tick the ones you like and send them to your group as a vote.</p>''' + IDEA_TOOL + '''
''' + HOUSE_TABLE + '''<h2>US long weekends in 2027</h2>
<p>The easiest group trips to agree on are the ones where everyone’s already off. These are the <a href="https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/" rel="noopener">federal holidays</a> that make a long weekend. Not every employer gives all of them, so ask before you book.</p>
<ul><li><strong>January 16 to 18</strong> (Martin Luther King Jr. Day): a cabin and a fire. Ski resorts are packed, so for snow <a href="../ski-trip-with-friends/#weeks">pick a quieter week</a>.</li><li><strong>February 13 to 15</strong> (Presidents’ Day): somewhere warm, or a city.</li><li><strong>May 29 to 31</strong> (Memorial Day): the first lake or beach house of the year. Book by March.</li><li><strong>June 18 to 20</strong> (Juneteenth, on the Friday): long evenings, before the July prices.</li><li><strong>July 3 to 5</strong> (Independence Day, off on the Monday): busy and dear everywhere. Stay at somebody’s home town.</li><li><strong>September 4 to 6</strong> (Labor Day): national parks and campsites, if you book early.</li><li><strong>October 9 to 11</strong> (Columbus Day or Indigenous Peoples’ Day): fall leaves, cool hikes, and the one people forget.</li><li><strong>November 25 to 28</strong> (Thanksgiving): four days if your job gives you the Friday too, for friends who’d rather cook together.</li><li><strong>December 24 to 26</strong> (Christmas, off on the Friday): family for most people, so ask early.</li><li><strong>December 31 to January 2</strong> (New Year’s Day, off on the Friday): one big house and a late breakfast.</li></ul>
<p>Veterans Day is a Thursday in 2027, so if you get it off, one day of leave makes four days: November 11 to 14. Put two or three of these in the <a href="../find-a-date-that-works-for-everyone/">date finder</a> and send it round tonight.</p>
<h2>How to choose without forty messages</h2>
<ol><li>Ask for budgets and dates first, with these <a href="../group-trip-survey-questions/">survey questions</a>.</li><li>Pick three ideas that fit the lowest budget.</li><li>Everyone gets one vote and one veto. No reasons needed for the veto. There are more by occasion: <a href="../girls-trip-ideas/">girls trips</a>, <a href="../guys-trip-ideas/">guys trips</a> and <a href="../birthday-trip-ideas/">birthdays</a>.</li><li>Book the place to stay the same day. A trip with a deposit happens.</li></ol>
<h2>What works for bigger groups</h2>
<p>From about eight people, stay in one place and let people come and go. That goes double for <a href="../vacation-with-another-family/">a vacation with another family</a>. Moving a big group from town to town is a job, and it’ll be yours. Choose somewhere with things to do in different directions, and cook more than you book.</p>
<h2>What works when budgets differ</h2>
<p>Keep the shared part cheap, such as a house and groceries, and make the expensive bits optional. The <a href="../group-trip-budget-template/">budget calculator</a> shows what each person really pays.</p>''',
 [('When are the long weekends in 2027?', 'In the US: January 16 to 18, February 13 to 15, May 29 to 31, June 18 to 20, July 3 to 5, September 4 to 6 and October 9 to 11, plus Thanksgiving from November 25, Christmas from December 24 and New Year from December 31. Check which ones your employer gives you.'),
  ('What is a good trip for a group of friends?', 'A shared house with one easy activity a day suits most groups, because people can join in or not. Add a cook’s night and a free afternoon.'),
  ('What are cheap group trip ideas?', 'A cabin or camping weekend, visiting a friend in another city, or one big house in a less famous area. Splitting a house and groceries keeps costs down.')],
 ('Picked one? Post it and fill the last spots.', 'Post your trip free')),

('single-supplement', 'Single Supplement: 34 Tour Companies Compared', 'The single supplement',
 'What 34 tour companies do about it, and six ways to avoid it.',
 'Who finds you a roommate, and who gives you your own room for free? 34 tour companies’ single supplement rules, plus a calculator and six ways to avoid the fee.',
 'santorini', '''
<p class="lead">A single supplement is the extra you pay on a tour, cruise or package for having a room to yourself. Prices are usually “per person, two sharing”, so when you’re one, they charge you for some or all of the empty bed. See what yours comes to per night. The amounts are only examples.</p>''' + SUPPLEMENT + '''
<h2>How much is it?</h2>
<p>It varies a lot. It can be nothing, a fixed fee or, on some cruises, close to a second full fare. Always work it out as a share of the price. A supplement of 400 on a 1,000 trip means you’re paying 40% more than the person next to you at dinner.</p>
<h2>What 34 tour companies do</h2>
<p>The short version:</p>
<ul><li><strong>Your own room, never an extra charge:</strong> Friendship Travel, Just You, One Traveller and Solos. Some of these are British, so check where the trip starts.</li><li><strong>Happy to share, and you don’t pay if nobody’s there to share with:</strong> Adventures Abroad, Exodus, Overseas Adventure Travel and, on some ships, National Geographic-Lindblad.</li><li><strong>Happy to share, but you pay if they can’t find anyone:</strong> Backroads, Classic Journeys and Imprint Tours. MT Sobek takes the money first and gives it back if it finds you someone.</li></ul>
<p>Every name below links to the page where the company says so.</p>''' + ROOM_TABLE + '''
<p>We read these pages on December 31, 2026, and January 1, 2027, and nobody paid to be here. Rules differ between trips, so check yours before you book. Writing about this? Use the table and link to this page.</p>
<h2>Ask this before you pay</h2>
<blockquote>Hi, I’m booking on my own and happy to share. Will I pay anything extra? If nobody is there to share with, do I keep the room for free? And how many people sleep in it?</blockquote>
<p>Get the answer by email, so you have it if somebody says something different at the hotel.</p>
<h2>Six ways to avoid it</h2>
<ol><li><strong>Ask to be matched.</strong> Many <a href="../group-trips-for-solo-travelers/">tour companies</a> pair solo travelers of the same gender, and you pay nothing extra. Ask what happens if they can’t find anyone. Exodus, Overseas Adventure Travel and Adventures Abroad say you then get your own room without the fee.</li><li><strong>Look for “no single supplement” dates.</strong> They’re more common outside busy months. A few companies never charge one: <a href="https://www.solosholidays.com/us/" rel="noopener">Solos</a>, where most travelers are <a href="../solo-travel-over-50/">in their 50s and 60s</a>, says your own room never costs extra, and <a href="https://www.roadscholar.org/collections/solo-travel" rel="noopener">Road Scholar</a> has a list of “singles at no extra cost” trips.</li><li><strong>Ask late.</strong> If a departure isn’t full, the company may drop the fee. They can only say no.</li><li><strong>Choose single rooms and solo cabins.</strong> Some ships and smaller hotels have rooms built and priced for one. They go early. For ships, see <a href="../cruise-buddy/">how to find a cruise buddy</a>.</li><li><strong>Go independently.</strong> Hostels with private rooms and guesthouses often price by room or bed, not by couple.</li><li><strong>Bring your own roommate.</strong> Find a travel buddy, share the twin room, and nobody pays the extra.</li></ol>
<h2>When it’s worth paying</h2>
<p>If you sleep badly, snore, or need an hour alone to be nice to people, pay it and don’t feel guilty. Look at the cost per night above. If it’s less than you’d pay for a decent private room anyway, it isn’t a bad deal.</p>
<h2>Sharing with someone you haven’t met</h2>
<p>Talk before you agree. Ask about snoring, alarms, smoking and bedtime. If you found each other yourselves, meet first and read the <a href="../travel-buddy-safety/">safety checklist</a>. Then agree who gets which bed, and how you’ll split anything extra, before you check in.</p>''',
 [('What does single supplement mean?', 'It’s the extra charge a solo traveler pays for having a room or cabin alone, because the advertised price is per person with two people sharing.'),
  ('Which tour companies have no single supplement?', 'Solos, Just You, One Traveller and Friendship Travel say they don’t charge one. Overseas Adventure Travel says 92% of its solo places are free, and Road Scholar lists dates when your own room costs no extra. Many others charge nothing if you share.'),
  ('Can a single supplement be waived?', 'Often. Look for dates advertised without one, ask to be matched with a roommate, or ask the company directly when a departure isn’t full.')],
 ('Share the twin room and skip the extra. Find someone with the same dates.', 'Find a travel buddy free')),

('solo-travel-over-50', f'Solo Travel Over 50: Find a Companion, and {PERK_COUNT} Discounts', 'Solo travel over 50',
 f'Groups that fit your pace, and {PERK_COUNT} discounts that start at 55 to 80.',
 f'Solo travel over 50, 60 and beyond: where to find a travel companion, groups that fit your pace, and {PERK_COUNT} senior travel discounts on trains, parks and hotels.',
 'waterfall', '''
<p class="lead">Maybe your partner doesn’t like flying, or isn’t here any more. Maybe your friends keep saying “next year”. You have the time, and quite possibly the best years for it. You don’t have to do it alone, and you don’t have to do it on a coach.</p>
<h2>Three ways to go</h2>
<ul><li><strong><a href="../group-trips-for-solo-travelers/">A small-group tour</a>.</strong> Everything’s arranged and there’s company at dinner. See <a href="../group-trips-in-your-30s-and-40s/">which companies take your age</a>. Ask how many people, what ages have booked and how far you’ll walk each day. <a href="https://www.roadscholar.org/collections/solo-travel" rel="noopener">Road Scholar</a> has hundreds of trips it says solo travelers love, and some have no extra charge for singles. <a href="https://www.solosholidays.com/us/" rel="noopener">Solos</a> is only for people traveling alone, with a private room included. Any age can join, and they say most guests are in their 50s and 60s.</li><li><strong>One base, day trips.</strong> A week or two in one pleasant town with good trains. You unpack once, and the café knows you by Wednesday.</li><li><strong>With one other person.</strong> Same pace, same budget, separate rooms. The company without the coach.</li></ul>
<h2>Ask about pace, not age</h2>
<p>There are 70-year-olds who’ll walk you off a mountain and 45-year-olds with bad knees. “Gentle” means nothing in a brochure. Ask for numbers, and send the same questions to two or three companies:</p>''' + tour(1, 2, 3, 6, 7, 11) + '''
<h2>What to sort out early</h2>
<ul><li><strong>Insurance.</strong> Prices rise with age and health conditions, and some policies have an upper age. Get quotes before you pay a deposit, and declare everything.</li><li><strong>Medicine.</strong> Carry it in its packaging, in your hand luggage, with a copy of the prescription. Check it’s allowed where you’re going.</li><li><strong>The single supplement.</strong> It can add a lot. Here’s <a href="../single-supplement/">how to avoid it</a>.</li><li><strong>Your phone.</strong> Learn maps, translation and video calls at home, where it doesn’t matter if it goes wrong.</li></ul>
<h2>If you’re going without the person you always went with</h2>
<p>Many people start again after a loss or a divorce. Two things tend to help. Go somewhere the two of you never went, so you aren’t comparing every café. And plan the evenings before the days, because that’s when the empty chair is loudest. A cooking class, a concert or a group dinner on the first two nights is enough. If you need to go home early, go. It still counts.</p>
''' + PERK_TABLE + '''<h2>Small comforts worth paying for</h2>
<ul><li><strong>A direct flight or train.</strong> It’s the best money you’ll spend.</li><li><strong>Help at the airport.</strong> Airlines arrange it free for people who find long walks or standing hard. Ask when you book, and again two days before.</li><li><strong>A bag sent ahead,</strong> on walking and train holidays.</li><li><strong>A hotel with a front desk at night.</strong> Somebody always knows you’re there.</li><li><strong>One night near the airport</strong> before an early start.</li></ul>
<h2>A good first trip</h2>
<p>Four nights, one city, a direct journey, a hotel near the center with a lift. Book a small guided walk for the first morning. If you enjoy it, the next one can be bigger. If you don’t, you’ve lost a long weekend.</p>
<h2 id="company">Where to find a travel companion over 50</h2>
<p>Walking groups, choirs, language classes and volunteering are full of people who’d travel if somebody asked. So ask. These clubs are made for it:</p>
<ul class="dates"><li><strong><a href="https://www.stitch.net/" rel="noopener">Stitch</a>:</strong> an online community for anyone over 50, for friends, dating and travel companions. Limited membership is free.</li><li><strong><a href="https://friendshipforce.org/journeys/" rel="noopener">Friendship Force</a>:</strong> trips where you stay in members’ homes, run by local clubs. It says it has more than 250.</li><li><strong><a href="https://wanderingindividualsnetwork.com/faq" rel="noopener">Wandering Individuals Network</a>:</strong> solo RV travelers who go in groups all year round. $125 a year.</li><li><strong><a href="https://sistersonthefly.com/" rel="noopener">Sisters on the Fly</a>:</strong> women’s camping, fishing and road trips, with local events all over the US.</li><li><strong><a href="https://www.affordabletravelclub.net/" rel="noopener">Affordable Travel Club</a>:</strong> for people over 40. You stay with members for $15 a night on your own, and host in return. $65 a year in the US, Canada and Mexico.</li><li><strong><a href="https://www.evergreenclub.com/" rel="noopener">Evergreen Club</a>:</strong> stay with members across the US and Canada, breakfast included, for $15 a day on your own. $120 a year, and you host sometimes too.</li><li><strong>In the UK:</strong> <a href="https://www.oddfellows.co.uk/" rel="noopener">the Oddfellows</a> have local branches and group holidays.</li></ul>
<p>Prices are from their own sites on January 1, 2027. We don’t earn anything from these links. There are also <a href="../no-one-to-travel-with/#clubs">25 local clubs that take trips together</a>, and <a href="../cruise-buddy/">cruise companies that find you a cabinmate</a>.</p>
<p>Online, take your time. Anyone who hurries you, wants money or won’t have a video call isn’t your travel companion. The <a href="../travel-buddy-safety/">safety checklist</a> covers the rest.</p>''',
 [('Is it safe to travel alone over 60?', 'Many people do it happily. Choose a well-connected place, stay central, keep someone at home informed, and sort out insurance and medicine before you book.'),
  ('How do I find a travel companion over 50 or 60?', 'Start with clubs you already enjoy, then ones made for travel, such as Friendship Force, or Stitch, which is for anyone over 50. Small-group tours and travel buddy apps come next. On an app, say your pace and budget. Meet or have a video call before planning anything big.')],
 ('Say your pace and your budget, and find someone who travels the same way.', 'Find a travel companion')),

('find-a-hiking-buddy', f'How to Find a Hiking Buddy, and {CLUB_COUNT} Clubs to Walk With', 'How to find a hiking buddy',
 f'{CLUB_COUNT} clubs you can try first, what to ask, and a safe first hike.',
 f'How to find a hiking buddy: {CLUB_COUNT} hiking clubs you can try before you join, by area, five questions that show if your pace matches, and a safe first hike.',
 'mountains', '''
<p class="lead">Your friends say they love hiking. They mean the lunch. Here’s how to find someone who means the hill.</p>
<h2>Where to look</h2>
<ul><li><strong>Hiking clubs.</strong> Go on two or three group walks (<a href="#clubs">here’s a list</a>), and notice who you end up walking next to. That’s your person.</li><li><strong>Local meetup groups.</strong> Good for trying out company with no commitment. <a href="https://www.meetup.com/topics/hiking/" rel="noopener">Meetup’s hiking page</a> shows the biggest ones, and some have tens of thousands of members.</li><li><strong>Partner boards, for long trails.</strong> <a href="https://www.whiteblaze.net/forum/forumdisplay.php?f=73" rel="noopener">WhiteBlaze</a> has a “Meet Up” board for the Appalachian Trail, and <a href="https://backpackinglight.com/forums/forum/campfire/hiking-partners-group-trip-announcements/" rel="noopener">Backpacking Light</a> has one for hiking partners and group trips, for its paying members. Look at the date on a post before you answer it.</li><li><strong>Volunteer trail days.</strong> People who’ll dig a drainage ditch on a Saturday tend to be reliable.</li><li><strong>Climbing gyms and outdoor shops.</strong> Look at the noticeboard, and ask the staff.</li><li><strong>Travel buddy apps,</strong> when the trail is far from home. Post the route and dates, not “anyone like hiking?” Far away is where a partner helps most: see <a href="../travel-buddy-for-iceland/">Iceland</a> and <a href="../travel-buddy-for-new-zealand/">New Zealand</a>.</li></ul>
''' + CLUB_TABLE + '''<h2>Five questions that tell you everything</h2>
<ol><li>What was your last long day out: distance, climb and time?</li><li>Do you like to stop a lot or keep moving?</li><li>What makes you turn back?</li><li>What’s in your bag for a bad day?</li><li>Summit or lunch spot?</li></ol>
<p>The third matters most. You want someone who’s turned back before and isn’t embarrassed about it.</p>
<h2>2027 permit lotteries to enter together</h2>
<p>The most famous trails in the US hand out permits by lottery, and one application covers a small group. So find your people before the lottery, not after it.</p>
<ul><li><strong>Angels Landing, Zion.</strong> For hikes from March 1 to May 31, <a href="https://www.nps.gov/zion/planyourvisit/angels-landing-hiking-permits.htm" rel="noopener">apply from January 1 to 20</a>. It’s $6 to apply for up to six people, which you don’t get back, and $3 each if you win. There’s another draw every day for the next day.</li><li><strong>Mount Whitney, California.</strong> <a href="https://www.fs.usda.gov/r05/inyo/wilderness/mount-whitney" rel="noopener">Apply from February 1 to March 1</a>.</li><li><strong>Half Dome, Yosemite.</strong> <a href="https://www.nps.gov/yose/planyourvisit/hdpermits.htm" rel="noopener">Apply from March 1 to 31</a>, for up to six people. Your name can only be on one application, as the permit holder or as the alternate.</li><li><strong>Camping in the Grand Canyon.</strong> <a href="https://www.nps.gov/grca/planyourvisit/backcountry-permit.htm" rel="noopener">There’s a draw each month</a> for an early turn to book. For a trip that starts in June, apply from January 16 to February 1.</li></ul>
<p>Two things to agree on first: which dates everyone can really do, and what happens if one of you wins and the other doesn’t. Permits usually can’t be passed to somebody else, and the person named on it, or their named second, has to be there.</p>
<h2>Do a boring hike first</h2>
<p>Pick a busy, signed trail in daylight that you could do alone. Drive there separately. You’ll know within two hours whether your pace matches and whether the quiet is comfortable.</p>
<h2>Before a longer trail</h2>
<ul><li>Walk at the speed of the slowest person, and put them in front.</li><li>Each carry your own map, water, light, food and warm layer. Don’t split essentials between bags.</li><li>Swap emergency contacts and anything medical that matters.</li><li>Leave your route and return time with someone at home.</li><li>Agree now on a turn-around time, and stick to it whatever the view’s doing.</li></ul>
<p>Sharing a tent or a car with someone new? Read the <a href="../travel-buddy-safety/">safety checklist</a> first.</p>''',
 [('How do I find someone to go hiking with?', 'Join a local hiking club or meetup and go on a few group walks. You’ll soon see whose pace matches yours. For a trail far from home, post your exact route and dates where other hikers look.'),
  ('Is it safe to hike with someone you just met?', 'Start with a busy, signed trail in daylight, travel there separately, carry your own essentials, and tell someone at home who you’re with and when you’ll be back.')],
 ('Got a trail and dates? Find someone who means the hill.', 'Find a hiking buddy free')),

('ski-trip-with-friends', 'Group Ski Trip Cost Calculator, and the Quiet Weeks of 2027', 'How to plan a ski trip with friends',
 'What each person really pays, and which weeks of 2027 are quiet.',
 'What does a group ski trip cost per person? Work it out for beginners, renters and non-skiers. Plus the quiet weeks of 2027, and how to find a ski buddy.',
 'mountains', '''
<p class="lead">A ski trip has more ways to go wrong than most: it’s expensive, everyone’s a different level, and there’s one bathroom. It’s also the best week of the winter if you sort out four things first. Start with the price. These amounts are only examples, so put in your own.</p>''' + SKI + '''
<p><strong>Everyone paying something different?</strong> <a href="../files/ski-trip-budget.xlsx" download>Get the ski trip budget for Excel and Google Sheets</a>. Say who has a pass, who rents, who needs lessons and who isn’t skiing, and each person gets their own total.</p>
<h2>1. Get the real price out early</h2>
<p>People hear “the chalet’s 300 each” and find out about the other half later. Put it all in one message:</p>
<ul><li>Travel, and the transfer up the mountain.</li><li>Room.</li><li>Lift pass. Fewer days is fine. Not everyone wants six.</li><li>Ski or board, boots and helmet rental.</li><li>Lessons for beginners.</li><li>Food. Lunch on the mountain adds up fast.</li></ul>
<p>Send round the total, not the nice part. Lift tickets usually cost less online and ahead of time than at the window.</p>
<h2>Ask who’s got a season pass</h2>
<p>One pass holder can make the week cheaper for everyone, because some passes come with discounts to give to friends. For the 2026–27 season:</p>
<ul><li><strong>Epic Pass.</strong> Many season passes come with Epic Friend Tickets: <a href="https://www.epicpass.com/benefits/friend-tickets.aspx" rel="noopener">half off the window price</a> for friends aged 13 and up, at Vail’s North American resorts. People who bought by April 12 got ten, by May 25 six, and after that five. Children’s tickets are 25% off. They work every day of the season, but the pass holder has to come along. If their own pass is blocked that day, they need one of the tickets too. Epic Day Passes don’t include them.</li><li><strong>Ikon Pass.</strong> Full pass holders get 15 and Ikon Base holders get 10 <a href="https://www.ikonpass.com/en/friends-and-family-discount/" rel="noopener">Friends and Family discounts</a>, at 25% off the window price. New this season, one can go on a beginner bundle instead: half off a lift ticket, rental gear and a lesson, at some resorts. Claim either one online at least 24 hours ahead. Your friend doesn’t have to be there. If their pass is Ikon Base, you’re blocked on the same days as them. About 20 places are left out, including Zermatt and Chamonix, so check the list.</li></ul>
<p>Check both against the price online before you use one, since a ticket bought early can cost less than the window price anyway. And if somebody gives you half off, the first round’s on you.</p>
''' + SKI_FRIENDS + '''<h2>Pick a quiet week</h2>
<p>Pick a week to see which schools and countries are off. Dates run from the first weekend to the last.</p>''' + SKI_WEEKS + '''
<ul><li><strong>In the US and Canada,</strong> avoid Martin Luther King Jr. weekend (January 16 to 18, 2027) and Presidents’ Day weekend (February 13 to 15), which is Family Day in much of Canada. The three weeks in between, from January 23, miss both. In March, <a href="../solo-spring-break/">college spring breaks</a> and then Canadian schools fill the slopes.</li><li><strong>In the Alps,</strong> the worst week is February 13 to 20. Paris, Lyon, most of England, Tyrol and Geneva are all off at once. The last two weeks of January are the clearest, and the week of March 13 is a gap before Easter.</li><li><strong>Any week,</strong> Tuesday to Thursday is usually calmer than the weekend.</li></ul>
<p>The dates come from education ministries, provinces and councils, such as <a href="https://www.service-public.gouv.fr/particuliers/vosdroits/F31952" rel="noopener">France</a>, <a href="https://www.bmb.gv.at/Themen/schule/schulpraxis/termine/ferientermine_26_27.html" rel="noopener">Austria</a>, <a href="https://www.km.bayern.de/termine/ferien-und-feiertage" rel="noopener">Bavaria</a> and <a href="https://www.ontario.ca/page/school-year-calendars" rel="noopener">Ontario</a>. They’re not every country, and they’re not a count of skiers. US schools set their own breaks.</p>
<h2>Check your pass works that day</h2>
<p>The cheaper passes have days when they don’t work. In 2027:</p>
<ul><li><strong><a href="https://www.epicpass.com/info/peak-restricted-dates.aspx" rel="noopener">Epic Local</a>:</strong> not on January 16, or February 13 and 14, at Vail, Beaver Creek, Whistler Blackcomb, Park City, Heavenly, Northstar, Kirkwood and Stowe. At Verbier, not from February 6 to 20.</li><li><strong><a href="https://www.ikonpass.com/en/shop-passes/ikon-base-pass" rel="noopener">Ikon Base</a>:</strong> not on January 16 and 17, or February 13 and 14.</li><li><strong><a href="https://www.indyskipass.com/blackout-dates-reservations" rel="noopener">Indy Base</a>:</strong> each resort picks its own days. Most of the blocked ones are January 16 to 18 and February 13 to 15, so look yours up.</li><li><strong><a href="https://mountaincollective.com/" rel="noopener">Mountain Collective</a>:</strong> no blocked days.</li></ul>
<h2>Are you enough for a group price?</h2>
<p>Probably not, sorry. <a href="https://www.winterparkresort.com/plan-your-trip/groups" rel="noopener">Winter Park</a>, <a href="https://www.aspensnowmass.com/visit/groups" rel="noopener">Aspen Snowmass</a>, <a href="https://www.palisadestahoe.com/events-and-activities/groups-meetings-weddings/lake-tahoe-group-packages/group-tickets" rel="noopener">Palisades Tahoe</a>, <a href="https://jaypeakresort.com/skiing-riding/winter-groups" rel="noopener">Jay Peak</a> and <a href="https://skiloveland.com/group-sales/" rel="noopener">Loveland</a> all start at 20 people. At <a href="https://www.jacksonhole.com/groups" rel="noopener">Jackson Hole</a> it’s 30. For six or eight friends, a pass holder’s discounts or buying early will save you more.</p>
<h2>2. Choose for the beginners</h2>
<p>Good skiers have fun almost anywhere. Beginners don’t. Look for a resort with a proper nursery area, gentle runs all the way down, and something to do for people who’ve had enough. Then everyone can meet for lunch.</p>
<h2>3. Book lessons, not a patient friend</h2>
<p>Nobody has ever thanked their partner for teaching them to ski. Book beginners into a class for the mornings. They learn faster, and the friendship survives.</p>
<h2>4. Settle the house before you arrive</h2>
<ul><li>Who’s in which room, and who pays less for the bunk. Use the <a href="../room-split-calculator/">room split calculator</a>.</li><li>A cooking list: two people a night, and the rest wash up.</li><li>A shower order. Really.</li></ul>
<h2 id="buddy">No one to ski with? Find a ski buddy</h2>
<ul><li><strong>Join a ski club.</strong> Many of their members come alone. Here are <a href="../no-one-to-travel-with/#clubs">20 US ski clubs by city</a>, and one in the UK.</li><li><strong>Take a group lesson.</strong> It sorts you by level, so you meet people who ski at your speed.</li><li><strong>Ask on a forum.</strong> J2Ski has a <a href="https://www.j2ski.com/ski-chat-forum/forums/show/0/48/ski-buddy-group-trips.page" rel="noopener">free ski buddy board</a>. Give your resort, dates and level.</li><li><strong>Go on a free mountain tour.</strong> At these 12 resorts, a local host takes a group around. You need a lift ticket, and at most of them you should be fine on blue runs.</li></ul>
<table><thead><tr><th scope="col">Resort</th><th scope="col">Free tours</th><th scope="col">Where, and good to know</th></tr></thead><tbody><tr><td><a href="https://www.aspensnowmass.com/four-mountains/aspen-mountain/mountain-tours" rel="noopener">Aspen Mountain, Colorado</a></td><td>11 a.m. and 1 p.m.</td><td>Top of the mountain, Guest Services</td></tr><tr><td><a href="https://www.bigskyresort.com/resort-services/mountain-host-tours" rel="noopener">Big Sky, Montana</a></td><td>10:30 a.m. and 12:30 p.m.</td><td>Look for green jackets. Green and blue runs</td></tr><tr><td><a href="https://www.bigwhite.com/events-activities/tours/free-mountain-tours" rel="noopener">Big White, BC</a></td><td>10:30 a.m. Meet at 10:15</td><td>With a snow host. No booking for groups up to 10</td></tr><tr><td><a href="https://www.deervalley.com/things-to-do/activities/mountain-host-tours" rel="noopener">Deer Valley, Utah</a></td><td>10 a.m. and 1:30 p.m.</td><td>Mountain Host Hut. Expert tours go at 9:30 and 1:30</td></tr><tr><td><a href="https://www.grandtarghee.com/activities/free-targhee-alpine-tours" rel="noopener">Grand Targhee, Wyoming</a></td><td>9:30 a.m., Friday to Sunday</td><td>Trail map in the plaza</td></tr><tr><td><a href="https://www.skilouise.com/activities/winter-fun/free-ski-ride-tours/" rel="noopener">Lake Louise, Alberta</a></td><td>10 a.m. and 1:15 p.m.</td><td>All levels. Look for yellow jackets</td></tr><tr><td><a href="https://powdermountain.com/activities/complimentary-tour" rel="noopener">Powder Mountain, Utah</a></td><td>10 a.m., 11:30 a.m. and 2 p.m.</td><td>Timberline Lodge. Green runs</td></tr><tr><td><a href="https://www.redresort.com/free-mountain-tours/" rel="noopener">RED Mountain, BC</a></td><td>9:30 a.m. and 12:30 p.m.</td><td>Front of the base lodge</td></tr><tr><td><a href="https://www.aspensnowmass.com/four-mountains/snowmass/mountain-tours" rel="noopener">Snowmass, Colorado</a></td><td>11 a.m.</td><td>End of the Snowmass Mall, by the trail map</td></tr><tr><td><a href="https://www.sunpeaksresort.com/events-things-to-do/winter-activities/sun-host-mountain-tours" rel="noopener">Sun Peaks, BC</a></td><td>9:45 a.m. and 1:30 p.m., to March 29</td><td>By the Sunburst Express. Grouped by level</td></tr><tr><td><a href="https://skiwhitefish.com/ambassadors/" rel="noopener">Whitefish, Montana</a></td><td>10:30 a.m. and 1:30 p.m., to March 31</td><td>Look for orange coats at Chair 1. Blue runs</td></tr><tr><td><a href="https://www.winterparkresort.com/things-to-do/activities/free-guided-mountain-tours" rel="noopener">Winter Park, Colorado</a></td><td>10 a.m. Sign up first</td><td>Top of the Gondola. Blue and green runs</td></tr></tbody></table>
<p>Daily unless it says otherwise, from the resorts’ own sites on January 1, 2027. Weather can cancel a tour, so check that morning.</p>
<p>Skiing with someone new? Agree where you’ll meet if you get split up, swap phone numbers, and don’t let anyone talk you onto a run that’s too hard.</p>
<h2>On the mountain</h2>
<ul><li>Set one meeting place and one time each day, and don’t wait at the top in the cold.</li><li>Let people ski in twos and threes at their own level.</li><li>Check your insurance covers winter sports, and off-piste if you’re going there.</li><li>Off marked runs, avalanche risk is real. Go with a guide and the right equipment, or stay on the piste.</li></ul>
<h2>Someone’s dropped out?</h2>
<p>An empty bed in a chalet is expensive for everyone. Here’s <a href="../friend-canceled-trip/">what to do when a friend cancels</a>.</p>''',
 [('How do I find someone to ski with?', 'Join a local ski club, take a group lesson, or go on a free mountain tour with a resort host. At least 12 resorts in the US and Canada run them, among them Big Sky, Winter Park, Whitefish and Lake Louise. You can also post your resort, dates and level on a forum or a travel buddy app.'),
  ('Can I get a cheaper lift ticket if my friend has a pass?', 'Often. For 2026–27, Ikon Pass holders can share 15 discounts (10 with Ikon Base) of 25% off the window price, and many Epic Pass holders have half-price tickets for friends. Compare with the online price first.'),
  ('Do Ikon Pass blackout dates apply to friends and family tickets?', 'If your friend has Ikon Base, yes: you can’t use them on January 16 and 17, or February 13 and 14, 2027. With the full Ikon Pass there are no blocked days at its main resorts.'),
  ('Does the pass holder have to be there for Epic Friend Tickets?', 'Yes. They have to come along on the day. On a day their own pass is blocked, they need a Friend Ticket as well, so it takes two.'),
  ('How many people is best for a ski trip?', 'Six to eight fills a chalet or large apartment well, and leaves enough people at each level that nobody skis alone.'),
  ('How do you plan a ski trip for different levels?', 'Pick the resort for the least experienced person, book beginners into morning lessons, and agree on one place to meet for lunch.')],
 ('One bed left in the chalet? Fill it with someone who skis your speed.', 'Post your ski trip free')),

('travel-buddy-for-europe', 'Find a Travel Buddy for Europe: Where to Look and Easy Routes', 'Find a travel buddy for Europe',
 'Where to look, three easy routes, and how to join up for part of the way.',
 'Where to find a travel buddy for Europe, a post to copy, three routes that are easy to share, rail pass or single tickets, and what’s new at the border in 2027.',
 'canal', '''
<p class="lead">“Europe” is about forty trips pretending to be one. You’ll find a buddy much faster if you say “Prague to Budapest, first two weeks of May” than “backpacking Europe this summer”. If you are backpacking, here’s <a href="../find-a-backpacking-buddy/">how to find company for one leg</a>.</p>
<h2 id="who">Where to find someone going to Europe</h2>
<ul><li><strong>Roamsquad.</strong> <a href="../">Put in your first city and your dates</a>. It’s free, and you only talk once you’ve both said yes. Say where you could join or leave, because many people only want company for part of the way.</li><li><strong>Rick Steves’ <a href="https://community.ricksteves.com/travel-forum/travel-partners" rel="noopener">Travel Partners board</a>.</strong> It’s for finding someone to share all or part of a European trip. Give your dates, countries, budget and how you’ll get around. It’s quiet, so post early, and keep phone numbers and emails in private messages.</li><li><strong>Interrail and Eurail’s <a href="https://community.eurail.com/groups/find-a-travel-buddy-76" rel="noopener">Find a travel buddy group</a>.</strong> This one is only for people with a rail pass. <a href="https://community.eurail.com/news-and-announcements-39/looking-to-meet-fellow-explorers-on-your-next-rail-trip-14559" rel="noopener">You need to be 18 or over</a>, and you ask to join.</li><li><strong>The chat for your hostel.</strong> Book a bed through Hostelworld and its app lets you into <a href="https://www.hostelworld.com/blog/app-features/" rel="noopener">a chat for that hostel and one for the city</a>, from 14 days before you check in. Ask who’s taking the train to your next stop.</li><li><strong>A small group, if you’d like it all planned.</strong> G Adventures has <a href="https://www.gadventures.com/trips/journeys-explore-central-europe/EDENG/" rel="noopener">nine days from Berlin to Budapest</a>, with Prague and Vienna on the way. You share with someone of the same sex, with no single supplement, or pay more for your own room. Not everyone in the group will have come alone.</li></ul>
<p>Only going to one country? We’ve listed different places to look for <a href="../travel-buddy-for-italy/#who">Italy</a>, <a href="../travel-buddy-for-greece/#who">Greece</a>, <a href="../travel-buddy-for-portugal/#who">Portugal</a> and <a href="../travel-buddy-for-iceland/#who">Iceland</a>.</p>
<h2>Three routes that are easy to share</h2>
<ul><li><strong>Central, ten days:</strong> Berlin, Prague, Vienna, Budapest. Short train rides, kinder prices, plenty of people doing the same thing.</li><li><strong>South, two weeks:</strong> Barcelona, the south of France, Cinque Terre, Florence, Rome. Hotter, busier and dearer. Best in May or late September.</li><li><strong>Slow, any length:</strong> one region and one kind of day. The Balkans by bus, the Alps on foot, or <a href="../travel-buddy-for-portugal/">Portugal</a> by the sea.</li></ul>
<p>All of them have big stations in the middle, so someone can join for four days and leave again.</p>
<h2>Rail pass or single tickets?</h2>
<p>Add up single tickets first. If your dates are fixed, fares booked early are often cheaper than a pass. A pass pays off when you want to change your mind a lot. Some fast and night trains need a paid seat reservation even with a pass. If you travel together, agree on one or the other, or you’ll never be on the same train.</p>
''' + SHARE('europe') + '''<h2>The 90-day rule</h2>
<p>Many visitors from outside the EU can spend up to 90 days in any 180 in the Schengen area, which is most of the countries you’ll have on your list. It’s one total across all of them and not 90 days each. Rules depend on your passport, so check the <a href="https://home-affairs.ec.europa.eu/policies/schengen/visa-policy_en" rel="noopener">European Commission’s page</a> and your own government’s advice.</p>
<p>Been to Europe in the last few months? Those days count too. The EU has an <a href="https://travel-europe.europa.eu/ees/check-how-long-you-can-stay" rel="noopener">official calculator</a> that works out how many you have left. Do this separately, because one of you may have fewer days than the other.</p>
<h2>New at the border in 2027</h2>
<p>This is for visitors from outside the EU who are coming for a short stay, such as Americans, Canadians, Australians and the British. We checked it on December 31, 2026.</p>
<ul><li><strong>Fingerprints and a photo: already happening.</strong> The Entry/Exit System keeps a digital record of when you come and go. It’s free, and there’s nothing to do before you travel. The <a href="https://www.gov.uk/guidance/eu-entryexit-system" rel="noopener">British government</a> says lines can be longer, so don’t book a tight train for the hour after you land.</li><li><strong>ETIAS: not yet.</strong> This will be an online permit for people who don’t need a visa. It will cost €20. The EU agency building it is <a href="https://www.eulisa.europa.eu/news-and-events/news/eu-lisa-briefs-eu-home-affairs-ministers-it-systems-and-upcoming-operational" rel="noopener">working toward a 2027 start</a>, and a <a href="https://home-affairs.ec.europa.eu/document/communication-full-application-schengen-acquis-cyprus_en" rel="noopener">European Commission paper from December 1</a> says the plan is April to June. No exact date is set, and the EU says it will announce one several months ahead.</li><li><strong>Nobody can sell you one today.</strong> No applications are open. When they are, use only the <a href="https://travel-europe.europa.eu/en/etias" rel="noopener">official EU site</a>.</li><li><strong>Your passport.</strong> It must be <a href="https://europa.eu/youreurope/citizens/travel/entry-exit/non-eu-nationals/index_en.htm" rel="noopener">less than ten years old on the day you arrive</a>, and good for at least three months after you leave.</li></ul>
<p>Traveling with someone who has an EU passport? They skip the fingerprints and may be through long before you. Agree on a place to meet past the border.</p>
<h2>2027 dates to plan around</h2>
<ul><li><strong>Tulips, March 18 to May 9.</strong> That’s when <a href="https://www.keukenhof.nl/en/visit/plan-your-visit" rel="noopener">Keukenhof</a>, the big garden near Amsterdam, is open. Tickets start at €21 online and €27 at the door, and you book a day and a time slot. Driving? Parking is €10 a car, so fill it.</li><li><strong>Easter, March 26 to 29.</strong> Trains and rooms are full, and many shops close for a day or two. Orthodox Easter, in <a href="../travel-buddy-for-greece/">Greece</a> and much of the Balkans, is on May 2.</li><li><strong>May.</strong> Lots of public holidays, so lots of long weekends. A lovely month, busy from Thursday to Sunday.</li><li><strong>August.</strong> Italy, France and Spain are on holiday too. Coasts are packed, and some city restaurants are shut.</li><li><strong>Munich, for about two weeks from September 18.</strong> Oktoberfest prices, even if you don’t want a beer.</li><li><strong>Late November to December 23.</strong> Christmas markets. A cold, cheap and very sociable time to go with one other person.</li></ul>
<h2>What to agree on</h2>
<ul><li>Nights per city. Three is a good minimum if you want to like each other.</li><li>Dorm, private room or apartment.</li><li>Museums. One a day at most, and you can go to different ones.</li><li>Cooking. Making dinner twice a week pays for a train.</li><li>City hotel taxes, which often aren’t in the price you see. <a href="../group-trip-budget-template/#citytax">See what yours comes to</a>.</li><li>What happens if one of you wants to stay longer. Say now that it’s fine.</li></ul>
<h2>Meet at the first stop</h2>
<p>Book your own first two nights, meet for a walk and dinner, and only then book the next bit together. The <a href="../travel-buddy-safety/">safety checklist</a> and the <a href="../travel-compatibility-quiz/">compatibility quiz</a> both take a few minutes.</p>''',
 [('How do I find someone to travel Europe with?', 'Name a route and two weeks, then post it on Roamsquad, on Rick Steves’ Travel Partners board or, if you have a rail pass, in the Interrail and Eurail travel buddy group. It’s easier to find someone for part of the way than for the whole trip.'),
  ('What is the best route for a first trip around Europe?', 'Berlin, Prague, Vienna and Budapest is an easy one: short train rides, reasonable prices and lots of other travelers.'),
  ('When is tulip season in the Netherlands in 2027?', 'Keukenhof garden is open from March 18 to May 9, 2027, from 8 a.m. to 7 p.m. Tickets start at €21 online, for a set day and time slot.'),
  ('Do I need ETIAS to travel to Europe in 2027?', 'Not yet. As of December 31, 2026, ETIAS hasn’t started and nobody can apply. The European Commission plans to start it between April and June 2027, and says it will announce the date several months ahead. If you’re traveling later in the year, check the official EU site before you go.')],
 ('Name your route and your weeks. See who’s on the same train.', 'Find a buddy for Europe')),
]
