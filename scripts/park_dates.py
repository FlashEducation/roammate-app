"""The day each park campground opens for booking, and which parks want a reservation to drive in. Rules read on the parks' own pages and Recreation.gov, January 1, 2027."""
TOOL = '''
<form class="tool" id="tool" aria-label="When national park campsites open for booking">
 <p><label for="d">First night of your trip</label><input type="date" id="d" min="2027-02-01" max="2027-12-31" value="2027-07-16"></p>
 <div id="out" role="status"></div>
 <p class="acts"><button type="submit" class="btn dark">Ask who’s in</button> <button type="button" class="btn" id="cal">Add reminders to my calendar</button></p><p id="said" role="status"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),M=['January','February','March','April','May','June','July','August','September','October','November','December'],DAY=864e5,at=(y,m,d)=>Date.UTC(y,m-1,d),md=t=>M[new Date(t).getUTCMonth()]+' '+new Date(t).getUTCDate(),long=t=>md(t)+', '+new Date(t).getUTCFullYear(),
/* six months earlier; a day that month doesn't have becomes its last day */
six=(m,d)=>Math.min(at(2027,m-6,d),at(2027,m-5,1)-DAY),R='https://www.recreation.gov/camping/campgrounds/';
/* name, page, first and last night as month*100+day, the day booking opens, what to know */
const L=[
['Yosemite Valley: Upper Pines and Lower Pines','https://www.nps.gov/yose/planyourvisit/camping.htm',201,1231,(m,d)=>at(2027,m-(d<15?5:4),15),'7 a.m. Pacific. Be logged in before then.'],
['Yellowstone: Canyon, Madison, Grant and Bridge Bay','https://www.yellowstonenationalparklodges.com/stay/plan/reservations/',507,1016,(m,d)=>at(2027,m-(d<5?6:5),5),'Our reading of the lodge company’s rule. The park’s page says exactly six months, so look on both days.'],
['Acadia: Blackwoods and Seawall',R+'232508',520,1010,m=>at(2027,m-5,1),'10 a.m. Eastern. One site in ten is kept back until 14 days before.'],
['Zion: Watchman','https://www.nps.gov/zion/planyourvisit/watchman-campground.htm',201,1231,six,''],
['Grand Canyon: Mather','https://www.nps.gov/grca/planyourvisit/camping.htm',201,1231,six,''],
['Glacier: Fish Creek, Apgar and Many Glacier',R+'232493',610,905,six,'Some sites are kept back until four days before.'],
['Rocky Mountain: Moraine Park','https://www.nps.gov/romo/planyourvisit/camping.htm',527,930,six,'Some sites come out closer to the day.'],
['Great Smoky Mountains: Cades Cove and Elkmont',R+'232488',401,1031,six,''],
['Shenandoah: Big Meadows, Loft Mountain and Mathews Arm','https://www.nps.gov/shen/planyourvisit/campground-reservations.htm',515,1031,(m,d)=>Math.max(at(2027,1,2),six(m,d)),'Half the sites open then. The rest come two weeks and four days before.'],
['Arches: Devils Garden','https://www.nps.gov/arch/planyourvisit/index.htm',301,1031,six,''],
['Joshua Tree: Jumbo Rocks','https://www.nps.gov/jotr/planyourvisit/campgrounds.htm',201,1231,six,'Some campgrounds there close for the summer.'],
['Assateague Island, Maryland','https://www.nps.gov/asis/planyourvisit/marylandcamping.htm',315,1115,six,'Weekends mostly go on the first day.']];
const now=new Date,today=at(now.getFullYear(),now.getMonth()+1,now.getDate());let rows=[],night=0;
const show=()=>{$('said').textContent='';const v=$('d').value.split('-').map(Number);rows=[];
 if(v[0]!==2027||v[1]<2){$('out').textContent='Pick a night from February to December 2027.';return}
 night=at(...v);const k=v[1]*100+v[2];
 rows=L.filter(r=>k>=r[2]&&k<=r[3]).map(([n,u,,,f,x])=>({n,u,x,w:f(v[1],v[2])})).map(r=>({...r,open:r.w<=today})).sort((a,b)=>a.open-b.open||a.w-b.w);
 const next=rows.find(r=>!r.open),n=next&&rows.filter(r=>r.w===next.w&&!r.open).length;
 $('out').replaceChildren(el('strong',{textContent:night<today?'That night has gone. Pick a later one.':next?'Set your alarm for '+long(next.w)+'. '+(n>1?n+' of these open that day.':next.n+' opens.'):'They’re all open for that night. Look now, and watch for cancellations.'}),el('ul'));
 $('out').lastChild.append(...rows.map(r=>{const li=el('li');li.append(el('a',{href:r.u,textContent:r.n,rel:'noopener'}),': ',el('strong',{textContent:(r.open?'open since ':'opens ')+long(r.w)}),'. '+(r.open?'':r.x));return li}))};
$('d').oninput=show;
$('tool').onsubmit=async e=>{e.preventDefault();const o=rows.filter(r=>!r.open).slice(0,5);if(!night||!rows.length)return;const t='Camping in a national park, first night '+md(night)+'. Who’s in?'+(o.length?'\\nBooking opens:\\n'+o.map(r=>'• '+r.n+': '+long(r.w)).join('\\n'):'')+'\\nI need names before then.\\n\\nAll the dates: https://roamsquad.app/national-park-reservation-dates/';
 if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({text:t})}catch{}return}
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into the group chat.'}catch{const a=el('textarea',{value:t,rows:8,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
$('cal').onclick=()=>{const o=rows.filter(r=>!r.open);if(!o.length){$('said').textContent='Nothing left to wait for. Booking is open.';return}
 const f=t=>new Date(t).toISOString().slice(0,10).replace(/-/g,'');
 const a=el('a',{href:URL.createObjectURL(new Blob([['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Roamsquad//Parks//EN',...o.flatMap(r=>['BEGIN:VEVENT','UID:park-'+f(r.w)+'-'+f(night)+'-'+L.findIndex(l=>l[0]===r.n)+'@roamsquad.app','DTSTAMP:'+f(Date.now())+'T000000Z','DTSTART;VALUE=DATE:'+f(r.w),'DTEND;VALUE=DATE:'+f(r.w+DAY),'SUMMARY:'+('Book today: '+r.n).replace(/,/g,'\\\\,'),'URL:'+r.u,'TRANSP:TRANSPARENT','END:VEVENT']),'END:VCALENDAR'].join('\\r\\n')],{type:'text/calendar'})),download:'park-booking-days-2027.ics'});a.click();$('said').textContent='Open the file to add them.'};
show();
}
</script>'''
N = 'https://www.nps.gov/'
ENTRY = [
    ('Glacier', N + 'glac/learn/news/glacier-national-park-announces-2027-summer-operations.htm', 'No', 'Nowhere in the park. The shuttle to Logan Pass needs a $1 ticket, on sale from June 7 at 8 a.m. Mountain Time. Cars get three hours at Logan Pass from July 7 to September 12.'),
    ('Zion', N + 'zion/planyourvisit/zion-canyon-shuttle-system.htm', 'No', 'Most of the year you take the shuttle up the canyon. It doesn’t need booking.'),
    ('Great Smoky Mountains', N + 'grsm/planyourvisit/fees.htm', 'No', 'You do need a parking tag to stop for more than 15 minutes: $5 a day or $15 a week.'),
    ('Arches', N + 'arch/planyourvisit/index.htm', 'Not announced', 'It wasn’t needed in 2026.'),
    ('Yosemite', N + 'yose/planyourvisit/reservations.htm', 'Not announced', 'It wasn’t needed in 2026.'),
    ('Mount Rainier', N + 'mora/planyourvisit/fees.htm', 'Not announced', 'It wasn’t needed in 2026.'),
    ('Rocky Mountain', N + 'romo/planyourvisit/timed-entry-permit-system.htm', 'Not announced', 'In 2026 you needed one from May 22 to the middle of October. You could drive in without it before 9 a.m. or after 2 p.m., except on Bear Lake Road.'),
    ('Acadia', N + 'acad/index.htm', 'Only for Cadillac Summit Road', 'For cars, from late May to the middle of October. The exact 2027 dates aren’t out.'),
    ('Haleakalā sunrise', 'https://www.recreation.gov/ticket/facility/253731', 'Yes', 'All year, to drive in between 3 and 7 a.m. Booking opens 60 days before, and again two days before. $1 a car.'),
    ('Old Rag, Shenandoah', N + 'shen/planyourvisit/faqs-oldrag.htm', 'Yes', 'To hike it from March 1 to November 30. $2 each, up to 30 days ahead. The park says tickets come out in the first week of February.'),
    ('Carlsbad Caverns', N + 'cave/planyourvisit/fees.htm', 'Yes', 'A $1 entry time for the cavern, and then the $15 ticket.'),
    ('Muir Woods', 'https://gomuirwoods.com/muir/faq', 'Yes', 'All year, for parking or the shuttle. Booking opens 90 days before.'),
]
TABLE = '<table><thead><tr><th scope="col">Park</th><th scope="col">2027 entry reservation?</th></tr></thead><tbody>' + ''.join(f'<tr><th scope="row"><a href="{u}" rel="noopener">{n}</a></th><td><strong>{a}.</strong> {x}</td></tr>' for n, u, a, x in ENTRY) + '</tbody></table>'
