"""Things a visitor can join alone. Each organization's own site, January 1, 2027. Left out: parkrun (its site wouldn't open for us), EatWith, InterNations, Paris Greeters (couldn't confirm the details)."""
A, B = 'now', 'ahead'
GO = [
    (A, 'Mundo Lingo', 'https://mundolingo.org/cities', '25 cities', 'Free', 'A weekly evening in a bar or café. Stickers on your shirt show what you speak. No sign-up'),
    (A, 'Silent Book Club', 'https://silentbook.club/', '75 countries', 'Free', 'Read your own book together, then chat if you like. Good if small talk tires you out'),
    (A, 'November Project', 'https://november-project.com/locations/', 'Mostly US and Canada', 'Free', 'An early group workout. No sign-up, just turn up'),
    (A, 'Hash House Harriers', 'http://gotothehash.net', 'Worldwide', 'About $3', 'A slow run or walk, then the pub. Expect drinking and rude jokes'),
    (A, 'InstaGreeter', 'https://www.chicagogreeter.com/visit', 'Chicago', 'Free', 'An hour’s walk with a local. Friday to Sunday, 11:30 and 1:30, from the Chicago Cultural Center'),
    (A, 'Critical Mass', 'https://www.sfcriticalmass.org/', 'Cities worldwide', 'Free', 'A big slow bike ride on the last Friday of the month. Nobody’s in charge, so check your city’s date'),
    (A, 'Pari Roller', 'https://pari-roller.com/la-balade-du-vendredi/infos-pratiques/', 'Paris', 'Free', 'Friday night on skates, bikes or scooters, from Montparnasse at 9:30. Canceled if it’s wet'),
    (A, 'London Street Skates', 'https://londonstreetskates.com/', 'London', 'Free', 'The Sunday stroll is the gentle one. You need to be able to stop and turn'),
    (A, 'SANDEMANs walking tours', 'https://www.neweuropetours.eu/faqs/', 'Big cities, mostly Europe', 'Tip', 'Up to three hours with about 26 people. Come 10 to 15 minutes early, or book'),
    (B, 'GuruWalk', 'https://www.guruwalk.com/', 'Hundreds of places', 'Tip', 'Walks with independent guides. They say people usually pay €15 to €50, so “free” isn’t quite free'),
    (B, 'Greeters', 'https://internationalgreeter.org/', '46 countries', 'Free', 'Two or three hours with a volunteer who lives there. No tips. Ask well ahead. It’s one local, not a group'),
    (B, 'Big Apple Greeter', 'https://www.bigapplegreeter.org/request-a-greeter', 'New York', 'Free', 'The same idea. You have to be staying two nights or more'),
    (B, 'Meetup', 'https://www.meetup.com/', 'Worldwide', 'Often free', 'Hikes, games, languages. Look for groups that met last week, not last year'),
    (B, 'Toastmasters', 'https://www.toastmasters.org/membership/how-to-join', '150 countries', 'Free for guests', 'Watch a public speaking club. Message them first. Warm people, and no pressure to speak'),
    (B, 'Timeleft', 'https://timeleft.com/faq/', '52 countries', 'Ticket, plus your meal', 'Dinner or a walk with strangers, matched by a quiz. 18 and over. Book up to 13 hours before'),
    (B, 'Couchsurfing', 'https://www.couchsurfing.com/', 'Worldwide', 'Paid membership', 'Events and hangouts as well as places to stay. 18 and over'),
]
COUNT = len(GO)
TABLE = f'''<h2>{COUNT} things you can join on your own</h2>
<p>These are made for people who turn up alone. Not every one is in every city, so check before you plan an evening around it.</p>
''' + '''<form class="tool" id="joinbox" aria-label="Things to join alone"><label for="when">When do you want to go?</label><select id="when"><option value="">Show them all</option><option value="now">Soon: I want to just turn up</option><option value="ahead">Later: I can book or message first</option></select><p id="joinsaid" role="status" style="margin:12px 0 0"></p></form>
<table id="joint"><thead><tr><th scope="col">What</th><th scope="col">Cost</th><th scope="col">How it works</th></tr></thead><tbody>''' + ''.join(
    f'<tr data-w="{w}"><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><span style="font-weight:400">{p}</span></th><td>{c}</td><td>{h}.</td></tr>' for w, n, u, p, c, h in GO) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),R=[...document.querySelectorAll('#joint tbody tr')];
const show=()=>{const v=$('when').value;let n=0;R.forEach(r=>{r.hidden=!!v&&r.dataset.w!==v;n+=!r.hidden});$('joinsaid').textContent=n+(v==='now'?' you can turn up to, with no booking.':v?' to arrange before you go.':' to choose from.')};
$('joinbox').oninput=show;$('joinbox').onsubmit=e=>e.preventDefault();show();
}
</script>
<p>Checked on their own sites on January 1, 2027. Nobody paid to be here. Meet in public, and tell someone where you’ll be.</p>
'''
