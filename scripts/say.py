# Two small tools: words for an awkward moment between friends, and questions for a first group call.
import json

SAY = [
 ('They owe you money', 'Hi {n}! I’m closing the trip costs this week. Your share still open is {x}. Could you send it by {d}? If I’ve got the sum wrong, tell me and we’ll look at it together.',
  '{n}, I’m still short {x} from the trip, and I need it back. Can you send it by {d}? If all of it at once is hard, tell me what works and we’ll split it up.'),
 ('It costs more than you want to spend', 'I’d love to come, {n}, but that’s over what I can spend. My limit is {x}, all in. Is there a cheaper version, or should I join for part of it?',
  '{n}, I can’t do this one at that price. {x} is my real limit, so please don’t book me in above it. If that doesn’t work for the group, go without me and no hard feelings.'),
 ('They’re always late', '{n}, can we agree on one thing? We say a time, wait ten minutes, then go, and whoever’s late catches up. It’d take the stress out of mornings for me.',
  '{n}, we’ve lost a good part of a few days to waiting. From tomorrow I’m leaving at the time we agree on. Come with me or meet me there. Both are fine.'),
 ('You want some time alone', 'I’m having a great time, {n}, and I need a few quiet hours. I’m going off by myself this afternoon. Dinner together tonight?',
  '{n}, I need tomorrow to myself. It’s nothing you did. I get worn out when I’m with people all day. Let’s meet for dinner.'),
 ('You don’t want to share a room', 'One thing before we book, {n}: I sleep badly when I share, so I’d like my own room. I’ll pay the difference.',
  '{n}, I’m booking my own room for this trip. I’ll cover what it adds, so your cost stays the same.'),
 ('They want to bring someone', 'Thanks for asking first, {n}. This one’s planned around the people already in it, so I’d rather keep it as it is. Let’s plan another one with them.',
  '{n}, I’m going to say no to adding anyone. The beds, the car and the costs are settled for this group. I’d be glad to meet them another time.'),
 ('You’re not inviting them', '{n}, I wanted to tell you myself: a few of us are going away soon, and we’ve kept it small. I’d love to do something with you, though. Are you free next month?',
  '{n}, you may hear about a trip a few of us are taking. I didn’t include you, and I’d rather you heard it from me. I think we’d want different things from it.'),
 ('You need to drop out', '{n}, I’m so sorry, but I can’t make the trip. I know that affects everyone. Tell me what can’t be refunded and I’ll pay my share, and I’ll help find someone for my place.',
  '{n}, I have to pull out of the trip, and it’s final. I’ll pay my share of anything you can’t get back. Send me the amount and I’ll settle it by {d}.'),
 ('Nobody’s helping you plan', 'Hi all! I’ve done most of the planning so far, and I could use a hand. Can one person take food, one take transport and one take the money? Pick one by {d}.',
  'Hi all. I can’t plan this alone. I’ve stopped booking until three people take a job each: food, transport and money. If nobody has by {d}, let’s call it off and stay friends.'),
]
SAY_TOOL = '''
<form class="tool" id="tool" aria-label="What to say to a friend about a trip">
 <label for="case">What’s going on?</label><select id="case"></select>
 <div class="pair" style="margin-top:14px"><div><label for="name">Their name</label><input id="name" maxlength="30" autocomplete="off" placeholder="Optional"></div><div><label for="tone">How to say it</label><select id="tone"><option value="1">Gently</option><option value="2">Firmly</option></select></div>
 <div id="xbox"><label for="sum">Amount</label><input id="sum" maxlength="20" value="$120"></div><div id="dbox"><label for="day">By when</label><input id="day" maxlength="30" value="Friday"></div></div>
 <blockquote id="out" role="status"></blockquote>
 <p class="acts"><button type="submit" class="btn dark">Copy it</button></p><p id="said" role="status"></p>
</form>
<script>
{
const S=SAY_DATA,$=i=>document.getElementById(i),v=(i,d)=>$(i).value.replace(/\\s+/g,' ').trim()||d;
S.forEach((s,i)=>$('case').append(new Option(s[0],i)));
const raw=()=>S[$('case').value][$('tone').value];
const text=()=>{const n=v('name','');let t=raw().replace(/\\{x\\}/g,()=>v('sum','what we agreed')).replace(/\\{d\\}/g,()=>v('day','the end of the week'));t=n?t.replace(/\\{n\\}/g,()=>n):t.replace(/^Hi \\{n\\}!/,'Hi!').replace(/^\\{n\\}, /,'').replace(/, \\{n\\}(?=[,.:?!])/,'');return t[0].toUpperCase()+t.slice(1)};
const show=()=>{const r=raw();$('xbox').hidden=!r.includes('{x}');$('dbox').hidden=!r.includes('{d}');$('out').textContent=text();$('said').textContent=''};
$('tool').oninput=show;$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText(text());$('said').textContent='Copied. Read it once more before you send it.'}catch{getSelection().selectAllChildren($('out'));$('said').textContent='Selected. Copy it from the menu.'}};show();
}
</script>'''.replace('SAY_DATA', json.dumps(SAY, ensure_ascii=False))

CALL = {
 'To break the ice': ['What’s the best meal you’ve had on a trip?', 'What do you always pack and never use?', 'Where have you been that you’d never go back to?', 'What went wrong on your last trip?', 'What are you looking forward to most on this one?', 'Window, aisle, or do you not care?'],
 'How you travel': ['What time do you get up when nobody makes you?', 'How many hours can you walk before you get grumpy?', 'Do you like a plan, or do you like to see what happens?', 'What do you do with a rainy day?', 'How much time alone do you need?', 'What’s your idea of a good evening?'],
 'Money and rooms': ['What do you want to spend a day, not counting getting there?', 'Would you share a room, and with whom?', 'Is there anything you’d happily spend a lot on?', 'How do you like to split a restaurant bill?', 'By when could you pay for your part?'],
 'Things to know early': ['Is there anything you can’t eat?', 'Is there anything the rest of us should know so we can plan well?', 'What annoys you in other travelers?', 'What would make you go home early?', 'If two of us disagree, how do we decide?'],
}
CALL_TOOL = '''
<form class="tool" id="tool" aria-label="Questions for a first group call">
 <p style="margin-top:0">Eight questions fill about half an hour with four people. Everybody answers, the person who asked goes last.</p>
 <ol id="out" aria-live="polite"></ol>
 <p class="acts"><button type="submit" class="btn dark">Copy these eight</button><button type="button" class="btn plain" id="again">Give me others</button></p><p id="said" role="status"></p>
</form>
<script>
{
const C=CALL_DATA,$=i=>document.getElementById(i),mix=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
let now=C.flatMap(g=>g.slice(0,2));
const show=()=>{$('out').replaceChildren(...now.map(q=>Object.assign(document.createElement('li'),{textContent:q})));$('said').textContent=''};
$('again').onclick=()=>{now=C.flatMap(g=>mix(g.filter(q=>!now.includes(q))).slice(0,2));show()};
$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText('For our call:\\n'+now.map((q,i)=>(i+1)+'. '+q).join('\\n'));$('said').textContent='Copied. Send them round before the call.'}catch{getSelection().selectAllChildren($('out'));$('said').textContent='Selected. Copy them from the menu.'}};show();
}
</script>'''.replace('CALL_DATA', json.dumps(list(CALL.values()), ensure_ascii=False))

LINES = {
 'In a hostel': ['Did you do anything today that’s worth copying?', 'I’m going to find dinner in twenty minutes. Want to come?', 'How long have you been here? Is there anything I shouldn’t miss?', 'I’ve cooked far too much pasta. Would you like some?', 'Is this chair free? I’m planning tomorrow and I have no idea.'],
 'On a walking tour': ['Is this your first day too?', 'Where are you eating after this?', 'Did you catch what the guide said about that building?', 'Shall we split a taxi back?', 'I’m going to the market next, if you’d like to come.'],
 'On a train or bus': ['Do you know if this is the right side for the view?', 'Are you getting off at the same stop?', 'Have you been there before? Where would you stay?', 'Would you like some of these? I bought too many.', 'Is this the one for the old town, do you know?'],
 'At a café or bar': ['What did you order? It looks better than mine.', 'Do you live here? I’m looking for somewhere good for dinner.', 'Is this seat taken?', 'I’m here on my own for a few days. What would you do tomorrow?', 'Which of these should I try first?'],
 'On a hike': ['Have you come from the top? How is it?', 'Mind if I walk with you for a bit?', 'Would you like me to take one of you with the view?', 'Which way are you going down?', 'I’m stopping for a snack at the next good rock. Join me?'],
 'In a class or on a boat trip': ['Have you done this before? I’m going to be terrible.', 'What made you pick this one?', 'Do you want to be partners for this bit?', 'A few of us are getting a drink after. Come along?', 'Shall we swap photos? I got a good one of you.'],
}
LINES_TOOL = '''
<form class="tool" id="tool" aria-label="Things to say to start a conversation">
 <label for="place">Where are you?</label><select id="place"></select>
 <blockquote id="out" role="status"></blockquote>
 <p class="acts"><button type="submit" class="btn dark">Another one</button></p>
</form>
<script>
{
const L=LINES_DATA,$=i=>document.getElementById(i),at={};
Object.keys(L).forEach(k=>$('place').append(new Option(k)));
const show=()=>{const k=$('place').value;at[k]=at[k]||0;$('out').textContent='“'+L[k][at[k]%L[k].length]+'”'};
$('place').onchange=show;$('tool').onsubmit=e=>{e.preventDefault();at[$('place').value]++;show()};show();
}
</script>'''.replace('LINES_DATA', json.dumps(LINES, ensure_ascii=False))

ASK_TOOL = '''
<form class="tool" id="tool" aria-label="Message to ask friends on a trip">
 <div class="pair"><div><label for="place">Where</label><input id="place" maxlength="60" value="Porto"></div><div><label for="when">When</label><input id="when" maxlength="60" value="May 9 to 13"></div>
 <div><label for="cost">Rough cost each</label><input id="cost" maxlength="40" value="$80 a day plus flights"></div><div><label for="by">You’re booking on</label><input id="by" maxlength="40" value="Sunday"></div></div>
 <blockquote id="out" role="status"></blockquote>
 <p class="acts"><button type="submit" class="btn dark">Copy the message</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),v=(i,d)=>$(i).value.replace(/\\s+/g,' ').trim()||d;
const text=()=>'I’m going to '+v('place','the coast')+', '+v('when','this spring')+'. About '+v('cost','a sensible amount')+'. I’m booking on '+v('by','Sunday')+' either way. Want in? A no is fine too, and if you know someone who’d like it, pass this on.';
const show=()=>{$('out').textContent=text();$('said').textContent=''};
$('tool').oninput=show;$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText(text());$('said').textContent='Copied. Send it to people one at a time. They answer more often than a group does.'}catch{getSelection().selectAllChildren($('out'));$('said').textContent='Selected. Copy it from the menu.'}};show();
}
</script>'''

TOUR = ['How many people are booked so far, and how many does it need to run?', 'What ages are booked on this date?', 'How many people are coming on their own?', 'Do I get my own room, and what does it add to the price?', 'If I share, who with, and how do you choose?', 'Is the guide a woman, and with us the whole time?', 'How far do we walk each day, and how many stairs?', 'Is there an easier choice on the harder days?', 'What isn’t included in the price?', 'How many evenings are free?', 'What happens if I feel unsafe or want to leave early?', 'What do I get back if I cancel, and until when?', 'Could I speak to someone who’s done this trip?']

def tour(*ticked):
    """An email to a tour company. ticked: which of the TOUR questions start out chosen."""
    items = ''.join(f'<li><label><input type="checkbox"{" checked" if i in ticked else ""}><span>{q}</span></label></li>' for i, q in enumerate(TOUR))
    return '''
<form class="tool" id="tool" aria-label="Email to a tour company">
 <div class="pair"><div><label for="trip">Which trip?</label><input id="trip" maxlength="80" placeholder="Morocco, 8 days"></div><div><label for="date">Starting when?</label><input id="date" maxlength="40" placeholder="October 3"></div></div>
 <ul class="checks pick" style="margin-top:14px">''' + items + '''</ul>
 <p class="acts"><button type="submit" class="btn dark">Copy the email</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),v=i=>$(i).value.replace(/\\s+/g,' ').trim();
$('tool').onsubmit=async e=>{e.preventDefault();const q=[...$('tool').querySelectorAll('input:checked')].map(b=>b.nextElementSibling.textContent);if(!q.length){$('said').textContent='Tick at least one question.';return}
 const t='Hello,\\n\\nI’m thinking of booking '+(v('trip')?'your trip “'+v('trip')+'”':'one of your trips')+(v('date')?', starting '+v('date'):'')+', and I’d be coming on my own. Before I decide, could you tell me:\\n\\n'+q.map((x,i)=>(i+1)+'. '+x).join('\\n')+'\\n\\nThank you!';
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Send it to two or three companies and compare the answers.'}catch{const a=Object.assign(document.createElement('textarea'),{value:t,rows:8,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
}
</script>'''

DORM = [
 ('They keep turning on the big light', 'Sorry, could you use your phone light? The big one’s right in my eyes.'),
 ('Their alarm keeps going off', 'Hey, your alarm’s been going for a while. Could you turn it off when you’re up?'),
 ('They’re on a call in the room', 'Sorry, would you mind taking that outside? A few of us are trying to sleep.'),
 ('They’re playing sound out loud', 'Have you got headphones? I can hear it from over here.'),
 ('They’re packing noisily at night', 'Could you finish that in the hallway? The bags are really loud from up here.'),
 ('They’re snoring', 'Morning! No big deal, but you snored a bit last night. I’ve got spare earplugs for the room, and lying on your side might help.'),
 ('Their things are on your bed or floor', 'Hi! Is this yours? I’ve moved it onto your bunk so it doesn’t get stepped on.'),
 ('They came back loud and drunk', 'Glad you had a good night. People are asleep, so could you keep it down?'),
 ('They’re in your bed', 'Hi, I think that’s my bunk. Shall we check the numbers? Reception can sort it out if they’ve mixed us up.'),
 ('They ate your food', 'Hey, the food with my name on it’s gone. If it was you, no drama, but could you replace it?'),
 ('You were the loud one', 'Sorry about last night. I was louder than I thought. Can I get you a coffee?'),
]
DORM_TOOL = '''
<form class="tool" id="tool" aria-label="What to say to a dorm mate">
 <label for="case">What’s happening?</label><select id="case"></select>
 <blockquote id="out" role="status"></blockquote><p id="next"></p>
 <p class="acts"><button type="submit" class="btn dark">Copy it</button></p><p id="said" role="status"></p>
</form>
<script>
{
const D=DORM_DATA,$=i=>document.getElementById(i);D.forEach((d,i)=>$('case').append(new Option(d[0],i)));
const show=()=>{const i=+$('case').value;$('out').textContent=D[i][1];$('next').textContent=i===D.length-1?'That’s all it takes.':'If they carry on, tell reception. It’s their job, and they’ve heard it before.';$('said').textContent=''};
$('case').onchange=show;$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText($('out').textContent);$('said').textContent='Copied. Paste it into a translator if you don’t share a language.'}catch{getSelection().selectAllChildren($('out'));$('said').textContent='Selected. Copy it from the menu.'}};show();
}
</script>'''.replace('DORM_DATA', json.dumps(DORM, ensure_ascii=False))

ARRIVE_TOOL = '''
<form class="tool" id="tool" aria-label="Your first hour, on one card" autocomplete="off">
 <div class="pair"><div><label for="land">I arrive at</label><input id="land" maxlength="80" placeholder="Lisbon airport, 2:10 p.m."></div><div><label for="ride">I get to my room by</label><input id="ride" maxlength="100" placeholder="Metro, red line to Alameda"></div>
 <div><label for="plan">If that’s not running</label><input id="plan" maxlength="100" value="official taxi from the rank"></div><div><label for="cost">It should cost about</label><input id="cost" maxlength="40" placeholder="€15"></div>
 <div><label for="stay">Where I’m sleeping</label><input id="stay" maxlength="100" placeholder="Name and phone number"></div><div><label for="late">Check-in from, and if I’m late</label><input id="late" maxlength="100" placeholder="3 p.m., code sent by email"></div></div>
 <p style="margin-top:14px"><label for="show">The address, as locals write it</label><input id="show" maxlength="160" placeholder="Copy it from the booking, to show a driver"></p>
 <p><label for="eat">Then I’m eating at</label><input id="eat" maxlength="100" placeholder="Somewhere five minutes from the door"></p>
 <blockquote id="out" role="status" style="white-space:pre-line"></blockquote>
 <p class="acts"><button type="submit" class="btn dark">Copy my card</button></p><p id="said" role="status">Nothing here is saved or sent.</p>
</form>
<script>
{
const $=i=>document.getElementById(i),v=i=>$(i).value.trim();
const text=()=>['My first hour',v('land')&&'1. Arrive: '+v('land'),v('ride')&&'2. Get to my room: '+v('ride')+(v('cost')?' (about '+v('cost')+')':''),v('plan')&&'   If not: '+v('plan'),v('stay')&&'3. Sleeping at: '+v('stay'),v('show')&&'   Address: '+v('show'),v('late')&&'   Check-in: '+v('late'),v('eat')&&'4. Eat: '+v('eat'),'5. Message home: “I’m here.”'].filter(Boolean).join('\\n');
const show=()=>{$('out').textContent=text();$('said').textContent='Nothing here is saved or sent.'};
$('tool').oninput=show;$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText(text());$('said').textContent='Copied. Paste it into your notes, then take a screenshot in case you’ve no signal.'}catch{getSelection().selectAllChildren($('out'));$('said').textContent='Selected. Copy it from the menu.'}};show();
}
</script>'''

# (what you want, picks for anyone, picks if women-only): name, link, why
APPS = [
 ('Someone to plan a trip with', [['GAFFL', 'https://www.gogaffl.com/', 'search your destination for trips and travelers'], ['Tourlina', 'https://tourlina.com/', 'put in a country and dates, then swipe'], ['Roamsquad (ours)', '../', 'nobody can message you until you’ve both said yes']], [['NomadHer', 'https://www.nomadher.com/', 'women only, with a camera check'], ['Travel Ladies', 'https://travelladies.app/', 'city chats, and free stays with other women']]),
 ('People to fill a trip I’ve planned', [['Roamsquad (ours)', '../', 'post the trip, and you choose who joins'], ['GAFFL', 'https://www.gogaffl.com/', 'list it by destination'], ['Mirotrip', 'https://www.mirotrip.com/', 'post dates, budget and pace']], [['NomadHer', 'https://www.nomadher.com/', 'has travel buddy posts'], ['Travel Ladies', 'https://travelladies.app/', 'post in the chat for your city']]),
 ('Something to do tonight, where I am', [['Nomadtable', 'https://nomadtable.app/', 'join plans that travelers nearby have posted'], ['Hostelworld', 'https://www.hostelworld.com/blog/app-features/', 'chats for your hostel and city, once you’ve booked a bed'], ['Fairytrail', 'https://www.fairytrail.app/', 'has a map of meetups']], [['NomadHer', 'https://www.nomadher.com/', 'runs meetups for women'], ['Nomadtable', 'https://nomadtable.app/', 'women can make women-only plans'], ['Travel Ladies', 'https://travelladies.app/', 'ask in the city chat']]),
 ('A trip someone else runs', [['WeRoad', 'https://www.weroad.com', 'group tours by age, with a leader'], ['JoinMyTrip', 'https://www.joinmytrip.com/', 'small trips led by travelers']], [['Women-only tour companies', '../solo-travel-groups-for-women/', 'four of them, and what to ask first']]),
 ('Friends near home to travel with later', [['Meetup', 'https://www.meetup.com/', 'try a hiking or travel group first']], [['Meetup', 'https://www.meetup.com/', 'search for women’s hiking or travel groups']]),
]
APPS_TOOL = '''
<form class="tool" id="tool" aria-label="Which travel buddy app fits you">
 <label for="want">What are you looking for?</label><select id="want"></select>
 <p style="margin-top:14px"><label class="tick"><input type="checkbox" id="women"> I’d like it to be women only</label></p>
 <div id="out" role="status"></div>
</form>
<script>
{
const A=APPS_DATA,$=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p);A.forEach((a,i)=>$('want').append(new Option(a[0],i)));
const show=()=>{const l=A[$('want').value][$('women').checked?2:1];$('out').replaceChildren(el('strong',{textContent:l.length>1?'Start with these':'Start with this'}),...l.map(x=>{const p=el('p'),k=el('a',{href:x[1],textContent:x[0]});if(x[1][0]==='h')k.rel='noopener';p.append(k,': '+x[2]+'.');return p}),el('p',{textContent:'Search your real place and month on each before you make a full profile.'}))};
$('tool').oninput=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''.replace('APPS_DATA', json.dumps(APPS, ensure_ascii=False))
