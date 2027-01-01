"""Cabin bag sizes at 36 airlines. Each airline's own pages, January 1, 2027. Left out: Spirit (stopped flying), Cathay and JAL (couldn't confirm).
Jetstar's cheapest fare loses the big bag on February 2, 2027. Check again every few months: these change often."""
import json

# name, page, big bag (numbers in 'cm' or 'in' as the airline gives them), most for the three sides added up in cm, kg, small bag, unit,
# is the big bag in the cheapest fare? (1 yes, 0 no), good to know
W = 'https://www.'
BAGS = [
    ('Air Canada', W + 'aircanada.com/ca/en/aco/home/plan/baggage/carry-on.html', (55, 40, 23), 0, 0, (43, 33, 16), 'cm', 0, 'Economy Basic has no big bag inside North America'),
    ('Air France', 'https://wwws.airfrance.us/information/bagages/bagage-cabine-soute', (55, 35, 25), 0, 12, (40, 30, 15), 'cm', 0, 'No big bag with Basic. The weight is for both bags'),
    ('Air New Zealand', W + 'airnewzealand.com/carry-on-baggage', (55, 40, 23), 118, 7, (35, 30, 15), 'cm', 1, ''),
    ('AirAsia', 'https://support.airasia.com/s/article/What-are-the-rules-for-cabin-baggage-on-board?language=en_GB', (56, 36, 23), 0, 7, (40, 30, 10), 'cm', 1, 'The weight is for both bags'),
    ('Alaska and Hawaiian', W + 'alaskaair.com/content/travel-info/baggage/carry-on-luggage', (22, 14, 9), 0, 0, None, 'in', 1, ''),
    ('Allegiant', W + 'allegiantair.com/baggage-1', (22, 16, 10), 0, 0, (18, 14, 8), 'in', 0, 'You pay for the big bag'),
    ('American', W + 'aa.com/web/i18n/travel-info/baggage/carry-on-baggage.html', (22, 14, 9), 0, 0, (18, 14, 8), 'in', 1, ''),
    ('ANA', W + 'ana.co.jp/en/jp/guide/boarding-procedures/baggage/international/carry-rule/', (55, 40, 25), 115, 10, (40, 30, 20), 'cm', 1, 'International flights. The weight is for both bags'),
    ('British Airways', W + 'britishairways.com/content/information/baggage-essentials', (56, 45, 25), 0, 0, (40, 30, 15), 'cm', 1, 'You have to lift it up yourself'),
    ('Delta', W + 'delta.com/us/en/baggage/carry-on-baggage', (22, 14, 9), 0, 0, None, 'in', 1, ''),
    ('easyJet', W + 'easyjet.com/en/help/baggage/cabin-bags', (56, 45, 25), 0, 15, (45, 36, 20), 'cm', 0, 'You pay for the big bag'),
    ('Emirates', W + 'emirates.com/us/english/before-you-fly/baggage/cabin-baggage-rules/', (55, 38, 22), 0, 7, None, 'cm', 1, '<strong>One power bank</strong>'),
    ('Frontier', W + 'flyfrontier.com/travel/travel-info/bag-options/', (24, 16, 10), 0, 15.9, (18, 14, 8), 'in', 0, 'You pay for the big bag'),
    ('Iberia', W + 'iberia.com/us/luggage/hand-luggage/', (56, 40, 25), 0, 10, (40, 30, 15), 'cm', 1, ''),
    ('Jet2', W + 'jet2.com/en/baggage', (56, 45, 25), 0, 10, (40, 30, 20), 'cm', 1, ''),
    ('JetBlue', W + 'jetblue.com/help/carry-on-bags', (22, 14, 9), 0, 0, (17, 13, 8), 'in', 1, ''),
    ('Jetstar', W + 'jetstar.com/us/en/help/carry-on-baggage-what-can-i-bring-on-board', (56, 36, 23), 0, 10, (40, 30, 20), 'cm', 0, 'New rules from February 2. Before that the big bag is free, with 7 kg for everything'),
    ('KLM', W + 'klm.com/information/baggage/hand-baggage-allowance', (55, 35, 25), 0, 12, (40, 30, 15), 'cm', 0, 'No big bag with Basic. The weight is for both bags'),
    ('LATAM', W + 'latamairlines.com/us/en/experience/prepare-your-trip/baggage/carry-on', (55, 35, 25), 0, 12, (45, 35, 20), 'cm', 0, 'No big bag with Basic'),
    ('Lufthansa', W + 'lufthansa.com/us/en/carry-on-baggage', (55, 40, 23), 0, 8, (40, 30, 15), 'cm', 0, 'No big bag with Economy Basic on short flights'),
    ('Norwegian', W + 'norwegian.com/us/travel-info/baggage/hand-baggage/', (55, 40, 23), 0, 10, (40, 30, 20), 'cm', 0, 'No big bag with LowFare. The weight is for both bags'),
    ('Qantas', W + 'qantas.com/en-au/baggage/carry-on', (56, 36, 23), 0, 7, None, 'cm', 1, ''),
    ('Qatar Airways', W + 'qatarairways.com/en-us/baggage/allowance.html', (50, 37, 25), 0, 7, None, 'cm', 1, 'Shorter than most'),
    ('Ryanair', 'https://help.ryanair.com/hc/en-gb/articles/12888036565521-Ryanair-s-Bag-Policy', (55, 40, 20), 0, 10, (40, 30, 20), 'cm', 0, 'You pay for the big bag'),
    ('SAS', W + 'flysas.com/us-en/travel-info/baggage/carry-on', (55, 40, 23), 0, 8, (40, 30, 15), 'cm', 0, 'No big bag with Economy Light'),
    ('Scoot', W + 'flyscoot.com/en/book/travel-essentials/baggage-information', (54, 38, 23), 115, 10, (40, 30, 10), 'cm', 1, 'The weight is for both bags'),
    ('Singapore Airlines', W + 'singaporeair.com/en_UK/us/travel-info/baggage/cabin-baggage/', None, 115, 7, (40, 30, 10), 'cm', 1, ''),
    ('Southwest', 'https://support.southwest.com/helpcenter/article/carryon-baggage-policy', (24, 16, 10), 0, 0, None, 'in', 1, '<strong>One power bank</strong>'),
    ('TAP', W + 'flytap.com/en-us/information/baggage/hand-baggage', (55, 40, 25), 0, 10, (40, 30, 15), 'cm', 1, 'Check what your fare includes'),
    ('Turkish Airlines', W + 'turkishairlines.com/en-int/any-questions/carry-on-baggage/', (55, 40, 23), 0, 8, (40, 30, 15), 'cm', 1, ''),
    ('United', W + 'united.com/en/us/fly/baggage/carry-on-bags.html', (22, 14, 9), 0, 0, (17, 10, 9), 'in', 0, 'No big bag with Basic Economy on most trips'),
    ('Virgin Atlantic', W + 'virginatlantic.com/en-US/help/articles/what-is-my-hand-baggage-allowance----a5a24d4c-a652-4fbd-925d-57d0ead2ed5e', (56, 36, 23), 0, 10, (40, 30, 15), 'cm', 1, ''),
    ('Volaris', 'https://cms.volaris.com/en/travel-info/baggage-policy/', (55, 40, 25), 0, 10, (45, 35, 20), 'cm', 0, 'No big bag with Zero'),
    ('Vueling', 'https://help.vueling.com/hc/en-gb/articles/19798835176081-Hand-Luggage-Allowance-Cabin-bags-allowance', (55, 40, 20), 0, 10, (40, 30, 20), 'cm', 0, 'You pay for the big bag'),
    ('WestJet', W + 'westjet.com/en-ca/baggage/carry-on', (56, 36, 23), 0, 0, (41, 33, 15), 'cm', 0, 'No big bag with UltraBasic on most trips. <strong>One power bank</strong>'),
    ('Wizz Air', W + 'wizzair.com/en-gb/help-centre/booking-information-and-services/baggage/baggage-allowance/cabin-baggage', (55, 40, 23), 0, 10, (40, 30, 20), 'cm', 0, 'You pay for the big bag. <strong>One power bank</strong>'),
]
COUNT = len(BAGS)
TABLE = f'''<h2>Will your bag fit? Check it with {COUNT} airlines</h2>
<p>Measure the bag packed, with its wheels and handles. Traveling alone, you don’t want to be repacking on the floor at the gate.</p>
''' + '''<form class="tool" id="bagbox" aria-label="Cabin bag checker">
 <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px"><div><label for="b1">Height</label><input id="b1" type="number" min="1" step="any" inputmode="decimal" value="22"></div><div><label for="b2">Width</label><input id="b2" type="number" min="1" step="any" inputmode="decimal" value="14"></div><div><label for="b3">Depth</label><input id="b3" type="number" min="1" step="any" inputmode="decimal" value="9"></div></div>
 <label for="bunit" style="display:block;margin-top:14px">Measured in</label><select id="bunit"><option value="in">inches</option><option value="cm">centimeters</option></select>
 <p id="bagsaid" role="status" style="margin:12px 0 0"></p>
</form>
<table id="bagt"><thead><tr><th scope="col">Airline</th><th scope="col">Your bag</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(
    f'<tr><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400"></span></th><td></td><td>{("Up to " + str(round(kg)) + " kg. ") if kg else ""}{k + "." if k else ""}</td></tr>' for n, u, _, _, kg, _, _, _, k in BAGS) + '''</tbody></table>
<script>
{
/* big bag, most for all three sides in cm, small bag, unit, big bag in the cheapest fare */
const $=i=>document.getElementById(i),D=''' + json.dumps([[b, lin, s, unit, free] for _, _, b, lin, _, s, unit, free, _ in BAGS], separators=(',', ':')) + ''',R=[...document.querySelectorAll('#bagt tbody tr')],I=2.54;let unit='in';
/* an airline that says 22 inches also says 56 cm, so round up to the kinder of the two */
const cm=(v,u)=>u==='in'?Math.ceil(v*I):v,fits=(bag,max,u)=>max&&bag.every((x,i)=>x<=cm(max[i],u)+.05),nice=v=>String(Math.round(v*10)/10);
const size=(m,u)=>m.map(v=>nice(u===unit?v:u==='in'?v*I:v/I)).join(' x ')+' '+unit;
const show=()=>{const v=['b1','b2','b3'].map(i=>+$(i).value);
 if($('bunit').value!==unit){const to=$('bunit').value;['b1','b2','b3'].forEach((i,n)=>{$(i).value=v[n]?nice(to==='cm'?v[n]*I:v[n]/I):'';v[n]=+$(i).value});unit=to}
 const ok=v.every(x=>x>0),bag=v.map(x=>unit==='in'?x*I:x).sort((a,b)=>b-a),sum=bag[0]+bag[1]+bag[2];let free=0,pay=0;
 D.forEach((d,i)=>{const [big,lin,small,u,inc]=d,c=R[i].cells[1],b=document.createElement('strong');R[i].cells[0].querySelector('span').textContent=big?size(big,u):'All three sides: '+nice(unit==='in'?lin/I:lin)+' '+unit;
  if(!ok){c.textContent='';return}
  if(fits(bag,small,u)){b.textContent='Fits under the seat';free++;c.replaceChildren(b,', free')}
  else if((!big||fits(bag,big,u))&&(!lin||sum<=lin+.9)){b.textContent='Fits';inc?free++:pay++;c.replaceChildren(b,inc?', free':', but not in the cheapest fare')}
  else{b.textContent='Too big';c.replaceChildren(b)}});
 $('bagsaid').textContent=ok?free+' of '+D.length+' take it free on their cheapest fare. '+(pay?pay+' more take it if you pay for the bag or a better fare. ':'')+(D.length-free-pay?'It’s too big for '+(D.length-free-pay)+'.':''):'Fill in all three sides.'};
$('bagbox').oninput=show;$('bagbox').onsubmit=e=>e.preventDefault();show();
}
</script>
<p>Sizes are for economy, from the airlines’ own sites on January 1, 2027. Bag rules change often and connecting flights can have different ones, so look at your own ticket before you pack.</p>
<h2>Power banks: the rule that changed</h2>
<ul><li><strong>Two at most,</strong> on international flights, since <a href="https://www.icao.int/news/new-power-bank-restrictions-will-safeguard-international-aviation" rel="noopener">March 2026</a>. Southwest, WestJet, Wizz Air and Emirates allow one.</li><li><strong>100 watt-hours each.</strong> That’s about 27,000 mAh, and it’s printed on the back. Bigger ones used to be allowed if you asked. The <a href="https://www.iata.org/contentassets/90f8038b0eea42069554b2f4530f49ea/guidance-to-operators---power-banks.pdf" rel="noopener">airlines’ own rulebook</a> was due to drop that on January 1, 2027.</li><li><strong>In the cabin, never in a checked bag,</strong> and on many airlines not in the overhead bin either.</li><li><strong>Don’t recharge it on board.</strong> Many airlines don’t let you charge your phone from it either, so board with a full phone.</li></ul>
'''
