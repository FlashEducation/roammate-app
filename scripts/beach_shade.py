"""Which beaches let you put up a canopy, and how big. Each rule comes from the town's, county's or park's own site or ordinance, January 1, 2027."""
import html, json
ANY = 99  # allowed, and no size limit found
# state, beach, biggest side in feet from Memorial Day to Labor Day, and the rest of the year (0 = no), what to know, source
B = [
 ('Alabama', 'Gulf Shores', 7, 7, 'Anything over 7 by 7 feet, or taller than 4 feet, only in the marked area at Gulf Place.', 'https://www.gulfshoresal.gov/1138/Beach-Rules-Regulations'),
 ('Alabama', 'Orange Beach', 12, 12, 'If it’s over 7 feet wide or 4 feet high, it goes behind the marker flags. Take it down within an hour of sunset.', 'https://www.orangebeachal.gov/233/Leave-Only-Footprints-Campaign'),
 ('California', 'Coronado', ANY, ANY, 'Not between 11 p.m. and 5 a.m.', 'https://www.codepublishing.com/ca/coronado/html/Coronado40/Coronado4048.html'),
 ('California', 'Del Mar', 10, 10, 'Two walls at most. Lifeguards can ask you to take it down if it’s in their view.', 'https://www.delmar.ca.us/FAQ.aspx?QID=92'),
 ('California', 'Huntington Beach, city beach', 10, 10, 'Open on at least two sides.', 'https://ecode360.com/43799489'),
 ('California', 'Laguna Beach', 0, 0, 'Canopies only in the marked zones at Main Beach and Aliso. Everywhere else, umbrellas under 6 feet wide and 6 feet tall.', 'https://www.lagunabeachcity.net/government/departments/marine-safety/new-beach-rules'),
 ('California', 'Newport Beach', 6, 6, 'New in 2026. 6 feet high at most, never joined together, 5 feet from the next one and 50 from a lifeguard tower.', 'https://www.newportbeachca.gov/Home/Components/News/News/44695/2720'),
 ('California', 'San Diego, city beaches', ANY, ANY, 'Open on at least two sides, and somebody has to stay with it.', 'https://docs.sandiego.gov/municode/municodechapter06/ch06art03division00.pdf'),
 ('California', 'Seal Beach', ANY, ANY, 'No tents. A shade is fine if it’s open on at least two sides.', 'https://www.sealbeachca.gov/Departments/Marine-Safety-Lifeguards/Beach-Rules'),
 ('Delaware', 'Bethany Beach', 0, 0, 'Upright umbrellas, and baby tents up to 3 by 4 by 5 feet.', 'https://www.townofbethanybeach.com/explore/beach/beach_boardwalk_regulations.php'),
 ('Delaware', 'Fenwick Island', 10, 10, 'Open on at least three sides, 8 feet high at most, 10 feet from the next one, 7 a.m. to 9 p.m.', 'https://fenwickisland.delaware.gov/beach-rules-regulations/'),
 ('Delaware', 'Rehoboth Beach', 0, 0, 'Umbrellas up to 8 feet across. Baby tents up to 3 by 3 by 4 feet.', 'https://www.rehobothbeachde.gov/164/Beach-Boardwalk-Rules'),
 ('Delaware', 'South Bethany', 8, 8, 'Wind-blown shades like the Shibumi are banned. Keep umbrellas back, so the lifeguards can see the water.', 'https://southbethany.delaware.gov/general-information/'),
 ('Florida', 'Clearwater Beach', ANY, ANY, 'The city says shade structures are fine. Camping isn’t.', 'https://www.myclearwater.com/Visit-the-Beach/Beach-Cabanas-and-Umbrellas'),
 ('Florida', 'Cocoa Beach', 10, 10, 'Keep away from the dunes, turtle nests and paths.', 'https://www.cityofcocoabeach.com/192/Beach-Guidelines'),
 ('Florida', 'Destin, city beaches', ANY, ANY, 'The city doesn’t ban them. Don’t leave one out overnight.', 'https://www.cityofdestin.com/FAQ.aspx?QID=85'),
 ('Florida', 'Fort Lauderdale', 0, 0, 'The city bans putting up tents and canopies on the beach.', 'https://www.fortlauderdale.gov/government/departments-a-h/fire-rescue/organization/ocean-rescue/beach-rules-and-regulations'),
 ('Florida', 'Miami Beach', 0, 0, 'Tents are on the city’s “always prohibited” list. So are coolers and tables.', 'https://www.miamibeachfl.gov/breakasweat/beach-rules/'),
 ('Florida', 'Okaloosa Island and the county beach parks', 10, 10, 'The whole thing has to fit in 10 by 10 feet, ropes included.', 'https://www.myokaloosa.com/ps/park-ranger'),
 ('Florida', 'Panama City Beach', ANY, ANY, 'Anything left alone between 7 p.m. and 7 a.m. can be taken away.', 'https://www.visitpanamacitybeach.com/plan-your-trip/faqs/'),
 ('Florida', 'Pensacola Beach', ANY, ANY, 'Take it home every evening. Anything left alone after sunset is thrown away.', 'https://myescambia.com/pensacola-beach/beach-laws'),
 ('Florida', 'Walton County and 30A, public beaches', 10, 10, 'The 10 by 10 feet includes straps, bags and legs. Keep to the upper half of the beach, with 4 feet between tents.', 'https://www.mywaltonfl.gov/DocumentCenter/View/44641/Ordinance-2025-22-Waterways--Beach-Activities-Ordinance'),
 ('Georgia', 'Tybee Island', ANY, ANY, 'Not left alone between 9 p.m. and 7 a.m. The city throws out what it finds.', 'https://www.cityoftybee.org/DocumentCenter/View/4615/Beach-Rules-Ordinance'),
 ('Maine', 'Wells', 0, 0, 'Tents and pop-up shades are banned.', 'https://www.wellstown.org/1137/Beach-Rules'),
 ('Maine', 'York', 0, ANY, 'From June 15 to Labor Day, no pop-ups on four poles bigger than 4 by 4 feet. Umbrellas up to 8 feet across are fine, but nothing before 9 a.m.', 'https://www.yorkmaine.org/DocumentCenter/View/716/Beach-Ordinance-PDF'),
 ('Maryland', 'Assateague Island National Seashore', ANY, ANY, 'Sunrise to sunset.', 'https://www.nps.gov/asis/learn/management/upload/2026-ASIS-Superintendents-Compendium-02Mar26.pdf'),
 ('Maryland', 'Ocean City', 15, 15, 'Open on every side. Anything with walls is banned. The council raised it from 10 by 10 feet. Don’t leave one alone before 10 a.m.', 'https://oceancitymd.gov/oc/city-hall/ocean-city-ordinances/'),
 ('Massachusetts', 'Dennis', 10, 10, 'Behind the lifeguard stands, or level with them. No tents at Chapin Beach or Crowes Pasture.', 'https://www.town.dennis.ma.us/DocumentCenter/View/2525/Beach-Regulations-10-12-23-FINAL'),
 ('Massachusetts', 'Falmouth', 10, 10, 'Fix it down well, and keep it out of the lifeguards’ view and path.', 'https://www.falmouthma.gov/945/Beach-Regulations'),
 ('New Jersey', 'Asbury Park', 0, 0, 'Umbrellas up to 6 feet on one upright pole, and small shades for babies. The fine is $250.', 'https://www.cityofasburypark.com/185/Beach-Boardwalk'),
 ('New Jersey', 'Avon-by-the-Sea', 0, 0, 'Umbrellas on one pole, and babies’ tents up to 3 by 3 by 3 feet.', 'https://www.avonbytheseanj.com/community/pool_and_beach/beach_information.php'),
 ('New Jersey', 'Beach Haven', 0, 0, 'Umbrellas up to 7 feet, with an anchor, and baby pop-ups up to 4 by 4 feet.', 'https://beachhaven-nj.gov/wp-content/uploads/2026/03/Letter-to-Renters.pdf'),
 ('New Jersey', 'Belmar', 0, ANY, 'Banned from the Friday of Memorial Day weekend to Labor Day. Umbrellas up to 6 feet.', 'https://www.belmar.com/government/meeting-documents/2025-mayor-council-meeting-documents/2025-ordinances-mayor-council/748-ord-2025-14-amend-chapter-18-beach-tent-ordinance/file'),
 ('New Jersey', 'Island Beach State Park', 0, 0, 'In the swimming area, umbrellas on one pole and children’s tents up to 3 by 3 by 3 feet.', 'https://www.nj.gov/dep/parksandforests/parks/islandbeachstatepark.html'),
 ('New Jersey', 'Lavallette', 10, 10, '15 feet from the next one. Umbrellas up to 8 feet.', 'https://www.lavallette.org/forms/BeachFlyer.pdf'),
 ('New Jersey', 'Manasquan', 0, 0, 'Umbrellas up to 8 feet across, and baby tents up to 50 inches each way.', 'https://www.manasquan-nj.gov/beach-faq'),
 ('New Jersey', 'Ocean City', 10, 10, 'Near the dunes when it’s busy, please.', 'https://www.ocnj.us/beach-faqs'),
 ('New Jersey', 'Sea Isle City', ANY, ANY, 'No limit, but the beach patrol asks you not to bring a huge one. Never overnight.', 'https://www.seaislecitynj.us/departments/BeachPatrol/BeachPatrolFAQs'),
 ('New Jersey', 'Seaside Heights', 12, 12, 'No walls. Behind the lifeguard stands, and 15 feet from the next one.', 'https://www.nj.gov/dep/cmp/access/docs/finalmpaps/seaside-heights-borugh.pdf'),
 ('New York', 'Fire Island National Seashore', 6, 6, 'A small sun tent that fits in 6 by 6 feet, in daylight.', 'https://www.nps.gov/fiis/learn/management/lawsandpolicies.htm'),
 ('North Carolina', 'Cape Hatteras National Seashore', ANY, ANY, 'Never overnight, and never in front of a lifeguard tower.', 'https://www.nps.gov/caha/learn/management/lawsandpolicies.htm'),
 ('North Carolina', 'Duck', 12, 12, '9 feet high at most, 10 feet from the next one. Not before 6:30 a.m., and not left alone after 6:30 p.m.', 'https://ducknc.gov/beach-tents/'),
 ('North Carolina', 'Emerald Isle', ANY, ANY, 'By day. Don’t leave it alone after 7 p.m.', 'https://www.emeraldisle-nc.org/FAQ.aspx?QID=92'),
 ('North Carolina', 'Holden Beach', ANY, ANY, 'Take it home at night. Anything left is thrown away.', 'https://hbtownhall.com/renters-information'),
 ('North Carolina', 'Kill Devil Hills', 12, 12, '10 feet high at most. Take it away by 8 p.m.', 'https://www.kdhnc.com/1165/Beach-Concierge-Services'),
 ('North Carolina', 'Kitty Hawk', ANY, ANY, 'Never overnight.', 'https://www.kittyhawknc.gov/kitty-hawk-beach/'),
 ('North Carolina', 'Nags Head', 12, 12, '10 feet from the next one, and not tied together. Not left alone from 8 p.m. to 7 a.m.', 'https://nagsheadnc.gov/m/faq?cat=20#question-152'),
 ('North Carolina', 'Oak Island', ANY, ANY, 'Not before 7 a.m. Take the frame home every day. Stay 15 feet from emergency vehicle access.', 'https://www.oakislandnc.gov/Residents-Visitors/Beach-Information/Beach-Rules'),
 ('North Carolina', 'Ocean Isle Beach', 0, 0, 'Umbrellas on one pole are fine. Wind-blown shades are allowed close to the dunes.', 'https://www.oibgov.com/20859/Beach-Shade-Info-Page'),
 ('North Carolina', 'Sunset Beach', 12, 12, 'But not from 3rd to 29th Street, where only shades on one pole are allowed. From 7 a.m. to sunset.', 'https://sunsetbeachnc.gov/index.asp?SEC=08F4DFC6-AA7D-46BA-B54B-0E546F9EBBC6'),
 ('North Carolina', 'Wrightsville Beach', ANY, ANY, 'Never overnight.', 'https://codelibrary.amlegal.com/codes/wrightsvillebeach/latest/wright_nc/0-0-0-3654'),
 ('Rhode Island', 'Narragansett Town Beach', ANY, ANY, 'Small and open-sided only, no walls. Bigger ones go behind the lifeguard chairs.', 'https://www.narragansettri.gov/DocumentCenter/View/20090/2026-Updated-Beach-Activity-Policy'),
 ('South Carolina', 'Folly Beach', ANY, ANY, 'Gone by sunset, or the city takes it.', 'https://cityoffollybeach.com/visitors/beach_access.php'),
 ('South Carolina', 'Hilton Head Island', ANY, ANY, 'Take it home every evening. It can trap nesting turtles.', 'https://hiltonheadislandsc.gov/our_island/beach/beach_wildlife.php'),
 ('South Carolina', 'Horry County beaches, outside the towns', 0, 0, 'All year. Some have a “Myrtle Beach” address. Umbrellas up to 7½ feet.', 'https://horrycountysc.gov/about-our-beaches'),
 ('South Carolina', 'Isle of Palms', ANY, ANY, 'Not overnight.', 'https://www.iop.net/beach-rules'),
 ('South Carolina', 'Myrtle Beach', 0, 11, 'Umbrellas only from Memorial Day to the day after Labor Day, up to 7½ feet. Other months, smaller than 12 by 12 feet.', 'https://cityofmyrtlebeach.com/i_want_to/learn_about/tents_and_umbrellas.php'),
 ('South Carolina', 'North Myrtle Beach', 0, ANY, 'Umbrellas only from May 15. Newer city pages say until Labor Day, older ones September 15.', 'https://www.nmb.us/179/Beach-Ordinances'),
 ('South Carolina', 'Surfside Beach', 10, 10, 'Beside the emergency lane, and 10 feet from the next one. Cleared from 9 p.m. to 7:30 a.m.', 'https://www.surfsidebeach.org/201/Beach-Shading-Devices'),
 ('Texas', 'Galveston, Stewart Beach and East Beach', ANY, ANY, 'Tents are allowed. Don’t leave one alone between sunset and sunrise.', 'https://www.galvestonparkboard.org/353/Park-Rules-and-Regulations'),
]
BEACH_COUNT = len(B)
STATES = list(dict.fromkeys(b[0] for b in B))
STATE_COUNT = len(STATES)
BANNED = sum(b[2] == 0 for b in B)
assert all(b[5].startswith('https://') for b in B)


def rule(s, o):
    one = lambda x: 'No' if x == 0 else 'Yes' if x == ANY else 'Under 12 × 12 ft' if x == 11 else f'Up to {x} × {x} ft'
    return one(s) if s == o else f'{one(s)} in summer. {one(o)} the rest of the year'


SHADE_TABLE = '<table><thead><tr><th scope="col">Beach</th><th scope="col">Canopy?</th><th scope="col">What to know</th></tr></thead><tbody>' + ''.join(
    (f'<tr><th colspan="3" scope="colgroup">{s}</th></tr>' + ''.join(f'<tr><td><a href="{html.escape(u)}" rel="noopener">{n}</a></td><td>{rule(a, b)}</td><td>{w}</td></tr>' for st, n, a, b, w, u in B if st == s)) for s in STATES) + '</tbody></table>'
SHADE_TOOL = '''<form class="tool" id="tool" aria-label="Beach canopy checker">
<label for="st">Which state?</label><select id="st"><option value="">All of them</option>''' + ''.join(f'<option>{s}</option>' for s in STATES) + '''</select>
<label for="sz">Your canopy</label><select id="sz"><option value="10">10 by 10 feet</option><option value="12">12 by 12 feet</option><option value="7">7 by 7 feet</option></select><label for="wh">When?</label><select id="wh"><option value="2">Memorial Day to Labor Day</option><option value="3">The rest of the year</option></select>
<div id="out" role="status"></div><p class="acts"><button type="submit" class="btn dark">Copy for the group</button></p><p id="said" role="status"></p></form>
<script>
{
const B=''' + json.dumps([b[:5] for b in B], ensure_ascii=False, separators=(',', ':')) + ''',$=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p);let text='';
function show(){const s=$('st').value,z=+$('sz').value,w=+$('wh').value,L=B.filter(b=>!s||b[0]===s),yes=L.filter(b=>b[w]>=z),no=L.filter(b=>b[w]<z),o=$('out'),name=b=>b[1]+(s?'':', '+b[0]);o.replaceChildren(el('strong',{className:'big',textContent:!no.length?'Yes, at '+(L.length===1?'the one we checked.':'all '+L.length+' we checked.'):!yes.length?'No, not at '+(L.length===1?'the one we checked.':'any of the '+L.length+' we checked.'):'Yes at '+yes.length+', no at '+no.length+'.'}));
 [['You can put it up at',yes],['Leave it in the car at',no]].forEach(([h,a])=>{if(!a.length)return;o.append(el('h3',{textContent:h}));const u=el('ul');a.forEach(b=>{const l=el('li');l.append(el('strong',{textContent:name(b)+'. '}),b[4]);u.append(l)});o.append(u)});
 text='A '+(z===7?'small canopy, 7 by 7 feet':'canopy, '+z+' by '+z+' feet')+', '+(w===2?'in summer':'outside summer')+(s?', in '+s:'')+':\\n'+(yes.length?'Yes: '+yes.map(name).join('; ')+'\\n':'')+(no.length?'No: '+no.map(name).join('; ')+'\\n':'')+'Rules and sources: https://roamsquad.app/beach-canopy-rules/'}
$('tool').addEventListener('input',()=>{$('said').textContent='';show()});$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText(text);$('said').textContent='Copied. Send it before somebody buys a canopy.'}catch{$('said').textContent=text}};show();
}
</script>'''
