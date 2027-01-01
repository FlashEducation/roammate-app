"""Places that take a whole group, with the price a night for all of it. Each owner's own page or Recreation.gov, January 1, 2027."""
import json
R = 'https://www.recreation.gov/camping/campgrounds/'
H = 'https://huts.org/rates/'
HB = 'https://www.houseboats.com/houseboat-rental-prices'
TX = 'https://tpwd.texas.gov/state-parks/'
US, UK = 'US', 'UK'
# country, name, page, where, most people, price a night, good to know
HOUSES = [
    (US, 'Balsam Lake Lodge', R + '233975', 'North Carolina forest', 16, 170, 'Three bathrooms and a fireplace. $30 more at weekends. Bring sheets. No wifi or phone signal'),
    (US, 'Camp Orenda', R + '10374924', 'Near Washington, DC', 76, 550, 'Six cabins and a dining hall, no heating. Good for 20 or more'),
    (US, 'Chickasaw Group Lodge', 'https://tnstateparks.com/parks/chickasaw/group-stays', 'Tennessee', 36, 375, 'Friday and Saturday price. $250 in the week. Two bunk rooms of 18'),
    (US, 'Crescent Moon Ranch', R + '233888', 'Sedona, Arizona', 10, 200, 'By the creek, near Cathedral Rock. Two kitchens. Bring bedding'),
    (US, 'Daingerfield Bass Lodge', TX + 'daingerfield/fees-facilities/group-facilities/group-lodge', 'East Texas', 15, 225, 'Beds for 13. Five bedrooms. Park entry is extra'),
    (US, 'Garner Group Camp', TX + 'garner/fees-facilities/cabins/dininghall-shelters', 'Frio River, Texas', 40, 400, 'Five bunkhouses with AC and a big kitchen. Book by phone. Park entry is extra'),
    (US, 'Great Island cabin', R + '233332', 'Cape Lookout, North Carolina', 12, 180, 'On the beach, and only by boat. Bring bedding, pots and your own power'),
    (US, 'High Lonesome Hut', H, 'Colorado', 12, 600, 'The whole hut, in the snow or the summer. No refunds'),
    (US, 'Jack Creek Quarters', R + '233944', 'Wyoming forest', 15, 225, 'Five bedrooms and showers. Summer and early fall. Bring bedding'),
    (US, 'Lake Cumberland houseboat', 'https://conleybottom.com/watercraft-rentals/houseboat-rentals/luxury-liner/', 'Kentucky', 12, 1033, 'Three nights off season, $3,100. Six bedrooms and a slide. Fuel is extra'),
    (US, 'Shasta houseboat, Senator', HB, 'California', 16, 786, 'Three nights in low season, $2,357. Fuel is $100 to $150 a day more'),
    (US, 'Shasta houseboat, Queen', HB, 'California', 20, 1396, 'Three nights in low season, $4,187. Hot tub. The renter has to be 21. Fuel is extra'),
    (US, 'Vance’s Cabin', H, 'Colorado', 14, 560, 'The whole hut, winter only. No refunds'),
    (US, 'White Rock Mountain Lodge', R + '255177', 'Ozarks, Arkansas', 16, 215, 'A 1930s stone lodge with a wood stove. Opens six months ahead. No AC'),
    (UK, 'Black Sail hostel', 'https://www.yha.org.uk/hostel/yha-black-sail', 'Lake District', 16, 350, 'The whole hostel. You walk or cycle in, the last 2.5 miles'),
    (UK, 'Boscastle hostel', 'https://www.yha.org.uk/exclusive-hire', 'Cornwall', 28, 300, 'The whole hostel, by the harbor. Beds are made up'),
    (UK, 'Forter Castle', 'https://fortercastle.com/bookings/prices/', 'Scotland', 16, 1541, 'Three nights from £4,623. Best for 12: the last four are blow-up beds. £1,500 deposit'),
    (UK, 'Laxdale Bunkhouse', 'https://www.laxdaleholidaypark.com/tariff/', 'Isle of Lewis', 16, 365, 'Bedding is included'),
    (UK, 'Rydal Hall Bunkhouse', 'https://www.rydalhall.org/stay/bunk-house', 'Lake District', 28, 435, 'Two nights or more. Bring bedding'),
    (UK, 'South Dartmoor Bunkhouse', 'https://southdartmoorbunkhouse.co.uk/charges/', 'Devon', 16, 160, 'You don’t get the half you pay up front back'),
]
COUNT = len(HOUSES)
TABLE = f'''<h2>{COUNT} places that take the whole group</h2>
<p>Lodges, huts, boats and one castle. Put in how many you are to see what each of you would pay for a night.</p>
''' + '''<form class="tool" id="bighouse" aria-label="Places for a whole group"><label for="heads">How many of you?</label><input id="heads" type="number" min="2" max="76" inputmode="numeric" value="12"><label for="land" style="display:block;margin-top:14px">Where?</label><select id="land"><option value="">US and UK</option><option>US</option><option>UK</option></select><p id="housesaid" role="status" style="margin:12px 0 0"></p></form>
<table id="houset"><thead><tr><th scope="col">Place</th><th scope="col">Each, a night</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-c="{c}" data-m="{m}" data-p="{p}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{w}. Up to {m}</span></th><td></td><td>{k}.</td></tr>' for c, n, u, w, m, p, k in HOUSES) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),B=document.querySelector('#houset tbody'),R=[...B.rows];
const show=()=>{const n=Math.floor(+$('heads').value),ok=n>=1,c=$('land').value;let fit=0;
 R.forEach(r=>{const m=+r.dataset.m,each=r.dataset.p/n,s=r.dataset.c==='UK'?'£':'$',can=ok&&n<=m;r.hidden=!!c&&r.dataset.c!==c||ok&&!can;if(!r.hidden)fit++;
  const b=document.createElement('strong');b.textContent=can?s+Math.ceil(each):'';r.cells[1].replaceChildren(b)});
 if(ok)[...R].sort((a,b)=>a.dataset.p*(a.dataset.c==='UK'?1.3:1)-b.dataset.p*(b.dataset.c==='UK'?1.3:1)).forEach(r=>B.append(r));
 $('housesaid').textContent=!ok?'Put in a number.':fit?fit+(fit===1?' place takes ':' places take ')+n+', cheapest first.':'None of these take '+n+'. Try two houses next to each other.'};
$('bighouse').oninput=show;$('bighouse').onsubmit=e=>e.preventDefault();show();
}
</script>
<p>Prices are for the whole place, from the owners’ own pages on January 1, 2027, shared between you and rounded up. Tax, booking fees, fuel and deposits can be extra. Summer and holidays often cost more. Most need two nights.</p>
<p><strong>Renting a house instead?</strong> Tell the host the real number of people. Airbnb <a href="https://www.airbnb.com/help/article/3345" rel="noopener">bans parties</a> that disturb people or are open to anyone, and US hosts can <a href="https://www.airbnb.com/help/article/3930" rel="noopener">ask the person booking to be up to 25</a>.</p>
'''
