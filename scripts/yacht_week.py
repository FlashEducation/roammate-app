"""The Yacht Week guide. Facts are from Yacht Week's own site and help centre, January 1, 2027.
Its pages disagree in places (deposit, number of islands, where solo spots are sold), so recheck before changing a figure."""

from post import post

WRITER = post('Croatia, on The Yacht Week', 'June 12 to 19', 'a week', 'swimming off the back of the boat, island dinners, two big nights out', 'a party every single night')
for old, new in (
    ('<option>own rooms</option><option>hostel dorms</option><option>separate beds in a shared room</option><option>camping</option>',
     '<option>happy to share a cabin</option><option>each in our own cabin</option><option>filling a whole boat together</option>'),
    ('<option>a small group</option>', '<option>a small group</option><option>enough people to fill a boat</option>'),
):
    assert old in WRITER, 'the post tool changed'
    WRITER = WRITER.replace(old, new)

W, H = 'https://www.theyachtweek.com/', 'https://help.yachtweek.com/en/articles/'

YACHT_WEEK = dict(day='2027-01-01', group='Company for one kind of trip',
  next=['cruise-buddy', 'festival-buddy', 'travel-buddy-for-greece', 'travel-buddy-safety'],
  mention={
   'cruise-buddy': 'Want a sailing boat with ten people on it, not a ship with thousands? Here’s <a href="../yacht-week-solo/">how to do Yacht Week solo</a>.',
   'festival-buddy': 'Rather have the festival at sea? See <a href="../yacht-week-solo/">Yacht Week’s 2027 dates, and how to find a crew</a>.',
   'travel-buddy-for-greece': 'Thinking of sailing with a crowd? Yacht Week runs from Athens in July and August. Here’s <a href="../yacht-week-solo/">how to join alone</a>.',
   'group-trips-for-solo-travelers': 'Is a week on a sailing boat more your thing? Compare the <a href="../yacht-week-solo/">ways to join Yacht Week alone</a>.'},
  guide=('yacht-week-solo', 'Yacht Week Solo in 2027: Find a Crew, Dates and Prices', 'Yacht Week solo: how to find a crew',
 'Share a cabin, book your own, or fill a boat. With 2027 dates and prices.',
 'Want to do Yacht Week but have no crew? How solo spots and cabins work, 2027 dates and prices for Croatia, Greece and Sicily, and how to find people to sail with.',
 'boat', f'''
<p class="lead">You want the week in Croatia. Your friends want to “see how the summer looks”. You can go without them: The Yacht Week sells places to people on their own, or you can find a crew and share a whole boat.</p>
<h2>Three ways to go without a crew</h2>
<table><thead><tr><th scope="col">How</th><th scope="col">What you get</th><th scope="col">Good for</th></tr></thead><tbody>
<tr><td><a href="{W}solo" rel="noopener">Solo spot</a></td><td>Half of a double cabin. You share the bed with another solo guest of the same gender, and Yacht Week picks who</td><td>The cheapest way to go alone</td></tr>
<tr><td><a href="{W}how-it-works/cabins" rel="noopener">A whole cabin</a></td><td>Your own door. The cabin costs the same for one person or two</td><td>Light sleepers, or two friends</td></tr>
<tr><td><a href="{W}how-it-works/yachts" rel="noopener">A whole yacht</a></td><td>A boat for about 8 to 10 people, with a skipper. You choose who comes</td><td>Anyone who can find a crew</td></tr>
</tbody></table>
<p>Yes, a solo spot really is <strong>one shared double bed</strong>. You can’t choose your cabinmate, and you find out who it is about two weeks before. If that’s a no, bring somebody you’ve already met and book a cabin for two.</p>
<h2>Write your post and find a crew</h2>
<p>Change anything, then copy it to wherever you’re asking: a group chat, a sailing group or <a href="../">Roamsquad</a>.</p>{WRITER}
<h2 id="dates">Yacht Week 2027 dates and prices</h2>
<p>Each trip is seven nights, Saturday to Saturday. These are the lowest prices per person we saw on each route’s page. Your week and your boat change the price.</p>
<table><thead><tr><th scope="col">Route</th><th scope="col">2027 season</th><th scope="col">From</th><th scope="col">Where you sail</th></tr></thead><tbody>
<tr><td><a href="{W}croatia-original" rel="noopener">Croatia</a></td><td>May 29 to August 21</td><td>€623</td><td>Trogir, Brač, Hvar and Vis</td></tr>
<tr><td><a href="{W}sicily-original" rel="noopener">Sicily</a></td><td>June 5 to 26</td><td>€845</td><td>Portorosa and the Aeolian Islands</td></tr>
<tr><td><a href="{W}greece-original" rel="noopener">Greece</a></td><td>July 3 to August 21</td><td>€799</td><td>Athens, Poros, Hydra and Ermioni</td></tr>
<tr><td><a href="{W}hip-hop-rnb-week" rel="noopener">Hip Hop &amp; R&amp;B Week, Croatia</a></td><td>June 26 to July 3</td><td>€790</td><td>From Trogir</td></tr>
</tbody></table>
<p>The company also lists <a href="{W}destination-guide" rel="noopener">Tahiti in April, Mallorca in September, Mexico in October and Thailand in December</a>. In Croatia, the first week is the cheapest, and the week of July 31 costs the most (from €968).</p>
<p>Going alone costs more than those prices. Solo spots start at about €900 on the simplest boat, and at €1,550 to €2,300 on the nicer ones. The help centre says they’re only sold in <a href="{H}13620182-cabin-sharing-options-when-booking-a-cabin-as-a-solo-traveller" rel="noopener">Greece and Croatia for now</a>, so ask before you plan on Sicily.</p>
<p>We read these on Yacht Week’s own site on January 1, 2027. We don’t earn anything from the links, and Roamsquad has no connection with The Yacht Week. Prices change, so check your week.</p>
<h2>What the price leaves out</h2>
<p>Your place on the boat, the skipper, the events, and sheets and towels are included. <a href="{H}17756560-what-s-included-and-what-s-extra" rel="noopener">These aren’t</a>:</p>
<ul><li><strong>Flights and airport transfers.</strong></li><li><strong>The kitty.</strong> The skipper collects cash from everyone on day one for fuel, water and port fees. Ask how much before you go.</li><li><strong>Food, on some bookings.</strong> Most cabins come with a host, six breakfasts, six lunches and two dinners. The Classic Monohull and whole yachts don’t, so your crew shops and cooks.</li><li><strong>Eating and drinking ashore.</strong> In Hvar in August, this is the big one.</li><li><strong>Dinners for the skipper and host, and tips.</strong></li><li><strong>A refundable deposit</strong> against damage.</li></ul>
<p>Sharing a boat? Put the groceries and the kitty in the <a href="../split-trip-costs/">trip cost splitter</a>, so nobody has to do sums on the last morning.</p>
<h2>Where to find a crew</h2>
<ul><li><strong>Yacht Week’s <a href="{W}crew-finder" rel="noopener">Crew Finder</a>.</strong> It’s made for solo travelers, pairs and small groups who want to fill a boat. Start here, because everybody on it wants the same trip.</li><li><strong>People with half a crew.</strong> Six friends with an eight-person boat want two more by Friday. Search TikTok and Instagram for “Yacht Week 2027 crew”.</li><li><strong>Friends of friends.</strong> One message, with the week and the price in it.</li><li><strong>A travel buddy app.</strong> Post the route, the week and how many places you have.</li></ul>
<h2>Ask before you share a boat</h2>
<ol><li><strong>How many nights out?</strong> Some people want all seven. Some want two and a swim.</li><li><strong>What’s your real budget?</strong> Include the kitty, the food and the beach clubs.</li><li><strong>Who’s sharing which bed?</strong> Cabins are small and the walls are thin. Settle it before you pay.</li><li><strong>Who cooks and cleans?</strong></li><li><strong>How do you feel about drinking and drugs on board?</strong> Be plain about it.</li><li><strong>Do you get seasick?</strong></li><li><strong>When will you pay?</strong> A crew is real when the deposits are in.</li></ol>
<p>Have a video call with everyone before any money moves. Our <a href="../travel-compatibility-quiz/">travel compatibility quiz</a> gives you something to talk about, and the <a href="../travel-buddy-safety/">safety checklist</a> covers the rest.</p>
<h2>Paying, and what happens if somebody drops out</h2>
<ul><li><strong>The payment plan</strong> is <a href="{H}15362910-what-are-the-payment-options-available" rel="noopener">10% when you book, 40% within 30 days, and the rest 90 days before</a>. You normally don’t get the 10% back.</li><li><strong>If one of two people in a cabin cancels,</strong> <a href="{H}16800227-if-you-have-a-cabin-booking" rel="noopener">there’s no refund for that person</a>. They can find a replacement up to two weeks before, and the two of them settle the money privately.</li><li><strong>Pay through Yacht Week,</strong> or with a booking you can see. Don’t send a stranger a bank transfer for “the last place on our boat”.</li><li><strong>Get travel insurance</strong> on the day you book, and check that it covers sailing and canceling.</li></ul>
<h2>Is it for you?</h2>
<p>The company says you have to be at least 20 in the year you travel. The average guest is 27, and ages run into the late 30s and beyond. It isn’t a singles trip: your boat could have couples and groups of friends on it. Early June is cheaper than August. If you’d rather sleep than dance, take a quieter week, or look at <a href="../group-trips-for-solo-travelers/">other group trips for solo travelers</a>.</p>''',
 [('Can you go on Yacht Week alone?', 'Yes. You can book a solo spot, which is half of a double cabin shared with another solo guest of the same gender, or pay for a whole cabin to yourself.'),
  ('Do you have to share a bed on Yacht Week?', 'On a solo spot, yes. Two solo guests of the same gender share one double bed, and Yacht Week chooses the pairs. Book a whole cabin if you want the bed to yourself.'),
  ('How much does Yacht Week cost in 2027?', 'Croatia starts at €623 per person, Greece at €799 and Sicily at €845. Solo spots start at about €900. Flights, the kitty for fuel and port fees, and most meals out are extra.'),
  ('When is Yacht Week Croatia in 2027?', 'Weeks run from May 29 to August 21, 2027, Saturday to Saturday.'),
  ('What age is Yacht Week for?', 'You have to be at least 20 in the year you travel. The company says the average guest is 27, and ages run from 20 to the late 30s and beyond.'),
  ('How many people are on a Yacht Week boat?', 'Usually 8 to 10 guests, plus a skipper and sometimes a host.')],
 ('Got the week but not the crew? Post it and find people to sail with.', 'Find a crew free')))
