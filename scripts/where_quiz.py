"""Where should we go? Everyone answers, and the place that leaves nobody out wins."""
import json
WANT = ['beach', 'swimming, surfing or diving', 'hiking', 'snow', 'wildlife', 'food', 'history', 'big city', 'nightlife', 'peace and quiet']
B, W, H, S, L, F, O, C, N, Q = range(10)
# name, fewest days it's worth, good months, cost there (1 to 3), what it's good for, in the US, needs a car, our guide
P = [
 ('Lisbon, Portugal', 4, '3-6,9-11', 2, [C, F, O, N], 0, 0, 'portugal'), ('Porto and the Douro valley, Portugal', 4, '4-6,9-10', 2, [F, Q, O], 0, 0, 'portugal'),
 ('The Azores, Portugal', 6, '5-9', 2, [H, Q, L, W], 0, 1, 'portugal'), ('Kyoto and Osaka, Japan', 7, '3-5,10-11', 2, [F, O, C], 0, 0, 'japan'),
 ('Hokkaido, Japan', 7, '1-3', 3, [S, F, Q], 0, 0, 'japan'), ('The south coast of Iceland', 5, '6-9', 3, [H, Q, L], 0, 1, 'iceland'),
 ('Edinburgh and the Highlands, Scotland', 5, '5-9', 2, [O, H, C], 0, 0, 'scotland'), ('Mexico City', 4, '1-4,10-12', 1, [C, F, O, N], 0, 0, 'mexico'),
 ('Oaxaca, Mexico', 5, '1-4,10-12', 1, [F, O, Q], 0, 0, 'mexico'), ('Costa Rica', 7, '1-4,12-12', 2, [L, B, H, W], 0, 0, 'costa-rica'),
 ('The islands off Split, Croatia', 7, '5-6,9-9', 2, [B, W, O, N], 0, 0, ''), ('Two Greek islands', 7, '5-6,9-10', 2, [B, F, Q, W], 0, 0, 'greece'),
 ('The lakes and mountains of Slovenia', 5, '5-9', 2, [H, Q, W], 0, 0, ''), ('Marrakech and the desert, Morocco', 7, '3-5,10-11', 1, [F, O, C], 0, 0, 'morocco'),
 ('Cape Town, South Africa', 9, '1-3,11-12', 2, [H, B, F, L], 0, 0, ''), ('A safari in Kenya', 7, '1-2,7-10', 3, [L, Q], 0, 0, ''),
 ('Bali, Indonesia', 10, '4-10', 1, [B, W, F, N], 0, 0, 'bali'), ('Hoi An and Da Nang, Vietnam', 9, '2-5', 1, [F, B, O], 0, 0, 'vietnam'),
 ('Chiang Mai and northern Thailand', 9, '1-2,11-12', 1, [F, O, H, Q], 0, 0, 'thailand'), ('Krabi and the islands, Thailand', 9, '1-3,12-12', 1, [B, W, N, F], 0, 0, 'thailand'),
 ('New Zealand’s South Island', 14, '1-3,12-12', 3, [H, Q, L], 0, 1, 'new-zealand'), ('Patagonia, Chile and Argentina', 12, '1-3,12-12', 3, [H, Q, L], 0, 0, ''),
 ('Cusco and Machu Picchu, Peru', 8, '5-9', 2, [H, O, F], 0, 0, 'peru'), ('Banff, Canada', 5, '6-9', 3, [H, L, Q], 0, 0, 'canada'),
 ('Québec City, Canada', 3, '1-3', 2, [S, C, F, O], 0, 0, 'canada'), ('Montreal, Canada', 3, '5-10', 2, [C, F, N], 0, 0, 'canada'),
 ('New Orleans', 3, '1-4,10-12', 2, [F, N, C, O], 1, 0, 'the-usa'), ('Chicago', 3, '5-10', 2, [C, F, N], 1, 0, 'the-usa'),
 ('The national parks of southern Utah', 6, '4-5,9-10', 2, [H, Q], 1, 1, 'the-usa'), ('The Great Smoky Mountains', 3, '4-10', 1, [H, Q, L], 1, 1, 'the-usa'),
 ('Acadia and the Maine coast', 4, '6-10', 2, [H, Q, F], 1, 0, 'the-usa'), ('San Juan, Puerto Rico', 4, '1-4,12-12', 2, [B, F, N, O, W], 1, 0, 'the-usa'),
 ('The Outer Banks, North Carolina', 4, '5-9', 2, [B, Q, W], 1, 1, 'the-usa'), ('A ski town in Colorado', 4, '1-3,12-12', 3, [S, N], 1, 0, 'the-usa'),
 ('The Austrian Alps', 5, '1-3,12-12', 2, [S, N, F], 0, 0, ''), ('Lapland, Finland', 4, '1-3,12-12', 3, [S, Q, L], 0, 0, ''),
 ('Santa Fe, New Mexico', 3, '4-10', 2, [F, O, Q], 1, 0, 'the-usa'), ('San Diego', 3, '3-11', 2, [B, C, F, W], 1, 0, 'the-usa'),
 ('Berlin, Germany', 3, '5-9', 2, [C, N, O], 0, 0, ''), ('Rome and Naples, Italy', 6, '3-5,9-11', 2, [F, O, C], 0, 0, 'italy'),
 ('Seville, Granada and Córdoba, Spain', 6, '3-5,10-11', 2, [F, O, C], 0, 0, 'spain'), ('Istanbul, Turkey', 4, '4-6,9-11', 1, [F, O, C], 0, 0, ''),
 ('Medellín and the coffee hills, Colombia', 7, '1-3,12-12', 1, [C, N, Q], 0, 0, ''), ('Belize', 6, '2-5', 2, [W, L, B], 0, 0, ''),
 ('The Norwegian fjords', 6, '5-9', 3, [H, Q], 0, 0, ''), ('The Big Island, Hawaii', 7, '4-11', 3, [B, H, W, L], 1, 1, 'the-usa'),
 ('The south coast of Sri Lanka', 10, '1-3,12-12', 1, [L, B, W, F], 0, 0, ''), ('The Florida Keys', 4, '1-5,12-12', 3, [B, W, L, N], 1, 1, 'the-usa'),
 ('Tucson and the desert, Arizona', 3, '1-4,10-12', 2, [H, Q, F, L], 1, 1, 'the-usa'), ('Lake Tahoe', 3, '1-3,6-9,12-12', 3, [H, S, W, Q], 1, 1, 'the-usa'),
 ('Savannah and Charleston', 4, '2-5,10-12', 2, [F, O, Q], 1, 0, 'the-usa'), ('A cabin in Vermont', 3, '1-3,12-12', 2, [S, Q, F], 1, 1, 'the-usa'),
 ('Death Valley and Joshua Tree, California', 5, '1-3,11-12', 2, [H, Q, L], 1, 1, 'the-usa'), ('Miami and the Everglades', 4, '1-4,12-12', 2, [B, N, L, C], 1, 0, 'the-usa'),
 ('New York City', 3, '4-6,9-12', 3, [C, F, N, O], 1, 0, 'the-usa'), ('Washington, DC', 3, '3-6,9-12', 1, [O, C, F], 1, 0, 'the-usa'),
 ('Austin and San Antonio, Texas', 4, '1-5,10-12', 1, [F, N, O, C], 1, 0, 'the-usa'), ('The Gulf Coast of Florida', 4, '1-5,10-12', 2, [B, Q, W], 1, 1, 'the-usa'),
 ('The Oregon coast', 4, '6-10', 2, [B, H, Q, F], 1, 1, 'the-usa'), ('Vienna, Austria', 4, '1-2,4-6,9-12', 2, [C, O, F], 0, 0, ''),
 ('The Canary Islands, Spain', 6, '1-5,10-12', 2, [B, H, W], 0, 0, 'spain'), ('Mérida and the Yucatán, Mexico', 6, '1-4,11-12', 1, [O, F, W, B], 0, 0, 'mexico'),
]
PLACE_COUNT = len(P)


def months(t):
    o = []
    for r in t.split(','):
        a, b = r.split('-')
        o += range(int(a), int(b) + 1)
    return o


DATA = json.dumps([[n, d, months(m), c, w, u, k, g] for n, d, m, c, w, u, k, g in P], ensure_ascii=False, separators=(',', ':'))
MONTHS = 'January February March April May June July August September October November December'.split()
WHERE_QUIZ = '''<form class="tool" id="tool" aria-label="Where should we go quiz">
<h3 style="margin-top:0">The trip</h3>
<div class="pair"><div><label for="days">How long?</label><select id="days"><option value="3">A long weekend</option><option value="5">About five days</option><option value="7" selected>A week</option><option value="10">Ten days</option><option value="14">Two weeks</option></select></div><div><label for="month">When?</label><select id="month">''' + ''.join(f'<option value="{i}">{m}</option>' for i, m in enumerate(MONTHS, 1)) + '''</select></div></div>
<label for="us">How far?</label><select id="us"><option value="0">Anywhere in the world</option><option value="1">Inside the US, Puerto Rico and Hawaii too</option></select>
<h3>Your answers</h3>
<label for="name">Your name</label><input id="name" maxlength="20" autocomplete="off" placeholder="Ana">
<fieldset style="border:0;padding:0;margin:14px 0 0"><legend style="font-weight:700;padding:0">What do you want most? Up to three.</legend><div id="want" class="checks"></div></fieldset>
<label for="cost">What can you spend once you’re there?</label><select id="cost"><option value="1">As little as possible</option><option value="2" selected>Something in the middle</option><option value="3">I’ve been saving up</option></select>
<label for="no">And what would spoil it?</label><select id="no"><option value="">Nothing, I’m easy</option><option value="car">Hours in a car</option><option value="3">Being cold in the snow</option><option value="7">A big city</option><option value="2">Being made to hike</option><option value="0">Lying on a beach</option><option value="8">Loud nights</option></select>
<p class="acts"><button type="submit" class="btn dark">Add my answers</button></p>
<div id="who"></div><div id="out" role="status"></div>
<p class="acts"><button type="button" class="btn dark" id="link" hidden>Send it to the next friend</button><button type="button" class="btn plain" id="copy" hidden>Copy the result</button></p><p id="said" role="status"></p></form>
<script>
{
const P=''' + DATA + ''',T=''' + json.dumps(WANT) + ''',M=''' + json.dumps(MONTHS) + ''',$=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),names=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a.at(-1);
let people=[],text='';$('month').value=(new Date().getMonth()+3)%12+1;
T.forEach((t,i)=>{const l=el('label');l.append(el('input',{type:'checkbox',value:i}),' '+t[0].toUpperCase()+t.slice(1));$('want').append(l)});
const ticks=[...$('want').querySelectorAll('input')],lim=()=>{const n=ticks.filter(x=>x.checked).length;ticks.forEach(x=>x.disabled=!x.checked&&n>2)};$('want').onchange=lim;
const b64=s=>{let t='';new TextEncoder().encode(s).forEach(x=>t+=String.fromCharCode(x));return btoa(t).replace(/[+]/g,'-').replace(/[/]/g,'_').replace(/=+$/,'')},un=s=>new TextDecoder().decode(Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0)));
const address=()=>location.origin+location.pathname+'#q='+b64(JSON.stringify([+$('days').value,+$('month').value,+$('us').value,people.map(p=>[p.n,p.w,p.c,p.x])]));
const bad=(p,x)=>x===''?false:x==='car'?p[6]===1:p[4].includes(+x);
function rank(){const d=+$('days').value,m=+$('month').value,us=+$('us').value,c=Math.min(...people.map(p=>p.c));
 return P.filter(p=>p[1]<=d&&p[2].includes(m)&&(!us||p[5])&&p[3]<=c&&!people.some(q=>bad(p,q.x))).map(p=>{const h=people.map(q=>q.w.filter(w=>p[4].includes(w)).length/q.w.length);return{p,h,lo:Math.min(...h),sum:h.reduce((a,b)=>a+b,0)}}).filter(r=>r.sum>0).sort((a,b)=>b.lo-a.lo||b.sum-a.sum||b.p[1]-a.p[1])}
function show(){const o=$('out'),w=$('who');text='';$('link').hidden=$('copy').hidden=!people.length;w.replaceChildren();o.replaceChildren();if(!people.length)return;
 w.append(el('h3',{textContent:'So far'}));const ul=el('ul');people.forEach((p,i)=>{const li=el('li',{textContent:p.n+': '+names(p.w.map(x=>T[x]))+'. '}),b=el('button',{type:'button',className:'del',textContent:'Remove'});b.ariaLabel='Remove '+p.n;b.onclick=()=>{people.splice(i,1);keep();show()};li.append(b);ul.append(li)});w.append(ul);
 const r=rank().slice(0,3);if(!r.length){o.append(el('strong',{className:'big',textContent:'Nothing on our list fits everybody.'}),el('p',{textContent:'Try another month, a few more days or a bit more money. Or split up for two days in the middle. That’s allowed.'}));return}
 const why=x=>people.map((q,i)=>{const g=q.w.filter(w=>x.p[4].includes(w)).map(w=>T[w]);return g.length?q.n+' gets '+names(g):q.n+' doesn’t get a pick'}).join('. ')+'.';
 o.append(el('p',{textContent:people.length>1?'You should go to':'For you alone, so far'}),el('strong',{className:'big',textContent:r[0].p[0]}));const extra=x=>x.p[6]?' You’ll need a car.':'';
 const a=el('p',{textContent:why(r[0])+extra(r[0])});o.append(a);if(r[0].p[7]){const p=el('p'),l=el('a',{href:'../travel-buddy-for-'+r[0].p[7]+'/',textContent:'Read our guide'});p.append(l,' for routes, seasons and what you’ll split.');o.append(p)}
 if(r[1]){o.append(el('h3',{textContent:r.length>2?'Next best':'The other one that fits'}));const u=el('ul');r.slice(1).forEach(x=>{const li=el('li');li.append(el('strong',{textContent:x.p[0]+'. '}),why(x)+extra(x));u.append(li)});o.append(u)}
 text='Where should we go in '+M[$('month').value-1]+'?\\n'+r.map((x,i)=>(i+1)+'. '+x.p[0]+(i?'':'. '+why(x))).join('\\n')+'\\nNot voted yet? '+address()}
function keep(){if(/^#q=/.test(location.hash))history.replaceState(null,'',people.length?address():location.pathname)}
$('tool').onsubmit=e=>{e.preventDefault();const w=ticks.filter(x=>x.checked).map(x=>+x.value);if(!w.length){$('said').textContent='Tick at least one thing you want.';return}if(people.length>11){$('said').textContent='That’s twelve people. Nobody can help you now.';return}
 const n=$('name').value.trim()||'Person '+(people.length+1),i=people.findIndex(p=>p.n.toLowerCase()===n.toLowerCase()),me={n,w,c:+$('cost').value,x:$('no').value};if(i<0)people.push(me);else people[i]=me;
 $('name').value='';ticks.forEach(x=>{x.checked=false});lim();$('cost').value='2';$('no').value='';$('said').textContent=n+' is in. Send it to the next friend, or add them here.';keep();show();$('who').scrollIntoView({block:'start'})};
['days','month','us'].forEach(i=>$(i).onchange=()=>{keep();show()});
$('link').onclick=async()=>{const u=address();if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({title:'Where should we go?',text:'Add your answers, then send it on.',url:u});return}catch(e){if(e.name==='AbortError')return}}
 try{await navigator.clipboard.writeText(u);$('said').textContent='Link copied. They add their answers, then send the new link on.'}catch{$('said').textContent=u}};
$('copy').onclick=async()=>{const t=text||'Nothing fits us all yet. '+address();try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into the group chat.'}catch{$('said').textContent=t}};
const m=/^#q=([A-Za-z0-9_-]{8,6000})$/.exec(location.hash);if(m)try{const v=JSON.parse(un(m[1]));if([3,5,7,10,14].includes(v[0]))$('days').value=v[0];if(v[1]>=1&&v[1]<=12)$('month').value=v[1];$('us').value=v[2]===1?1:0;
 people=v[3].slice(0,12).map(p=>({n:String(p[0]).slice(0,20),w:[...new Set(p[1])].filter(x=>Number.isInteger(x)&&x>=0&&x<10).slice(0,3),c:[1,2,3].includes(p[2])?p[2]:2,x:['car','3','7','2','0','8'].includes(p[3])?p[3]:''})).filter(p=>p.w.length);if(people.length){$('said').textContent='';show();$('tool').prepend(el('p',{textContent:names(people.map(p=>p.n))+(people.length>1?' have':' has')+' answered. Your turn.'}))}}catch{people=[]}
addEventListener('hashchange',()=>location.reload());
}
</script>'''
