"""How old you have to be to check in, in spring break towns. Each hotel's own page, January 1, 2027. Left out: the big chains, because their pages wouldn't open for us."""
H = [
    # town, hotel, age, page, good to know
    ('Panama City Beach', 'The Reef', 18, 'https://seahavenbeach.com/panama-city/hotels/the-reef/', 'In March, everyone under 25 pays a refundable $50'),
    ('Panama City Beach', 'Boardwalk Beach Hotel', 18, 'https://boardwalkbeachhotel.com/policies/', ''),
    ('Panama City Beach', 'Beachside Resort', 21, 'https://beachsideresortpanamacitybeach.com/faqs/', 'Their rule is about who books'),
    ('Daytona Beach', 'Tropical Winds', 18, 'https://www.tropicalwindshotel.com/hotel-policy/', '$200 in cash from under 23s in March. Everyone in the room shows ID'),
    ('Daytona Beach', 'Hard Rock Hotel', 21, 'https://www.hardrock.com/daytona-beach/hotel-policies', ''),
    ('Fort Lauderdale', 'Pelican Grand', 21, 'https://www.pelicanbeach.com/faq/', ''),
    ('Destin', 'Hilton Sandestin', 25, 'https://www.hiltonsandestinbeach.com/destin-resort-policies', ''),
    ('St. Pete Beach', 'The Beachcomber', 21, 'https://www.beachcomberflorida.com/faqs/', ''),
    ('St. Pete Beach', 'Plaza Beach Resorts', 25, 'https://www.plazabeachresorts.com/hotel-customer-policies', ''),
    ('Key West', 'Southernmost Beach Resort', 21, 'https://www.southernmostbeachresort.com/hotel-policy', '25 for the La Mer and Dewey houses'),
    ('Key West', 'Margaritaville Beach House', 21, 'https://www.margaritavilleresorts.com/margaritaville-beach-house-key-west/resort-policies', ''),
    ('Gulf Shores and Orange Beach', 'The Lodge at Gulf State Park', 25, 'https://lodgeatgulfstatepark.com/faq/', ''),
    ('Gulf Shores and Orange Beach', 'Brett/Robinson condos', 25, 'https://www.brett-robinson.com/terms-and-conditions/', 'Younger if you’re married. Wristbands in some buildings'),
    ('Myrtle Beach', 'The Breakers', 21, 'https://www.breakers.com/policies', 'Everyone, unless a parent comes too. $100 deposit'),
    ('Myrtle Beach', 'Ocean Reef', 21, 'https://www.oceanreefmyrtlebeach.com/policies/', 'Everyone, unless a parent comes too. $100 deposit'),
    ('Myrtle Beach', 'Coral Beach', 21, 'https://www.coralbeachmyrtlebeachresort.com/frequently-asked-questions/', ''),
    ('Myrtle Beach', 'hotel BLUE', 21, 'https://www.hotelbluemb.com/info/', '$250 held on your card'),
    ('Myrtle Beach', 'The Caravelle', 21, 'https://www.thecaravelle.com/info/', '25 in two of its towers'),
    ('Myrtle Beach', 'Sea Watch', 25, 'https://www.vacationmyrtlebeach.com/resort/sea-watch-resort/', '$250 held on your card'),
    ('Lake Havasu', 'The Nautical', 18, 'https://nauticalbeachfrontresort.com/hotel-policies/', ''),
    ('Las Vegas', 'The STRAT', 21, 'https://thestrat.com/rooms/terms-conditions', ''),
    ('Las Vegas', 'Virgin Hotels', 21, 'https://virginhotelslv.com/faqs/', ''),
    ('South Padre Island', 'Margaritaville Beach Resort', 21, 'https://www.margaritavilleresorts.com/margaritaville-beach-resort-south-padre-island/faq', ''),
    ('Port Aransas', 'Sand Castle Condos, studios', 25, 'https://www.sandcastlecondos.com/vacation-rentals/port-aransas-condo-rentals/studio-vacation-rentals-in-port-aransas/', '25 over spring break, 21 the rest of the year. It’s the person booking'),
    ('Port Aransas', 'Sandpiper', 25, 'https://www.sandpiperportaransas.com/about-sandpiper/rental-policies/', ''),
    ('Port Aransas', 'La Mirage', 25, 'https://lamirage-portaransas.com/terms-and-conditions/', 'Everyone, unless a parent comes too'),
    ('Clearwater Beach', 'Sandpearl Resort', 21, 'https://www.opalcollection.com/sandpearl/policies-guidelines/', ''),
    ('Clearwater Beach', 'Opal Sol', 21, 'https://www.opalcollection.com/opal-sol/policies-guidelines/', ''),
    ('Fort Myers Beach', 'Margaritaville Beach Resort', 21, 'https://www.margaritavilleresorts.com/margaritaville-beach-resort-fort-myers-beach/faq', 'Wristbands, two to six for each room'),
    ('Cocoa Beach', 'Westgate Cocoa Beach Resort', 21, 'https://www.westgateresorts.com/hotels/florida/cocoa-beach/westgate-cocoa-beach-resort/existing-reservations-faq', 'Deposit of $50 on a card or $200 in cash'),
    ('Virginia Beach', 'Coastal Hotel &amp; Suites', 21, 'https://www.coastalhotelvb.com/policies', ''),
    ('Cancún', 'Sunscape Cancún', 18, 'https://www.resortsbyhyatt.com/sunscape/sunscape-cancun/frequently-asked-questions', ''),
    ('Cancún', 'Riu Cancún, Riu Caribe and Riu Latino', 21, 'https://www.riu.com/dam/pdf/RIU-Student-Group---Spring-Breaker-Policy-2027-UPD-Aug.pdf', 'For spring break groups, who have to ask first. See the rules below'),
    ('Cancún', 'Krystal Cancún', 18, 'https://en.krystal-cancun.com/faq/', '18 to check in on your own'),
    ('Cabo San Lucas', 'Casa Dorada', 18, 'https://www.casadorada.com/spring-break-policies.html', 'It has its own spring break rules. A card is held at check-in'),
    ('Cabo San Lucas', 'Solmar hotels', 21, 'https://www.solmar.com/en/faq/', 'Or share with someone over 21'),
    ('Bahamas', 'Atlantis', 18, 'https://www.atlantisbahamas.com/terms', 'At The Coral, Royal, Cove and Reef. Harborside is 21'),
    ('Bahamas', 'Baha Mar', 18, 'https://bahamar.com/faq/', '18 to book'),
    ('Bahamas', 'Warwick Paradise Island', 21, 'https://www.warwickhotels.com/warwick-paradise-island-bahamas/resort-policy', 'For everyone staying, February 15 to April 15'),
    ('Bahamas', 'Breezes', 25, 'https://breezes.com/terms', '25 from March to July, 21 the rest of the year. Groups can ask'),
]
COUNT = len(H)
TABLE = f'''<h2 id="checkin">Spring break hotels: can you check in at 18?</h2>
<p>At some, yes. Of the {COUNT} beach and party-town hotels we looked at, {sum(h[2] == 18 for h in H)} take you at 18, {sum(h[2] == 21 for h in H)} want someone who’s 21, and {sum(h[2] == 25 for h in H)} say 25. Find out before you pay. The desk won’t care how far you drove.</p>
''' + '''<form class="tool" id="agebox" aria-label="Hotels by check-in age"><label for="myage">How old is your oldest friend?</label><select id="myage"><option value="99">Show them all</option><option value="18">18 to 20</option><option value="21">21 to 24</option></select><p id="agesaid" role="status" style="margin:12px 0 0"></p></form>
<table id="aget"><thead><tr><th scope="col">Hotel</th><th scope="col">Age</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-a="{a}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{t}</span></th><td>{a}</td><td>{g + "." if g else ""}</td></tr>' for t, n, a, u, g in H) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),R=[...document.querySelectorAll('#aget tbody tr')];
const show=()=>{const a=+$('myage').value;let n=0;R.forEach(r=>{r.hidden=+r.dataset.a>a;n+=!r.hidden});$('agesaid').textContent=a===99?'':n+' of these would take you. Call to check, because March can have its own rules.'};
$('agebox').oninput=show;$('agebox').onsubmit=e=>e.preventDefault();show();
}
</script>
<p>Read on each hotel’s own site on January 1, 2027. The big chains set the age hotel by hotel, so look for “minimum age to check in” on that hotel’s page, or call.</p>
<p>Booking an Airbnb instead? In the US, <a href="https://www.airbnb.com/help/article/3930" rel="noopener">a host can set a minimum age of up to 25</a>. It only counts for the person who books, and they have to tell you before you do.</p>
<h3>Resorts abroad with rules for students</h3>
<p>Being old enough to check in isn’t always enough. Some all-inclusive resorts have a separate policy for students, and the booking site may not mention it.</p>
<ul>
<li><strong>RIU:</strong> its <a href="https://www.riu.com/dam/pdf/RIU-Student-Group---Spring-Breaker-Policy-2027-UPD-Aug.pdf" rel="noopener">2027 policy</a> takes student and spring break groups at five hotels only: Riu Cancún, Riu Caribe, Riu Latino, Riu Santa Fé and Riu República. You have to be 21, and the hotel has to agree first. At its other hotels, it says it will turn away anyone of high school or college age who’s there for spring break, with no refund, even if they come alone.</li>
<li><strong>Hard Rock:</strong> students can book at any age, but <a href="https://hotel.hardrock.com/cancun/student-group-policy.aspx" rel="noopener">someone over 30 has to stay in each room</a>. That’s the rule in Cancún, <a href="https://hotel.hardrock.com/riviera-maya/student-group-policy.aspx" rel="noopener">Riviera Maya</a>, <a href="https://hotel.hardrock.com/vallarta/student-group-policy.aspx" rel="noopener">Vallarta</a>, <a href="https://hotel.hardrock.com/los-cabos/student-group-policy.aspx" rel="noopener">Los Cabos</a> and <a href="https://hotel.hardrock.com/punta-cana/student-group-policy.aspx" rel="noopener">Punta Cana</a>.</li>
<li><strong>AVA Resort Cancún:</strong> the <a href="https://www.avaresortcancun.com/student-policy.htm" rel="noopener">same over-30 rule</a> for student groups.</li>
</ul>
<p>Going somewhere else? Ask the resort for its student policy in writing before you pay.</p>
<h3>House rules by the beach</h3>
<ul><li><strong>Panama City Beach:</strong> <a href="https://www.visitpanamacitybeach.com/stay-pcb-current/knowbeforeyougo/" rel="noopener">no alcohol on the sand</a> at any hour in March. You have to be 21 to rent a vacation home.</li><li><strong>Gulf Shores, Alabama:</strong> <a href="https://www.gulfshoresal.gov/AgendaCenter/ViewFile/Item/13808?fileID=37603" rel="noopener">no alcohol on the beach during spring break</a>. In 2026 that meant March 1 to April 28. The 2027 dates weren’t out on January 1.</li><li><strong>Port Aransas, Texas:</strong> <a href="https://www.portaransas.org/blog/stories/post/top-10-faqs-of-port-aransas/" rel="noopener">no alcohol after 6 p.m.</a> during spring break, and never any glass.</li><li><strong>Daytona Beach:</strong> <a href="https://www.volusia.org/services/public-protection/beach-safety/beach-rules.stml" rel="noopener">no alcohol or glass</a> on the beach.</li><li><strong>Miami Beach:</strong> <a href="https://www.miamibeachfl.gov/miami-beach-invites-visitors-to-wake-up-to-a-new-march-2/" rel="noopener">no alcohol or smoking</a> on the beach, all year.</li><li><strong>Myrtle Beach:</strong> <a href="https://www.cityofmyrtlebeach.com/i_want_to/learn_about/beach_conditions.php" rel="noopener">no alcohol on the beach</a>.</li></ul>
<p>We couldn’t find any town’s special orders for spring break 2027 yet. Some come out in January or February, and they can add curfews and closures, so look again the week before you go.</p>
'''
