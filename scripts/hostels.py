"""Hostel chains: what's in a dorm, and what's on for people who come alone. Read on each chain's own pages, January 1, 2027."""
CHAINS = [
    ('a&amp;o', 'https://www.aohostels.com/en/services/faq/', '46 in Europe', 'Rent a towel. Ask about sheets', 'Women’s dorms. 18 and over in dorms'),
    ('Clink', 'https://www.clinkhostels.com/faq/', 'Amsterdam, Dublin, London', 'Sheets included. Rent a towel. Bring a padlock', 'Free events each week. Women’s dorms at some'),
    ('HI USA', 'https://www.hiusa.org/new-to-hostels', '14 in the US', '<strong>Sheets and towel included.</strong> Bring a padlock', '<strong>Free events and tours.</strong> Women’s dorms. No upper age limit'),
    ('JO&amp;JOE', 'https://www.joandjoe.com/en/destinations/vienna/', '13, mostly in Europe', 'In Vienna: sheets included, towel about €4, free if you book direct', 'Concerts and DJs. 18 and over in dorms'),
    ('Meininger', 'https://www.meininger-hotels.com/en/backpacker-hotels/female-dorms/', '39 in Europe', '<strong>Sheets and towel included.</strong> Bring a padlock', 'Shared kitchen and games. Women’s dorms at some. 18 and over in dorms'),
    ('Onefam', 'https://onefamhostels.com/sants-onefam-hostel-barcelona/', 'About 18 in Europe', 'Sheets included. Rent a towel', '<strong>Dinner together</strong> and a night out every night. Used to be Hostel One'),
    ('Plus Florence', 'https://plushostels.com/frequently-asked-question', 'Florence', '<strong>Sheets and towel included.</strong> Bring a padlock', 'Two pools'),
    ('Safestay', 'https://www.safestay.com/venue/barcelona-gothic/', '37, mostly in Europe and India', 'No towel in dorms. Bring a padlock', 'Women’s dorms in Barcelona and Lisbon'),
    ('St Christopher’s', 'https://www.st-christophers.co.uk/solo-travel/', '16 in Europe', 'Sheets included, and a locker for every bed', '<strong>A bar in each, and events most nights.</strong> It says two in three guests come alone. Women’s dorms in all'),
    ('Viajero', 'https://www.viajerohostels.com/en/frequent-questions', '30 in Latin America and Miami', 'Bring a towel or rent one', 'Free salsa class in Cali, free walking tour in Cartagena'),
    ('Wombat’s', 'https://www.wombats-hostels.com/booking/faq', 'Vienna, Munich, London, Budapest, Leipzig', 'Sheets included. Rent a towel. No sleeping bags', 'A bar in each. Women’s dorms. 18 and over in dorms'),
    ('YHA Australia', 'https://www.yha.com.au/travel-and-tours/traveller-stories/the-solo-travellers-guide-to-australia/', '19 in Australia', 'Ask about a towel', '“5 Minute Friends” meetups. Ask at the desk. Under-18s never share with adults they don’t know'),
]
COUNT = len(CHAINS)
TABLE = f'''<h2>{COUNT} hostel chains: what’s included, and what’s on</h2>
<p>Going alone? The last column matters most. A free dinner does more for you than a nice lobby.</p>
<table><thead><tr><th scope="col">Chain</th><th scope="col">In a dorm</th><th scope="col">If you’re alone</th></tr></thead><tbody>''' + ''.join(
    f'<tr><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{w}</span></th><td>{dorm}</td><td>{solo}</td></tr>' for n, u, w, dorm, solo in CHAINS) + '''</tbody></table>
<p>From the chains’ own sites on January 1, 2027. Hostels in one chain can differ, so check the one you’re booking. We don’t earn anything from these links. Selina’s website now sends you to another company, so be careful with old lists that still recommend it. Under 18? Most chains won’t put you in a shared dorm without an adult, so ask before you book.</p>
'''
