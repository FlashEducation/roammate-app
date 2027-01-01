"""The school break matcher and the list of districts, from districts_data.py."""
import datetime as D, json
from districts_data import ROWS

COUNT = len(ROWS)
NAMES = {'AK': 'Alaska', 'AL': 'Alabama', 'AR': 'Arkansas', 'AZ': 'Arizona', 'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut', 'DC': 'Washington, DC', 'DE': 'Delaware', 'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'IA': 'Iowa', 'ID': 'Idaho', 'IL': 'Illinois', 'IN': 'Indiana', 'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana', 'MA': 'Massachusetts', 'MD': 'Maryland', 'ME': 'Maine', 'MI': 'Michigan', 'MN': 'Minnesota', 'MO': 'Missouri', 'MS': 'Mississippi', 'MT': 'Montana', 'NC': 'North Carolina', 'ND': 'North Dakota', 'NE': 'Nebraska', 'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico', 'NV': 'Nevada', 'NY': 'New York', 'OH': 'Ohio', 'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina', 'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VA': 'Virginia', 'VT': 'Vermont', 'WA': 'Washington', 'WI': 'Wisconsin', 'WV': 'West Virginia', 'WY': 'Wyoming'}
CANADA = {'AB': 'Alberta', 'BC': 'British Columbia', 'MB': 'Manitoba', 'NB': 'New Brunswick', 'NL': 'Newfoundland and Labrador', 'NS': 'Nova Scotia', 'ON': 'Ontario', 'QC': 'Quebec', 'SK': 'Saskatchewan'}
US = [r for r in ROWS if r[2] in NAMES]
day = D.date.fromisoformat
def span(a, b):
    a, b = day(a), day(b)
    return f'{a:%B} {a.day} to ' + (f'{b.day}' if a.month == b.month else f'{b:%B} {b.day}')
# How many US districts are off for at least three weekdays in the week starting on each Monday.
def off(monday):
    week = [monday + D.timedelta(i) for i in range(5)]
    return sum(sum(day(r[3]) <= d <= day(r[4]) for d in week) >= 3 for r in US)
MONDAYS = [D.date(2027, 3, 1) + D.timedelta(7 * i) for i in range(8)]
WEEKLY = {m: off(m) for m in MONDAYS}
# Off in the week before Easter, the week after, or both.
EASTER = sum(any(sum(day(r[3]) <= m + D.timedelta(i) <= day(r[4]) for i in range(5)) >= 3 for m in MONDAYS[3:5]) for r in US)

def options(picked):
    groups = ''
    for codes in (NAMES, CANADA):
        for k, v in sorted(codes.items(), key=lambda x: x[1]):
            o = ''.join(f'<option value="{a}/{b}"{" selected" if n == picked else ""}>{n}</option>' for n, _, s, a, b, _, _ in ROWS if s == k)
            groups += f'<optgroup label="{v}">{o}</optgroup>' if o else ''
    return groups

def listed(codes):
    out = ''
    for k, v in sorted(codes.items(), key=lambda x: x[1]):
        rows = [r for r in ROWS if r[2] == k]
        if rows:
            out += f'<li><strong>{v}.</strong> ' + '. '.join(f'<a href="{u}" rel="noopener">{n}</a>: {span(a, b)}' + (f' (also {x})' if x else '') for n, _, _, a, b, x, u in rows) + '.</li>'
    return f'<ul>{out}</ul>'

HEAD = f'''<h2 id="schools">Spring break 2027 dates for {COUNT} school districts</h2>
<p>Two families, two schools, two different weeks off. Check that before you look at a single house.</p>
'''
TOOL = f'''<form class="tool" id="schoolbox" aria-label="Do your school breaks match?">
 <div class="pair" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr))"><div><label for="ourschool">Your schools</label><select id="ourschool">{options('Cobb County')}</select></div><div><label for="theirschool">Their schools</label><select id="theirschool">{options('Chicago')}</select></div></div>
 <div id="schoolsaid" role="status" style="margin-top:18px"></div>
</form>
''' + '''<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),D=s=>new Date(s+'T12:00:00'),say=d=>d.toLocaleDateString('en-US',{month:'long',day:'numeric'}),add=(d,n)=>{const x=new Date(d);x.setDate(x.getDate()+n);return x};
const wide=([a,b])=>[a.getDay()===1?add(a,-2):a,b.getDay()===5?add(b,2):b],get=s=>s.value.split('/').map(D),name=s=>s.selectedOptions[0].text;
const show=()=>{const a=wide(get($('ourschool'))),b=wide(get($('theirschool'))),from=new Date(Math.max(a[0],b[0])),to=new Date(Math.min(a[1],b[1])),n=Math.round((to-from)/864e5)+1,same=name($('ourschool'))===name($('theirschool'));
 const head=n<1?'No days in common.':n<4?'Only '+n+(n===1?' day':' days')+' in common: '+say(from)+(n>1?' to '+say(to):'')+'.':'You’re both off for '+n+' days: '+say(from)+' to '+say(to)+'.';
 const tip=n<1?'Spring break won’t work for both of you. Try Memorial Day weekend, May 29 to 31, or go in summer.':n<4?'Enough for a weekend somewhere between you.':'That counts the weekends. Book the house before somebody else’s cousins do.';
 $('schoolsaid').replaceChildren(el('strong',{className:'big',textContent:head}),el('p',{textContent:tip,style:'margin-top:8px'}),...(same?[]:[$('ourschool'),$('theirschool')].map(s=>el('p',{textContent:name(s)+': '+wide(get(s)).map(say).join(' to ')+', with weekends.'}))))};
$('schoolbox').oninput=show;$('schoolbox').onsubmit=e=>e.preventDefault();show();
}
</script>'''
TABLE = HEAD + TOOL + f'''
<p>Easter is March 28, and {EASTER} of the {len(US)} US districts on our list take the week before it or the week after. Houses near a beach or a theme park tend to go first for those two weeks.</p>
{listed(NAMES)}
<h3>March break in Canada</h3>
{listed(CANADA)}
<p>These are first and last weekdays, from each district’s or province’s own calendar on January 1, 2027. Good Friday is counted if it touches the break. Snow days can eat into a break, and some schools keep their own calendar, so ask yours before you pay. College students in the group? Here are <a href="../solo-spring-break/">their dates</a>. You can also <a href="../data/spring-break-2027-school-districts.csv" download>download this list as a spreadsheet</a>.</p>
'''
# What the family page shows once the dates have a page of their own.
SHORT = HEAD + TOOL + '<p>Every date, state by state, with a link to each calendar: <a href="../school-spring-break-dates/">school spring break dates for 2027</a>.</p>\n'
if __name__ == '__main__':
    print(COUNT, len(US), {str(k): v for k, v in WEEKLY.items()}, EASTER)
