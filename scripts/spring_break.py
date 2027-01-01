"""2027 spring break weeks. One table makes both the tool and the lists, so they can't disagree.
Each date is as printed on the college's own calendar, checked December 31, 2026. week: the Monday, in March."""

COLLEGES = [
    # name, week, dates as printed, page
    ('Arizona', 8, '6 to 14', 'https://studentaffairs.arizona.edu/important-dates'),
    ('Arizona State', 8, '7 to 14', 'https://registrar.asu.edu/academic-calendar'),
    ('Auburn', 8, '8 to 12', 'https://www.auburn.edu/main/auweb_calendar.php'),
    ('Boston University', 8, '6 to 14', 'https://www.bu.edu/reg/calendars/'),
    ('Case Western Reserve', 8, '8 to 12', 'https://case.edu/registrar/dates-deadlines/academic-calendar'),
    ('Georgia', 8, '8 to 12', 'https://reg.uga.edu/general-information/calendars/academic-calendars/'),
    ('LSU', 8, '8 to 12', 'https://www.lsu.edu/registrar/academics/academic-calendars/2026-2027/2026-2027-academic-calendar.php'),
    ('Michigan (Ann Arbor)', 8, 'from noon on the 6th, back on the 15th', 'https://regents.umich.edu/files/meetings/05-24/2024-05-X-1.pdf'),
    ('Michigan State', 8, '6 to 14', 'https://controller.msu.edu/student-accounts/important-dates'),
    ('Minnesota (Twin Cities)', 8, '8 to 12', 'https://onestop.umn.edu/calendar/academic-calendar'),
    ('North Carolina (Chapel Hill)', 8, 'from 5 p.m. on the 5th, back on the 15th', 'https://catalog.unc.edu/academic-calendar/'),
    ('Ohio University', 8, '7 to 13', 'https://www.ohio.edu/registrar/academic-calendar/overview-calendar'),
    ('Penn State', 8, '7 to 13', 'https://www.registrar.psu.edu/academic-calendars/2026-27.cfm'),
    ('RIT', 8, '7 to 14', 'https://www.rit.edu/calendar'),
    ('South Carolina', 8, '7 to 14', 'https://www.sc.edu/about/offices_and_divisions/registrar/academic_calendars/2026-27_calendar.php'),
    ('Syracuse', 8, '7 to 14', 'https://www.syracuse.edu/academics/calendars/academic-year/'),
    ('Tennessee (Knoxville)', 8, '8 to 12', 'https://registrar.utk.edu/calendar/'),
    ('UMass Lowell', 8, 'from the 7th, back on the 15th', 'https://www.uml.edu/registrar/calendars/2027-spring-undergrad.aspx'),
    ('Virginia Tech', 8, '6 to 14', 'https://www.registrar.vt.edu/dates-deadlines/academic-calendar.html'),
    ('Western Michigan', 8, '8 to 12', 'https://wmich.edu/registrar/wmicheduregistraracademic-calendar-2026-27'),
    ('Central Florida (UCF)', 15, '15 to 21', 'https://calendar.ucf.edu/2027/spring'),
    ('Cincinnati', 15, '15 to 21', 'https://www.uc.edu/about/registrar/calendars/academic-year-calendars/2026-2027.html'),
    ('Clemson', 15, '15 to 19', 'https://www.clemson.edu/housing-dining/residential-resources/move-out.html'),
    ('Colorado (Boulder)', 15, '15 to 19', 'https://catalog.colorado.edu/graduate/academic-calendar-exams/'),
    ('Florida', 15, '13 to 20', 'https://catalog.ufl.edu/UGRD/dates-deadlines/2026-2027/'),
    ('Florida State', 15, '15 to 19', 'https://registrar.fsu.edu/calendar/extended'),
    ('Hofstra', 15, '14 to 20', 'https://www.hofstra.edu/academics/calendar/spring-2027/'),
    ('Illinois (Urbana-Champaign)', 15, '13 to 21', 'https://www.registrar.illinois.edu/faculty-staff/calendars/academic-calendars/academic-calendars-archive/spring-academic-calendar-27/'),
    ('Indiana (Bloomington)', 15, '14 to 21', 'https://ues.iu.edu/student-records/academic_calendar/index.html'),
    ('Iowa', 15, '14 to 21', 'https://catalog.registrar.uiowa.edu/calendar/'),
    ('Iowa State', 15, '15 to 19', 'https://www.registrar.iastate.edu/calendar'),
    ('Kansas', 15, '15 to 21', 'https://registrar.ku.edu/spring-2027-academic-calendar'),
    ('Maryland (College Park)', 15, '14 to 21', 'https://provost.umd.edu/calendar'),
    ('NC State', 15, '15 to 19', 'https://studentservices.ncsu.edu/calendars/academic/'),
    ('Nebraska (Lincoln)', 15, '14 to 21', 'https://registrar.unl.edu/academic-calendar/'),
    ('New York University', 15, '15 to 19', 'https://bulletins.nyu.edu/undergraduate/liberal-studies/academic-calendar/'),
    ('Ohio State', 15, '15 to 19', 'https://registrar.osu.edu/academic-calendar/academic-calendar-5-year-view-2023-2028/'),
    ('Oklahoma', 15, '15 to 19', 'https://www.ou.edu/registrar/academic-records/academic-calendars/spring-2027.html'),
    ('Purdue', 15, '15 to 20', 'https://www.purdue.edu/registrar/calendars/academic/'),
    ('Rutgers', 15, '13 to 21', 'https://nbregistrar.rutgers.edu/registration-calendar'),
    ('South Florida (USF)', 15, '15 to 21', 'https://www.usf.edu/registrar/calendars/'),
    ('Southern California (USC)', 15, '14 to 21', 'https://www.usc.edu/academic-calendar/'),
    ('Texas A&amp;M', 15, '15 to 19', 'https://catalog.tamu.edu/undergraduate/academic-calendar/'),
    ('Texas at Austin', 15, '15 to 20', 'https://registrar.utexas.edu/calendars/26-27'),
    ('Vanderbilt', 15, '13 to 21', 'https://registrar.vanderbilt.edu/calendars/2026-27-academic.php'),
    ('Wayne State', 15, '15 to 21', 'https://bulletins.wayne.edu/graduate/general-information/calendar/'),
    ('Alabama', 22, 'from 5 p.m. on the 19th to the 28th', 'https://academic-calendar.oitapps.ua.edu/noHeaderFooterAcademicCalendar'),
    ('Berkeley (UC)', 22, '22 to 26', 'https://registrar.berkeley.edu/wp-content/uploads/UCB_AcademicCalendar_2026-27_a11y.pdf'),
    ('Drexel', 22, '22 to 28', 'https://drexel.edu/provost/policies-calendars/academic-calendars/'),
    ('Oregon', 22, '20 to 28', 'https://registrar.uoregon.edu/calendars/academic'),
    ('Oregon State', 22, '20 to 28', 'https://registrar.oregonstate.edu/osus-4-year-calendar'),
    ('UCLA', 22, 'winter quarter ends on the 19th, classes start on the 29th', 'https://registrar.ucla.edu/calendars/annual-academic-calendar'),
    ('Washington (Seattle)', 22, '20 to 28', 'https://www.washington.edu/students/reg/2627cal.html'),
    ('Wisconsin–Madison', 22, '20 to 28', 'https://secfac.wisc.edu/academic-calendar/'),
    ('Cornell', 29, 'March 27 to April 4', 'https://registrar.cornell.edu/calendars-exams/academic-calendar'),
    ('Missouri', 29, 'March 27 to April 4', 'https://calendar.missouri.edu/academic-calendar/all/search/Spring%2027'),
    ('Georgetown', 1, 'February 27, back on March 8', 'https://registrar.georgetown.edu/main-campus-multi-year-academic-calendar/'),
    ('Temple', 1, '1 to 7', 'https://registrar.temple.edu/academic-calendar/2026-2027-academic-calendar'),
    ('Boston College', 8, '8 to 13', 'https://events.bc.edu/event/spring-vacation'),
    ('Duke', 8, 'from 7 p.m. on the 5th, back on the 15th', 'https://registrar.duke.edu/2026-2027-academic-calendar/'),
    ('Georgia Tech', 8, '8 to 12', 'https://registrar.gatech.edu/current-academic-calendar'),
    ('George Mason', 8, '8 to 14', 'https://registrar.gmu.edu/calendars-2/spring_2027/'),
    ('Miami (Florida)', 8, '6 to 14', 'https://registrar.miami.edu/_assets/pdf/academic-calendar-spring-2027.pdf'),
    ('Mississippi State', 8, '8 to 12', 'https://www.registrar.msstate.edu/calendars/academic-calendar/2027/spring'),
    ('Northeastern', 8, 'from the 8th, back on the 15th', 'https://registrar.northeastern.edu/wp-content/uploads/sites/9/2026-2027-Academic-Calendar.pdf'),
    ('Notre Dame', 8, '6 to 14', 'https://registrar.nd.edu/calendars/'),
    ('Pittsburgh', 8, '7 to 14', 'https://www.registrar.pitt.edu/sites/default/files/assets/PDF/Academic%20Calendar%202026-2027_Apple.pdf'),
    ('Utah', 8, '6 to 14', 'https://registrar.utah.edu/academic-calendars/spring2027.php'),
    ('Connecticut (UConn)', 15, '14 to 21', 'https://registrar.uconn.edu/academic-calendar/'),
    ('Harvard College', 15, '13 to 21', 'https://events.college.harvard.edu/academic_calendar/event/197620-spring-recess-3132027-3212027'),
    ('Houston', 15, '15 to 21', 'https://www.uh.edu/one-stop/academic-calendars/2026-2027/spring/'),
    ('James Madison', 15, '15 to 19', 'https://www.jmu.edu/registrar/academic-calendar.shtml'),
    ('Kansas State', 15, '14 to 21', 'https://www.k-state.edu/registrar/students/calendar/'),
    ('Kentucky', 15, '15 to 20', 'https://registrar.uky.edu/calendars/academic-calendar'),
    ('Louisville', 15, '15 to 21', 'https://louisville.edu/academics/calendars/undergraduate-graduate-program-calendars'),
    ('Massachusetts (Amherst)', 15, 'from the 14th, back on the 22nd', 'https://www.umass.edu/registrar/academic-calendar'),
    ('TCU', 15, 'from 10 p.m. on the 12th, back on the 22nd', 'https://registrar.tcu.edu/spring-academic-dates.php'),
    ('Texas State', 15, '14 to 21', 'https://www.registrar.txst.edu/registration/ac/academic-calendar.html'),
    ('Texas Tech', 15, '13 to 21', 'https://www.depts.ttu.edu/officialpublications/calendar/26-27_cal_glance.php'),
    ('Washington State', 15, '15 to 19', 'https://catalog.wsu.edu/AcademicCalendar'),
    ('Arkansas', 22, '22 to 26', 'https://registrar.uark.edu/academic-dates/3-year-academic-calendar/2026-2027-five-year-academic-calendar.php'),
    ('Miami (Ohio)', 22, '22 to 28', 'https://miamioh.edu/academic-programs/academic-calendar/2026-2027.html'),
    ('UC San Diego', 22, '21 to 28', 'https://parents.ucsd.edu/family-resources/family-calendar.html'),
    ('UC Santa Barbara', 22, '20 to 28', 'https://career.ucsb.edu/recruiters/recruitment-calendar'),
    ('San Diego State', 29, 'March 29 to April 2', 'https://registrar.sdsu.edu/calendars/academic/spring-2027'),
]
assert len({c[0] for c in COLLEGES}) == len(COLLEGES)
COUNT = {w: sum(c[1] == w for c in COLLEGES) for w in (1, 8, 15, 22, 29)}
WEEKS = [(1, 'Week of March 1'), (8, 'Week of March 8'), (15, 'Week of March 15'), (22, 'Week of March 22'), (29, 'Week of March 29')]

def options(picked):
    named = ''.join(f'<option value="{w}"{" selected" if n == picked else ""}>{n}</option>' for n, w, _, _ in sorted(COLLEGES))
    other = ''.join(f'<option value="{w}">Week of March {w}</option>' for w in (1, 8, 15, 22, 29))
    return f'<optgroup label="Not listed? Pick your week">{other}</optgroup><optgroup label="Colleges">{named}</optgroup>'

def listed(week):
    return ''.join(f'<li><a href="{u}" rel="noopener">{n}</a>: {d}</li>' for n, w, d, u in sorted(COLLEGES) if w == week)

LISTS = ''.join(f'<h3>{t}: {COUNT[w]} colleges</h3><ul style="columns:2 240px">{listed(w)}</ul>' for w, t in WEEKS)

# Its own ids, because the page's post writer already uses #tool and #out.
TOOL = f'''
<form class="tool" id="weeks" aria-label="Spring break week matcher">
 <div class="pair" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr))"><div><label for="mine">Your college</label><select id="mine">{options('Arizona State')}</select></div><div><label for="theirs">Your friend’s</label><select id="theirs">{options('Texas at Austin')}</select></div></div>
 <div id="match" role="status" style="margin-top:20px"></div>
 <p class="acts"><button type="submit" class="btn dark">Put my week in a post</button></p>
</form>
<script>
{{
const $=i=>document.getElementById(i),el=(t,p={{}})=>Object.assign(document.createElement(t),p),day=n=>new Date(2027,2,n).toLocaleDateString('en-US',{{month:'long',day:'numeric'}});
const off=w=>day(w-2)+' to '+day(w+6),named=s=>s.selectedOptions[0].parentNode.label==='Colleges'?s.selectedOptions[0].text:'';
const show=()=>{{const a=+$('mine').value,b=+$('theirs').value,gap=Math.abs(a-b),late=Math.max(a,b),me=named($('mine')),friend=named($('theirs'));
 const head=gap===0?'Same week. Go together.':gap===7?'You share one weekend: '+day(late-2)+' and '+day(late-1)+'.':'No days in common.';
 const tip=gap===0?'You’re both off '+off(a)+', counting the weekends.':gap===7?'One break ends as the other begins. Meet for those two days, or each find someone on your own week.':'You’re off '+off(a)+'. They’re off '+off(b)+'. Save the big trip for May, and find someone on your week for this one.';
 const same=[...$('mine').querySelectorAll('optgroup:last-child option')].filter(o=>+o.value===a&&o.text!==me&&o.text!==friend).map(o=>o.text);
 $('match').replaceChildren(el('strong',{{className:'big',textContent:head}}),el('p',{{textContent:tip,style:'margin-top:8px'}}),el('p',{{textContent:same.length?'Also off on your week: '+same.join(', ')+'.':'No other college on our list has your week. There are plenty we haven’t listed.'}}))}};
$('weeks').oninput=show;
$('weeks').onsubmit=e=>{{e.preventDefault();const w=$('when');w.value='the week of '+day(+$('mine').value);w.dispatchEvent(new Event('input',{{bubbles:true}}));$('tool').scrollIntoView();w.focus({{preventScroll:true}})}};show();
}}
</script>'''
