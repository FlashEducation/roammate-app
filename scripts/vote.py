"""A list of places people can tick, then copy to a group chat as a vote. Used by the trip idea guides."""

def vote(slug, label, places):
    """places: (mood, name, why) in the order to show them."""
    moods = list(dict.fromkeys(m for m, _, _ in places))
    cards = ''.join(f'<li data-m="{m}"><label><input type="checkbox"><span><strong>{n}.</strong> {w}</span></label></li>' for m, n, w in places)
    return f'''
<form class="tool" id="tool" aria-label="{label}">
 <label for="mood">What are you in the mood for?</label><select id="mood"><option value="">Anything</option>''' + ''.join(f'<option>{m}</option>' for m in moods) + f'''</select>
 <ul id="places" class="checks pick" style="margin-top:14px">{cards}</ul>
 <p class="acts"><button type="button" class="btn dark" id="copy">Copy my picks as a vote</button></p><p id="said" role="status">Tick two to five places, then send them to the group.</p>
</form>
<script>
{{
const $=i=>document.getElementById(i),all=[...$('places').children];
$('mood').onchange=()=>all.forEach(x=>x.hidden=!!$('mood').value&&x.dataset.m!==$('mood').value);
$('copy').onclick=async()=>{{const p=all.filter(x=>x.querySelector('input').checked);if(p.length<2){{$('said').textContent='Tick at least two places first.';return}}
 const t='Where are we going? Reply with a number, and one you’d veto.\\n'+p.map((x,i)=>(i+1)+'. '+x.querySelector('strong').textContent.replace(/[.]$/,'')).join('\\n')+'\\nPlaces from https://roamsquad.app/{slug}/';
 try{{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into your group chat.'}}catch{{const a=Object.assign(document.createElement('textarea'),{{value:t,rows:6,readOnly:true,ariaLabel:'Copy this'}});a.style.width='100%';$('said').replaceChildren(a);a.select()}}}};
$('tool').onsubmit=e=>e.preventDefault();
}}
</script>'''
