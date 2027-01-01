"""What a friend's season pass gets you, winter 2026-27. Read on each pass's or resort's own page, January 1, 2027."""
F = [
    ('Mountain Collective', 'https://mountaincollective.com/friends/', 'Up to 8', '25% off', 'One-day tickets at any of its resorts'),
    ('Sugarbush, with an Ikon or Sugarbush pass', 'https://www.sugarbush.com/friends-and-family-discount-login-new', '10 or 15', 'From $85', 'Two or more days ahead. Later than that, it’s 25% off'),
    ('Big Sky season passes', 'https://www.bigskyresort.com/winter-tickets/passholder-buddy-tickets', '4 or 10', '$139 before tax', 'Any day, with the tram. Gold, Black and Boyne Passport only'),
    ('Copper', 'https://www.coppercolorado.com/tickets-passes/season-passes/copper-season-pass/', '12', '30% off online', '25% off at the window'),
    ('Alta', 'https://www.alta.com/tickets-and-passes/benefits', '10', '25% off', 'All-day tickets. Some cheaper passes don’t have them'),
    ('Mt. Bachelor', 'https://www.mtbachelor.com/tickets-passes/full-pass-perks/', '8', 'Up to 35% off', 'Claim online'),
    ('Jackson Hole Grand Pass', 'https://www.jacksonhole.com/season-pass/grand-pass', '4', '35% off', 'Adult and senior passes'),
    ('Jay Peak', 'https://jaypeakresort.com/skiing-riding/tickets-passes/202627-season-passes', '4 or 6', '40% off', 'Only for people who bought by September 7'),
    ('Loveland', 'https://skiloveland.com/in-resort-benefits/', 'One a day', '$114', 'The regular season price for an adult'),
]
TABLE = '''<h3 id="friends">Other passes with tickets for friends</h3>
<p>A friend with one of these may have tickets for you too, and might not know it.</p>
<table><thead><tr><th scope="col">Their pass</th><th scope="col">How many</th><th scope="col">You pay</th></tr></thead><tbody>''' + ''.join(
    f'<tr><th scope="row"><a href="{u}" rel="noopener">{n}</a></th><td>{c}</td><td><strong>{p}.</strong> {x}.</td></tr>' for n, u, c, p, x in F) + '''</tbody></table>
<p>Read on each pass’s own page on January 1, 2027. Percentages are off the window price. We found no friend tickets on the Indy Pass pages, and Ikon’s Session Pass doesn’t have any.</p>
'''
