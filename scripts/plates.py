"""The license plate game: tap the plates you've seen, or print the sheet."""
US = 'Alabama,Alaska,Arizona,Arkansas,California,Colorado,Connecticut,Delaware,Florida,Georgia,Hawaii,Idaho,Illinois,Indiana,Iowa,Kansas,Kentucky,Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,Montana,Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,North Carolina,North Dakota,Ohio,Oklahoma,Oregon,Pennsylvania,Rhode Island,South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Washington,West Virginia,Wisconsin,Wyoming,Washington DC'.split(',')
CA = 'Alberta,British Columbia,Manitoba,New Brunswick,Newfoundland and Labrador,Northwest Territories,Nova Scotia,Nunavut,Ontario,Prince Edward Island,Quebec,Saskatchewan,Yukon'.split(',')
assert len(US) == 51 and len(CA) == 13
box = lambda names: ''.join(f'<li><label><input type="checkbox" value="{n}"><span>{n}</span></label></li>' for n in names)
PLATES = f'''<form class="tool" id="tool" aria-label="License plate game">
<p id="out" role="status"><strong>0 of 51 found</strong></p>
<style>#us,#ca{{display:grid;grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:2px 6px;margin-top:10px}}@media(max-width:480px){{#us,#ca{{font-size:14px}}#us label,#ca label{{gap:8px}}}}@media print{{#us,#ca{{grid-template-columns:repeat(4,1fr)}}#ca{{display:grid!important}}#tool select,#tool label[for=who],#said{{display:none}}}}</style>
<label for="who">Which plates?</label><select id="who"><option value="us">The 50 states and DC</option><option value="all">The states, DC and Canada</option></select>
<ul id="us" class="checks">{box(US)}</ul><ul id="ca" class="checks" hidden>{box(CA)}</ul>
<p class="acts"><button type="submit" class="btn dark">Share our score</button> <button type="button" class="btn plain" id="pr">Print the sheet</button> <button type="button" class="btn plain" id="new">Start again</button></p><p id="said" role="status"></p></form>
<script>
{{
const $=i=>document.getElementById(i),K='roam-plates',box=()=>[...document.querySelectorAll('#us input'+($('who').value==='all'?',#ca input':''))];
let sure=0;
const show=()=>{{$('ca').hidden=$('who').value!=='all';const b=box(),n=b.filter(x=>x.checked).length,s=document.createElement('strong');s.textContent=n+' of '+b.length+' found'+(n===b.length?'. That’s all of them!':'');$('out').replaceChildren(s);return [n,b.length]}};
const save=()=>{{try{{localStorage.setItem(K,JSON.stringify({{w:$('who').value,s:[...document.querySelectorAll('#tool input:checked')].map(x=>x.value)}}))}}catch{{}}}};
try{{const o=JSON.parse(localStorage.getItem(K));if(o){{$('who').value=o.w==='all'?'all':'us';document.querySelectorAll('#tool input').forEach(x=>x.checked=o.s.includes(x.value))}}}}catch{{}}
$('tool').onchange=()=>{{sure=0;$('said').textContent='';show();save()}};
$('pr').onclick=()=>print();
$('new').onclick=()=>{{if(!sure&&document.querySelector('#tool input:checked')){{sure=1;$('said').textContent='This clears your plates. Tap “Start again” once more to do it.';return}}sure=0;document.querySelectorAll('#tool input').forEach(x=>x.checked=false);$('said').textContent='';show();save()}};
$('tool').onsubmit=async e=>{{e.preventDefault();const [n,a]=show(),m=box().filter(x=>!x.checked).map(x=>x.value),t='We’ve found '+n+' of '+a+' license plates.'+(m.length&&m.length<16?' Still looking for '+m.join(', ')+'.':'')+' Beat that: https://roamsquad.app/license-plate-game/';
 if(navigator.share&&matchMedia('(pointer:coarse)').matches){{try{{await navigator.share({{text:t}})}}catch{{}}return}}
 try{{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into the group chat.'}}catch{{$('said').textContent=t}}}};
show();
}}
</script>'''
