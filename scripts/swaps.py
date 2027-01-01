"""Can someone else take a friend's place? Each company's own terms, January 1, 2027. Left out because the page didn't say a different person could go, or gave no usable answer: Aer Lingus, Jetstar, OUIGO, Scoot, Volotea, Norwegian, Carnival US, Airbnb, Vrbo."""
Y, N, M = 'yes', 'no', 'part'
WORD = {Y: 'Yes', N: 'No', M: 'In part'}
SWAPS = [
    ('air', 'Alaska', 'https://www.alaskaair.com/content/legal/contract-of-carriage/rule-4', N, 'Credits normally stay with your friend too'),
    ('air', 'Allegiant', 'https://www.allegiantair.com/faqs', N, 'Not on its packages either'),
    ('air', 'AirAsia', 'https://support.airasia.com/s/article/Can-I-change-the-name-on-my-booking?language=en_GB', N, 'Spelling fixes only'),
    ('air', 'American', 'https://saleslink.aa.com/en-US/resources/html/name-correction-guidelines.html', N, 'Spelling and legal name fixes only'),
    ('air', 'Breeze', 'https://media.flybreeze.com/docs/policies/contractofcarriage.pdf', N, 'Your friend may get credit if they cancel in time'),
    ('air', 'British Airways', 'https://www.britishairways.com/content/en/us/information/help/faqs/changes-cancellations', N, 'Booked direct in the last 24 hours? It can usually be canceled for a full refund'),
    ('air', 'Delta', 'https://www.delta.com/us/en/change-cancel/overview', N, 'Your friend gets a credit, less any fee, if they cancel before departure'),
    ('air', 'easyJet', 'https://www.easyjet.com/en/help-centre/policy-terms-and-conditions/fees-charges', Y, '£60 online for each flight, so a return costs double. Up to two hours before'),
    ('air', 'Frontier', 'https://faq.flyfrontier.com/help/can-i-change-the-name-on-my-ticket', Y, '$75, plus any rise in the fare. Ask in their chat'),
    ('air', 'Jet2', 'https://www.jet2.com/faqs?topic=flight-schedules-and-change-to-bookings&category=can-i-make-changes-to-my-flights-once-i-have-made-a-booking-and-how-much-does-it-cost', Y, '£35 online for each flight. You may pay any rise in the fare'),
    ('air', 'JetBlue', 'https://www.jetblue.com/help/traveling-with-an-illness', M, 'Not the ticket. But once it’s canceled, your friend’s credit can book a flight for anyone'),
    ('air', 'Ryanair', 'https://www.ryanair.com/gb/en/useful-info/help-centre/fees', Y, '£115 or €115 online for each person. That can be more than a new ticket, so compare'),
    ('air', 'Southwest', 'https://www.southwest.com/airfare-types-benefits/transferable-flight-credits/', M, 'Not the ticket. But credit from Choice fares and up can go to another Rapid Rewards member, once. Basic can’t'),
    ('air', 'Transavia', 'https://corporate.transavia.com/corporateeu/-/media/Files/Terms-and-conditions-2025/General_Conditions_Transavia_EN_14022025.pdf', Y, 'A fee, and only for the whole trip, there and back. Up to two hours before'),
    ('air', 'United', 'https://www.united.com/en/us/fly/contract-of-carriage.html', N, 'If someone else tries to use it, it’s void'),
    ('air', 'WestJet', 'https://www.westjet.com/content/dam/westjet/documents/en/tariffs/WSD_EN_FE_2026-04-23.pdf', N, 'The same at home and abroad'),
    ('air', 'Wizz Air', 'https://www.wizzair.com/en-gb/help-centre/booking-modification/passenger-details-change/name-change', Y, 'A fee for each flight. Online, up to three hours before'),
    ('rail', 'Amtrak', 'https://www.amtrak.com/terms-and-conditions.html', N, 'Buy a new ticket'),
    ('rail', 'Eurostar', 'https://help.eurostar.com/faq/uk-en/question/Can-I-change-my-booking', N, 'Standard and Plus can be refunded up to seven days before, less £25, €25 or $40 each way'),
    ('rail', 'Italo', 'https://www.italotreno.com/en/support-contacts/faq', M, 'Some fares let you change the name before you travel'),
    ('rail', 'LNER Advance', 'https://www.lner.co.uk/tickets/advance-tickets/', N, 'You can change the date or time, but not the person'),
    ('rail', 'SNCF, TGV INOUI', 'https://www.sncf-voyageurs.com/en/customer-service/faq/booking-buying/', N, 'The ticket is personal'),
    ('rail', 'VIA Rail', 'https://www.viarail.ca/en/plan/faq/booking-and-ticket-purchase/are-via-rail-tickets-transferable', N, 'Cancel before it leaves. After that you get nothing'),
    ('tour', 'Exodus', 'https://www.exodustravels.com/us/about-exodus/exodus-booking-conditions', Y, '$60 plus costs, in writing, a week or more before'),
    ('tour', 'G Adventures, booked in the UK', 'https://www.gadventures.com/terms-conditions/booking-terms/uk-booking-terms/', Y, '£50 or €50 plus costs, if your friend can’t travel. A week or more before'),
    ('tour', 'G Adventures, most other countries', 'https://www.gadventures.com/terms-conditions/booking-terms/row-booking-terms/', N, 'A new name counts as canceling. But your friend can give you their deposit for another trip'),
    ('tour', 'Intrepid, booked in the US', 'https://www.intrepidtravel.com/us/standard-booking-conditions', M, 'Only if they can manage it, for a fee. No changes in the last 56 days'),
    ('tour', 'Jet2holidays', 'https://www.jet2holidays.com/terms-and-conditions', Y, '£50, or £150 in the last two weeks. Give them seven days'),
    ('tour', 'TUI, UK packages', 'https://www.tui.co.uk/destinations/booking/tandc?ptype=PDP', Y, '£25 plus costs, with seven days’ notice. Someone from the first booking has to stay on it'),
    ('ship', 'MSC Cruises', 'https://www.msccruises.com/int/manage-booking/before-you-go/booking-flexibility', Y, '€50 a name, a week or more before. Check the US terms if you booked there'),
    ('ship', 'Norwegian Cruise Line', 'https://www.ncl.com/ca/en/terms', N, 'A new name usually counts as canceling'),
    ('ship', 'Royal Caribbean', 'https://www.royalcaribbean.com/guest-terms/cruise-ticket-contract-booking-terms-and-conditions/master-royal-booking-conditions/', Y, 'Up to $100, a week or more before. Changing the main guest costs more and has an earlier deadline'),
    ('event', 'Ticketmaster', 'https://help.ticketmaster.com/hc/en-us/articles/9786975926673-How-does-Ticket-Transfer-work', Y, 'Free, when the organizer allows it. You can’t take it back once it’s accepted'),
]
COUNT = len(SWAPS)
TABLE = f'''<h2>Can someone else take their place?</h2>
<p>We read the rules at {COUNT} companies. Pick yours.</p>
''' + '''<form class="tool" id="swapbox" aria-label="Can someone else use the ticket?"><label for="swapwho">Who’s it booked with?</label><select id="swapwho"><option value="">Choose a company</option>''' + ''.join(
    f'<optgroup label="{g}">' + ''.join(f'<option value="{i}">{r[1]}</option>' for i, r in enumerate(SWAPS) if r[0] == k) + '</optgroup>' for k, g in [('air', 'Airlines'), ('rail', 'Trains'), ('tour', 'Group tours and packages'), ('ship', 'Cruises'), ('event', 'Event tickets')]) + '''</select><p id="swapsaid" role="status" style="margin:14px 0 0"></p></form>
<table id="swapt"><thead><tr><th scope="col">Booked with</th><th scope="col">Swap?</th><th scope="col">Cost and catch</th></tr></thead><tbody>''' + ''.join(
    f'<tr><th scope="row"><a href="{u}" rel="noopener">{n}</a></th><td>{WORD[a]}</td><td>{t}.</td></tr>' for k, n, u, a, t in SWAPS) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),R=[...document.querySelectorAll('#swapt tbody tr')];
$('swapwho').onchange=()=>{const v=$('swapwho').value,o=$('swapsaid');o.textContent='';if(v==='')return;const c=R[v].cells,b=document.createElement('strong');b.textContent=c[1].textContent+'. ';o.append(b,c[2].textContent)};
$('swapbox').onsubmit=e=>e.preventDefault();
}
</script>
<p>From each company’s own rules on January 1, 2027. Prices change, and your ticket type can change the answer, so check before you pay.</p>
<h3>Two rules worth knowing</h3>
<ul><li><strong>Flights to, from or inside the US, booked a week or more ahead.</strong> The airline has to let you <a href="https://www.transportation.gov/individuals/aviation-consumer-protection/refunds" rel="noopener">cancel free within 24 hours</a>, or hold the price for 24 hours before you pay. If your friend books and wobbles the same day, be quick.</li><li><strong>Package vacations sold in the EU or UK.</strong> You have a <a href="https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32015L2302" rel="noopener">legal right to pass your place on</a> to someone who fits the booking. Seven days’ notice is always enough. They can charge what it really costs them, and no more.</li></ul>
'''
