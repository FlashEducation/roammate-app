"""What one, two or four people each pay, in eleven places. Providers' own pages, January 1, 2027. 'each' splits a whole price; otherwise the three prices are given."""
def n(x):
    x += .0001 if x != int(x) else 0
    return f'{x:.2f}' if x < 20 and x != int(x) else f'{x:,.0f}'
def each(x, four=None):
    return (x, x / 2, (four or x) / 4)
def same(x):
    return (x, x, x)
SHARES = {
    'costa-rica': ('$', 'US dollars', 'With two of you, seats on a shared shuttle can still cost less than your own van. With four, the van wins.', [
        ('Private van', 'San José airport to La Fortuna', 'https://www.easyridecostarica.com/costa-rica-private-transfers/', each(229)),
        ('Seat on a shared shuttle', 'the same road, the same company', 'https://www.easyridecostarica.com/san-jose-airport-shuttle/', same(69)),
        ('Required car insurance', 'a day, on top of the rental price', 'https://vamosrentacar.com/car-rental-insurance-explained/', each(15.95)),
        ('Taxi and boat to Monteverde', 'from La Fortuna', 'https://www.desafiocostarica.com/service/share-shuttle-taxi-boat-taxi-from-la-fortuna-to-monteverde/', same(45)),
        ('Manuel Antonio park', 'entry', 'https://www.sinac.go.cr/ES/ac/ACOPAC/pnma/Paginas/default.aspx', same(18.08))]),
    'morocco': ('€', 'euros', 'One friend takes €355 off a private desert trip. A seat in a shared minibus is still far cheaper.', [
        ('Private desert trip', 'three days, Marrakech to Merzouga', 'https://www.marrakech-desert-trips.com/tours/marrakech-desert-tours-3-days/', (790, 435, 325)),
        ('Shared desert minibus', 'the same company and number of days', 'https://www.marrakech-desert-trips.com/tours/group-3-days-desert-tour-from-marrakech/', same(95)),
        ('Riad room', 'a night in Marrakech, from', 'https://www.riad-vendome-marrakech.com/en/faq-marrakech-stay.php', (70, 40, 40)),
        ('Airport car', 'to your riad in Marrakech', 'https://wheretogomorocco.com/tour/marrakech-airport-transfer/', each(19, 32))]),
    'bali': ('', 'rupiah', 'Anything with a driver splits. Boats and the visitor levy don’t.', [
        ('Car and driver', 'about 10 hours, with fuel, from', 'https://www.taxiairportbali.com/', each(600000)),
        ('Airport to Ubud', 'private car, from', 'https://www.taxiairportbali.com/', each(400000)),
        ('Fast boat to Nusa Penida', 'from Sanur, one way', 'https://basebalitours.com/activities/nusa-penida-fast-boat/', same(200000)),
        ('Visitor levy', 'once', 'https://www.gov.uk/foreign-travel-advice/indonesia/entry-requirements', same(150000))]),
    'thailand': ('', 'baht', 'The boat is the big one. Four people pay about 3,900 baht less each than somebody on their own.', [
        ('Your own longtail boat', 'four islands from Krabi, with tax', 'https://www.barracudastourkrabi.com/en/private-tour', each(5243)),
        ('Park fee on that trip', 'cash, on the day', 'https://www.barracudastourkrabi.com/en/private-tour', same(200)),
        ('Official airport limousine', 'Bangkok Suvarnabhumi, from', 'https://suvarnabhumi.airportthai.co.th/service/airport-guide/detail/Transportation_BKK', each(550, 850)),
        ('Full-day cooking class', 'Chiang Mai', 'https://thaifarmcooking.com/full-day-cooking-class/', same(1500))]),
    'vietnam': ('$', 'US dollars', 'Cabins are where one person pays most. An easy rider costs the same however many you are, because you each have your own.', [
        ('Night on a Ha Long boat', 'their 2026 price, with your own cabin', 'https://cozybaycruise.com/compare-halong-bay-cruises/', (199, 139, 139)),
        ('Whole sleeper cabin', 'night train, Hanoi to Hue, before tax', 'https://violettrain.vn/en', each(343)),
        ('Ha Giang by jeep', 'three days', 'https://hagiangepictour.com/tour/3-days-epic-ha-giang-jeep-tour/', (495, 345, 297)),
        ('Ha Giang with an easy rider', 'three days', 'https://hagiangepictour.com/tour/ha-giang-loop-motorbike-tour-3-day/', same(250))]),
    'iceland': ('', 'Icelandic krona', 'The car, the fuel and the van split. Glacier guides and buses don’t.', [
        ('Small campervan', 'a day, from. Four people need the bigger one', 'https://www.campervaniceland.com/campers', each(6520, 19690)),
        ('Road tax', 'the whole ring road, 1,320 km', 'https://island.is/en/kilometer-fee', each(10626)),
        ('Airport taxi', 'Keflavík to Reykjavík, at least', 'https://www.icelandia.com/flybus', each(20000))]),
    'japan': ('', 'yen', 'Trains and tickets cost the same for everyone. Cars split, which matters most away from the bullet train.', [
        ('Small rental car', '24 hours, outside Tokyo, with tax, before fuel and tolls', 'https://rent.toyota.co.jp/eng/pricelist_minicompact.aspx', each(10340)),
        ('Private airport car', 'Kansai to Kyoto. A bigger one for four', 'https://mktaxi-japan.com/kyoto/airport-transfer/', each(51800, 53900)),
        ('Bullet train seat', 'Tokyo to Kyoto, one way', 'https://smart-ex.jp/en/product/plan/service/pdf/service_fares_reserved.pdf', same(13970)),
        ('Yokohama flower expo', 'adult day ticket', 'https://expo2027yokohama.or.jp/en/tickets-index/', same(5500))]),
    'greece': ('€', 'euros', 'A little boat you can drive yourselves is the day to share. Four people pay about €63 each, not €250.', [
        ('Boat you drive, no license', 'Antiparos, a full day in May, before fuel', 'https://apolloboats.travelotopos.com/s/1?cids=1', each(250)),
        ('Small rental car', 'a day on Naxos, from. August costs more', 'https://www.naxosrentacar.com/', each(42)),
        ('Metro from Athens airport', 'one way', 'https://www.thisisathens.org/getting-around/public-transportation-metro-bus-tram', same(9)),
        ('National museum, Athens', 'archaeology, one ticket', 'https://archaeologicalmuseums.culture.gov.gr/en/museum/5df34af3deca5e2d79e8c150/national-archaeological-museum', same(20))]),
    'portugal': ('€', 'euros', 'Your own boat is lovely, and even four of you will pay more than for seats on a shared one.', [
        ('Tuk-tuk in Lisbon', '90 minutes, just your group, from', 'https://www.ecotuktours.com/en/tuk-tuk-tours/old-town-lisbon', each(88)),
        ('Your own Benagil boat', 'one hour, up to ten people. Changes with the season', 'https://tarugabenagiltours.pt/', each(380)),
        ('Seat on a shared Benagil boat', 'one hour, the same company, from', 'https://tarugabenagiltours.pt/', same(35)),
        ('Train, Lisbon to Faro', 'second class', 'https://www.cp.pt/info/documents/d/cp/precos-intercidades-lisboa-faro-2', same(25.20)),
        ('Pena Palace', 'adult, Essential Visit', 'https://www.parquesdesintra.pt/en/parks-monuments/park-and-national-palace-of-pena/', same(20))]),
    'new-zealand': ('$', 'NZ dollars', 'Share the van. Boats, cruises and hut beds are priced by the person.', [
        ('Campervan for four', 'a day from November to February, before insurance, from', 'https://www.jucy.com/nz/en/tips-tricks-and-road-trips/how-much-does-it-cost-to-hire-a-campervan-in-new-zealand-2026-guide', each(275)),
        ('The same van in May or June', 'a day, from', 'https://www.jucy.com/nz/en/tips-tricks-and-road-trips/how-much-does-it-cost-to-hire-a-campervan-in-new-zealand-2026-guide', each(75)),
        ('Milford Sound cruise', 'from', 'https://www.realnz.com/en/experiences/day-cruises/milford-sound-signature-cruise/', same(199)),
        ('Abel Tasman water taxi', 'one way, from', 'https://aquataxi.co.nz/trips/water-taxi/', same(63)),
        ('Milford Track hut', 'a night, visitors from abroad', 'https://www.doc.govt.nz/parks-and-recreation/places-to-go/fiordland/places/fiordland-national-park/things-to-do/tracks/milford-track/', same(152))]),
    'europe': ('€', 'euros', 'Taxis with a fixed fare are an easy win. On a night train, your own compartment only pays off with four of you.', [
        ('Taxi from Paris CDG', 'to the Right Bank, fixed fare', 'https://entreprendre.service-public.gouv.fr/actualites/A15396?lang=fr', each(56)),
        ('Taxi from Rome Fiumicino', 'to the center, fixed fare', 'https://www.comune.roma.it/web-resources/cms/documents/TariffarioTaxi_giugno2026.pdf', each(55)),
        ('Your own night train compartment', 'European Sleeper, five beds, from', 'https://www.europeansleeper.eu/interrail', each(270)),
        ('One bed on that train', 'sharing with strangers, from', 'https://www.europeansleeper.eu/interrail', same(80)),
        ('Youth hostel in Leipzig', 'a night with breakfast, over 26, two nights or more', 'https://www.jugendherberge.de/upload/preise/66/517/1/Preisliste%20Leipzig%20de%20eng%202027%20WEB.pdf', (57, 52, 47))]),
}
def table(slug):
    sign, money, line, rows = SHARES[slug]
    return f'''<h2 id="share">What two or four of you save</h2>
<p>{line}</p>
<table><thead><tr><th scope="col">In {money}</th><th scope="col">Alone</th><th scope="col">Two, each</th><th scope="col">Four, each</th></tr></thead><tbody>''' + ''.join(
        f'<tr><th scope="row"><a href="{u}" rel="noopener">{a}</a><br><span style="font-weight:400">{b}</span></th>' + ''.join(f'<td>{sign}{n(x)}</td>' for x in p) + '</tr>' for a, b, u, p in rows) + '''</tbody></table>
<p>From each company’s own page on January 1, 2027. These are real examples, not the cheapest in the country, and busy weeks cost more.</p>
'''

# One thing worth sharing in each place, for the main guide. The prices come from the lists above, so there is one place to change them.
PICKS = [('bali', 'Bali', 'Car and driver', 'a car and driver for about 10 hours'), ('costa-rica', 'Costa Rica', 'Private van', 'a private van from San José airport to La Fortuna'),
    ('europe', 'Europe', 'Taxi from Paris CDG', 'a taxi from Paris CDG to the Right Bank'), ('greece', 'Greece', 'Boat you drive, no license', 'a little boat you drive yourselves for a day'),
    ('iceland', 'Iceland', 'Small campervan', 'a small campervan for a day'), ('japan', 'Japan', 'Small rental car', 'a small rental car for a day, outside Tokyo'),
    ('morocco', 'Morocco', 'Private desert trip', 'a private three-day desert trip from Marrakech'), ('new-zealand', 'New Zealand', 'Campervan for four', 'a campervan for a day, November to February'),
    ('portugal', 'Portugal', 'Tuk-tuk in Lisbon', 'a 90-minute tuk-tuk tour of Lisbon'), ('thailand', 'Thailand', 'Your own longtail boat', 'your own longtail boat around four islands'),
    ('vietnam', 'Vietnam', 'Whole sleeper cabin', 'a whole night-train cabin, Hanoi to Hue')]
assert {x[0] for x in PICKS} == set(SHARES), 'every place needs its pick'
def saved():
    rows = ''
    for slug, place, label, words in PICKS:
        sign, money, _, lines = SHARES[slug]
        alone, two, _ = next(x[3] for x in lines if x[0] == label)
        unit = f' {money}' if not sign else ''
        cost = lambda x: f'NZ{sign}{n(x)}' if slug == 'new-zealand' else f'{sign}{n(x)}{unit.replace(" Icelandic", "")}'
        rows += f'<tr><th scope="row"><a href="../travel-buddy-for-{slug}/">{place}</a><br><span style="font-weight:400">{words}</span></th><td>{cost(alone)}</td><td>{cost(two)}</td></tr>'
    return f'''<h2 id="saved">What a travel buddy saves you</h2>
<p>Seats and tickets cost the same however many you are. Cars, boats and cabins don’t. Here’s one thing worth sharing in each of {len(PICKS)} places. Each guide has more prices, what to agree on first and when to go.</p>
<table><thead><tr><th scope="col">Where, and what to share</th><th scope="col">Alone</th><th scope="col">Two, each</th></tr></thead><tbody>{rows}</tbody></table>
<p>Real examples from companies’ own pages on January 1, 2027, linked in each guide. Many are “from” prices, fuel and insurance can be extra, and busy weeks cost more.</p>
'''
