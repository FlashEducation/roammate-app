from checkin import COUNT as CHECKIN_COUNT, TABLE as CHECKIN
from divers import COUNT as DIVE_COUNT, TABLE as DIVE_TABLE
from drivers import DRIVERS
from nofly import NOFLY
from bags import COUNT as BAG_COUNT, TABLE as BAG_TABLE
from fly_ages import COUNT as AIR_COUNT, TABLE as AGE_LIMITS
from hostels import COUNT as CHAIN_COUNT, TABLE as CHAIN_TABLE
"""A sixth set of guides: finding company for one kind of trip, and going alone. Same shape as more_guides.py."""
from say import DORM_TOOL
from more_guides import checks
from calendars import links as calendar_links
from festivals import FESTIVALS, LIST as FESTIVAL_LIST
from spring_break import LISTS as SPRING_LISTS, TOOL as SPRING_TOOL, BUSY as SPRING_BUSY, BY_STATE as SPRING_STATES, COUNT as OFF, TOTAL, CC_LISTS, CC

SOLO_PACK = '<form class="tool" id="tool" aria-label="Solo travel packing list" data-keep onsubmit="return false">' + \
    checks('Because nobody has a spare', ['A second bank card, kept in a different bag', 'Power bank and its cable', 'A paper copy of your passport and bookings', 'A little local cash for the first hour', 'Your own medicine, plus painkillers and bandages', 'A door wedge or small padlock', 'A light with batteries in it']) + \
    checks('To carry', ['One bag you can lift above your head', 'A day bag that closes with a zip', 'Water bottle', 'Five days of clothes, whatever the length', 'Shoes you’ve already walked in, and sandals', 'Rain jacket and one warm layer', 'One outfit you’d wear to a nice dinner']) + \
    checks('For your own company', ['Something to read that isn’t your phone', 'Headphones', 'A notebook, or a pen to lend', 'Earplugs and an eye mask', 'A pack of cards. It starts conversations']) + \
    checks('On your phone', ['Offline map with your first address saved', 'Emergency contact on your lock screen', 'Embassy or consulate number', 'Location sharing with one person at home', 'Photos of your bag and what’s in it']) + \
    '<p class="acts"><button type="button" class="btn dark" onclick="window.print()">Print the list</button></p></form>'

LEAVE = '''
<form class="tool" id="tool" aria-label="When to leave for the airport">
 <div class="pair"><div><label for="go">Flight leaves at</label><input type="time" id="go" value="09:30"></div><div><label for="kind">Flight</label><select id="kind"><option value="120">Domestic</option><option value="180">Abroad</option></select></div>
 <div><label for="ride">Minutes to the airport</label><input type="number" id="ride" min="0" max="600" value="40" inputmode="numeric"></div><div><label for="park">Parking or shuttle, minutes</label><input type="number" id="park" min="0" max="180" value="0" inputmode="numeric"></div></div>
 <p style="margin-top:14px"><label class="tick"><input type="checkbox" id="spare" checked> Add 20 minutes because it’s my first time</label></p>
 <div id="out" role="status"></div>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),val=i=>Math.max(0,+$(i).value||0);
function show(){const [h,m]=$('go').value.split(':').map(Number);if(isNaN(m)){$('out').replaceChildren(el('p',{textContent:'Add the time your flight leaves.'}));return}
 const at=h*60+m,time=x=>{const y=((x%1440)+1440)%1440;return new Date(2000,0,1,Math.floor(y/60),y%60).toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit'})+(x<0?' the day before':'')};
 const there=at-val('kind')-($('spare').checked?20:0),door=there-val('ride')-val('park');
 $('out').replaceChildren(el('strong',{textContent:'Leave home at '+time(door)}),el('p',{textContent:'Walk into the terminal by '+time(there)+'.'}),el('p',{textContent:'Be at your gate by about '+time(at-(val('kind')>120?60:45))+'. Your boarding pass has the real boarding time.'}))}
$('tool').oninput=$('tool').onchange=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

# Each row was read on the line's own page on January 1, 2027.
SOLO_CABINS = [
 ('AmaWaterways', 'https://www.amawaterways.com/offers/solo-travelers', '<strong>A few,</strong> on four or more river ships. No supplement', 'Free, 10% or 25% extra on some dates'),
 ('Ambassador (UK)', 'https://www.ambassadorcruiseline.com/deals/solo-cruisers/', '<strong>Yes, on every ship.</strong> No supplement', 'Extra, but usually less than double'),
 ('Avalon Waterways', 'https://www.avalonwaterways.com/why-avalon/solo-traveling/', 'No special cabins', 'No supplement on most of its Europe river cruises'),
 ('Celebrity', 'https://www.celebritycruises.com/int/things-to-do-onboard/staterooms/single-stateroom', '<strong>Yes,</strong> on Edge Series ships and Silhouette', 'Extra'),
 ('Fred. Olsen (UK)', 'https://www.fredolsencruises.com/blog/how-to-choose-your-cruise-cabin', '<strong>Yes.</strong> Over 40 on Bolette and on Borealis, over 60 on Balmoral', 'Extra'),
 ('Holland America', 'https://www.hollandamerica.com/blog/cruise-planning/7-travel-tips-for-cruises-for-singles/', '<strong>Yes,</strong> on Koningsdam, Nieuw Statendam and Rotterdam. No supplement', 'Not stated on that page. Standby fares are double'),
 ('Hurtigruten', 'https://www.hurtigruten.com/en/why-hurtigruten/cruise-types/solo-cruises-in-norway', '<strong>A few,</strong> on Polarlys, Richard With and Vesterålen', 'Extra, less on some dates'),
 ('HX', 'https://www.travelhx.com/en-us/offers/solo-traveller-low-rates/', 'No special cabins', '25% to 70% extra until the solo places run out, then double. Free on some dates'),
 ('Norwegian', 'https://www.ncl.com/staterooms/studio-and-solo', '<strong>Yes, on every ship.</strong> Inside, sea view and balcony', 'Not stated on that page'),
 ('Riviera Travel', 'https://www.rivieratravel.com/river-cruises/solo-exclusive-river-cruise', '<strong>A whole river ship</strong> for solo travelers, the George Eliot', 'No supplement on some dates'),
 ('Royal Caribbean', 'https://www.royalcaribbean.com/aus/en/faq/questions/can-i-purchase-a-stateroom-for-one-person', '<strong>Yes,</strong> on Quantum and Oasis Class ships', 'Normally double'),
 ('Saga (UK)', 'https://travel.saga.co.uk/cruises/ocean/the-saga-cruise-experience/solo-travellers', '<strong>Yes.</strong> 109 balcony cabins for one on each ocean ship', 'Not stated on that page'),
 ('Seabourn', 'https://www.seabourn.com/en/us/special-offers/offers-card-configuration/solo-travelers', 'None mentioned', 'Normally double. From 25% extra on some dates'),
 ('Silversea', 'https://www.silversea.com/best-luxury-cruise-deals/single-occupancy-supplements.html', 'None mentioned', 'From 25% extra on some dates'),
 ('Uniworld', 'https://www.uniworld.com/us/current-offers/2027-solo', 'None mentioned', 'No supplement on some 2027 dates'),
 ('Virgin Voyages', 'https://www.virginvoyages.com/ahoy/stories/cruising-solo', '<strong>Yes</strong>', 'Less than the usual extra on some dates'),
 ('Windstar', 'https://www.windstarcruises.com/specials/reduced-single-supplement/', 'None mentioned', 'Normally 75% extra. 20% on some dates'),
]
CABIN_TABLE = '<table><thead><tr><th scope="col">Line</th><th scope="col">Cabins for one?</th><th scope="col">A normal cabin to yourself</th></tr></thead><tbody>' + ''.join(f'<tr><th scope="row"><a href="{u}" rel="noopener">{n}</a></th><td>{a}</td><td>{b}</td></tr>' for n, u, a, b in SOLO_CABINS) + '</tbody></table>'

CABIN = '''
<form class="tool" id="tool" aria-label="Cruise cabin cost calculator">
 <div class="pair"><div><label for="fare">Fare per person, two sharing</label><input type="number" id="fare" min="0" step="any" value="900" inputmode="decimal"></div><div><label for="tax">Taxes and port fees, per person</label><input type="number" id="tax" min="0" step="any" value="150" inputmode="decimal"></div>
 <div><label for="sup">Solo supplement, %</label><input type="number" id="sup" min="0" max="300" step="any" value="100" inputmode="decimal"></div><div><label for="solo">Solo cabin price, if there is one</label><input type="number" id="solo" min="0" step="any" placeholder="Optional" inputmode="decimal"></div></div>
 <div id="out" role="status"></div>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),val=i=>Math.max(0,+$(i).value||0),f=x=>Math.round(x).toLocaleString('en-US');
function show(){const share=val('fare')+val('tax'),alone=val('fare')*(1+val('sup')/100)+val('tax'),solo=val('solo'),best=solo?Math.min(alone,solo):alone,save=best-share;
 $('out').replaceChildren(el('strong',{textContent:save>=1?'Sharing saves you '+f(save):'Sharing doesn’t save you anything'}),el('p',{textContent:'Sharing a cabin: '+f(share)+' each'}),el('p',{textContent:'A normal cabin to yourself: '+f(alone)}),...(solo?[el('p',{textContent:'A solo cabin: '+f(solo)})]:[]),el('p',{textContent:'Tips, drinks and insurance are extra either way.'}))}
$('tool').oninput=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

COMPANY = [
('festival-buddy', f'Find a Festival Buddy, and {len(FESTIVALS)} Festival Dates for 2027', 'Find a festival buddy',
 'Got a ticket and nobody to go with? Dates for 54 festivals, and where to find people.',
 f'No one to go to a festival with? See where to find a festival buddy, 2027 dates for {len(FESTIVALS)} festivals from Mardi Gras to Coachella, and how to share a tent.',
 'festival', '''
<p class="lead">Your friends like the band. They don’t like the band enough to sleep in a field. Thousands of other people have the same problem and the same ticket.</p>
<h2>Where to find someone with the same ticket</h2>
<ul><li><strong>The festival’s own community.</strong> Many have official groups or forums, often with a thread for people going alone. Start there.</li><li><strong>The artist’s fans.</strong> A fan group will have twenty people going to your exact date.</li><li><strong><a href="https://apps.apple.com/us/app/radiate-festivals-edm-events/id939284774" rel="noopener">Radiate</a>.</strong> A free app, mostly for dance music, that shows who’s going to your festival and has a chat for it.</li><li><strong>Ride-share threads.</strong> People with a car and a spare seat want company and gas money.</li><li><strong>Volunteering.</strong> Many festivals swap shifts for a ticket, and you get a team on day one.</li><li><strong>A travel buddy app.</strong> Post the festival name, the days and what you need: a ride, a camp or a friend for one act.</li><li><strong>On a music cruise, ask the organizer.</strong> Some will <a href="../cruise-buddy/#music">match you with a cabinmate</a>, so you don’t pay for two.</li></ul>
<h2>2027 festival dates</h2>''' + FESTIVAL_LIST + calendar_links('festivals-2027') + '''
<p>Dates are from the festivals’ own sites on January 1, 2027. If you can’t camp, or we don’t say, plan on a room.</p>
<ul><li><strong>Taking 2027 off:</strong> <a href="https://www.bonnaroo.com/" rel="noopener">Bonnaroo</a> and <a href="https://www.bostoncalling.com/" rel="noopener">Boston Calling</a>, which both say so on their sites. <a href="https://www.envisionfestival.com/" rel="noopener">Envision</a> in Costa Rica doesn’t expect to run either.</li><li><strong>No dates yet on January 1:</strong> Lollapalooza in Chicago, and Exit in Serbia, which says July. Be careful with sites that already list dates for those.</li></ul>
<h2>Ticket dates still to come</h2>
<ul><li><strong>February 13: Tomorrowland’s main sale.</strong> Agree on a weekend before then, so nobody’s deciding in the queue.</li><li><strong>April 1 to 7: Glastonbury’s balance.</strong> If you paid a deposit, pay the rest that week. Returned tickets are <a href="https://www.glastonburyfestivals.co.uk/info/" rel="noopener">resold in spring</a>, with no date yet. You need to register before you can buy one.</li><li><strong>By April or May: Oktoberfest tables.</strong> More on those below.</li><li><strong>Not announced: Burning Man.</strong> <a href="https://burningman.org/black-rock-city/ticketing-information/" rel="noopener">Its ticket page</a> had no 2027 dates on January 1. In 2026 the main sale was April 29, and you had to register nine days before.</li></ul>
<h2>Oktoberfest 2027 without a big group</h2>
<p>It runs from September 18 to October 3. Getting in is free. The hard part is a seat, because the tents <a href="https://www.oktoberfest.de/en/tents/reservations-oktoberfest/booking-oktoberfest-book-table-oktoberfest" rel="noopener">only reserve whole tables</a>, for eight to ten people.</p>
<ul><li><strong>Fewer than eight of you? Go without a booking.</strong> In the big tents, at least a quarter of the seats can’t be reserved. On weekends and holidays it’s 40 percent until 3 p.m. Go early, and on a weekday if you can.</li><li><strong>Or fill a table.</strong> Find the other people first, then book. The reservation is free, but you pay up front for food and drink vouchers. They average about €350 a table, so about €35 each for ten.</li><li><strong>Book with the tent itself.</strong> Most open their 2027 bookings by April or May, and say when on their own sites. There’s no central office. Be wary of anyone selling a table who isn’t the tent or the official resale portal.</li><li><strong>Sit outside.</strong> Beer garden tables can’t be reserved at all, so everybody there just turned up.</li><li><strong>Book the bed now.</strong> Pick one you can cancel, and split it. Then sort out the table.</li></ul>
<h2>Mardi Gras 2027 without a group</h2>
<p>It’s early in 2027: Fat Tuesday is <strong>February 9</strong>. In New Orleans there are <a href="https://www.neworleans.com/events/holidays-seasonal/mardi-gras/the-ultimate-mardi-gras-guide/" rel="noopener">parades every night from February 3</a>. You don’t need a ticket to stand in the street, so the cost is the room, and that’s the part to share.</p>
<ul><li><strong>Pick your days first.</strong> Saturday to Tuesday is the loudest, and the dearest. The weekend before, January 30 and 31, has parades too. One is for dogs: the <a href="https://www.mardigrasneworleans.com/parades/" rel="noopener">Krewe of Barkus</a>, on the Sunday in the French Quarter.</li><li><strong>Share the room with two beds, not one.</strong> Agree who pays if somebody drops out, and check the hotel’s minimum stay.</li><li><strong>Leave the car.</strong> Streets close for the parades. Stay where you can walk to one and back.</li><li><strong>Choose a corner.</strong> “On the parade route” is miles long. Name a street corner and a time, in case your phones stop working.</li><li><strong>Know how the night ends.</strong> Who walks back with whom, and at what time.</li></ul>
<p>Want it smaller or cheaper? <a href="https://mobilecarnivalmuseum.com/parade-schedule/" rel="noopener">Mobile</a> starts on January 22, and <a href="https://www.visitgalveston.com/events/annual-events/mardi-gras/" rel="noopener">Galveston</a> on January 29. Both end on the same Tuesday.</p>
<p>Look for company as soon as you’ve got a ticket. Rooms and rides fill up long before the music starts.</p>
<h2>What to agree on</h2>
<ol><li><strong>Which acts you won’t miss.</strong> You don’t need the same list, just one or two in common.</li><li><strong>Front, middle or near the bar.</strong> This matters more than taste in music.</li><li><strong>What time you’ll sleep.</strong></li><li><strong>Drink and drugs.</strong> Say plainly what you do and don’t want around you.</li><li><strong>What happens when you lose each other.</strong> You will.</li></ol>
<h2>Sharing a tent or a ride</h2>
<p>Meet for a coffee or at least a video call first. Bring your own small tent if you can, and pitch next to each other. You’ll sleep better and you can always leave. For the drive, work out each share with the <a href="../road-trip-gas-split-calculator/">gas split calculator</a> before you set off.</p>
<h2>On the day</h2>
<ul><li>Choose a meeting place that isn’t “by the stage”. Pick something tall and boring.</li><li>Phones die and networks jam, so set times: “the flagpole at six and at ten”.</li><li>Keep your own ticket, card, phone and way home.</li><li>Look after each other’s drinks, and know where the medical tent is.</li></ul>
<h2>Buying a ticket from someone</h2>
<p>Use the festival’s official resale if there is one. If a new “buddy” offers a cheap ticket and wants a bank transfer first, walk away.</p>''',
 [('Is it weird to go to a festival alone?', 'Not at all. Lots of people do, and it’s easy to talk to strangers when you’re all there for the same thing. Camping near other solo visitors or volunteering helps.'),
  ('When is Mardi Gras 2027?', 'Tuesday, February 9, 2027. New Orleans has parades every night from February 3, Mobile’s begin on January 22 and Galveston’s on January 29.'),
  ('Can you go to Mardi Gras alone?', 'Yes. The parades are in the street and free to watch, and everyone talks to everyone. Sort out your room early, stay within a walk of a parade, and tell someone your plan for getting back.'),
  ('Can you go to Oktoberfest alone?', 'Yes. You don’t need a ticket or a reservation, and tables are shared, so you’ll be sitting with other people. Go early on a weekday and look for the unreserved seats, or sit in a beer garden, where nothing can be booked.'),
  ('When can you book Oktoberfest 2027 tables?', 'Most tents open bookings by April or May 2027, each on its own website. They only take whole tables of eight to ten people.'),
  ('How do I find people to go to a concert with?', 'Try the artist’s fan groups and the venue or tour’s own pages, and post your exact date. Meet somewhere public first and keep your own ticket and way home.')],
 ('Going to a festival this year? Post it and find your camp.', 'Find a festival buddy free')),

('cruise-buddy', 'Find a Cruise Buddy, or a Solo Cabin: 17 Lines Compared', 'How to find a cruise buddy',
 'Share the cabin, or find a line with solo cabins. We compared 17.',
 'Eleven cruise companies that find you a roommate, music cruises included, and what 17 lines charge one person. See if sharing a cabin is worth it.',
 'boat', '''
<p class="lead">Cruise fares are usually priced for two in a cabin, so going alone can cost far more per person. A cruise buddy fixes that. You’ll also be sharing a very small room, so choose carefully. First, see whether sharing is worth it. The amounts are only examples. Put in the ones from your sailing.</p>''' + CABIN + '''
<h2>Where to look</h2>
<ul><li><strong>Roll calls.</strong> Cruise forums run a thread for each sailing, where passengers say hello before they board. Look for yours.</li><li><strong>Solo cruise groups.</strong> Some travel agents organize groups for people sailing alone and can match roommates. Ask <a href="../friend-canceled-trip/">what happens if yours drops out</a>.</li><li><strong>Friends of friends.</strong> Someone’s aunt has been wanting to do this for years.</li><li><strong>Travel buddy apps.</strong> Post the ship, the date and whether you’re after a roommate or just company at dinner.</li></ul>
<h2>Roommate, or just company?</h2>
<p>These are different things. If all you want is someone to have dinner and go ashore with, book your own cabin and find people on the roll call. Look at solo cabins and sailings with a reduced <a href="../single-supplement/">single supplement</a> before you decide you need to share.</p>
<h2>Cruises with solo cabins or no single supplement</h2>
<p>A cabin for one is usually the cheapest way to sail alone without sharing. There aren’t many on each ship, and they go first. “Double” means you pay both fares.</p>''' + CABIN_TABLE + '''
<p>We read these on the lines’ own sites on January 1, 2027. We don’t earn anything from the links. Dates and offers change, so check your sailing. Cunard, P&amp;O, MSC and Oceania aren’t here because we couldn’t open their pages, so ask them directly.</p>
<h2>Which lines will find you a roommate?</h2>
<p>The big lines mostly don’t. None of the pages in that table offers to. Small expedition ships often do, and so do agencies that run singles groups on ordinary ships. They all match people of the same gender.</p>
<table><thead><tr><th scope="col">Company</th><th scope="col">No match?</th><th scope="col">Good to know</th></tr></thead><tbody>
<tr><td><a href="https://www.quarkexpeditions.com/blog/traveling-solo-to-antarctica-2" rel="noopener">Quark Expeditions</a></td><td>No extra to pay</td><td>Arctic and Antarctica. Ask for “Request-Share”</td></tr>
<tr><td><a href="https://oceanwide-expeditions.com/blog/cruising-solo-the-benefits-of-single-passenger-polar-travel" rel="noopener">Oceanwide Expeditions</a></td><td>No extra to pay</td><td>Arctic and Antarctica. You book one bed, not a cabin. A cabin to yourself is 1.7 times the price</td></tr>
<tr><td><a href="https://www.expeditions.com/plan/solo-travelers" rel="noopener">National Geographic-Lindblad</a></td><td>No extra to pay</td><td>On some ships</td></tr>
<tr><td><a href="https://www.aurora-expeditions.com/solo-travellers/" rel="noopener">Aurora Expeditions</a></td><td>Ask them</td><td>You may share with one person or two. There are also 10 cabins for one on every sailing</td></tr>
<tr><td><a href="https://www.adventurecanada.com/solo-travelling" rel="noopener">Adventure Canada</a></td><td>Ask them</td><td>In one cabin category on each ship, while there’s room</td></tr>
<tr><td><a href="https://www.singlescruise.com/?page=experience" rel="noopener">SinglesCruise</a></td><td>Ask them</td><td>An agency with groups on ordinary ships. Free matching, near your age if they can. Nonsmokers only</td></tr>
<tr><td><a href="https://www.olivia.com/personalized-programming/solos" rel="noopener">Olivia</a></td><td>Ask them</td><td>Trips for lesbians and queer women. On certain trips, and you have to call</td></tr>
</tbody></table>
<p>From their own sites on January 1, 2027. We don’t earn anything from these links.</p>
<p>Everywhere else, you’ll need to find the person yourself. Ask any line two things: “Do you match roommates?” and “What do I pay if you can’t find one?”</p>
<h2 id="music">Music and party cruises that find you a cabinmate</h2>
<p>A concert at sea is an easy trip to join alone, because you already have something to talk about. These four will match you with someone to share with, so you don’t have to pay for two.</p>
<table><thead><tr><th scope="col">Cruise</th><th scope="col">Next dates</th><th scope="col">How sharing works</th></tr></thead><tbody>
<tr><td><a href="https://shiprocked.com/pages/cabinmate-match-program" rel="noopener">ShipRocked</a> (rock)</td><td>January 24 to 30, 2027. The site shows a waiting list</td><td>You book one bed in a cabin for two, three or four. Matched by gender and age group</td></tr>
<tr><td><a href="https://70000tons.com/faq/" rel="noopener">70000 Tons of Metal</a></td><td>See its site</td><td>You buy a “single ticket” in a shared cabin, for $100 extra. Matched by gender</td></tr>
<tr><td><a href="https://atlantisevents.com/solo-travelers" rel="noopener">Atlantis</a> (gay cruises and resorts)</td><td>March 7 to 14 and March 27 to April 3, 2027, then more</td><td>It finds you a roommate for free. A cabin to yourself costs double</td></tr>
<tr><td><a href="https://welcometojamrockreggaecruise.com/need-a-roommate/" rel="noopener">Welcome to Jamrock</a> (reggae)</td><td>November 13 to 18, 2027</td><td>Two to a balcony cabin. Matched by sex, and within five years of your age if they can. You meet on board</td></tr>
</tbody></table>
<p>From their own sites on January 1, 2027. We don’t earn anything from these links. Ask each one what you pay if there’s no match.</p>
<p>Going on The Rock Boat (February 2 to 7), Cayamo (February 26 to March 5) or EDSea (January 26 to 31)? Their shared organizer, Sixthman, charges one person in a cabin the fare for two, and we found no matching on the pages we read. <a href="../travel-buddy-safety/">Find your own cabinmate carefully</a>, and get both names on the booking before its deadline for changes.</p>
<h2>Ask before you share a cabin</h2>
<ul><li>Do you snore? Do you mind if I do?</li><li>What time do you go to bed, and get up?</li><li>Twin beds, confirmed in writing by the cruise line?</li><li>Who gets the bed by the bathroom?</li><li>How do you feel about each of us having the cabin alone for an hour a day?</li><li>Do you smoke or vape?</li></ul>
<h2>Money and cancellations</h2>
<p>Ask the cruise line or agent these before you pay: Can we each pay our own half? If one of us cancels, what does the other owe? <a href="../friend-canceled-trip/#swapbox">Can we change a name</a>, and until when? On many bookings the person left behind can end up paying the solo rate, so agree in writing who covers that. Each buy your own insurance.</p>
<h2>Meet first</h2>
<p>You can’t leave a ship at sea. Have at least one long video call, and if you can, spend a weekend somewhere first with separate rooms. Keep your own documents, cards and onboard account. Never put someone you’ve just met on your card. Then read the <a href="../travel-buddy-safety/">safety checklist</a>.</p>''',
 [('How do I find someone to share a cruise cabin with?', 'Look at the online roll call for your sailing, ask agents who run solo groups about roommate matching, or post your ship and date on a travel buddy app. Always talk by video before booking together.'),
  ('Do cruise lines match roommates?', 'The big ones mostly don’t. Small expedition lines such as Quark, Oceanwide and Lindblad do, with someone of the same gender, and say you don’t pay extra if they can’t find anyone. The SinglesCruise agency matches people on ordinary ships.'),
  ('Can I go on a music cruise alone?', 'Yes, and some will find you a cabinmate so you don’t pay for two. ShipRocked, 70000 Tons of Metal and Welcome to Jamrock all do. On cruises run by Sixthman, such as The Rock Boat and Cayamo, one person in a cabin pays the fare for two.'),
  ('Which cruises have no single supplement in 2027?', 'Holland America, Ambassador and AmaWaterways have some cabins for one with no supplement. Avalon drops it on most of its Europe river cruises. Riviera Travel and Uniworld drop it on some dates. These go early, so check your sailing first.'),
  ('Which cruise line is best for solo travelers?', 'For choice, Norwegian: cabins for one on its whole fleet, in several types. For a small river ship with only solo travelers, look at Riviera Travel’s George Eliot. Compare the total price for your dates, because a sale on a normal cabin can beat a solo one.'),
  ('Can you go on a cruise by yourself?', 'Yes. Norwegian has solo cabins on every ship, and Royal Caribbean, Celebrity, Holland America and Virgin have them on some or all of theirs. Check the total fare, because a normal cabin to yourself can cost the price for two.')],
 ('Name your ship and your date. Someone wants the other bed.', 'Find a cruise buddy free')),

('find-a-dive-buddy', f'How to Find a Dive Buddy: {DIVE_COUNT} Clubs, Boats and Trips', 'How to find a dive buddy',
 f'{DIVE_COUNT} clubs, boats and trips, what to ask, and when to stop before you fly.',
 f'{DIVE_COUNT} dive clubs, boats and trips you can join alone, and which ones find you a buddy or roommate. Plus how long to wait before you fly.',
 'reef', '''
<p class="lead">You’re certified, you’ve got the logbook, and your partner gets seasick. Diving alone isn’t the answer, and you don’t need to put up with whoever’s left over on the boat, either.</p>
<h2>Where divers find each other</h2>
<ul><li><strong>Your local club or dive center.</strong> Pool nights and quarry weekends are where regular buddies come from, even if your nearest sea is hours away.</li><li><strong>The center at your destination.</strong> Write before you go. Tell them your certification, number of dives and last dive, and ask to be paired with someone similar.</li><li><strong>Liveaboards.</strong> Plenty of people come alone, and you’ll have a boat full of divers for a week. Ask how they pair solo divers.</li><li><strong><a href="https://www.divebuddy.com/" rel="noopener">DiveBuddy</a>.</strong> A community for scuba divers only, running since 1998. You can search for a buddy near home or near the place you’re going.</li><li><strong>A course.</strong> The next certification comes with classmates at exactly your level.</li><li><strong>Travel buddy apps.</strong> Say where, when, your level and what you like: wrecks, reefs or photographing one shrimp for forty minutes.</li></ul>
''' + DIVE_TABLE + '''<h2>Ask before you agree</h2>
<ol><li>What’s your certification, and how many dives have you done?</li><li>When was your last one, and in what conditions?</li><li>Do you take photos? (You’ll be waiting. Decide if you mind.)</li><li>How’s your air?</li><li>When did you last call off a dive?</li></ol>
<p>Be just as honest about yourself. “It’s been two years” is useful information, not a confession.</p>
<h2>Before you get in the water</h2>
<ul><li>Agree on the plan, depth, time and turning point.</li><li>Go through your signals, even the obvious ones.</li><li>Check each other’s equipment the way you were trained to.</li><li>Agree what you’ll do if you’re separated.</li><li>Anyone can end the dive at any time, for any reason, with no discussion.</li></ul>
<p>Start with an easy, shallow dive with a guide. Stay within your training, follow your center’s advice, and see a doctor about anything medical. This page isn’t dive training.</p>
<h2>When to stop diving before you fly</h2>''' + NOFLY + '''
<p>You can’t dive in the morning and fly home at lunch. <a href="https://dan.org/health-medicine/health-resource/health-safety-guidelines/guidelines-for-flying-after-diving/" rel="noopener">Divers Alert Network’s guidelines</a> suggest waiting at least 12 hours after a single no-stop dive, and at least 18 hours after several dives or several days of diving. Dives with decompression stops need longer. Waiting a full 24 hours is an easy rule for a group to agree on, and no wait removes the risk completely.</p>
<ul><li>If you feel unwell after diving, don’t fly. Get medical help first.</li><li>Some boats want a full 24 hours. Ask yours.</li><li>Compare flight times before you agree on the last boat. One buddy may have to stop a day earlier.</li><li>Keep the final day for the town, the beach and drying your gear.</li><li>Ask your center about driving over high mountains too, since going up by road can matter as well.</li></ul>
<h2>Sharing the trip as well</h2>
<p>Dive trips are easy to split: rooms, car, boat days. Meet above water first, and take the <a href="../travel-compatibility-quiz/">travel compatibility quiz</a> for the hours when you’re dry.</p>''',
 [('Can I go on a dive trip alone?', 'Yes. Many dive centers and boats will find you a buddy, but not all do, and some leave pairs to dive without a guide. Contact them first with your certification, number of dives and most recent dive, and ask how they match people.'),
  ('How long after diving can you fly?', 'Divers Alert Network suggests at least 12 hours after a single no-stop dive, and at least 18 hours after several dives or several days of diving. After dives with decompression stops, wait much longer than 18 hours. Many divers keep to 24 hours or more.'),
  ('How do I know if a dive buddy is any good?', 'Listen for honesty about recent experience and when they last called off a dive. Then do an easy, guided dive together before anything deeper.')],
 ('Your dates, your level, your reef. Find someone to go down with.', 'Find a dive buddy free')),

('road-trip-buddy', 'Find a Road Trip Buddy, and What a Second Driver Costs', 'Find a road trip buddy',
 'Where to look, what to ask, and what a second driver costs.',
 'How to find a road trip buddy, and what to ask before you share a car. Plus what 11 US rental companies charge for a second driver, worked out for your trip.',
 'road', '''
<p class="lead">A road trip alone is lovely for two days. Then you’re paying for all the gas, eating a sandwich at a pump, with nobody to say “look at that” to.</p>
<h2>Be exact about the trip</h2>
<p>Write one line that somebody could say yes to:</p>
<ul><li>“Denver to Moab and back, 8 to 14 May. My car, two of us, cheap motels and one splurge. Looking for someone who can drive.”</li></ul>
<p>Say whose car it is, whether you need another driver, and what you expect each person to pay.</p>
<p><strong>Planning the route together?</strong> <a href="../files/road-trip-planner.xlsx" download>Get the road trip planner for Excel and Google Sheets</a>. Each leg gets its hours, its gas, a driver and a bed.</p>
<h2>Routes people say yes to</h2>
<ul><li><strong>Three days:</strong> a loop from one city, with one national park in it. Easy to join and easy to forgive. If it’s for a famous hike, <a href="../hiking-permit-lottery-dates/">check the permit dates</a> before you fix yours.</li><li><strong>A week:</strong> the Utah parks, the California coast, or the Blue Ridge Parkway in fall.</li><li><strong>Two weeks:</strong> Denver to Seattle through Yellowstone, or New Orleans to Chicago by way of a lot of music.</li><li><strong>One way:</strong> you’re moving house or bringing back a car. Someone else needs to get there too, and you both save.</li></ul>
<p>Keep it under about 300 miles a day, less in the mountains. Past that you’re not on a trip together, you’re on a shift.</p>
<h2>Where to look</h2>
<ul><li>Friends of friends, with the exact line above.</li><li>Clubs that travel anyway: climbing, hiking, photography, surfing.</li><li>Hostel noticeboards and ride-share groups, for one leg at a time.</li><li><a href="../travel-buddy-apps/">Travel buddy apps</a>, where you can see who’s going the same way.</li><li><strong>Clubs for solo RV travelers.</strong> <a href="https://wanderingindividualsnetwork.com/faq" rel="noopener">Wandering Individuals Network</a> runs group trips all year, for $125 a year. <a href="https://sistersonthefly.com/" rel="noopener">Sisters on the Fly</a> runs women’s camping and road trips all over the US.</li></ul>
<h2>Seven things to ask</h2>
<ol><li>How long have you had your license? Any trouble with it?</li><li>How many hours a day do you like to drive?</li><li>Are you all right driving at night, in rain, in mountains?</li><li>Music, podcasts, <a href="../road-trip-games/">games</a> or quiet?</li><li>Smoking, vaping or eating in the car?</li><li>Do you mind stopping for photos, or do you want to get there?</li><li>What do we do if one of us wants out halfway?</li></ol>
<h2>Sort out the car</h2>
<ul><li><strong>Insurance.</strong> Every driver must be covered, whether it’s your policy or the rental contract. Check, don’t assume.</li><li><strong>Damage and tickets.</strong> Agree that whoever’s driving pays their own fines, and how you’ll split an excess.</li><li><strong>Fuel.</strong> Use the <a href="../road-trip-gas-split-calculator/">gas split calculator</a>, and decide whether the car’s owner pays less.</li></ul>
''' + DRIVERS + '''<h2>Visiting US national parks from abroad?</h2>
<p>Sharing a car saves you more than gas. Visitors of 16 and over who don’t live in the US pay an extra $100 each at 11 big parks, including the Grand Canyon, Yosemite, Yellowstone and Zion. But the <a href="https://www.nps.gov/planyourvisit/passes.htm" rel="noopener">National Park Service</a> says one $250 Non-Resident Annual Pass covers the holder and everyone else in the same private car, for a year. For four people that’s $62.50 each. On your own, it’s all yours to pay.</p>
<p>If your buddy lives in the US, it’s cheaper still. Their $80 resident’s pass <a href="https://home.nps.gov/aboutus/nonresident-fees.htm" rel="noopener">covers visitors in their car too</a>, including the $100 each. They have to be there, with photo ID.</p>
<h2>Meet, then drive a short leg</h2>
<p>Meet in a public place. Look at each other’s license. Send a photo of the number plate and the route to someone at home. Then make the first day short, and stay somewhere with a train or bus station, so either of you can stop there without a drama. Keep your phone charged and your own bag where you can reach it.</p>
<p>Once you’re off, you’ll want <a href="../road-trip-questions/">road trip questions</a> and <a href="../road-trip-games/">bingo</a>.</p>''',
 [('How do I find someone to go on a road trip with?', 'Post one exact line with the route, dates, whose car it is and the likely cost. Try friends of friends and clubs first, then travel buddy apps and ride-share groups.'),
  ('How should you split road trip costs?', 'Divide fuel, tolls, parking and any rental evenly. If it’s one person’s own car, many groups let them pay less for fuel to allow for wear.')],
 ('Say where you’re driving. Someone needs to go that way.', 'Find a road trip buddy')),

('hostel-etiquette', f'Hostel Etiquette: 15 Dorm Rules, and {CHAIN_COUNT} Chains Compared', 'Hostel etiquette',
 'Alarms, lights, snoring and showers: how to be the one people like.',
 f'Hostel etiquette for first-timers: fifteen dorm rules, and what to say to someone who breaks them. Plus {CHAIN_COUNT} chains compared: towels, lockers and free events.',
 'city', '''
<p class="lead">There’s one rule: other people are asleep. The other fifteen are just that one, in more detail.</p>
<h2>In the dorm</h2>
<ol><li><strong>Pack the night before an early start.</strong> Nobody should hear your zip at 5 a.m.</li><li><strong>One alarm, on vibrate.</strong> Not six. Turn it off and get up.</li><li><strong>After ten, use a small light,</strong> not the big one.</li><li><strong>No plastic bags at night.</strong> They’re the loudest thing ever made.</li><li><strong>Take calls outside.</strong> All of them, including the quick ones.</li><li><strong>Headphones,</strong> always, and check they’re really connected.</li><li><strong>Keep your things on your own bunk or in your locker.</strong> The floor belongs to everyone.</li><li><strong>Don’t sit on someone else’s bed</strong> unless they ask you to.</li><li><strong>Get changed in the bathroom</strong> or under a towel. Be quick and casual, and look somewhere else when others do.</li><li><strong>No sex in the dorm.</strong> Everyone can hear. Everyone.</li></ol>
<h2>In the bathroom and kitchen</h2>
<ol start="11"><li><strong>Short showers at busy times.</strong> Take everything in with you, wear sandals, and leave it as you’d like to find it.</li><li><strong>Wash up straight after you eat.</strong> Not after your show.</li><li><strong>Label your food,</strong> and don’t touch what isn’t yours. Someone was looking forward to that yogurt.</li></ol>
<h2>With people</h2>
<ol start="14"><li><strong>Say hello when you walk in.</strong> It’s the whole trick to making friends there.</li><li><strong>Headphones on means not now.</strong> So does a drawn curtain.</li></ol>
<h2>If someone else is the problem</h2>
<p>Say it once, quietly and kindly: “Sorry, would you mind doing that outside?” Most people are embarrassed and stop. Here’s what to say for the rest.</p>''' + DORM_TOOL + '''
<p>If anyone makes you feel unsafe, don’t say any of this. Go straight to the staff and ask for another room.</p>
<h2>Choosing a bed, and a hostel</h2>
<ul><li><strong>Bottom bunk</strong> if you get up at night. <strong>Top bunk</strong> if you want to be left alone.</li><li><strong>Away from the door and the bathroom</strong> if you sleep lightly.</li><li><strong>Smaller rooms cost a little more</strong> and are far quieter. Four people is one snorer. Twelve is a choir.</li><li><strong>Read the reviews for the word “party”.</strong> It’s praise or a warning, and only you know which.</li><li><strong>Look for a kitchen and a shared table.</strong> That’s where people meet. A bar where everybody’s on their phone isn’t the same.</li></ul>
''' + CHAIN_TABLE + '''<h2>What to bring for a dorm</h2>
<p>A padlock, earplugs, an eye mask, sandals for the shower, a quick-drying towel, a small light, and a long cable, because the socket’s always at the other end. The <a href="../solo-travel-packing-list/">solo packing list</a> has the rest.</p>
<h2>If you snore</h2>
<p>You can’t help it, but you can warn people when you arrive, take a bottom bunk in a corner, and keep a few spare earplugs to hand out. It turns a villain into a hero.</p>
<h2>Look after your stuff</h2>
<p>Bring a padlock, use the locker, and sleep with your passport, phone and cards close by. Most people are lovely, and one isn’t.</p>
<p>First time? Read <a href="../first-solo-trip/">your first solo trip</a> and <a href="../make-friends-while-traveling/">how to make friends while traveling</a>.</p>''',
 [('What should you not do in a hostel dorm?', 'Don’t turn on the main light at night, set several alarms, pack noisily at dawn, take calls in the room or spread your things over the floor.'),
  ('Do people change clothes in hostel dorms?', 'Mostly in the bathroom, or quickly under a towel. In shared rooms, be discreet and give others the same privacy.')],
 ('Meet the people before the dorm does.', 'Meet travelers free')),

('solo-travel-packing-list', f'Solo Travel Packing List, and Does Your Bag Fit {BAG_COUNT} Airlines?', 'Solo travel packing list',
 f'What to bring, and whether your bag fits {BAG_COUNT} airlines.',
 f'A printable solo travel packing list: what to carry when nobody else has a spare. Plus a cabin bag checker for {BAG_COUNT} airlines, and the new power bank rules.',
 'plane', '''
<p class="lead">When you travel with friends, somebody always has a plug adapter. Alone, you’re that somebody. So bring fewer clothes and more backups.</p>''' + SOLO_PACK + '''
<p><strong>Want it on paper?</strong> <a href="../files/solo-travel-packing-list.pdf">Print the one-page PDF</a>, with boxes to tick and room for your own things.</p>
<h2>The test: can you carry it up the stairs?</h2>
<p>Nobody’s going to watch your suitcase while you buy a ticket, or take the other end on the steps. Pack, then walk round the block with all of it. If you’re annoyed by the end, take three things out.</p>
<h2>Split your money</h2>
<p>Put one card and some cash in your wallet, and another card and some cash somewhere else completely. If you lose one, it’s a bad morning. If you lose both, it’s a bad trip.</p>
<h2>Clothes for any length of trip</h2>
<p>Pack for five days and wash. For mild weather that’s:</p>
<ul><li>Four tops, two bottoms and one warm layer that all go together.</li><li>Five pairs of underwear and socks. You can wash two in a sink.</li><li>A light rain jacket.</li><li>One pair of shoes you’ve already walked ten miles in, and one pair of sandals.</li><li>One thing you’d wear to a nice dinner, because you might get asked.</li></ul>
<h2>Six things that earn their place</h2>
<ul><li>Earplugs and an eye mask.</li><li>A small padlock.</li><li>A long charging cable.</li><li>A cloth bag, for shopping, laundry and the beach.</li><li>A pen. Forms still exist.</li><li>Snacks for the moment when everything’s shut and you’re about to cry.</li></ul>
<h2>Leave these at home</h2>
<ul><li>Jewelry you’d cry over.</li><li>“Just in case” shoes.</li><li>Full-size bottles. They sell shampoo there.</li><li>A towel, if you’ve checked that your place has them.</li><li>Clothes you don’t wear at home. You won’t wear them there either.</li></ul>
<h2>Women, men, anyone</h2>
<p>The list is the same, plus your own basics. Pack enough period products or contact lenses for the first week, because your brand may not be there. Check how people dress where you’re going, and bring one thing that covers shoulders and knees for religious places.</p>
''' + BAG_TABLE + '''<h2>Check your medicine</h2>
<p>Some countries restrict ordinary medicines. Look at the official advice for your destination before you zip up.</p>
<p>Going with others? Use the <a href="../group-trip-packing-list/">group packing list</a>, so you don’t bring six first aid kits.</p>''',
 [('What should I pack for my first solo trip?', 'One bag you can carry easily, about five days of clothes, a second bank card kept separately, a power bank, your medicine, and your first address saved offline.'),
  ('Is one bag enough for solo travel?', 'For most trips, yes. Pack for five days and do laundry. A bag you can lift on your own makes stairs, trains and small rooms much easier.')],
 ('Packed for one. Want company when you get there?', 'Meet travelers free')),

('flying-alone-first-time', f'Flying Alone for the First Time, and the Age {AIR_COUNT} Airlines Allow', 'Flying alone for the first time',
 'When to leave home, and what happens in order after that.',
 f'Flying alone for the first time? Work out when to leave home, see each step at the airport, and check how old you have to be to fly alone on {AIR_COUNT} airlines.',
 'plane', '''
<p class="lead">An airport is just a series of queues in a fixed order. Nobody can tell it’s your first time, and staff answer the same questions all day. First, when to leave the house. Then, the order. Under 18? <a href="#young">See how old each airline wants you to be</a>.</p>''' + LEAVE + '''
<h2>The day before</h2>
<ul><li>Check in on the airline’s app or website, and save your boarding pass offline.</li><li>Check the bag sizes on <strong>your</strong> ticket. Cheap fares often don’t include a big cabin bag, and paying at the gate costs more. <a href="../solo-travel-packing-list/#bagbox">See if your bag fits</a>.</li><li>Put liquids, chargers, medicine and documents where you can reach them.</li><li>Check which terminal, and how long it takes to get there.</li></ul>
<h2>What to have on you in the US</h2>
<ul><li><strong>ID.</strong> Adults need a REAL ID license or another accepted ID, such as a passport, even for a flight inside the country. The <a href="https://www.tsa.gov/realid" rel="noopener">TSA says</a> anyone without one must pay a $45 fee to have their identity checked. It takes extra time, and <a href="https://www.tsa.gov/tsaconfirmid" rel="noopener">it might not work</a>, so bring the right ID.</li><li><strong>Liquids.</strong> Containers of 3.4 ounces (100 ml) or less, all in one quart-sized bag. Anything bigger goes in a checked bag. That’s the <a href="https://www.tsa.gov/travel/security-screening/liquids-aerosols-gels-rule" rel="noopener">TSA’s rule</a>, and toothpaste counts.</li><li><strong>Power banks.</strong> They go in the bag you carry on, never in a checked one. If staff take your cabin bag at the gate because the plane’s full, <a href="https://www.faa.gov/hazmat/packsafe/lithium-batteries" rel="noopener">take the power bank out first</a> and keep it with you. On international flights <a href="https://www.icao.int/news/new-power-bank-restrictions-will-safeguard-international-aviation" rel="noopener">the limit is two each</a>, and you can’t recharge them on board. Some airlines are stricter, so check yours.</li></ul>
<p>Leaving from another country? Check that airport’s own page, because the rules differ. Checked in December 2026.</p>
<h2>At the airport, in order</h2>
<ol><li><strong>Arrive.</strong> Airlines often suggest about two hours before a short flight and three before a long one. Yours will say.</li><li><strong>Bag drop,</strong> only if you’re checking a bag. Keep the little sticker they give you. That’s how they find it.</li><li><strong>Security.</strong> Have your boarding pass ready and empty your pockets into your coat. Do whatever the person in front does.</li><li><strong>Passport control,</strong> on many international trips.</li><li><strong>Find your gate</strong> before you eat. Look at the screens, because gates change.</li><li><strong>Be at the gate by the boarding time,</strong> not the departure time. The doors close earlier.</li></ol>
<h2>On the plane</h2>
<p>Find your seat, put the big bag above you, and keep what you need under the seat in front. If someone’s in your seat, say “I think I’m in 14A” and show them. Your ears may pop going up and down. Swallowing or chewing gum helps.</p>
<h2>If you have a connection</h2>
<ul><li>Ask at bag drop: “Will my bag go all the way through?”</li><li>When you land, follow the signs for connections or transfers, not the exit, unless you’ve been told to collect your bag.</li><li>If you’re going to miss it and it’s one booking, go to the airline’s desk. They’ll normally rebook you. Separate tickets are your own risk.</li></ul>
<h2>If it’s delayed or canceled</h2>
<p>Stay near the gate, open the airline’s app, and join the queue at the desk while you call them as well. Ask two things: “When’s the next one with a seat?” and “What are you providing?” Depending on where you’re flying, you may be owed food, a hotel or money. Keep receipts.</p>
<h2>If you’re nervous</h2>
<p>Tell the crew when you board. They’re good at this. Bumps feel worse than they are, and pilots expect them. Have something absorbing ready, and breathe out for longer than you breathe in.</p>
<h2>Arriving on your own</h2>
<p>Know how you’re getting from the airport to your bed before you leave home. Use the official taxi line, a booked transfer or the train, and ignore people offering rides inside the building. Message someone to say you’ve landed. Then you’ve done it, and next time you won’t think about it at all.</p>
''' + AGE_LIMITS + '''''',
 [('How old do you have to be to fly alone?', 'It depends on the airline. Delta, United and American let you fly without their escort service from 15, JetBlue from 14, and Southwest from 12 inside the US. Most big US airlines take children from 5 with a paid service. Ryanair and easyJet don’t take anyone under 16 alone.'),
  ('How early should I get to the airport for my first flight?', 'Follow your airline’s advice, which is often about two hours before a short flight and three before a long one. Add a little extra the first time so you’re not rushing.'),
  ('Can I ask for help at the airport?', 'Yes. Ask airline staff at bag drop or the gate anything you like. If you need assistance because of a disability or health condition, arrange it with the airline before you travel.')],
 ('Flying alone doesn’t mean arriving to nobody.', 'Meet travelers free')),

('solo-spring-break', f'Spring Break 2027 Dates for {TOTAL} Colleges, by Week and State', 'Spring break 2027 dates, and trips to take alone',
 f'See when {TOTAL} colleges are off, who shares your week, and seven trips that work for one.',
 f'Spring break 2027 dates for {TOTAL} colleges, each from the college’s own website. See who’s off the same week as you, and which beach hotels let you check in at 18.',
 'beach', '''
<p class="lead">Most colleges are off in the week of March 8 or March 15, 2027. That’s ''' + f'{OFF[8] + OFF[15]} of the {TOTAL}' + ''' we checked. Going with friends from another college? See if your weeks match. Going alone? There are seven good trips for one below.</p>
<h2>When is spring break in 2027?</h2>
<p>A few go first, in the week of March 1: Temple, Georgetown, Villanova, Ball State and some in Florida, Georgia and South Carolina. Cornell, Brown, Delaware, Missouri and several California State campuses go last, at the end of March. Pick your college and a friend’s to see if you’re off together.</p>''' + SPRING_TOOL + '''
<h2>Which week of spring break 2027 is busiest?</h2>
<p>March 8 and March 15 belong to colleges. Families come next, because more than half of the school districts we checked take the week before or after Easter, which is March 28. If you want a quieter beach, go in the first week of March or wait until after April 5.</p>''' + SPRING_BUSY + '''
<p>These are the colleges and the big US school districts we checked, not all of them. Traveling with children? Here are <a href="../vacation-with-another-family/#schools">the school districts’ dates</a>.</p>
<h2>Spring break 2027 dates by college</h2>
<p>Dates are in March unless we say otherwise. They come from each university’s own calendar, checked on December 31, 2026, or January 1, 2027. Law, medical and other schools can differ, and dates do change, so open the link before you book.</p>''' + SPRING_LISTS + '''
<h2 id="community">Community college spring break 2027</h2>
<p>''' + f'Of these {len(CC)} community and technical colleges, {sum(c[2] == 15 for c in CC)} are off in the week of March 15. That’s the busiest week for universities too, so book early if it’s yours.' + ''' Each date links to the college’s own calendar. They’re in the week matcher too.</p>
''' + CC_LISTS + '''
<p>Some wait until April: <a href="https://www.lbcc.edu/sites/main/files/file-attachments/22625_approved_academic_calendar_2026-2027.pdf" rel="noopener">Long Beach City College</a> (April 5 to 11), <a href="https://www.chattahoocheetech.edu/academic-support/docs/academic-calendar-spring.pdf" rel="noopener">Chattahoochee Tech</a> (April 5 to 10) and <a href="https://catalog.smc.edu/current/calendar/index.pdf" rel="noopener">Santa Monica College</a> (April 12 to 18).</p>
<h2>Spring break 2027 by state</h2>
<p>For when your high school friends are at different colleges in the same state. Each date is the Monday of the week off. Three go nowhere near March’s crowds: <a href="https://www.highpoint.edu/registrar/academic-calendars/" rel="noopener">High Point</a> and <a href="https://www.stjohns.edu/my-st-johns/academic-calendar" rel="noopener">St. John’s in New York</a> are off in the week of February 22, and <a href="https://www.cuny.edu/academics/academic-calendars/" rel="noopener">CUNY</a> is off April 21 to 29.</p>''' + SPRING_STATES + '''
<p>In Florida, Georgia, Ohio and South Carolina, the breaks start on three or four different Mondays. In New York there are five. North Carolina is easier: eight of the ten we checked go in the week of March 8.</p>
<p>Yale College gets two weeks: its break starts on March 6, and classes are back on March 22. Easter is March 28, so the last two weeks can be busier and cost more. Not on the list? Search your college’s name with “academic calendar 2026–27”.</p>
<p>Writing about it, or planning for a whole club? <a href="../data/spring-break-2027-colleges.csv" download>Download the list as a spreadsheet</a>. Use it anywhere, and please link back here.</p>
<h2>Friends at different colleges?</h2>
<ul><li><strong>Meet for the weekend that touches.</strong> An early break can end on the same weekend a middle one starts, such as March 13 and 14.</li><li><strong>Go to them.</strong> Their classes, your holiday. Free bed, and you see their real life.</li><li><strong>Save the big one for May.</strong> After finals, everybody’s free and prices are lower. Pick it now with the <a href="../find-a-date-that-works-for-everyone/">date finder</a>.</li></ul>
''' + CHECKIN + '''<h2>Seven solo spring break trips</h2>
<p>Your roommates are going home, going broke or going somewhere you’d hate. A solo spring break doesn’t have to mean sitting alone at a loud resort. In fact, please don’t do that one.</p>
<ol><li><strong>Volunteer week.</strong> Trail work, building or conservation. A bunk, a group and a reason to be there. Often the cheapest of the lot.</li><li><strong>Surf or <a href="../find-a-dive-buddy/">dive camp</a>.</strong> Everyone turns up knowing nobody and falls off together.</li><li><strong>One city, one hostel.</strong> Choose a place with a nightly dinner or events. Five nights, no moving about.</li><li><strong>A long train ride.</strong> Get off twice. Read, look out of the window, talk in the café car.</li><li><strong>National park base.</strong> Stay in one town and join guided hikes. Check the weather, because it can still be winter in March.</li><li><strong>Visit three friends in three cities.</strong> Free beds, local guides, no planning.</li><li><strong>Join someone’s road trip.</strong> There’s always a car with an empty seat. Here’s <a href="../road-trip-buddy/">how to find one</a>.</li></ol>
<h2>Beach rules that change for spring break</h2>
<p>Several beach towns have extra rules in March, and the fines are real. Most of these are from 2026. Cities usually set the new dates in the weeks before, so press the town’s name and check again before you pack.</p>
<table><thead><tr><th scope="col">Beach</th><th scope="col">What’s different</th></tr></thead><tbody>
<tr><td><a href="https://www.visitpanamacitybeach.com/plan-your-trip/faqs/" rel="noopener">Panama City Beach</a></td><td>No alcohol on the sand for all of March, at any age or hour. The rest of the year it’s allowed. In 2026 the city also <a href="https://pcbfl.gov/DocumentCenter/View/3981/Ordinance-1674-Temporarily-Closing-Sandy-BeachSpring-Break-2026?bidId=" rel="noopener">closed parts of the beach at night</a>.</td></tr>
<tr><td><a href="https://content.govdelivery.com/accounts/FLFORTLAUDERDALE/bulletins/40c4ed3" rel="noopener">Fort Lauderdale</a></td><td>February 28 to March 31 in 2026: no tents, tables, inflatables or amplified music by the beach. Alcohol only from approved hotels.</td></tr>
<tr><td><a href="https://www.miamibeachfl.gov/breakasweat/beach-rules/" rel="noopener">Miami Beach</a></td><td>No alcohol, coolers, tents, tables, glass or loud music, and that’s all year. On busy weekends they check bags on the way in.</td></tr>
<tr><td><a href="https://www.gulfshoresal.gov/AgendaCenter/ViewFile/Item/13808?fileID=37603" rel="noopener">Gulf Shores</a></td><td>No alcohol on the sand from March 1 to April 28 in 2026.</td></tr>
<tr><td><a href="https://www.portaransas.org/blog/stories/post/top-10-faqs-of-port-aransas/" rel="noopener">Port Aransas</a></td><td>No alcohol on the beach after 6 p.m. during spring break. Never glass.</td></tr>
<tr><td><a href="https://www.myspi.org/egov/documents/1773437004_80275.pdf" rel="noopener">South Padre Island</a></td><td>No glass and no open flames, all year. Fines go up to $2,000.</td></tr></tbody></table>
<h2>Keep it cheap</h2>
<ul><li>Travel midweek, and avoid the famous party towns. Prices jump in the busiest weeks.</li><li>Pay for one good thing and make the rest free.</li><li>Eat your big meal at lunch. Outside the US, your money goes further in <a href="../travel-buddy-for-vietnam/">Vietnam</a> or <a href="../travel-buddy-for-thailand/">Thailand</a>.</li><li>Check the age rules. Many hotels and car rental firms have a minimum age or charge extra under 25.</li></ul>
<p>Put your numbers in the <a href="../group-trip-budget-template/">budget calculator</a> with one person, then with two. You’ll see what a buddy is worth.</p>
<h2>Stay in charge of your night</h2>
<ul><li>Keep your drink with you, and stop before you need to.</li><li>Have your way home sorted before you go out.</li><li>Share your location with one friend, and agree when you’ll check in.</li><li>If a new group wants to go somewhere else, you can say no and see them tomorrow.</li></ul>
<h2>Find people before you go</h2>
<p>Ask in your college’s outdoor or travel club, or post your week on a travel buddy app. Roamsquad is for people 18 and over, and you can’t be messaged unless you’ve both said yes. Meet in public, book your own bed, and read the <a href="../travel-buddy-safety/">safety checklist</a>.</p>''',
 [('When is spring break 2027 for colleges?', f'It depends on the college. Of the {TOTAL} calendars we checked, {OFF[8] + OFF[15]} have the week of March 8 or March 15 off, and {OFF[22]} the week of March 22. Another {OFF[1]} go early, in the week of March 1. The last {OFF[29]}, including Cornell, Brown and Missouri, go from the end of March into April.'),
  ('Which colleges have the same spring break as mine?', f'Pick your college and a friend’s at the top of this page. It says whether you’re off together, and names others off that week. The biggest group we found is the week of March 15, with {OFF[15]} colleges, Ohio State, Florida and Texas at Austin among them.'),
  ('When is spring break 2027 for community colleges?', 'Each one picks its own. The week of March 15 is the most common on our list: Dallas College, Maricopa, Valencia, Montgomery College and Bunker Hill are off then. Northern Virginia, Tri-C in Cleveland and Palm Beach State go a week earlier. Miami Dade and CCAC in Pittsburgh go a week later.'),
  ('Can you stay in Cancún for spring break at 18?', 'At some hotels. Krystal Cancún and Sunscape Cancún check you in at 18. RIU takes spring break groups from 21, at five hotels only, and you have to ask first. Hard Rock and AVA want someone over 30 in each student room. Check your hotel’s own policy before you pay.'),
  ('Can you go on a spring break cruise at 18 without your parents?', 'Yes, on a few. Virgin Voyages and Margaritaville at Sea let you book at 18, and Disney Cruise Line only asks for an older adult with under 18s. From the US, Royal Caribbean, Norwegian, Princess and Holland America want someone who’s 21, and Carnival wants a parent, guardian, husband or wife, or a relative of 25 or over.'),
  ('Can you go to the Bahamas for spring break at 18?', 'Yes, if you pick the hotel with care. Atlantis and Baha Mar take guests from 18, except at Harborside. Warwick Paradise Island is 21 and over from February 15 to April 15, and Breezes wants someone who’s 25 from March to July, unless you book through its groups team.'),
  ('Where should I go for spring break by myself?', 'Somewhere with a built-in group: a volunteer week, a surf or dive camp, or a sociable hostel in a walkable city. Party resorts are the hardest places to be alone.'),
  ('Which week is the busiest for spring break 2027?', f'On our list, {OFF[8]} colleges are off in the week of March 8 and {OFF[15]} in the week of March 15. The quietest weeks are March 1, with {OFF[1]}, and March 29, with {OFF[29]}.'),
  ('Can you check into a hotel at 18 for spring break?', f'At some. Of {CHECKIN_COUNT} hotels we checked in spring break towns, four take guests at 18: The Reef and Boardwalk Beach Hotel in Panama City Beach, Tropical Winds in Daytona Beach and The Nautical in Lake Havasu. Most of the others say 21, and some say 25.'),
  ('Can you drink on the beach during spring break?', 'Not in Panama City Beach in March, and not in Miami Beach at any time. Gulf Shores banned it from March 1 to April 28 in 2026, and Fort Lauderdale only allowed it from approved hotels. In Port Aransas it stops at 6 p.m. Each city can change its dates, so check before you go.'),
  ('Is a solo spring break sad?', 'Only if you copy a group trip without the group. Choose something you’d want to do anyway, where other people come alone too.')],
 ('Same week off, same idea. Find out who else is going.', 'Find spring break company')),
]
