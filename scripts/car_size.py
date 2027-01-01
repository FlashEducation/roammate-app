"""Seats and bags by rental class, as Avis and Budget list them for the US (read January 1, 2027), and what fits a group."""
import json
from itertools import combinations_with_replacement as combos
# class, example, seats, large bags, small bags. In the order we'd suggest them: smallest first.
CARS = [('Economy car', 'Chevrolet Spark', 4, 1, 1), ('Compact car', 'Kia Soul', 5, 1, 2), ('Full-size car', 'Toyota Camry', 5, 2, 2), ('Standard elite SUV', 'Ford Explorer', 7, 2, 2), ('Minivan', 'Chrysler Pacifica', 7, 2, 3), ('Premium SUV', 'Ford Expedition Max', 7, 3, 4), ('12-passenger van', 'Ford Transit', 12, 3, 2)]
MORE = [('Intermediate', 'Toyota Corolla', 5, 1, 2), ('Standard SUV', 'Chevrolet Equinox', 5, 2, 2), ('Full-size SUV', 'GMC Yukon Denali', 7, 2, 3), ('15-passenger van', 'Chevrolet Express', 15, 1, 1)]
def fits(set_, p, big, small):
    seats, L, S = (sum(CARS[i][k] for i in set_) for k in (2, 3, 4))
    return seats >= p and L >= big and S + L - big >= small
def best(n, p, big, small):
    ok = [c for c in combos(range(len(CARS)), n) if fits(c, p, big, small)]
    return min(ok, key=lambda c: (sum(c), max(c))) if ok else None
def words(c):
    names = [CARS[i][0][0].lower() + CARS[i][0][1:] for i in c]
    parts = []
    for n in dict.fromkeys(names):
        k = names.count(n)
        parts.append(('an ' if n[0] in 'ae' else 'a ') + n if k == 1 else ['', '', 'two ', 'three '][k] + n + 's')
    return ' and '.join(parts)
def answer(p, big, small):
    for n in (1, 2, 3):
        c = best(n, p, big, small)
        if c: return words(c)
    return 'four cars'
GLANCE = '<table><caption>The smallest thing that fits, by the companies’ own numbers</caption><thead><tr><th scope="col">People</th><th scope="col">One small bag each</th><th scope="col">One large bag each</th></tr></thead><tbody>' + ''.join(f'<tr><th scope="row">{p}</th><td>{answer(p, 0, p).capitalize().replace("suv", "SUV")}</td><td>{answer(p, p, 0).capitalize().replace("suv", "SUV")}</td></tr>' for p in range(4, 11)) + '</tbody></table>'
TABLE = '<table><caption>Seats and bags by class</caption><thead><tr><th scope="col">Class</th><th scope="col">Seats</th><th scope="col">Large bags</th><th scope="col">Small bags</th></tr></thead><tbody>' + ''.join(f'<tr><th scope="row">{n} <span style="font-weight:400">({x} or similar)</span></th><td>{s}</td><td>{l}</td><td>{b}</td></tr>' for n, x, s, l, b in sorted(CARS + MORE, key=lambda c: (c[2], c[3], c[4]))) + '</tbody></table>'
CAR_TOOL = '''<form class="tool" id="tool" aria-label="Rental car size calculator">
<label for="p">How many people?</label><input type="number" id="p" min="1" max="15" value="6" inputmode="numeric">
<div class="pair" style="margin-top:14px"><div><label for="big">Large suitcases</label><input type="number" id="big" min="0" max="20" value="2" inputmode="numeric"></div><div><label for="small">Small bags</label><input type="number" id="small" min="0" max="20" value="4" inputmode="numeric"></div></div>
<div id="out" role="status"></div>
<h3>Which is cheaper?</h3><p>The prices below are only examples. Type in the ones you’ve been quoted, for the whole rental.</p>
<div class="pair"><div><label for="one">One big one, $</label><input type="number" id="one" min="0" value="700" inputmode="decimal"></div><div><label for="two">Each smaller car, $</label><input type="number" id="two" min="0" value="320" inputmode="decimal"></div></div>
<label for="park">Parking for one car, whole trip, $</label><input type="number" id="park" min="0" value="0" inputmode="decimal">
<p id="cost" role="status"></p>
<p class="acts"><button type="submit" class="btn dark">Copy for the group</button></p><p id="said" role="status"></p></form>
<script>
{
const C=''' + json.dumps([[c[0], c[2], c[3], c[4]] for c in CARS]) + ''';
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),v=(i,m)=>Math.min(m,Math.max(0,+$(i).value||0)),W=i=>Math.floor(v(i,20));
const sum=(s,k)=>s.reduce((a,i)=>a+C[i][k],0),fits=(s,p,b,t)=>sum(s,1)>=p&&sum(s,2)>=b&&sum(s,3)+sum(s,2)-b>=t;
const sets=(n,from=0)=>n?C.flatMap((_,i)=>i<from?[]:sets(n-1,i).map(r=>[i,...r])):[[]];
const best=(n,p,b,t)=>sets(n).filter(s=>fits(s,p,b,t)).sort((x,y)=>x.reduce((a,c)=>a+c,0)-y.reduce((a,c)=>a+c,0)||Math.max(...x)-Math.max(...y))[0];
const name=s=>{const n=s.map(i=>C[i][0][0].toLowerCase()+C[i][0].slice(1));return [...new Set(n)].map(x=>{const k=n.filter(y=>y===x).length;return k===1?(/^[ae]/.test(x)?'an ':'a ')+x:['','','two ','three '][k]+x+'s'}).join(' and ')},cap=s=>s[0].toUpperCase()+s.slice(1),money=n=>'$'+n.toLocaleString('en-US',{maximumFractionDigits:2,minimumFractionDigits:n%1?2:0});
let text='';
function show(){const p=Math.max(1,Math.min(15,W('p'))),b=W('big'),t=W('small'),a=best(1,p,b,t),d=best(2,p,b,t),e=!a&&!d&&best(3,p,b,t),box=$('out'),room=s=>'Together: '+sum(s,1)+' seats, '+sum(s,2)+' large bags and '+sum(s,3)+' small ones.';
 const big=a?cap(name(a))+' fits everybody.':d?'One car won’t do it. Get '+name(d)+'.':e?'You’ll need three: '+name(e)+'.':'That’s more than three cars. Time to pack less.';
 const more=a?'It has '+C[a[0]][1]+' seats, and it’s listed for '+C[a[0]][2]+(C[a[0]][2]===1?' large bag':' large bags')+' and '+C[a[0]][3]+(C[a[0]][3]===1?' small one.':' small ones.'):d?room(d):e?room(e):'';
 box.replaceChildren(el('strong',{className:'big',textContent:big}),el('p',{textContent:more}));
 if(a&&d&&p>1)box.append(el('p',{textContent:'With two cars: '+name(d)+'.'}));
 if(!a){let k=b;while(k>0&&!best(1,p,k,t+b-k))k--;if(best(1,p,k,t+b-k))box.append(el('p',{textContent:'Swap '+(b-k)+(b-k===1?' large suitcase':' large suitcases')+' for small bags and '+name(best(1,p,k,t+b-k))+' would do.'}))}
 const x=v('one',1e6)+v('park',1e6),y=2*(v('two',1e6)+v('park',1e6)),g=Math.abs(x-y);
 $('cost').textContent='One: '+money(x)+', or '+money(Math.round(x/p*100)/100)+' each. Two: '+money(y)+', or '+money(Math.round(y/p*100)/100)+' each. '+(g?(x<y?'One big one saves ':'Two cars save ')+money(g)+' before gas.':'It’s a tie before gas.');
 text=p+(p===1?' person, ':' people, ')+b+' large and '+t+' small bags: '+big+' '+$('cost').textContent}
$('tool').addEventListener('input',()=>{$('said').textContent='';show()});
$('tool').onsubmit=async q=>{q.preventDefault();const t=text+' https://roamsquad.app/rental-car-size-calculator/';try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into the group chat.'}catch{$('said').textContent=t}};
show();
}
</script>'''
if __name__ == '__main__':
    for p in range(4, 11): print(p, '|', answer(p, 0, p), '|', answer(p, p, 0))
