"""Where divers on their own can join in. Each operator's own page (or its own Meetup page), January 1, 2027. Closed or paused: Etobicoke Underwater Club, Hart House Underwater Club (Toronto)."""
C, B, R = 'club', 'boat', 'trip'
D = [
    (C, 'Abyss Dive Club', 'https://www.abyss.com.au/sydney-diving-faq-s', 'Sydney', 'A$99 a year', 'Come alone on guided dates. They can build you a buddy team'),
    (C, 'Bay Area Underwater Explorers', 'https://www.baue.org/join', 'Northern California', '$75 a year', 'A buddy list, for divers with GUE training and their own gear'),
    (C, 'Big Apple Divers', 'https://www.meetup.com/seagypsies/', 'New York', '$25 a year', 'Meet at the monthly meeting. Only paid members can join the dives'),
    (C, 'BSAC clubs', 'https://www.bsac.com/already-a-diver/', 'All over the UK', 'From £74 a year', 'They take PADI and SSI divers. Most clubs add a fee of their own'),
    (C, 'Chicago Scuba Meetup', 'https://www.meetup.com/chicago-scuba-meetup/', 'Chicago', 'Free meetings', 'They run trips too, and match roommates, first come, first served'),
    (C, 'Marker Buoy Dive Club', 'https://www.markerbuoydiveclub.org/about/', 'Seattle', 'Ask', 'New divers welcome, and they say they’ll find you a buddy'),
    (C, 'New England Aquarium Dive Club', 'https://www.neaq.org/the-new-england-aquarium-dive-club/', 'Boston', '$15 a year', 'On top of being an Aquarium member. A dive every month'),
    (C, 'Power Scuba', 'https://www.meetup.com/scuba-diving-san-diego/', 'San Diego and Los Angeles', 'Free', 'Made for people who need a buddy. All levels'),
    (C, 'St George Scuba Club', 'https://www.stgeorgescubaclub.org.au/membership-account-2/membership-levels/', 'Sydney', 'A$40 a year', 'You dive with someone experienced'),
    (C, 'Underwater Sports Bellevue', 'https://www.meetup.com/bellevue-underwater-sports-dive-club/', 'Seattle area', 'Pay by the dive', 'Some dives will pair you. Others say bring a buddy, so read each one'),
    (C, 'UNSW Underwater Club', 'https://www.revolutionise.com.au/underwaterclub/faq', 'Sydney', 'A$40 for half a year', 'A university club anyone can join. Bring a dive computer'),
    (C, 'Victorian Sub-Aqua Group', 'https://www.revolutionise.com.au/vsag/about', 'Melbourne', 'A$100 a year', 'The dive captain matches you to members’ boats'),
    (B, 'Aggressor', 'https://www.aggressor.com/pages/payment-policy', 'Worldwide', 'From $2,699 a week', 'A roommate of the same gender. Your own room is 65% more'),
    (B, 'Blackbeard’s', 'https://allstarliveaboards.com/blackbeards-bahamas-diving-trip-info/', 'Bahamas', '$1,480 for 6 nights, with fees', 'Bunks for everyone, and new divers welcome. Basic, with shared bathrooms'),
    (B, 'Emperor Divers', 'https://www.emperordivers.com/faq-egypt/', 'Egypt, Maldives, Indonesia', 'Changes by trip', 'They give you a buddy. They want 24 hours between your last dive and your flight'),
    (B, 'Explorer Ventures', 'https://www.explorerventures.com/single-dive-travelers/', 'Caribbean, Galápagos, Red Sea', 'From $3,195 a week', 'Say you’ll share and you pay nothing extra, even if nobody turns up to share with'),
    (B, 'Master Liveaboards', 'https://masterliveaboards.com/faq/', 'Worldwide', 'Changes by trip', 'You may share. Your own cabin is 80% more. Some trips need 50 dives or more'),
    (B, 'Pro Dive Cairns', 'https://prodivecairns.com/3dayouterreef', 'Great Barrier Reef', 'A$1,195 for 2 nights', 'The crew help you find a buddy, and you share with the same sex. Most dives have no guide'),
    (B, 'Spirit of Freedom', 'https://www.spiritoffreedom.com.au/faqs/', 'Great Barrier Reef', 'From A$2,500 for 3 nights', 'You can book one bed. You may share with any gender, and buddies dive without a guide'),
    (R, 'Captain Don’s Habitat', 'https://www.habitatbonaire.com/singler-diver', 'Bonaire', 'From $1,202 a week', 'Single diver weeks: your own room, 12 boat dives. February 20 to March 6, May 8 to 22, August 14 to 28. Taxes and fees extra'),
    (R, 'CoCo View', 'https://www.cocoviewresort.com/rates/', 'Roatán, Honduras', 'From $1,664 a week, plus tax', 'Having your own sea view room is $350 more. Ask about the treehouse rooms'),
    (R, 'REEF survey trips', 'https://www.reef.org/reef-field-survey-trips-policies', 'Caribbean and beyond', 'From $1,456, plus $350', 'You count fish. They look for a roommate, but you pay the single price if there isn’t one'),
    (R, 'SingleDivers.com', 'https://www.singledivers.com/home/trips/faq', 'Trips from the US', 'Free to join', 'They match your buddy and roommate. Sign up 30 days ahead and it’s a roommate or no extra charge'),
    (R, 'Scuba Travel', 'https://www.scubatravel.com/faq.html', 'Sold in the UK', 'From £1,495', 'Share on most boats and there’s no extra. Resorts usually charge one'),
    (R, 'Wakatobi', 'https://www.wakatobi.com/faq/', 'Indonesia', 'Ask', 'Share with someone of the same gender, or pay a bit more for your own room'),
]
COUNT = len(D)
TABLE = f'''<h2>{COUNT} places a diver can turn up alone</h2>
<p>The question to ask any of them is the same: will you find me a buddy, and what if nobody shares my room? Here’s what each one says.</p>
''' + '''<form class="tool" id="divebox" aria-label="Places to dive on your own"><label for="divekind">What are you after?</label><select id="divekind"><option value="">Show them all</option><option value="club">A club near home</option><option value="boat">A week or a few nights on a dive boat</option><option value="trip">A resort or a group trip</option></select><p id="divesaid" role="status" style="margin:12px 0 0"></p></form>
<table id="divet"><thead><tr><th scope="col">Who</th><th scope="col">Price</th><th scope="col">If you come alone</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-k="{k}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{w}</span></th><td>{p}</td><td>{t}.</td></tr>' for k, n, u, w, p, t in D) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),R=[...document.querySelectorAll('#divet tbody tr')];
const show=()=>{const k=$('divekind').value;let n=0;R.forEach(r=>{r.hidden=!!k&&r.dataset.k!==k;n+=!r.hidden});$('divesaid').textContent=n+' to choose from.'};
$('divebox').oninput=show;$('divebox').onsubmit=e=>e.preventDefault();show();
}
</script>
<p>From their own pages on January 1, 2027. Trip prices are usually for two sharing. We don’t run any of these and we haven’t dived with them, so ask about safety the way you would with any operator. In Toronto, the Etobicoke club has closed and the Hart House one is on a break.</p>
'''
