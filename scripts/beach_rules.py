"""All four beach rules for one town in one place: canopy, alcohol, fire and dogs. Everything comes from the other four beach files."""
import html, re
import beach_shade as sh, beach_drinks as dr, beach_fires as fi, beach_dogs as do
# state, name to show, then the name used in each file: canopy, alcohol, fire, dogs. None = no rule found
T = [
 ('Alabama', 'Gulf Shores', 'Gulf Shores', 'Gulf Shores', 'Gulf Shores', 'Gulf Shores'),
 ('Alabama', 'Orange Beach', 'Orange Beach', 'Orange Beach', 'Orange Beach', 'Orange Beach'),
 ('California', 'Coronado', 'Coronado', 'Coronado', 'Coronado', 'Coronado'),
 ('California', 'Huntington Beach', 'Huntington Beach, city beach', 'Huntington Beach', 'Huntington Beach, city beach', 'Huntington Beach, city beach'),
 ('California', 'Newport Beach', 'Newport Beach', 'Newport Beach', 'Newport Beach', 'Newport Beach'),
 ('California', 'San Diego', 'San Diego, city beaches', 'San Diego and Mission Bay', 'San Diego, city beaches', 'San Diego, city beaches'),
 ('California', 'Santa Monica', None, 'Santa Monica', 'Santa Monica', 'Santa Monica'),
 ('Delaware', 'Bethany Beach', 'Bethany Beach', 'Bethany Beach', 'Bethany Beach', 'Bethany Beach'),
 ('Delaware', 'Fenwick Island', 'Fenwick Island', 'Fenwick Island', 'Fenwick Island', 'Fenwick Island'),
 ('Delaware', 'Rehoboth Beach', 'Rehoboth Beach', 'Rehoboth Beach', 'Rehoboth Beach', 'Rehoboth Beach'),
 ('Florida', '30A and South Walton', 'Walton County and 30A, public beaches', 'South Walton and 30A', 'South Walton and 30A', 'South Walton and 30A'),
 ('Florida', 'Clearwater Beach', 'Clearwater Beach', 'Clearwater Beach', 'Clearwater Beach', 'Clearwater Beach'),
 ('Florida', 'Cocoa Beach', 'Cocoa Beach', None, 'Cocoa Beach', 'Cocoa Beach'),
 ('Florida', 'Daytona Beach and New Smyrna Beach', None, 'Daytona, New Smyrna and the rest of Volusia County', 'Daytona, New Smyrna and the rest of Volusia County', 'Daytona, New Smyrna and the rest of Volusia County'),
 ('Florida', 'Destin', 'Destin, city beaches', None, 'Destin', 'Destin'),
 ('Florida', 'Fort Lauderdale', 'Fort Lauderdale', 'Fort Lauderdale', None, 'Fort Lauderdale'),
 ('Florida', 'Miami Beach', 'Miami Beach', 'Miami Beach', None, 'Miami Beach'),
 ('Florida', 'Panama City Beach', 'Panama City Beach', 'Panama City Beach', 'Panama City Beach', 'Panama City Beach'),
 ('Florida', 'Pensacola Beach', 'Pensacola Beach', 'Pensacola Beach', 'Pensacola Beach', 'Pensacola Beach'),
 ('Georgia', 'Tybee Island', 'Tybee Island', None, 'Tybee Island', 'Tybee Island'),
 ('Maryland', 'Assateague Island', 'Assateague Island National Seashore', 'Assateague Island, Maryland side', 'Assateague Island, Maryland side', 'Assateague Island, Maryland side'),
 ('Maryland', 'Ocean City, Maryland', 'Ocean City', 'Ocean City', 'Ocean City', 'Ocean City'),
 ('New Jersey', 'Cape May', '?The city’s own pages disagree about tents in summer, so ask first.', 'Cape May', 'Cape May', 'Cape May'),
 ('New Jersey', 'Ocean City, New Jersey', 'Ocean City', 'Ocean City', 'Ocean City', 'Ocean City'),
 ('North Carolina', 'Cape Hatteras National Seashore', 'Cape Hatteras National Seashore', 'Cape Hatteras National Seashore', 'Cape Hatteras National Seashore', 'Cape Hatteras National Seashore'),
 ('North Carolina', 'Carolina Beach', None, 'Carolina Beach', 'Carolina Beach', 'Carolina Beach'),
 ('North Carolina', 'Duck', 'Duck', None, 'Duck', 'Duck'),
 ('North Carolina', 'Emerald Isle', 'Emerald Isle', 'Emerald Isle', 'Emerald Isle', 'Emerald Isle'),
 ('North Carolina', 'Nags Head', 'Nags Head', None, 'Nags Head', 'Nags Head'),
 ('North Carolina', 'Oak Island', 'Oak Island', None, 'Oak Island', 'Oak Island'),
 ('North Carolina', 'Wrightsville Beach', 'Wrightsville Beach', 'Wrightsville Beach', 'Wrightsville Beach', 'Wrightsville Beach'),
 ('South Carolina', 'Folly Beach', 'Folly Beach', 'Folly Beach', 'Folly Beach', 'Folly Beach'),
 ('South Carolina', 'Hilton Head Island', 'Hilton Head Island', 'Hilton Head Island', 'Hilton Head Island', 'Hilton Head Island'),
 ('South Carolina', 'Isle of Palms', 'Isle of Palms', 'Isle of Palms', 'Isle of Palms', 'Isle of Palms'),
 ('South Carolina', 'Myrtle Beach', 'Myrtle Beach', 'Myrtle Beach', 'Myrtle Beach', 'Myrtle Beach'),
 ('South Carolina', 'North Myrtle Beach', 'North Myrtle Beach', 'North Myrtle Beach', 'North Myrtle Beach', 'North Myrtle Beach'),
 ('Texas', 'Galveston', 'Galveston, Stewart Beach and East Beach', 'Galveston', 'Galveston', 'East Beach, Galveston'),
 ('Texas', 'Port Aransas', None, 'Port Aransas', 'Port Aransas', 'Port Aransas'),
 ('Texas', 'South Padre Island', None, None, 'South Padre Island', 'South Padre Island'),
 ('Virginia', 'Virginia Beach', None, 'Virginia Beach', 'Virginia Beach', 'Virginia Beach, 1st to 42nd Street'),
]
TOWN_COUNT = len(T)


def one(rows, state, name): return next(r for r in rows if r[0] == state and r[1] == name)


def lines(st, c, a, f, d):
    out = []
    if c and c[0] == '?': out.append(('Canopy', None, '', c[1:]))
    elif c: r = one(sh.B, st, c); out.append(('Canopy', r[5], sh.rule(r[2], r[3]), r[4]))
    else: out.append(('Canopy', None, '', ''))
    if a: r = one(dr.D, st, a); out.append(('Alcohol', r[4], dr.W[r[2]], r[3]))
    else: out.append(('Alcohol', None, '', ''))
    if f: r = one(fi.F, st, f); out.append(('Fire', r[4], fi.W[r[2]], r[3]))
    else: out.append(('Fire', None, '', ''))
    r = one(do.D, st, d); out.append(('Dogs', r[7], re.sub('</?strong>', '', do._rule(r)), r[6]))
    return out


def li(label, url, answer, note):
    if not url: return f'<li><strong>{label}:</strong> {note or "We couldn’t find an official rule. Ask the beach patrol."}</li>'
    return f'<li><strong><a href="{html.escape(url)}" rel="noopener">{label}</a>:</strong> {answer.rstrip(".")}. {note}</li>'


def slug(n): return re.sub('[^a-z0-9]+', '-', n.lower()).strip('-')


TOWN_RULES = '<div id="towns">' + ''.join(f'<section id="{slug(n)}"><h3>{n}{"" if st in n else ", " + st}</h3><ul>' + ''.join(li(*x) for x in lines(st, *k)) + '</ul></section>' for st, n, *k in T) + '</div>'
TOWN_TOOL = '''<form class="tool" id="tool" aria-label="Beach rules by town">
<label for="town">Which beach?</label><select id="town"><option value="">Choose a beach</option>''' + ''.join(f'<option value="{slug(n)}">{n}{"" if st in n else ", " + st}</option>' for st, n, *k in T) + '''</select>
<div id="out" role="status"></div><p class="acts"><button type="submit" class="btn dark" id="copy" hidden>Copy for the group</button></p><p id="said" role="status"></p></form>
<script>
addEventListener('DOMContentLoaded',()=>{
const $=i=>document.getElementById(i);let text='';
const show=()=>{const v=$('town').value,s=v&&$(v);$('said').textContent='';$('out').replaceChildren();$('copy').hidden=!s;if(!s)return;const h=s.querySelector('h3'),u=s.querySelector('ul');$('out').append(h.cloneNode(true),u.cloneNode(true));text=h.textContent+', beach rules:\\n'+[...u.children].map(l=>'• '+l.textContent).join('\\n')+'\\nhttps://roamsquad.app/beach-rules-by-town/#'+v};
$('town').onchange=()=>{show();history.replaceState(null,'',$('town').value?'#'+$('town').value:location.pathname)};
$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText(text);$('said').textContent='Copied. Send it to whoever’s packing the car.'}catch{$('said').textContent=text}};
const h=location.hash.slice(1);if([...$('town').options].some(o=>h&&o.value===h)){$('town').value=h;show()}
});
</script>'''
