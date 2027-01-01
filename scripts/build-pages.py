#!/usr/bin/env python3
"""Writes the website's guide pages and sitemap into docs/. Run after editing a guide."""
import datetime, hashlib, html, json, os, pathlib, re
from shares import saved as SAVED
from urllib.parse import quote

import calendars
from company_guides import COMPANY
from country_guides import COUNTRY
from crew_guides import CREW
from fun_guides import FUN
from group_sizes import ROWS as GROUP_SIZES, TABLE as GROUP_SIZE_TABLE
from districts_data import ROWS as DISTRICTS
import districts
from later_guides import LATER
from spring_break import COLLEGES
from more_guides import MORE
from payback import TABLE as PAYBACK_TABLE
from planning_guides import PLANNING
from post import ALSO, STARTERS, post
from next_guides import NEXT
from play_guides import PLAY
from shareable_guides import SHAREABLE

DOCS = pathlib.Path(__file__).resolve().parent.parent / 'docs'
SITE = 'https://roamsquad.app/'
DATE = '2026-12-30'
TODAY = datetime.date.today().isoformat()

SPLITTER = '''
<form class="tool" id="tool" aria-label="Trip cost splitter">
 <label for="names">Who is on the trip? Separate names with commas.</label>
 <input id="names" value="Ana, Ben, Chloe" autocomplete="off" aria-describedby="two">
 <p id="two" style="margin:8px 0 0">A couple or family paying together? Put the number after the name: Ana, Dan and Eve (2).</p>
 <div id="rows"></div>
 <p class="acts"><button type="button" class="btn dark" id="more">Add a cost</button><button type="button" class="btn plain" id="back">Someone paid back</button></p>
 <div id="out" role="status"></div>
 <p class="acts"><button type="button" class="btn dark" id="copy">Copy for the group chat</button><button type="button" class="btn plain" id="link">Send the list as a link</button><button type="button" class="del" id="clear">Start again</button><span id="said" role="status"></span></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),KEY='rm-costs',f=x=>(x/100).toFixed(2);
let size={};
const people=()=>{size=Object.create(null);$('names').value.split(',').forEach(s=>{const m=/^(.*?)\s*[(]\s*([0-9]{1,2})\s*[)]\s*$/.exec(s.trim()),n=m?m[1].trim():s.trim();if(n&&!(n in size)&&Object.keys(size).length<40)size[n]=m?Math.min(20,Math.max(1,+m[2])):1});return Object.keys(size)};
const ONCE=',',heads=(c,n)=>c.not.includes(ONCE)?1:size[n]; // no name can contain a comma
const TO=',to:',payer=(c,list)=>list.includes(c.who)?c.who:list[0]||''; // a cost marked TO is money one person gave another
const to=(c,list)=>{const m=c.not.find(x=>x.startsWith(TO));if(m===undefined)return null;const t=m.slice(TO.length),from=payer(c,list);return list.includes(t)&&t!==from?t:list.find(n=>n!==from)||''};
const first=()=>[{what:'Rental car',who:'Ana',amt:'240',not:[]},{what:'Boat trip',who:'Ben',amt:'150',not:['Chloe']}];
let costs=first();
try{const v=JSON.parse(localStorage.getItem(KEY));if(v&&Array.isArray(v.costs)){$('names').value=String(v.names||'');costs=v.costs.slice(0,200).map(c=>({what:String(c.what||''),who:String(c.who||''),amt:String(c.amt||''),not:Array.isArray(c.not)?c.not.map(String):[]}))}}catch{}
let shared=false;
const pack=()=>{const b=new TextEncoder().encode(JSON.stringify([$('names').value,...costs.map(c=>[c.what,c.who,c.amt,...c.not])]));let t='';b.forEach(x=>t+=String.fromCharCode(x));return btoa(t).replace(/[+]/g,'-').replace(/[/]/g,'_').replace(/=+$/,'')};
const address=()=>location.origin+location.pathname+'#c='+pack();
const open=()=>{const m=/^#c=([A-Za-z0-9_-]{8,16000})$/.exec(location.hash);if(!m)return;try{const v=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(m[1].replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0))));if(!Array.isArray(v)||typeof v[0]!=='string')return;$('names').value=v[0].slice(0,900);costs=v.slice(1,201).filter(Array.isArray).map(c=>({what:String(c[0]||'').slice(0,80),who:String(c[1]||''),amt:/^[0-9.]{1,12}$/.test(c[2])?String(c[2]):'',not:c.slice(3,43).map(String)}));shared=true}catch{}};
const save=()=>{if(shared){history.replaceState(null,'',address());return}try{localStorage.setItem(KEY,JSON.stringify({names:$('names').value,costs}))}catch{}};
const sharers=(c,list)=>{const s=list.filter(n=>!c.not.includes(n));return s.length?s:list};
let said='';
function rows(){const list=people();$('rows').replaceChildren(...costs.map((c,i)=>{
 const r=el('div',{className:'cost'});
 const got=to(c,list);
 if(got!==null){const a=el('select',{ariaLabel:'Who paid someone back'}),b=el('select',{ariaLabel:'Who got the money'}),from=payer(c,list),m=el('input',{type:'number',min:0,step:'0.01',inputMode:'decimal',value:c.amt,ariaLabel:'Amount paid back',placeholder:'0.00'}),x=el('button',{type:'button',textContent:'Remove',className:'del'});
  list.forEach(n=>{a.append(el('option',{textContent:n+' gave',value:n,selected:n===from}));if(n!==from)b.append(el('option',{textContent:'to '+n,value:n,selected:n===got}))});
  a.onchange=()=>{c.who=a.value;rows();save()};b.onchange=()=>{c.not=[TO+b.value];sum();save()};m.oninput=()=>{c.amt=m.value;sum();save()};x.onclick=()=>{costs.splice(i,1);rows();save()};r.append(a,b,m,x);return r}
 const what=el('input',{value:c.what,ariaLabel:'What it was for',placeholder:'What for'});what.oninput=()=>{c.what=what.value;sum();save()};
 const who=el('select',{ariaLabel:'Who paid'}),now=list.includes(c.who)?c.who:list[0]||'';
 list.forEach(n=>who.append(el('option',{textContent:n+' paid',value:n,selected:n===now})));who.onchange=()=>{c.who=who.value;sum();save()};
 const amt=el('input',{type:'number',min:0,step:'0.01',inputMode:'decimal',value:c.amt,ariaLabel:'Amount paid',placeholder:'0.00'});amt.oninput=()=>{c.amt=amt.value;sum();save()};
 const del=el('button',{type:'button',textContent:'Remove',className:'del'});del.onclick=()=>{costs.splice(i,1);rows();save()};
 r.append(what,who,amt,del);
 if(list.length>2||list.some(n=>size[n]>1)){const d=el('details',{className:'for'}),s=el('summary'),name=()=>{const on=sharers(c,list);s.textContent=(on.length===list.length?'For everyone':'For '+on.join(', '))+(c.not.includes(ONCE)&&on.some(n=>size[n]>1)?', one part each':'')};name();d.append(s);
  list.forEach(n=>{const l=el('label',{className:'tick'}),b=el('input',{type:'checkbox',checked:!c.not.includes(n)});b.onchange=()=>{c.not=b.checked?c.not.filter(x=>x!==n):[...c.not,n];name();sum();save()};l.append(b,' '+n);d.append(l)});
  if(list.some(n=>size[n]>1)){const l=el('label',{className:'tick'}),b=el('input',{type:'checkbox',checked:c.not.includes(ONCE)});b.onchange=()=>{c.not=c.not.filter(x=>x!==ONCE);if(b.checked)c.not.push(ONCE);name();sum();save()};l.append(b,' Count a couple or family as one');d.append(l)}
  r.append(d)}
 return r}));sum()}
function settle(list){const bal=Object.fromEntries(list.map(n=>[n,0])),used={...bal},pay=[];let total=0;
 costs.forEach((c,i)=>{const x=Math.max(0,Math.round((+c.amt||0)*100)),got=to(c,list);if(got!==null){bal[payer(c,list)]+=x;bal[got]-=x;return}const on=sharers(c,list).flatMap(n=>Array(heads(c,n)).fill(n)),base=Math.floor(x/on.length),extra=x%on.length;total+=x;bal[list.includes(c.who)?c.who:list[0]]+=x;on.forEach((n,k)=>{const y=base+((k-i%on.length+on.length)%on.length<extra?1:0);bal[n]-=y;used[n]+=y})});
 const owe=list.filter(n=>bal[n]<0).sort((a,b)=>bal[a]-bal[b]),due=list.filter(n=>bal[n]>0).sort((a,b)=>bal[b]-bal[a]);
 while(owe.length&&due.length){const a=owe[0],b=due[0],x=Math.min(-bal[a],bal[b]);pay.push([a,b,x]);bal[a]+=x;bal[b]-=x;if(!bal[a])owe.shift();if(!bal[b])due.shift()}
 return {total,used,pay}}
function sum(){const list=people(),out=$('out');$('said').textContent='';$('copy').disabled=$('back').disabled=list.length<2;
 if(list.length<2){out.textContent='Add at least two people.';return}
 const {total,used,pay}=settle(list),who=pay.length?pay.map(([a,b,x])=>`${a} ${size[a]>1?'pay':'pays'} ${b} ${f(x)}`):['Everyone is even.'],many=list.some(n=>size[n]>1),share=(many?'Each share: ':'Each person’s share: ')+list.map(n=>n+(size[n]>1?' ('+size[n]+' people)':'')+' '+f(used[n])).join(', ')+'.',done=costs.filter(c=>to(c,list)&&+c.amt>0).map(c=>payer(c,list)+' to '+to(c,list)+' '+f(Math.round(c.amt*100))),back=done.length?'Already paid back: '+done.join(', ')+'.':'';
 said=['Settling up, total '+f(total)+':',...who.map(w=>'• '+w),share,...(back?[back]:[]),'Worked out at https://roamsquad.app/split-trip-costs/'].join('\\n');
 out.replaceChildren(el('strong',{textContent:'Total '+f(total)}),...who.map(w=>el('p',{textContent:w})),el('p',{textContent:share}),...(back?[el('p',{textContent:back})]:[]))}
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(said);$('said').textContent='Copied. Paste it into your group chat.'}catch{const a=el('textarea',{value:said,rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
$('link').onclick=async()=>{const u=address();if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({title:'What everyone paid',text:'Here’s what we’ve paid so far. Add yours and send it back.',url:u});return}catch(e){if(e.name==='AbortError')return}}
 try{await navigator.clipboard.writeText(u);$('said').textContent='Link copied. Whoever opens it sees this list, and can add their costs and send it back.'}catch{const a=el('textarea',{value:u,rows:4,readOnly:true,ariaLabel:'Copy this link'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
let sure=0;$('clear').onclick=()=>{if(!sure){sure=1;$('clear').textContent='Clear everything?';setTimeout(()=>{sure=0;$('clear').textContent='Start again'},4000);return}sure=0;$('clear').textContent='Start again';costs=first();$('names').value='Ana, Ben, Chloe';if(shared)save();else try{localStorage.removeItem(KEY)}catch{}rows()};
$('names').oninput=()=>{rows();save()};$('back').onclick=()=>{const list=people();if(list.length<2)return;const p=settle(list).pay[0]||[list[1],list[0]];costs.push({what:'Paid back',who:p[0],amt:'',not:[TO+p[1]]});rows();save()};$('more').onclick=()=>{costs.push({what:'',who:people()[0]||'',amt:'',not:[]});rows();save()};$('tool').onsubmit=e=>e.preventDefault();open();rows();if(shared)$('said').textContent='Someone sent you this list. Add what you paid, then send your link back. Your own saved list is untouched.';addEventListener('hashchange',()=>location.reload());
}
</script>'''

INVITE = '''
<form class="tool" id="tool" aria-label="Group trip invitation writer">
 <div class="pair"><div><label for="place">Where?</label><input id="place" maxlength="60" value="Algarve by car"></div><div><label for="when">When?</label><input id="when" maxlength="60" value="April 12 to 19"></div>
 <div><label for="cost">Cost per person</label><input id="cost" maxlength="60" value="about $900 plus flights"></div><div><label for="beds">Sleeping</label><input id="beds" maxlength="60" value="shared house, own rooms"></div>
 <div><label for="in">In so far</label><input type="number" id="in" min="1" max="40" value="2" inputmode="numeric"></div><div><label for="room">Spots left</label><input type="number" id="room" min="1" max="40" value="3" inputmode="numeric"></div></div>
 <p style="margin-top:14px"><label for="do">What you’ll do</label><input id="do" maxlength="120" value="morning hikes, beach afternoons"></p>
 <p><label for="not">What it isn’t</label><input id="not" maxlength="120" value="clubbing"></p>
 <p><label for="by">Answer by</label><input id="by" maxlength="40" value="Sunday"></p>
 <blockquote id="out" role="status" style="white-space:pre-line"></blockquote>
 <p class="acts"><button type="button" class="btn dark" id="copy">Copy the invitation</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p);
const v=i=>$(i).value.trim().replace(/[.]+$/,''),up=s=>s.charAt(0).toUpperCase()+s.slice(1),num=i=>Math.max(1,Math.floor(+$(i).value)||1);
let msg='';
function show(){$('said').textContent='';const a=num('in'),b=num('room');
 msg=[[v('place'),v('when')].filter(Boolean).join(', ')||'Trip plan',v('cost')&&'Cost: '+v('cost'),v('beds')&&'Sleeping: '+v('beds'),v('do')&&'Plan: '+v('do'),v('not')&&'Not planning on: '+v('not'),(a===1?'Just me':a+' of us')+' so far, room for '+b+' more.',v('by')?'In or out by '+v('by')+'? A no is completely fine.':'In or out? A no is completely fine.'].filter(Boolean).map(up).join('\\n');$('out').textContent=msg}
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(msg);$('said').textContent='Copied. Change anything you like before you send it.'}catch{const a=el('textarea',{value:msg,rows:6,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
$('tool').oninput=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

HOME_NOTE = '''
<form class="tool" id="tool" aria-label="Trip details for someone at home" autocomplete="off">
 <div class="pair"><div><label for="who">Who you’re meeting</label><input id="who" maxlength="60" placeholder="Full name"></div><div><label for="how">Their number or profile</label><input id="how" maxlength="120" placeholder="Phone or link"></div>
 <div><label for="where">Where and when you meet</label><input id="where" maxlength="120" placeholder="Café Central, Sat 11 a.m."></div><div><label for="stay">Where you’re sleeping</label><input id="stay" maxlength="120" placeholder="Hotel name and phone"></div>
 <div><label for="back">When you’re home</label><input id="back" maxlength="60" placeholder="Sun 14, evening"></div><div><label for="check">I’ll message you by</label><input id="check" maxlength="60" value="9 p.m. each day"></div></div>
 <p style="margin-top:14px"><label for="else">If you don’t hear from me</label><input id="else" maxlength="160" value="call me, then the hotel, then the local police"></p>
 <blockquote id="out" role="status" style="white-space:pre-line"></blockquote>
 <p class="acts"><button type="button" class="btn dark" id="copy">Copy for someone at home</button></p><p id="said" role="status">Nothing here is saved or sent.</p>
</form>
<script>
{
const $=i=>document.getElementById(i),v=i=>$(i).value.trim();
const text=()=>['My trip details, just in case:',v('who')&&'• Meeting: '+v('who')+(v('how')?' ('+v('how')+')':''),v('where')&&'• Where and when: '+v('where'),v('stay')&&'• Sleeping at: '+v('stay'),v('back')&&'• Home: '+v('back'),v('check')&&'• I’ll message you by '+v('check')+'.',v('else')&&'• If you don’t hear from me: '+v('else')+'.'].filter(Boolean).join('\\n');
const show=()=>{$('out').textContent=text();$('said').textContent='Nothing here is saved or sent.'};
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(text());$('said').textContent='Copied. Send it to someone you trust.'}catch{getSelection().selectAllChildren($('out'));$('said').textContent='Selected. Copy it from the menu.'}};
$('tool').oninput=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

# slug, browser title, heading, card text, description, photo, body, questions

# The picture of each file (template_pictures.py makes them): its height at 900 wide, and what it shows.
PICTURES = {
    'group-trip-itinerary-template': (558, 'Group trip itinerary template in Excel: a line for each day with where, the plan, the time, where you sleep and who books it'),
    'group-trip-budget-template': (554, 'Group trip budget template in Excel, with shared costs, personal costs and the price for each person'),
    'trip-expense-spreadsheet': (306, 'Trip expense spreadsheet with who paid, how much, and who was in on each cost'),
    'trip-planning-checklist': (629, 'Trip planning checklist in Excel with a date for each job'),
    'group-trip-packing-list': (630, 'Group packing list template showing who brings each shared thing'),
    'bachelorette-trip-budget': (587, 'Bachelorette trip budget template showing what each guest pays with the bride covered'),
    'ski-trip-budget': (619, 'Group ski trip budget spreadsheet with a total for each skier'),
    'group-trip-agreement-template': (990, 'Printable group trip agreement with seven rules and gaps to fill in'),
    'solo-travel-packing-list': (1125, 'Printable solo travel packing list with boxes to tick'),
    'road-trip-bingo': (1035, 'Two printable road trip bingo cards on one page'),
    'hiking-permit-dates-2027': (900, 'Printable list of 2027 US hiking permit dates by month, with boxes to tick'),
    'road-trip-planner': (540, 'Road trip planner spreadsheet with a route, hours of driving, gas cost, drivers and rooms for each day'),
    'group-trip-meal-planner': (558, 'Group trip meal planner template with dinners, cooks and who washes up'),
    'group-trip-payment-tracker': (540, 'Group trip payment tracker showing deposits, payments and what’s still owed'),
    'family-reunion-budget': (674, 'Family reunion budget template that splits costs by household'),
    'bachelor-party-budget': (587, 'Bachelor party budget template showing what each person pays with the groom covered'),
}
def pictured(body):
    """Puts a file's picture under the line that offers it. Returns the body and the picture's address."""
    m = re.search(r'<p><strong>[^<]*</strong> [^<]*<a href="\.\./files/([\w-]+)\.\w+".*?</p>', body)
    if not m: return body, None
    high, shows = PICTURES[m[1]]
    return body[:m.end()] + f'\n<p class="shot"><img src="../img/files/{m[1]}.jpg" alt="{shows}" loading="lazy" width="900" height="{high}"></p>' + body[m.end():], f'{SITE}img/files/{m[1]}.jpg'

# Files made by template_files.py, for the pages that list them all.
FILES = [('group-trip-itinerary-template', 'Itinerary', 'one line a day, arrivals, bookings, and what to do if something goes wrong', ['xlsx', 'docx', 'pdf']),
         ('group-trip-budget-template', 'Budget', 'works out the price for each person', ['xlsx']),
         ('road-trip-planner', 'Road trip planner', 'hours, gas, drivers and rooms for each day', ['xlsx']),
         ('ski-trip-budget', 'Ski trip budget', 'each person’s own total, with or without a pass, rentals or lessons', ['xlsx']),
         ('bachelorette-trip-budget', 'Bachelorette budget', 'splits the bride’s share and tracks who’s paid', ['xlsx']),
         ('trip-expense-spreadsheet', 'Shared costs', 'type in who paid, and it says who pays whom', ['xlsx']),
         ('trip-planning-checklist', 'Checklist', '21 jobs, each with a date', ['xlsx', 'pdf']),
         ('group-trip-packing-list', 'Packing list', 'who brings what, and a page for your own bag', ['xlsx', 'pdf']),
         ('group-trip-agreement-template', 'Agreement', 'seven friendly rules, with gaps to fill in', ['docx', 'pdf']),
         ('solo-travel-packing-list', 'Solo packing list', 'one page, for when nobody else has a spare', ['pdf']),
         ('hiking-permit-dates-2027', '2027 hiking permit dates', 'draws and opening days for 14 places, month by month', ['pdf']),
         ('road-trip-bingo', 'Road trip bingo', '12 different cards, two to a page', ['pdf'])]
FILE_LIST = '<ul>' + ''.join(f'<li><strong>{n}:</strong> {d}. ' + ', '.join(f'<a href="../files/{f}.{x}"{"" if x == "pdf" else " download"}>{dict(xlsx="Excel and Google Sheets", docx="Word and Google Docs", pdf="PDF to print")[x]}</a>' for x in k) + '.</li>' for f, n, d, k in FILES) + '</ul>'

PAGES = [
('find-a-travel-buddy', 'How to Find a Travel Buddy (With a Free Post Writer)', 'How to find a travel buddy',
 'Where to look, what to ask first, and how to tell if you’ll travel well together.',
 'Need someone to travel with? Where to find a travel buddy, what to write, what to ask before you book, and what sharing saves you in 11 places.',
 'waterfall', '''
<p class="lead">The best travel buddy isn’t the person most like you. It’s someone who wants the same trip: same dates, similar budget, similar pace. Start there and the rest gets much easier.</p>
<h2>Settle your own plan first</h2>
<p>“Anyone want to travel somewhere?” rarely gets an answer. A real plan does. Before you look for company, write down:</p>
<ul><li><strong>Where and when.</strong> A region and a two-week window are enough.</li><li><strong>Your daily budget,</strong> including where you’d sleep.</li><li><strong>Your pace.</strong> Up at six for the trail, or a slow breakfast and one museum?</li><li><strong>What you won’t compromise on,</strong> such as your own room or no overnight buses.</li></ul>
<h2>Write your post</h2>
<p>Fill this in and copy the result. It says the things people need to know before they can say yes.</p>
''' + post('northern Spain', 'mid-May', '8 days', 'trains, small towns, a few day hikes', 'nightclubs or 5 a.m. starts') + '''
<h2>Two posts, one trip</h2>
<p>Which one would you answer?</p>
<ul><li>“Hi! Looking for a travel buddy for Portugal. I’m fun and easygoing. Message me!”</li><li>“Lisbon to Lagos by car, May 8 to 16. About 90 a day, own rooms. I want one long coast walk, a lot of grilled fish and no clubs. I drive. Looking for one or two people. Two of the nights aren’t booked yet, so there’s room for your ideas.”</li></ul>
<p>The second gets fewer replies, and they’re the right ones. Everybody says they’re easygoing. Nobody says it about grilled fish unless they mean it.</p>
<h2>What to say when you answer someone else’s</h2>
<p>Prove you’ve read it, say what matches, and ask one question they can answer in a line:</p>
<ul><li>“I’m free May 8 to 15, and 90 a day suits me. I’d love the coast walk. Which day were you thinking?”</li><li>“Your dates work for me, but I get up early. Would that drive you mad?”</li></ul>
<p>“Hey, still looking?” can’t be answered with anything except yes.</p>
<h2>Where to look</h2>
<ul><li><strong>Friends of friends.</strong> Post your actual dates. Someone usually knows someone.</li><li><strong>Clubs you already belong to.</strong> <a href="../find-a-hiking-buddy/">Hiking</a>, <a href="../find-a-dive-buddy/">diving</a>, climbing and language groups are full of people who travel for the same reason you do. Not in one? Here are <a href="../no-one-to-travel-with/#clubs">25 clubs in the US and UK that take trips together</a>.</li><li><strong>Hostels and day tours.</strong> Good for finding company once you’ve arrived. It’s especially easy in <a href="../travel-buddy-for-bali/">Bali</a> and <a href="../travel-buddy-for-costa-rica/">Costa Rica</a>.</li><li><strong>Online travel communities.</strong> Read the rules first, because many limit partner requests to one weekly thread.</li><li><strong>Travel buddy apps.</strong> We’ve <a href="../travel-buddy-apps/">compared twenty of them</a>. On <a href="../">Roamsquad</a> you look through travelers and open group trips, and you can only talk once both sides say yes.</li></ul>
''' + SAVED() + '''<h2>Seven questions to ask before you book</h2>
<ol><li>What does a perfect day on this trip look like?</li><li>What do you expect to spend per day?</li><li>Shared room, separate beds, or separate rooms?</li><li>How do you feel about splitting up for an afternoon?</li><li>Early starts or late nights?</li><li>What annoyed you about the last person you traveled with?</li><li>What happens if one of us has to cancel?</li></ol>
<p>The sixth tells you the most. Listen for how they talk about someone who isn’t there.</p>
<h2 id="shows">Travel shows in 2027, where you can meet people face to face</h2>
<p>Tour companies, guides and people planning trips, all in one hall for a weekend. London is the Adventure Travel Show. The rest are the Travel &amp; Adventure Show.</p>
<ul class="dates"><li><a href="https://www.adventureshow.com/" rel="noopener">London</a>: January 9 and 10</li><li><a href="https://travelshows.com/shows/washingtondc/" rel="noopener">Washington, DC</a>: January 16 and 17</li><li><a href="https://travelshows.com/shows/new-york/" rel="noopener">New York</a>: January 23 and 24</li><li><a href="https://travelshows.com/shows/phoenix/" rel="noopener">Phoenix</a>: January 30 and 31</li><li><a href="https://travelshows.com/shows/chicago/" rel="noopener">Chicago</a>: February 6 and 7</li><li><a href="https://travelshows.com/" rel="noopener">South Florida</a>: February 20 and 21</li><li><a href="https://travelshows.com/" rel="noopener">Bay Area</a>: February 27 and 28</li><li><a href="https://travelshows.com/shows/dallas/" rel="noopener">Dallas</a>: March 6 and 7</li><li><a href="https://travelshows.com/shows/denver/" rel="noopener">Denver</a>: March 13 and 14</li><li><a href="https://travelshows.com/shows/seattle/" rel="noopener">Seattle</a>: March 20 and 21</li><li><a href="https://travelshows.com/shows/los-angeles/" rel="noopener">Los Angeles</a>: April 3 and 4</li></ul>
<p>A day in Washington is $22 online, or $18 while the early price lasts, and under 18s get in free with an adult. Three things to do there: ask each tour stand which dates already have people coming on their own, go to the talk about the place you want to see, and say to whoever’s next to you, “Are you going too?”</p>
<h2>Try something small first</h2>
<p>Take the <a href="../travel-compatibility-quiz/">travel compatibility quiz</a> together. Have a video call, then share a day hike or a weekend if you live near each other. If you don’t, begin the trip with a few nights in a busy city, with separate rooms you can each cancel. Our <a href="../travel-buddy-safety/">travel buddy safety checklist</a> covers the rest.</p>
<h2>Travel buddy, travel companion or a guide?</h2>
<ul><li><strong>A travel buddy</strong> is another traveler. You each pay your own way and decide together. This guide is about them.</li><li><strong>A travel companion</strong> often means the same thing. It can also mean someone who’s paid to go with an older person, or with someone who needs help on the way. If that’s what you need, use a company that checks its staff, and ask about training and insurance.</li><li><strong>A guide</strong> knows the place and is paid for the day. For three hours in a big old city, that may be all the company you want.</li></ul>
<p>If somebody offers to pay for your whole trip, or wants you to pay for theirs, that’s a different arrangement with different expectations. Be sure you both mean the same thing, or say no.</p>
<h2>A calm timetable</h2>
<ol><li><strong>Three months before:</strong> post your dates and talk to two or three people.</li><li><strong>Ten weeks:</strong> have a video call with the best one or two.</li><li><strong>Two months:</strong> agree on the money, the rooms and what happens if one of you cancels. Then each book your own flight.</li><li><strong>One month:</strong> book the shared things you can still cancel.</li><li><strong>The week before:</strong> one more call. Swap emergency contacts, and send your plan to someone at home.</li></ol>
<h2>If nobody answers</h2>
<p>It’s usually the post, not you. Change one thing and try again:</p>
<ul><li><strong>Too vague.</strong> “Asia sometime this year” gives nobody anything to check against a calendar. Name a place and a month.</li><li><strong>Too fixed.</strong> If every night is already booked, there’s no room for another person. Say what’s still open.</li><li><strong>Too early or too late.</strong> A year ahead, people nod and forget. A week ahead, they can’t get the time off.</li><li><strong>One place only.</strong> Post it in two or three, and tell your friends to pass it on.</li><li><strong>Too big an ask.</strong> Offer three days of your trip instead of all ten. It’s much easier to say yes to a weekend.</li></ul>
<p>Still nobody? Book the part you’d happily do alone. A trip that’s definitely happening is easier to join. Here’s <a href="../no-one-to-travel-with/">how to go anyway</a>.</p>''',
 [('How do I find someone to travel with?', 'Decide your dates, region, budget and pace first, then share that plan with friends of friends, clubs, travel communities or a travel buddy app. A specific plan gets far more replies than a general one.'),
  ('How early should I start looking?', 'Two to three months before you leave gives you time to talk, meet or call, and still book at sensible prices.')]),

('group-trips-for-solo-travelers', 'Group Trips for Solo Travelers: How Many Come Alone?', 'Group trips for solo travelers',
 'Tour or shared trip? How to pick a group, and what to check before you say yes.',
 'Worried you’ll be the only one on your own? See what share of travelers come alone at 10 group trip companies, and what to check before you join.',
 'santorini', '''
<p class="lead">You can book your own flight and still have people to eat dinner with. Joining a group trip gives you company without having to talk your friends into the same two weeks off.</p>
<h2>Two kinds of group trip</h2>
<div class="cols"><div><h3>Organized tour</h3><p>A company sets the route, books everything and sends a guide. You pay more and decide less, and there’s someone to call when a bus breaks down.</p></div><div><h3>Traveler-led trip</h3><p>One person has a plan and some free spots. You share the costs and the decisions. It’s usually cheaper and more flexible, and it depends on the people.</p></div></div>
<p>If it’s your first time in a difficult destination, a tour can be worth the price. If you’re comfortable booking your own train, a traveler-led trip often feels more like traveling with friends. The rail routes in our <a href="../travel-buddy-for-europe/">Europe guide</a> suit one well, and a guide earns the money in the mountains of <a href="../travel-buddy-for-morocco/">Morocco</a>.</p>
<h2>What to check before you join</h2>
<ul><li><strong>Exact dates,</strong> and whether you can arrive late or leave early.</li><li><strong>How many people,</strong> and who is already going. Four to six is easy to seat, drive and agree with.</li><li><strong>What it costs,</strong> and what that includes. On a tour, ask about the <a href="../single-supplement/">single supplement</a>.</li><li><strong>Who decides</strong> when the group disagrees.</li><li><strong>How it’s booked.</strong> Be wary of anyone who wants the full amount sent to them before you’ve spoken.</li></ul>
<h2>Will you be the only one who came alone?</h2>
<p>Probably not. These 10 companies say how many of their travelers book by themselves, and at every one it’s half or more.</p><table><thead><tr><th scope="col">Company</th><th scope="col">Come alone</th><th scope="col">Ages</th><th scope="col">Group</th></tr></thead><tbody><tr><td><a href="https://www.weroad.com/" rel="noopener">WeRoad</a></td><td>95%</td><td>18 to 53</td><td>11 on average</td></tr><tr><td><a href="https://www.flashpack.com/us/group30to49/" rel="noopener">Flash Pack</a></td><td>90%</td><td>30 to 49, or 50 to 65</td><td>Not on that page</td></tr><tr><td><a href="https://www.ftlotravel.com/faqs" rel="noopener">FTLO Travel</a></td><td>80%</td><td>25 to 39</td><td>4 to 16, average 10</td></tr><tr><td><a href="https://www.topdeck.travel/solo-travel" rel="noopener">Topdeck</a></td><td>Over 70%</td><td>18 to 35</td><td>Up to 18</td></tr><tr><td><a href="https://under30experiences.com/faq" rel="noopener">Under30Experiences</a></td><td>Over 70%</td><td>Mostly 21 to 35</td><td>Not on that page</td></tr><tr><td><a href="https://www.trutravels.com/support/get-help" rel="noopener">TruTravels</a></td><td>65 to 75%</td><td>18 to 45</td><td>10 to 20</td></tr><tr><td><a href="https://www.efultimatebreak.com/about/what-we-do" rel="noopener">EF Ultimate Break</a></td><td>Over 60%</td><td>18 to 35</td><td>Not on that page</td></tr><tr><td><a href="https://www.exploreworldwide.com/experiences/holidays-for-solo-travellers" rel="noopener">Explore Worldwide</a></td><td>About 60%</td><td>Any adult</td><td>5 to 16, average 11</td></tr><tr><td><a href="https://www.contiki.com/en-us/travel-styles/solo-travel" rel="noopener">Contiki</a></td><td>57%</td><td>18 to 35</td><td>Not on that page</td></tr><tr><td><a href="https://www.intrepidtravel.com/us/solo-travel" rel="noopener">Intrepid</a></td><td>Over 50%</td><td>Any adult</td><td>Up to 14</td></tr></tbody></table>
<p>These are the companies’ own figures, read on January 1, 2027, and they’re averages. Companies with few solo travelers don’t usually say so, which makes this list look better than the whole market. One departure can be four couples and you. Before you pay, ask: “How many people are booked on my date, and how many of them are on their own?”</p>
<p>If you want to be sure, pick a trip where everyone’s alone. G Adventures has <a href="https://www.gadventures.com/solo-ish" rel="noopener">Solo-ish trips</a>, usually 12 to 16 people, and EF Go Ahead has <a href="https://www.goaheadtours.com/travel-styles/solo-travel-tours" rel="noopener">tours just for solo travelers</a>, with your own room included.</p>
<h2>Companies that find you a roommate</h2>
<p>These three pair up solo travelers who book alone, so you usually pay the shared price:</p>
<ul><li><strong><a href="https://www.contiki.com/en-us/travel-styles/solo-travel" rel="noopener">Contiki</a></strong>, for travelers of 18 to 35. It says it’ll match you with a roomie if you want one, or give you your own space for a little extra.</li><li><strong><a href="https://www.intrepidtravel.com/us/solo-travel" rel="noopener">Intrepid</a></strong> pairs solo travelers by the gender marker on their passports. Some nights, such as sleeper trains, homestays and camping, are shared by everyone. On most trips you can pay for your own room.</li><li><strong><a href="https://www.gadventures.com/faqs/" rel="noopener">G Adventures</a></strong> has you share a twin room with someone of the same sex, and offers a room of your own as an extra.</li></ul>
<p>From their own sites, December 2026. We don’t earn anything from these links. Others are in our <a href="../single-supplement/">single supplement table</a>, or <a href="../group-trips-in-your-30s-and-40s/">put in your age and see which of 19 companies take you</a>. Ask what happens if there’s nobody to pair you with. If your gender isn’t the one in your passport, write to them before you book.</p>
<h2>How to be the person everyone’s glad came</h2>
<ul><li>Say your limits early: money, food, sleep, heights.</li><li>Pay your share the day you owe it.</li><li>Take one job, such as finding dinner or reading the map.</li><li>Take an afternoon alone when you need one. Say so, and go.</li></ul>
<h2>Joining a trip on Roamsquad</h2>
<p>Each trip shows where it’s going, when, who’s on it and how many spots are left. Liking a trip sends the group a request, and you’re in when they like you back. Then you get the group chat and shared costs. Roamsquad is new, so if you don’t see your destination yet, <a href="../organize-a-group-trip/">post the trip yourself</a>. Need inspiration? Here’s <a href="../group-trip-ideas/">which trip suits which group</a>.</p>''',
 [('Can I join a group trip alone?', 'Yes. Ten companies we checked say at least half of their travelers come by themselves, from just over 50% at Intrepid to 95% at WeRoad. Check the group size, the dates, the cost and who is already going before you commit.'),
  ('Are group trips cheaper than traveling solo?', 'They can be, because rooms, cars and taxis are shared. Organized tours can cost more than doing it yourself, since you also pay for the planning and a guide.')]),

('organize-a-group-trip', 'How to Plan a Group Trip, and Who Gives Group Discounts', 'How to plan and organize a group trip',
 'Fill the spare seats, choose who comes, and keep everyone on the same plan.',
 f'How to plan a group trip step by step: dates, people, money. Plus how many people count as a group at {len(GROUP_SIZES)} airlines, trains, hotels and sights.',
 'mountains', '''
<p class="lead">Most group trips die in the group chat, somewhere between “we should totally do this” and picking a date. The fix is simple: one person decides the basics, then invites people into a plan that already exists. Fill this in and you’ve started.</p>''' + INVITE + '''
<h2>When to start</h2>
<p>For a week away with flights, this is comfortable:</p>
<ul><li><strong>5 months before:</strong> dates, place and rough cost. Send the invitation. This <a href="../trip-planning-checklist/">checklist</a> works out every date for you.</li><li><strong>4 months:</strong> answers are due. Count only the people who said yes. The same week, collect everyone’s share of the house, then book it.</li><li><strong>3 months:</strong> everyone buys their own flight and posts the details.</li><li><strong>1 month:</strong> book the one big thing and one good dinner.</li><li><strong>1 week:</strong> share arrival times, the room plan and the costs so far.</li></ul>
<p>A weekend nearby? Do the same steps in six weeks.</p>
<h2>1. Decide three things yourself</h2>
<p>Pick the dates, the region and a rough cost per person. Don’t put them to a vote. People can say yes or no to a plan, but few can help you invent one. Stuck for a place? Start with these <a href="../group-trip-ideas/">group trip ideas</a>. If the date is the hard part, offer three weekends with the <a href="../find-a-date-that-works-for-everyone/">date finder</a>. The <a href="../vacation-day-planner/">vacation day planner</a> shows which ones cost the fewest days off.</p>
<h2>2. Choose a group size</h2>
<p>Match it to what you’ll share. Five people fit in one car and around one table. Past eight, you need two of everything, and dinner takes an hour to order.</p>
<h2>3. Write the trip down</h2>
<p>A good invitation answers the questions people are too polite to ask: what it costs, where they’d sleep and who else is going. The writer at the top of this page covers them all.</p>
<p>The “what it isn’t” line does more work than it seems. Saying what a trip isn’t saves everyone a bad week. Then start the chat, and <a href="../group-trip-names/">give it a name</a>.</p>
<h2>4. Choose who comes</h2>
<p>Talk to each person before you say yes, and let anyone already going have a say. On <a href="../">Roamsquad</a>, nobody joins your trip until you like them back, and you can ask everyone on board to approve new people.</p>
<h2>5. Get commitment before you book</h2>
<ul><li>Set a date by which people are in or out.</li><li>Book things that can be canceled for as long as you can.</li><li>Have each person buy their own flight. It’s the clearest yes there is.</li><li>Write the promises down in a <a href="../group-trip-agreement/">one-page trip agreement</a>.</li><li>Agree now what happens to someone’s share <a href="../friend-canceled-trip/">if they drop out</a>.</li></ul>
<h2>6. Book as a group only when it’s cheaper</h2>
<ul><li><strong>Flights for a few people.</strong> Check the price for one seat before you search for six. An airline may have only two seats left at the lowest fare, and then quote everybody the higher one. In a <a href="https://www.consumerreports.org/air-travel/get-cheapest-airfares-when-booking-flights-for-several-people" rel="noopener">Consumer Reports test</a>, the price per person was higher for the group in nine of 16 searches. Sometimes one is dearer, so look at both.</li><li><strong>Flights for ten or more.</strong> That’s when airlines count you as a group. <a href="https://www.delta.com/us/en/special-circumstances/group-travel" rel="noopener">Delta</a> takes a fee and a deposit, and you lose the deposit if you drop below ten. Only do this when ten people have paid you.</li><li><strong>Trains in the US.</strong> Amtrak’s <a href="https://www.amtrak.com/sharefares" rel="noopener">Share Fares</a> cut the price for three to eight people on one booking: about 15% off in total for three, 25% for four, 37% for five and up to 60% for eight. Some routes and sleeper rooms aren’t included, and you book a couple of days ahead.</li><li><strong>Hotels.</strong> Ten rooms is usually where a group rate starts. For fewer, call the hotel and ask anyway.</li></ul>
<h3>How many people count as a group?</h3>
<p>Put in your number and see who’ll treat you as one.</p>''' + GROUP_SIZE_TABLE + '''
<h2>7. Plan less than you want to</h2>
<p>One fixed thing a day is plenty: a ferry, a booking, a hike. Leave the rest open, and make it normal to split up. Track shared spending from the first day with our <a href="../split-trip-costs/">trip cost splitter</a>.</p>
<h2>Free files to download</h2>
<p>No sign-up and no email. Put one in Google Drive and share it with the group, or print it.</p>''' + FILE_LIST,
 [('How many people do you need for a group discount?', 'Ten, for most airlines, hotels and long-distance trains. Some trains start much lower: Amtrak’s Share Fares and Britain’s GroupSave both start at three people, and Deutsche Bahn’s group fare starts at six.'),
  ('How do I find people to join my trip?', 'Write a specific post with dates, route, cost per person and the kind of trip it is, then share it with friends of friends, clubs and travel apps where people are looking for trips.'),
  ('Is it cheaper to book flights as a group?', 'Not always. Airlines treat ten or more people as a group, and a small group can be quoted a higher fare if only a few cheap seats are left. Search for one person first and compare.'),
  ('What is a good size for a group trip?', 'Four to six people works well for most trips. They fit in one car and one rental, and can still agree on dinner.')]),

('split-trip-costs', 'Trip Cost Splitter: Split Group Travel Costs, No Sign-Up', 'Split trip costs without the awkward part',
 'A free calculator that works out who pays whom, plus rules that prevent arguments.',
 'Free trip cost splitter. Add who paid for what and see who owes whom, couples and families included. Use it here or as a spreadsheet for Excel and Google Sheets.',
 'canal', '<p class="lead">Add the people and what each of them paid. You’ll see who pays whom to make everyone even. Leave people out of the costs they weren’t part of. It’s saved in this browser. If you send the list as a link, it travels inside the link, and we don’t keep a copy.</p>' + SPLITTER + '''
<p><strong>Rather use a spreadsheet?</strong> <a href="../files/trip-expense-spreadsheet.xlsx" download>Download it for Excel and Google Sheets</a>. Up to eight people type in what they paid, and the second page says who pays whom. In Google Sheets, upload it to Drive and share it, so everyone can add their own costs.</p>
<h2>Agree on this before you leave</h2>
<ul><li><strong>What’s shared.</strong> Usually rooms, cars, fuel, taxis and groceries.</li><li><strong>What isn’t.</strong> Usually flights, drinks, souvenirs and tours only some people take.</li><li><strong>When you settle up.</strong> Halfway and on the last day works better than “later”.</li></ul>
<h2>When an even split isn’t fair</h2>
<p>Splitting everything equally is quick, and fine when people spend alike. Change it when they don’t:</p>
<ul><li><strong>Rooms:</strong> whoever takes the big room or a single pays more.</li><li><strong>Couples and families:</strong> write “Dan and Eve (2)” and they pay two parts of every cost, on one bill. If a cost goes by the room, open “For everyone” under it and tick “Count a couple or family as one”. With children along, see <a href="../vacation-with-another-family/">how two families can split a house and food</a>.</li><li><strong>Drinks:</strong> put them on a separate bill, so non-drinkers don’t subsidize the wine.</li><li><strong>Late arrivals:</strong> charge by the night.</li><li><strong>The boat trip two people skipped:</strong> open “For everyone” under that cost and untick them.</li></ul>
<h2>When someone pays you back during the trip</h2>
<p>Press “Someone paid back”, choose who gave the money to whom, and put in the amount. It changes who owes whom, and the trip total stays the same. If you got a refund, lower the original cost to what was really paid.</p>
''' + PAYBACK_TABLE + '''<h2>Should whoever earns more pay more?</h2>
<p>Only if everyone agrees before booking. One kind way is to split just the house by income and keep food and tickets equal. On a 1,200 house, people earning 3,000, 2,000 and 1,000 a month would pay 600, 400 and 200.</p>
<h2>Paying in another currency</h2>
<p>Record what actually left your bank account in your own currency, fees included. It avoids arguing about which day’s exchange rate to use.</p>
<h2>A calculator or an app?</h2>
<ul><li><strong>Use this page</strong> when one person is keeping track, and nobody wants to install anything. There’s no account, no ads and no limit on costs per day. It won’t remind anyone to pay.</li><li><strong>Use Tricount or Splitwise</strong> when everyone wants to add their own costs as they go. <a href="https://tricount.com/comparisons/tricount-vs-splitwise" rel="noopener">Tricount</a> says it has no daily limit. Splitwise sells <a href="https://www.splitwise.com/pro" rel="noopener">unlimited daily expenses</a> and receipt scanning as part of its paid plan.</li><li><strong>Use a sheet of paper</strong> if there are three of you and it’s a weekend.</li></ul>
<p>What matters is that it’s written down the same day. People don’t argue about money nearly as much as they argue about who remembers what.</p>
<h2>Tracking a whole trip</h2>
<p>You can send the list back and forth as a link, but everyone who opens it gets their own copy, so let one person keep the real one. In <a href="../">Roamsquad</a>, each trip has a shared costs tab where everyone adds what they paid to the same list, chooses who it was for and sees the balance.</p>''',
 [('Is there a free trip expense spreadsheet?', 'Yes. Ours opens in Excel and Google Sheets with no sign-up. Type in who paid for what, leave people out of costs they weren’t part of, and a second page works out who pays whom. It’s set up for eight people and 40 costs.'),
  ('How do you split costs fairly on a group trip?', 'Agree what is shared before you go, record each shared cost when it happens, divide it between the people who used it, and settle up at least once before the last day.'),
  ('Is there a free Splitwise alternative with no sign-up?', 'Yes. This page splits a whole trip’s costs without an account, an app or a daily limit. It suits one person keeping the list. If everyone needs to add costs from their own phone, use an app such as Tricount.'),
  ('How do you split a cost only some people shared?', 'Divide it only between the people who took part, then add it to everything else before you settle up. In the calculator on this page, untick anyone who wasn’t part of that cost.'),
  ('What is the cheapest way to pay a friend back after a trip?', 'In the US, Venmo and Cash App charge nothing to send from your balance or a debit card, and Zelle is usually free. Sending by credit card costs 3% on Venmo and Cash App. Moving the money to a bank right away can cost extra, and waiting one to three business days is free.'),
  ('Should couples pay double on a group trip?', 'For food, tickets and transport, count a couple as two people. For accommodation, it is common to charge by the room. In the calculator on this page, write the couple as one name with a 2, such as “Dan and Eve (2)”. Then choose for each cost whether they count as two people or as one.')]),

('travel-buddy-safety', 'Is It Safe to Travel With Someone You Met Online?', 'Traveling with someone you met online',
 'A checklist, reasons to walk away, and a note to leave with someone at home.',
 'Is it safe to travel with someone you met online? A checklist for before you meet and on the trip, warning signs, and a note to leave with someone at home.',
 'lake', '''
<p class="lead">Plenty of good trips start with <a href="../travel-with-strangers/">a message from a stranger</a>. No app or checklist can promise that a person is safe, so set the trip up so that you can always leave.</p>
<h2>Before you agree to anything</h2>
<ul><li><strong>Have a video call.</strong> Canada’s official travel advice also suggests <a href="https://travel.gc.ca/travelling/health-safety/dating" rel="noopener">looking someone up and checking their photos</a> before you meet. It’s written for dating, and it fits here too.</li><li><strong>Ask ordinary questions.</strong> Work, home town, past trips. You’re listening for answers that change.</li><li><strong>Keep money separate.</strong> Pay hotels and airlines directly. Don’t send money to someone you haven’t met.</li><li><strong>Keep your documents to yourself.</strong> Nobody needs a photo of your passport to plan a trip with you.</li></ul>
<h2>What to say on the video call</h2>
<p>Fifteen minutes is plenty. You’re not interviewing them. You’re finding out whether they’re the person in the photos and whether the trip in their head is the trip in yours.</p>
<ul><li>“What made you pick these dates?”</li><li>“Tell me about a trip that went wrong. What did you do?”</li><li>“I’m booking my own room for the first few nights. Is that okay with you?”</li><li>“My sister gets a copy of the plan. Who’s getting yours?”</li></ul>
<p>The last two are the important ones. A good travel buddy says “of course”, or is relieved that you brought it up. Someone who sulks has told you something for free.</p>
<h2>When it’s a scam and not a trip</h2>
<ul><li>They’re charming, and always about to have a working camera.</li><li>They’ve found a great deal, and only need your half today, by bank transfer, gift card or crypto.</li><li>There’s an emergency just before you meet: a stolen wallet, a hospital, a customs fee.</li><li>They want to move to another app in the first few messages.</li><li>They ask you to carry something for them. Never do. Not a gift, not medicine, not a bag.</li></ul>
<p>Stop answering, keep the messages, and report the profile. Then:</p>
<ul><li><strong>Check the photo.</strong> Do a reverse image search. If the same face has another name, that’s your answer.</li><li><strong>If you’ve paid,</strong> call your bank, or the gift card, transfer or crypto company, right away. Say you paid a scammer and ask for the money back.</li><li><strong>Report it.</strong> In the US, that’s ReportFraud.ftc.gov. The <a href="https://consumer.ftc.gov/articles/what-know-about-romance-scams" rel="noopener">Federal Trade Commission</a> explains all of this.</li></ul>
<h2>The first day</h2>
<ul><li>Meet somewhere public, in daylight.</li><li>Get there and back on your own.</li><li>Book your own room, at least for the first nights.</li><li>Tell someone at home who you’re meeting, where you’re staying and when you’ll check in. The note below does it in a minute.</li></ul>
<h2>Leave this with someone at home</h2>''' + HOME_NOTE + '''
<h2>During the trip</h2>
<ul><li>Carry your own passport, bank card, phone and enough money for one night and a ticket out.</li><li>Share your live location with someone you trust.</li><li>Watch your own drink, and know how you’re getting back.</li><li>Save the local emergency number. In the European Union it’s 112.</li></ul>
<h2>If it isn’t dangerous, just wrong</h2>
<p>Most trips that don’t work out are boring, not frightening. You don’t like how they talk to waiters. They want to be together every minute. You’re allowed to stop.</p>
<ul><li>“I’m going to do my own thing from here. I’ve paid my half of tonight.”</li><li>“I’ve realized I travel better alone. No hard feelings.”</li></ul>
<p>Say it in a public place, during the day, with your bag already packed and your next bed booked. It’s why you kept your own room and your own ticket.</p>
<h2>Reasons to walk away</h2>
<ul><li>They avoid a video call, or their story keeps changing.</li><li>They push you to share a room, pay early or decide right now.</li><li>They get angry when you say no to something small.</li><li>They want you to stop telling people at home where you are.</li></ul>
<p>You don’t need proof or a polite reason. Leave first and explain later, or don’t explain. If you’re in danger, call the local emergency number.</p>
<h2>What Roamsquad does, and what it can’t</h2>
<p>You can only chat once both sides have said yes. You can block or report someone from any card or chat, and blocking removes them from your matches and trips. Reports are reviewed within 24 hours. Roamsquad doesn’t run background checks, so please use this list every time.</p>''',
 [('Is it safe to travel with someone you met online?', 'It carries real risk, and nobody can guarantee a stranger is safe. You lower the risk by having a video call first, meeting in public, booking your own room, keeping your own money and documents, and telling someone at home your plans.'),
  ('Should I share a room with a travel buddy I just met?', 'Not at first. Book separate rooms for at least the first nights, so either of you can leave easily.')]),
]

MARK = '<svg width="36" height="36" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="50" fill="#235377"/><rect x="44" y="26" width="12" height="9" rx="3" fill="#fff"/><rect x="33" y="33" width="34" height="37" rx="8" fill="#5FE3F2"/><g transform="translate(50 51.500) rotate(42) scale(1.180) translate(-12 -12)"><path d="M21 16v-2l-8-5V3.500a1.500 1.500 0 0 0-3 0V9l-8 5v2l8-2.500V19l-2 1.500V22l3.500-1 3.500 1v-1.500L13 19v-5.500z" fill="#16304F"/></g></svg>'

# What each guide asks its reader to do: the line above the button, and the button.
ACTIONS = {
    'find-a-travel-buddy': ('Looking for someone to go with? See who else is planning a trip.', 'Find a travel buddy free'),
    'group-trips-for-solo-travelers': ('Tell travelers where you want to go, and join a group that likes you back.', 'Find a group trip free'),
    'organize-a-group-trip': ('Already have dates? Post the trip and choose who joins.', 'Post your trip free'),
    'split-trip-costs': ('Keep the whole trip’s costs, chat and people in one place.', 'Start a trip free'),
    'travel-buddy-safety': ('On Roamsquad, nobody can message you until you’ve both said yes.', 'Create a free profile'),
}

PAGES += [g[:8] for g in MORE + SHAREABLE + PLANNING + FUN + PLAY + COMPANY + CREW + COUNTRY]
# Which picture each guide uses, where it isn't the one written with the guide. scenes.py draws them.
PICTURE = {
    'group-trip-itinerary-template': 'table', 'group-trip-budget-template': 'boat', 'group-trip-packing-list': 'camp', 'group-trips-in-your-30s-and-40s': 'boat',
    'travel-with-strangers': 'dunes', 'make-friends-while-traveling': 'city', 'travel-buddy-for-japan': 'train', 'travel-buddy-for-portugal': 'beach',
    'road-trip-gas-split-calculator': 'road', 'group-trip-names': 'festival', 'travel-buddy-apps': 'city', 'trip-planning-checklist': 'table', 'room-split-calculator': 'santorini',
    'group-trip-survey-questions': 'dunes', 'how-to-travel-with-friends': 'beach', 'friend-canceled-trip': 'train', 'travel-buddy-for-vietnam': 'boat', 'travel-buddy-for-bali': 'beach',
    'trip-countdown': 'plane', 'road-trip-questions': 'road', 'would-you-rather-travel-questions': 'dunes', 'group-trip-ideas': 'camp', 'single-supplement': 'boat', 'solo-travel-over-50': 'train',
    'ski-trip-with-friends': 'snow', 'travel-buddy-for-europe': 'train', 'road-trip-games': 'road', 'travel-bucket-list': 'dunes', 'group-trip-role-quiz': 'beach', 'group-trip-agreement': 'table',
}
PAGES = [p[:5] + (PICTURE.get(p[0], p[5]),) + tuple(p[6:]) for p in PAGES]
ACTIONS.update({g[0]: g[8] for g in MORE + SHAREABLE + PLANNING + FUN + PLAY + COMPANY + CREW + COUNTRY})

# How the list of all guides is grouped, and which guides point to one another.
GROUPS = [
    ('Find people to travel with', ['find-a-travel-buddy', 'no-one-to-travel-with', 'travel-buddy-apps', 'travel-compatibility-quiz', 'group-trips-for-solo-travelers', 'travel-with-strangers', 'travel-buddy-safety', 'group-trips-in-your-30s-and-40s', 'solo-travel-groups-for-women', 'solo-travel-over-50']),
    ('Trips for your kind of group', ['girls-trip-ideas', 'guys-trip-ideas', 'birthday-trip-ideas', 'bachelorette-trip-planning', 'vacation-with-another-family']),
    ('Company for one kind of trip', ['road-trip-buddy', 'find-a-hiking-buddy', 'find-a-backpacking-buddy', 'festival-buddy', 'cruise-buddy', 'find-a-dive-buddy', 'ski-trip-with-friends']),
    ('Free tools for planning together', ['find-a-date-that-works-for-everyone', 'group-trip-itinerary-template', 'group-trip-budget-template', 'split-trip-costs', 'room-split-calculator', 'road-trip-gas-split-calculator', 'trip-planning-checklist', 'group-trip-packing-list', 'group-trip-survey-questions', 'group-trip-agreement', 'trip-countdown']),
    ('For the car and the group chat', ['group-trip-role-quiz', 'road-trip-questions', 'road-trip-games', 'would-you-rather-travel-questions', 'group-trip-names', 'travel-captions', 'group-trip-ideas', 'travel-bucket-list']),
    ('Going solo, going together', ['first-solo-trip', 'make-friends-while-traveling', 'organize-a-group-trip', 'how-to-travel-with-friends', 'friend-canceled-trip', 'single-supplement', 'flying-alone-first-time', 'solo-travel-packing-list', 'solo-travel-tips', 'hostel-etiquette', 'solo-spring-break']),
    ('Where to go', ['travel-buddy-for-europe', 'travel-buddy-for-japan', 'travel-buddy-for-thailand', 'travel-buddy-for-vietnam', 'travel-buddy-for-bali', 'travel-buddy-for-portugal', 'travel-buddy-for-iceland', 'travel-buddy-for-greece', 'travel-buddy-for-morocco', 'travel-buddy-for-costa-rica', 'travel-buddy-for-new-zealand']),
]
FEATURED = ['travel-compatibility-quiz', 'find-a-travel-buddy', 'group-trips-for-solo-travelers', 'group-trip-itinerary-template']
# Tools other websites may show on their own pages, and how tall each needs to be.
EMBED = {'solo-spring-break': 1000, 'solo-travel-statistics': 740, 'bachelor-party-cost-calculator': 1100, 'hiking-permit-lottery-dates': 1380, 'vacation-day-planner': 1200, 'amtrak-group-discount-calculator': 730, 'share-a-us-national-park-pass': 790, 'hiking-time-calculator': 920, 'split-rental-by-nights': 1200, 'find-a-date-that-works-for-everyone': 1000, 'split-trip-costs': 1230, 'group-trip-budget-template': 1180, 'road-trip-gas-split-calculator': 1040, 'room-split-calculator': 1180, 'trip-planning-checklist': 900, 'travel-compatibility-quiz': 900,
    'ski-trip-with-friends': 1090, 'bachelorette-trip-planning': 1060, 'friend-canceled-trip': 590, 'single-supplement': 570, 'cruise-buddy': 550, 'flying-alone-first-time': 600,
    'state-park-reservation-dates': 900, 'parks-canada-reservation-dates': 900, 'beach-rules-by-town': 880, 'group-trip-meal-planner': 1000, 'split-costs-couples-and-singles': 860, 'family-reunion-trip-planner': 900, 'schengen-90-day-calculator': 1100,
    'random-trip-picker': 720, 'vacation-house-room-draw': 850, 'airbnb-or-hotel-for-a-group': 1280, 'rental-car-size-calculator': 1020, 'split-taxi-fare': 1140, 'where-should-we-go-quiz': 1340}
for n, p in enumerate(PAGES):
    if p[0] in STARTERS:
        first, second, rest = p[6].split('<h2>', 2)
        section = 'Write your post</h2>\n<p>Change anything, then copy it to wherever you’re asking: a group chat, a forum or <a href="../">Roamsquad</a>.' + ALSO.get(p[0], '') + '</p>' + post(*STARTERS[p[0]]) + '\n'
        PAGES[n] = p[:6] + ('<h2>'.join([first, second, section, rest]),) + p[7:]
# Guides whose day has come.
due = [x for x in LATER if x['day'] <= TODAY or os.environ.get('SHOW_LATER')]
SCHOOLS = 'school-spring-break-dates'
if any(x['guide'][0] == SCHOOLS for x in due):
    PAGES = [p[:6] + (p[6].replace(districts.TABLE, districts.SHORT),) + p[7:] if p[0] == 'vacation-with-another-family' else p for p in PAGES]
else: SCHOOLS = 'vacation-with-another-family'
for x in due:
    slug = x['guide'][0]
    PAGES.append(x['guide'][:8]); ACTIONS[slug] = x['guide'][8]
    next(g for h, g in GROUPS if h == x['group']).append(slug)
for n, p in enumerate(PAGES):
    PAGES[n] = p[:6] + (p[6] + ''.join('\n<p>' + x['mention'][p[0]] + '</p>' for x in due if p[0] in x['mention']),) + p[7:]
BY_SLUG = {p[0]: p for p in PAGES}
NEXT.update({x['guide'][0]: [n for n in x['next']] for x in due})
assert all(n in BY_SLUG for v in NEXT.values() for n in v), 'a guide points to one that is not out yet'

# When each guide was first published and last really changed, kept in dates.json.
DATES = pathlib.Path(__file__).with_name('dates.json')
seen = json.loads(DATES.read_text()) if DATES.exists() else {}
for p in PAGES:
    mark = hashlib.sha256(repr((p[1], p[2], p[4], p[6], p[7])).encode()).hexdigest()[:16]
    old = seen.get(p[0])
    if not old: seen[p[0]] = {'published': TODAY, 'changed': TODAY, 'mark': mark}
    elif old['mark'] != mark: old.update(changed=TODAY, mark=mark)
DATES.write_text(json.dumps(seen, indent=1, sort_keys=True) + '\n')
LATEST = max(v['changed'] for v in seen.values())
assert sorted(BY_SLUG) == sorted(x for _, g in GROUPS for x in g), 'every guide belongs to one group'

# Links people need at this time of year: guide, short name, last day worth showing. Shown once the guide is out.
SEASON = [('vacation-day-planner', 'Plan your 2027 days off', '2027-02-28'), ('hiking-permit-lottery-dates', 'Hiking permit draws', '2027-04-20'), ('solo-spring-break', 'Spring break dates', '2027-03-28'), ('national-park-reservation-dates', 'Park booking days', '2027-06-15'), ('ski-trip-with-friends', 'Quiet ski weeks', '2027-03-31'), ('festival-buddy', 'Festival dates', '2027-08-31'), ('share-a-us-national-park-pass', 'Share a park pass', '2027-09-30'), ('find-an-eclipse-buddy', 'The August eclipse', '2027-08-01')]
def season(up):
    return ''.join(f'<a href="{up}{slug}/">{name}</a>' for slug, name, last in SEASON if slug in BY_SLUG and TODAY <= last)

def card(slug, up):
    p = BY_SLUG[slug]
    return f'<a class="g" href="{up}{slug}/"><img src="{up}img/small/{p[5]}.jpg" alt="" loading="lazy" width="400" height="260"><b>{p[2]}</b><span>{p[3]}</span></a>'

offered = [x for picks in NEXT.values() for x in picks]
assert sorted(NEXT) == sorted(BY_SLUG), 'every guide needs its own four in next_guides.py'
assert all(len(set(v)) == 4 and k not in v for k, v in NEXT.items()), 'four different guides each'
late = {x['guide'][0] for x in LATER}
assert all(offered.count(x) >= 3 for x in BY_SLUG if x not in late), [x for x in BY_SLUG if offered.count(x) < 3]
assert all(len(x['mention']) >= 3 for x in LATER), 'a new guide is mentioned in three older ones'

# site.js turns data-store links into App Store links once the app is out, so until then no page mentions a download.
def button(text, web=''):
    return f'<a class="btn" data-go data-store="Get the free iPhone app"{web} href="../app/">{text}</a>'

# Phones get their own header photo, cut and shrunk into docs/img/phone. A new photo needs one there and one in docs/img/small.
TINT = 'linear-gradient(rgba(10,27,46,.5),rgba(10,27,46,.82))'

# The sign-up box goes after the first section, or after the one that follows a tool. Where a long table would push it
# far down, it goes straight after the tool instead, or after the first section if the tool is low on the page too.
def ask_at(body):
    words = lambda end: len(re.sub(r'<(script|style|option)\b.*?</\1>|<[^>]+>', '', body[:end], flags=re.S).split())
    second = lambda start: body.index('<h2>', body.index('<h2>', start) + 4)
    if '</form>' not in body: return second(0)
    tool = body.index('</form>')
    cut, after = second(tool), body.index('<h2>', tool)
    # Under 100 words means the page is a list of questions or captions, and that list is what people came for.
    if words(cut) <= 400 or words(after) < 100: return cut
    return after if words(after) <= 450 else second(0)

# Lists people can download. Google's dataset search reads these.
DATASETS = {
    'solo-spring-break': (f'Spring break 2027 dates for {len(COLLEGES)} US colleges', f'The week and dates of spring break 2027 at {len(COLLEGES)} US colleges and universities, each with a link to the college’s own academic calendar.', 'data/spring-break-2027-colleges.csv'),
    SCHOOLS: (f'Spring break 2027 dates for {len(DISTRICTS)} school districts', f'First and last weekday of spring break or March break 2027 for {len(DISTRICTS)} school districts and provinces in the US and Canada, each with a link to the official calendar.', 'data/spring-break-2027-school-districts.csv'),
}
def sheet(file, head, rows):
    import csv
    (DOCS / 'data').mkdir(exist_ok=True)
    with open(DOCS / file, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(head); w.writerows([html.unescape(str(c)) for c in r] for r in rows)
sheet(DATASETS['solo-spring-break'][2], ['College', 'Week of', 'Dates (March unless it says otherwise)', 'Official calendar'], [(n, f'2027-03-{w:02}', d, u) for n, w, d, u in sorted(COLLEGES)])
sheet(DATASETS[SCHOOLS][2], ['School district or province', 'City', 'State or province', 'First weekday off', 'Last weekday off', 'Also off', 'Official calendar'], DISTRICTS)

def page(p):
    slug, title, h1, _, desc, photo, body, faq = p
    body, shot = pictured(body)
    url = f'{SITE}{slug}/'
    e = html.escape
    data = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Article', 'headline': h1, 'description': desc, 'image': [f'{SITE}img/{photo}.jpg', shot] if shot else f'{SITE}img/{photo}.jpg', 'datePublished': seen[slug]['published'], 'dateModified': seen[slug]['changed'],
         'mainEntityOfPage': url, 'author': {'@type': 'Organization', 'name': 'Roamsquad', 'url': SITE + 'about/'}, 'publisher': {'@type': 'Organization', 'name': 'Flash Education LLC'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Roamsquad', 'item': SITE}, {'@type': 'ListItem', 'position': 2, 'name': h1, 'item': url}]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]}
    if 'id="tool"' in body:
        data['@graph'].append({'@type': 'WebApplication', 'name': h1, 'description': desc, 'url': url, 'applicationCategory': 'TravelApplication', 'operatingSystem': 'Any', 'browserRequirements': 'Requires JavaScript', 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}})
    if slug in DATASETS:
        name, about_it, file = DATASETS[slug]
        data['@graph'].append({'@type': 'Dataset', 'name': name, 'description': about_it, 'url': url, 'isAccessibleForFree': True, 'temporalCoverage': '2027-02-15/2027-04-30', 'dateModified': seen[slug]['changed'], 'creator': {'@type': 'Organization', 'name': 'Roamsquad', 'url': SITE}, 'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': SITE + file}]})
    ld = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    ask, go = ACTIONS[slug]
    if slug in EMBED:
        code = e(f'<iframe src="{url}?embed" title="{h1}" width="100%" height="{EMBED[slug]}" style="border:0" loading="lazy"></iframe>')
        body += f'<details class="embed-code"><summary>Put this on your own website</summary><p>It’s free to use. Copy this into your page:</p><textarea readonly rows="5" aria-label="Code to copy" onfocus="this.select()">{code}</textarea></details>'
    # Most people land here from a search and have never heard of us, so the box says what Roamsquad is.
    both = '' if 'both said yes' in ask or 'both say yes' in ask else ' You only talk once you’ve both said yes.'
    what = f'Roamsquad matches travelers with each other and with group trips. It’s free, works in your browser, and is for 18 and over.{both}'
    prompt = f'<aside class="ask"><p><strong>{ask}</strong><small>{what}</small></p>{button(go)}</aside>'
    cut = ask_at(body)
    body = body[:cut] + prompt + body[cut:]
    others = ''.join(card(o, '../') for o in NEXT[slug])
    qs = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | Roamsquad</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#0A1B2E">
<link rel="canonical" href="{url}">
<link rel="icon" href="../icon-96.png" sizes="96x96" type="image/png">
<link rel="icon" href="../icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="../apple-touch-icon.png">
<script>if(/[?&]embed/.test(location.search))document.documentElement.className='embed'</script><link rel="preload" as="image" href="../img/{photo}.jpg" media="(min-width:601px)" fetchpriority="high"><link rel="preload" as="image" href="../img/phone/{photo}.jpg" media="(max-width:600px)" fetchpriority="high"><link rel="alternate" type="application/rss+xml" title="Roamsquad travel guides" href="../feed.xml"><link rel="stylesheet" href="../guide.css">
<style>.top{{background-image:{TINT},url(../img/{photo}.jpg)}}@media(max-width:600px){{.top{{background-image:{TINT},url(../img/phone/{photo}.jpg)}}}}</style>
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}img/share/{slug}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:site_name" content="Roamsquad">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header><nav aria-label="Main"><a class="logo" href="../">{MARK}Roamsquad</a><a class="wide" href="../guides/">Travel guides</a><a class="btn" data-go data-store="Get the app" href="../app/">Sign up free</a></nav></header>
<main>
<div class="top"><h1>{h1}</h1></div>
<article>{body}
<h2>Common questions</h2>{qs}
<div class="share" data-share><span>Share this</span><button type="button" data-native hidden>Share</button><a data-to="https://wa.me/?text=%t%20%u">WhatsApp</a><a data-to="https://www.facebook.com/sharer/sharer.php?u=%u">Facebook</a><a data-to="https://www.pinterest.com/pin/create/button/?url=%u&amp;media={quote(SITE, safe="")}img%2Fpins%2F{slug}.jpg&amp;description=%t">Pinterest</a><a data-to="https://x.com/intent/tweet?text=%t&amp;url=%u">X</a><a data-to="mailto:?subject=%t&amp;body=%u">Email</a><button type="button" data-copy>Copy link</button><span role="status"></span></div></article>
<section class="cta"><div><h2>Find your people, then go</h2><p>Roamsquad is a free app for meeting travel buddies and joining group trips. For travelers 18 and over.</p>
<p class="acts">{button(go, " data-web")}<span data-soon>Works in your browser. iPhone app coming soon.</span></p></div></section>
<section class="more"><h2>More travel guides</h2><div class="gs">{others}</div><p class="all"><a href="../guides/">See all travel guides</a></p></section>
</main>
<div class="stick">{button(go)}</div>
<p class="by"><a href="{url}" target="_blank" rel="noopener">Free tool by Roamsquad</a></p><footer><span>© {TODAY[:4]} Flash Education LLC</span><a href="../">Home</a><a href="../about/">About</a><a href="../privacy.html">Privacy Policy</a><a href="../terms.html">Terms of Service</a><p>Photo credits are on the <a href="../">home page</a>.</p></footer>
<script src="../site.js"></script>
</body>
</html>
'''

for p in PAGES:
    d = DOCS / p[0]
    d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(page(p))

# Straight to the tables inside guides, for people who only want one fact.
LOOKUPS = [('ski-trip-with-friends/#buddy', 'How do I find someone to ski with?'), ('solo-travel-over-50/#company', 'Where can I find a travel companion over 50?'), ('cruise-buddy/#music', 'Which music cruises will find me a cabinmate?'), ('no-one-to-travel-with/#clubs', 'Is there a club near me that takes trips together?'), ('find-a-travel-buddy/#shows', 'When is the travel show in my city?'), ('ski-trip-with-friends/#friends', 'Does my friend’s ski pass get me a discount?'), ('solo-spring-break/#checkin', 'Which spring break hotels take you at 18?'), (f'{SCHOOLS}/#schools', 'When is spring break at our schools?'), ('find-a-travel-buddy/#saved', 'What does a travel buddy save me?'), ('split-trip-costs/#payback', 'What does it cost to pay a friend back?'), ('solo-travel-packing-list/#bagbox', 'Does my bag fit this airline?'), ('flying-alone-first-time/#young', 'How old do you have to be to fly alone?'), ('vacation-with-another-family/#kidbox', 'Where do children go free?'), ('group-trip-ideas/#bighouse', 'Where can we all stay together?'), ('birthday-trip-ideas/#treats', 'What’s free on my birthday?'), ('organize-a-group-trip/#sizes', 'How many people get a group discount?'), ('solo-travel-over-50/#perks', 'Which discounts start at my age?'), ('single-supplement/', 'What does your own room cost on a tour?'), ('cruise-buddy/', 'Which cruise lines have solo cabins?'), ('group-trips-in-your-30s-and-40s/#agebox', 'Which group tours take my age?'), ('solo-travel-groups-for-women/', 'Who runs trips only for women?'), ('road-trip-buddy/#rental', 'What does a second driver cost?'), ('bachelorette-trip-planning/#henbox', 'What does a bachelorette cost?'), ('find-a-dive-buddy/#divebox', 'Where can I dive on my own?'), ('guys-trip-ideas/#gamebox', 'When are the big sports weekends?'), ('group-trip-budget-template/#citytax', 'How much is the hotel tax?'), ('friend-canceled-trip/#swapbox', 'Can someone else use their ticket?'), ('find-a-backpacking-buddy/#hopbox', 'Which backpacker bus or group?'), ('make-friends-while-traveling/#joinbox', 'What can I join by myself tonight?'), ('find-a-hiking-buddy/#clubs', 'Is there a hiking club near me?'), ('festival-buddy/#pick', 'When are the 2027 festivals?'), ('ski-trip-with-friends/#weeks', 'Which ski weeks are quiet?'), ('solo-spring-break/', 'When is my college’s spring break?'), ('hostel-etiquette/', 'Which hostel chain suits me?'), ('find-a-dive-buddy/#nofly', 'How long after diving can I fly?')]

# The page listing every guide, made from a guide page's own frame.
def hub():
    title, desc = 'Travel Guides for Solo Travelers and Groups', 'Free guides, tools and templates for solo travelers and group trips: find a travel buddy, plan the days, split the costs. Excel, Google Sheets, Word and PDF.'
    e = html.escape
    jump = ''.join(f'<a href="#g{i}">{h}</a>' for i, (h, _) in enumerate(GROUPS)) + '<a href="#files">Free templates</a>' + '<a href="#look">Look it up</a>'
    now = season('../')
    now = f'<p style="margin:22px 0 0"><strong>Useful right now</strong></p><div class="chips">{now}</div>' if now else ''
    find = f'''<section class="more find"><label for="q">What are you looking for?</label><input type="search" id="q" placeholder="Split costs, Japan, first solo trip" autocomplete="off"><div class="chips">{jump}</div>{now}<p id="none" role="status" hidden></p></section>'''
    script = '''<script>
{
const q=document.getElementById('q'),none=document.getElementById('none'),cards=[...document.querySelectorAll('.hub .g')],groups=[...document.querySelectorAll('.hub .more')];
const more=MORE_WORDS;
const words=s=>s.toLowerCase().replace(/[’']/g,'').split(/[^a-z0-9]+/).filter(w=>w&&!['a','the','to','for','how','with','and','of','in','my','i'].includes(w));
const text=new Map(cards.map(c=>[c,(c.textContent+' '+c.getAttribute('href')+' '+c.closest('section').querySelector('h2').textContent+' '+(more[c.getAttribute('href').split('/')[1]]||'')).toLowerCase().replace(/[’']/g,'')]));
q.oninput=()=>{const w=words(q.value).map(x=>x.length>4?x.replace(/(ing|ed|es|s)$/,'').replace(/(.)\\1$/,'$1'):x);let n=0;const all=cards.some(c=>w.every(x=>text.get(c).includes(x)));cards.forEach(c=>{const ok=w[all?'every':'some'](x=>text.get(c).includes(x));c.hidden=!ok;n+=ok});groups.forEach(g=>g.hidden=![...g.querySelectorAll('.g')].some(c=>!c.hidden));none.hidden=!w.length;none.textContent=n?n+(n===1?' guide':' guides'):'Nothing on that yet. Try one word, like “costs” or “solo”.'};
if(q.value)q.oninput();
}
</script>'''.replace('MORE_WORDS', json.dumps({p[0]: p[1].split(' | ')[0] + ' ' + p[4] for p in PAGES}, ensure_ascii=False))
    lists = ''.join(f'<section class="more" id="g{i}"><h2>{h}</h2><div class="gs">{"".join(card(x, "../") for x in g)}</div></section>' + (f'<section class="more" id="files"><h2>Free templates to download</h2>{FILE_LIST}</section>' if h.startswith('Free tools') else '') for i, (h, g) in enumerate(GROUPS))
    s = page(PAGES[0])
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': title, 'url': SITE + 'guides/', 'hasPart': [{'@type': 'Article', 'headline': p[2], 'url': f'{SITE}{p[0]}/'} for p in PAGES]}, ensure_ascii=False)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: f'<script type="application/ld+json">{ld}</script>', s, flags=re.S)
    s = s.replace(f'<title>{e(PAGES[0][1])}', f'<title>{e(title)}').replace(e(PAGES[0][1]), e(title)).replace(e(PAGES[0][4]), e(desc))
    s = s.replace(f'{SITE}{PAGES[0][0]}/', SITE + 'guides/').replace(f'img/share/{PAGES[0][0]}.jpg', 'img/share/home.jpg').replace('content="article"', 'content="website"')
    s = re.sub(r'<h1>.*?</h1>', f'<h1>{title}</h1>', s)
    a, b, c = s.index('<article>'), s.index('<section class="cta">'), s.index('<section class="more">')
    look = '<section class="more" id="look"><h2>Look it up</h2><div class="chips" style="flex-wrap:wrap">' + ''.join(f'<a href="../{u}">{t}</a>' for u, t in LOOKUPS) + '</div></section>'
    return s[:a] + find + '<div class="hub">' + lists + '</div>' + look + script + s[b:c] + s[s.index('</main>'):]

ABOUT = '''
<p class="lead">Roamsquad helps people who want to travel find someone to go with. You make a profile, look through solo travelers and open trips, and you can only talk once both sides say yes.</p>
<h2>Who makes it</h2>
<p>Roamsquad is made by Flash Education LLC. It’s new, so in some places you’ll be one of the first people there. We’d rather tell you that than show you made-up travelers.</p>
<p>Our only website is roamsquad.app. We’re not connected to other travel apps with similar names.</p>
<h2>How the guides are put together</h2>
<ul><li><strong>Things that change get checked.</strong> For entry rules, seasons and train times we look for an official or first-hand source, and link to it so you can check too. Always look again before you book.</li><li><strong>If we can’t confirm something, we leave it out.</strong></li><li><strong>No paid recommendations.</strong> The guides have no affiliate links, and nobody has paid to be in them. When we compare Roamsquad with other apps, we say which one is ours and when another is the better choice.</li><li><strong>Example figures are examples.</strong> The numbers already filled into our calculators aren’t real prices.</li></ul>
<h2>The free tools</h2>
<p>The <a href="../find-a-date-that-works-for-everyone/">date finder</a>, <a href="../split-trip-costs/">cost splitter</a>, <a href="../group-trip-itinerary-template/">itinerary template</a> and the rest work without an account. What you type stays on your device or inside the link you choose to send. You’re welcome to put several of them on your own website. The code is at the bottom of each one.</p>
<h2>Staying safe</h2>
<p>Roamsquad doesn’t run background checks, and no app can promise a stranger is safe. You can block or report anyone from a card or a chat, and reports are reviewed within 24 hours. Please read the <a href="../travel-buddy-safety/">safety checklist</a> before you meet anyone.</p>
<h2>Found a mistake?</h2>
<p>Please tell us. The support address is at the bottom of the <a href="../">home page</a>.</p>'''

def about():
    title, desc = 'About Roamsquad and How We Make Our Travel Guides', 'Who makes Roamsquad, how our travel guides are checked, what the free tools do with what you type, and how to tell us about a mistake.'
    e, first = html.escape, PAGES[0]
    s = page(first)
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'AboutPage', 'name': title, 'url': SITE + 'about/', 'mainEntity': {'@type': 'Organization', 'name': 'Roamsquad', 'url': SITE, 'logo': SITE + 'apple-touch-icon.png', 'parentOrganization': {'@type': 'Organization', 'name': 'Flash Education LLC'}}})
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: f'<script type="application/ld+json">{ld}</script>', s, flags=re.S)
    s = s.replace(e(first[1]), title).replace(e(first[4]), desc).replace(f'{SITE}{first[0]}/', SITE + 'about/').replace(f'img/share/{first[0]}.jpg', 'img/share/home.jpg').replace('content="article"', 'content="website"')
    s = re.sub(r'<h1>.*?</h1>', '<h1>About Roamsquad</h1>', s)
    return s[:s.index('<article>') + 9] + ABOUT + s[s.index('</article>'):]

(DOCS / 'about').mkdir(exist_ok=True)
(DOCS / 'about' / 'index.html').write_text(about())

(DOCS / 'guides').mkdir(exist_ok=True)
(DOCS / 'guides' / 'index.html').write_text(hub())

cards = ''.join(card(x, '') for x in FEATURED)
home = DOCS / 'index.html'
s = home.read_text()
s, n = re.subn(r'(<!--guides-->).*?(<!--/guides-->)', lambda m: m[1] + cards + m[2], s, flags=re.S)
assert n == 1, 'home page has no guides marker'
now = season('')
s, n = re.subn(r'(<!--season-->).*?(<!--/season-->)', lambda m: m[1] + (f'<h3 style="margin-top:28px">Useful right now</h3><div class="tools">{now}</div>' if now else '') + m[2], s, flags=re.S)
assert n == 1, 'home page has no season marker'
# The year in the home page's footer is changed by hand: a personal address shares its line,
# and publish-site.sh stops any change that contains one.
home.write_text(s)

urls = [('', LATEST), ('guides/', LATEST)] + [(p[0] + '/', seen[p[0]]['changed']) for p in PAGES] + [('about/', DATE), ('privacy.html', DATE), ('terms.html', '2026-12-13')]
def entry(u, day):
    pic = f'<image:image><image:loc>{SITE}img/share/{u[:-1]}.jpg</image:loc></image:image>' if u[:-1] in BY_SLUG else ''
    shot = pictured(BY_SLUG[u[:-1]][6])[1] if pic else None
    if shot: pic += f'<image:image><image:loc>{shot}</image:loc></image:image>'
    return f'  <url><loc>{SITE}{u}</loc><lastmod>{day}</lastmod>{pic}</url>\n'
(DOCS / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + ''.join(entry(u, d) for u, d in urls) + '</urlset>\n')
# The newest guides first, for feed readers and search engines.
def item(p):
    day = datetime.datetime.fromisoformat(seen[p[0]]['published'] + 'T12:00:00+00:00')
    return f'<item><title>{html.escape(p[2])}</title><link>{SITE}{p[0]}/</link><guid>{SITE}{p[0]}/</guid><pubDate>{day:%a, %d %b %Y %H:%M:%S} +0000</pubDate><description>{html.escape(p[4])}</description></item>\n'
newest = sorted(reversed(PAGES), key=lambda p: seen[p[0]]['published'], reverse=True)[:30]
(DOCS / 'feed.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>Roamsquad travel guides</title><link>{SITE}guides/</link><atom:link href="{SITE}feed.xml" rel="self" type="application/rss+xml"/><description>Guides and free tools for solo travelers and group trips</description><language>en-us</language>\n' + ''.join(map(item, newest)) + '</channel></rss>\n')

calendars.build(DOCS, SITE)

print(len(PAGES), 'guides written')

# The list AI assistants read: every guide in its group, with what it does.
llms = DOCS / 'llms.txt'
s = llms.read_text()
top, end = s.index('## Pages'), s.index('- Privacy Policy:')
lists = ''.join(f'### {h}\n\n' + ''.join(f'- [{BY_SLUG[x][2]}]({SITE}{x}/): {BY_SLUG[x][4]}\n' for x in g) + '\n' for h, g in GROUPS)
lists += '### Free files\n\n' + ''.join(f'- {n} ({x}): {SITE}files/{f}.{x} ({d})\n' for f, n, d, k in FILES for x in k) + ''.join(f'- Calendar to subscribe to: {SITE}calendars/{c.name}\n' for c in sorted((DOCS / 'calendars').glob('*.ics'))) + '\n'
llms.write_text(s[:top] + f'## Pages\n\nThe tools on these pages are free and need no account.\n\n- [Home]({SITE})\n- [All travel guides]({SITE}guides/)\n- [About Roamsquad]({SITE}about/): who makes it and how the guides are checked\n\n{lists}### Legal\n\n' + s[end:])

# What a wrong address shows: the same list of guides, kept out of search results.
missing = (DOCS / 'guides' / 'index.html').read_text()
missing = re.sub(r'<script type="application/ld\+json">.*?</script>|<link rel="canonical"[^>]*>|<meta property="og:[^>]*>|<meta name="(?:twitter|description)[^>]*>', '', missing, flags=re.S)
(DOCS / '404.html').write_text(missing.replace('<title>', '<meta name="robots" content="noindex"><title>').replace('Travel Guides for Solo Travelers and Groups', 'This page took a wrong turn').replace('../', '/'))
