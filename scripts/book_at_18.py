"""What you can book at 18, 19 and 20. Each company's own page, January 1, 2027."""
R = [
    # kind, company, age to do it alone, page, note, what someone younger than that can do
    ('Cruises', 'Virgin Voyages', 18, 'https://www.virginvoyages.com/faq/before-you-sail/pre-voyage-policies', 'You must be 18 to book and to sail. Everyone on board is an adult.', ''),
    ('Cruises', 'Margaritaville at Sea', 18, 'https://www.margaritavilleatsea.com/faqs/safety/what-are-the-minimum-age-requirements-to-sail', 'The person who books has to be 18 on the day it sails.', ''),
    ('Cruises', 'Disney Cruise Line', 18, 'https://disneycruise.disney.go.com/contracts-terms-safety/terms-conditions/united-states/', 'Under 18s without a parent need someone of 21 in the cabin. Its US terms ask for nobody older once you’re 18.', ''),
    ('Cruises', 'Marella Cruises, UK', 18, 'https://www.tui.co.uk/destinations/faq/cruises/before-you-go-on-your-marella-cruise/how-old-do-i-need-to-be-to-go-on-a-marella-cruise-on-my-own', 'Except Caribbean routes that stop in the US Virgin Islands, where it’s 21.', ''),
    ('Cruises', 'Royal Caribbean', 21, 'https://www.royalcaribbean.com/faq/questions/international-age-policy', '21 from North America. 18 from Europe, Asia, South America, Australia and New Zealand.', 'Sail from Europe, Asia, South America, Australia or New Zealand, or share a cabin with someone who’s 21.'),
    ('Cruises', 'Celebrity', 21, 'https://www.celebritycruises.com/faqs/manage-plan', '21 from North America. 18 from Europe, Asia, South America, Australia and New Zealand.', 'Sail from Europe, Asia, South America, Australia or New Zealand, or share a cabin with someone who’s 21.'),
    ('Cruises', 'Norwegian', 21, 'https://www.ncl.com/sites/default/files/US_EN_Guest_Ticket_Contract_February_2026.pdf', '', 'You need someone of 21 in your cabin or the one next door, who takes responsibility for you.'),
    ('Cruises', 'Carnival', 21, 'https://www.carnival.com/about-carnival/legal-notice/ticket-contract', '', 'You need a parent, guardian, husband or wife, or a relative of 25 or over. A friend won’t do.'),
    ('Cruises', 'Princess', 21, 'https://www.princess.com/legal/passage-contract/plc', '', 'You can’t book. You can share a cabin with someone who’s 21.'),
    ('Cruises', 'Holland America', 21, 'https://www.hollandamerica.com/en/us/legal-privacy/cruise-contract', '', 'You can’t book. You can share a cabin with someone who’s 21.'),
    ('Places to stay', 'Airbnb', 18, 'https://www.airbnb.com/help/article/3047', 'In the US, a host can set a minimum age of up to 25 for the person booking. Read the listing first.', ''),
    ('Places to stay', 'Motel 6 and Studio 6', 18, 'https://www.motel6.com/pages/policies/reservation-policies/', 'Some locations want 19, 20 or 21. Bring photo ID.', ''),
    ('Places to stay', 'Disney World resort hotels', 18, 'https://disneyworld.disney.go.com/terms-conditions-package-2025/', 'That’s in Disney’s 2025 package terms, the latest we found.', ''),
    ('Places to stay', 'Universal Orlando hotels', 21, 'https://www.loewshotels.com/terra-luna-resort', '', 'You can book with active military ID.'),
    ('Places to stay', 'InTown Suites', 21, 'https://www.intownsuites.com/faq/', '', 'You can rent a room with military ID.'),
    ('Places to stay', 'HI USA hostels', 18, 'https://www.hiusa.org/new-to-hostels', 'No upper age limit.', ''),
    ('Places to stay', 'a&amp;o hostels, Europe', 18, 'https://www.aohostels.com/en/services/faq/', 'For a bed in a shared room.', ''),
    ('Rental cars, US', 'Hertz', 20, 'https://www.hertz.com/us/en/products-and-services/value-added-services/united-states/young-renters', 'There’s a daily fee until you’re 25.', 'It’s 18 in New York and Michigan, and 19 in Alabama and Nebraska.'),
    ('Rental cars, US', 'Enterprise', 21, 'https://www.enterprise.com/en/car-rental-faqs/us-renter-requirements/car-rental-under-25.html', 'About $25 a day extra until you’re 25.', 'It’s 18 in New York and Michigan. In Michigan that’s $34 a day extra.'),
    ('Rental cars, US', 'Avis', 21, 'https://www.avis.com/en/help/usa-faqs/age-requirements', 'There’s a daily fee until you’re 25.', 'It’s 18 in New York, for $84 a day extra, and in Michigan, for $41.'),
    ('Rental cars, US', 'Budget', 21, 'https://www.budget.com/en/help/usa-faqs/age-to-rent', '$27 a day extra at most locations until you’re 25.', 'It’s 18 in New York and Michigan, for a bigger fee.'),
    ('Group tours', 'Contiki', 18, 'https://www.contiki.com/', 'Most trips are for 18 to 35.', ''),
    ('Group tours', 'EF Ultimate Break', 18, 'https://www.efultimatebreak.com/faq/booking-conditions', 'For 18 to 35.', ''),
    ('Group tours', 'G Adventures 18-to-Thirtysomethings', 18, 'https://www.gadventures.com/faqs/', 'For 18 to 39.', ''),
    ('Group tours', 'Intrepid 18 to 35s', 18, 'https://www.intrepidtravel.com/us/special-conditions', 'For 18 to 35 on the first day.', ''),
    ('Trains and buses', 'Amtrak', 16, 'https://www.amtrak.com/unaccompanied-minors-policy', '', ''),
    ('Trains and buses', 'Greyhound', 16, 'https://www.greyhound.com/children-traveling', '', ''),
]
ALL = {k: [r for r in R if r[0] == k] for k in dict.fromkeys(r[0] for r in R)}
TOOL = '''<form class="tool" id="tool" aria-label="What you can book at your age"><label for="age">How old will you be on the day?</label><select id="age"><option>18</option><option>19</option><option>20</option><option value="21">21 to 24</option></select><div id="out" role="status"></div><p class="acts"><button type="submit" class="btn dark">Copy for the group chat</button></p><p id="said" role="status"></p></form>
<script>
{
const $=i=>document.getElementById(i);let yes=[];
const show=()=>{const a=+$('age').value;yes=[];$('said').textContent='';
 document.querySelectorAll('tr[data-a]').forEach(r=>{const ok=a>=+r.dataset.a,c=r.cells[1];c.querySelector('b').textContent=ok?'Yes.':'Not alone.';c.querySelector('.if').hidden=!!ok||!c.querySelector('.if').textContent;c.querySelector('.ok').hidden=!ok;if(ok)yes.push(r.cells[0].textContent)});
 const s=document.createElement('strong');s.textContent='At '+(a===21?'21 to 24':a)+', '+yes.length+' of the '+document.querySelectorAll('tr[data-a]').length+' companies below take you on your own.';$('out').replaceChildren(s)};
$('age').onchange=show;
$('tool').onsubmit=async e=>{e.preventDefault();const t='What we can book at '+(+$('age').value===21?'21 to 24':$('age').value)+' without anyone older:\\n'+yes.map(x=>'• '+x).join('\\n')+'\\n\\nRules and links: https://roamsquad.app/what-can-you-book-at-18/';
 if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({text:t})}catch{}return}
 try{await navigator.clipboard.writeText(t);$('said').textContent='Copied. Paste it into the group chat.'}catch{const a=Object.assign(document.createElement('textarea'),{value:t,rows:8,readOnly:true,ariaLabel:'Copy this'});a.style.width='100%';$('said').replaceChildren(a);a.select()}};
addEventListener('DOMContentLoaded',show);
}
</script>'''
def table(kind):
    return '<table><thead><tr><th scope="col">Company</th><th scope="col">On your own?</th></tr></thead><tbody>' + ''.join(
        f'<tr data-a="{a}"><th scope="row"><a href="{u}" rel="noopener">{n}</a></th><td><b>From {a}.</b> <span class="ok">{x}</span> <span class="if">{y}</span></td></tr>' for _, n, a, u, x, y in ALL[kind]) + '</tbody></table>'
