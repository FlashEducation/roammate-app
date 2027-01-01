"""Hotel taxes and entry fees, each from an official page, January 1, 2027. Left out because no official page opened or the rate isn't settled: Lisbon, Maldives, Iceland, Thailand, Venice's day price, Hawaii county tax, Las Vegas Strip. Rome and Milan may change during 2027."""
import json
# kind: p = each person, each night; r = each room, each night; c = percent of the room price; b = bands by price per person per night; t = percent over a per-person threshold
H = ['5-star hotel', '4-star hotel', '3-star hotel', '2-star hotel', '1-star hotel']
def L(*v, **more):
    return [[a, b] for a, b in zip(H, v)] + [[k.replace('_', ' ').replace('BnB', 'B&B'), v] for k, v in more.items()]
CITY = [
    ('Amsterdam', '€', 'c', 16, 0, 'New for 2027. It was lower before', '16% of the room price', 'https://www.iamsterdam.com/en/live-work-study/whats-changing-in-the-netherlands-in-2027'),
    ('Athens and all of Greece, April to October', '€', 'r', L(15, 10, 5, 2, 2, Apartment_or_short_let=8), 0, 'It’s for the room, not each person. Some older pages show less', '€2 to €15 a room, a night', 'https://migration.gov.gr/wp-content/uploads/2025/03/nomos_5162_2024.pdf'),
    ('Athens and all of Greece, November to March', '€', 'r', L(4, 3, 1.5, .5, .5, Apartment_or_short_let=2), 0, 'It’s for the room, not each person', '€0.50 to €4 a room, a night', 'https://migration.gov.gr/wp-content/uploads/2025/03/nomos_5162_2024.pdf'),
    ('Barcelona, until March 31', '€', 'p', [['5-star hotel', 12], ['4-star hotel', 8.4], ['Tourist apartment', 9.5], ['Hostel', 6], ['Other hotels', 7]], 7, 'Free for 16 and under. The city’s part goes up by €1 on April 1, 2027', '€6 to €12 each, a night, for up to seven nights', 'https://atc.gencat.cat/ca/tributs/ieet/quota-tributaria/'),
    ('Berlin', '€', 'c', 7.5, 0, 'Breakfast isn’t taxed', '7.5% of the room price', 'https://convention.visitberlin.de/en/city-tax-berlin'),
    ('Brussels', '€', 'r', [['Hotel or apartment', 5], ['Room in someone’s home', 4]], 0, 'Each bedroom counts as one', '€4 or €5 a bedroom, a night', 'https://be.brussels/en/taxes-finances/tax-tourist-accommodation-establishments-higher-rates-1-january-2026'),
    ('Budapest, center', '€', 'c', 4, 0, 'Free for under 18s. Other districts set their own', '4% of the room price', 'https://www.belvaros-lipotvaros.hu/egovernment_affairs/details/182'),
    ('Cardiff, from April 1', '£', 'p', [['Hotel, B&B or private room', 1.3], ['Shared hostel room or tent', .75]], 0, 'Starts April 1, 2027. Under 18s are free only at the lower rate. Sales tax may be added', '75p or £1.30 each, a night', 'https://www.gov.wales/visitor-levy-wales'),
    ('Dubrovnik, April to September', '€', 'p', 2.65, 0, 'Campsites are less', '€2.65 each, a night', 'https://experiencedubrovnik.com/media/com_tzdocuments/files/odluka-o-visini-turisticke-pristojbe/Iznosi_TP_2027_1791376846.pdf'),
    ('Dubrovnik, October to March', '€', 'p', 1.85, 0, 'Campsites are less', '€1.85 each, a night', 'https://experiencedubrovnik.com/media/com_tzdocuments/files/odluka-o-visini-turisticke-pristojbe/Iznosi_TP_2027_1791376846.pdf'),
    ('Edinburgh', '£', 'c', 5, 5, 'People from the UK pay it too', '5% of the room price, for the first five nights', 'https://www.edinburgh.gov.uk/business/visitor-levy-edinburgh'),
    ('Florence', '€', 'p', L(8, 7, 6, 4.5, 3.5, BnB_or_apartment=6, Hostel=4), 7, 'Free for under 12s', '€3.50 to €8 each, a night, for up to seven nights', 'https://www.comune.firenze.it/imposta-di-soggiorno-informati'),
    ('Kyoto', '¥', 'b', [[6000, 200], [20000, 400], [50000, 1000], [100000, 4000], [1e12, 10000]], 0, 'It goes by the room price for each person, without meals', '¥200 to ¥10,000 each, a night', 'https://www.city.kyoto.lg.jp/gyozai/page/0000236942.html'),
    ('Liverpool', '£', 'r', 2, 0, 'At hotels and apartments in the city’s scheme', '£2 a room, a night', 'https://liverpoolbidcompany.com/accommodation-bid/'),
    ('Manchester', '£', 'r', 1, 0, 'In the city center. Sales tax may be added', '£1 a room, a night', 'https://manchesterabid.com/'),
    ('Milan', '€', 'p', L(5, 5, 4.8, 3.8, 3, BnB_or_apartment=4.8, Hostel=2.8), 14, 'New rates from January 1, 2027. Free for under 18s', '€2.80 to €5 each, a night, for up to 14 nights', 'https://www.comune.milano.it/en/argomenti/tributi/imposta-di-soggiorno-informazioni'),
    ('New York City', '$', 'n', 14.75, 0, 'We added up the city and state taxes. It’s on every room, whoever you are', '14.75% of the room price, plus $3.50 a room, a night', 'https://www.nyc.gov/assets/finance/html/business_tax_forms/nyc-htx_2026.pdf'),
    ('Paris', '€', 'p', [['Palace hotel', 15.93]] + L(11.7, 8.45, 5.53, 3.25, 2.6, BnB_or_hostel=2.6), 0, 'Free for under 18s. Apartments without stars are worked out another way', '€2.60 to €15.93 each, a night', 'https://taxedesejour.paris.fr/'),
    ('Porto', '€', 'p', 3, 7, 'Free for 12 and under', '€3 each, a night, for up to seven nights', 'https://taxaturistica.cm-porto.pt/Content/documents/tmt_folhetos_EN.pdf'),
    ('Prague', 'CZK ', 'p', 50, 0, 'Free for under 18s', 'CZK 50 each, a night', 'https://www.praha1.cz/potrebuji-si-vyridit/odbory/poplatek-z-pobytu/'),
    ('Rome', '€', 'p', L(10, 7.5, 6, 5, 4, BnB=6), 10, 'Free for under 10s. It may go up during 2027', '€4 to €10 each, a night, for up to ten nights', 'https://www.comune.roma.it/web-resources/cms/documents/Nuove_tariffe_contributo_di_soggiorno_dal_01.10.2023_logo.pdf'),
    ('Tokyo, until March 31', '¥', 'b', [[10000, 0], [15000, 100], [1e12, 200]], 0, 'It goes by the room price for each person. Hostels don’t charge it yet', 'Up to ¥200 each, a night', 'https://www.tax.metro.tokyo.lg.jp/kazei/leisure/shuk/2'),
    ('Tokyo, from April 1', '¥', 't', [13000, 3], 0, 'Nothing if the room costs under ¥13,000 for each person. Now includes hostels', '3% of the room price', 'https://www.tax.metro.tokyo.lg.jp/kazei/leisure/shuk/2'),
    ('Tromsø', 'NOK ', 'c', 3, 0, 'New from January 1, 2027. Campsites too', '3% of the room price', 'https://www.tromso.kommune.no/tema/naering/besoksbidrag'),
    ('Vienna, until June 30', '€', 'c', 5, 0, 'Breakfast isn’t taxed', '5% of the room price', 'https://www.wien.gv.at/amtswege/ortstaxe'),
    ('Vienna, from July 1', '€', 'c', 8, 0, 'It’s the date you stay that counts, not when you book', '8% of the room price', 'https://www.wien.gv.at/amtswege/ortstaxe'),
]
ENTRY = [
    ('Australia, ETA app', 'A$20', 'Before you fly. The permit itself is free, and the app isn’t', 'https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/electronic-travel-authority-601'),
    ('Bali', '150,000 rupiah', 'Once. Online or when you land', 'https://www.gov.uk/foreign-travel-advice/indonesia/entry-requirements'),
    ('Bhutan', '$100 a night', 'Plus $40 for the visa. Half price for ages 6 to 11', 'https://bhutan.travel/faqs'),
    ('Canada, eTA', 'CA$7', 'Before you fly, if you need one', 'https://www.canada.ca/en/immigration-refugees-citizenship/services/visit-canada/eta.html'),
    ('Costa Rica, leaving', '$29', 'Most plane tickets include it', 'https://www.visitcostarica.com/planning-your-trip/travel-resources'),
    ('Europe, ETIAS', 'Nothing yet', 'It hasn’t started. It’ll be €20. Don’t pay any site that offers one now', 'https://travel-europe.europa.eu/etias/faq'),
    ('Galápagos', '$200', 'Each visit. $100 for under 12s', 'https://galapagos.gob.ec/tributo-de-ingreso/'),
    ('Japan, leaving', '¥3,000', 'Normally in your plane ticket', 'https://www.mlit.go.jp/kankocho/content/001996466.pdf'),
    ('New Zealand', 'NZ$117', 'NZ$100 levy plus NZ$17 for the NZeTA. Allow three days', 'https://www.immigration.govt.nz/visas/new-zealand-electronic-travel-authority-nzeta/'),
    ('UK, ETA', '£20', 'Before you go, if you need one. Babies too', 'https://www.gov.uk/eta/apply'),
    ('US, ESTA', '$40.62', 'Before you fly, if you don’t need a visa. Some pages still say $40.27', 'https://www.federalregister.gov/documents/2026/10/01/2026-20185/certain-dhs-immigration-related-fees-required-by-hr-1-fiscal-year-2027-adjustments-for-inflation'),
    ('US national parks', '$100', 'At 11 big parks, for visitors from abroad aged 16 and up, on top of entry. A $250 pass covers everyone in one car', 'https://www.nps.gov/planyourvisit/passes.htm'),
]
def row(a, b, c, u):
    return f'<tr><th scope="row"><a href="{u}" rel="noopener">{a}</a></th><td>{b}</td><td>{c}.</td></tr>'
DATA = json.dumps([[a, s, k, v, cap, w] for a, s, k, v, cap, w, x, u in CITY], ensure_ascii=False, separators=(',', ':'))
TABLE = '''<h2>Hotel taxes for your group in 2027</h2>
<p>Lots of cities add a tax that isn’t in the price you first see. Often you pay it at the desk. Here’s what it comes to for all of you.</p>
<form class="tool" id="citytax" aria-label="Hotel tax calculator"><label for="ctw">Where are you staying?</label><select id="ctw">''' + ''.join(f'<option value="{i}"{" selected" if r[0] == "Paris" else ""}>{r[0]}</option>' for i, r in enumerate(CITY)) + '''</select>
<div id="ctlb" style="margin-top:14px"><label for="ctl">What kind of place?</label><select id="ctl"></select></div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px"><div><label for="ctp">Adults</label><input id="ctp" type="number" min="1" max="60" value="4" inputmode="numeric"></div><div><label for="ctn">Nights</label><input id="ctn" type="number" min="1" max="60" value="3" inputmode="numeric"></div><div id="ctrb"><label for="ctr">Rooms</label><input id="ctr" type="number" min="1" max="30" value="2" inputmode="numeric"></div><div id="ctcb"><label for="ctc">One room, one night <span id="cts"></span></label><input id="ctc" type="number" min="0" inputmode="decimal"></div></div>
<p id="ctsaid" role="status" style="margin:16px 0 0"></p></form>
<script>
{
const D=''' + DATA + ''',$=i=>document.getElementById(i),num=(i,d)=>Math.max(d,+$(i).value||0);
const money=(s,x)=>s+x.toLocaleString('en-US',{minimumFractionDigits:x%1&&s.length<2&&s!=='¥'?2:0,maximumFractionDigits:s.length<2&&s!=='¥'?2:0});
const pick=()=>{const [,s,k,v]=D[$('ctw').value],lv=(k==='p'||k==='r')&&Array.isArray(v),price='cnbt'.includes(k);$('ctlb').hidden=!lv;$('ctl').replaceChildren(...(lv?v.map(([a,b])=>new Option(a,b)):[]));if(lv&&v.find(x=>x[0]==='3-star hotel'))$('ctl').value=v.find(x=>x[0]==='3-star hotel')[1];$('ctrb').hidden=k==='p';$('ctcb').hidden=!price;$('cts').textContent=s.trim();$('ctc').value=s==='¥'?24000:s==='NOK '?1800:180;sum()};
const sum=()=>{const [,s,k,v,cap,w]=D[$('ctw').value],p=Math.floor(num('ctp',1)),n=Math.floor(num('ctn',1)),r=Math.floor(num('ctr',1)),c=num('ctc',0),m=cap?Math.min(n,cap):n,e=c*r/p,rate=Array.isArray(v)&&(k==='p'||k==='r')?+$('ctl').value:v;
let t=k==='p'?rate*p*m:k==='r'?rate*r*n:k==='c'?c*r*m*rate/100:k==='n'?(c*rate/100+3.5)*r*n:k==='b'?v.find(x=>e<x[0])[1]*p*n:e<v[0]?0:c*r*n*v[1]/100;
t=Math.round(t*100)/100;const b=document.createElement('strong');b.textContent=t?'About '+money(s,t)+' in tax.':'No tax at that price.';$('ctsaid').replaceChildren(b,(t&&p>1?' That’s '+money(s,Math.round(t/p*100)/100)+' each.':'')+' '+w+'.'+(cap&&n>cap?' You only pay for the first '+cap+' nights.':''))};
$('ctw').onchange=pick;$('citytax').oninput=e=>{if(e.target.id!=='ctw')sum()};$('citytax').onsubmit=e=>e.preventDefault();pick();
}
</script>
<table><thead><tr><th scope="col">Where</th><th scope="col">Tax</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(row(a, x, w, u) for a, s, k, v, cap, w, x, u in CITY) + '''</tbody></table>
<p>From each city’s or government’s own rules on January 1, 2027. Percentages are of the price before sales tax. Your hotel has the final number.</p>
<h2>Fees to pay before you go, or on the way</h2>
<p>These are for each person, so for a group they add up fast.</p>
<table><thead><tr><th scope="col">Where</th><th scope="col">Each</th><th scope="col">When and who</th></tr></thead><tbody>''' + ''.join(row(a, b, c, u) for a, b, c, u in ENTRY) + '''</tbody></table>
<p>Checked on January 1, 2027. Who needs what depends on your passport. Use the official sites linked here, because lookalike sites charge more.</p>
'''
