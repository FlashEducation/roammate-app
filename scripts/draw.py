"""A random draw for bedrooms in a shared house, or for who picks first."""
DRAW = '''<form class="tool" id="tool" aria-label="Bedroom draw">
<style>#tool textarea{width:100%;font:inherit;font-size:16px;padding:12px;border:1.5px solid #94a3b8;border-radius:12px;margin-bottom:14px}#rb{margin-top:14px}</style><label for="who">Who’s coming? One line each. Put a couple on the same line.</label><textarea id="who" rows="5">Ana and Ben
Chris
Dee
Eli</textarea>
<label for="how">What are we drawing?</label><select id="how"><option value="rooms">Who sleeps where</option><option value="order">Who picks first</option></select>
<div id="rb"><label for="rooms">The rooms. One line each.</label><textarea id="rooms" rows="5">The big one with the bath
The one with the view
The one by the kitchen
The bunk beds</textarea></div>
<p class="acts"><button type="submit" class="btn dark">Draw</button></p>
<div id="out" role="status"></div><p class="acts"><button type="button" class="btn plain" id="copy" hidden>Copy the result</button></p><p id="said" role="status"></p></form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),K='roam-draw',lines=i=>$(i).value.split('\\n').map(x=>x.trim().slice(0,80)).filter(Boolean).slice(0,40);
const pick=n=>{const m=4294967296-4294967296%n,a=new Uint32Array(1);do crypto.getRandomValues(a);while(a[0]>=m);return a[0]%n},mix=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=pick(i+1);[a[i],a[j]]=[a[j],a[i]]}return a};
let text='',n=0;const save=()=>{try{localStorage.setItem(K,JSON.stringify([$('who').value,$('rooms').value,$('how').value]))}catch{}};
const mode=()=>{$('rb').hidden=$('how').value!=='rooms'},clear=()=>{$('out').replaceChildren();$('copy').hidden=true;$('said').textContent='';text='';n=0};
$('tool').addEventListener('input',()=>{mode();clear();save()});
$('tool').onsubmit=e=>{e.preventDefault();const w=lines('who'),r=lines('rooms'),rooms=$('how').value==='rooms',say=t=>{clear();$('out').append(el('p',{textContent:t}))};
 if(w.length<2)return say('Add at least two lines of people first.');
 if(rooms&&r.length<w.length)return say('You have '+w.length+' lines of people and '+r.length+(r.length===1?' room':' rooms')+'. Put people who’ll share on the same line, or add a room.');
 n++;const list=el(rooms?'ul':'ol'),m=rooms?mix(r):[],q=rooms?w:mix(w),rows=q.map((x,i)=>rooms?[x,m[i]]:[x]);
 rows.forEach(([a,b])=>{const li=el('li');li.append(el('strong',{textContent:a}),b?': '+b:'');list.append(li)});
 const spare=rooms?m.slice(w.length):[];$('out').replaceChildren(el('h3',{textContent:rooms?'And the rooms go to…':'Pick in this order'}),list);if(spare.length)$('out').append(el('p',{textContent:'Nobody’s in: '+spare.join(', ')+'.'}));
 if(n>1)$('out').append(el('p',{textContent:'This is draw number '+n+'. The first one was the fair one. Just saying.'}));
 text=(rooms?'The rooms are drawn'+(n>1?' (draw number '+n+')':'')+':\\n':'We pick rooms in this order'+(n>1?' (draw number '+n+')':'')+':\\n')+rows.map(([a,b],i)=>b?a+': '+b:(i+1)+'. '+a).join('\\n')+'\\nDrawn on https://roamsquad.app/vacation-house-room-draw/';$('copy').hidden=false;$('said').textContent=''};
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(text);$('said').textContent='Copied. Send it before anyone argues.'}catch{$('said').textContent=text}};
try{const o=JSON.parse(localStorage.getItem(K));if(Array.isArray(o)){$('who').value=o[0];$('rooms').value=o[1];$('how').value=o[2]==='order'?'order':'rooms'}}catch{}mode();
}
</script>'''
