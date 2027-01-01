"""Solo travel figures. One table makes both the lists and the copy tool, so they can't disagree.
Only figures read on the publisher's own page (SiteMinder: its press release). Each was checked December 31, 2026 or January 1, 2027.
ABTA publishes its next survey around October 2027 and its trends report around December: update the first rows then."""
import html, json

ABTA = ('ABTA, Travel Trends for 2027', 'https://www.abta.com/sites/default/files/media/document/uploads/Travel%20Trends%20for%202027%20FINAL.pdf')
MC = ('Morning Consult, May 2025', 'https://pro.morningconsult.com/analysis/solo-leisure-travel-research')
SM = ('SiteMinder, Changing Traveller Report 2027', 'https://www.hospitalitynet.org/news/4135378/siteminder-worlds-largest-research-on-hotel-guests-reveals-a-more-purposeful-traveller-in-2027')
HW = ('Hostelworld, State of Solo Travel 2026', 'https://www.hostelworld.com/state-of-solo-travel')
OP = ('Opodo, Solo travel trends 2026', 'https://www.opodo.co.uk/our-brand/news/solo-travel-trends-2026/')
WH = ('Which?, March 2023', 'https://www.which.co.uk/policy-and-insight/article/singled-out-which-research-finds-solo-travellers-being-charged-up-to-87-per-cent-more-than-those-holidaying-as-a-pair-apCVD6k5M9cR')
EX = ('Experian, June 2025 survey', 'https://www.experian.com/blogs/ask-experian/survey-financial-stress-of-traveling-with-friends/')
AA = ('AAA and Bread Financial, January 2026', 'https://newsroom.aaa.com/2026/01/aaa-and-bread-financial-survey-76-of-travelers-planning-milestone-trips-in-2026/')

US = ('US National Travel and Tourism Office, 2025 air traveler survey', 'https://www.trade.gov/feature-article/2025-survey-international-air-travelers-results')
JP = ('Japan Tourism Agency, 2025 annual report (in Japanese)', 'https://www.mlit.go.jp/kankocho/content/002020010.pdf')
NS = ('New South Wales visitor profile, 2025', 'https://cdn.sanity.io/files/faycjvmy/production/10ab2860e475f107751afada1dcb3f0ae81564bc.pdf/international-travel-to-NSW-visitor-profile-ye-dec-2025.pdf')
AP = ('AARP, 2025 Travel Trends', 'https://www-pi.aarp.org/content/dam/aarp/research/topics/social-leisure/travel/2025-travel-trends.doi.10.26419-2fres.00882.001.pdf')
HI = ('Hilton, 2027 Trends Report', 'https://stories.hilton.com/uploads/2026/09/Hiltons-2027-Trends-Report-Main-Fact-Sheet.pdf')
ED = ('eDreams, Solo travel 2026', 'https://www.edreams.net/our-brand/news/solo-travel-americans-2026/')
SF = ('Solo Female Travelers Club, 2026 survey', 'https://www.solofemaletravelers.club/?p=29215')
CI = ('CIT Bank and The Harris Poll, June 2026', 'https://newsroom.firstcitizens.com/2026-06-23-82-of-Group-Travelers-Will-Pay-a-Peace-Tax-to-Avoid-Money-Arguments,-CIT-Bank-Survey-Finds')

FACTS = {
    'How many people travel alone': [
        ('21% of UK holidaymakers took a holiday by themselves in the year to July 2026, up from 19% in 2025 and 17% in 2024.', ABTA),
        ('One in three US adults took at least one solo leisure trip in the five years to February 2025.', MC),
        ('23.6% of US travelers said they planned to travel solo in 2027, up from 14.4% a year earlier.', SM),
        ('Across 14 countries, 16.1% of travelers planned to go solo in 2027, up from 13.8%.', SM)],
    'Official visitor counts': [
        ('58.6% of visitors who flew to the US from overseas in 2025 traveled alone. That includes work trips and family visits, and leaves out Canada and Mexico.', US),
        ('23.1% of foreign visitors to Japan in 2025 came alone. Among people on vacation, it was 18.4%.', JP),
        ('53% of international visitors to New South Wales, the Australian state with Sydney in it, traveled alone in 2025. That includes people who came to study or work.', NS)],
    'Who they are': [
        ('24% of male and 18% of female UK holidaymakers took a solo trip in the year to July 2026. The men’s figure didn’t change; the women’s rose three points.', ABTA),
        ('8% of UK solo holidaymakers also went on an organized tour, compared with 5% of people who traveled with others.', ABTA),
        ('In Hostelworld’s 2026 survey of solo travelers, 65.8% were aged 18 to 30 and 59.3% were women.', HW),
        ('15% of US travelers aged 70 and over expected to take a solo international trip in 2025, up from 8% a year earlier.', AP),
        ('31% of people planning a trip, across 14 countries, have traveled solo to meet up with people they know.', HI)],
    'Why they go alone, and what worries them': [
        ('50.5% of solo travelers in Hostelworld’s 2026 survey go alone so they don’t have to wait for other people’s schedules.', HW),
        ('37.3% of solo travelers in Hostelworld’s 2026 survey go alone to meet new people.', HW),
        ('30% of people in the UK gave “friends or family are not available” as a reason to travel alone.', OP),
        ('38% of Americans say they travel alone because friends or family aren’t available. Among Gen Z it’s 44%.', ED),
        ('58% of women who travel solo say they do it because they have nobody to go with.', SF),
        ('54% of US adults put the freedom to change plans among the top three advantages of traveling alone.', MC),
        ('60% of US women put physical safety among the top three drawbacks of traveling alone, compared with 39% of men.', MC),
        ('16% of women who travel solo have feared for their safety on a solo trip in the past 12 months.', SF)],
    'What it costs to go alone': [
        ('Solo travelers paid 47% more per person than couples for Tui package holidays: £1,147 against £781 on average, in prices collected in October 2022.', WH),
        ('Solo travelers paid 36% more per person than couples with Jet2holidays: £1,320 against £970 on average, in prices collected in October 2022.', WH)],
    'And going with other people': [
        ('59% of US travelers say they’ve had tension or an argument with a travel partner.', AA),
        ('One in five Gen Z and millennial travelers who go away with friends has ended a friendship over a money issue.', EX),
        ('Only one in four US travelers who go away with friends says the group sets a budget before the trip.', EX),
        ('54% of US adults have taken a group trip in the past five years with friends or family they don’t live with.', CI),
        ('45% of Americans who take group trips have had a money conflict or an awkward money moment on one. Among Gen Z it’s 72%.', CI),
        ('61% of Americans who take group trips have gone over their budget because of social pressure.', CI),
        ('59% of US group travelers who went to a wedding or a bachelor or bachelorette party in the past five years spent more than $1,000 on travel for them.', CI)],
}
COUNT = sum(map(len, FACTS.values()))

LISTS = ''.join(f'<h2>{h}</h2>\n<ul>' + ''.join(f'<li>{t} <a href="{s[1]}" rel="noopener">{s[0]}</a></li>' for t, s in rows) + '</ul>\n' + ('@AGES@' if h == 'Who they are' else '') for h, rows in FACTS.items())
AGES = '''<p>UK holidaymakers who took a solo trip, by age, from the same ABTA report:</p>
<table><thead><tr><th scope="col">Age</th><th scope="col">2024</th><th scope="col">2025</th><th scope="col">2026</th></tr></thead><tbody>''' + ''.join(f'<tr><th scope="row">{r[0]}</th>' + ''.join(f'<td>{x}%</td>' for x in r[1:]) + '</tr>' for r in [('18 to 24', 25, 20, 32), ('25 to 34', 19, 23, 27), ('35 to 44', 15, 20, 24), ('45 to 54', 16, 16, 14), ('55 to 64', 13, 19, 18), ('65 and over', 18, 16, 17)]) + '</tbody></table>\n'
LISTS = LISTS.replace('@AGES@', AGES)

TOOL = '''<form class="tool" id="tool" aria-label="Copy a figure with its source">
 <label for="fact">Pick a figure</label><select id="fact">''' + ''.join(f'<optgroup label="{html.escape(h)}">' + ''.join(f'<option>{html.escape(t)}</option>' for t, _ in rows) + '</optgroup>' for h, rows in FACTS.items()) + '''</select>
 <blockquote id="post"></blockquote>
 <p class="acts"><button type="submit" class="btn dark">Copy it with the source</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),S=''' + json.dumps([list(s) for rows in FACTS.values() for _, s in rows], ensure_ascii=False) + ''';
const text=()=>$('fact').value+' Source: '+S[$('fact').selectedIndex].join(', ');
const show=()=>{$('said').textContent='';$('post').textContent=text()};
$('tool').oninput=show;
$('tool').onsubmit=async e=>{e.preventDefault();try{await navigator.clipboard.writeText(text());$('said').textContent='Copied.'}catch{$('said').textContent='Select the text above to copy it.'}};
show();
}
</script>'''

STATS = dict(day='2026-12-31', group='Going solo, going together',
  next=['group-trips-for-solo-travelers', 'single-supplement', 'first-solo-trip', 'find-a-travel-buddy'],
  mention={
   'first-solo-trip': 'You won’t be the only one. Here’s <a href="../solo-travel-statistics/">how many people travel alone</a>.',
   'single-supplement': 'Which? found solo travelers paying 47% more per person with one big company. See <a href="../solo-travel-statistics/">the figures on solo travel</a>.',
   'solo-travel-tips': 'Curious how many others do this? See <a href="../solo-travel-statistics/">solo travel in numbers</a>.',
   'how-to-travel-with-friends': '59% of US travelers say they’ve had tension or an argument with a travel partner. That and more in <a href="../solo-travel-statistics/">solo travel in numbers</a>.'},
  guide=('solo-travel-statistics', f'{COUNT} Solo Travel Statistics for 2026 and 2027, With Sources', 'Solo travel statistics',
 'How many people travel alone, who they are and what it costs, each with its source.',
 'How many people travel alone in 2026? 21% of UK holidaymakers and one in three US adults. Solo travel figures by age, reason and cost, each linked to its source.',
 'train', f'''
<p class="lead">About one in five UK holidaymakers now takes a trip alone, and the share has gone up every year since 2022. Here are {COUNT} figures on solo travel. We read each one at its source, and left out the ones we couldn’t trace.</p>
''' + TOOL + '\n' + LISTS + '''<h2>Who was asked</h2>
<p>These surveys asked different people different questions, so don’t add them up or compare one with another.</p>
<ul><li><strong>ABTA</strong> is the UK travel trade body. It <a href="https://www.abta.com/sites/default/files/media/document/uploads/Holiday%20Habits%202026-27.pdf" rel="noopener">asked 2,082 UK adults</a>, chosen to match the population, from July 21 to August 6, 2026. The solo figures count only people who’d had a holiday in the past 12 months.</li>
<li><strong>Morning Consult</strong> asked 4,424 US adults on February 20 and 21, 2025.</li>
<li><strong>SiteMinder</strong> sells hotel software. It asked more than 12,000 travelers in 14 countries about their plans. Plans aren’t trips. Our link is to its press release.</li>
<li><strong>Hostelworld</strong> sells hostel beds. It asked 3,309 people in 2026. Most already travel alone, though 11.2% hadn’t yet, and they lean young.</li>
<li><strong>Opodo</strong> sells flights and hotels. It asked 9,000 people, 2,000 of them in the UK. It doesn’t say when.</li>
<li><strong>Which?</strong> is a UK consumer group. It didn’t ask people: it compared 13,323 package prices for peak weeks. They’re from October 2022, so today’s prices will differ.</li>
<li><strong>AAA and Bread Financial</strong> asked 1,714 US adults planning to travel in 2026, from December 15 to 17, 2025.</li>
<li><strong>Experian</strong> asked more than 700 US adults who’d been away overnight with friends in the past five years.</li>
<li><strong>The US and Japan</strong> survey foreign visitors at airports and ports. These are all visitors, and in the US figure that means work trips too.</li>
<li><strong>New South Wales</strong> figures are from the state’s own visitor profile for the year to December 2025.</li>
<li><strong>AARP</strong> asked 1,952 US travelers aged 50 and over about their plans for 2025.</li>
<li><strong>Hilton</strong> sells hotel rooms. Morning Consult asked 14,744 adults planning a trip, in 14 countries, from May 18 to June 1, 2026.</li>
<li><strong>eDreams</strong> sells flights and hotels, and belongs to the same company as Opodo. It asked 9,000 people, 2,000 of them in the US. It doesn’t say when.</li>
<li><strong>Solo Female Travelers Club</strong> is a community and sells tours. About 2,000 women who’d traveled solo chose to answer, so they don’t stand for all women.</li>
<li><strong>CIT Bank</strong> had The Harris Poll ask 2,067 US adults, chosen to match the population, from May 14 to 18, 2026.</li></ul>
<h2>Figures to be careful with</h2>
<ul><li><strong>“59% of Americans have traveled solo in five years.”</strong> It’s credited to a 2026 TravelBoom survey of 500 leisure travelers. The public page for that study doesn’t show the number, so we left it out.</li>
<li><strong>“A third of trips in Australia are solo.”</strong> That’s real, from <a href="https://www.tra.gov.au/content/dam/austrade-assets/global/wip/tra/documents/tra-domestic-visitor-profiles-solo-travellers.pdf" rel="noopener">Tourism Research Australia</a>, but it’s from 2019, and 41% of those trips were for work.</li>
<li><strong>Anything about “solo travel” searches.</strong> A record number of searches doesn’t tell you how many people went.</li></ul>
<h2>Using these figures</h2>
<p>Please do. Credit whoever did the research, and link to them. If this page saved you the digging, a link to it helps other people find it. Seen a newer figure, or a mistake? Write to the address on <a href="../privacy.html">our privacy page</a> and we’ll fix it. Last checked January 1, 2027.</p>
<p>Roamsquad is an app for finding people to travel with, so we have an interest here too. That’s why every figure has its source next to it.</p>''',
 [('How many people travel solo?', 'In the UK, 21% of people who took a holiday in the year to July 2026 took one by themselves, according to ABTA. In the US, one in three adults took a solo leisure trip in the five years to February 2025, according to Morning Consult.'),
  ('Is solo travel growing?', 'Yes, in the surveys that repeat the same question. ABTA’s UK figure went from 17% in 2024 to 19% in 2025 and 21% in 2026.'),
  ('What age group travels solo the most?', 'In ABTA’s 2026 survey, people aged 18 to 24: 32% of those who had a holiday took one alone. Next came 25 to 34, at 27%.'),
  ('Do more men or women travel alone?', 'It depends who’s asked. In the UK, 24% of men and 18% of women who had a holiday took a solo one. Among the solo travelers Hostelworld surveyed, 59.3% were women.')],
 ('Friends not free? Someone else is.', 'Find a travel buddy free')))
