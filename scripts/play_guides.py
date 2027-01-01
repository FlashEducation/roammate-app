"""A fifth set of guides: captions, games, lists and a group quiz. Same shape as more_guides.py."""
from fun_guides import deck

CAPTIONS = {
    'With friends': ['Same friends, worse maps.', 'We came for the view and stayed for the snacks.', 'The group chat, but outside.', 'Five opinions, one rental car.', 'Nobody knew the plan. Great plan.', 'Proof that we do leave the house.', 'We’ve been talking about this since 2019.', 'Friends who split the bill to the cent.', 'One of us read the map upside down.', 'We don’t agree on lunch. We agree on this.', 'Six people, one phone charger.', 'Nobody was on time and everybody was here.', 'The good ones say yes.', 'Strangers on Monday.', 'Our best idea was the worst idea.', 'Whose turn is it to drive?'],
    'Weekend away': ['Forty-eight hours well wasted.', 'Back Monday. Probably.', 'Out of office, into the car.', 'Two days, eleven coffees.', 'A short trip and a long nap.', 'Weekend: used.', 'Gone long enough to miss the couch.', 'Left on Friday, a different person by Saturday lunch.', 'A small bag and big plans.', 'We did nothing, beautifully.', 'Sunday came too soon and brought traffic.', 'Checked out in every way.', 'Two nights, one toothbrush forgotten.', 'Not far. Far enough.'],
    'Solo': ['Table for one, view for days.', 'Went alone. Came back with stories.', 'Nobody to ask, so I said yes.', 'My own bad directions.', 'Solo, not lonely.', 'I’m great company, it turns out.', 'Party of one, no complaints.', 'I asked a stranger to take this. We had dinner.', 'Got lost. Took my time.', 'Nobody knows me here. Lovely.', 'My plan, my pace, my second dessert.', 'Talking to myself in three languages.', 'Left with a backpack, came back with phone numbers.', 'Early night. Best night.'],
    'Family': ['Everybody in one frame. It took eleven tries.', 'Three generations, one bathroom.', 'Are we there yet? We are now.', 'Somebody cried. Somebody always cries.', 'The kids slept. That’s the caption.', 'We packed for every weather and wore one shirt.', 'Dad has the map. Mom has the plan.', 'Grandma picked the restaurant. Grandma was right.', 'Same back seat argument, better scenery.', 'Sand in the car until next summer.', 'We’re related and we still went.', 'Cousins: unsupervised.', 'Snacks: gone by nine in the morning.', 'A vacation for some of us.'],
    'Couples': ['Still holding hands. Also the map.', 'You drive, I’ll say “turn here” too late.', 'Two seats, one window.', 'We shared a dessert. It was tense.', 'I’d get lost with you again.', 'My favorite person to be jet-lagged with.', 'You take the picture, I’ll take the last fry.', 'One suitcase was the plan.', 'Married, and still asking strangers for photos.', 'Breakfast for two at two in the afternoon.', 'Same view, better company.', 'We came back still speaking.'],
    'City': ['Twenty thousand steps and one blister.', 'Just looking. At everything.', 'Lost by lunch, and happy about it.', 'We followed the smell of bread.', 'Museum legs are real.', 'Good shoes, bad sense of direction.', 'I came for the buildings. I stayed for the bakery.', 'New street, same three photos.', 'The best table was the one by the bins.', 'Every city looks good at six in the morning.', 'I live here until Sunday.', 'Ask me about the metro. Actually, don’t.'],
    'Beach': ['Salt in everything, regrets in nothing.', 'High tide, low battery.', 'Currently a towel.', 'The sea says hi.', 'Sand: coming home with me.', 'Blue, and then more blue.', 'I live here now. Tell work.', 'Floating until further notice.', 'Shoes: unknown.', 'We came to read. We didn’t read.', 'Tide’s out, so are we.', 'Lunch was fish, and so was dinner.', 'Slightly burned and very happy.', 'A long way from my inbox.'],
    'Mountains': ['The view charged us four hours.', 'Uphill both ways, honestly.', 'We were told it was a short walk.', 'Thin air, thick socks.', 'Worth every step I complained about.', 'Lunch tastes better up here.', 'Out of breath, in a good way.', 'Three false summits and one real one.', 'The map said two hours. The map was lying.', 'Quiet up here.', 'My knees would like a word.', 'Boots on, signal off.', 'We turned back, and it was still the best day.', 'Cheese, bread, cliff.'],
    'Road trip': ['One more song, then we’ll stop.', 'Took the long way on purpose.', 'Lost, but the light was good.', 'Fuel, snacks, repeat.', 'The aux cord has a waiting list.', 'Windows down, phones away. Mostly.', 'We stopped for a sign and stayed for the pie.', 'Forty miles of singing.', 'The back seat has formed a union.', 'Nobody touch the thermostat.', 'A wrong turn with excellent scenery.', 'Crumbs in places we’ll never reach.', 'Are we there yet? I hope not.', 'Left lane for passing, right lane for feelings.'],
    'Going home': ['Emotionally still there.', 'My suitcase isn’t ready to talk about it.', 'Already looking at flights.', 'Back to reality. Didn’t miss you.', 'Same time next year? Say yes.', 'The laundry remembers everything.', 'Unpacking in about nine business days.', 'Took one last look, then three more.', 'I left something there. Probably a sock.', 'Home. Now what?', 'My plants survived. I barely did.', 'Still waking up at the wrong time, still smiling.', 'Ask me about it. Please.', 'The group chat’s gone quiet. We should fix that.'],
}
CAP_LISTS = ''.join(f'<h3>{k}</h3><ul class="deck" data-kind="{k}">' + ''.join(f'<li>{c}</li>' for c in v) + '</ul>' for k, v in CAPTIONS.items())
CAP_N = sum(map(len, CAPTIONS.values()))
CAP_TOOL = deck(CAPTIONS, 'Travel caption picker', 'Copy it').replace("const t=now+' '+document.querySelector('link[rel=canonical]').href;if(navigator.share&&matchMedia('(pointer:coarse)').matches){navigator.share({text:t}).catch(()=>{});return}", 'const t=now;').replace('Copied. Paste it in the chat.', 'Copied. Paste it under your photo.')

SPOT = ['A cow', 'A red car', 'Someone singing', 'A bridge', 'A dog in a car', 'A tractor', 'A yellow sign', 'A windmill or turbine', 'A camper or RV', 'A river', 'A closed gas station', 'A car with bikes on it', 'A church', 'A horse', 'A motorbike', 'A flag', 'A funny place name', 'Road work', 'A police car', 'A train', 'A lake', 'Someone asleep', 'A tunnel', 'A bird of prey', 'A truck with a face', 'A field of flowers', 'A water tower', 'A plane', 'A green van', 'A sign in another language', 'A barn', 'A school bus', 'A farm stand', 'A cloud that looks like something', 'Someone who waves back', 'A plate from far away']
BINGO = '''
<form class="tool" id="tool" aria-label="Road trip bingo card">
 <div id="bingo" role="group" aria-label="Bingo squares"></div>
 <p id="said" role="status"></p>
 <p class="acts"><button type="submit" class="btn dark">New card</button><button type="button" class="btn plain" onclick="window.print()">Print</button></p>
</form>
<script>
{
const $=i=>document.getElementById(i),ALL=[''' + ','.join(f'"{s}"' for s in SPOT) + '''];
const LINES=[...[0,1,2,3].map(r=>[0,1,2,3].map(c=>r*4+c)),...[0,1,2,3].map(c=>[0,1,2,3].map(r=>r*4+c)),[0,5,10,15],[3,6,9,12]];
const deal=()=>{const a=[...ALL];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}
 $('bingo').replaceChildren(...a.slice(0,16).map(t=>{const b=Object.assign(document.createElement('button'),{type:'button',textContent:t});b.setAttribute('aria-pressed','false');
 b.onclick=()=>{b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')==='true'?'false':'true');const on=[...$('bingo').children].map(x=>x.getAttribute('aria-pressed')==='true');$('said').textContent=on.every(Boolean)?'Full card! You win the front seat.':LINES.some(l=>l.every(i=>on[i]))?'Bingo! Four in a row.':''};return b}));$('said').textContent='Tap a square when you see it. Four in a row wins.'};
$('tool').onsubmit=e=>{e.preventDefault();deal()};deal();
}
</script>'''

BUCKET = '''
<form class="tool" id="tool" aria-label="Travel bucket list maker">
 <label for="new">Add something to your list</label>
 <div class="add"><input id="new" maxlength="90" autocomplete="off" placeholder="Sleep on a night train"><button type="submit" class="btn dark">Add</button></div>
 <ul class="checks" id="mine"></ul>
 <div id="theirs" hidden><h3>The list you were sent</h3><p>Add the ones you’d do too. “Both!” means it’s on your list already, so that’s your next trip.</p><ul class="checks" id="sent"></ul></div>
 <p id="said" role="status"></p>
 <p class="acts"><button type="button" class="btn dark" id="link">Send it to a friend</button><button type="button" class="btn plain" id="copy">Copy my list</button><button type="button" class="btn plain" onclick="window.print()">Print</button></p>
</form>
<script>
addEventListener('DOMContentLoaded',()=>{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),KEY='rm-bucket';
let list=[{t:'See the northern lights',d:false},{t:'Join a trip with people I haven’t met',d:false},{t:'Cook a dish where it comes from',d:false}];
try{const s=JSON.parse(localStorage.getItem(KEY));if(Array.isArray(s))list=s.filter(x=>x&&typeof x.t==='string').slice(0,200).map(x=>({t:x.t.slice(0,90),d:!!x.d}))}catch{}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(list))}catch{}};
const plus=[];
function show(){plus.forEach(([b,t,no,yes])=>{const on=list.some(x=>x.t.toLowerCase()===t.toLowerCase());b.disabled=on;b.textContent=on?yes:no});$('mine').replaceChildren(...list.map((x,i)=>{const l=el('li',{className:'row'}),a=el('label'),c=el('input',{type:'checkbox',checked:x.d});c.onchange=()=>{x.d=c.checked;save();count()};a.append(c,el('span',{textContent:x.t}));const r=el('button',{type:'button',className:'del',textContent:'Remove'});r.setAttribute('aria-label','Remove '+x.t);r.onclick=()=>{list.splice(i,1);save();show()};l.append(a,r);return l}));count()}
function count(){const n=list.filter(x=>x.d).length;$('said').textContent=list.length?n+' of '+list.length+' done. Your list is saved in this browser only.':'Your list is empty. Add the first thing.'}
const add=t=>{t=t.trim();if(!t||list.some(x=>x.t.toLowerCase()===t.toLowerCase()))return;if(list.length>=200){$('said').textContent='That’s 200 already. Remove one first.';return}list.push({t:t.slice(0,90),d:false});save();show()};
$('tool').onsubmit=e=>{e.preventDefault();add($('new').value);$('new').value='';$('new').focus()};
$('copy').onclick=async()=>{const t='My travel bucket list:\\n'+list.map(x=>(x.d?'✓ ':'• ')+x.t).join('\\n')+'\\n\\nMake yours: https://roamsquad.app/travel-bucket-list/';try{await navigator.clipboard.writeText(t);$('said').textContent='Copied.'}catch{$('said').textContent='Your browser blocked copying. Use Print instead.'}};
$('link').onclick=async()=>{if(!list.some(x=>!x.d)){$('said').textContent='There’s nothing left to do on your list. Add something new to send.';return}let t='';new TextEncoder().encode(JSON.stringify(list.filter(x=>!x.d).slice(0,40).map(x=>x.t))).forEach(x=>t+=String.fromCharCode(x));const u=location.origin+location.pathname+'#l='+btoa(t).replace(/[+]/g,'-').replace(/[/]/g,'_').replace(/=+$/,'');
 if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({title:'My travel bucket list',text:'This is what I still want to do. Which ones would you come for?',url:u});return}catch(e){if(e.name==='AbortError')return}}
 try{await navigator.clipboard.writeText(u);$('said').textContent='Link copied. Your friend can add anything on it to their own list.'}catch{const a=el('textarea',{value:u,rows:3,readOnly:true,ariaLabel:'Copy this link'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
const got=/^#l=([A-Za-z0-9_-]{4,9000})$/.exec(location.hash);if(got)try{const v=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(got[1].replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0)))).filter(x=>typeof x==='string'&&x.trim()).slice(0,40).map(x=>x.trim().slice(0,90));if(v.length){$('theirs').hidden=false;$('sent').append(...v.map(t=>{const l=el('li',{className:'row'}),same=()=>list.some(x=>x.t.toLowerCase()===t.toLowerCase()),b=el('button',{type:'button',className:'plus',textContent:same()?'Both!':'Add to mine',disabled:same()});b.setAttribute('aria-label','Add '+t+' to my list');b.onclick=()=>add(t);plus.push([b,t,'Add to mine','Both!']);l.append(el('span',{textContent:t}),b);return l}))}}catch{}
addEventListener('hashchange',()=>location.reload());
document.querySelectorAll('.ideas li').forEach(l=>{const t=l.textContent,b=el('button',{type:'button',className:'plus',textContent:'Add'});b.setAttribute('aria-label','Add '+t);b.onclick=()=>add(t);plus.push([b,t,'Add','Added']);l.append(' ',b)});show();
});
</script>'''
WISHES = {
    'Small and close': ['Camp somewhere you can see the stars', 'Take the first train of the day without checking where it goes', 'Swim in a lake before breakfast', 'Visit every town with a funny name near home', 'Spend a night in a lighthouse or a lock-keeper’s cottage', 'Walk home from another town'],
    'Food': ['Take a cooking class from someone’s grandmother', 'Eat at a table with strangers', 'Order the dish you can’t pronounce', 'Pick fruit and make jam from it', 'Have breakfast at a fish market'],
    'Big journeys': ['Cross a whole country by train', 'Walk a trail that takes more than five days', 'See the sun at midnight', 'Sail somewhere overnight', 'Spend a month in one place and learn to say hello properly', 'Drive a coast road from one end to the other'],
    'With people': ['Join a trip where you know nobody', 'Take your parents somewhere they’ve always talked about', 'Meet an online friend in their own city', 'Organize one trip and let everyone else relax', 'Go back to a place with someone who’s never seen it'],
    'Brave ones': ['Eat dinner alone in a nice restaurant', 'Travel for a week with only a small bag', 'Learn to dive, sail or ski as an adult', 'Go somewhere without a plan for the second day', 'Turn your phone off for a weekend'],
}
WISH_LISTS = ''.join(f'<h3>{k}</h3><ul class="ideas">' + ''.join(f'<li>{w}</li>' for w in v) + '</ul>' for k, v in WISHES.items())

ROLE = '''
<form class="tool" id="tool" aria-label="Which friend are you on a group trip quiz">
 <div id="qs"></div><button type="submit" class="btn dark">Who am I?</button><p id="miss" role="alert"></p><div id="out" tabindex="-1" hidden></div>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p);
const Q=[['The group chat asks “So where are we going?” You:',['Send a spreadsheet','Say “I’m easy” and mean it','Send eleven videos of food','Reply two days later: “wait, what trip?”']],
['You get to the airport:',['Three hours early','Whenever the group does','Early, for the breakfast','They’re calling your name']],
['Your bag has:',['A first aid kit and everyone’s documents','What you need, and room for someone else’s stuff','Snacks, hot sauce, more snacks','One shoe and a charger that isn’t yours']],
['It starts to pour. You:',['Open the rain plan you made in March','Say it’s kind of nice, actually','Know a café around the corner','Weren’t there. You’re still at the hotel']],
['The bill comes:',['You’ve already worked it out','You say “let’s just split it”','You ask if anyone’s finishing that','You left your card in the room']],
['In the photos, you’re:',['Not in them. You took them','In the middle, keeping it together','Eating in every single one','Blurry, running to get in the frame']]];
const R=[['The Organizer','You have the tickets, the backup tickets and a list. Without you, this group would still be in the kitchen. Let someone else choose dinner tonight.'],['The Peacemaker','You’d be happy anywhere, and people are happier near you. Do tell them when you mind, though. They honestly can’t tell.'],['The Snack Scout','You’ve never seen a landmark that wasn’t near a bakery. The group eats well because of you. Nobody’s ever thanked you enough.'],['The Late One','You arrive last, with the best story. They told you an hour earlier than the real time. Now you know.']];
Q.forEach(([q,a],i)=>{const f=el('fieldset',{className:'q'});f.append(el('legend',{textContent:(i+1)+'. '+q}));a.forEach((t,v)=>{const l=el('label');l.append(el('input',{type:'radio',name:'q'+i,value:v}),el('span',{textContent:t}));f.append(l)});$('qs').append(f)});
$('tool').onsubmit=e=>{e.preventDefault();const a=Q.map((_,i)=>{const c=document.querySelector('[name=q'+i+']:checked');return c?+c.value:-1}),gap=a.indexOf(-1);
 if(gap>=0){$('miss').textContent='Question '+(gap+1)+' still needs an answer.';document.querySelector('[name=q'+gap+']').focus();return}$('miss').textContent='';
 const n=[0,0,0,0];a.forEach(v=>n[v]++);const top=n.indexOf(Math.max(...n)),rest=n.map((v,i)=>i===top?-1:v),second=rest.indexOf(Math.max(...rest)),out=$('out'),url='https://roamsquad.app/group-trip-role-quiz/',text='On a group trip I’m '+R[top][0]+'. Which one are you?';
 const say=el('p',{role:'status'}),row=el('p',{className:'acts'}),cp=el('button',{type:'button',className:'btn plain',textContent:'Copy for the group'});
 cp.onclick=async()=>{try{await navigator.clipboard.writeText(text+' '+url);say.textContent='Copied. Find out who’s who.'}catch{say.textContent=text+' '+url}};
 row.append(el('a',{className:'btn dark',textContent:'Send on WhatsApp',href:'https://wa.me/?text='+encodeURIComponent(text+' '+url),target:'_blank',rel:'noopener'}),cp);
 out.hidden=false;out.replaceChildren(el('strong',{className:'big',textContent:R[top][0]}),el('p',{textContent:R[top][1]}),...(rest[second]>0?[el('p',{textContent:'With a little of '+R[second][0]+'.'})]:[]),row,say);out.focus({preventScroll:true});out.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})};
}
</script>'''

DEAL = '''
<form class="tool" id="tool" aria-label="Group trip agreement maker">
 <div class="pair"><div><label for="trip">Trip</label><input id="trip" value="Lisbon in May" maxlength="60"></div><div><label for="who">Who’s going</label><input id="who" value="Ana, Ben, Chloe" maxlength="200"></div>
 <div><label for="daily">Daily budget each</label><input id="daily" value="80" maxlength="20"></div><div><label for="out-by">Last day to drop out free</label><input id="out-by" type="date"></div>
 <div><label for="bills">Restaurant bills</label><select id="bills"><option>Split evenly every time</option><option>Everyone pays for what they had</option></select></div><div><label for="late">If someone’s late</label><select id="late"><option>Wait 10 minutes, then go</option><option>Wait 20 minutes, then go</option><option>We always wait</option></select></div>
 <div><label for="settle">Settle shared costs</label><select id="settle"><option>On the last night</option><option>Within a week of getting home</option><option>Every few days</option></select></div><div><label for="apart">Time apart</label><select id="apart"><option>One free afternoon every two days</option><option>Whenever anyone likes</option><option>We’re doing it all together</option></select></div></div>
 <pre id="out" aria-live="polite"></pre>
 <p class="acts"><button type="submit" class="btn dark">Copy it</button><a class="btn plain" id="wa" target="_blank" rel="noopener" href="https://wa.me/">Send on WhatsApp</a></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),v=i=>$(i).value.trim();
const text=()=>{const [y,m,d]=v('out-by').split('-').map(Number),by=y?new Date(y,m-1,d).toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric'}):'';
 return[v('trip')||'Our trip','Who: '+(v('who')||'everyone'),'','1. Money: we plan around '+(v('daily')||'an agreed amount')+' a day each, not counting transport to get there.','2. Restaurants: '+v('bills').toLowerCase()+'.','3. Shared costs: written down the same day, settled '+v('settle').replace(/^[A-Z]/,c=>c.toLowerCase())+'.','4. Dropping out: '+(by?'free until '+by+'. After that, you pay your share of what can’t be refunded, unless someone takes your place.':'if you cancel, you pay your share of what can’t be refunded, unless someone takes your place.'),'5. Running late: '+v('late').replace(/^[A-Z]/,c=>c.toLowerCase())+'.','6. Time apart: '+v('apart').replace(/^W/,'w').replace(/^O/,'o')+(/together/.test(v('apart'))?'.':'. Nobody has to explain.'),'7. If something bothers you, say it that day, kindly.','','Reply “in” if you’re happy with this.','','Template: https://roamsquad.app/group-trip-agreement/'].join('\\n')};
const show=()=>{$('out').textContent=text();$('wa').href='https://wa.me/?text='+encodeURIComponent(text())};
$('tool').oninput=show;$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText(text());$('said').textContent='Copied. Paste it in the group chat.'}catch{$('said').textContent='Your browser blocked copying. Select the text above.'}};show();
}
</script>'''

PLAY = [
('travel-captions', f'{CAP_N} Travel Captions for Instagram: Friends, Family, Solo', 'Travel captions for your photos',
 'Short, dry captions for friends, family, couples, cities and going home.',
 f'{CAP_N} original travel captions for Instagram: friends, family, couples, solo trips, city breaks, beaches, mountains and road trips. Tap for one, or see the list.',
 'sunset', '''
<p class="lead">You’ve got the photo. You’ve been staring at the empty box for ten minutes. Here, take one. No “wanderlust”, we promise.</p>''' + CAP_TOOL + '''
<h2>All the captions</h2>''' + CAP_LISTS + '''
<h2>How to write a better one yourself</h2>
<ul><li><strong>Say what happened just before the photo.</strong> “We’d just missed the last bus” beats any quote.</li><li><strong>Quote someone on the trip.</strong> The odder, the better.</li><li><strong>Name the detail.</strong> Not “amazing food” but “third plate of clams”.</li><li><strong>Stop early.</strong> If it’s funny at five words, don’t write nine.</li></ul>
<h2>Before you post</h2>
<p>Ask people before you tag them or post their face, especially if you’ve only just met. If you’re traveling alone, think about posting the place after you’ve left it.</p>
<p>Photo from a trip that hasn’t happened yet? Start a <a href="../trip-countdown/">trip countdown</a>, or give the chat <a href="../group-trip-names/">a better name</a>.</p>''',
 [('What’s a good caption for a trip with friends?', 'Something only this trip could have: a quote, a mistake or a number. “Five opinions, one rental car” works because it’s specific.'),
  ('Can I use these captions?', 'Yes. They’re ours, and you’re welcome to use them under your own photos.')],
 ('Need more people in the photo?', 'Meet travelers free')),

('road-trip-games', '30 Road Trip Games for Adults, Teens and Kids (Printable Bingo)', 'Road trip games',
 'Thirty games that need nothing but a car, plus a bingo card to tap or print.',
 '30 road trip games for adults, couples, teens and kids that need no equipment, plus 12 free road trip bingo cards to print or play on your phone.',
 'canal', '''
<p class="lead">You’ve got four hours, no signal and one bag of chips. These need nothing but the people in the car. The bingo card works offline once it’s open, and each new card is different.</p>''' + BINGO + '''
<p><strong>Printing for the whole car?</strong> <a href="../files/road-trip-bingo.pdf">Get 12 different bingo cards in one PDF</a>, two to a page. No email needed. Put one in a plastic sleeve with a dry-erase pen and you can use it all week.</p>
<h2>For everyone</h2>
<ul><li><strong>Twenty questions.</strong> Think of something. Everyone else gets twenty yes-or-no questions.</li><li><strong>The alphabet race.</strong> Find every letter in order on signs. First to Z wins. Q ruins friendships.</li><li><strong>Two truths and a lie.</strong> Three facts about you, one invented. It’s the best one if you’ve just met.</li><li><strong>The story so far.</strong> Each person adds one sentence. The last person before the next stop has to end it.</li><li><strong>Who am I?</strong> Think of someone everybody in the car knows, famous or not. The others ask yes-or-no questions.</li><li><strong>The packing game.</strong> “I packed a hat.” The next person repeats it and adds something. Forget one and you’re out.</li><li><strong>Name that hum.</strong> Hum a song without the words. It’s much harder than it sounds in your head.</li></ul>
<h2>For adults</h2>
<ul><li><strong>The perfect heist.</strong> Everyone in the car has a job. Agree who does what, and what you’re stealing.</li><li><strong>Defend it.</strong> One person is given a terrible opinion and a minute to argue for it.</li><li><strong>Guess the year.</strong> Play the first ten seconds of a song. Closest year wins, and it’s surprisingly tense.</li><li><strong>House rules.</strong> Whoever wins a round makes a rule for the car until the next stop.</li><li><strong>Pitch the town.</strong> Pick the next town on a sign. One person has thirty seconds to sell everybody a house there.</li><li><strong>One-star review.</strong> Someone names a wonderful place. You leave it a terrible review. “Grand Canyon: too big.”</li><li><strong>The worst first.</strong> Worst job, worst date, worst haircut. The car votes for the winner.</li><li><strong>Movie in five words.</strong> Describe a film in exactly five words, and let the others guess.</li></ul>
<h2>For two people</h2>
<ul><li><strong>Five things.</strong> Name five things in a category in ten seconds. Then it’s your turn.</li><li><strong>Would you rather.</strong> We’ve got <a href="../would-you-rather-travel-questions/">78 of them</a>.</li><li><strong>Finish my sentence.</strong> Start one about the other person, and see how they end it.</li><li><strong>Plan the next one.</strong> Take turns choosing one thing each: the place, the month, the food, the bed. No vetoes until the end.</li><li><strong>Guess my answer.</strong> Pick one of our <a href="../road-trip-questions/">road trip questions</a> and answer for each other.</li></ul>
<h2>With teens</h2>
<ul><li><strong>Swap the music.</strong> They play you a song, you play them one. Everybody gives it a mark out of ten, with reasons.</li><li><strong>Who’s most likely to?</strong> Most likely to get lost, adopt a goat, become a mayor. Count to three and everyone says a name.</li><li><strong>Fortunately, unfortunately.</strong> “Unfortunately, the car is full of bees.” “Fortunately, they’re very polite.” Keep taking turns until the story falls apart.</li><li><strong>Dub the other car.</strong> Pick a car nearby and do the voices for what they’re saying in there.</li><li><strong>Higher or lower.</strong> Guess the miles to the next town or the price of gas at the next exit. Closest one picks the snack.</li></ul>
<h2>With kids</h2>
<ul><li><strong>Color cars.</strong> Everyone picks a color. First to ten wins. Whoever picked purple learns about life.</li><li><strong>The quiet game.</strong> It’s a classic. It works for about four minutes.</li><li><strong>I spy.</strong> Choose something that’ll still be there in a minute. Inside the car counts.</li><li><strong>Animal, please.</strong> One person makes the noise, everyone else guesses. Hard mode: a giraffe.</li><li><strong>Count to a hundred cows.</strong> Left side against right side. Pass a cemetery on your side and you start again.</li></ul>
<h2>For the driver</h2>
<p>The driver plays only games that are talking, never looking down or reading, and can say “not now” whenever they need to. Someone else handles the phone and the map.</p>''',
 [('What are good road trip games for adults?', 'Guess the year with songs, the perfect heist and defend it all work well, because they get people talking and need no equipment.'),
  ('What can teens do in the car without a phone?', 'Swap songs and mark them out of ten, play who’s most likely to, or take turns with fortunately, unfortunately. They all work without looking at a screen, so nobody gets carsick.'),
  ('Is the road trip bingo card printable?', 'Yes, and it’s free. Download 12 different cards in one PDF, two to a page, with no email or sign-up. Or press print for a single card.'),
  ('How do you play road trip bingo?', 'Give everyone a card, tap or cross off each thing when you see it, and the first person with four in a row wins. The driver doesn’t play.')],
 ('More players make better games. Fill the back seat.', 'Post your road trip free')),

('travel-bucket-list', 'Travel Bucket List Maker With Ideas (Free and Printable)', 'Travel bucket list',
 'Make your own list, tick things off, print it. It’s saved in your browser.',
 'Make a travel bucket list for free. Add your own ideas or pick from ours, tick them off, copy or print it. Saved in your browser, with no account needed.',
 'mountains', '''
<p class="lead">A bucket list isn’t a competition, and it doesn’t have to be expensive. Write down things you’d honestly be sorry to have missed. We’ve put in three to start you off, so remove any that aren’t you.</p>''' + BUCKET + '''
<h2>Ideas to add</h2>''' + WISH_LISTS + '''
<h2>Things you can only do in 2027</h2>
<ul><li><strong>Stand in the dark in the middle of the day.</strong> A total solar eclipse crosses southern Spain, North Africa and Egypt on August 2.</li><li><strong>Walk to Santiago in a Holy Year.</strong> There won’t be another until 2032.</li><li><strong>See a World Cup match.</strong> The women’s football tournament is in Brazil in June and July, and the men’s rugby one is in Australia in October and November.</li><li><strong>Go to the 80th edition of the Edinburgh Fringe,</strong> August 6 to 30.</li></ul>
<p>Lines with a date on them are the ones that get done.</p>
<h2>How to make a list you’ll actually use</h2>
<ul><li><strong>Write the thing, not the place.</strong> “See a glacier up close” gives you ten countries to choose from. “Iceland” gives you one.</li><li><strong>Make a third of it cheap and near.</strong> Then you can start this month.</li><li><strong>Put one name beside each.</strong> Who would you like to do it with? Send it to them.</li><li><strong>Cross things off that you’ve gone off.</strong> You’re allowed.</li></ul>
<h2>Turn one line into a trip</h2>
<p>Pick the easiest thing on your list. Give it a month and a rough price with the <a href="../group-trip-budget-template/">budget calculator</a>, then start the <a href="../trip-countdown/">countdown</a>. If you’re waiting for somebody to go with, <a href="../no-one-to-travel-with/">don’t</a>.</p>''',
 [('What should I put on a travel bucket list?', 'Things you’d be sorry to have missed, written as experiences: sleep on a night train, swim in a lake before breakfast, join a trip where you know nobody. Mix big ones with a few you could do this month.'),
  ('Is my list saved?', 'It’s saved in the browser you’re using, on that device. We can’t see it. Clearing your browser data removes it, so copy or print it if you want to keep it.')],
 ('Someone else has the same line on their list.', 'Find them free')),

('group-trip-role-quiz', 'Which Friend Are You on a Group Trip? Take the Quiz', 'Which friend are you on a group trip?',
 'Organizer, Peacemaker, Snack Scout or the Late One? Six questions.',
 'Which friend are you on a group trip? Answer six quick questions to find out if you’re the Organizer, the Peacemaker, the Snack Scout or the Late One.',
 'santorini', '''
<p class="lead">Every group has all four. Everybody already knows which one you are. This just makes it official.</p>''' + ROLE + '''
<h2>The four friends on every group trip</h2>
<ul><li><strong>The Organizer</strong> books it, prints it and lies awake thinking about the transfer. Say thank you, and give them a day off.</li><li><strong>The Peacemaker</strong> is why you’re all still speaking. Ask what they’d like, and don’t accept “whatever you want”.</li><li><strong>The Snack Scout</strong> plans the day around lunch, and has never been wrong.</li><li><strong>The Late One</strong> brings the best stories and none of the chargers. Tell them an earlier time.</li></ul>
<h2>The jobs behind the jokes</h2>
<p>If you want an easy trip, share these out before you go. One name each, and swap halfway if it’s a long one.</p>
<ul><li><strong>Bookings.</strong> Keeps the confirmations in one place that everybody can open.</li><li><strong>Money.</strong> Writes down who paid for what. The <a href="../split-trip-costs/">cost splitter</a> does the sums.</li><li><strong>Food.</strong> Knows the allergies, and books a table for the night it matters.</li><li><strong>Getting around.</strong> Knows which train, which platform and what time to leave.</li><li><strong>The spare plan.</strong> Has one idea for a rainy day, so nobody has to think in a doorway.</li></ul>
<h2>When two types travel together</h2>
<ul><li><strong>Organizer and Late One.</strong> The oldest story there is. Tell the Late One a time that’s twenty minutes early, and never admit it.</li><li><strong>Two Organizers.</strong> Split the trip down the middle: one gets the first half, one the second. No comments from the other side.</li><li><strong>Two Peacemakers.</strong> “I don’t mind.” “I don’t mind either.” You’ll starve. Flip a coin.</li><li><strong>Snack Scout and anyone.</strong> Works every time.</li><li><strong>Two Late Ones.</strong> Book the afternoon flight.</li></ul>
<h2>How to use it with your group</h2>
<p>Everyone does the quiz and posts the result without explaining it. Then each person guesses who got what. The arguing is the good part. After that, give the Organizer’s jobs to whoever laughed loudest at them.</p>
<h2>What a good group needs</h2>
<p>One Organizer is perfect. Two is a power struggle, and none means you’ll spend the trip deciding. If you’ve got too many Late Ones, book things you can cancel.</p>
<p>That was the silly quiz. The useful one is the <a href="../travel-compatibility-quiz/">travel compatibility quiz</a>, which compares your answers with a friend’s. If you’re the Organizer, you’ll want the <a href="../group-trip-agreement/">group trip agreement</a> too.</p>''',
 [('What roles does a group trip need?', 'Someone to organize, someone to keep the peace, someone who finds the food and, inevitably, someone who’s late. Sharing out the organizing keeps one person from doing it all.'),
  ('How do I stop being the one who plans everything?', 'Give each day to a different person. Whoever’s day it is chooses the plan, and everyone else follows without complaining.')],
 ('Your group’s missing a Snack Scout. Go and find one.', 'Meet travelers free')),

('group-trip-agreement', 'Group Trip Agreement Template: Rules Everyone Says Yes To', 'Group trip agreement',
 'Seven friendly rules about money, lateness and dropping out. Fill in and send.',
 'A free group trip agreement template. Fill in budget, bills, dropping out and time apart, then send seven friendly rules to the chat, or print the Word version.',
 'lake', '''
<p class="lead">It sounds a bit much until <a href="../friend-canceled-trip/">the first person cancels</a>. This isn’t a contract. It’s seven sentences that save you from having <a href="../how-to-travel-with-friends/">the same argument</a> in a hotel lobby.</p>''' + DEAL + '''
<p><strong>Want it on paper?</strong> <a href="../files/group-trip-agreement-template.docx" download>Download it for Word and Google Docs</a>, or <a href="../files/group-trip-agreement-template.pdf">print the PDF</a>. It has gaps to fill in, five extra rules to choose from, and a place for everyone’s name.</p>
<h2>Send it before anyone pays</h2>
<p>It’s easy to agree on rules when nobody has broken one yet. Send it when dates are fixed and before the first booking. Ask for a one-word reply. If someone wants to change a line, change it.</p>
<h2>The line that matters most</h2>
<p>Number four, dropping out. Without a date, everybody has a different idea of what’s fair, and the people still going pay for it. Choose a date just before the biggest payment that can’t be refunded.</p>
<h2>Lines to add for some trips</h2>
<ul><li><strong>Sharing a car.</strong> “Whoever’s driving picks the music and doesn’t drink. Parking and speeding fines belong to the driver.”</li><li><strong>Sharing a house.</strong> “Whoever books it gets first choice of room, or pays less. Any damage is paid by whoever did it, and if nobody owns up, by everyone.”</li><li><strong>Couples and singles.</strong> “We split the house by person, and the best room pays a bit more.” There’s a <a href="../room-split-calculator/">calculator for that</a>.</li><li><strong>Bringing someone new.</strong> “Ask the group before you invite a partner or a friend.”</li><li><strong>Photos.</strong> “Ask before you post a picture of somebody.”</li><li><strong>A big night out.</strong> “Nobody goes home alone, and nobody gets left.”</li></ul>
<p>Pick one or two. Past ten lines, people stop reading and start worrying.</p>
<h2>How to send it without sounding like a lawyer</h2>
<ul><li>“Boring message now so we can have a great time later. Shout if anything looks wrong.”</li><li>“I’ve been on the trip where nobody agreed this. Never again. Thumbs up?”</li><li>“Same rules for all of us, me included, and I’m the one who’s always late.”</li></ul>
<p>If one person hasn’t answered, ask them alone and not in the chat. Silence usually means money.</p>
<h2>What to leave out</h2>
<ul><li>Rules aimed at one person. They’ll know.</li><li>Fines. You’re friends, not a gym.</li><li>Anything you wouldn’t say in the car.</li></ul>
<h2>Someone dropped out anyway?</h2>
<p>Here’s <a href="../friend-canceled-trip/">what to do when a friend cancels</a>. While you travel, put shared costs in the <a href="../split-trip-costs/">trip cost splitter</a>.</p>
<p><small>This is a plain-language template for friends and not legal advice.</small></p>''',
 [('Do friends really need a group trip agreement?', 'A written version helps because people remember conversations differently. Keep it short and friendly, and cover money, dropping out and time apart.'),
  ('What if someone won’t agree to it?', 'Ask which line, and why. It’s much better to find out now that budgets or expectations don’t match than after you’ve booked.')],
 ('Rules agreed. One seat still empty?', 'Post your trip free')),
]
