"""Where dogs are allowed on the beach, by date. Each rule comes from the town's, county's, state's or park's own site, or its official visitor site, January 1, 2027."""
import html, json
# season: first and last day, as MMDD, or M (Memorial Day) or L (Labor Day) plus or minus days. '' = same all year
# then the rule in season, the rule outside it: yes, no, part (only in some places, or with a license), or the hours when dogs may come
W = {'yes': 'Yes', 'no': 'No', 'part': 'Only in some places'}
D = [
 ('Alabama', 'Gulf Shores', '', '', 'no', 'no', 'Leashed dogs can walk on the lawn at Gulf Place.', 'https://gulfshoresal.gov/m/faq?cat=0'),
 ('Alabama', 'Orange Beach', '', '', 'no', 'no', 'There’s a dog park in town.', 'https://www.orangebeachal.gov/faq.aspx?qid=142'),
 ('California', 'Carmel Beach', '', '', 'yes', 'yes', 'No leash needed if your dog comes when it’s called.', 'https://ci.carmel.ca.us/notification/information-carmel-beach-rules'),
 ('California', 'Coronado', '', '', 'part', 'part', 'Dog Beach, where they can run free. Leash until you’re there.', 'https://www.coronado.ca.us/757/Dogs'),
 ('California', 'Huntington Beach, city beach', '', '', 'part', 'part', 'Dog Beach only.', 'https://www.huntingtonbeachca.gov/departments/parks_recreation/beach_information/index.php'),
 ('California', 'Los Angeles County beaches', '', '', 'no', 'no', '', 'https://beaches.lacounty.gov/la-county-beach-rules/'),
 ('California', 'Newport Beach', '', '', 'before 10 a.m. and after 4:30 p.m.', 'before 10 a.m. and after 4:30 p.m.', 'On a leash of 6 feet or less.', 'https://www.newportbeachca.gov/how-do-i-/find/beach-information'),
 ('California', 'San Diego, city beaches', '0401', '1031', 'before 9 a.m. and after 6 p.m.', 'before 9 a.m. and after 4 p.m.', 'On a leash. Dog Beach and Fiesta Island take dogs all day.', 'https://www.sandiego.gov/lifeguards/safety/bchreg'),
 ('California', 'Santa Monica', '', '', 'no', 'no', 'Not on the sand or in the water. On a leash, they can walk the paved path.', 'https://www.santamonica.com/things-to-do/santa-monica-beach/'),
 ('California', 'Seal Beach', '', '', 'no', 'no', '', 'https://www.sealbeachca.gov/Departments/Marine-Safety-Lifeguards/Beach-Rules'),
 ('Delaware', 'Bethany Beach', '0515', '0930', 'no', 'yes', '', 'https://www.townofbethanybeach.com/explore/beach/beach_boardwalk_regulations.php'),
 ('Delaware', 'Dewey Beach', 'M-2', 'L+6', 'before 9:30 a.m. and after 5:30 p.m.', 'yes', 'Your dog needs a town license first.', 'https://www.townofdeweybeach.gov/FAQ'),
 ('Delaware', 'Fenwick Island', '0501', '0930', 'no', 'yes', '', 'https://fenwickisland.delaware.gov/beach-rules-regulations/'),
 ('Delaware', 'Rehoboth Beach', '0515', '0915', 'no', 'yes', 'On a leash.', 'https://www.rehobothbeachde.gov/164/Beach-Boardwalk-Rules'),
 ('Florida', 'Clearwater Beach', '', '', 'no', 'no', '', 'https://www.myclearwater.com/Visit-the-Beach/Clearwater-Beach-Rules-Information'),
 ('Florida', 'Cocoa Beach', '', '', 'part', 'part', 'Only in the marked dog area, on a leash of 10 feet or less.', 'https://www.cityofcocoabeach.com/192/Beach-Guidelines'),
 ('Florida', 'Daytona, New Smyrna and the rest of Volusia County', '', '', 'part', 'part', 'Only on the marked dog beaches.', 'https://www.volusia.org/services/public-protection/beach-safety/dogs-on-beach.stml'),
 ('Florida', 'Destin', '', '', 'no', 'no', 'Nor on the rest of Okaloosa County’s beaches. There’s a dog park in town.', 'https://www.cityofdestin.com/FAQ.aspx?QID=75'),
 ('Florida', 'Fort Lauderdale', '', '', 'part', 'part', 'Only at Canine Beach, just north of Sunrise Boulevard, with a paid permit and at set hours.', 'https://www.parks.fortlauderdale.gov/parks/dog-friendly-places'),
 ('Florida', 'Gulf Islands National Seashore', '', '', 'no', 'no', 'Leashed dogs can use the trails.', 'https://www.nps.gov/guis/planyourvisit/pets.htm'),
 ('Florida', 'Miami Beach', '', '', 'part', 'part', 'Only at the marked dog beach, at set hours.', 'https://www.miamibeachfl.gov/city-hall/parks-and-recreation/parks-facilities-directory/north-beach-bark-beach/'),
 ('Florida', 'Okaloosa Island and the county beach parks', '', '', 'no', 'no', '', 'https://www.myokaloosa.com/ps/park-ranger'),
 ('Florida', 'Panama City Beach', '', '', 'part', 'part', 'Only at Dog Beach, west of the city pier, by beach accesses 56 and 57. On a leash.', 'https://www.pcbfl.gov/179/Dogs'),
 ('Florida', 'Pensacola Beach', '', '', 'part', 'part', 'Only in the beach dog parks.', 'https://myescambia.com/pensacola-beach/beach-laws'),
 ('Florida', 'South Walton and 30A', '', '', 'no', 'no', 'Only people who live or own a home in the county can get a dog permit.', 'https://www.mywaltonfl.gov/1487/Code-Compliance-FAQ'),
 ('Georgia', 'Jekyll Island', '', '', 'yes', 'yes', 'On a leash. Not on the stretch near the southern end, where birds and turtles nest.', 'https://www.jekyllisland.com/visiting/safety-tips/'),
 ('Georgia', 'Tybee Island', '', '', 'no', 'no', 'The fine is $300.', 'https://www.cityoftybee.org/402/Beach-Rules-and-Parking-Information'),
 ('Hawaii', 'State park beaches', '', '', 'no', 'no', '', 'https://dlnr.hawaii.gov/dsp/park-rules/'),
 ('Illinois', 'Chicago’s lake beaches', '', '', 'part', 'part', 'Only in the marked dog areas.', 'https://www.chicagoparkdistrict.com/facilities/beaches'),
 ('Maine', 'Old Orchard Beach', '0515', 'L', 'before 9 a.m. and after 5 p.m.', 'yes', 'In the evening, on a leash.', 'https://www.oobmaine.com/department/town-clerk/dogs-in-oob/'),
 ('Maine', 'Sand Beach, Acadia', '0615', '0915', 'no', 'yes', 'On a leash of 6 feet or less.', 'https://www.nps.gov/thingstodo/swim-sand-beach.htm'),
 ('Maine', 'Wells', '0616', '0915', 'before 8 a.m. and after 6 p.m.', 'yes', 'On a leash from April to the middle of June.', 'https://www.wellstown.org/880/Animal-Control'),
 ('Maryland', 'Assateague Island, Maryland side', '', '', 'yes', 'yes', 'On a leash of 6 feet or less, away from the lifeguards. On the Virginia side dogs aren’t allowed, even in the car.', 'https://www.nps.gov/asis/planyourvisit/pets.htm'),
 ('Maryland', 'Ocean City', '0501', '0930', 'no', 'yes', '', 'https://www.ococean.com/stay/pet-friendly/'),
 ('Massachusetts', 'Cape Cod National Seashore', '0401', '1015', 'part', 'yes', 'In season, not where lifeguards work or birds are nesting.', 'https://www.nps.gov/caco/planyourvisit/pets.htm'),
 ('New Jersey', 'Asbury Park', '', '', 'part', 'part', 'Dog Beach only. From May 16 to September 14, that’s 6 p.m. to 8:30 a.m.', 'https://www.cityofasburypark.com/521/Dogs-Dog-Beach-Rules'),
 ('New Jersey', 'Cape May', '0516', '0914', 'no', 'yes', 'On a leash.', 'https://ecode360.com/38176084'),
 ('New Jersey', 'Manasquan', '0416', '0930', 'no', 'yes', 'On a leash.', 'https://www.manasquan-nj.gov/beach-faq'),
 ('New Jersey', 'Ocean City', '0501', '0930', 'no', 'yes', 'On a leash. The far north end closes to dogs earlier, from March 1.', 'https://www.ocnj.us/beach-faqs'),
 ('North Carolina', 'Cape Hatteras National Seashore', '', '', 'yes', 'yes', 'On a leash of 6 feet or less, outside the nesting areas.', 'https://www.nps.gov/caha/faqs.htm'),
 ('North Carolina', 'Carolina Beach', '0401', '0930', 'before 9 a.m. and after 5 p.m.', 'yes', 'On a leash.', 'https://www.carolinabeach.gov/293/Pet-Rules'),
 ('North Carolina', 'Duck', '', '', 'yes', 'yes', 'No leash needed while you’re watching them.', 'https://ducknc.gov/recreation-special-events/our-beach/'),
 ('North Carolina', 'Emerald Isle', '', '', 'yes', 'yes', 'On a leash, in the water too.', 'https://www.emeraldisle-nc.org/FAQ.aspx?QID=105'),
 ('North Carolina', 'Kill Devil Hills', 'M', 'L', 'before 9 a.m. and after 6 p.m.', 'yes', '', 'https://www.kdhnc.com/935/Animal-Control'),
 ('North Carolina', 'Kitty Hawk', '', '', 'yes', 'yes', 'In summer, on a short leash from 10 a.m. to 6 p.m.', 'https://www.kittyhawknc.gov/animals-kitty-hawk/'),
 ('North Carolina', 'Kure Beach', '0401', '0930', 'before 9 a.m. and after 5 p.m.', 'yes', 'On a leash.', 'https://www.townofkurebeach.org/police-department/faqs'),
 ('North Carolina', 'Nags Head', '', '', 'yes', 'yes', 'On a leash.', 'https://nagsheadnc.gov/faq.aspx?qid=113'),
 ('North Carolina', 'North Topsail Beach', '', '', 'yes', 'yes', 'On a leash.', 'https://www.northtopsailbeachnc.gov/215/Beach-Rules-Activities'),
 ('North Carolina', 'Oak Island', '', '', 'yes', 'yes', 'On a leash from March 16 to October 15. Keep them out of the surf.', 'https://www.oakislandnc.gov/Residents-Visitors/Animals-Pets'),
 ('North Carolina', 'Southern Shores', '0515', '0915', 'before 9 a.m. and after 6 p.m.', 'yes', 'On a leash.', 'https://www.southernshores-nc.gov/273/Beach-Rules'),
 ('North Carolina', 'Sunset Beach', 'M-3', 'L', 'before 9 a.m. and after 6 p.m.', 'yes', 'On a leash of 10 feet or less.', 'https://sunsetbeachnc.gov/index.asp?SEC=08F4DFC6-AA7D-46BA-B54B-0E546F9EBBC6'),
 ('North Carolina', 'Topsail Beach', '', '', 'yes', 'yes', 'On a leash from May 15 to September 30.', 'https://topsailbeachnc.gov/About-Topsail-Beach/FAQS/are-dogs-allowed-on-the-beach'),
 ('North Carolina', 'Wrightsville Beach', '0401', '0930', 'no', 'yes', 'On a leash. The town was looking at new rules in 2026, so check.', 'https://www.townofwrightsvillebeach.com/DocumentCenter/View/85/Dog-Flyer-and-Animal-Control-Brochure-PDF'),
 ('South Carolina', 'Folly Beach', '0501', '0930', 'before 10 a.m. and after 6 p.m.', 'yes', 'On a leash. Never on the pier.', 'https://cityoffollybeach.com/visitors/beach_access.php'),
 ('South Carolina', 'Hilton Head Island', 'M-3', 'L', 'before 10 a.m. and after 5 p.m.', 'yes', 'In April, May and September, on a leash in the daytime.', 'https://hiltonheadislandsc.gov/our_island/beach/animals_on_the_beach.php'),
 ('South Carolina', 'Isle of Palms', '', '', 'yes', 'yes', 'On a leash. Bring the rabies certificate.', 'https://www.iop.net/beach-rules'),
 ('South Carolina', 'Myrtle Beach', '0501', 'L', 'before 10 a.m. and after 5 p.m.', 'yes', 'On a leash of 7 feet or less.', 'https://www.cityofmyrtlebeach.com/i_want_to/learn_about/beach_conditions.php'),
 ('South Carolina', 'North Myrtle Beach', '0515', 'L', 'before 10 a.m. and after 4 p.m.', 'yes', 'On a leash of 7 feet or less.', 'https://www.nmb.us/179/Beach-Ordinances'),
 ('Texas', 'Corpus Christi', '', '', 'yes', 'yes', 'On a leash, or close by and listening.', 'https://www.corpuschristitx.gov/department-directory/parks-and-recreation/beaches/beach-rules/'),
 ('Texas', 'East Beach, Galveston', '', '', 'yes', 'yes', 'On a leash.', 'https://www.galveston.com/whattodo/outdoorfun/beaches/eastbeach/'),
 ('Texas', 'Padre Island National Seashore', '', '', 'yes', 'yes', 'On a leash of 6 feet or less. Not right in front of the visitor center.', 'https://www.nps.gov/pais/planyourvisit/pets.htm'),
 ('Texas', 'Port Aransas', '', '', 'yes', 'yes', 'On a leash. Coyotes live nearby.', 'https://www.portaransas.org/blog/stories/post/top-10-faqs-of-port-aransas/'),
 ('Texas', 'South Padre Island', '', '', 'yes', 'yes', 'On a leash.', 'https://www.myspi.org/egov/documents/1750272727_19068.pdf'),
 ('Virginia', 'Virginia Beach, 1st to 42nd Street', 'M-3', 'L', 'no', 'yes', 'In summer, try north of 42nd Street, or Croatan and Sandbridge, before 10 a.m. or after 6 p.m.', 'https://virginiabeach.gov/connect/blog/ocean-safety-beach-rules'),
 ('Washington', 'Seattle’s city beaches', '', '', 'no', 'no', 'Not even on a leash.', 'https://parkways.seattle.gov/2017/05/25/dogs-must-leash-parks/'),
 ('Washington', 'The ocean beaches', '', '', 'yes', 'yes', 'No leash needed if you have good control.', 'https://parks.wa.gov/node/3347'),
]
DOG_COUNT = len(D)
DOG_STATES = list(dict.fromkeys(d[0] for d in D))
DOG_NEVER = sum(d[4] == d[5] == 'no' for d in D)
DOG_ALWAYS = sum(d[4] == d[5] == 'yes' for d in D)
assert [d[0] for d in D] == sorted(d[0] for d in D) and all(d[7].startswith('https://') and bool(d[2]) == bool(d[3]) for d in D)
assert len({d[7] for d in D}) == len(D)
_M = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
_N = {'M': 'Memorial Day', 'M-2': 'the Saturday before Memorial Day', 'M-3': 'the Friday before Memorial Day', 'L': 'Labor Day', 'L+6': 'the Sunday after Labor Day'}
def _day(x): return _N[x] if x in _N else f'{_M[int(x[:2])]} {int(x[2:])}'
def _up(x): return W.get(x) or x[0].upper() + x[1:]
def _rule(d):
    if not d[2]: return f'<strong>{_up(d[4])}</strong>' + ('' if d[4] in W else ', all year')
    return f'<strong>{_up(d[4])}</strong>, {_day(d[2])} to {_day(d[3])}. Other dates: {W[d[5]].lower() if d[5] in W else d[5]}'
DOG_TABLE = '<table><thead><tr><th scope="col">Beach</th><th scope="col">Dogs?</th><th scope="col">What to know</th></tr></thead><tbody>' + ''.join(
    f'<tr><th colspan="3" scope="colgroup">{s}</th></tr>' + ''.join(f'<tr><td><a href="{html.escape(d[7])}" rel="noopener">{d[1]}</a></td><td>{_rule(d)}</td><td>{d[6]}</td></tr>' for d in D if d[0] == s) for s in DOG_STATES) + '</tbody></table>'
DOG_TOOL = '''<form class="tool" id="tool" aria-label="Is my dog allowed on this beach?">
<label for="st">Which state?</label><select id="st"><option value="">All of them</option>''' + ''.join(f'<option>{s}</option>' for s in DOG_STATES) + '''</select>
<label for="when" style="margin-top:14px">Which day?</label><input id="when" type="date">
<div id="out" role="status"></div><p class="acts"><button type="submit" class="btn dark">Copy for the group</button></p><p id="said" role="status"></p></form>
<script>
{
const D=''' + json.dumps([d[:7] for d in D], ensure_ascii=False, separators=(',', ':')) + ''',$=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),H=[['yes','Yes, all day'],['hours','At certain hours'],['part','Only in some places'],['no','Not that day']];let text='';
const day=(y,c)=>{if(/^\\d/.test(c))return new Date(y,+c.slice(0,2)-1,+c.slice(2));const d=c[0]==='M'?new Date(y,4,31):new Date(y,8,1);while(d.getDay()!==1)d.setDate(d.getDate()+(c[0]==='M'?-1:1));d.setDate(d.getDate()+(+c.slice(1)||0));return d};
const rule=(d,t)=>!d[2]||(t>=day(t.getFullYear(),d[2])&&t<=day(t.getFullYear(),d[3]))?d[4]:d[5],iso=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
function show(){const o=$('out'),v=$('when').value.split('-').map(Number),s=$('st').value;if(v.length<3||v[0]<2000){o.replaceChildren(el('p',{textContent:'Pick a day.'}));text='';return}
 const t=new Date(v[0],v[1]-1,v[2]),L=D.filter(d=>!s||d[0]===s).map(d=>({d,r:rule(d,t)})),k=r=>['yes','no','part'].includes(r)?r:'hours',ok=L.filter(x=>x.r!=='no').length,on=t.toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric'}),name=x=>x.d[1]+(s?'':', '+x.d[0]);
 o.replaceChildren(el('strong',{className:'big',textContent:!ok?'No, not that day.':L.length===1?(k(L[0].r)==='yes'?'Yes, that day.':k(L[0].r)==='part'?'Only in some places.':'Yes, at certain hours.'):'Your dog can go to '+(ok===L.length?'all ':'')+ok+(ok===L.length?'':' of '+L.length)+'.'}),el('p',{textContent:on+(s?', '+s:'')}));text='Dogs on the beach, '+(s?s+', ':'')+on+':\\n';
 H.forEach(([q,h])=>{const a=L.filter(x=>k(x.r)===q);if(!a.length)return;o.append(el('h3',{textContent:h}));const u=el('ul');a.forEach(x=>{const l=el('li');l.append(el('strong',{textContent:name(x)+'. '}),(q==='hours'?x.r[0].toUpperCase()+x.r.slice(1)+' ':'')+(q==='no'&&/^On a leash/.test(x.d[6])?'':x.d[6]));u.append(l)});o.append(u);text+=h+': '+a.map(x=>name(x)+(q==='hours'?' ('+x.r+')':'')).join('; ')+'\\n'});
 text+='Rules and sources: https://roamsquad.app/dogs-on-the-beach/'}
$('when').value=iso(new Date());['st','when'].forEach(i=>$(i).addEventListener('input',()=>{$('said').textContent='';show()}));$('tool').onsubmit=async e=>{e.preventDefault();if(!text)return;try{await navigator.clipboard.writeText(text);$('said').textContent='Copied. Bring bags.'}catch{$('said').textContent=text}};show();
}
</script>'''
