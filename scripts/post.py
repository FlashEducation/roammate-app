"""The "write your post" tool, filled in to suit each guide."""

FORM = '''
<form class="tool" id="tool" aria-label="Travel buddy post writer">
 <div class="pair"><div><label for="where">Where</label><input id="where" value="{where}" maxlength="60" autocomplete="off"></div><div><label for="when">When</label><input id="when" value="{when}" maxlength="40" autocomplete="off"></div>
 <div><label for="long">How long</label><input id="long" value="{long}" maxlength="30" autocomplete="off"></div><div><label for="need">Looking for</label><select id="need"><option>one person</option><option selected>one or two people</option><option>a small group</option></select></div>
 <div><label for="money">Budget</label><select id="money"><option value="Keeping it cheap">Cheap</option><option value="Mid-range budget" selected>Mid-range</option><option value="Happy to spend on comfort">Comfortable</option></select></div><div><label for="sleep">Sleeping</label><select id="sleep"><option>own rooms</option><option>hostel dorms</option><option>separate beds in a shared room</option><option>camping</option></select></div></div>
 <p style="margin-top:14px"><label for="like">What you’ll do</label><input id="like" value="{like}" maxlength="100" autocomplete="off"></p>
 <p><label for="not">What you won’t</label><input id="not" value="{no}" maxlength="80" autocomplete="off"></p>
 <blockquote id="out" role="status"></blockquote>
 <p class="acts"><button type="button" class="btn dark" id="copy">Copy my post</button><span id="said" role="status"></span></p>
</form>
<script>
{
const $=i=>document.getElementById(i),v=i=>$(i).value.trim().replace(/[.]+$/,'');
const text=()=>{const plan=[v('long'),v('where')&&'in '+v('where'),v('when')&&(/^\\d/.test(v('when'))?'from ':'in ')+v('when')].filter(Boolean).join(' ');
 return `Hi! I’m planning ${plan||'a trip'}${v('like')?': '+v('like'):''}. ${v('money')}, ${v('sleep')}.${v('not')?` Not planning on ${v('not')}.`:''} Looking for ${v('need')} who’d enjoy the same. Want to have a quick call and see if we’d get along?`};
const show=()=>{$('out').textContent=text();$('said').textContent=''};
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(text());$('said').textContent='Copied.'}catch{getSelection().selectAllChildren($('out'));$('said').textContent='Selected. Copy it from the menu.'}};
$('tool').oninput=show;$('tool').onsubmit=e=>e.preventDefault();show();
}
</script>'''

def post(where, when, long, like, no):
    out = FORM
    for k, v in dict(where=where, when=when, long=long, like=like, no=no).items():
        out = out.replace('{' + k + '}', v)
    return out

# Guides that get the tool as a section of their own, and what it starts with.
STARTERS = {
    'travel-buddy-for-japan': ('Japan', 'late March', '12 days', 'Tokyo, Kyoto, one quiet onsen town, a lot of noodles', 'theme parks or 6 a.m. alarms every day'),
    'travel-buddy-for-thailand': ('Thailand', 'February', '2 weeks', 'Bangkok, Chiang Mai, then one island', 'full moon parties'),
    'travel-buddy-for-portugal': ('Portugal', 'May', '8 days', 'Lisbon, the Alentejo coast by car, Lagos', 'a new hotel every night'),
    'travel-buddy-for-vietnam': ('Vietnam', 'March', '2 weeks', 'Hanoi, Hoi An, street food, the night train', 'riding a motorbike'),
    'travel-buddy-for-bali': ('Bali', 'June', '10 days', 'Ubud, one boat trip, beginner surf lessons', 'beach clubs every night'),
    'travel-buddy-for-iceland': ('Iceland', 'September', '7 days', 'the south coast by rental car, hot pools, short hikes', 'camping'),
    'travel-buddy-for-greece': ('Greece', 'June', '10 days', 'Athens, Naxos and Santorini, beaches and long dinners', 'four islands in a week'),
    'travel-buddy-for-new-zealand': ('New Zealand', 'November', '2 weeks', 'the South Island by car, day hikes, small towns', 'bungee jumping'),
    'travel-buddy-for-costa-rica': ('Costa Rica', 'January', '10 days', 'La Fortuna, Monteverde, a few days of beach', 'driving after dark'),
    'travel-buddy-for-morocco': ('Morocco', 'April', '10 days', 'Marrakech, a shared driver to the desert, Fes', 'a two-day desert dash'),
    'travel-buddy-for-europe': ('central Europe', 'May', '10 days', 'Berlin, Prague, Vienna and Budapest by train', 'a new city every day'),
    'find-a-hiking-buddy': ('the White Mountains', 'September', '3 days', 'steady day hikes of about 8 miles, early starts', 'scrambling or racing to the top'),
    'find-a-backpacking-buddy': ('Vietnam and Laos', 'February', '3 weeks', 'slow buses, street food, a few long walks', 'a fixed plan for every day'),
    'find-a-dive-buddy': ('Bonaire', 'April', 'a week', 'two easy shore dives a day, both certified', 'going below our training limits'),
    'road-trip-buddy': ('Utah and northern Arizona', 'October', '9 days', 'national parks, shared driving, split gas', 'driving through the night'),
    'solo-spring-break': ('San Diego', 'mid-March', '6 days', 'beach mornings, a surf lesson, tacos', 'a different club every night'),
    'group-trips-for-solo-travelers': ('Portugal', 'May', '8 days', 'Lisbon, the coast by car, long lunches', 'a packed schedule'),
    'festival-buddy': ('Barcelona', 'early June', '4 days', 'the music all weekend, slow breakfasts', 'staying out until sunrise every night'),
}

# Other places worth asking, where there's a good one.
ALSO = {
    'travel-buddy-for-japan': ' The French-run Japan guide Kanpai also has a <a href="https://www.kanpai-japan.com/isshoni" rel="noopener">board of companion requests</a>. Check the dates, because old posts stay up.',
}
