"""Free on your birthday, for visitors and adults. Each place's own page, January 1, 2027. The JR Shikoku ticket in its present form ends April 2, 2027: check it then."""
US, DE, CH, EU, AS = 'United States', 'Germany', 'Switzerland', 'Austria, Belgium, Netherlands', 'Asia'
S, P, T, W = 'Skiing and mountains', 'Theme and water parks', 'Towers, museums and more', 'Pools and spas'
GIFTS = [
    (US, S, 'Big Bear Mountain Resort', 'https://www.bigbearmountainresort.com/deals-and-discounts/birthday', 'California', 'Lift ticket', 'In summer, one thing from a list. They want the real ID, not a photo of it'),
    (US, S, 'Lookout Pass', 'https://skilookout.com/deals/', 'Idaho and Montana', 'Lift ticket', 'License or birth certificate at the window'),
    (US, S, 'Mountain High', 'https://www.mthigh.com/site/tickets-and-groups', 'California', 'Lift ticket', 'On the day only. No booking'),
    (US, S, 'Wild Mountain', 'https://wildmountain.com/ski-ride/lift-tickets', 'Minnesota', 'Lift ticket', 'On the day only. There are birthday deals for tubing and the summer park too'),
    (US, T, 'Long Island Aquarium', 'https://www.longislandaquarium.com/plan-your-visit/free-admission-for-your-birthday/', 'New York', 'Entry', 'Any time from a week before to a week after'),
    (CH, S, 'Hoher Kasten', 'https://www.hoherkasten.ch/en/explore/cableways/hoher-kasten-cableway/', 'Brülisau', 'Cable car', 'ID at the ticket office. It closes in storms'),
    (CH, S, 'Niesen', 'https://www.niesen.ch/niesenbahn/fahrpreise/', 'Mülenen', 'Mountain railway', 'Normally CHF 64. Runs from April 24 to November 14, 2027'),
    (CH, S, 'Schilthorn', 'https://schilthorn.ch/9/en/Happy_Birthday', 'Mürren', 'Cable car up and back', 'On the day only, at the counter'),
    (DE, S, 'Jennerbahn', 'https://www.jennerbahn.de/aktionen-und-veranstaltungen/', 'Königssee', 'Cable car up and back', 'All year, when it’s running'),
    (DE, P, 'Filmpark Babelsberg', 'https://www.filmpark-babelsberg.de/tickets/', 'Potsdam', 'Entry', 'Ages 4 to 99. Not open all year'),
    (DE, P, 'Heide Park', 'https://www.heide-park.de/tickets-paesse/tickets/geburtstagskinder/', 'Soltau', 'Day ticket', 'Get the €0 ticket online first. Opens again in spring'),
    (DE, P, 'Tropical Islands', 'https://www.tropical-islands.de/en/buy-book/allgemeine-tickets/ticket-angebote', 'Near Berlin', 'Day entry', 'Don’t book yours ahead. Day visitors only'),
    (DE, T, 'Hamburg Dungeon', 'https://www.thedungeons.com/hamburg/en/plan-your-visit/plan-your-visit/visitor-information/', 'Hamburg', 'Entry', 'Book the free time slot first'),
    (DE, T, 'Madame Tussauds Berlin', 'https://www.madametussauds.com/berlin/plane-deinen-besuch/vor-deinem-besuch/besucherinformationen/', 'Berlin', 'Entry', 'Not every city does this'),
    (DE, T, 'Rheinturm', 'https://www.rheinturm.de/tickets', 'Düsseldorf', 'Entry', 'Normally €12.50'),
    (DE, T, 'Technik Museum', 'https://www.technik-museum.de/de/help-center/faq/', 'Sinsheim and Speyer', 'Entry', 'On the day only'),
    (DE, W, 'Carolus Thermen', 'https://carolus-thermen.de/faq/', 'Aachen', 'Hot pools and sauna', 'Treatments and food cost extra'),
    (DE, W, 'KölnBäder', 'https://koelnbaeder.de/preise/', 'Cologne', 'City pools, saunas, ice rink', 'No time limit'),
    (EU, T, 'Donauturm', 'https://www.donauturm.at/de/events-news-and-kulinarik/events/geburtstag-am-donauturm-wien/', 'Vienna', 'Tower and slide', 'From two days before to two days after. Ask at the desk before you buy'),
    (EU, T, 'Madame Tussauds Vienna', 'https://www.madametussauds.com/wien/en/plan-your-visit/before-your-visit/visitor-information/', 'Vienna', 'Entry', 'Photo ID'),
    (EU, P, 'Plopsaland', 'https://www.plopsa.com/en/plopsaland-belgium/frequently-asked-questions/free-birthday-visit', 'De Panne, Belgium', 'Entry', 'Bring somebody who pays. Order both tickets online'),
    (EU, P, 'Toverland', 'https://www.toverland.com/en/promotions/birthday-promotion', 'Sevenum, Netherlands', 'Entry', 'No age limit. Reserve it online. Closed that day? Use it the next day they open'),
    (AS, T, 'JR Shikoku trains', 'https://www.jr-eki.com/ticket/brand/2-3WN', 'Shikoku, Japan', 'Cheaper, not free', 'Three days of trains in your birthday month for ¥12,000. Three friends can have it too. Use it by April 2, 2027'),
    (AS, P, 'Universal Studios Japan', 'https://www.usj.co.jp/web/ja/jp/enjoy/birthday-pass', 'Osaka', 'About ¥500 off', 'For you and up to five friends, this month or next. Needs a free account, in Japanese'),
]
COUNT = len(GIFTS)
def free(g):
    return g if g[:5] in ('Cheap', 'About') else 'Free ' + g[0].lower() + g[1:]
TABLE = f'''<h2>{COUNT} places with a birthday treat for adults</h2>
<p>Most lists of these are years old. We opened each place’s own page to see if it still does it. Nearly all of these are free for you, and your friends pay.</p>
''' + '''<form class="tool" id="treats" aria-label="Birthday treats"><label for="bland">Where</label><select id="bland"><option value="">Anywhere</option>''' + ''.join(f'<option>{x}</option>' for x in (US, AS, EU, DE, CH)) + '''</select><label for="bkind" style="display:block;margin-top:14px">What</label><select id="bkind"><option value="">Anything</option>''' + ''.join(f'<option>{x}</option>' for x in (S, P, T, W)) + '''</select><p id="treatsaid" role="status" style="margin:12px 0 0"></p></form>
<table id="treatt"><thead><tr><th scope="col">Place</th><th scope="col">What you get</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-c="{c}" data-k="{k}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{w}</span></th><td>{free(g)}</td><td>{h}.</td></tr>' for c, k, n, u, w, g, h in GIFTS) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),R=[...document.querySelectorAll('#treatt tbody tr')];
const show=()=>{const c=$('bland').value,k=$('bkind').value;let n=0;R.forEach(r=>{r.hidden=!!c&&r.dataset.c!==c||!!k&&r.dataset.k!==k;n+=!r.hidden});$('treatsaid').textContent=n?n+(n===1?' place.':' places.'):'Nothing we know of. Try “Anything”.'};
$('treats').oninput=show;$('treats').onsubmit=e=>e.preventDefault();show();
}
</script>
<ul><li><strong>Bring the real ID.</strong> A photo on your phone often isn’t enough.</li><li><strong>Don’t buy your own ticket first.</strong> Several of these won’t refund it.</li><li><strong>Disney gives you a badge, not a ticket.</strong> Ask at Guest Relations in <a href="https://disneyworld.disney.go.com/faq/parks/birthdays-at-disney-world/" rel="noopener">Florida</a> or City Hall in <a href="https://disneyland.disney.go.com/events-tours/birthdays/" rel="noopener">California</a>, and wear it. People will wish you a happy birthday all day.</li><li><strong>For locals only:</strong> <a href="https://www.oceanpark.com.hk/en/faq" rel="noopener">Ocean Park</a> in Hong Kong, <a href="https://www.tablemountain.net/plan-your-visit/specials" rel="noopener">Table Mountain</a> in Cape Town and the <a href="https://www.georgiaaquarium.org/resource-center/stories/enjoy-free-birthday-admission/" rel="noopener">Georgia Aquarium</a> in Atlanta are free on your birthday if you live there.</li></ul>
<p>Checked on January 1, 2027. These offers can stop without notice, so look again the week before.</p>
'''
