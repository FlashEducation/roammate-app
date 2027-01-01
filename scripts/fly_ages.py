"""Flying alone by age. Each airline's own pages, January 1, 2027. Left out: Aer Lingus and Breeze (couldn't confirm), Spirit (stopped flying)."""
# name, page, youngest alone, last age that must use the airline's service (0: no service), last age that may, price of the service, catch
AIRLINES = [
    ('Air Canada', 'https://www.aircanada.com/us/en/aco/home/plan/special-assistance/unaccompanied-minor.html', 8, 11, 17, '$100 to $118 each way', 'Nonstop only'),
    ('Air France', 'https://wwws.airfrance.us/information/passagers/enfants-voyageant-seuls', 5, 14, 17, 'Included up to 14 on international flights', 'Younger inside France: from 4, and alone from 12'),
    ('Air New Zealand', 'https://www.airnewzealand.com/en-nz/travel-info/children-travelling/travelling-alone', 5, 11, 16, 'NZ$30 inside the country, NZ$80 abroad', ''),
    ('Alaska and Hawaiian', 'https://www.alaskaair.com/content/travel-info/policies/children-traveling-alone', 5, 12, 17, '$100 each way for up to two children', 'Ages 5 to 7: direct flights only'),
    ('Allegiant', 'https://www.allegiantair.com/traveling-with-children', 15, 0, 0, '', ''),
    ('American', 'https://www.aa.com/web/i18n/travel-info/special-assistance/unaccompanied-minors.html', 5, 14, 17, '$150 each way, brothers and sisters included', 'Ages 5 to 7: nonstop only'),
    ('British Airways', 'https://www.britishairways.com/content/information/travel-assistance/children-travelling-alone', 14, 0, 0, '', 'At 14 and 15, a parent books by phone and signs a form'),
    ('Delta', 'https://www.delta.com/us/en/children-infant-travel/unaccompanied-minor-program', 5, 14, 17, '$150 each way for up to four children', 'Ages 5 to 7: nonstop only'),
    ('easyJet', 'https://www.easyjet.com/en/help/boarding-and-flying/flying-with-children', 16, 0, 0, '', ''),
    ('Emirates', 'https://www.emirates.com/us/english/family/planning-your-family-trip/unaccompanied-minors/', 5, 11, 15, 'No extra fee listed up to 11. Then $50 a flight', ''),
    ('Frontier', 'https://faq.flyfrontier.com/help/can-a-child-travel-alone', 15, 0, 0, '', ''),
    ('Iberia', 'https://www.iberia.com/us/fly-with-iberia/minors/', 5, 11, 17, '$85 to $215', 'From Italy or inside the US: needed up to 13'),
    ('Jet2', 'https://www.jet2.com/en/faqs?topic=travelling-with-children-and-infants&amp;category=travelling-with-children', 14, 0, 0, '', 'To or from Portugal: a signed letter if you’re under 18'),
    ('JetBlue', 'https://www.jetblue.com/help/unaccompanied-minors-umnr', 5, 13, 0, '$150 a child, each way', 'Nonstop only, and not to Europe'),
    ('Jetstar', 'https://www.jetstar.com/us/en/help/young-passengers-travelling-alone', 12, 0, 0, '', 'Bring proof of age'),
    ('KLM', 'https://www.klm.com/information/assistance-health/children-traveling-alone', 5, 14, 17, '€100 to €300 each way', ''),
    ('Lufthansa', 'https://www.lufthansa.com/us/en/unaccompanied-minors', 5, 11, 17, '$95 to $170 a flight', 'Book a day ahead'),
    ('Porter', 'https://www.flyporter.com/en-us/travel-information/children-infants/children-travelling-alone', 8, 11, 17, '$100 to $115 each way', 'Nonstop only'),
    ('Qantas', 'https://www.qantas.com/en-au/travel-information/flying-infants-children/unaccompanied', 5, 11, 15, 'A$60 each way inside Australia', '6 and over on flights of six hours or more'),
    ('Ryanair', 'https://www.ryanair.com/gb/en/useful-info/help-centre/terms-and-conditions/termsandconditionsar_368204930', 16, 0, 0, '', ''),
    ('Southwest', 'https://support.southwest.com/helpcenter/article/unaccompanied-minors-flying-alone', 5, 11, 0, '$100 a child, each way', 'Ages 12 to 17: inside the US only'),
    ('Sun Country', 'https://www.suncountry.com/help-center/traveling-with-kids-or-pets', 15, 0, 0, '', 'Abroad: 18 and over'),
    ('United', 'https://www.united.com/en/us/fly/travel/accessibility-and-assistance/unaccompanied-minors.html', 5, 14, 17, '$150 each way for one or two children', 'Nonstop only'),
    ('Virgin Atlantic', 'https://www.virginatlantic.com/en-US/help/articles/what-is-the-minimum-age-that-a-young-person-can-travel-alone----ccc97636-83de-4feb-a3f9-ac290c9c3895', 14, 0, 0, '', 'Under 16: a parent’s form and a copy of their ID'),
    ('Virgin Australia', 'https://www.virginaustralia.com/au/en/travel-info/specific-travel/children/unaccompanied-minor-travel/', 5, 11, 15, 'A$60 each way inside Australia', 'With the service: no connections'),
    ('WestJet', 'https://www.westjet.com/en-us/children/unaccompanied', 8, 11, 17, '$100 to $118 each way', 'The service is only for flights inside Canada'),
    ('Wizz Air', 'https://www.wizzair.com/en-gb/help-centre/booking-information-and-services/with-children', 14, 0, 0, '', 'Extra rules for Romanian and Ukrainian passports'),
]
COUNT = len(AIRLINES)
TABLE = f'''<h2>Under 18? How old you have to be to fly alone</h2>
<p>Each airline decides. Many run a service where staff walk a child to the plane and hand them over at the other end. Put in an age to see what {COUNT} airlines say.</p>
''' + '''<form class="tool" id="young" aria-label="Flying alone by age"><label for="years">Age on the day of the flight</label><input id="years" type="number" min="0" max="17" inputmode="numeric" value="14"><p id="youngsaid" role="status" style="margin:12px 0 0"></p></form>
<table id="youngt"><thead><tr><th scope="col">Airline</th><th scope="col">At this age</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-v="{lo},{must},{may}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">From {lo}</span></th><td></td><td>{(fee + ". ") if fee else "No service for children. "}{(c + ".") if c else ""}</td></tr>' for n, u, lo, must, may, fee, c in AIRLINES) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),R=[...document.querySelectorAll('#youngt tbody tr')];
const show=()=>{const s=$('years').value,a=Math.floor(+s);let solo=0,help=0;
 R.forEach(r=>{const [lo,must,may]=r.dataset.v.split(',').map(Number),c=r.cells[1],b=document.createElement('strong');
  if(s===''||a<0){c.textContent='';return}
  if(a<lo)b.textContent='No';else if(a<=must){b.textContent='With the service';help++}else{b.textContent='Yes';solo++}
  c.replaceChildren(b,a>must&&a<=may?'. The service is optional.':'')});
 $('youngsaid').textContent=s===''||a<0?'Put in an age.':a>17?'At 18 you can fly alone on any airline here.':'At '+a+', '+solo+' of '+R.length+' airlines let you fly on your own'+(help?', and '+help+' more take you with their paid or included service.':'.')};
$('young').oninput=show;$('young').onsubmit=e=>e.preventDefault();show();
}
</script>
<ul><li><strong>ID inside the US.</strong> The TSA says <a href="https://www.tsa.gov/travel/frequently-asked-questions/do-minors-need-identification-fly-within-us" rel="noopener">children under 18 don’t need ID</a>. Airlines can still ask how old you are, so bring a birth certificate or passport.</li><li><strong>Going abroad.</strong> Take a letter signed by your parents. In the US, <a href="https://www.usa.gov/travel-documents-children" rel="noopener">USAGov says you may need one</a>, ideally in English and notarized. Canada says <a href="https://travel.gc.ca/travelling/children/consent-letter" rel="noopener">it isn’t the law, but you may be asked for it</a>. The UK wants <a href="https://www.gov.uk/standard-visitor/if-youre-under-18" rel="noopener">written consent</a> from visitors under 18 who come alone.</li><li><strong>Don’t rely on the app.</strong> Some airlines won’t check in a child online, so arrive early and go to the desk.</li></ul>
<p>We read these on the airlines’ own sites on January 1, 2027. Fees and ages change, so call before you book. Roamsquad is only for people of 18 and over.</p>
'''
