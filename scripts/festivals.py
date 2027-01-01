"""2027 festival dates. Each was read on the festival's own site on January 1, 2027."""

# name, region, place, dates, page, camping, note
FESTIVALS = [
    ('Mobile Mardi Gras', 'US', 'Mobile, Alabama', 'January 22 to February 9', 'https://mobilecarnivalmuseum.com/parade-schedule/', False, 'Since 1703, and good with kids'),
    ('Venice Carnival', 'EU', 'Venice, Italy', 'January 23 to February 9', 'https://carnevale.venezia.it/en/', False, 'Masks. The water parade is January 24'),
    ('Mardi Gras Galveston', 'US', 'Galveston, Texas', 'January 29 to February 9', 'https://www.visitgalveston.com/events/annual-events/mardi-gras/', False, 'On the beach'),
    ('New Orleans Mardi Gras', 'US', 'New Orleans, Louisiana', 'February 3 to 9', 'https://www.neworleans.com/events/holidays-seasonal/mardi-gras/the-ultimate-mardi-gras-guide/', False, 'Parades every night that week. The street parades are free'),
    ('Rio Carnival', 'BR', 'Rio de Janeiro, Brazil', 'February 7 to 9', 'https://liesa.org.br/', False, 'The main samba parades. The champions’ parade is February 13'),
    ('South by Southwest', 'US', 'Austin, Texas', 'March 15 to 21', 'https://www.sxsw.com/', False, ''),
    ('National Cherry Blossom Festival', 'US', 'Washington, DC', 'March 20 to April 11', 'https://nationalcherryblossomfestival.org/', False, 'The festival’s 100-year party. The parade is April 10'),
    ('Ultra', 'US', 'Miami, Florida', 'March 26 to 28', 'https://ultramusicfestival.com/', False, ''),
    ('Country Thunder Arizona', 'US', 'Florence, Arizona', 'April 8 to 11', 'https://www.countrythunder.com/az', True, 'Country'),
    ('Coachella', 'US', 'Indio, California', 'April 9 to 11, and 16 to 18', 'https://www.coachella.com/', True, ''),
    ('New Orleans Jazz Fest', 'US', 'New Orleans, Louisiana', 'April 22 to May 2', 'https://www.nojazzfest.com/', False, 'Two long weekends'),
    ('Stagecoach', 'US', 'Indio, California', 'April 23 to 25', 'https://www.stagecoachfestival.com/', True, 'Country'),
    ('Rolling Loud Florida', 'US', 'Orlando, Florida', 'May 7 to 9', 'https://florida.rollingloud.com/', False, 'Hip-hop'),
    ('EDC Las Vegas', 'US', 'Las Vegas, Nevada', 'May 14 to 16, and 21 to 23', 'https://lasvegas.edc.com/', True, 'Dance. Agree which weekend before anybody books'),
    ('Sand In My Boots', 'US', 'Gulf Shores, Alabama', 'May 21 to 23', 'https://www.sandinmybootsfest.com/', False, 'Country'),
    ('Lightning in a Bottle', 'US', 'Buena Vista Lake, California', 'May 26 to 30', 'https://www.libfestival.org/', True, ''),
    ('BottleRock', 'US', 'Napa, California', 'May 28 to 30', 'https://www.bottlerocknapavalley.com/', False, ''),
    ('Movement', 'US', 'Detroit, Michigan', 'May 29 to 31', 'https://movementfestival.com/', False, 'Techno'),
    ('Primavera Sound', 'EU', 'Barcelona, Spain', 'June 2 to 6', 'https://www.primaverasound.com/en/barcelona/tickets', False, ''),
    ('Download', 'UK', 'Donington Park, England', 'June 9 to 13', 'https://downloadfestival.co.uk/', True, 'Rock and metal. Most camping tickets are sold out'),
    ('CMA Fest', 'US', 'Nashville, Tennessee', 'June 10 to 13', 'https://cmafest.com/', False, 'Country'),
    ('Governors Ball', 'US', 'New York City', 'June 11 to 13', 'https://www.governorsballmusicfestival.com/', False, ''),
    ('Telluride Bluegrass', 'US', 'Telluride, Colorado', 'June 17 to 20', 'https://bluegrass.com/telluride', True, ''),
    ('Isle of Wight Festival', 'UK', 'Isle of Wight, England', 'June 17 to 20', 'https://isleofwightfestival.com/', True, ''),
    ('Glastonbury', 'UK', 'Somerset, England', 'June 23 to 27', 'https://www.glastonburyfestivals.co.uk/info/', True, 'Sold out, with a resale in spring. Tickets carry your photo, so you can’t use a stranger’s'),
    ('Electric Forest', 'US', 'Rothbury, Michigan', 'June 24 to 27', 'https://www.electricforest.com/', True, ''),
    ('High Sierra', 'US', 'Grass Valley, California', 'July 1 to 4', 'https://www.highsierramusic.com/', True, 'In a new place'),
    ('Rock Werchter', 'EU', 'Werchter, Belgium', 'July 1 to 4', 'https://www.rockwerchter.be/en/', True, ''),
    ('Mad Cool', 'EU', 'Madrid, Spain', 'July 7 to 10', 'https://madcoolfestival.es/noticia/line-up-mad-cool-by-zurich-2027', False, ''),
    ('Country Thunder Saskatchewan', 'CA', 'Craven, Canada', 'July 8 to 11', 'https://www.countrythunder.com/sk', True, 'Country'),
    ('NOS Alive', 'EU', 'Lisbon, Portugal', 'July 8 to 10', 'https://nosalive.com/en/', False, ''),
    ('Calgary Stampede', 'CA', 'Calgary, Canada', 'July 9 to 18', 'https://www.calgarystampede.com/', False, 'Rodeo and concerts'),
    ('Country Thunder Wisconsin', 'US', 'Twin Lakes, Wisconsin', 'July 15 to 18', 'https://www.countrythunder.com/wi', True, 'Country'),
    ('Tomorrowland', 'EU', 'Boom, Belgium', 'July 16 to 18, and 23 to 25', 'https://www.tomorrowland.com/', True, 'Dance. Main ticket sale is February 13'),
    ('Latitude', 'UK', 'Suffolk, England', 'July 22 to 25', 'https://www.latitudefestival.com/', True, ''),
    ('Newport Folk', 'US', 'Newport, Rhode Island', 'July 23 to 25', 'https://newportfolk.org/', False, ''),
    ('Fuji Rock', 'JP', 'Naeba, Japan', 'July 23 to 25', 'https://en.fujirockfestival.com/', False, ''),
    ('Osheaga', 'CA', 'Montreal, Canada', 'July 30 to August 1', 'https://osheaga.com/en', False, ''),
    ('Untold', 'EU', 'Cluj-Napoca, Romania', 'August 5 to 8', 'https://untold.com/', False, 'Dance'),
    ('Outside Lands', 'US', 'San Francisco, California', 'August 6 to 8', 'https://sfoutsidelands.com/', False, ''),
    ('Edinburgh Fringe', 'UK', 'Edinburgh, Scotland', 'August 6 to 30', 'https://www.edfringe.com/', False, 'Comedy and theater. Book a bed first'),
    ('Sziget', 'EU', 'Budapest, Hungary', 'August 10 to 14', 'https://szigetfestival.com/en/', True, ''),
    ('Boomtown', 'UK', 'Hampshire, England', 'August 11 to 15', 'https://www.boomtownfair.co.uk/', True, ''),
    ('Green Man', 'UK', 'Bannau Brycheiniog, Wales', 'August 19 to 22', 'https://www.greenman.net/tickets/', True, 'Sold out, with an official resale'),
    ('Pukkelpop', 'EU', 'Hasselt, Belgium', 'August 19 to 22', 'https://www.pukkelpop.be/en/info', True, ''),
    ('Creamfields', 'UK', 'Cheshire, England', 'August 26 to 29', 'https://creamfields.com/', True, 'Dance'),
    ('Reading', 'UK', 'Reading, England', 'August 26 to 29', 'https://www.readingfestival.com/', True, ''),
    ('Leeds', 'UK', 'Bramham Park, England', 'August 26 to 29', 'https://www.leedsfestival.com/', False, ''),
    ('Burning Man', 'US', 'Black Rock Desert, Nevada', 'August 29 to September 6', 'https://burningman.org/black-rock-city/black-rock-city-2027/', True, 'You bring everything, water included'),
    ('End of the Road', 'UK', 'Dorset and Wiltshire, England', 'September 2 to 5', 'https://endoftheroadfestival.com/faqs/', True, ''),
    ('Oktoberfest', 'EU', 'Munich, Germany', 'September 18 to October 3', 'https://www.oktoberfest.de/en', False, 'Beer, and beds that sell out'),
    ('Austin City Limits', 'US', 'Austin, Texas', 'October 1 to 3, and 8 to 10', 'https://www.aclfestival.com/', False, ''),
    ('Albuquerque Balloon Fiesta', 'US', 'Albuquerque, New Mexico', 'October 2 to 10', 'https://www.balloonfiesta.com/plan-your-visit/faqs/', False, 'Hot air balloons, very early in the morning'),
    ('Rolling Loud California', 'US', 'San Bernardino, California', 'December 10 to 12', 'https://cali.rollingloud.com/', False, 'Hip-hop'),
]
REGIONS = [('US', 'United States'), ('CA', 'Canada'), ('UK', 'United Kingdom'), ('EU', 'Rest of Europe'), ('JP', 'Japan'), ('BR', 'Brazil')]

def row(f):
    name, region, place, dates, url, camping, note = f
    extra = '. '.join(x for x in ('You can camp' if camping else '', note) if x)
    return f'<tr data-r="{region}"{" data-c" if camping else ""}><td>{dates}</td><th scope="row"><a href="{url}" rel="noopener">{name}</a><br><span style="font-weight:400">{place}</span></th><td>{extra}</td></tr>'

LIST = '''<form class="tool" id="pick" aria-label="Festival filter"><div class="pair"><div><label for="place">Where</label><select id="place"><option value="">Anywhere</option>''' + ''.join(f'<option value="{k}">{v}</option>' for k, v in REGIONS) + '''</select></div><div><label for="month">When</label><select id="month"><option value="">Any month</option>''' + ''.join(f'<option>{m}</option>' for m in ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'December')) + '''</select></div></div><label class="tick"><input type="checkbox" id="camp"> Only ones where you can camp</label><p id="count" role="status" style="margin:8px 0 0"></p></form>
<table id="fests"><thead><tr><th scope="col">2027 dates</th><th scope="col">Festival</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(map(row, FESTIVALS)) + '''</tbody></table>
<script>
{
const $=i=>document.getElementById(i),rows=[...document.querySelectorAll('#fests tbody tr')];
const show=()=>{let n=0;rows.forEach(t=>{const on=(!$('place').value||t.dataset.r===$('place').value)&&(!$('month').value||t.cells[0].textContent.includes($('month').value))&&(!$('camp').checked||'c' in t.dataset);t.hidden=!on;n+=on});$('count').textContent=n?n+(n===1?' festival':' festivals')+', in date order.':'None on our list. Try another month or place.'};
$('pick').oninput=show;$('pick').onsubmit=e=>e.preventDefault();show();
}
</script>'''
