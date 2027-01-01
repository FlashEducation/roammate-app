"""Who's off in which ski week, 2027. Dates from each government or council page, read January 1, 2027. Next winter: new dates, new weeks."""
import json

# who, first day off, last day off (month, day), what it does: 2 big crowds, 1 some
NA = [('Martin Luther King Jr. weekend', (1, 16), (1, 18), 2), ('Presidents’ Day weekend', (2, 13), (2, 15), 2), ('Family Day weekend in much of Canada', (2, 13), (2, 15), 2), ('Lunar New Year holiday in China', (2, 5), (2, 13), 1),
      ('Quebec City schools', (2, 27), (3, 7), 1), ('many US colleges', (3, 6), (3, 28), 2), ('Ontario schools', (3, 13), (3, 21), 2), ('many schools in British Columbia', (3, 13), (3, 29), 1), ('Easter weekend', (3, 26), (3, 29), 1)]
ALPS = [('schools in Vienna and Lower Austria', (1, 30), (2, 7), 1), ('schools in Berlin', (1, 30), (2, 7), 1), ('schools in Paris and Toulouse', (2, 6), (2, 21), 2), ('schools in Bavaria', (2, 6), (2, 14), 2), ('schools in Saxony', (2, 6), (2, 21), 1), ('schools in Milan and Turin, for a few days', (2, 6), (2, 10), 1),
        ('schools in Lyon and Bordeaux', (2, 13), (2, 28), 2), ('most schools in England', (2, 13), (2, 21), 2), ('schools in Salzburg, Tyrol and Vorarlberg', (2, 13), (2, 21), 1), ('schools in the south of the Netherlands', (2, 13), (2, 21), 1), ('schools in Geneva', (2, 13), (2, 21), 1),
        ('schools in Marseille, Nice and Lille', (2, 20), (3, 7), 2), ('schools in the rest of the Netherlands', (2, 20), (2, 28), 1), ('schools in Hamburg', (2, 27), (3, 14), 1),
        ('schools in Austria', (3, 20), (3, 29), 2), ('schools in Bavaria', (3, 20), (4, 4), 1), ('Easter weekend', (3, 26), (3, 29), 2), ('schools in Paris and Toulouse', (4, 3), (4, 18), 1), ('schools in Lyon and Bordeaux', (4, 10), (4, 25), 1)]

WEEKS = '''
<form class="tool" id="weeks" aria-label="Who else is off in your ski week">
 <div class="pair"><div><label for="hills">Where are you skiing?</label><select id="hills"><option value="0">US and Canada</option><option value="1">The Alps</option></select></div><div><label for="wk">Which week?</label><select id="wk"></select></div></div>
 <div id="crowd" role="status" style="margin-top:14px"></div>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),DAY=864e5,M=['January','February','March','April'],on=a=>Date.UTC(2027,a[0]-1,a[1]),md=t=>M[new Date(t).getUTCMonth()]+' '+new Date(t).getUTCDate(),D=''' + json.dumps([NA, ALPS], ensure_ascii=False, separators=(',', ':')) + ''',W=[];
const now=Date.now();for(let t=on([1,9]);t<=on([4,10]);t+=7*DAY)if(t+7*DAY>now)W.push(t);if(!W.length)W.push(on([4,10]));
/* a week runs Saturday to Saturday, so people who go home that first weekend don't count */
const who=(h,t)=>D[h].filter(r=>on(r[1])<t+7*DAY&&on(r[2])>=t+2*DAY),score=l=>l.reduce((n,r)=>n+r[3],0),quiet=h=>W.filter(t=>!who(h,t).length);
W.forEach((t,i)=>$('wk').append(el('option',{value:i,textContent:md(t)+' to '+md(t+7*DAY)})));
const show=()=>{const h=+$('hills').value,t=W[+$('wk').value],l=who(h,t),n=score(l),q=quiet(h).filter(x=>x!==t).slice(0,3);
 $('crowd').replaceChildren(el('strong',{textContent:!l.length?'None of the holidays we checked fall in this week.':n>3?'Expect crowds.':n>1?'Expect it to be busier, most of all at the weekend.':'Only one holiday we know of.'}));
 if(l.length)$('crowd').append(el('p',{textContent:'Off that week:'}),el('ul'));
 if(l.length)$('crowd').lastChild.append(...l.map(r=>el('li',{textContent:r[0][0].toUpperCase()+r[0].slice(1)+', '+md(on(r[1]))+' to '+md(on(r[2]))})));
 if(q.length)$('crowd').append(el('p',{textContent:(l.length?'With nobody on our list off: ':'Also free of holidays: ')+q.map(x=>'the week of '+md(x)).join(', ')+'.'}))};
$('weeks').oninput=show;$('weeks').onsubmit=e=>e.preventDefault();show();
}
</script>'''
