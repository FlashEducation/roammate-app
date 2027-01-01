"""Sports weekends of 2027, from each event's own page on January 1, 2027. Tags: f free to watch, c camping, s seats for groups. Not published or couldn't open: MLB All-Star Game, Field of Dreams game, Great American Beer Festival."""
S = [
    ('Six Nations rugby', 'Dublin, Edinburgh, Cardiff, London, Paris and Rome', 'Feb 5 to Mar 13', '03-13', '02', '', 'No games the weekend of February 27', 'https://www.sixnationsrugby.com/en/news/1206461/2027-guinness-mens-six-nations-fixtures-schedule-confirmed'),
    ('Phoenix Open golf', 'Scottsdale', 'Feb 8 to 14', '02-14', '02', 'f', 'Free on Monday and Tuesday. Then $75, or $125 on Friday and Saturday, plus fees', 'https://wmphoenixopen.com/featured/2027-general-admission-tickets-now-on-sale/'),
    ('Super Bowl', 'Los Angeles', 'Feb 14', '02-14', '02', '', 'Official packages start at $7,350 each. A house and a big TV are cheaper', 'https://onlocationexp.com/nfl/super-bowl-tickets'),
    ('Spring training', 'Phoenix area and Florida', 'Feb 19 to Mar 23', '03-23', '02', '', 'Baseball’s lockout could change this. Don’t book what you can’t cancel', 'https://cactusleague.com/schedule.php'),
    ('NBA All-Star weekend', 'Phoenix', 'Feb 19 to 21', '02-21', '02', '', 'Tickets for the fan events are on sale', 'https://www.nba.com/news/2027-nba-all-star-tickets-sale'),
    ('Outdoor hockey, Stars and Golden Knights', 'Arlington, Texas', 'Feb 20', '02-20', '02', '', 'First come, first served', 'https://www.nhl.com/events/nhl-stadium-series/2026-27/faq'),
    ('Daytona 500', 'Daytona Beach', 'Feb 21', '02-21', '02', 'c', 'You can camp from February 13', 'https://www.daytonainternationalspeedway.com/camping/'),
    ('Cheltenham Festival', 'Cheltenham, England', 'Mar 16 to 19', '03-19', '02', 's', 'Horse racing, midweek. Six or more of you save 10%', 'https://www.thejockeyclub.co.uk/cheltenham-festival/book-now/'),
    ('March Madness, first weekend', 'Pittsburgh, Omaha, Fort Worth and Spokane, then Charlotte, Minneapolis, Louisville and Sacramento', 'Mar 18 to 21', '03-21', '02', '', 'The first four play Thursday and Saturday, the others Friday and Sunday', 'https://www.ncaa.com/news/basketball-men/article/2026-05-07/2027-march-madness-mens-ncaa-tournament-schedule-dates'),
    ('Final Four', 'Detroit', 'Apr 3 and 5', '04-05', '04', '', 'Some of the fan events are free', 'https://www.ncaa.com/mens-final-four/events'),
    ('The Masters', 'Augusta', 'Apr 5 to 11', '04-11', '04', '', 'Sold out. Enter the 2028 draw from June 1 to 20', 'https://www.masters.com/ticketing'),
    ('MotoGP', 'Austin', 'Apr 23 to 25', '04-25', '04', 'c', 'Camping is planned, and sold apart from race tickets', 'https://circuitoftheamericas.com/event/motogp/'),
    ('Talladega', 'Alabama', 'Apr 24 and 25', '04-25', '04', 'c', 'Back again October 29 to 31', 'https://www.talladegasuperspeedway.com/schedule/'),
    ('NFL Draft', 'Washington, DC', 'Apr 29 to May 1', '05-01', '04', 'f', 'Free, on the National Mall', 'https://www.nfl.com/news/nfl-announces-dates-for-2027-draft-in-washington-d-c'),
    ('Kentucky Derby', 'Louisville', 'Apr 30 and May 1', '05-01', '04', '', 'From $166 for both days, standing. Seats cost a lot more', 'https://www.kentuckyderby.com/tickets/'),
    ('Formula 1', 'Miami', 'Apr 30 to May 2', '05-02', '04', '', 'The same weekend as the Derby and the draft', 'https://f1miamigp.com/tickets/'),
    ('Preakness Stakes', 'Baltimore', 'May 22 and 23', '05-23', '04', '', 'The race is on Sunday this year. From $148 for both days', 'https://www.preakness.com/tickets'),
    ('Indy 500', 'Indianapolis', 'May 30', '05-30', '04', 'c', '$55 without a seat, $70 on the day. Most camping has sold out', 'https://www.indianapolismotorspeedway.com/events/indy500/buy-tickets/ticket-prices-general-admission'),
    ('Coca-Cola 600', 'Charlotte', 'May 30', '05-30', '04', 'cs', 'Group packages, and tent sites on sale', 'https://www.charlottemotorspeedway.com/events/groups/'),
    ('Isle of Man TT', 'Isle of Man', 'May 31 to Jun 12', '06-12', '06', 'fc', 'Free from the roadside. Book the boat 9 to 12 months ahead', 'https://www.iomttraces.com/racing/how-the-tt-works/complete-beginners-guide/'),
    ('Belmont Stakes', 'Belmont Park, New York', 'Jun 5', '06-05', '06', '', 'From $50 plus fees, in the infield', 'https://www.nyra.com/belmont-stakes/tickets/general-admission/'),
    ('Le Mans, 24 hours', 'Le Mans, France', 'Jun 12 and 13', '06-13', '06', 'c', '€112 for the race. Tent pitches from €88, June 7 to 13', 'https://www.24h-lemans.com/en/tickets'),
    ('US Open golf', 'Pebble Beach', 'Jun 17 to 20', '06-20', '06', 's', 'There’s a form for groups', 'https://www.usopen.com/2027/tickets.html'),
    ('College World Series', 'Omaha', 'Jun 18 to 28', '06-28', '06', '', 'Single games go on sale April 20 at 10 am Central. No group tickets this year', 'https://cwsomaha.com/sports/2023/3/13/single-game-tickets.aspx'),
    ('The Open golf', 'St Andrews, Scotland', 'Jul 11 to 18', '07-18', '06', 'c', 'The draw has closed. Packages with a campsite are left', 'https://www.theopen.com/tickets-and-hospitality/2027'),
    ('Football Hall of Fame weekend', 'Canton, Ohio', 'Aug 5 to 8', '08-08', '06', '', 'The game is Thursday, the ceremony Saturday. Separate tickets', 'https://www.profootballhof.com/enshrinement'),
    ('Sturgis motorcycle rally', 'South Dakota', 'Aug 6 to 15', '08-15', '06', 'c', 'Campgrounds sell their own passes', 'https://sturgismotorcyclerally.com/dates/'),
    ('Bristol Night Race', 'Bristol, Tennessee', 'Aug 14', '08-14', '06', 'cs', 'It’s in August this year', 'https://www.bristolmotorspeedway.com/events/bass-pro-shops-night-race/'),
    ('Ryder Cup', 'Limerick, Ireland', 'Sep 13 to 19', '09-19', '09', '', 'Normal tickets have sold out. Only packages are left', 'https://www.rydercup.com/news-media/general-admission-tickets-sold-out-for-the-2027-ryder-cup'),
    ('Oktoberfest', 'Munich', 'Sep 18 to Oct 3', '10-03', '09', 'fs', 'Not a sport, we know. Free to get in. Tables seat 8 to 10, and booking opens by April or May', 'https://www.oktoberfest.de/en/tents/reservations-oktoberfest/booking-oktoberfest-book-table-oktoberfest'),
    ('Rugby World Cup', 'Seven cities in Australia', 'Oct 1 to Nov 13', '11-13', '09', '', 'From A$40', 'https://www.rugbyworldcup.com/2027/en/news/1046885/purchasing-tickets-for-mens-rugby-world-cup-2027-visa-sale'),
    ('Texas and Oklahoma, Red River', 'Dallas', 'Oct 9', '10-09', '09', '', 'At the Cotton Bowl. No start time yet', 'https://texaslonghorns.com/news/2026/12/16/footballs-2027-schedule-announced'),
    ('Formula 1', 'Austin', 'Oct 22 to 24', '10-24', '09', 'c', 'Camping is planned, and sold apart from race tickets', 'https://circuitoftheamericas.com/event/f1/tickets/'),
    ('Breeders’ Cup', 'Belmont Park, New York', 'Oct 29 and 30', '10-30', '09', '', 'Not on sale yet', 'https://www.nyra.com/belmont/bc27/'),
    ('Formula 1', 'Las Vegas', 'Nov 18 to 20', '11-20', '09', '', 'Check room prices before you buy a ticket', 'https://www.formula1.com/en/racing/2027'),
    ('Army-Navy game', 'Philadelphia', 'Dec 4', '12-04', '09', '', 'Moved from December 11, so older lists are wrong', 'https://navysports.com/news/2026/11/9/football-2027-army-navy-game-presented-by-usaa-moved-to-dec-4.aspx'),
]
COUNT = len(S)
TABLE = f'''<h2>{COUNT} big sports weekends in 2027</h2>
<p>The easiest way to fix a date is to let somebody else fix it for you. Pick a weekend, and the trip plans itself around it.</p>
''' + '''<form class="tool" id="gamebox" aria-label="Sports weekends in 2027"><label for="gamewhen">When?</label><select id="gamewhen"><option value="">Any time</option><option value="02">February and March</option><option value="04">April and May</option><option value="06">June to August</option><option value="09">September to December</option></select><label for="gamekind" style="display:block;margin-top:14px">What matters?</label><select id="gamekind"><option value="">Show them all</option><option value="f">Free to watch, at least some days</option><option value="c">We can camp</option><option value="s">Made for groups</option></select><p id="gamesaid" role="status" style="margin:12px 0 0"></p></form>
<table id="gamet"><thead><tr><th scope="col">What</th><th scope="col">When</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-e="2027-{e}" data-w="{w}" data-k="{k}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{c}</span></th><td>{d}</td><td>{t}.</td></tr>' for n, c, d, e, w, k, t, u in S) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),R=[...document.querySelectorAll('#gamet tbody tr')],d=new Date(),now=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
const show=()=>{const w=$('gamewhen').value,k=$('gamekind').value;let n=0;R.forEach(r=>{r.hidden=r.dataset.e<now||!!w&&r.dataset.w!==w||!!k&&!r.dataset.k.includes(k);n+=!r.hidden});$('gamesaid').textContent=n?n+(n===1?' weekend':' weekends')+' still to come.':'Nothing left that fits. Try another time of year.'};
$('gamebox').oninput=show;$('gamebox').onsubmit=e=>e.preventDefault();show();
}
</script>
<p>Dates and prices from each event’s own site on January 1, 2027. Book rooms you can cancel until you’ve got the tickets.</p>
'''
