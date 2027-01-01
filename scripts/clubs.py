"""Hiking clubs that let you walk with them before you join. Each club's own pages, January 1, 2027. Adult price for a year."""
NE, SO, MW, WE, UK, CA, AU = 'US: Northeast and Mid-Atlantic', 'US: South', 'US: Midwest', 'US: West', 'UK and Ireland', 'Canada', 'Australia and New Zealand'
ANY = 'Yes'
CLUBS = [
    (NE, 'Allentown Hiking Club', 'https://www.allentownhikingclub.org/', 'Lehigh Valley, Pennsylvania', ANY, '$15', ''),
    (NE, 'Appalachian Mountain Club', 'https://www.outdoors.org/adventures/', 'Maine to Virginia', ANY + ', for almost everything', '$50', 'Thousands of trips a year. Beginners welcome'),
    (NE, 'Capital Hiking Club', 'https://www.capitalhikingclub.org/hikes-schedule', 'Washington, DC', ANY + '. You pay for the bus', 'None', 'Every Saturday, by bus'),
    (NE, 'Green Mountain Club', 'https://greenmountainclub.org/get-involved/learn-and-engage/calendar-of-events/', 'Vermont', ANY, 'Ask', 'Dozens of outings a month'),
    (NE, 'Mountain Club of Maryland', 'https://www.mcomd.org/schedule/', 'Around Baltimore', ANY + ', as a guest', '$20', 'Wednesdays and weekends. Look for “E” for easy'),
    (NE, 'Northern Virginia Hiking Club', 'https://nvhc.com/', 'Virginia, Maryland, DC', 'One month free', '$5', 'Almost every day, all levels'),
    (NE, 'Potomac Appalachian Trail Club', 'https://www.patc.net/hike', 'DC, Virginia, Maryland', ANY, '$50', 'Has an easy group on Wednesdays'),
    (NE, 'Roanoke Appalachian Trail Club', 'https://www.ratc.org/at-hiking/hike-schedule/', 'Roanoke, Virginia', ANY + '. Sign up on Meetup', '$20', 'Free, with gas money for the driver'),
    (NE, 'Sierra Club, Massachusetts', 'https://www.sierraclub.org/massachusetts/about-massachusetts-chapter-outings', 'Massachusetts', ANY, 'Ask', 'Free'),
    (NE, 'York Hiking Club', 'https://www.yorkhikingclub.com/activities/hikes', 'York, Pennsylvania', ANY, '$15', 'Has easy ones of four to six miles'),
    (SO, 'Carolina Mountain Club', 'https://carolinamountainclub.org/find-a-hike/', 'Western North Carolina', 'Welcomes everyone', '$20', 'Over 200 a year. Start with a half day'),
    (SO, 'Georgia Appalachian Trail Club', 'https://georgia-atclub.org/events/', 'North Georgia', 'As a guest on some', '$30', 'About 70 day hikes a year'),
    (SO, 'Lone Star Hiking Trail Club', 'https://lonestartrail.org/content.aspx?page_id=4001&amp;club_id=738078', 'Near Houston, Texas', ANY + ', for most', '$20', ''),
    (SO, 'Smoky Mountains Hiking Club', 'https://smhclub.org/events', 'Knoxville, Tennessee', 'As a visitor', '$30', 'Every week. Look for “New Member Hike”'),
    (SO, 'Tennessee Trails Association', 'https://tennesseetrails.org/events/', 'Tennessee, 11 chapters', ANY + ', for most', '$25', ''),
    (MW, 'Cleveland Hiking Club', 'https://clevelandhikingclub.org/hiking-with-us/hiking-with-us-hike-schedules/', 'Northeast Ohio', ANY + '. Just turn up', '$30', 'Has a gentler list too'),
    (MW, 'Forest Trails Hiking Club', 'https://foresttrailshc.com/', 'Chicago, Illinois', ANY, 'Ask', 'Every Sunday, 10 to 12 miles. Not for beginners'),
    (MW, 'Ice Age Trail Alliance', 'https://www.iceagetrail.org/events/', 'Wisconsin', 'All ages welcome', '$50', 'Some chapters walk every week'),
    (MW, 'Indianapolis Hiking Club', 'https://www.indyhike.org/hikes.shtml', 'Indianapolis, Indiana', ANY + ', free', 'Ask', 'Over 2,000 a year. Some slow and easy. 18 and over'),
    (MW, 'Minnesota Rovers', 'https://mnrovers.org/trips/', 'Twin Cities, Minnesota', ANY + ', for day trips', '$25', 'Some marked “Beginners Welcome”'),
    (WE, 'Arizona Trailblazers', 'https://www.azhikers.org/events.html', 'Phoenix, Arizona', ANY + '. They suggest $5', '$30', ''),
    (WE, 'Chemeketans', 'https://www.chemeketans.org/content.aspx?page_id=4001&amp;club_id=11928', 'Oregon', ANY + '. Try one or two', '$20', ''),
    (WE, 'Colorado Mountain Club', 'https://www.cmc.org/education-adventure/find-trips', 'Colorado', 'Two a year as a guest', '$85', 'You can filter for beginners'),
    (WE, 'Mazamas', 'https://mazamas.org/calendar/', 'Portland, Oregon', ANY + ', free', '$88', 'Street walks on Tuesdays and Thursdays'),
    (WE, 'Mountaineers', 'https://www.mountaineers.org/membership/join-the-mountaineers', 'Washington', 'Two before you join', '$85', ''),
    (WE, 'Obsidians', 'https://obsidians.org/events/', 'Eugene, Oregon', ANY + ', $5 to $8', '$50', 'A free “Get Acquainted” hike most months'),
    (WE, 'Southern Arizona Hiking Club', 'https://gosahc.org/', 'Tucson, Arizona', 'One or two', '$25', 'Every week. Has easy, flat ones'),
    (WE, 'Trails Club of Oregon', 'https://trailsclub.org/activities/calendar/', 'Portland, Oregon', ANY + ', $2 a day', '$50', 'Over 100 a year. Class A is shorter'),
    (WE, 'Wasatch Mountain Club', 'https://www.wasatchmountainclub.org/calendar', 'Salt Lake City, Utah', 'One or two', '$35', 'Has easy hikes'),
    (UK, 'Bogtrotters', 'https://www.bogtrotters.ie/walks-schedule/', 'Dublin', 'Three walks', '€48', 'Sundays. Grade 3 is for new people'),
    (UK, 'Ramblers', 'https://www.ramblers.org.uk/go-walking/group-walks', 'England, Scotland and Wales', 'Three walks', '£47.50', 'Over 500 groups'),
    (CA, 'Bruce Trail Conservancy', 'https://hikes.brucetrail.org/', 'Ontario, nine clubs', ANY + ', for most', 'C$75 a home', 'Several a day. You can filter for easy'),
    (CA, 'Rideau Trail Association', 'https://www.rideautrail.org/information-for-non-members/', 'Ottawa to Kingston, Ontario', 'Special hikes for trying out', 'C$26', ''),
    (AU, 'Canberra Bushwalking Club', 'https://canberrabushwalkingclub.org/whats-on/', 'Canberra', 'Three', 'A$40', 'Has easy walks on Wednesdays'),
    (AU, 'Melbourne Bushwalkers', 'https://mbw.org.au/mbw_activities/MBW_activities_program.php', 'Victoria', 'Three, A$10 each', 'A$45', 'Sundays, with an easy choice'),
    (AU, 'North Shore Tramping Club', 'https://nstc.org.nz/upcoming-tramps', 'Auckland', ANY + ', for day walks', 'NZ$48', 'Sundays. Ask the organizer first'),
    (AU, 'Otago Tramping Club', 'https://www.otmc.co.nz/daytrips.html', 'Dunedin, New Zealand', ANY + ', for day trips', 'Ask', 'Ask the trip leader first'),
    (AU, 'Perth Bushwalkers', 'https://www.perthbushwalkers.asn.au/interested-in-joining/becoming-a-member', 'Western Australia', 'A starter walk, A$10', 'A$45', 'March to November'),
    (AU, 'Tararua Tramping Club', 'https://www.ttc.org.nz/FixtureCard/Current', 'New Zealand', 'Come and try', 'NZ$71', 'Trips every week'),
]
COUNT = len(CLUBS)
TABLE = f'''<h2>{COUNT} hiking clubs you can try before you join</h2>
<p>You don’t need a friend to turn up. Most of these let you come along first, often for free.</p>
<form class="tool" id="clubs" aria-label="Find a hiking club"><label for="region">Where do you live?</label><select id="region"><option value="">Show them all</option>''' + ''.join(f'<option>{r}</option>' for r in (NE, SO, MW, WE, CA, UK, AU)) + '''</select><p id="clubsaid" role="status" style="margin:12px 0 0"></p></form>
<table id="clubt"><thead><tr><th scope="col">Club</th><th scope="col">Can you try it first?</th><th scope="col">A year</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-r="{r}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{a}</span></th><td>{t}.{" " + k + "." if k else ""}</td><td>{p}</td></tr>' for r, n, u, a, t, p, k in CLUBS) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),R=[...document.querySelectorAll('#clubt tbody tr')];
const show=()=>{const v=$('region').value;let n=0;R.forEach(r=>{r.hidden=!!v&&r.dataset.r!==v;n+=!r.hidden});$('clubsaid').textContent=n+(v?' clubs on our list.':' clubs.')};
$('clubs').oninput=show;$('clubs').onsubmit=e=>e.preventDefault();show();
}
</script>
<p>Prices are for one adult, from the clubs’ own sites on January 1, 2027. Some add a fee to join. Tell the leader it’s your first time, and be honest about your pace. No club near you? These lists have more: <a href="https://www.nynjtc.org/member-hiking-clubs/" rel="noopener">New York and New Jersey</a>, <a href="https://www.mountaineering.ie/members/clubview/findclub/" rel="noopener">Ireland</a> and <a href="https://bushwalkingvictoria.org.au/upcoming-club-walks/" rel="noopener">Victoria</a>. Run one we’ve missed? Write to the address on <a href="../privacy.html">our privacy page</a>.</p>
'''
