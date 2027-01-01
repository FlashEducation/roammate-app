"""What bachelorette activities cost, from each operator's own page, January 1, 2027. Price kinds: w whole thing, p each person (with a group minimum). Couldn't confirm: pottery and candle classes, private chefs, Las Vegas drag brunch, Denver bikes."""
# name, city, url, kind, price, smallest, largest, group minimum, note
A = [
    ('Party bike, 90 minutes', 'Nashville', 'https://www.nashvillepedaltavern.com/private-tours/', 'w', 520, 6, 15, 0, 'Bring beer and seltzer. Over 21 only'),
    ('Private yoga at your house', 'Nashville', 'https://www.badgirlsyoga.com/yoga/nashville-tn', 'p', 35, 1, 0, 275, 'You can’t get the money back'),
    ('Party bike', 'Austin', 'https://pedalpub.com/locations/austin-tx/', 'w', 350, 6, 14, 0, 'Bring beer and wine, no spirits'),
    ('Party boat with a captain, 4 hours', 'Austin', 'https://premierpartycruises.com/pricing', 'w', 857, 1, 14, 0, 'Monday to Thursday, with tax and tip. On Saturday it’s $1,648'),
    ('Private yoga at your house', 'Austin', 'https://www.badgirlsyoga.com/yoga/austin-tx', 'p', 40, 1, 0, 300, 'Plus $10 for travel. No money back'),
    ('Hummer tour in the desert, 2 hours', 'Scottsdale', 'https://stellaradventures.com/off-road-tours/h1-hummer-tours-phoenix-scottsdale/', 'p', 169, 4, 0, 0, '$195 at sunset, and then you need six'),
    ('Private yoga at your house', 'Scottsdale', 'https://www.badgirlsyoga.com/yoga/scottsdale-az', 'p', 40, 1, 0, 300, 'You can’t get the money back'),
    ('Sunset sail, 2 hours', 'Charleston', 'https://www.charlestonsailingcharters.com/', 'p', 125, 1, 18, 0, 'Shared with other people. Bring your own drinks'),
    ('Photo shoot, 1 hour, 35 photos', 'Charleston, Las Vegas and New Orleans', 'https://www.flytographer.com/book/', 'w', 425, 1, 10, 0, 'The $325 one only takes six of you'),
    ('Private yoga at your house', 'Charleston', 'https://www.badgirlsyoga.com/yoga/charleston-sc', 'p', 40, 1, 0, 300, 'Plus $10 for travel. No money back, even for rain'),
    ('Party bike', 'Savannah', 'https://pedalpub.com/locations/savannah-ga/', 'w', 450, 5, 15, 0, 'You buy drinks from the bars. If anyone’s under 21, nobody drinks'),
    ('Private yoga at your house', 'Savannah', 'https://www.badgirlsyoga.com/yoga/savannah-ga', 'p', 40, 1, 0, 300, 'You can’t get the money back'),
    ('Drag brunch', 'Miami', 'https://www.rhousewynwood.com/drag-brunch-miami', 'p', 65, 1, 0, 0, 'Food and bottomless drinks. Nine or more, ask first. Over 18 only'),
    ('Party bike', 'Miami', 'https://pedalpub.com/locations/miami-fl/', 'w', 499, 8, 15, 0, 'Eight is the fewest they take, so one dropout matters'),
    ('Private karaoke room, 2 hours', 'New Orleans', 'https://www.rockabyekaraoke.com/faqs', 'p', 40, 1, 25, 0, 'Tax and service are in the price. Bring your own drinks'),
    ('Cooking class, 3 hours', 'New Orleans', 'https://neworleansschoolofcooking.com/classes/hands-on-classes/', 'p', 149, 1, 10, 0, 'The meal, beer and wine are in the price'),
    ('Party bike', 'New Orleans', 'https://pedalpub.com/locations/new-orleans-la/', 'w', 600, 8, 15, 0, 'Bring beer and wine, no spirits'),
    ('Private karaoke room, 2 hours', 'Las Vegas', 'https://kamukaraoke.com/faq/', 'w', 200, 1, 10, 0, 'Plus tax and tip. On weekend nights six to eight of you must spend $300'),
    ('Party boat, 90 minutes', 'San Diego', 'https://paddlepub.com/locations/san-diego/', 'w', 650, 1, 15, 0, 'Bring your own drinks. No money back'),
    ('Your own 1938 yacht, 2 hours', 'San Diego', 'https://www.sailjada.com/', 'w', 1950, 1, 28, 0, 'Lovely, and only sensible with a crowd'),
    ('Champagne sunset sail', 'Key West', 'https://keywestsebago.com/sailing-tours/', 'p', 110, 1, 22, 0, 'Shared with other people. Drinks and snacks are in the price'),
    ('Jeep tour of the desert, 3 hours', 'Palm Springs', 'https://www.red-jeep.com/private-san-andreas-fault-jeep-tour/', 'j', 1155, 2, 14, 7, 'A jeep takes seven, so an eighth person means a second jeep'),
    ('Spa day with a mineral bath', 'Palm Springs', 'https://thespaatseche.com/spa-services/taking-of-the-waters/', 'p', 135, 1, 0, 0, '$165 from Friday to Sunday. Over 18 only'),
    ('Wine tour with a picnic', 'Napa', 'https://www.platypustours.com/wine-tours/join-in-tour-napa-valley/', 'p', 139, 1, 0, 0, 'Tastings are about $25 a stop on top, and a 20% tip is added for five or more'),
    ('Cooking class', 'Denver', 'https://cookstreet.com/store/classes', 'p', 132, 1, 0, 0, 'Cancel two weeks ahead. Check they’ve room for all of you'),
]
COUNT = len(A)
CITIES = sorted({c for r in A for c in r[1].replace(' and ', ', ').split(', ')})
def each(k, p, lo, hi, m, n=8):
    if n < lo: return f'Needs {lo}'
    if hi and n > hi: return f'Takes {hi}'
    if k == 'p': return f'${max(p, m / n):,.0f}'
    return f'${p * (-(-n // m) if k == "j" else 1) / n:,.0f}'
TABLE = f'''<h2>What {COUNT} activities cost each of you</h2>
<p>Put in how many of you there are. Anything priced by the boat or the bike gets cheaper as the group grows, right up to the point where you don’t fit.</p>
''' + '''<form class="tool" id="henbox" aria-label="Bachelorette activity prices"><label for="henn">How many of you, with the bride?</label><input id="henn" type="number" min="2" max="40" value="8" inputmode="numeric"><label for="henc" style="display:block;margin-top:14px">Which city?</label><select id="henc"><option value="">All of them</option>''' + ''.join(f'<option>{c}</option>' for c in CITIES) + '''</select><p id="hensaid" role="status" style="margin:12px 0 0"></p></form>
<table id="hent"><thead><tr><th scope="col">What</th><th scope="col">Each</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-c="{c}" data-v="{k},{p},{lo},{hi},{m}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{c}</span></th><td>{each(k, p, lo, hi, m)}</td><td>{t}.</td></tr>' for n, c, u, k, p, lo, hi, m, t in A) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),R=[...document.querySelectorAll('#hent tbody tr')];
const show=()=>{const n=Math.min(40,Math.max(2,Math.floor(+$('henn').value||8))),c=$('henc').value;let k=0;R.forEach(r=>{const v=r.dataset.v.split(','),p=+v[1],lo=+v[2],hi=+v[3],m=+v[4];r.hidden=!!c&&!r.dataset.c.includes(c);const fit=n>=lo&&(!hi||n<=hi);k+=!r.hidden&&fit;r.cells[1].textContent=n<lo?'Needs '+lo:hi&&n>hi?'Takes '+hi:'$'+Math.round(v[0]==='p'?Math.max(p,m/n):p*(v[0]==='j'?Math.ceil(n/m):1)/n).toLocaleString('en-US')});$('hensaid').textContent=k+(k===1?' of these fits ':' of these fit ')+n+' of you. Treating the bride? Add about '+Math.round(100/(n-1))+'% each.'};
$('henbox').oninput=show;$('henbox').onsubmit=e=>e.preventDefault();show();
}
</script>
<p>Starting prices from each company’s own page on January 1, 2027, before tax and tip unless it says so. Weekends often cost more. We haven’t tried these, and nobody paid to be here.</p>
'''
