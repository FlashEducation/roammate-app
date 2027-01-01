"""What one, two or four people each pay, in six countries. Providers' own pages, January 1, 2027. 'each' splits a whole price; otherwise the three prices are given."""
def n(x):
    return f'{x:,.0f}' if x >= 100 or x == int(x) else f'{x + .0001:.2f}' if x < 20 else f'{x:,.0f}'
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
}
def table(slug):
    sign, money, line, rows = SHARES[slug]
    return f'''<h2 id="share">What two or four of you save</h2>
<p>{line}</p>
<table><thead><tr><th scope="col">In {money}</th><th scope="col">Alone</th><th scope="col">Two, each</th><th scope="col">Four, each</th></tr></thead><tbody>''' + ''.join(
        f'<tr><th scope="row"><a href="{u}" rel="noopener">{a}</a><br><span style="font-weight:400">{b}</span></th>' + ''.join(f'<td>{sign}{n(x)}</td>' for x in p) + '</tr>' for a, b, u, p in rows) + '''</tbody></table>
<p>From each company’s own page on January 1, 2027. These are real examples, not the cheapest in the country, and busy weeks cost more.</p>
'''
