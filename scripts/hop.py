"""Backpacker buses, groups and passes. Each operator's own page, January 1, 2027, normal prices, not sale ones. Gone or not running: Green Tortoise (charters only in 2027). Couldn't open: Busabout, TrekAmerica, Oz Experience."""
H, G, T = 'bus', 'group', 'pass'
HOPS = [
    (H, 'Bazbus', 'https://bazbus.com/passes/cape-town-to-port-elizabeth/', 'South Africa, the Garden Route', '$199', 'All ages', 'A local host, and it stops at hostels. Get on and off as you like'),
    (H, 'Bolivia Hop', 'https://bushop.com/bolivia/passes/la-paz-to-copacabana-to-cusco/', 'La Paz to Cusco', '$39', 'All ages, 31 on average', 'A host helps at the border. You have a year to use it'),
    (H, 'Kiwi Experience', 'https://www.kiwiexperience.com/hop-on-hop-off-bus-passes', 'New Zealand', 'NZ$499, six days or more', 'All ages', 'The driver is your guide. Beds aren’t included'),
    (H, 'Peru Hop', 'https://bushop.com/peru/passes/full-south-to-cusco/', 'Lima to Cusco', '$219, six days or more', 'All ages, 31 on average', 'A host on every bus, and hostel pickup'),
    (G, 'Contiki', 'https://www.contiki.com/en-us/tours/bangkok-to-luang-prabang', 'Worldwide', '$1,575 for 15 days', '18 to 35', 'Bangkok to Luang Prabang, up to 20 people, four to a room'),
    (G, 'Drop Bear Adventures', 'https://www.dropbearadventures.com.au/tour/kgari-fraser-island-adventures/', 'K’gari, Australia', 'A$839 for three days', 'Adults, best for 18 to 40', 'You drive 4x4s in a line behind the guide. All meals'),
    (G, 'G Adventures', 'https://www.gadventures.com/trips/tour-northern-hilltribes-villages/2012/', 'Worldwide', '$599 for eight days', '18 to 39', 'Northern Thailand. Up to 22 people'),
    (G, 'HAGGiS Adventures', 'https://haggisadventures.com/tours-from-edinburgh/multi-day-tours', 'Scotland', '$515 for three days', '18 and over', 'Skye, with a bed in a shared dorm'),
    (G, 'Intrepid 18 to 35s', 'https://www.intrepidtravel.com/us/indonesia/18-35s-essential-bali-gili-islands-174097', 'Worldwide', '$595 for ten days', '18 to 35', 'Bali and the Gili Islands. About ten people'),
    (G, 'MacBackpackers', 'https://www.macbackpackers.com/3-day-isle-of-skye', 'Scotland', '£199 for three days', '18 to 35', 'Skye, every Friday. Your bed is £38 a night more'),
    (G, 'One Life Adventures', 'https://onelifeadventures.com/tours/', 'Asia, Morocco, Costa Rica', 'A$895 for six days', 'Mostly 18 to 40', 'India at that price. Up to 22 people'),
    (G, 'Prosail', 'https://prosail.com.au/hammer-whitsundays/', 'Whitsundays, Australia', 'A$749 for two nights', '18 to 39', 'A sailing boat, 10 to 23 people, shared bunks'),
    (G, 'Rabbie’s', 'https://www.rabbies.com/en-gb/tour/the-isle-of-skye-3-day-tour-from-edinburgh', 'Britain and Ireland', '£195 for three days', 'All ages', 'Skye in a minibus of 16. Quieter. You book your own bed'),
    (G, 'Stray', 'https://www.straytravel.com/tours/adventure', 'New Zealand and Asia', 'NZ$3,595 for 10 days', 'Mostly 18 to 35', 'Dorms and a guide, up to 24. It used to be a hop-on bus, and now it’s set tours'),
    (G, 'Topdeck', 'https://www.topdeck.travel/tours/asia/thailand', 'Worldwide', '$1,269 for ten days', '18 to 35', 'Northern Thailand. Up to 18 people'),
    (G, 'TruTravels', 'https://www.trutravels.com/travel-styles/essentials', 'Asia and Costa Rica', '$950 for ten days', '18 to 29', 'Bangkok to Phuket, in hostels. Most people come alone. Classic trips go up to 45'),
    (T, 'Greyhound Australia', 'https://www.greyhound.com.au/travel-passes/', 'Melbourne to Cairns', 'A$319 for seven days', 'All ages', 'As many buses as you like. Every day counts, even the ones you don’t use'),
    (T, 'InterCity FlexiPass', 'https://www.intercity.co.nz/bus-pass/flexipass-buy-pass', 'New Zealand', 'NZ$140 for 10 hours', 'All ages', 'You buy hours, not days. Valid for a year'),
    (T, 'Interrail', 'https://www.interrail.com/en/interrail-passes/global-pass', '33 European countries', '€212, or €283 over 27', 'All ages', 'Four days of trains in a month. Fast trains often need a paid seat'),
    (T, 'Japan Rail Pass', 'https://japanrailpass.net/en/purchase/price/', 'Japan', '¥50,000 for seven days', 'All ages', 'Bought online. The fastest trains cost extra'),
    (T, 'Premier value pass', 'https://premierms.com.au/value-passes/', 'Sydney to Cairns', 'A$281 for a month', 'All ages', 'One direction only'),
]
COUNT = len(HOPS)
TABLE = f'''<h2>{COUNT} backpacker buses, groups and passes</h2>
<p>Some of these come with people. Others only come with seats. If you’re setting off alone and want company from day one, start with the first two kinds.</p>
''' + '''<form class="tool" id="hopbox" aria-label="Backpacker buses, groups and passes"><label for="hopkind">What do you want?</label><select id="hopkind"><option value="">Show them all</option><option value="bus">A hop-on bus with a host</option><option value="group">A group with a guide</option><option value="pass">Just cheap transport</option></select><label for="hopage" style="display:block;margin-top:14px">Your age, if you like</label><input id="hopage" type="number" min="18" max="99" inputmode="numeric"><p id="hopsaid" role="status" style="margin:12px 0 0"></p></form>
<table id="hopt"><thead><tr><th scope="col">Who</th><th scope="col">From</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-k="{k}" data-a="{a.split(" to ")[-1] if a[:5] == "18 to" else 99}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{w}</span></th><td>{p}</td><td><strong>{a}.</strong> {h}.</td></tr>' for k, n, u, w, p, a, h in HOPS) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),R=[...document.querySelectorAll('#hopt tbody tr')];
const show=()=>{const k=$('hopkind').value,a=+$('hopage').value;let n=0;R.forEach(r=>{r.hidden=!!k&&r.dataset.k!==k||a>+r.dataset.a;n+=!r.hidden});$('hopsaid').textContent=n+(a?' you can join at '+a+'.':' to choose from.')};
$('hopbox').oninput=show;$('hopbox').onsubmit=e=>e.preventDefault();show();
}
</script>
<p>Normal prices from their own sites on January 1, 2027, for one trip or pass each. Most also have sales. Older lists still send people to Green Tortoise in the US, but in 2027 it’s only running charters and youth trips.</p>
'''
