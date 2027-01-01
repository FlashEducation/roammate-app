"""Group trip companies by age. Each row was read on the company's own pages on January 1, 2027."""

# name, page, youngest, oldest (99: no limit), ages in words, who comes, rooms
COMPANIES = [
    ('Backroads', 'https://www.backroads.com/why/traveler/couples-friends-solos', 18, 99, 'Any adult', 'Active trips: walking, cycling. About 14 in a group. No separate 30s and 40s trips now', 'They try to pair you. Otherwise you pay for your own'),
    ('Contiki', 'https://www.contiki.com/en-us/travel-interests/solo-travel', 18, 35, '18 to 35', 'Social and fast. Up to 53 in some places', 'They pair you'),
    ('EF Ultimate Break', 'https://www.efultimatebreak.com/about/what-we-do', 18, 35, '18 to 35', 'Social, guided. Over 60% come alone', 'They pair you'),
    ('Explore Worldwide', 'https://www.exploreworldwide.com/experiences/holidays-for-solo-travellers', 18, 99, 'Any adult', 'Culture, walking, cycling. Usually 5 to 16', 'They pair you, or you pay more'),
    ('Flash Pack', 'https://www.flashpack.com/us/group30to49/', 30, 65, '30 to 49, or 50 to 65', '<strong>Made for this.</strong> Nice hotels. About 12 in a group, and 90% come alone', 'They pair you with one person, or you pay more'),
    ('FTLO Travel', 'https://www.ftlotravel.com/faqs', 25, 39, '25 to 39', 'Relaxed sightseeing. 80% come alone', 'They pair you, or you pay more'),
    ('Friendship Travel (UK)', 'https://www.friendshiptravel.com/faqs/', 25, 99, '25 and over. Mostly 40 to 75', 'Beach, city and ski trips for people alone', '<strong>Your own room</strong>'),
    ('G Adventures', 'https://www.gadventures.com/faqs/', 18, 99, 'Any adult. Some trips are only for 18 to 39', 'Many kinds of trip. Up to 15, about 10 on average', 'They pair you, or you pay more'),
    ('Intrepid', 'https://www.intrepidtravel.com/en/solo-travel', 18, 99, 'Any adult. Some trips are only for 18 to 35', 'Local leaders. About 10 in a group, and over half come alone', 'They pair you, or you pay more'),
    ('JoinMyTrip', 'https://www.joinmytrip.com/en/all-trips/group-trips', 18, 49, 'Generally 18 to 49. Mostly 21 to 35', 'Led by another traveler. 3 to 12', 'Shared'),
    ('Just You (UK)', 'https://www.justyou.co.uk/about-us/frequently-asked-questions/', 18, 99, 'Mostly 40s to 60s', 'Guided tours. About 27 in a group, and everyone’s alone', '<strong>Your own room</strong>'),
    ('Much Better Adventures', 'https://www.muchbetteradventures.com/en-us/explore/europe/hiking/', 18, 99, 'Mostly 30s to 50s', '<strong>Good fit if you like the outdoors.</strong> Hiking and kayaking. 75% come alone', 'Usually a shared twin, or a mountain hut'),
    ('One Traveller (UK)', 'https://www.onetraveller.co.uk/faqs', 50, 99, 'Mostly over 50', 'Guided tours. Usually 18 to 25, and everyone’s alone', '<strong>Your own room</strong>'),
    ('Road Scholar', 'https://www.roadscholar.org/practical-information/how-it-works/', 50, 99, 'Usually over 50. The average is 72', 'Learning trips', 'They pair you, or you pay more'),
    ('Topdeck', 'https://www.topdeck.travel/resources/faqs', 18, 35, '18 to 35', 'Social. Up to 18, and over 70% come alone', 'Often several to a room'),
    ('Trafalgar', 'https://www.trafalgar.com/en-us/ways-to-go/solo-travel', 18, 99, 'All ages', 'Classic coach tours. Up to 52 in the US and Canada', 'They pair you on many trips, or you pay more'),
    ('TruTravels', 'https://www.trutravels.com/support/get-help', 18, 45, '18 to 45. Mostly under 35', 'Backpacking style. 10 to 20', 'They pair you'),
    ('Under30Experiences', 'https://under30experiences.com/faq', 21, 35, 'Mostly 21 to 35', 'Small adventure trips. Over 70% come alone', 'They pair you, or you pay more'),
    ('WeRoad', 'https://www.weroad.com/', 18, 53, '18 to 53. The average is 27 to 41', 'Social. About 11 in a group, and 95% come alone. Over 35? Pick “Mixed ages”', 'Shared, usually 2 to 4'),
]
COUNT = len(COMPANIES)

TABLE = '''<form class="tool" id="agebox" aria-label="Companies for your age"><label for="age">How old are you?</label><input id="age" type="number" min="18" max="99" inputmode="numeric" value="38"><label class="tick"><input type="checkbox" id="own"> Only companies that give you your own room</label><p id="agesaid" role="status" style="margin:8px 0 0"></p></form>
<table id="ages"><thead><tr><th scope="col">Company and ages</th><th scope="col">What it’s like</th><th scope="col">Rooms</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-a="{lo}" data-z="{hi}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{ages}</span></th><td>{like}</td><td>{room}</td></tr>' for n, u, lo, hi, ages, like, room in COMPANIES) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),rows=[...document.querySelectorAll('#ages tbody tr')];
const show=()=>{const a=Math.floor(+$('age').value);if(a&&a<18){rows.forEach(r=>r.hidden=true);$('agesaid').textContent='These trips are for people of 18 and over.';return}
 let n=0;rows.forEach(r=>{const on=(!a||(a>=+r.dataset.a&&a<=+r.dataset.z))&&(!$('own').checked||r.cells[2].textContent==='Your own room');r.hidden=!on;n+=on});
 $('agesaid').textContent=!n?'None on our list. Try without the own room box.':n+(n===1?' company takes':' companies take')+(a?' people of '+a:' you')+'. Look at who mostly comes, not only at the limit.'};
$('agebox').oninput=show;$('agebox').onsubmit=e=>e.preventDefault();show();
}
</script>'''
