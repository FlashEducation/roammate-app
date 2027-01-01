"""Split one taxi fare between people who get out at different stops: each stretch is shared by whoever is still in the car."""
TAXI = '''<form class="tool" id="tool" aria-label="Taxi fare splitter">
<div class="pair"><div><label for="fare">The whole fare, with the tip</label><input id="fare" type="number" inputmode="decimal" min="0" step="any" value="54"></div><div><label for="unit">Distance in</label><select id="unit"><option value="mi">Miles</option><option value="km">Kilometers</option></select></div></div>
<p>Who got out where? Count the miles or kilometers from the start of the ride.</p>
<div id="rows"></div>
<p class="acts"><button type="button" class="btn plain" id="more">Add a stop</button></p>
<label class="tick"><input type="checkbox" id="det"> One stop was out of the way</label>
<div class="pair" id="db" hidden><div><label for="dw">Whose stop?</label><select id="dw"></select></div><div><label for="dx" id="dl"></label><input id="dx" type="number" inputmode="decimal" min="0" step="any" value="2"></div></div>
<div id="out" role="status"></div><p class="acts"><button type="button" class="btn dark" id="copy">Copy for the group chat</button></p><p id="said" role="status"></p></form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),f=x=>x.toFixed(2);
let P=[{w:'Ana',n:1,d:10},{w:'Ben',n:1,d:20},{w:'Chris',n:1,d:30}],text='';const nm=(p,i)=>p.w.trim()||'Stop '+(i+1);
const names=()=>{const k=$('dw').value;$('dw').replaceChildren(...P.map((p,i)=>el('option',{value:i,textContent:nm(p,i)})));if(k&&P[k])$('dw').value=k};
const rows=()=>{$('rows').replaceChildren(...P.map((p,i)=>{const r=el('div',{className:'xt'}),box=(t,k,num)=>{const l=el('label',{textContent:t}),q=el('input',{value:p[k]});if(num)Object.assign(q,{type:'number',min:k==='n'?1:0,step:k==='n'?1:'any',inputMode:k==='n'?'numeric':'decimal'});else{q.maxLength=30;q.autocomplete='off';l.style.flex='1.35'}q.oninput=()=>{p[k]=num?Math.max(0,+q.value||0):q.value;if(k==='w')names();show()};l.append(q);return l};
 r.append(box('Name','w'),box('People','n',1),box($('unit').value==='mi'?'Mile':'Km','d',1));return r}));if(P.length>2)$('rows').append(Object.assign(el('button',{type:'button',className:'btn plain',textContent:'Remove the last stop',style:'margin-top:12px'}),{onclick:()=>{P.pop();rows();names();show()}}));$('more').hidden=P.length>7};
const show=()=>{$('said').textContent='';$('db').hidden=!$('det').checked;$('dl').textContent='Extra '+($('unit').value==='mi'?'miles':'km')+' for that stop';const F=Math.max(0,+$('fare').value||0),D=Math.max(...P.map(p=>p.d)),N=P.reduce((a,p)=>a+Math.max(1,Math.floor(p.n)),0),out=$('out');$('copy').hidden=true;text='';
 if(!F)return out.replaceChildren(el('p',{textContent:'Put in the fare.'}));if(!D)return out.replaceChildren(el('p',{textContent:'Put in how far it was to each stop.'}));
 const x=$('det').checked?Math.min(D,Math.max(0,+$('dx').value||0)):0,owe=P.map(()=>0),cut=[...new Set([0,...P.map(p=>p.d)])].sort((a,b)=>a-b),rest=F*(1-x/D);
 if(x)owe[+$('dw').value]+=F*x/D;
 for(let j=1;j<cut.length;j++){const on=P.map((_,i)=>i).filter(i=>P[i].d>=cut[j]),n=on.reduce((a,i)=>a+Math.max(1,Math.floor(P[i].n)),0);on.forEach(i=>owe[i]+=rest*(cut[j]-cut[j-1])/D*Math.max(1,Math.floor(P[i].n))/n)}
 const c=owe.map(v=>Math.floor(v*100+1e-6));let left=Math.round(F*100)-c.reduce((a,v)=>a+v,0);for(const i of owe.map((_,i)=>i).sort((a,b)=>P[b].d-P[a].d)){if(left<=0)break;c[i]++;left--}
 const line=(p,i)=>{const n=Math.max(1,Math.floor(p.n));return f(c[i]/100)+(n>1?' for '+n+' people':'')},ul=el('ul');P.forEach((p,i)=>{const li=el('li');li.append(el('strong',{textContent:nm(p,i)+': '}),line(p,i));ul.append(li)});
 const same='Split equally, it would be '+f(F/N)+' a person.';out.replaceChildren(el('h3',{textContent:'Who owes what'}),ul,el('p',{textContent:same}));
 text='The ride was '+f(F)+'.\\n'+P.map((p,i)=>'• '+nm(p,i)+': '+line(p,i)).join('\\n')+'\\nEach stretch is shared by whoever was still in the car.\\nhttps://roamsquad.app/split-taxi-fare/';$('copy').hidden=false};
$('more').onclick=()=>{const l=P[P.length-1];P.push({w:'',n:1,d:l.d+5});rows();names();show()};$('unit').onchange=()=>{rows();show()};['fare','det','dw','dx'].forEach(i=>$(i).addEventListener('input',show));$('tool').onsubmit=e=>e.preventDefault();
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(text);$('said').textContent='Copied. Paste it into your group chat.'}catch{$('said').textContent=text}};rows();names();show();
}
</script>'''
