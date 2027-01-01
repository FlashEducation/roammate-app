"""When each state's park campsites open for booking. Each rule is from that state's own pages, read on January 1, 2027."""
import datetime, html, json
# name, 'm' months or 'd' days or 'x' special, how many, opening time, note, page
CC = 'when the phone line opens'
R = [
 ('Alabama, if you live there', 'm', 13, '', '', 'https://www.alapark.com/camping'),
 ('Alabama, if you don’t', 'm', 12, '', '', 'https://reserve.alapark.com/desoto/campsites'),
 ('Alaska', 'x', 'Most are first come', '', 'Most campsites can’t be booked at all. The few that can, and the cabins, are on a new booking site that started in October 2026.', 'https://dnr.alaska.gov/parks/'),
 ('Arizona', 'd', 365, '', '', 'https://azstateparks.com/reservation-policies'),
 ('Arkansas', 'x', 'No limit found', '', 'We couldn’t find a statewide rule. Its booking site shows nights up to 12 months ahead.', 'https://reserve.arkansasstateparks.com/'),
 ('California', 'm', 6, '8 a.m. Pacific', 'A few of the busiest campgrounds run a draw instead. You enter up to eight months ahead.', 'https://www.parks.ca.gov/29676'),
 ('Colorado', 'm', 6, 'midnight', '', 'https://cpw.state.co.us/camping'),
 ('Connecticut', 'm', 11, '', '', 'https://ctparks.com/camping'),
 ('Delaware', 'm', 12, CC, 'You can’t get in earlier online.', 'https://www.destateparks.com/park/cape-henlopen/'),
 ('Florida, if you live there', 'm', 11, '8 a.m. Eastern', 'You have to give a Florida driver’s license or ID number.', 'https://www.floridastateparks.org/early-access-camping-florida-residents'),
 ('Florida, if you don’t', 'm', 10, '8 a.m. Eastern', 'People who live in Florida get a month’s head start.', 'https://www.floridastateparks.org/reservation-information'),
 ('Georgia, if you live there', 'm', 14, '', '', 'https://gastateparks.org/Reservations'),
 ('Georgia, if you don’t', 'm', 13, '', 'People who live in Georgia can book a month sooner.', 'https://gastateparks.org/Reservations'),
 ('Hawaii', 'd', 90, '', 'The Nāpali Coast permits open at 12:01 a.m. Hawaii time, and summer ones sell out.', 'https://dlnr.hawaii.gov/dsp/faqs/'),
 ('Idaho', 'm', 9, '', '', 'https://parksandrecreation.idaho.gov/discounts-policies-info/'),
 ('Illinois', 'm', 6, '', 'Some parks count 180 days instead, so check a few days later too.', 'https://dnr.illinois.gov/parks/camp/park.starvedrock.html'),
 ('Indiana', 'm', 6, '', '', 'https://www.in.gov/dnr/about-us/everyone-welcome/'),
 ('Iowa', 'm', 3, '', 'Cabins open 12 months ahead.', 'https://www.iowadnr.gov/places-go/state-parks/make-reservation/overnight-camping'),
 ('Kansas', 'x', 'Open since mid-December', '', 'Each year’s sites for April to September go on sale in the middle of December. Most parks keep about half for people who just turn up.', 'https://www.ksoutdoors.gov/outdoor-activities/kansas-state-parks/make-a-campsite-or-cabin-reservation'),
 ('Kentucky', 'm', 12, '', '', 'https://parks.ky.gov/info/faqs'),
 ('Louisiana', 'm', 13, '', 'If the phone line is closed that day, it can be the next working day.', 'https://www.lastateparks.com/reservation-information'),
 ('Maine', 'x', 'February 1 or 4, 2027', '9 a.m. Eastern', 'The whole 2027 season opens at once: Sebago Lake and Lily Bay on Monday, February 1, and every other park on Thursday, February 4.', 'https://www.maine.gov/dacf/parks/camping/reservations/reservation_tips.shtml'),
 ('Maryland', 'd', 365, '9 a.m. Eastern', 'New dates only come out Monday to Friday. Weekend and holiday ones wait for the next working day.', 'https://dnr.maryland.gov/publiclands/pages/campinginfo.aspx'),
 ('Massachusetts', 'm', 4, '', 'Each year’s bookings begin in February. In 2026 it was February 18, at 9 a.m. We found no 2027 date on January 1.', 'https://www.mass.gov/how-to/reserve-a-campsite'),
 ('Michigan', 'm', 6, 'w8 a.m.|9 a.m.', '', 'https://www.michigan.gov/dnr/things-to-do/camping-and-lodging/online-reservations'),
 ('Minnesota', 'd', 120, '8 a.m. Central', '', 'https://www.dnr.state.mn.us/reserve-faq/index.html'),
 ('Mississippi', 'x', 'No limit found', '', 'We couldn’t find how far ahead you can book. Put your dates into its booking site.', 'https://reserve.mdwfp.com/reservation-information'),
 ('Missouri', 'm', 12, '7 a.m. Central', '', 'https://mostateparks.com/activity/camping/reservation-system'),
 ('Montana', 'm', 6, CC, 'Another page of the state’s still says three months, so look again then.', 'https://fwp.mt.gov/stateparks/fees-and-general-information'),
 ('Nebraska', 'd', 180, '', 'Camping on the beach at Lake McConaughy opens only 30 days ahead.', 'https://outdoornebraska.gov/parks/go-camping/'),
 ('Nevada', 'm', 11, '8 a.m. Pacific', '', 'https://parks.nv.gov/about/reservations'),
 ('New Hampshire', 'm', 11, 'w8 a.m.|9 a.m.', '', 'https://www.nhstateparks.org/find-camping-lodging/camping-policies'),
 ('New Jersey', 'm', 11, '', '', 'https://dep.nj.gov/parksandforests/state-park/round-valley-recreation-area/'),
 ('New Mexico', 'm', 6, '', '', 'https://www.emnrd.nm.gov/spd/activities/camping/'),
 ('New York', 'm', 9, 'y', '', 'https://parks.ny.gov/camping/things-to-know'),
 ('North Carolina', 'm', 6, '', '', 'https://www.ncparks.gov/recreation/camping'),
 ('North Dakota', 'd', 95, '7 a.m. Central', 'Cabins and yurts open 365 days ahead.', 'https://www.parkrec.nd.gov/faq'),
 ('Ohio', 'm', 6, '7 a.m.', 'Cabins open a year ahead.', 'https://ohiodnr.gov/discover-and-learn/safety-conservation/about-ODNR/division-parks-watercraft/stay-overnight/0-reservation-policy'),
 ('Oklahoma', 'x', 'No limit found', '', 'We couldn’t find how far ahead you can book. You do have to book, as no sites are kept for people who turn up.', 'https://www.travelok.com/state-parks/faqs'),
 ('Oregon', 'm', 6, '', '', 'https://www.oregon.gov/oprd/pcb/pages/pcb-overview.aspx'),
 ('Pennsylvania', 'm', 11, '', '', 'https://www.pa.gov/agencies/dcnr/recreation/what-to-do/stay-overnight/rv-and-tent-campsites'),
 ('Rhode Island', 'x', 'On hold for now', '', 'The state has put 2027 bookings on hold while it changes its booking site. It says this winter.', 'https://riparks.ri.gov/campgrounds'),
 ('South Carolina', 'm', 13, 'midnight', '', 'https://southcarolinaparks.com/faqs'),
 ('South Dakota', 'd', 90, '7 a.m. Central', 'That’s 6 a.m. Mountain.', 'https://gfp.sd.gov/camp/'),
 ('South Dakota: Custer State Park', 'm', 12, '7 a.m. Central', 'That’s 6 a.m. Mountain.', 'https://gfp.sd.gov/camp/'),
 ('Tennessee', 'm', 12, '', '', 'https://tnstateparks.com/about/policies'),
 ('Texas', 'm', 5, '8 a.m.', 'Hueco Tanks opens only three months ahead.', 'https://tpwd.texas.gov/state-parks/park-reservation-information/faq'),
 ('Utah', 'm', 4, '', 'Some parks count 16 weeks instead, so look again a week or so later.', 'https://stateparks.utah.gov/parks/snow-canyon/camping/'),
 ('Vermont', 'm', 11, '9 a.m. Eastern', '', 'https://www.vtstateparks.com/reservations'),
 ('Virginia', 'm', 11, '', '', 'https://www.dcr.virginia.gov/state-parks/camping'),
 ('Washington', 'm', 9, '', '', 'https://parks.wa.gov/passes-permits/reservations/making-reservations'),
 ('West Virginia', 'x', 'No limit found', '', 'Its park pages just say you can book at any time. So try your dates now.', 'https://wvstateparks.com/parks/blackwater-falls-state-park/lodging/camping-at-blackwater-falls/'),
 ('Wisconsin', 'm', 11, '9 a.m. Central', '', 'https://dnr.wisconsin.gov/topic/parks/camping/faq'),
 ('Wyoming', 'm', 4, '', 'This is for the parks with bookable summer sites, like Glendo and Guernsey.', 'https://wyoparks.wyo.gov/index.php/reservations-glendo'),
]
STATES = len({r[0].split(',')[0].split(':')[0] for r in R})
assert STATES == 50 and len({r[0] for r in R}) == len(R)
_M = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def opens(kind, n, d):
    """The booking day, and True if the month was too short to have that date."""
    if kind == 'd': return d - datetime.timedelta(n), False
    k = d.year * 12 + d.month - 1 - n
    try: return datetime.date(k // 12, k % 12 + 1, d.day), False
    except ValueError: return datetime.date((k + 1) // 12, (k + 1) % 12 + 1, 1), True
def ahead(r): return r[2] if r[1] == 'x' else f'{r[2]} ' + ('days' if r[1] == 'd' else 'months')
_when = lambda t: {'': '', 'y': ', 9 a.m. in winter'}.get(t, ', weekdays at 8 a.m., weekends at 9' if t[:1] == 'w' and '|' in t else ', ' + (t if t in (CC, ) else 'at ' + t))
_TRIP, _READ = datetime.date(2027, 8, 6), datetime.date(2027, 1, 1)
def _trip(r):
    if r[1] == 'x': return 'See its page'
    o = opens(r[1], r[2], _TRIP)[0]
    return 'Open now' if o <= _READ else f'{_M[o.month - 1]} {o.day}'
TABLE = '<table><thead><tr><th scope="col">State</th><th scope="col">How far ahead</th><th scope="col">To arrive Friday, August 6, 2027</th></tr></thead><tbody>' + ''.join(
    f'<tr><th scope="row"><a href="{html.escape(r[5])}" rel="noopener">{r[0]}</a></th><td>{ahead(r)}{_when(r[3])}</td><td>{_trip(r)}</td></tr>' for r in R) + '</tbody></table>'
TOOL = '''<form class="tool" id="tool" aria-label="When a state park campsite opens for booking">
<label for="st">Which state are you camping in?</label><select id="st">''' + ''.join(f'<option value="{i}"{" selected" if r[0] == "California" else ""}>{r[0]}</option>' for i, r in enumerate(R)) + '''</select>
<label for="dt">What’s your first night?</label><input type="date" id="dt" required>
<div id="out" role="status"></div>
<p class="acts"><button type="submit" class="btn dark">Ask who’s in</button> <button type="button" class="btn" id="cal">Add it to my calendar</button></p><p id="said" role="status"></p></form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),R=''' + json.dumps([list(r) for r in R], ensure_ascii=False) + ''',CC=''' + json.dumps(CC) + ''',W=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'],M=''' + json.dumps(_M) + ''',D=864e5;let r,o,at,say,a;
const now=new Date(),today=Date.UTC(now.getFullYear(),now.getMonth(),now.getDate()),iso=t=>new Date(t).toISOString().slice(0,10),long=t=>{const x=new Date(t);return W[x.getUTCDay()]+', '+M[x.getUTCMonth()]+' '+x.getUTCDate()+', '+x.getUTCFullYear()};
/* the first Friday of July, this year or next */
{let y=now.getFullYear();if(now.getMonth()>4)y++;let t=Date.UTC(y,6,1);while(new Date(t).getUTCDay()!==5)t+=D;$('dt').value=iso(t);$('dt').min=iso(today)}
const time=(t,x)=>{const w=new Date(x).getUTCDay(),we=w===0||w===6;if(t==='y'){const d=new Date(x),y=d.getUTCFullYear();let l=Date.UTC(y,8,1);while(new Date(l).getUTCDay()!==1)l+=D;return x>=Date.UTC(y,2,15)&&x<=l&&!we?'8 a.m. Eastern':'9 a.m. Eastern'}if(t.includes('|'))return t.slice(1).split('|')[we?1:0];return t};
const show=()=>{$('said').textContent='';r=R[$('st').value];o=null;at='';const v=$('dt').value,l=el('ul'),name=r[0].split(',')[0].split(':').pop().trim(),link=el('li'),open=()=>{link.append(el('a',{href:r[5],textContent:'The rule on the official page',rel:'noopener'}),'. Check it again a week before.');l.append(link)};let head;
if(r[1]==='x'){head=name+': '+r[2][0].toLowerCase()+r[2].slice(1)+'.';if(/^(February)/.test(r[2]))head=name+': '+r[2]+'.';say=head;l.append(el('li',{textContent:r[4]}));if(r[3])l.append(el('li',{textContent:'It starts at '+r[3]+'.'}));open();$('out').replaceChildren(el('strong',{textContent:head}),l);return}
if(!/^20\\d\\d-\\d\\d-\\d\\d$/.test(v)){$('out').replaceChildren(el('strong',{textContent:'Pick your first night.'}));say='';return}
a=Date.parse(v+'T00:00:00Z');let short=false;const x=new Date(a);
if(r[1]==='d')o=a-r[2]*D;else{const d=x.getUTCDate();o=Date.UTC(x.getUTCFullYear(),x.getUTCMonth()-r[2],d);if(new Date(o).getUTCDate()!==d){const q=new Date(o);o=Date.UTC(q.getUTCFullYear(),q.getUTCMonth(),1);short=true}}
if(r[0]==='Maryland')while([0,6].includes(new Date(o).getUTCDay()))o+=D;
at=time(r[3],o);const dot=at.endsWith('.')?'':'.';const left=Math.round((o-today)/D),n=r[2]+(r[1]==='d'?' days':' months');
if(r[0]==='Massachusetts'&&a>=today&&o<Date.UTC(x.getUTCFullYear(),1,18)&&today<Date.UTC(x.getUTCFullYear(),2,1)){o=null;head='It opens with the whole season, probably in February.';say='Campsites in Massachusetts for '+long(a)+' open with the whole season, probably in February.';l.append(el('li',{textContent:r[4]}))}
else if(a<today){head='That date has gone. Pick a later one.';o=null;say=''}
else if(left<0||(left===0&&!at)){head='It should be open already. Look now.';say='Campsites in '+name+' for '+long(a)+' can be booked now.'}
else{head=(left===0?'It opens today':long(o))+(at?', '+(at===CC?at:'at '+at):'')+dot;if(left)head+=' That’s in '+left+(left===1?' day.':' days.');say='Campsites in '+name+' for '+long(a)+' open '+long(o)+(at?', '+(at===CC?at:'at '+at):'')+dot}
if(o!==null){l.append(el('li',{textContent:'The rule: up to '+n+' before your first night.'}));if(left>=0&&!at)l.append(el('li',{textContent:'We couldn’t find an opening time. Look just after midnight, and again in the morning.'}));if(short&&left>=0)l.append(el('li',{textContent:'That month has no '+x.getUTCDate()+(x.getUTCDate()===31?'st':'th')+', so try the day before as well.'}));if(r[4])l.append(el('li',{textContent:r[4]}))}
open();$('out').replaceChildren(el('strong',{textContent:head}),l)};
$('st').onchange=$('dt').oninput=show;
$('tool').onsubmit=async e=>{e.preventDefault();if(!say){$('said').textContent='Pick a date first.';return}const s='Who’s in for camping? '+say+' I need a yes from you before then.\\n\\nEvery state’s rule: https://roamsquad.app/state-park-reservation-dates/';
if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({text:s})}catch{}return}
try{await navigator.clipboard.writeText(s);$('said').textContent='Copied. Paste it into the group chat.'}catch{$('said').textContent=s}};
$('cal').onclick=()=>{if(o===null||o<today){$('said').textContent=o===null?'There’s no single day to add for this one.':'It’s open already, so there’s nothing to wait for.';return}const c=x=>iso(x).replace(/-/g,''),q=s=>s.replace(/,/g,'\\\\,'),b=el('a',{href:URL.createObjectURL(new Blob([['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Roamsquad//State parks//EN','BEGIN:VEVENT','UID:sp-'+c(o)+'-'+$('st').value+'@roamsquad.app','DTSTAMP:'+new Date().toISOString().replace(/[-:]|\\.\\d+/g,''),'DTSTART;VALUE=DATE:'+c(o),'DTEND;VALUE=DATE:'+c(o+D),'SUMMARY:'+q('Book the campsite today'+(at?', '+at:'')),'DESCRIPTION:'+q(say),'URL:'+r[5],'BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:Campsite booking opens','TRIGGER:-PT12H','END:VALARM','END:VEVENT','END:VCALENDAR'].join('\\r\\n')],{type:'text/calendar'})),download:'campsite-booking.ics'});b.click();$('said').textContent='Open the file to add it. It reminds you at noon the day before.'};
show();
}
</script>'''
