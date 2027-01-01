"""2027 spring break weeks. One table makes both the tool and the lists, so they can't disagree.
Each date is as printed on the college's own calendar, checked December 31, 2026, or January 1, 2027. week: the Monday, in March."""

import districts
from spring_more import MORE
from spring_cc import CC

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
    # added January 1, 2027
    ('Penn', 8, '6 to 14', 'https://almanac.upenn.edu/penn-academic-calendar'),
    ('Princeton', 8, '6 to 14', 'https://advising.princeton.edu/sites/g/files/toruqf2131/files/documents/_%20FINAL%20Academic%20Guide%202026-27.pdf'),
    ('Columbia', 15, '15 to 19', 'https://bulletin.columbia.edu/columbia-college/academic-calendar/'),
    ('Brown', 29, 'March 27 to April 4', 'https://bulletin.brown.edu/academic-calendar/'),
    ('MIT', 22, '22 to 26', 'https://registrar.mit.edu/calendar'),
    ('Tufts', 22, '20 to 28', 'https://students.tufts.edu/family-engagement/about/important-dates'),
    ('Vermont', 8, '8 to 12', 'https://www.uvm.edu/registrar/uvm-academic-calendar-2026-2027'),
    ('New Hampshire', 22, '22 to 26', 'https://catalog.unh.edu/undergraduate/academic-calendar/academic-calendar.pdf'),
    ('Maine (Orono)', 15, '15 to 19', 'https://www.maine.edu/students/academic-calendar/2026-2027/'),
    ('Rhode Island', 22, '22 to 28', 'https://web.uri.edu/academic-calendars/'),
    ('Delaware', 29, 'after class on March 26, back on April 5', 'https://www.udel.edu/academics/registrar/calendar/'),
    ('Villanova', 1, '1 to 5', 'https://www.villanova.edu/university/student-life/family/dates.html'),
    ('Fordham', 22, '18 to 29, with Easter', 'https://www.fordham.edu/families/important-dates/'),
    ('Stony Brook', 15, '15 to 21', 'https://www.stonybrook.edu/registrar/academic-calendar/current-terms/undergrad-calendar-spring-2027.html'),
    ('Binghamton', 8, '6 to 14', 'https://www.binghamton.edu/academics/academic-calendar.html'),
    ('Providence College', 8, '6 to 14', 'https://academics.providence.edu/calendar/'),
    ('Howard', 8, '6 to 14', 'https://howard.edu/calendars'),
    ('Johns Hopkins', 22, '22 to 26', 'https://registrar.jhu.edu/academic-calendar/'),
    ('Towson', 15, '14 to 21', 'https://www.towson.edu/registrar/calendars/'),
    ('Rowan', 15, '15 to 20', 'https://global.rowan.edu/rowan/about/visiting/university_academic_calendar_current.pdf'),
    ('Montclair State', 8, '8 to 14', 'https://www.montclair.edu/academics/academic-calendar'),
    ('Quinnipiac', 15, '15 to 20', 'https://www.qu.edu/academics/academic-calendar/2026-27-academic-calendar/spring-2027/'),
    ('George Washington', 8, '8 to 13', 'https://www.gwu.edu/academic-calendar'),
    ('Grand Valley State', 8, '7 to 14', 'https://www.gvsu.edu/catalog/navigation/academic-calendar.htm'),
    ('Central Michigan', 8, 'from 1 p.m. on the 6th, back on the 15th', 'https://www.cmich.edu/offices-departments/registrars-office/calendars/academic-calendar'),
    ('Ball State', 1, 'February 27 to March 7', 'https://www.bsu.edu/calendar/calendars/academic-calendar/spring-2027'),
    ('Bowling Green State', 1, '1 to 5', 'https://www.bgsu.edu/registration-records/academic-calendars/spring-academic-calendar.html'),
    ('Kent State', 15, '15 to 21', 'https://www.kent.edu/academic-calendar'),
    ('Toledo', 8, '8 to 12', 'https://www.utoledo.edu/offices/provost/calendar/'),
    ('Akron', 22, '22 to 28', 'https://www.uakron.edu/oaa/docs/UA-Calendar-Fall-2026-Summer-2028.pdf'),
    ('Dayton', 22, '17 to 24, then Easter to the 28th', 'https://udayton.edu/academics/academic-calendar.php'),
    ('Marquette', 22, '18 to 29, with Easter', 'https://www.marquette.edu/central/registrar/2027-spring-academic-calendar.php'),
    ('DePaul', 22, '22 to 26', 'https://academics.depaul.edu/calendar/Pages/default.aspx'),
    ('Loyola Chicago', 8, '8 to 13', 'https://www.luc.edu/academics/schedules/spring/academic_calendar.shtml'),
    ('Northwestern', 22, '20 to 29', 'https://catalogs.northwestern.edu/undergraduate/academic-calendar/'),
    ('Illinois Chicago (UIC)', 22, '22 to 26', 'https://catalog.uic.edu/ucat/academic-calendar/'),
    ('Illinois State', 8, 'from noon on the 6th, back on the 15th', 'https://registrar.illinoisstate.edu/downloads/Spring%202027%20Important%20Dates%20Calendar.pdf'),
    ('Northern Illinois', 8, '7 to 14', 'https://www.niu.edu/academics/calendars/index.shtml'),
    ('Saint Louis', 8, '8 to 12', 'https://www.slu.edu/registrar/calendars/index.php'),
    ('Missouri State', 15, '13 to 21', 'https://www.missouristate.edu/Registrar/2026-2027-academic-calendar.htm'),
    ('Oklahoma State', 15, '15 to 19', 'https://catalog.okstate.edu/academic-calendar/'),
    ('SMU', 15, '15 to 21', 'https://www.smu.edu/enrollment-services/registrar/academic-calendar'),
    ('UT San Antonio', 8, '8 to 13', 'https://www.utsa.edu/registrar/files/AcademicCal.pdf'),
    ('UT Arlington', 8, '8 to 12', 'https://www.uta.edu/academics/academic-calendar/spring-2027'),
    ('North Texas', 8, '8 to 14', 'https://registrar.unt.edu/registration/spring-academic-calendar.html'),
    ('North Dakota State', 8, '8 to 12', 'https://www.ndsu.edu/onestop/dates/calendar'),
    ('Creighton', 8, '7 to 14', 'https://catalog.creighton.edu/undergraduate/academic-calendar/'),
    ('Wisconsin–Milwaukee', 22, '21 to 28', 'https://uwm.edu/secu/resources/calendars-schedules/academic-year-calendar-2026-27/'),
    ('Florida International (FIU)', 1, '1 to 7', 'https://onestop.fiu.edu/academic-calendar/copy-of-2026-2027_ems__08-11-26.pdf'),
    ('Florida Atlantic', 8, '6 to 12', 'https://www.fau.edu/registrar/calendar/'),
    ('East Carolina', 8, '7 to 14', 'https://facultysenate.ecu.edu/academic-calendars-2/spring-2027/'),
    ('UNC Charlotte', 8, '8 to 13', 'https://registrar.charlotte.edu/calendars-schedules/academic-year-fall-2025-spring-2026-2/'),
    ('Coastal Carolina', 1, '1 to 6', 'https://www.coastal.edu/registrar/'),
    ('College of Charleston', 1, 'February 27 to March 7', 'https://charleston.edu/registrar/calendar/index.php'),
    ('Old Dominion', 8, '8 to 14', 'https://www.odu.edu/academics/calendar/2026-2027'),
    ('VCU', 8, '7 to 14', 'https://academiccalendars.vcu.edu/AC_view.aspx?term=Spring+2027'),
    ('West Virginia', 15, '13 to 21', 'https://provost.wvu.edu/academic-calendar/'),
    ('Marshall', 15, '15 to 19', 'https://www.marshall.edu/academic-calendar/spring-2027-semester/'),
    ('Memphis', 8, '8 to 14', 'https://www.memphis.edu/registrar/calendars/academic/ay2627.php'),
    ('Middle Tennessee State', 8, '8 to 13', 'https://www.mtsu.edu/academic-calendar/'),
    ('UAB', 15, '15 to 21', 'https://www.uab.edu/students/academics/academic-calendar/2026-2027'),
    ('Troy', 15, '15 to 19', 'https://www.troy.edu/student-life-resources/housing/index.html'),
    ('Georgia Southern', 15, '15 to 20', 'https://www.georgiasouthern.edu/offices/registrar/academic-calendar'),
    ('Kennesaw State', 1, '1 to 7', 'https://campus.kennesaw.edu/current-students/registrar/academic-calendars.php'),
    ('Wake Forest', 8, '6 to 14', 'https://registrar.wfu.edu/calendars/'),
    ('William &amp; Mary', 15, '13 to 21', 'https://www.wm.edu/offices/registrar/catalogs-calendars-exams/ugcalendar/26-27/'),
    ('Virginia (UVA)', 8, '6 to 14', 'https://college.as.virginia.edu/calendar/2026-2027-academic-calendar'),
    ('Mississippi (Ole Miss)', 8, '6 to 14', 'https://honors.olemiss.edu/news/events-and-deadlines/'),
    ('Appalachian State', 8, '8 to 12', 'https://businessadvising.appstate.edu/'),
    ('Tulane', 22, '22 to 28', 'https://housing.tulane.edu/important-dates'),
    ('Utah State', 8, '8 to 12', 'https://www.usu.edu/calendar/academic/'),
    ('Boise State', 15, '15 to 19', 'https://www.boisestate.edu/registrar/boise-state-academic-calendars/spring-2027-academic-calendar/'),
    ('Idaho', 15, '15 to 19', 'https://catalog.uidaho.edu/calendar/'),
    ('Montana', 15, '15 to 19', 'https://www.umt.edu/provost/academiccalendar/default.php'),
    ('Montana State', 15, '15 to 19', 'https://www.montana.edu/registrar/calendar.html'),
    ('Colorado State', 15, 'from the 13th, back on the 22nd', 'https://thehub.colostate.edu/wp-content/uploads/sites/2/2025/09/Academic-Calendar-Fall-2026-to-Summer-2028.pdf'),
    ('Wyoming', 15, '15 to 19', 'https://www.uwyo.edu/registrar/_files/docs/academic-calendars/academic-administrative-calendar-full-year.pdf'),
    ('New Mexico', 15, '14 to 21', 'https://facgov.unm.edu/filestore/file:0NmvJrYn'),
    ('UNLV', 15, 'from the 15th, back on the 22nd', 'https://www.unlv.edu/event/spring-break-recess-3'),
    ('Nevada (Reno)', 22, '20 to 28', 'https://www.unr.edu/admissions/records/academic-calendar'),
    ('Northern Arizona', 15, '15 to 19', 'https://nau.edu/holidays-campus-closure/'),
    ('Denver', 22, '20 to 28', 'https://www.du.edu/sites/default/files/2026-10/2026calendar.pdf'),
    ('Hawaii (Manoa)', 15, '15 to 19', 'https://manoa.hawaii.edu/registrar/academic-calendar/spring-2027/'),
    ('Cal State Long Beach', 29, 'March 29 to April 4', 'https://www.csulb.edu/academic-affairs/academic-affairs-calendar?page=4'),
    ('Cal State Fullerton', 29, 'March 29 to April 4', 'https://apps.fullerton.edu/AcademicCalendar/AcademicYear.aspx?Year=2026'),
    ('Cal State Northridge', 15, '15 to 21', 'https://news.csun.edu/events/category/current-students/student-academic-calendar/day/2027-03-16/'),
    ('San José State', 29, 'March 29 to April 2', 'https://www.sjsu.edu/classes/calendar/2026-2027.php'),
    ('Cal Poly (San Luis Obispo)', 15, '15 to 21', 'https://registrar.calpoly.edu/academic-calendar'),
    ('Fresno State', 22, '22 to 26', 'https://academics.fresnostate.edu/about/calendars/current.html'),
    ('Sacramento State', 22, '22 to 26', 'https://catalog.csus.edu/academic-calendar/'),
    ('UC Irvine', 22, '22 to 26', 'https://reg.uci.edu/calendars/quarterly/2026-2027/quarterly26-27.html'),
    ('UC Riverside', 22, '22 to 27', 'https://registrar.ucr.edu/calendar'),
    ('UC Davis', 22, 'finals end on the 19th, classes start on the 29th', 'https://www.ucdavis.edu/sites/default/files/media/documents/uc-davis-poster-calendar-2026-2027-online.pdf'),
    ('UC Santa Cruz', 22, 'finals end on the 19th, classes start on the 29th', 'https://registrar.ucsc.edu/calendars-resources/academic-calendar/'),
    ('Stanford', 22, 'exams end on the 19th, classes start on the 29th', 'https://studentservices.stanford.edu/calendar-events/academic-calendars/stanford-academic-calendar-2026-2027'),
    ('Portland State', 22, 'finals end on the 20th, classes start on the 29th', 'https://www.pdx.edu/registration/sites/registration.web.wdt.pdx.edu/files/2026-09/Academic_Calendar_2026-27.pdf'),
]
COLLEGES += [(n, w, d, u) for n, _, w, d, u in MORE]
assert len({c[0] for c in COLLEGES}) == len(COLLEGES)
TOTAL = len(COLLEGES)
COUNT = {w: sum(c[1] == w for c in COLLEGES) for w in (1, 8, 15, 22, 29)}
WEEKS = [(1, 'Week of March 1'), (8, 'Week of March 8'), (15, 'Week of March 15'), (22, 'Week of March 22'), (29, 'Week of March 29')]

STATES = {
    'California': 'Berkeley (UC)|Cal Poly (San Luis Obispo)|Cal State Fullerton|Cal State Long Beach|Cal State Northridge|Fresno State|Sacramento State|San Diego State|San José State|Southern California (USC)|Stanford|UC Davis|UC Irvine|UC Riverside|UC San Diego|UC Santa Barbara|UC Santa Cruz|UCLA',
    'Florida': 'Central Florida (UCF)|Florida|Florida Atlantic|Florida International (FIU)|Florida State|Miami (Florida)|South Florida (USF)',
    'Georgia': 'Georgia|Georgia Southern|Georgia Tech|Kennesaw State',
    'Illinois': 'DePaul|Illinois (Urbana-Champaign)|Illinois Chicago (UIC)|Illinois State|Loyola Chicago|Northern Illinois|Northwestern',
    'Massachusetts': 'Boston College|Boston University|Harvard College|MIT|Massachusetts (Amherst)|Northeastern|Tufts|UMass Lowell',
    'Michigan': 'Central Michigan|Grand Valley State|Michigan (Ann Arbor)|Michigan State|Wayne State|Western Michigan',
    'New York': 'Binghamton|Columbia|Cornell|Fordham|Hofstra|New York University|RIT|Stony Brook|Syracuse',
    'North Carolina': 'Appalachian State|Duke|East Carolina|NC State|North Carolina (Chapel Hill)|UNC Charlotte|Wake Forest',
    'Ohio': 'Akron|Bowling Green State|Case Western Reserve|Cincinnati|Dayton|Kent State|Miami (Ohio)|Ohio State|Ohio University|Toledo',
    'Pennsylvania': 'Drexel|Penn|Penn State|Pittsburgh|Temple|Villanova',
    'South Carolina': 'Clemson|Coastal Carolina|College of Charleston|South Carolina',
    'Tennessee': 'Memphis|Middle Tennessee State|Tennessee (Knoxville)|Vanderbilt',
    'Texas': 'Houston|North Texas|SMU|TCU|Texas A&amp;M|Texas State|Texas Tech|Texas at Austin|UT Arlington|UT San Antonio',
    'Virginia': 'George Mason|James Madison|Old Dominion|VCU|Virginia (UVA)|Virginia Tech|William &amp; Mary',
}
for k, v in {'Alabama': 'Alabama|Auburn|Troy|UAB', 'Arizona': 'Arizona|Arizona State|Northern Arizona', 'Colorado': 'Colorado (Boulder)|Colorado State|Denver', 'Connecticut': 'Connecticut (UConn)|Quinnipiac', 'Indiana': 'Ball State|Indiana (Bloomington)|Notre Dame|Purdue', 'Kentucky': 'Kentucky|Louisville', 'Louisiana': 'LSU|Tulane', 'Maryland and Washington, DC': 'George Washington|Georgetown|Howard|Johns Hopkins|Maryland (College Park)|Towson', 'Minnesota': 'Minnesota (Twin Cities)', 'Missouri': 'Missouri|Missouri State|Saint Louis', 'New Jersey': 'Montclair State|Princeton|Rowan|Rutgers', 'Oregon and Washington': 'Oregon|Oregon State|Portland State|Washington (Seattle)|Washington State', 'Utah': 'Utah|Utah State', 'Wisconsin': 'Marquette|Wisconsin–Madison|Wisconsin–Milwaukee'}.items():
    STATES[k] = v
CODES = {'AL': 'Alabama', 'AZ': 'Arizona', 'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut', 'DC': 'Maryland and Washington, DC', 'FL': 'Florida', 'GA': 'Georgia', 'IL': 'Illinois', 'IN': 'Indiana', 'KY': 'Kentucky', 'LA': 'Louisiana', 'MA': 'Massachusetts', 'MD': 'Maryland and Washington, DC', 'MI': 'Michigan', 'MN': 'Minnesota', 'MO': 'Missouri', 'NC': 'North Carolina', 'NJ': 'New Jersey', 'NY': 'New York', 'OH': 'Ohio', 'OR': 'Oregon and Washington', 'PA': 'Pennsylvania', 'SC': 'South Carolina', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VA': 'Virginia', 'WA': 'Oregon and Washington', 'WI': 'Wisconsin'}
for k, codes, names in (('Arkansas', 'AR', 'Arkansas'), ('Iowa', 'IA', 'Iowa|Iowa State'), ('Kansas', 'KS', 'Kansas|Kansas State'), ('Oklahoma', 'OK', 'Oklahoma|Oklahoma State'), ('Nebraska', 'NE', 'Nebraska (Lincoln)|Creighton'), ('Mississippi', 'MS', 'Mississippi State|Mississippi (Ole Miss)'), ('North and South Dakota', 'ND SD', 'North Dakota State'), ('Idaho, Montana and Wyoming', 'ID', 'Boise State|Idaho|Montana|Montana State|Wyoming'), ('Nevada and New Mexico', 'NM', 'New Mexico|UNLV|Nevada (Reno)'), ('Maine, New Hampshire, Rhode Island and Vermont', '', 'Brown|Maine (Orono)|New Hampshire|Providence College|Rhode Island|Vermont')):
    STATES[k] = names
    CODES.update({c: k for c in codes.split()})
for n, s, *_ in MORE:
    if s in CODES:
        STATES[CODES[s]] += '|' + n
STATES = {k: v for k, v in sorted(STATES.items()) if v.count('|') >= 2}
WEEK_OF = {c[0]: c[1] for c in COLLEGES}
def state(names):
    names = names.split('|')
    return '. '.join(f'<strong>March {w}:</strong> ' + ', '.join(sorted(n for n in names if WEEK_OF[n] == w)) for w in (1, 8, 15, 22, 29) if any(WEEK_OF[n] == w for n in names))
BY_STATE = '<ul>' + ''.join(f'<li><strong>{k}.</strong> {state(v)}.</li>' for k, v in STATES.items() ) + '</ul>'

def options(picked):
    named = ''.join(f'<option value="{w}"{" selected" if n == picked else ""}{" data-long" if "two weeks" in d else ""}>{n}</option>' for n, w, d, _ in sorted(COLLEGES))
    other = ''.join(f'<option value="{w}">Week of March {w}</option>' for w in (1, 8, 15, 22, 29))
    two_year = ''.join(f'<option value="{w}">{n}</option>' for n, _, w, *_ in sorted(CC))
    return f'<optgroup label="Not listed? Pick your week">{other}</optgroup><optgroup label="Community colleges">{two_year}</optgroup><optgroup label="Colleges">{named}</optgroup>'

def listed(week):
    return ''.join(f'<li><a href="{u}" rel="noopener">{n}</a>: {d}</li>' for n, w, d, u in sorted(COLLEGES) if w == week)

# Two-year colleges keep their own list, so TOTAL stays the four-year count.
def two_year(week):
    return ''.join(f'<li><a href="{u}" rel="noopener">{n}</a> ({s}): {d}</li>' for n, s, w, d, u in sorted(CC) if w == week)
CC_LISTS = ''.join(f'<h3>{t}: {sum(c[2] == w for c in CC)} community colleges</h3><ul class="dates" style="columns:2 240px">{two_year(w)}</ul>' for w, t in WEEKS if any(c[2] == w for c in CC))
CC_TOP = max(WEEKS, key=lambda x: sum(c[2] == x[0] for c in CC))[1].replace('Week of ', '')
LISTS = ''.join(f'<h3>{t}: {COUNT[w]} colleges</h3><ul class="dates" style="columns:2 240px">{listed(w)}</ul>' for w, t in WEEKS)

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
const long=s=>'long' in s.selectedOptions[0].dataset?7:0,named=s=>s.selectedOptions[0].parentNode.label.endsWith('olleges')?s.selectedOptions[0].text:'';
const show=()=>{{const a=+$('mine').value,b=+$('theirs').value,endA=a+6+long($('mine')),endB=b+6+long($('theirs')),from=Math.max(a,b)-2,to=Math.min(endA,endB),days=to-from+1,both=day(from)+' to '+day(to),me=named($('mine')),friend=named($('theirs'));
 const head=days>6?(a===b?'Same week. Go together.':'You share a week. Go together.'):days>0?'You share one weekend: '+day(from)+' and '+day(to)+'.':'No days in common.';
 const tip=days>6?'You’re both off '+both+', counting the weekends.':days>0?'One break ends as the other begins. Meet for those two days, or each find someone on your own week.':'You’re off '+day(a-2)+' to '+day(endA)+'. They’re off '+day(b-2)+' to '+day(endB)+'. Save the big trip for May, and find someone on your week for this one.';
 const dates=[me,friend].filter((n,i,l)=>n&&l.indexOf(n)===i).map(n=>[...document.querySelectorAll('.dates li')].find(l=>l.firstChild.textContent===n)).filter(Boolean).map(l=>{{const p=el('p');p.append(...[...l.childNodes].map(n=>n.cloneNode(true)));const d=p.lastChild.textContent;if(!/March|Feb/.test(d))p.lastChild.textContent=/^: \\d/.test(d)?d.replace(': ',': March '):d.replace(/the (\\d+)/,'March $1');return p}});
 const same=[...$('mine').querySelectorAll('optgroup:last-child option')].filter(o=>+o.value===a&&o.text!==me&&o.text!==friend).map(o=>o.text);
 $('match').replaceChildren(el('strong',{{className:'big',textContent:head}}),el('p',{{textContent:tip,style:'margin-top:8px'}}),...dates,el('p',{{textContent:same.length?same.length+' other colleges on our list are off that week: '+same.slice(0,12).join(', ')+(same.length>12?' and more, all listed below.':'.'):'No other college on our list has your week. There are plenty we haven’t listed.'}}))}};
$('weeks').oninput=show;
$('weeks').onsubmit=e=>{{e.preventDefault();const w=$('when');w.value='the week of '+day(+$('mine').value);w.dispatchEvent(new Event('input',{{bubbles:true}}));$('tool').scrollIntoView();w.focus({{preventScroll:true}})}};addEventListener('DOMContentLoaded',show);show();
}}
</script>'''

# How busy each week is: colleges here, school districts from districts.py.
def busy():
    top = max(COUNT.values())
    rows = ''
    for w, t in WEEKS:
        schools = districts.WEEKLY[districts.D.date(2027, 3, 1) + districts.D.timedelta(w - 1)]
        rows += f'<tr><th scope="row">{t.replace("Week of ", "")}</th><td>{COUNT[w]}<br><span aria-hidden="true" style="display:block;height:8px;border-radius:4px;background:var(--teal);width:{max(3, round(100 * COUNT[w] / top))}%"></span></td><td>{schools}</td></tr>'
    return f'<table><thead><tr><th scope="col">Week of</th><th scope="col">Colleges off, of {TOTAL}</th><th scope="col">School districts off, of {len(districts.US)}</th></tr></thead><tbody>{rows}</tbody></table>'
BUSY = busy()
