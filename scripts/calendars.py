"""Calendars people can subscribe to. The build writes them to docs/calendars/, so a changed date reaches everyone who subscribed."""
import datetime, re
from festivals import FESTIVALS
from sports import S as SPORTS

# name, page, first day, last day (empty when it's first come, first served), hiking months.
# Made by permit-windows.mjs from the permit page's own dates. Run it again after changing one there, and paste the result here.
PERMITS = [
    ('Angels Landing, Zion', 'https://www.nps.gov/zion/planyourvisit/angels-landing-hiking-permits.htm', '2027-01-01', '2027-01-20', 'March to May'),
    ('Angels Landing, Zion', 'https://www.nps.gov/zion/planyourvisit/angels-landing-hiking-permits.htm', '2027-04-01', '2027-04-20', 'June to August'),
    ('Angels Landing, Zion', 'https://www.nps.gov/zion/planyourvisit/angels-landing-hiking-permits.htm', '2027-07-01', '2027-07-20', 'September to November'),
    ('Angels Landing, Zion', 'https://www.nps.gov/zion/planyourvisit/angels-landing-hiking-permits.htm', '2027-10-01', '2027-10-20', 'December'),
    ('The Wave, Arizona', 'https://www.recreation.gov/permits/274309', '2027-01-01', '2027-01-31', 'May'),
    ('The Wave, Arizona', 'https://www.recreation.gov/permits/274309', '2027-02-01', '2027-02-28', 'June'),
    ('The Wave, Arizona', 'https://www.recreation.gov/permits/274309', '2027-03-01', '2027-03-31', 'July'),
    ('The Wave, Arizona', 'https://www.recreation.gov/permits/274309', '2027-04-01', '2027-04-30', 'August'),
    ('The Wave, Arizona', 'https://www.recreation.gov/permits/274309', '2027-05-01', '2027-05-31', 'September'),
    ('The Wave, Arizona', 'https://www.recreation.gov/permits/274309', '2027-06-01', '2027-06-30', 'October'),
    ('The Wave, Arizona', 'https://www.recreation.gov/permits/274309', '2027-07-01', '2027-07-31', 'November'),
    ('The Wave, Arizona', 'https://www.recreation.gov/permits/274309', '2027-08-01', '2027-08-31', 'December'),
    ('Camping in the Grand Canyon', 'https://www.recreation.gov/permits/4675337', '2026-12-16', '2027-01-01', 'May'),
    ('Camping in the Grand Canyon', 'https://www.recreation.gov/permits/4675337', '2027-01-16', '2027-02-01', 'June'),
    ('Camping in the Grand Canyon', 'https://www.recreation.gov/permits/4675337', '2027-02-15', '2027-02-28', 'July'),
    ('Camping in the Grand Canyon', 'https://www.recreation.gov/permits/4675337', '2027-03-16', '2027-04-01', 'August'),
    ('Camping in the Grand Canyon', 'https://www.recreation.gov/permits/4675337', '2027-04-13', '2027-05-03', 'September'),
    ('Camping in the Grand Canyon', 'https://www.recreation.gov/permits/4675337', '2027-05-12', '2027-06-01', 'October'),
    ('Camping in the Grand Canyon', 'https://www.recreation.gov/permits/4675337', '2027-06-15', '2027-07-01', 'November'),
    ('Camping in the Grand Canyon', 'https://www.recreation.gov/permits/4675337', '2027-07-14', '2027-08-02', 'December'),
    ('Mount Whitney, California', 'https://www.recreation.gov/permits/445860', '2027-02-01', '2027-03-01', 'May to October'),
    ('The Subway, Zion', 'https://www.nps.gov/zion/planyourvisit/thesubway.htm', '2027-02-01', '2027-02-25', 'April to June'),
    ('The Subway, Zion', 'https://www.nps.gov/zion/planyourvisit/thesubway.htm', '2027-05-01', '2027-05-25', 'July to September'),
    ('The Subway, Zion', 'https://www.nps.gov/zion/planyourvisit/thesubway.htm', '2027-08-01', '2027-08-25', 'October to December'),
    ('Half Dome, Yosemite', 'https://www.nps.gov/yose/planyourvisit/hdpermits.htm', '2027-03-01', '2027-03-31', 'June to October'),
    ('Camping in the Enchantments, Washington', 'https://www.recreation.gov/permits/233273', '2027-02-15', '2027-03-01', 'May to October'),
    ('Camping on the Wonderland Trail, Mount Rainier', 'https://www.recreation.gov/permits/4675317', '2027-02-10', '2027-03-03', 'June to September'),
    ('Camping in Yellowstone’s backcountry', 'https://www.recreation.gov/permits/4675323', '2027-03-01', '2027-03-20', 'May to October'),
    ('Camping in the North Cascades, Washington', 'https://www.recreation.gov/permits/4675322', '2027-03-01', '2027-03-12', 'May to October'),
    ('Camping in Grand Teton, and the Teton Crest Trail', 'https://www.recreation.gov/permits/4675342', '2027-01-11', '', 'May to October'),
    ('Camping in Rocky Mountain', 'https://www.nps.gov/romo/planyourvisit/wild_guide.htm', '2027-03-01', '', 'May to October'),
    ('Coyote Buttes South, Arizona', 'https://www.recreation.gov/permits/16851', '2027-01-01', '', 'April'),
    ('Coyote Buttes South, Arizona', 'https://www.recreation.gov/permits/16851', '2027-02-01', '', 'May'),
    ('Coyote Buttes South, Arizona', 'https://www.recreation.gov/permits/16851', '2027-03-01', '', 'June'),
    ('Coyote Buttes South, Arizona', 'https://www.recreation.gov/permits/16851', '2027-04-01', '', 'July'),
    ('Coyote Buttes South, Arizona', 'https://www.recreation.gov/permits/16851', '2027-05-01', '', 'August'),
    ('Coyote Buttes South, Arizona', 'https://www.recreation.gov/permits/16851', '2027-06-01', '', 'September'),
    ('Coyote Buttes South, Arizona', 'https://www.recreation.gov/permits/16851', '2027-07-01', '', 'October'),
    ('Coyote Buttes South, Arizona', 'https://www.recreation.gov/permits/16851', '2027-08-01', '', 'November'),
    ('Coyote Buttes South, Arizona', 'https://www.recreation.gov/permits/16851', '2027-09-01', '', 'December'),
    ('Camping in Paria Canyon, Utah and Arizona', 'https://www.recreation.gov/permits/74984', '2027-01-01', '', 'April'),
    ('Camping in Paria Canyon, Utah and Arizona', 'https://www.recreation.gov/permits/74984', '2027-02-01', '', 'May'),
    ('Camping in Paria Canyon, Utah and Arizona', 'https://www.recreation.gov/permits/74984', '2027-03-01', '', 'June'),
    ('Camping in Paria Canyon, Utah and Arizona', 'https://www.recreation.gov/permits/74984', '2027-04-01', '', 'July'),
    ('Camping in Paria Canyon, Utah and Arizona', 'https://www.recreation.gov/permits/74984', '2027-05-01', '', 'August'),
    ('Camping in Paria Canyon, Utah and Arizona', 'https://www.recreation.gov/permits/74984', '2027-06-01', '', 'September'),
    ('Camping in Paria Canyon, Utah and Arizona', 'https://www.recreation.gov/permits/74984', '2027-07-01', '', 'October'),
    ('Camping in Paria Canyon, Utah and Arizona', 'https://www.recreation.gov/permits/74984', '2027-08-01', '', 'November'),
    ('Camping in Paria Canyon, Utah and Arizona', 'https://www.recreation.gov/permits/74984', '2027-09-01', '', 'December'),
]
MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']

def spans(text):
    """'April 9 to 11, and 16 to 18' -> [(April 9, April 11), (April 16, April 18)]"""
    out, month = [], None
    for part in re.split(r',? and |, ', text):
        days = []
        for name, day in re.findall(r'([A-Z][a-z]+ )?(\d+)', part):
            if name: month = MONTHS.index(name[:3].lower()) + 1
            days.append(datetime.date(2027, month, int(day)))
        if days: out.append((days[0], days[-1]))
    return out

def clean(s):
    return s.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')

def fold(line):
    """No line may be longer than 75 bytes, and a letter can't be cut in half."""
    out, now = [], ''
    for c in line:
        if len((now + c).encode()) > 73:
            out.append(now); now = ' '
        now += c
    return '\r\n'.join(out + [now])

def write(path, name, about, events):
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Roamsquad//Calendars//EN', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'X-WR-CALNAME:' + clean(name), 'X-WR-CALDESC:' + clean(about), 'REFRESH-INTERVAL;VALUE=DURATION:P1D', 'X-PUBLISHED-TTL:P1D']
    for title, first, last, place, text, url in sorted(events, key=lambda e: (e[1], e[0])):
        uid = re.sub(r'[^a-z0-9]+', '-', f'{title} {first:%m%d}'.lower()).strip('-')
        lines += ['BEGIN:VEVENT', f'UID:{uid}@roamsquad.app', 'DTSTAMP:20270101T000000Z', f'DTSTART;VALUE=DATE:{first:%Y%m%d}', f'DTEND;VALUE=DATE:{last + datetime.timedelta(1):%Y%m%d}', 'SUMMARY:' + clean(title)] + (['LOCATION:' + clean(place)] if place else []) + ['DESCRIPTION:' + clean(text), 'URL:' + url, 'TRANSP:TRANSPARENT', 'END:VEVENT']
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(('\r\n'.join(map(fold, lines + ['END:VCALENDAR'])) + '\r\n').encode())

def build(docs, site):
    day = datetime.date.fromisoformat
    permits, back = [], f'\nAll the dates: {site}hiking-permit-lottery-dates/'
    for name, url, a, b, months in PERMITS:
        text = f'For hikes in {months} 2027. Official page: {url}{back}'
        if b:
            permits += [(f'Draw opens: {name}', day(a), day(a), '', f'You can enter until {day(b):%B} {day(b).day}. {text}', url), (f'Last day to enter: {name}', day(b), day(b), '', f'Check the time it closes. {text}', url)]
        else:
            permits.append((f'Booking opens: {name}', day(a), day(a), '', f'There’s no draw. Whoever books first gets it. {text}', url))
    write(docs / 'calendars' / 'hiking-permits-2027.ics', 'Hiking permit dates 2027', 'When each US hiking permit draw opens and closes. By Roamsquad.', permits)
    write(docs / 'calendars' / 'festivals-2027.ics', 'Festivals 2027', 'Festival dates from their own sites. By Roamsquad.', [
        (n, a, b, place, '. '.join(x for x in (note, 'You can camp' if camp else '') if x) + f'\nOfficial page: {url}\nNobody to go with? {site}festival-buddy/', url) for n, _, place, dates, url, camp, note in FESTIVALS for a, b in spans(dates)])
    write(docs / 'calendars' / 'sports-weekends-2027.ics', 'Big sports weekends 2027', 'Dates from each event’s own page. By Roamsquad.', [
        (s[0], a, b, s[1], f'{s[6]}\nOfficial page: {s[7]}\nAll the weekends: {site}guys-trip-ideas/', s[7]) for s in SPORTS for a, b in spans(s[2])])

def links(name):
    """The line under a tool that lets people subscribe."""
    at = f'roamsquad.app/calendars/{name}.ics'
    return f'<p><strong>Keep these in your own calendar.</strong> If a date changes, yours does too. <a href="webcal://{at}">iPhone, Mac or Outlook</a>, or <a href="https://calendar.google.com/calendar/render?cid=webcal%3A%2F%2F{at.replace("/", "%2F")}" rel="noopener">Google Calendar</a> on a computer.</p>'
