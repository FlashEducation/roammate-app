"""Makes the one-page PDFs people print, in docs/files/. Run by hand after changing one: python3 scripts/template_pdfs.py
Needs Google Chrome, which it opens out of sight with an empty profile."""
import datetime, pathlib, random, re, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from calendars import PERMITS
from planning_guides import STEPS
from play_guides import SPOT

OUT = pathlib.Path(__file__).resolve().parent.parent / 'docs' / 'files'
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
CSS = '''@page{size:letter;margin:.55in .6in}*{box-sizing:border-box}body{font:11pt/1.35 Arial,sans-serif;color:#151b2b;margin:0}h1{font-size:22pt;margin:0 0 4pt}h2{font-size:13pt;margin:14pt 0 5pt}p{margin:0 0 8pt}
.note,footer{color:#5b6478;font-size:9.5pt}footer{margin-top:12pt}footer a{color:#0e7490}table{width:100%;border-collapse:collapse}th{background:#151b2b;color:#fff;text-align:left;font-size:10pt;padding:6pt;-webkit-print-color-adjust:exact}td{border:1px solid #aeb6c4;padding:3.5pt 6pt}
.box{display:inline-block;width:10pt;height:10pt;border:1.2pt solid #151b2b;border-radius:2pt;margin-right:7pt;vertical-align:-1pt}.line{display:inline-block;border-bottom:1px solid #151b2b;height:12pt}.two{columns:2;column-gap:26pt}.two div,.one div{padding:3.3pt 0;break-inside:avoid}.shared div{display:flex;align-items:flex-end;gap:6pt}.shared .line{flex:1}ol{padding-left:18pt}ol li{margin-bottom:8pt}'''
gap = lambda w: f'<span class="line" style="width:{w}"></span>'
box = '<span class="box"></span>'

def itinerary():
    top = f'<h1>Group trip itinerary</h1><p>Trip {gap("1.9in")} &nbsp; Dates {gap("1.35in")} &nbsp; Who’s going {gap("1.75in")}</p>'
    days = '<table><tr><th style="width:13%">Day</th><th style="width:16%">Where</th><th>The one thing we’re doing, and when</th><th style="width:19%">Where we sleep</th><th style="width:17%">Who books it</th></tr>' + '<tr style="height:38pt"><td></td><td></td><td></td><td></td><td></td></tr>' * 7 + '</table>'
    who = '<h2>Who arrives when</h2><table><tr><th style="width:24%">Name</th><th>Arrives: day, time, flight or train</th><th style="width:24%">Leaves</th></tr>' + '<tr style="height:21pt"><td></td><td></td><td></td></tr>' * 6 + '</table>'
    sos = f'<h2>If something goes wrong</h2><p>Emergency number {gap("1in")} &nbsp; Where we’re staying {gap("2.9in")}</p><p>Where we meet if phones don’t work {gap("4.5in")}</p>'
    return top + days + who + sos

def packing():
    shared = ['First aid kit', 'Plug adapter, several sockets', 'Laundry soap', 'Cards or a board game', 'Sunscreen, large', 'Phone mount for the car', 'Paper towels, trash bags', 'Coffee and filters', 'Dish soap and sponge', 'Oil, salt and pepper', 'Foil and food bags', 'Cooler and ice packs', 'Charcoal and a lighter', 'Bug spray', 'Flashlight or lantern', 'Beach umbrella', 'Snow brush for the car', '']
    own = ['Passport or ID, and a copy', 'Bank card, and a second one', 'Insurance details', 'Medicine, in its packaging', 'Phone, cable, power bank', 'Water bottle', 'Shoes I’ve already walked in', 'Rain jacket', 'A warm layer', 'Earplugs and eye mask', 'Small day bag', 'Swimwear', 'Sheets and towel, if not supplied', 'Shampoo and soap', 'Underwear and socks', 'Sleepwear', *[gap('2.4in')] * 6]
    phone = ['Everyone’s number', 'An emergency contact for each person', 'Offline map of the area', 'Address of the first night', 'Tickets and bookings, saved offline', 'Who is on which flight']
    return ('<h1>Group trip packing list</h1><p class="note">Six people don’t need six first aid kits. Write a name beside each shared thing, then tick off your own.</p><h2>One for the whole group: who’s bringing it?</h2><div class="two shared">' + ''.join(f'<div>{box}{x or gap("1in")} <span class="line"></span></div>' for x in shared)
            + '</div><h2>One each</h2><div class="two">' + ''.join(f'<div>{box}{x}</div>' for x in own) + '</div><h2>On my phone before we leave</h2><div class="two">' + ''.join(f'<div>{box}{x}</div>' for x in phone) + '</div>')

def checklist():
    return (f'<h1>Trip planning checklist</h1><p>We’re going to {gap("2.4in")} &nbsp; We leave on {gap("1.9in")}</p><table><tr><th style="width:19%">When</th><th>Job</th><th style="width:22%">Who</th></tr>'
            + ''.join(f'<tr><td>{d} days before</td><td>{box}{t}</td><td></td></tr>'.replace('>0 days before', '>The day we go').replace('>1 days', '>1 day') for d, t in STEPS) + f'<tr><td>&nbsp;</td><td>{box}</td><td></td></tr>' * 2 + '</table>')

def agreement():
    rules = [('Money.', f'We plan around {gap("1in")} a day each, not counting transport to get there.'), ('Restaurants.', f'{box}We split evenly every time &nbsp; {box}Everyone pays for what they had'), ('Shared costs.', f'Written down the same day, and settled {box}on the last night &nbsp; {box}within a week of getting home'), ('Dropping out.', f'Free until {gap("1.6in")}. After that, you pay your share of what can’t be refunded, unless someone takes your place.'), ('Running late.', f'We wait {gap(".6in")} minutes, then go.'), ('Time apart.', f'{box}One free afternoon every two days &nbsp; {box}Whenever anyone likes. Nobody has to explain.'), ('If something bothers you,', 'say it that day, kindly.')]
    extra = ['Whoever’s driving picks the music and doesn’t drink. Fines belong to the driver.', 'Damage to the house is paid by whoever did it. If nobody owns up, by everyone.', 'Ask the group before you invite a partner or a friend.', 'Ask before you post a picture of somebody.', 'Nobody goes home alone, and nobody gets left.']
    return (f'<h1>Group trip agreement</h1><p class="note">This isn’t a contract. It’s seven sentences that save you from having the same argument in a hotel lobby.</p><p style="margin-top:12pt">Trip {gap("3.4in")} &nbsp; Dates {gap("2.4in")}</p><ol>' + ''.join(f'<li><strong>{a}</strong> {b}</li>' for a, b in rules)
            + '</ol><h2>Tick any you want to add</h2><div class="one">' + ''.join(f'<div>{box}{x}</div>' for x in extra) + '</div><h2>Everyone who’s in</h2><table><tr><th>Name</th><th style="width:30%">Date</th></tr>' + '<tr style="height:24pt"><td></td><td></td></tr>' * 7 + '</table>')

def solo():
    groups = [('Because nobody has a spare', ['A second bank card, in a different bag', 'Power bank and its cable', 'Paper copy of passport and bookings', 'Local cash for the first hour', 'Medicine, painkillers, bandages', 'Door wedge or small padlock', 'A light with batteries in it', 'Plug adapter']),
              ('To carry', ['One bag I can lift above my head', 'A day bag that closes with a zip', 'Water bottle', 'Rain jacket and one warm layer', 'Shoes I’ve already walked in', 'Sandals']),
              ('Five days of clothes, whatever the length', ['Four tops', 'Two bottoms', 'Five pairs of underwear', 'Five pairs of socks', 'One outfit for a nice dinner', 'Something that covers shoulders and knees']),
              ('For my own company', ['Something to read that isn’t my phone', 'Headphones', 'A notebook, and a pen to lend', 'Earplugs and an eye mask', 'A pack of cards', 'Snacks']),
              ('On my phone', ['Offline map, first address saved', 'Emergency contact on the lock screen', 'Embassy or consulate number', 'Location shared with someone at home', 'Photos of my bag and what’s in it', 'Tickets saved offline']),
              ('My own', [gap('2.4in')] * 6)]
    return '<h1>Solo travel packing list</h1><p class="note">When you travel with friends, somebody always has a plug adapter. Alone, you’re that somebody.</p>' + ''.join(f'<h2>{h}</h2><div class="two">' + ''.join(f'<div>{box}{x}</div>' for x in g) + '</div>' for h, g in groups)

def permits():
    day = datetime.date.fromisoformat; months = {}
    for name, url, a, b, trip in PERMITS:
        a, b = day(a), day(b) if b else None; key = max(a, datetime.date(2027, 1, 1)).replace(day=1)
        when = f'{a:%b} {a.day}' if not b else f'until {b:%b} {b.day}' if a.year < 2027 else f'{a:%b} {a.day} to {b.day}' if a.month == b.month else f'{a:%b} {a.day} to {b:%b} {b.day}'
        months.setdefault(key, []).append((a, not b, f'<div>{box}<b>{when}{"" if b else ", opens"}:</b> <a href="{url}">{name.replace("Camping in the ", "").replace("Camping on the ", "").replace("Camping in ", "")}{", camping" if name.startswith("Camping") else ""}</a>, for {trip}</div>'))
    return ('<style>body{font-size:8.8pt;line-height:1.25}h1{font-size:19pt}h2{font-size:11pt;margin:8pt 0 1pt;break-after:avoid}.list{columns:2;column-gap:20pt}.list div{padding:1.3pt 0 1.3pt 17pt;text-indent:-17pt;break-inside:avoid}.list a{color:#0e7490}</style><h1>2027 hiking permit dates</h1><p class="note">When to enter, for 14 places in the US. Two dates are a draw: enter any time between them. “Opens” means first come, first served. The month at the end is when you’d hike. Names link to the official page. Dates as of January 1, 2027, so check before you plan around one.</p><div class="list">'
            + ''.join(f'<h2>{k:%B}</h2>' + ''.join(x[2] for x in sorted(v)) for k, v in sorted(months.items())) + '</div>')

def bingo():
    pick, cards, seen = random.Random(2027), [], set()
    while len(cards) < 12:
        c = pick.sample(SPOT, 16)
        if frozenset(c) not in seen: seen.add(frozenset(c)); cards.append(c)
    grid = lambda c: '<table style="table-layout:fixed;height:3.55in">' + ''.join('<tr>' + ''.join(f'<td style="text-align:center;font-weight:bold;font-size:13pt;height:.88in;border:1.5pt solid #151b2b">{x}</td>' for x in c[r:r + 4]) + '</tr>' for r in range(0, 16, 4)) + '</table>'
    one = lambda i: f'<h1 style="font-size:17pt">Road trip bingo <span class="note" style="font-weight:normal">Card {i + 1}. Cross it off when you see it. Four in a row wins. roamsquad.app</span></h1>{grid(cards[i])}'
    return ''.join(f'<div style="height:9.3in{";break-after:page" if i < 10 else ""}"><div style="height:4.65in">{one(i)}</div>{one(i + 1)}</div>' for i in range(0, 12, 2))

ALL = [('hiking-permit-dates-2027', '2027 hiking permit dates', permits, 'hiking-permit-lottery-dates'), ('solo-travel-packing-list', 'Printable solo travel packing list', solo, 'solo-travel-packing-list'), ('road-trip-bingo', 'Road trip bingo: 12 cards to print', bingo, 'road-trip-games'), ('group-trip-itinerary-template', 'Printable group trip itinerary', itinerary, 'group-trip-itinerary-template'), ('group-trip-packing-list', 'Printable group trip packing list', packing, 'group-trip-packing-list'),
       ('trip-planning-checklist', 'Printable trip planning checklist', checklist, 'trip-planning-checklist'), ('group-trip-agreement-template', 'Printable group trip agreement', agreement, 'group-trip-agreement')]
if __name__ == '__main__':
    for name, title, body, page in [a for a in ALL if len(sys.argv) < 2 or a[0] in sys.argv]:
        with tempfile.TemporaryDirectory() as d:
            h = pathlib.Path(d) / 'p.html'
            h.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{title} | Roamsquad</title><style>{CSS}</style><body>{body()}<footer>Free from <a href="https://roamsquad.app/{page}/">roamsquad.app/{page}</a></footer></body></html>', encoding='utf-8')
            subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--no-pdf-header-footer', f'--user-data-dir={d}/u', f'--print-to-pdf={OUT / name}.pdf', h.as_uri()], check=True, capture_output=True, timeout=40)
        data = (OUT / f'{name}.pdf').read_bytes()
        print(name, len(data), 'bytes,', len(re.findall(rb'/Type\s*/Page\b', data)), 'page(s)')
