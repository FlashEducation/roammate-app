"""Travel discounts that start at an age. Each provider's own page, January 1, 2027. Left out because they wouldn't open or list nothing for seniors: Trenitalia, Prado, London's 60+ Oyster, United, American, IHG."""
T, C, P, M, H, K = 'Trains and coaches', 'City buses and subways', 'Parks', 'Museums and sights', 'Hotels and cruises', 'Skiing'
DEALS = [
    (T, 'Amtrak', 'https://www.amtrak.com/seniors-discount', 'US', 65, '10% off most fares', 'Not on sleeper rooms'),
    (T, 'CP', 'https://www.cp.pt/info/en/w/senior-half-price', 'Portugal', 65, 'Up to half price', 'Any nationality. Bring the real ID, not a copy'),
    (T, 'DB Senior Super Saver', 'https://int.bahn.de/en/offers/saver-fare-flexible-fare/super-saver-fare-senior', 'Germany', 65, 'From €15.99', 'Some routes. No refunds'),
    (T, 'Interrail', 'https://www.interrail.com/en-int/interrail-passes/deals/interrail-senior-discounts', '33 countries', 60, '10% off a pass', ''),
    (T, 'National Express Coachcard', 'https://faq.nationalexpress.com/s/article/What-special-offers-do-you-have-for-over-60s-1581438959661', 'UK', 60, 'A third off', '£30 a year. Visitors can buy it'),
    (T, 'ÖBB Vorteilscard', 'https://www.oebb.at/en/tickets-kundenkarten/kundenkarten/vorteilscard', 'Austria', 65, 'Half price', '€31.90 a year. Anyone can buy it'),
    (T, 'Renfe Tarjeta Dorada', 'https://www.renfe.com/es/en/travel/prepare-your-trip/descuentos/mayores-de-60', 'Spain', 60, '25% to 40% off', 'The card is €6, from a station'),
    (T, 'Senior Railcard', 'https://www.railcard.co.uk/senior-railcard/', 'Britain', 60, 'A third off', '£35 a year. Not at some busy times'),
    (T, 'SNCF Avantage Senior', 'https://www.sncf-voyageurs.com/en/travel-with-us/in-france/mainline-cards-and-fares/avantage-card/avantage-senior/', 'France', 60, '30% off', '€49 a year'),
    (C, 'Los Angeles', 'https://www.metro.net/fares/senior-discount/', 'US', 62, '75¢ or 35¢ a ride', 'Buy one-way from a machine, with proof of age'),
    (C, 'New York', 'https://www.mta.info/fares-tolls/subway-bus/reduced-fare', 'US', 65, '$1.50, half fare', 'Open to visitors, but you have to apply first'),
    (C, 'Portland', 'https://www.trimet.org/fares/honoredcitizen.htm', 'US', 65, '$1.40, or $2.80 a day', 'No need to apply. Carry ID'),
    (C, 'San Francisco', 'https://www.sfmta.com/fares/single-ride-discount', 'US', 65, '$1.50 or less', 'Open to visitors from other states since January 1, 2027. Carry ID'),
    (C, 'Toronto', 'https://www.ttc.ca/Fares-and-passes', 'Canada', 65, 'C$2.30', 'Pay cash or Presto. A bank card charges the full fare'),
    (C, 'Vancouver', 'https://www.translink.ca/transit-fares/pricing-and-fare-zones', 'Canada', 65, 'C$2.30 for one zone', 'Carry ID'),
    (P, 'California Golden Bear Pass', 'https://www.parks.ca.gov/?page_id=1049', 'US', 62, '$20 a year', 'Many state parks, outside the busy season. Covers your partner'),
    (P, 'New York state parks', 'https://parks.ny.gov/visit/passes/golden-park-program', 'US', 62, 'Free on weekdays', '<strong>New York residents only</strong>'),
    (P, 'Parks Canada, Banff', 'https://parks.canada.ca/pn-np/ab/banff/visit/tarifs-fees', 'Canada', 65, 'C$10.75 a day', 'Full price is C$12.25'),
    (P, 'US national parks', 'https://www.nps.gov/planyourvisit/passes.htm', 'US', 62, '$80 for life', 'Or $20 for a year. <strong>Citizens and permanent residents only</strong>'),
    (M, 'Edinburgh Castle', 'https://www.edinburghcastle.scot/plan-your-visit/tickets/', 'Scotland', 65, '£19', 'Full price is £23.50, online'),
    (M, 'Guggenheim', 'https://www.guggenheim.org/plan-your-visit', 'New York', 65, '$19', 'Full price is $30'),
    (M, 'MoMA', 'https://visit.moma.org/select', 'New York', 65, '$22', 'Full price is $30'),
    (M, 'Reina Sofía', 'https://www.museoreinasofia.es/en/visit/opening-times/discounts/', 'Madrid', 66, 'Free', 'For people over 65'),
    (M, 'Tower of London', 'https://www.hrp.org.uk/tower-of-london/visit/tickets-and-prices/', 'London', 65, '£30.30', 'Full price is £38. Pick “no donation” to pay less'),
    (M, 'Westminster Abbey', 'https://www.westminster-abbey.org/visit-us/opening-times-and-prices', 'London', 65, '£29', 'Full price is £32'),
    (H, 'Best Western', 'https://www.bestwestern.com/en-us/offers/senior-discounts', 'Worldwide', 55, 'A lower rate', 'They don’t say how much. Compare it'),
    (H, 'Celebrity Cruises', 'https://www.celebritycruises.com/cruise-deals/senior', 'Some sailings', 55, 'A lower fare', 'Only one of you has to be 55'),
    (H, 'Choice Hotels', 'https://www.choicehotels.com/deals/senior-rates', 'Comfort, Quality and more', 60, 'Up to 10% off', 'Or at any age with AARP'),
    (H, 'Hilton', 'https://www.hilton.com/en/offers/senior-rate-2000000292/', 'Hotels that take part', 65, 'Up to 6% off', ''),
    (H, 'Marriott', 'https://help.marriott.com/s/article/senior-discount-rate', 'Hotels that take part', 62, 'A lower rate', 'Up to two rooms'),
    (H, 'Red Roof', 'https://www.redroof.com/deals/national-deals/seniors', 'US', 59, '10% off', ''),
    (H, 'Royal Caribbean', 'https://www.royalcaribbean.com/faq/questions/qualifications-special-pricing', 'Some sailings', 55, 'A lower fare', ''),
    (K, 'Alta', 'https://www.alta.com/tickets-and-passes/80-skiing', 'Utah', 80, 'Free', 'From the ticket window, with ID'),
    (K, 'Bear Valley', 'https://www.bearvalley.com/season-passes', 'California', 75, 'Free season pass', '$10 to set it up'),
    (K, 'Bretton Woods', 'https://www.brettonwoods.com/offers/super-senior-rate-80/', 'New Hampshire', 80, 'Free, every day', ''),
]
COUNT = len(DEALS)
TABLE = f'''<h2>{COUNT} travel discounts that start at an age</h2>
<p>Few places offer these unless you ask. Put in your age to see what you get now, and what’s coming.</p>
''' + '''<form class="tool" id="perks" aria-label="Travel discounts by age"><label for="myyears">Your age when you travel</label><input id="myyears" type="number" min="50" max="110" inputmode="numeric" value="62"><label for="perkkind" style="display:block;margin-top:14px">Show</label><select id="perkkind"><option value="">Everything</option>''' + ''.join(f'<option>{k}</option>' for k in (T, C, P, M, H, K)) + '''</select><p id="perksaid" role="status" style="margin:12px 0 0"></p></form>
<table id="perkt"><thead><tr><th scope="col">Where</th><th scope="col">What you get</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-k="{k}" data-a="{a}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{w}</span></th><td><strong>{d}</strong><br><span>From {a}</span></td><td>{h + "." if h else ""}</td></tr>' for k, n, u, w, a, d, h in DEALS) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),B=document.querySelector('#perkt tbody'),R=[...B.rows];
const show=()=>{const a=Math.floor(+$('myyears').value),ok=a>0,k=$('perkkind').value;let yes=0,next=999,n=0;
 R.forEach(r=>{const from=+r.dataset.a;r.hidden=!!k&&r.dataset.k!==k;r.querySelector('td span').textContent=!ok?'From '+from:a>=from?'You’re old enough':'From '+from+', in '+(from-a)+(from-a===1?' year':' years');
  if(!r.hidden){n++;if(a>=from)yes++;else next=Math.min(next,from)}});
 [...R].sort((x,y)=>ok?(a<x.dataset.a)-(a<y.dataset.a)||(a<x.dataset.a?x.dataset.a-y.dataset.a:0)||R.indexOf(x)-R.indexOf(y):0).forEach(r=>B.append(r));
 $('perksaid').textContent=!ok?'Put in your age.':'At '+a+' you’re old enough for '+yes+' of '+n+'.'+(next<999?' More start at '+next+'.':'')};
$('perks').oninput=show;$('perks').onsubmit=e=>e.preventDefault();show();
}
</script>
<p>From their own pages on January 1, 2027. Carry a passport or license to prove your age. A senior rate isn’t always the cheapest, so compare it with the normal sale price. <a href="https://support.southwest.com/helpcenter/article/senior-fares" rel="noopener">Southwest</a> has no senior fares, and the Louvre, the Vatican Museums and the Uffizi list no senior price.</p>
<p><strong>AARP isn’t only for over-50s.</strong> <a href="https://www.aarp.org/membership/benefits/is-aarp-membership-worth-it/" rel="noopener">Anyone of 18 or older can join</a>, for $20 a year, and use its hotel and car rental discounts.</p>
'''
