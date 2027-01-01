"""What US car rental companies charge for a second driver. Read on each company's own pages, January 1, 2027."""
import json

# name, page, dollars a day (None: not published), most per trip, who's free, good to know
CARS = [
    ('Alamo', 'https://www.alamo.com/en/customer-support/car-rental-faqs/additional-driver.html', 15, 0, 'Spouse or domestic partner', 'Come to the counter together, with licenses'),
    ('Avis', 'https://www.avis.com/en/help/usa-faqs/additional-driver', 13, 0, 'Spouse or partner', 'Extra drivers must be 25 or over. Two at most'),
    ('Budget', 'https://www.budget.com/en/help/usa-faqs/additional-driver-policy', 13, 0, 'Spouse or domestic partner', 'Extra drivers must be 25 or over. Two at most'),
    ('Cruise America (RVs)', 'https://assets.cruiseamerica.com/client-docs/Client_Essential_Notes_English.pdf', 0, 0, 'Everyone', 'Every driver shows a license and signs. 21 or over'),
    ('Enterprise', 'https://www.enterprise.com/en/car-rental-faqs/us-general/additional-driver.html', 15, 0, 'Spouse or domestic partner', 'Come to the counter together, with licenses'),
    ('Hertz', 'https://www.hertz.com/us/en/products-and-services/value-added-services/united-states/additional-drivers', None, 0, 'AAA members, if you’re both members', 'Charged by the day. It doesn’t publish the price'),
    ('National', 'https://www.nationalcar.com/en/support/car-rental-faqs/additional-driver-fees.html', 15, 0, 'Spouse or domestic partner', 'Come to the counter together, with licenses'),
    ('Payless', 'https://www.paylesscar.com/en/customer-service/faq/global/requirements-for-renting', 13, 0, 'Nobody it mentions', 'Each driver needs a license and a credit card'),
    ('Sixt', 'https://www.sixt.com/help-center/articles/how-do-i-add-an-additional-driver-to-my-sixt-booking/', None, 0, 'Nobody it mentions', 'Charged by the day, up to a limit. It doesn’t publish the price'),
    ('Turo', 'https://help.turo.com/en_us/additional-driver-requirements-fees-and-responsibilities-guests-HksENgV5', 5, 25, 'Nobody it mentions', 'One fee per trip. Each driver needs a Turo account. The person who booked picks up and returns the car'),
    ('U-Haul', 'https://www.uhaul.com/Tips/reserving-a-moving-truck-what-are-the-rental-requirements-26769/', 0, 0, 'Everyone', '18 or over for a truck'),
]


def fee(d, cap):
    return 'Not published' if d is None else 'Free' if not d else f'${d} a day' + (f', ${cap} at most' if cap else '')


DRIVERS = '''<h2>What a second driver costs on a rental</h2>
<p>Sharing the driving is the point, and most rental companies charge for it. Put in your trip:</p>
<form class="tool" id="rental" aria-label="Second driver fee calculator">
 <div class="pair"><div><label for="rdays">Days</label><input id="rdays" type="number" min="1" max="90" inputmode="numeric" value="7"></div><div><label for="rmore">Extra drivers</label><input id="rmore" type="number" min="1" max="6" inputmode="numeric" value="1"></div></div>
 <label class="tick"><input type="checkbox" id="rny"> We’re renting in New York</label>
 <p id="rsaid" role="status" style="margin:8px 0 0"></p>
</form>
<table id="rtable"><thead><tr><th scope="col">Company and fee</th><th scope="col">Your trip</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(
    f'<tr><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{fee(d, c)}</span></th><td></td><td>{"Free for a " + f[0].lower() + f[1:] + ". " if f.startswith("Spouse") else "Free for " + f + ". " if f.startswith("AAA") else ""}{k}</td></tr>' for n, u, d, c, f, k in CARS) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),F=''' + json.dumps([[n, d, c] for n, _, d, c, _, _ in CARS], ensure_ascii=False, separators=(',', ':')) + ''',R=[...document.querySelectorAll('#rtable tbody tr')],n=(i,m)=>Math.min(m,Math.max(1,Math.floor(+$(i).value)||1));
const show=()=>{const d=n('rdays',90),p=n('rmore',6),ny=$('rny').checked;
 F.forEach((f,i)=>{const law=ny&&f[1]>5&&f[0]!=='Turo',day=law?5:f[1],all=f[2]?Math.min(f[2],day*d):day*d*p;/* a limit means one fee for the trip, however many drive */R[i].cells[1].textContent=f[1]===null?'Ask':day===0?'$0':(law?'Up to $':'$')+all});
 $('rsaid').textContent=p+(p===1?' extra driver':' extra drivers')+' for '+d+(d===1?' day':' days')+', before tax. '+(ny?'New York law stops rental companies charging more than $5 a day.':'Some companies take two extra drivers at most.')};
$('rental').oninput=show;$('rental').onsubmit=e=>e.preventDefault();show();
}
</script>
<p>Some ways to pay less:</p>
<ul><li><strong>You’re both in AAA.</strong> With Hertz, <a href="https://www.acg.aaa.com/travel/car-rental.html" rel="noopener">up to four extra drivers are free</a> if they’re members too.</li><li><strong>You’re in California.</strong> The law stops companies charging for <a href="https://california.public.law/codes/civil_code_section_1939.19" rel="noopener">your spouse, parent, grandparent, child, brother or sister</a>. A friend still pays.</li><li><strong>You’re in New York.</strong> The most they can charge is <a href="https://newyork.public.law/laws/n.y._general_business_law_section_396-z" rel="noopener">$5 a day for each extra driver</a>.</li><li><strong>Somebody’s under 25.</strong> Put the older friend’s name on the booking, and ask what a young driver adds. Avis and Budget don’t take extra drivers under 25.</li></ul>
<p>Never let anyone drive who isn’t on the contract, even for ten minutes. You could end up paying for the whole car. Prices are from the companies’ own sites on January 1, 2027, and some locations charge differently, so check yours.</p>
'''
