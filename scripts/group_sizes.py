"""How many people count as a group? Read on each company's own pages, January 1, 2027.
Left out because their pages wouldn't open: Hyatt, Choice, Trenitalia, Generator, the Alhambra."""
import json

# kind, name, page, fewest, most (0: no limit), what you get, unit
T, F, S, D, R = 'Trains and buses', 'Flights', 'Places to stay', 'Days out', 'Rules to know'
ROWS = [
    (T, 'Amtrak Share Fares', 'https://www.amtrak.com/sharefares', 3, 8, '15% off for three people, 25% for four, up to 60% for eight. Not on every route', ''),
    (T, 'GroupSave, Great Britain', 'https://www.nationalrail.co.uk/tickets-railcards-and-offers/ticket-types/promotions/group-save/', 3, 9, 'A third off off-peak tickets, with some train companies', ''),
    (T, 'Italo Friends, Italy', 'https://www.italotreno.com/en/train-offers/italo-friends', 3, 5, 'Up to 60% off. Book at least 11 days ahead', ''),
    (T, 'Deutsche Bahn, Germany', 'https://int.bahn.de/en/offers/saver-fare-flexible-fare/group-saver-fare', 6, 0, 'From €9.99 each with a seat, while they last', ''),
    (T, 'Greyhound', 'https://www.greyhound.com/travel-info/group-bookings', 5, 0, 'A phone line that books you together. It doesn’t promise a discount', ''),
    (T, 'Eurostar', 'https://www.eurostar.com/us-en/travel-info/travel-planning/group-travel', 10, 0, 'Up to 10% off', ''),
    (T, 'SNCF, France', 'https://www.sncf-voyageurs.com/fr/voyagez-avec-nous/preparez-votre-voyage/voyagez-en-groupe/10-a-90-personnes/', 10, 90, 'Up to 10% off for adults, 30% for ages 12 to 27', ''),
    (T, 'VIA Rail, Canada', 'https://www.viarail.ca/en/offers/groups', 10, 0, 'Maybe a discount in Economy. Ask at least 10 days ahead', ''),
    (F, 'Alaska', 'https://www.alaskaair.com/content/group-travel/groups-travel-overview', 10, 0, 'A lower fare, no deposit, and free name changes', ''),
    (F, 'Southwest', 'https://www.southwest.com/corporate-travel/meetings-and-groups/', 10, 0, 'Says group fares are discounted. Free name changes', ''),
    (F, 'American', 'https://www.aa.com/web/i18n/customer-service/programs-products/group-meeting-travel.html', 10, 0, 'Group price, and one free name change each', ''),
    (F, 'Delta', 'https://www.delta.com/us/en/special-circumstances/group-travel', 10, 0, 'One contract. Drop below ten and you lose the deposit', ''),
    (F, 'United', 'https://www.united.com/en/us/book-flight/united-reservations/', 10, 0, 'Ask for a quote online', ''),
    (F, 'JetBlue', 'https://www.jetblue.com/help/group-bookings', 10, 0, 'Holds seats for $50 each, or $150 to Europe. <strong>No discount</strong>', ''),
    (F, 'Frontier', 'https://www.flyfrontier.com/groups/', 10, 0, 'Everyone pays the same. <strong>It can cost more</strong> than booking normally', ''),
    (F, 'Air Canada', 'https://www.aircanada.com/us/en/aco/home/book/travels/group-bookings.html', 10, 0, 'A group fare, seats and a checked bag each', ''),
    (F, 'WestJet', 'https://www.westjet.com/en-us/flights/groups', 10, 0, 'A group fare, a checked bag each, and free name changes', ''),
    (F, 'easyJet', 'https://www.easyjet.com/en/help/booking-and-check-in/group-bookings', 10, 99, 'Holds seats without names. <strong>No discount</strong>', ''),
    (F, 'Lufthansa', 'https://www.lufthansa.com/us/en/group-travel', 10, 0, 'An offer with no obligation. Ask at least 28 days ahead', ''),
    (F, 'Qantas', 'https://www.qantas.com/en-au/book/flights/group-travel', 10, 0, 'Special group fares', ''),
    (F, 'Ryanair', 'https://help.ryanair.com/hc/en-gb/articles/12891969112465-Group-Booking-Terms-and-Conditions', 15, 0, 'A quote, held for five days. You pay it all when you book', ''),
    (S, 'a&amp;o hostels', 'https://www.aohostels.com/en/groups/', 10, 0, '10% off with breakfast, and every 21st person free', ''),
    (S, 'HI USA hostels', 'https://www.hiusa.org/group-travel/group-faqs', 10, 0, 'A dorm to yourselves. Fewer than ten? You can still ask', ''),
    (S, 'YHA England &amp; Wales', 'https://www.yha.org.uk/group-bookings', 16, 0, 'Beds held for three weeks. Any size can rent a whole hostel', ''),
    (S, 'Marriott', 'https://www.marriott.com/meeting-event-hotels/group-booking/accommodations.mi', 10, 0, 'Reserve 10 to 25 rooms online', 'rooms'),
    (S, 'Wyndham', 'https://www.wyndhamhotels.com/meetings/conferences', 10, 0, 'Reserve 10 to 25 rooms online', 'rooms'),
    (D, 'Broadway shows', 'https://www.telecharge.com/Help?SiteInfoType=HelpFAQ', 10, 0, 'Group rates. Some shows want up to 20 people', ''),
    (D, 'Cedar Point', 'https://www.sixflags.com/cedarpoint/groups/tickets', 15, 99, 'From $45 each, with one free for every 15', ''),
    (R, 'The Louvre', 'https://www.louvre.fr/en/visit/faq/groups', 7, 20, 'Seven or more must book as a group, or you may be turned away', ''),
    (R, 'Grand Canyon camping', 'https://www.nps.gov/grca/planyourvisit/backcountry-permit.htm', 7, 11, 'Counts as a large group, and there are fewer permits for those', ''),
    (R, 'Yosemite trails', 'https://www.nps.gov/yose/planyourvisit/backpackinggroups.htm', 8, 0, 'Counts as a large group. 35 at most on a day hike, 15 overnight, 8 off the trail', ''),
]
KINDS = [T, F, S, D, R]


def need(lo, hi, unit):
    return (f'{lo} to {hi}' if hi else f'{lo} or more') + (' ' + unit if unit else '')


TABLE = '''<form class="tool" id="sizes" aria-label="What your group size gets you">
 <label for="heads">How many of you are there?</label><input id="heads" type="number" min="1" max="99" inputmode="numeric" value="6">
 <p id="sizesaid" role="status" style="margin:12px 0 0"></p>
</form>
<table id="sizet"><thead><tr><th scope="col">Company</th><th scope="col">What you get</th></tr></thead>''' + ''.join(
    f'<tbody data-k="{k}"><tr><th colspan="2" scope="colgroup" style="padding-top:22px;font-size:18px">{k}</th></tr>' + ''.join(
        f'<tr data-a="{lo}" data-z="{hi or 999}" data-u="{unit}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{need(lo, hi, unit)}</span></th><td>{what}</td></tr>' for kk, n, u, lo, hi, what, unit in ROWS if kk == k) + '</tbody>' for k in KINDS) + '''</table>
<p><button type="button" class="btn" id="sizeall">Show every company</button></p>
<script>
{
const $=i=>document.getElementById(i),B=[...document.querySelectorAll('#sizet tbody')];let all=false;
const show=()=>{const n=Math.floor(+$('heads').value)||0;let c=0;
 B.forEach(b=>{let k=0;[...b.rows].slice(1).forEach(r=>{const a=+r.dataset.a,ok=!r.dataset.u&&n>=a&&n<=+r.dataset.z;r.hidden=!all&&!ok;k+=!r.hidden;if(ok&&b.dataset.k!=='Rules to know')c++});b.hidden=!k});
 $('sizet').tHead.hidden=B.every(b=>b.hidden);$('sizeall').textContent=all?'Show only what fits us':'Show every company';
 $('sizesaid').textContent=n<1?'Put in a number.':n<3?'No group deals on our list start below three people. Book the normal way.':c+' on our list '+(c===1?'takes':'take')+' a group of '+n+'.'+(n<10?' Most airlines and hotels start at ten, so book those the normal way.':' Compare each with the normal price before you say yes.')};
$('sizes').oninput=()=>{all=false;show()};$('sizes').onsubmit=e=>e.preventDefault();$('sizeall').onclick=()=>{all=!all;show()};show();
}
</script>
<p>Hotels count rooms, not people. We read these on the companies’ own sites on January 1, 2027. Rules change, so open the link before you plan around one.</p>'''
