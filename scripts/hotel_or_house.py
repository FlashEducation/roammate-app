"""One house or several hotel rooms? What each person pays, and how many nights it takes for the house to win."""
HOUSE_OR_HOTEL = '''<form class="tool" id="tool" aria-label="Rental or hotel calculator">
<div class="pair"><div><label for="p">People</label><input type="number" id="p" min="1" max="40" value="6" inputmode="numeric"></div><div><label for="n">Nights</label><input type="number" id="n" min="1" max="60" value="3" inputmode="numeric"></div></div>
<h3>The house</h3><div class="pair"><div><label for="a">Price a night, $</label><input type="number" id="a" min="0" value="420" inputmode="decimal"></div><div><label for="c">Cleaning and other one-time fees, $</label><input type="number" id="c" min="0" value="250" inputmode="decimal"></div></div>
<h3>The hotel</h3><div class="pair"><div><label for="r">Rooms you’d need</label><input type="number" id="r" min="1" max="40" value="3" inputmode="numeric"></div><div><label for="h">One room a night, $</label><input type="number" id="h" min="0" value="170" inputmode="decimal"></div></div>
<label for="f">Parking, resort fee or breakfast, each room a night, $</label><input type="number" id="f" min="0" value="0" inputmode="decimal">
<h3>Eating in</h3><div class="pair"><div><label for="m">Meals a day you’d really cook</label><select id="m"><option value="0">None, be honest</option><option value="1" selected>One</option><option value="2">Two</option><option value="3">Three</option></select></div><div><label for="s">Saved on each meal, each person, $</label><input type="number" id="s" min="0" value="10" inputmode="decimal"></div></div>
<div id="out" role="status"></div><p class="acts"><button type="submit" class="btn dark">Copy the answer</button></p><p id="said" role="status"></p></form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),num=(i,a,b,w)=>{let x=Math.min(b,Math.max(a,+$(i).value||0));return w?Math.floor(x):x},usd=x=>(x<0?'-$':'$')+Math.abs(Math.round(x)).toLocaleString('en-US'),nights=n=>n+(n===1?' night':' nights');let text='';
function show(){const p=num('p',1,40,1),n=num('n',1,60,1),a=num('a',0,1e5),c=num('c',0,1e5),r=num('r',1,40,1),h=num('h',0,1e4),f=num('f',0,1e4),m=+$('m').value,s=num('s',0,500),o=$('out');
 const house=a*n+c,hotel=r*(h+f)*n,food=m*s*p*n,net=house-food,gap=hotel-net,day=r*(h+f)+m*s*p-a;let need=day>0?Math.max(1,Math.ceil(c/day-1e-9)):0;
 const head=Math.abs(gap)/p<1?'It’s a tie. Choose the one with the better kitchen.':gap>0?'The house, by '+usd(gap/p)+' each.':'The hotel, by '+usd(-gap/p)+' each.';
 const L=['House: '+usd(house)+', or '+usd(house/p)+' each'+(food?'. Cooking takes that to about '+usd(net/p)+' each':'')+'.','Hotel: '+usd(hotel)+', or '+usd(hotel/p)+' each.'];
 const when=!day||day<0?'At these prices the house never catches up, however long you stay.':need<=1?'At these prices the house wins even for one night.':need>60?'At these prices you’d have to stay more than two months for the house to win.':'At these prices the house wins from '+nights(need)+'. Before that, the one-time fees sink it.';
 const ul=el('ul');L.forEach(x=>ul.append(el('li',{textContent:x})));o.replaceChildren(el('strong',{className:'big',textContent:head}),ul,el('p',{textContent:when}));
 text=p+(p===1?' person, ':' people, ')+nights(n)+': '+head+'\\n'+L.join('\\n')+'\\n'+when+'\\nWorked out at https://roamsquad.app/airbnb-or-hotel-for-a-group/'}
$('p').addEventListener('input',()=>{$('r').value=Math.max(1,Math.ceil(num('p',1,40,1)/2))});
$('tool').addEventListener('input',()=>{$('said').textContent='';show()});$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText(text);$('said').textContent='Copied. Send it to whoever keeps saying “just get a hotel”.'}catch{$('said').textContent=text}};show();
}
</script>'''
