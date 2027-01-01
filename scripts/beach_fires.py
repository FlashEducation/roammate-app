"""Where you can have a fire on the beach, and what you need first. Each rule comes from the town's, county's, state's or park's own site, or its official visitor site, January 1, 2027."""
import html, json
W = {'open': 'Yes', 'permit': 'With a permit', 'ring': 'In their fire rings', 'no': 'No'}
F = [
 ('Alabama', 'Gulf Shores', 'no', 'No grills or cookers either. The city has barbecues at Gulf Place.', 'https://www.gulfshoresal.gov/1138/Beach-Rules-Regulations'),
 ('Alabama', 'Orange Beach', 'no', 'No grills, tiki torches or lanterns either.', 'https://www.orangebeachal.gov/FAQ.aspx?QID=276'),
 ('California', 'Coronado', 'ring', 'First come, first served. On South Beach, propane only. Nothing from 11 p.m. to 4 a.m.', 'https://www.coronado.ca.us/523/Beach-Fire-Rings'),
 ('California', 'Dockweiler Beach, Los Angeles', 'ring', 'Get there early. They go fast.', 'https://beaches.lacounty.gov/dockweiler-beach/'),
 ('California', 'Huntington Beach, city beach', 'ring', 'Some can be booked, for $200 a day. Book at least 24 hours before.', 'https://www.huntingtonbeachca.gov/departments/parks___recreation/beach_information/fire_pit_reservations.php'),
 ('California', 'Newport Beach', 'ring', 'First come, first served, 6 a.m. to 10 p.m. Green rings are for charcoal only. Unpainted ones take clean wood.', 'https://www.newportbeachca.gov/trending/projects-issues/fire-rings'),
 ('California', 'Ocean Beach, San Francisco', 'ring', 'March 1 to October 31 only. Out by 9:30 p.m. No fires on Spare the Air days.', 'https://www.nps.gov/goga/learn/management/fire_beachfireregs.htm'),
 ('California', 'San Diego, city beaches', 'ring', 'First come, first served, where there are any. Nothing from midnight to 5 a.m.', 'https://www.sandiego.gov/lifeguards/safety/bchreg'),
 ('California', 'Santa Monica', 'no', 'No barbecues or camp stoves either, unless it’s a grill the city put there.', 'https://www.santamonica.gov/park-rules'),
 ('Delaware', 'Bethany Beach', 'no', 'All year, and the town doesn’t give permits.', 'https://townofbethanybeach.com/FAQ.aspx?QID=65'),
 ('Delaware', 'Dewey Beach', 'permit', 'From 5:30 p.m., out by 11. Up to 24 people. It was $50 in 2024.', 'https://www.townofdeweybeach.gov/purchaseabonfirepermit'),
 ('Delaware', 'Fenwick Island', 'permit', '$100, and a $100 deposit. Only if you live or rent in town. 5 to 11 p.m.', 'https://fenwickisland.delaware.gov/bonfire-permit/'),
 ('Delaware', 'Rehoboth Beach', 'no', 'No grills or anything else with a flame.', 'https://www.rehobothbeachde.gov/a-day-at-the-beach/beach-boardwalk-rules/'),
 ('Florida', 'Clearwater Beach', 'no', 'No bonfires or fireworks.', 'https://www.myclearwater.com/Visit-the-Beach/Clearwater-Beach-Rules-Information'),
 ('Florida', 'Cocoa Beach', 'no', 'The city isn’t giving out permits at the moment.', 'https://www.cityofcocoabeach.com/192/Beach-Guidelines'),
 ('Florida', 'Daytona, New Smyrna and the rest of Volusia County', 'ring', 'Book one from November 1 to April 23, or bring your own fire pit. Nothing from May to October, because of the turtles. Out by 11 p.m.', 'https://www.volusia.org/services/public-protection/beach-safety/bonfires-on-the-beach.stml'),
 ('Florida', 'Destin', 'no', '', 'https://cityofdestin.com/DocumentCenter/View/16358/Beach-Event-Fact-Sheet?bidId='),
 ('Florida', 'Panama City Beach', 'permit', 'You hire a bonfire company, and it gets the permit.', 'https://www.visitpanamacitybeach.com/plan-your-trip/faqs/'),
 ('Florida', 'Pensacola Beach', 'no', '', 'https://myescambia.com/pensacola-beach/beach-laws'),
 ('Florida', 'South Walton and 30A', 'permit', '$150 for wood, $100 for propane, in an approved fire pit. It’s a $500 fine without one.', 'https://www.visitsouthwalton.com/blog/how-legally-host-beach-bonfire-south-walton/'),
 ('Georgia', 'Tybee Island', 'no', 'Not even charcoal in a grill.', 'https://www.cityoftybee.org/DocumentCenter/View/4615/Beach-Rules-Ordinance'),
 ('Maryland', 'Assateague Island, Maryland side', 'open', 'Up to 25 people, between the high and low tide lines. Bigger groups need a permit.', 'https://www.nps.gov/asis/planyourvisit/permitsandreservations.htm'),
 ('Maryland', 'Ocean City', 'permit', 'Not on Memorial Day, July 4 or Labor Day weekends, and not in the south of town in high summer.', 'https://visitmarylandscoast.org/stories/post/bonfires-on-the-beach'),
 ('Massachusetts', 'Cape Cod National Seashore', 'permit', 'Free, but only a few a day. Ask from 9 a.m., up to three days before. Out by 11:30 p.m.', 'https://www.nps.gov/caco/planyourvisit/permitsandreservations.htm'),
 ('Massachusetts', 'Truro, town beaches', 'permit', '$10, for a small cooking fire. 6 p.m. to midnight.', 'https://www.truro-ma.gov/174/Beach-Fires'),
 ('New Jersey', 'Cape May', 'no', 'No portable stoves or grills either.', 'https://ecode360.com/38176084'),
 ('New Jersey', 'Ocean City', 'no', 'All year. That includes barbecues, tiki torches and sparklers.', 'https://www.ocnj.us/beach-faqs'),
 ('North Carolina', 'Cape Hatteras National Seashore', 'permit', 'Free. 6 a.m. to 10 p.m. From May 1 to November 15, only by the villages and two day-use beaches.', 'https://www.nps.gov/caha/faqs.htm'),
 ('North Carolina', 'Cape Lookout National Seashore', 'open', 'Below the high tide line. Bring your own wood.', 'https://www.nps.gov/calo/faqs.htm'),
 ('North Carolina', 'Carolina Beach', 'no', '', 'https://www.carolinabeach.gov/299/Beach-Strand'),
 ('North Carolina', 'Corolla and the Currituck beaches', 'no', '', 'https://currituckcountync.gov/planning-community-development/fire-code-official/fire-prevention-outreach/'),
 ('North Carolina', 'Duck', 'no', '', 'https://ducknc.gov/recreation-special-events/our-beach/'),
 ('North Carolina', 'Emerald Isle', 'no', 'No cooking fires either.', 'https://emeraldisle-nc.org/DocumentCenter/View/418/Beach-Rules-and-Regulations-PDF?bidId='),
 ('North Carolina', 'Nags Head', 'permit', 'Ask that evening, from 5:30 p.m. It depends on the wind. 3 feet across at most.', 'https://www.nagsheadnc.gov/159/Beach-Pit-Fires'),
 ('North Carolina', 'Oak Island', 'permit', 'Free, from November 16 to April 30. Canceled when wind over 15 mph is forecast, or in a burn ban.', 'https://www.oakislandnc.gov/Government/Public-Safety/Fire-Department/Beach-Bonfire-Permits'),
 ('North Carolina', 'Wrightsville Beach', 'no', 'No cooking either.', 'https://www.townofwrightsvillebeach.com/184/Special-Event-Permits'),
 ('Oregon', 'The public ocean beaches', 'open', 'Up to 3 by 3 by 3 feet, 25 feet from grass and logs. Banned in dry spells and where plovers nest.', 'https://oregon.public.law/rules/oar_736-021-0120'),
 ('South Carolina', 'Folly Beach', 'no', '', 'https://visitfolly.com/faq/'),
 ('South Carolina', 'Hilton Head Island', 'no', 'No fireworks either.', 'https://hiltonheadislandsc.gov/our_island/beach/regulations.php'),
 ('South Carolina', 'Isle of Palms', 'no', 'No fireworks either.', 'https://www.iop.net/beach/beach-rules'),
 ('South Carolina', 'Myrtle Beach', 'no', 'Barbecues too.', 'https://www.cityofmyrtlebeach.com/i_want_to/learn_about/beach_conditions.php'),
 ('South Carolina', 'North Myrtle Beach', 'no', 'No propane grills either, on the beach or at the street ends.', 'https://www.nmb.us/249/Beach-Laws'),
 ('Texas', 'Corpus Christi, Gulf beaches', 'open', 'Up to 3 by 3 by 3 feet, no pallets. Not at North Beach or McGee Beach.', 'https://www.corpuschristitx.gov/department-directory/parks-and-recreation/beaches/beach-rules/'),
 ('Texas', 'Galveston', 'permit', 'A wood fire needs a permit from the city. None at all on the Seawall beaches. Grills are fine.', 'https://www.galvestonparkboard.org/201/Seawall-Urban-Park'),
 ('Texas', 'Port Aransas', 'open', 'Up to 3 by 3 feet.', 'https://cityofportaransas.org/departments/parks-and-recreation/port-aransas-beach/'),
 ('Texas', 'South Padre Island', 'no', 'No open flames at all. Fines go up to $2,000.', 'https://www.myspi.org/egov/documents/1773437004_80275.pdf'),
 ('Virginia', 'Virginia Beach', 'no', 'No grills either.', 'https://virginiabeach.gov/connect/blog/ocean-safety-beach-rules'),
 ('Washington', 'Alki and Golden Gardens, Seattle', 'ring', 'Late May to early September. First come, first served. Out by 10 p.m.', 'https://parkways.seattle.gov/2026/04/13/seattle-parks-and-recreation-2026-summer-hours-for-alki-beach-and-golden-gardens/'),
 ('Washington', 'The ocean beaches', 'open', 'Up to 4 by 4 by 4 feet, 100 feet from dunes and plants. Some state parks don’t allow it.', 'https://parks.wa.gov/node/3347'),
]
FIRE_COUNT = len(F)
FIRE_STATES = list(dict.fromkeys(f[0] for f in F))
FIRE_OPEN = sum(f[2] == 'open' for f in F)
FIRE_NO = sum(f[2] == 'no' for f in F)
assert [f[0] for f in F] == sorted(f[0] for f in F) and all(f[4].startswith('https://') for f in F)

FIRE_TABLE = '<table><thead><tr><th scope="col">Beach</th><th scope="col">Fire?</th><th scope="col">What to know</th></tr></thead><tbody>' + ''.join(
    f'<tr><th colspan="3" scope="colgroup">{s}</th></tr>' + ''.join(f'<tr><td><a href="{html.escape(u)}" rel="noopener">{n}</a></td><td>{W[k]}</td><td>{w}</td></tr>' for st, n, k, w, u in F if st == s) for s in FIRE_STATES) + '</tbody></table>'
FIRE_TOOL = '''<form class="tool" id="tool" aria-label="Can you have a bonfire on this beach?">
<label for="st">Which state?</label><select id="st"><option value="">Only show me where it’s allowed</option>''' + ''.join(f'<option>{s}</option>' for s in FIRE_STATES) + '''</select>
<div id="out" role="status"></div><p class="acts"><button type="submit" class="btn dark">Copy for the group</button></p><p id="said" role="status"></p></form>
<script>
{
const D=''' + json.dumps([f[:4] for f in F], ensure_ascii=False, separators=(',', ':')) + ''',H=[['open','Yes, no permit'],['permit','With a permit'],['ring','Only in the fire rings'],['no','No']],$=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p);let text='';
function show(){const s=$('st').value,L=D.filter(d=>s?d[0]===s:d[2]!=='no'),o=$('out'),no=L.filter(d=>d[2]==='no').length,name=d=>d[1]+(s?'':', '+d[0]);
 o.replaceChildren(el('strong',{className:'big',textContent:!s?'You can at '+L.length+' of the '+D.length+' we checked.':no===L.length?(L.length===1?'No.':'No, at all '+L.length+' we checked.'):no?'It depends which beach.':'Yes, if you follow the rules.'}));text='Beach bonfires'+(s?', '+s:'')+':\\n';
 H.forEach(([k,h])=>{const a=L.filter(d=>d[2]===k);if(!a.length)return;o.append(el('h3',{textContent:h}));const u=el('ul');a.forEach(d=>{const l=el('li');l.append(el('strong',{textContent:name(d)+'. '}),d[3]);u.append(l)});o.append(u);text+=h+': '+a.map(name).join('; ')+'\\n'});
 text+='Rules and sources: https://roamsquad.app/beach-bonfire-rules/'}
$('st').addEventListener('input',()=>{$('said').textContent='';show()});$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText(text);$('said').textContent='Copied. Now find out who’s bringing the wood.'}catch{$('said').textContent=text}};show();
}
</script>'''
