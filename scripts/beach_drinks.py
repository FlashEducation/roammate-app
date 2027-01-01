"""Where you can have a drink on the beach. Each rule comes from the town's, county's or park's own site, or its official visitor site, January 1, 2027."""
import html, json
W = {'yes': 'Yes', 'bw': 'Beer and wine only', 'part': 'Sometimes', 'no': 'No'}
D = [
 ('Alabama', 'Gulf Shores', 'part', 'Banned for spring break. In 2026 that was March 1 to April 28, and the city sets new dates each winter.', 'https://www.gulfshoresal.gov/AgendaCenter/ViewFile/Item/13808?fileID=37603'),
 ('Alabama', 'Orange Beach', 'yes', 'No glass.', 'https://www.orangebeachal.gov/FAQ.aspx?QID=143'),
 ('California', 'Coronado', 'no', 'Nor on the paths and in the parking lots next to it.', 'https://www.coronado.ca.us/244/Coronado-Beach'),
 ('California', 'Huntington Beach', 'no', 'Having it with you counts too.', 'https://www.huntingtonbeachca.gov/departments/parks_recreation/beach_information/index.php'),
 ('California', 'Laguna Beach', 'no', '“Even if you’re 21”, the city adds.', 'https://www.lagunabeachcity.net/government/beach-access-pool-hours-swimming-classes/beach-information'),
 ('California', 'Los Angeles County beaches', 'no', '', 'https://beaches.lacounty.gov/la-county-beach-rules/'),
 ('California', 'Newport Beach', 'no', 'Nor on the piers or the beachfront sidewalk.', 'https://newportbeachca.gov/government/departments/fire-department/marine-operations-division/?NavID=20286'),
 ('California', 'San Diego and Mission Bay', 'no', 'The parking lots count too.', 'https://www.sandiego.gov/lifeguards/safety/bchreg'),
 ('California', 'Santa Monica', 'no', '', 'https://www.santamonica.gov/beach-weddings'),
 ('Delaware', 'Bethany Beach', 'no', 'Having it with you counts too.', 'https://www.townofbethanybeach.com/explore/beach/beach_boardwalk_regulations.php'),
 ('Delaware', 'Fenwick Island', 'part', 'Banned from May 15 to September 15.', 'https://fenwickisland.delaware.gov/beach-rules-regulations/'),
 ('Delaware', 'Rehoboth Beach', 'no', 'Nor on the boardwalk.', 'https://www.rehobothbeachde.gov/164/Beach-Boardwalk-Rules'),
 ('Florida', 'Atlantic Beach', 'no', '', 'https://coab.us/229/Permits-Rentals'),
 ('Florida', 'Clearwater Beach', 'no', '', 'https://www.myclearwater.com/Visit-the-Beach/Clearwater-Beach-Rules-Information'),
 ('Florida', 'Daytona, New Smyrna and the rest of Volusia County', 'no', '', 'https://www.volusia.org/services/public-protection/beach-safety/beach-rules.stml'),
 ('Florida', 'Fort Lauderdale', 'no', 'Except at places and times the city has licensed.', 'https://www.fortlauderdale.gov/government/departments-a-h/fire-rescue/organization/ocean-rescue/beach-rules-and-regulations'),
 ('Florida', 'Jacksonville Beach', 'no', '', 'https://www.jacksonvillebeach.org/202/Beach-Rules'),
 ('Florida', 'Madeira Beach', 'yes', 'No glass, and not on the paths to the beach.', 'https://madeirabeachfl.gov/question/what-are-the-regulations-for-public-consumption-of-alcoholic-beverages-on-the-beach'),
 ('Florida', 'Miami Beach', 'no', '“Always prohibited”, the city says.', 'https://www.miamibeachfl.gov/breakasweat/beach-rules/'),
 ('Florida', 'Panama City Beach', 'part', 'Yes for 11 months of the year. Banned on the sand for all of March. Never glass.', 'https://www.visitpanamacitybeach.com/plan-your-trip/faqs/'),
 ('Florida', 'Pensacola Beach', 'yes', 'But not on the west side of the Gulf Pier. No glass.', 'https://www.visitpensacola.com/blog/beach-safety/'),
 ('Florida', 'Pompano Beach', 'no', '', 'https://cdn.pompanobeachfl.gov/city/pages/parks/Beach-Safety-PDF.pdf'),
 ('Florida', 'St. Augustine Beach', 'no', '', 'https://www.staugbch.com/412/Beach-ServicesBeach-Rules'),
 ('Florida', 'South Walton and 30A', 'yes', 'In cans or plastic. Not in the state parks.', 'https://www.visitsouthwalton.com/blog/planning-your-sunset-beach-picnic/'),
 ('Hawaii', 'State park beaches', 'no', '', 'https://dlnr.hawaii.gov/dsp/park-rules/'),
 ('Illinois', 'Chicago’s lake beaches', 'no', '', 'https://www.chicagoparkdistrict.com/facilities/beaches'),
 ('Maryland', 'Assateague Island, Maryland side', 'yes', 'Not at the visitor centers, boardwalks, nature trails or paved parking lots. On the Virginia side, all alcohol is banned.', 'https://www.nps.gov/asis/learn/management/superintendent-s-compendium.htm'),
 ('Maryland', 'Ocean City', 'no', 'Nor anywhere else in public.', 'https://oceancitymd.gov/oc/city-hall/ocean-city-ordinances/'),
 ('New Jersey', 'Cape May', 'no', 'Having it with you counts too.', 'https://ecode360.com/38176084'),
 ('New Jersey', 'Lavallette', 'no', '', 'https://www.lavallette.org/forms/BeachFlyer.pdf'),
 ('New Jersey', 'Ocean City', 'no', '', 'https://www.ocnj.us/OCBPBeachGuide'),
 ('New York', 'Fire Island National Seashore', 'yes', 'On the park’s own land. Ocean Beach and Saltaire villages ban it.', 'https://www.nps.gov/fiis/planyourvisit/alcoholpolicy.htm'),
 ('New York', 'New York City’s beaches', 'no', '', 'https://nycgovparks.org/rules/section-1-05'),
 ('North Carolina', 'Cape Hatteras National Seashore', 'bw', 'State law keeps spirits and fortified wine out of public places.', 'https://www.nps.gov/caha/faqs.htm'),
 ('North Carolina', 'Carolina Beach', 'no', '', 'https://www.carolinabeach.gov/299/Beach-Strand'),
 ('North Carolina', 'Emerald Isle', 'bw', 'Take every bottle and can home.', 'https://emeraldisle-nc.org/FAQ.aspx?QID=114'),
 ('North Carolina', 'Kure Beach', 'no', '', 'https://www.townofkurebeach.org/police-department/faqs'),
 ('North Carolina', 'North Topsail Beach', 'bw', 'Not at the town park or the county’s beach entrances.', 'https://www.northtopsailbeachnc.gov/215/Beach-Rules-Activities'),
 ('North Carolina', 'Ocean Isle Beach', 'no', '', 'https://www.oibgov.com/20792/beach-rules'),
 ('North Carolina', 'Wrightsville Beach', 'no', 'Nor anywhere else on town property.', 'https://www.townofwrightsvillebeach.com/184/Special-Event-Permits'),
 ('South Carolina', 'Folly Beach', 'no', 'City fines go up to $1,092.', 'https://visitfolly.com/faq-items/can-you-drink-alcohol-on-the-beach/'),
 ('South Carolina', 'Hilton Head Island', 'no', 'Having it with you counts too.', 'https://hiltonheadislandsc.gov/beach/regulations.cfm'),
 ('South Carolina', 'Horry County beaches, outside the towns', 'no', '', 'https://horrycountysc.gov/departments/code-enforcement/permits/vendor/local-laws/'),
 ('South Carolina', 'Isle of Palms', 'no', 'A $100 fine if you ignore the warning.', 'https://www.iop.net/beach-rules'),
 ('South Carolina', 'Myrtle Beach', 'no', 'Up to a $500 fine, 30 days in jail, or both.', 'https://www.cityofmyrtlebeach.com/i_want_to/learn_about/beach_conditions.php'),
 ('South Carolina', 'North Myrtle Beach', 'no', '', 'https://www.nmb.us/249/Beach-Laws'),
 ('South Carolina', 'Sullivan’s Island', 'no', '', 'https://sullivansisland.sc.gov/index.php/node/100'),
 ('South Carolina', 'Surfside Beach', 'no', 'Having it with you counts too.', 'https://www.surfsidebeach.org/DocumentCenter/View/385'),
 ('Texas', 'Galveston', 'part', 'Yes at East Beach. Not at Stewart Beach, or on most of the others.', 'https://www.galveston.com/whattodo/outdoorfun/beaches/eastbeach/'),
 ('Texas', 'Port Aransas', 'part', 'Yes, but not after 6 p.m. during spring break. Never glass.', 'https://www.portaransas.org/blog/stories/post/top-10-faqs-of-port-aransas/'),
 ('Virginia', 'Virginia Beach', 'no', '', 'https://virginiabeach.gov/connect/blog/ocean-safety-beach-rules'),
]
DRINK_COUNT = len(D)
DRINK_NO = sum(d[2] == 'no' for d in D)
DRINK_STATES = list(dict.fromkeys(d[0] for d in D))
assert [d[0] for d in D] == sorted(d[0] for d in D) and all(d[4].startswith('https://') for d in D)
SC_ALL = all(d[2] == 'no' for d in D if d[0] == 'South Carolina')
assert SC_ALL

DRINK_TABLE = '<table><thead><tr><th scope="col">Beach</th><th scope="col">Alcohol?</th><th scope="col">What to know</th></tr></thead><tbody>' + ''.join(
    f'<tr><th colspan="3" scope="colgroup">{s}</th></tr>' + ''.join(f'<tr><td><a href="{html.escape(u)}" rel="noopener">{n}</a></td><td>{W[k]}</td><td>{w}</td></tr>' for st, n, k, w, u in D if st == s) for s in DRINK_STATES) + '</tbody></table>'
DRINK_TOOL = '''<form class="tool" id="tool" aria-label="Can you drink on this beach?">
<label for="st">Which state?</label><select id="st"><option value="">Only show me where it’s allowed</option>''' + ''.join(f'<option>{s}</option>' for s in DRINK_STATES) + '''</select>
<div id="out" role="status"></div><p class="acts"><button type="submit" class="btn dark">Copy for the group</button></p><p id="said" role="status"></p></form>
<script>
{
const D=''' + json.dumps([d[:4] for d in D], ensure_ascii=False, separators=(',', ':')) + ''',H=[['yes','Yes'],['bw','Beer and wine only'],['part','Sometimes'],['no','No']],$=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p);let text='';
function show(){const s=$('st').value,L=D.filter(d=>s?d[0]===s:d[2]!=='no'),o=$('out'),no=L.filter(d=>d[2]==='no').length,name=d=>d[1]+(s?'':', '+d[0]);
 o.replaceChildren(el('strong',{className:'big',textContent:!s?L.length+' of '+D.length+' say yes, or sometimes.':no===L.length?(L.length===1?'No.':'No, at all '+L.length+' we checked.'):no?'It depends which beach.':L.length===1&&L[0][2]==='yes'?'Yes.':'Yes, with limits.'}));text='Drinks on the beach'+(s?', '+s:'')+':\\n';
 H.forEach(([k,h])=>{const a=L.filter(d=>d[2]===k);if(!a.length)return;o.append(el('h3',{textContent:h}));const u=el('ul');a.forEach(d=>{const l=el('li');l.append(el('strong',{textContent:name(d)+'. '}),d[3]);u.append(l)});o.append(u);text+=h+': '+a.map(d=>name(d)+(d[3]&&k==='part'?' ('+d[3].replace(/\\.$/,'')+')':'')).join('; ')+'\\n'});
 text+='Rules and sources: https://roamsquad.app/can-you-drink-on-the-beach/'}
$('st').addEventListener('input',()=>{$('said').textContent='';show()});$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText(text);$('said').textContent='Copied. Send it to whoever’s buying the cooler.'}catch{$('said').textContent=text}};show();
}
</script>'''
