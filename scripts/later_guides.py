"""New guides that wait for their day. build-pages.py leaves each one out until `day`, then the next publish includes it.
Pictures are made ahead in a copy of the repo, so nothing here is dated early: SHOW_LATER=1 scripts/share-pictures.py <slug> (and again with --pins), then copy them into docs/img.
group: heading in GROUPS. next: its four cards. mention: a line added to the end of older guides, so readers can find it."""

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

LATER = [
 dict(day='2027-01-02', group='Free tools for planning together',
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
<h2>How the turns work</h2>
<p>With four or more people, two cook and two others wash up, and it moves along the list every night. Whoever cooks never washes up the same evening. If someone truly can’t cook, let them swap a dinner for two rounds of washing up.</p>
<h2>Before anyone goes shopping</h2>
<ul><li><strong>Ask about food first.</strong> Allergies, things people don’t eat, and things they can’t stand. An allergy needs a real conversation, not a line in a chat.</li><li><strong>Look at the kitchen.</strong> Ask the host how big the biggest pan is, and if there’s a grill. Six people’s pasta doesn’t fit in a small pot.</li><li><strong>Each pair buys for its own dinner,</strong> or one pair does a single big shop. Both work. Everyone buying “a few bits” doesn’t.</li><li><strong>Put receipts in one place.</strong> The <a href="../split-trip-costs/">trip cost splitter</a> can leave out whoever skipped a meal.</li></ul>
<h2>Keep the first night easy</h2>
<p>Someone’s flight will be late, and nobody will know where the salt is. Bring one dinner that only needs heating, or order in. Save the ambitious one for the second night.</p>
<h2>Breakfast and lunch</h2>
<p>Don’t organize them. Buy bread, eggs, fruit, coffee and something for sandwiches, and let people get up when they like. One shared meal a day is plenty.</p>
<h2>Eat out on the last night</h2>
<p>That’s why the plan above puts it there. The fridge is empty, the kitchen’s clean, and you don’t leave a sink full of pans on the morning you check out.</p>''',
 [('How do you split cooking on a group trip?', 'Give each dinner to two people and the washing up to two others, then move along the list each night. Agree on it before you arrive, and let people swap.'),
  ('What are easy meals for a big group on vacation?', 'Things people finish themselves: tacos, baked potatoes, pizza, burgers, or a big pot of chili or curry with rice. They cope with fussy eaters and late arrivals.')],
 ('There’s a spare chair at dinner. Find someone who’d like it.', 'Post your trip free'))),

 dict(day='2027-01-03', group='Free tools for planning together',
  next=['room-split-calculator', 'split-trip-costs', 'group-trip-agreement', 'group-trip-meal-planner'],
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
]
