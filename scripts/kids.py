"""Where children go free or pay less, by age. Each company's or government's own pages, January 1, 2027."""
S, P, T, K = 'Hotels and resorts', 'Theme parks', 'Trains and transit', 'National parks'
# kind, name, page, where, free up to this age (-1: never), less up to this age, how it works
DEALS = [
    (S, 'Best Western', 'https://www.bestwestern.com/en-us/help/customer-service/reservations-faq', 'North America', 12, 0, 'Free in your room. Up to 18 at many hotels'),
    (S, 'Club Med', 'https://www.clubmed.us/o/early-booking-rates', 'Family resorts', 3, 15, 'Half off from 4 to 11, 20% off from 12 to 15'),
    (S, 'Holiday Inn, beds', 'https://www.ihg.com/holidayinn/content/us/en/offers/kids-free/terms-and-conditions', 'Americas', 18, 0, 'Two children free with two adults in one room. Lower ages elsewhere'),
    (S, 'Holiday Inn, meals', 'https://www.ihg.com/holidayinn/content/us/en/offers/kids-free/terms-and-conditions', 'Americas', 11, 0, 'For hotel guests, with an adult’s main dish. Two children for each parent'),
    (S, 'Premier Inn breakfast', 'https://www.premierinn.com/gb/en/why/food/kids-eat-free-all-day.html', 'UK', 15, 0, 'Two children for each adult who buys breakfast'),
    (P, 'Disney water parks', 'https://disneyworld.disney.go.com/tickets/water-parks/', 'Florida', 2, 9, 'A child’s ticket from 3 to 9'),
    (P, 'Great Wolf Lodge', 'https://www.greatwolf.com/day-pass', 'US and Canada', 2, 0, 'Day passes, where they’re sold'),
    (P, 'LEGOLAND', 'https://www.legoland.com/florida/tickets-passes/tickets/', 'Florida, California, New York', 1, 0, 'A 2-year-old needs a ticket'),
    (P, 'Universal Orlando', 'https://www.universalorlando.com/web/en/us/faqs/tickets-and-packages', 'Florida', 2, 0, ''),
    (T, 'Amtrak', 'https://www.amtrak.com/children-discounts', 'US', 1, 12, 'Half price from 2 to 12. One free baby for each adult'),
    (T, 'Deutsche Bahn', 'https://int.bahn.de/en/faq/saver-fare-ticket-children', 'Germany', 14, 0, 'Up to four children on a ticket. From 6, name them when you book. <strong>You don’t have to be their parent</strong>'),
    (T, 'Eurostar', 'https://help.eurostar.com/faq/us-en/question/Do-you-offer-discounted-fares-for-children', 'London, Paris, Brussels, Amsterdam', 3, 11, 'Up to half off on some routes'),
    (T, 'Family and Friends Railcard', 'https://www.railcard.co.uk/family-and-friends-railcard/', 'Britain', 4, 15, 'Up to 60% off for children and a third off for adults. £35 a year. <strong>One card covers four adults and four children, related or not</strong>'),
    (T, 'Italo Family', 'https://www.italotreno.com/en/train-offers/italo-family', 'Italy', 13, 0, 'Adults get half off. Groups of two to four, so two families need two bookings'),
    (T, 'New York subway', 'https://www.mta.info/fares-tolls/subway-bus', 'New York', -2, 0, 'Free under 44 inches tall. Up to three for each adult'),
    (T, 'Shinkansen', 'https://smart-ex.jp/en/faq/category/detail/?id=465', 'Japan', 5, 11, 'Half price from 6. Under 6, free without their own reserved seat, two for each adult'),
    (T, 'SNCF with an Avantage card', 'https://www.sncf-voyageurs.com/en/travel-with-us/in-france/mainline-cards-and-fares/avantage-card/avantage-adulte/', 'France', 3, 11, '60% off for up to three children with you. €49 a year, for an adult of 27 to 59'),
    (T, 'Swiss Children’s Co-Travelcard', 'https://www.sbb.ch/en/offers/childrens-co-travelcard', 'Switzerland', -1, 15, 'CHF 30 a year from age 6, then free with you. <strong>Made for a child who isn’t yours</strong>. Parents buy the <a href="https://www.sbb.ch/en/offers/junior-travelcard" rel="noopener">Junior card</a>'),
    (T, 'VIA Rail', 'https://www.viarail.ca/en/offers/family-travel', 'Canada', 1, 12, 'Up to half off from 2 to 12'),
    (K, 'Parks Canada', 'https://parks.canada.ca/voyage-travel/admission/jeunes-youth', 'Canada', 17, 0, 'Camping can still cost money'),
    (K, 'US national parks', 'https://www.nps.gov/zion/planyourvisit/fees.htm', 'US', 15, 0, 'Adults still pay. Got a 4th grader in the US? <a href="https://everykidoutdoors.gov/rules.htm" rel="noopener">Their free pass</a> covers everyone in one car, so two cars need two'),
]
COUNT = len(DEALS)
TABLE = f'''<h2>Where the children go free</h2>
<p>Put in a child’s age. We checked {COUNT} hotels, parks and trains.</p>
''' + '''<form class="tool" id="kidbox" aria-label="Where children go free"><label for="kidage">How old is the child?</label><input id="kidage" type="number" min="0" max="17" inputmode="numeric" value="7"><label for="kidkind" style="display:block;margin-top:14px">Show</label><select id="kidkind"><option value="">Everything</option>''' + ''.join(f'<option>{k}</option>' for k in (S, P, T, K)) + '''</select><p id="kidsaid" role="status" style="margin:12px 0 0"></p></form>
<table id="kidt"><thead><tr><th scope="col">Where</th><th scope="col">At this age</th><th scope="col">How it works</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-k="{k}" data-v="{f},{r}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{w}</span></th><td></td><td>{h + "." if h else ""}</td></tr>' for k, n, u, w, f, r, h in DEALS) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),R=[...document.querySelectorAll('#kidt tbody tr')];
const show=()=>{const s=$('kidage').value,a=Math.floor(+s),ok=s!==''&&a>=0,k=$('kidkind').value;let free=0,less=0,n=0;
 R.forEach(r=>{r.hidden=!!k&&r.dataset.k!==k;const [f,l]=r.dataset.v.split(',').map(Number),b=document.createElement('strong');
  b.textContent=!ok?'':f===-2?'By height':a<=f?'Free':a<=l?(f===-1&&a<6?'Ask':'Less'):'No deal';r.cells[1].replaceChildren(b);
  if(!r.hidden){n++;free+=b.textContent==='Free';less+=b.textContent==='Less'}});
 $('kidsaid').textContent=ok?'At '+a+': free at '+free+' of '+n+(less?', and cheaper at '+less+' more.':'.'):'Put in an age.'};
$('kidbox').oninput=show;$('kidbox').onsubmit=e=>e.preventDefault();show();
}
</script>
<p>From each company’s own site on January 1, 2027. Bring proof of age. Most hotel offers count beds in one room, so they help less if you’re all sharing a house.</p>
<h2>Flying: who sits with whose child</h2>
<p>Keep each child on the same booking as their own adult. The US government’s <a href="https://www.transportation.gov/airconsumer/airline-family-seating-dashboard" rel="noopener">list of airlines</a> says <strong>Alaska, American, Frontier, Hawaiian and JetBlue</strong> promise a seat next to you for a child of 13 or under at no extra cost, if you meet their conditions. Allegiant, Delta, Southwest and United haven’t promised it. That list was last updated in September 2025, so ask before you book.</p>
<h2>Driving someone else’s child</h2>
<p>Move the car seats over before you set off, and check the law where you’re going. In the UK, a child needs one <a href="https://www.gov.uk/child-car-seats-the-rules" rel="noopener">until they’re 12 or 135 cm tall</a>, whichever comes first. In the US, <a href="https://www.ghsa.org/state-laws-issues/child-passengers" rel="noopener">every state has its own rule</a>.</p>
'''
