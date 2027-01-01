"""Parks Canada's 2027 booking mornings. From https://parks.canada.ca/voyage-travel/reserve, read on January 1, 2027.
BC, Yukon, Alberta, the NWT and Manitoba no longer change their clocks, so 8 a.m. there isn't 8 a.m. across the US border in winter."""
import html, json
P = 'https://parks.canada.ca/'
BC, AB, SK, MB, ET, AT, NT = ('BC time', 15), ('Alberta time', 14), ('Saskatchewan time', 14), ('Manitoba time', 13), ('Eastern Time', 13), ('Atlantic Time', 12), ('Newfoundland time', 12)
# month-day, (clock there, the hour in UTC), park, what opens, page, is there a waiting line
R = [
 ('01-13', BC, 'Gulf Islands, BC', 'campsites and backcountry', 'pn-np/bc/gulf/activ/camping', 0),
 ('01-13', BC, 'Glacier, BC', 'campsites and backcountry', 'pn-np/bc/glacier/activ/passez-stay', 0),
 ('01-13', BC, 'Mount Revelstoke, BC', 'campsites and backcountry', 'pn-np/bc/revelstoke/activ/passez-stay', 0),
 ('01-13', BC, 'Chilkoot Trail', 'backcountry camping', 'lhn-nhs/yt/chilkoot/activ/camping', 0),
 ('01-13', ('Yukon time', 15), 'Kluane, Yukon', 'Kathleen Lake campground', 'pn-np/yt/kluane/activ/camping', 0),
 ('01-15', BC, 'Pacific Rim, BC', 'Green Point, Keeha Beach and the Broken Group Islands', 'pn-np/bc/pacificrim/activ/camping', 1),
 ('01-18', BC, 'West Coast Trail', 'the whole 2027 season', 'pn-np/bc/pacificrim/activ/camping', 1),
 ('01-19', AB, 'Banff: Consolation Lakes', 'the guided hike', 'pn-np/ab/banff/activ/edu/interp/guidee-conservation-guided', 1),
 ('01-19', AB, 'Kootenay, BC', 'campsites and the Stanley Glacier fossil hike', 'pn-np/bc/kootenay/activ/camping', 1),
 ('01-19', AB, 'Yoho, BC', 'Kicking Horse, Monarch and the Burgess Shale hikes', 'pn-np/bc/yoho/visit/loger-stay', 1),
 ('01-20', AB, 'Waterton Lakes, Alberta', 'Townsite and backcountry', 'pn-np/ab/waterton/visit/loger-stay', 1),
 ('01-20', AB, 'Elk Island, Alberta', 'campsites and backcountry', 'pn-np/ab/elkisland/activ/camping', 1),
 ('01-20', AB, 'Wood Buffalo', 'Pine Lake campground', 'pn-np/nt/woodbuffalo/activ/camp', 1),
 ('01-21', AB, 'Lake O’Hara camping', 'the campground', 'pn-np/bc/yoho/visit/loger-stay', 1),
 ('01-22', AB, 'Banff campsites', 'all the park’s bookable campgrounds', 'pn-np/ab/banff/activ/camping', 1),
 ('01-25', AB, 'Banff, Kootenay and Yoho backcountry', 'backcountry camping, and Takakkaw Falls', 'pn-np/ab/banff/activ/arrierepays-backcountry', 1),
 ('01-26', AB, 'Jasper campsites', 'Whistlers, Wapiti, Wilcox and the rest', 'pn-np/ab/jasper/activ/passez-stay', 1),
 ('01-27', AB, 'Jasper backcountry', 'backcountry camping', 'pn-np/ab/jasper/activ/passez-stay', 1),
 ('01-29', SK, 'Prince Albert, Saskatchewan', 'Beaver Glen and Red Deer', 'pn-np/sk/princealbert/activ/camping', 0),
 ('01-29', SK, 'Grasslands, Saskatchewan', 'campsites and backcountry', 'pn-np/sk/grasslands/activ/camping', 0),
 ('02-02', MB, 'Riding Mountain, Manitoba', 'Wasagaming and backcountry', 'pn-np/mb/riding/activ/camping', 0),
 ('02-03', ET, 'Bruce Peninsula, Ontario', 'Cyprus Lake, backcountry, and parking for the Grotto', 'pn-np/on/bruce/activ/camping', 0),
 ('02-03', ET, 'Fathom Five, Ontario', 'Flowerpot Island', 'amnc-nmca/on/fathomfive', 0),
 ('02-03', ET, 'Georgian Bay Islands, Ontario', 'campsites and backcountry', 'pn-np/on/georg/activ/camping', 0),
 ('02-03', ET, 'Pukaskwa, Ontario', 'backcountry, and oTENTiks at Hattie Cove', 'pn-np/on/pukaskwa/activ/camping', 0),
 ('02-03', ET, 'Point Pelee, Ontario', 'Camp Henry', 'pn-np/on/pelee', 0),
 ('02-03', ET, 'Thousand Islands, Ontario', 'island sites and Mallorytown Landing', 'pn-np/on/1000/activ/camping', 0),
 ('02-04', ET, 'La Mauricie, Quebec', 'campsites, canoe camping and cabins', 'pn-np/qc/mauricie/activ/camping', 0),
 ('02-04', ET, 'Forillon, Quebec', 'campsites and backcountry', 'pn-np/qc/forillon', 0),
 ('02-04', ET, 'Mingan Archipelago, Quebec', 'island campsites', 'pn-np/qc/mingan/activ/camping', 0),
 ('02-05', AT, 'Fundy, New Brunswick', 'campsites and backcountry', 'pn-np/nb/fundy/activ/camping', 0),
 ('02-05', AT, 'Kouchibouguac, New Brunswick', 'campsites and backcountry', 'pn-np/nb/kouchibouguac/activ/camping', 0),
 ('02-10', AT, 'Cape Breton Highlands, Nova Scotia', 'campsites, guided hikes and Skyline parking', 'pn-np/ns/cbreton/activ/camping', 0),
 ('02-10', AT, 'Prince Edward Island', 'Cavendish and Stanhope', 'pn-np/pe/pei-ipe/activ/camping', 0),
 ('02-11', AT, 'Kejimkujik, Nova Scotia', 'campsites and backcountry', 'pn-np/ns/kejimkujik/activ/camping', 0),
 ('02-11', NT, 'Gros Morne, Newfoundland', 'campsites and backcountry', 'pn-np/nl/grosmorne/activ/camping', 0),
 ('02-11', NT, 'Terra Nova, Newfoundland', 'campsites and backcountry. Season-long sites open a day earlier', 'pn-np/nl/terranova/activ/camping', 0),
 ('04-15', AB, 'Moraine Lake and Lake Louise shuttle', 'summer seats on the bus', 'pn-np/ab/banff/visit/parkbus/louise', 1),
]
assert [r[0] for r in R] == sorted(r[0] for r in R) and len({r[2] for r in R}) == len(R)
COUNT = len(R)
_M = ['', 'January', 'February', 'March', 'April']
_day = lambda d: f'{_M[int(d[:2])]} {int(d[3:])}'
_at = lambda c: ('8:30' if c is NT else '8') + ' a.m. ' + c[0]
TABLE = '<table><thead><tr><th scope="col">Opens in 2027</th><th scope="col">What you can book</th></tr></thead><tbody>' + ''.join(
    f'<tr><th scope="row">{_day(d)}<br>{_at(c)}</th><td>' + '<br>'.join(f'<a href="{P + r[4]}" rel="noopener">{html.escape(r[2])}</a>: {r[3]}.' for r in R if (r[0], r[1]) == (d, c)) + '</td></tr>'
    for d, c in dict.fromkeys((r[0], r[1]) for r in R)) + '</tbody></table>'
# name, winter hours from UTC, summer hours from UTC, device time zones
Z = [('BC or Yukon', -7, -7, 'Vancouver Whitehorse Dawson'), ('Alberta', -6, -6, 'Edmonton Yellowknife Inuvik'), ('Saskatchewan', -6, -6, 'Regina Swift_Current'), ('Manitoba', -5, -5, 'Winnipeg'), ('Ontario or Quebec', -5, -4, 'Toronto Montreal Thunder_Bay'), ('the Maritimes', -4, -3, 'Halifax Moncton Glace_Bay'),
 ('Newfoundland', -3.5, -2.5, 'St_Johns'), ('US: Seattle, LA (Pacific)', -8, -7, 'Los_Angeles'), ('US: Denver (Mountain)', -7, -6, 'Denver Boise'), ('US: Arizona', -7, -7, 'Phoenix'), ('US: Chicago, Dallas (Central)', -6, -5, 'Chicago'), ('US: New York, Miami (Eastern)', -5, -4, 'New_York Detroit'), ('the UK or Ireland', 0, 1, 'London Dublin')]
TOOL = '''<form class="tool" id="tool" aria-label="When Parks Canada bookings open on your clock">
<label for="pk">What do you want to book?</label><select id="pk">''' + ''.join(f'<option value="{i}"{" selected" if r[2] == "Banff campsites" else ""}>{html.escape(r[2])}</option>' for i, r in enumerate(R)) + '''</select>
<label for="zn">Where will you be that morning?</label><select id="zn">''' + ''.join(f'<option value="{i}"{" selected" if z[0].startswith("US: New York") else ""}>{z[0][0].upper() + z[0][1:]}</option>' for i, z in enumerate(Z)) + '''</select>
<div id="out" role="status"></div>
<p class="acts"><button type="submit" class="btn dark">Ask who’s in</button> <button type="button" class="btn" id="cal">Add it to my calendar</button></p><p id="said" role="status"></p></form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),R=''' + json.dumps([[r[0], r[1][1], _at(r[1]), r[2], r[3], P + r[4], r[5]] for r in R], ensure_ascii=False) + ''',Z=''' + json.dumps([z[1:] for z in Z]) + ''',W=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'],M=['January','February','March','April'];let r,t,mine,day;
/* a phone with old time zone data gets BC and Alberta wrong, so the hours here are worked out from the list above and not by the phone */
try{const n=Intl.DateTimeFormat().resolvedOptions().timeZone.split('/').pop(),i=Z.findIndex(z=>z[2].split(' ').includes(n));if(i>=0)$('zn').value=i}catch{}
const clock=h=>{const m=Math.round(h*60),H=Math.floor(m/60);return (H%12||12)+(m%60?':'+String(m%60).padStart(2,'0'):'')+(H<12?' a.m.':' p.m.')};
const show=()=>{$('said').textContent='';r=R[$('pk').value];const z=Z[$('zn').value],[m,d]=r[0].split('-').map(Number);t=Date.UTC(2027,m-1,d,r[1]);
/* US and eastern Canada change on March 14, the UK on March 28. Nothing here opens between the two */
mine=clock(r[1]+(m>=4?z[1]:z[0]));day=W[new Date(t).getUTCDay()]+', '+M[m-1]+' '+d;const left=Math.ceil((t-Date.now())/864e5),early=clock(r[1]-.5+(m>=4?z[1]:z[0]));
const a=el('a',{href:r[5],textContent:'The official page',rel:'noopener'}),l=el('ul');
l.append(el('li',{textContent:'At the park it’s '+r[2]+'.'}),el('li',{textContent:'What opens: '+r[4]+'.'}),el('li',{textContent:r[6]?'There’s a waiting line. Be on the site by '+early+' your time. At opening, everyone who’s waiting gets a random place in it. Come later and you go to the back.':'No waiting line has been announced. Be signed in and ready on time.'}));const last=el('li');last.append(a,'.');l.append(last);
$('out').replaceChildren(el('strong',{textContent:t<Date.now()?'That one is open. Have a look now.':day+', at '+mine+' your time.'+(left>0?' That’s in '+left+(left===1?' day.':' days.'):'')}),l)};
$('pk').onchange=$('zn').onchange=show;
$('tool').onsubmit=async e=>{e.preventDefault();const s='Who’s in for Canada this summer? Booking for '+r[3]+' opens '+day+', '+r[2]+'. I need names and dates before then.\\n\\nAll the dates: https://roamsquad.app/parks-canada-reservation-dates/';
if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({text:s})}catch{}return}
try{await navigator.clipboard.writeText(s);$('said').textContent='Copied. Paste it into the group chat.'}catch{$('said').textContent=s}};
$('cal').onclick=()=>{if(t<Date.now()){$('said').textContent='That one is already open.';return}const f=x=>new Date(x).toISOString().replace(/[-:]|\\.\\d+/g,'');
const a=el('a',{href:URL.createObjectURL(new Blob([['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Roamsquad//Parks Canada//EN','BEGIN:VEVENT','UID:pc-'+f(t)+'-'+$('pk').value+'@roamsquad.app','DTSTAMP:'+f(Date.now()),'DTSTART:'+f(t-18e5),'DTEND:'+f(t+36e5),'SUMMARY:'+('Book now: '+r[3]).replace(/,/g,'\\\\,'),'DESCRIPTION:'+('Opens at '+r[2]+', '+mine+' where you are.').replace(/,/g,'\\\\,'),'URL:'+r[5],'BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:Parks Canada booking','TRIGGER:-PT15M','END:VALARM','END:VEVENT','END:VCALENDAR'].join('\\r\\n')],{type:'text/calendar'})),download:'parks-canada-booking.ics'});a.click();$('said').textContent='Open the file to add it. It starts half an hour early.'};
show();
}
</script>'''
