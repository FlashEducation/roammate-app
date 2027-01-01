"""Makes the Excel and Word templates people download, in docs/files/. Run by hand after changing one:
python3 scripts/template_files.py   (needs python-docx for the Word files)"""
import datetime, pathlib, zipfile
from xml.sax.saxutils import escape

OUT = pathlib.Path(__file__).resolve().parent.parent / 'docs' / 'files'
SITE = 'roamsquad.app'
WHEN = (2027, 1, 1, 12, 0, 0)  # so the same content always makes the same file

# Cell looks, in the order they're written to the styles part.
LOOKS = ['plain', 'title', 'note', 'head', 'input', 'date', 'example', 'sum', 'sumbold', 'money', 'label', 'big', 'inputdate', 'check', 'cents', 'sumcents', 'bold', 'sum1']
def styles():
    font = lambda size, color='FF151B2B', bold='', ital='': f'<font>{bold}{ital}<sz val="{size}"/><color rgb="{color}"/><name val="Arial"/><family val="2"/></font>'
    fonts = [font(11), font(18, bold='<b/>'), font(10, 'FF5B6478'), font(11, 'FFFFFFFF', '<b/>'), font(11, 'FF0000FF'), font(10, 'FF5B6478', ital='<i/>'), font(11, bold='<b/>'), font(14, bold='<b/>')]
    fills = ['<fill><patternFill patternType="none"/></fill>', '<fill><patternFill patternType="gray125"/></fill>'] + [f'<fill><patternFill patternType="solid"><fgColor rgb="{c}"/><bgColor indexed="64"/></patternFill></fill>' for c in ('FF151B2B', 'FFFFF9DB', 'FFEAF8FD')]
    line = '<left style="thin"><color rgb="FFD5DAE3"/></left><right style="thin"><color rgb="FFD5DAE3"/></right><top style="thin"><color rgb="FFD5DAE3"/></top><bottom style="thin"><color rgb="FFD5DAE3"/></bottom><diagonal/>'
    x = lambda fo, fi=0, bo=0, nf=0, al='vertical="center" wrapText="1"': f'<xf numFmtId="{nf}" fontId="{fo}" fillId="{fi}" borderId="{bo}" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment {al}/></xf>'
    flat = 'vertical="center"'
    xfs = [x(0), x(1, al=flat), x(2, al=flat), x(3, 2, 1), x(4, 3, 1), x(0, 0, 1, 164), x(5, 0, 1), x(0, 4, 1, 3), x(6, 4, 1, 3), x(4, 3, 1, 3), x(0, 0, 1), x(7, 4, 1, 3), x(4, 3, 1, 164), x(4, 3, 1, al='horizontal="center" vertical="center"'), x(4, 3, 1, 4), x(0, 4, 1, 4), x(6, 4, 1), x(0, 4, 1, 165)]
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><numFmts count="2"><numFmt numFmtId="164" formatCode="ddd, mmm d"/><numFmt numFmtId="165" formatCode="0.0"/></numFmts><fonts count="{len(fonts)}">{"".join(fonts)}</fonts><fills count="{len(fills)}">{"".join(fills)}</fills><borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border><border>{line}</border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="{len(xfs)}">{"".join(xfs)}</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'

def serial(d): return (d - datetime.date(1899, 12, 30)).days
def col(n): return chr(65 + n)

class Sheet:
    def __init__(self, name, widths, freeze=0, landscape=True):
        self.name, self.widths, self.freeze, self.landscape, self.rows, self.lists = name, widths, freeze, landscape, [], []
    def add(self, *cells, high=None):
        """Each cell is None, or (look, value) or (look, '=formula', the answer)."""
        self.rows.append((cells, high)); return len(self.rows)
    def xml(self, first):
        out = []
        for r, (cells, high) in enumerate(self.rows, 1):
            cs = ''
            for c, cell in enumerate(cells):
                if cell is None: continue
                look, v = cell[0], cell[1]; at = f'r="{col(c)}{r}" s="{LOOKS.index(look)}"'
                if isinstance(v, datetime.date): v = serial(v)
                if v in ('', None): cs += f'<c {at}/>'
                elif isinstance(v, str) and v.startswith('='): cs += f'<c {at}{" t=" + chr(34) + "str" + chr(34) if isinstance(cell[2], str) else ""}><f>{escape(v[1:])}</f><v>{cell[2]}</v></c>'
                elif isinstance(v, str): cs += f'<c {at} t="inlineStr"><is><t xml:space="preserve">{escape(v)}</t></is></c>'
                else: cs += f'<c {at}><v>{v}</v></c>'
            out.append(f'<row r="{r}"{f" ht={chr(34)}{high}{chr(34)} customHeight={chr(34)}1{chr(34)}" if high else ""}>{cs}</row>')
        pane = f'<pane ySplit="{self.freeze}" topLeftCell="A{self.freeze + 1}" activePane="bottomLeft" state="frozen"/>' if self.freeze else ''
        lists = f'<dataValidations count="{len(self.lists)}">' + ''.join(f'<dataValidation type="list" allowBlank="1" sqref="{ref}"><formula1>{o if isinstance(o, str) else chr(34) + ",".join(o) + chr(34)}</formula1></dataValidation>' for ref, o in self.lists) + '</dataValidations>' if self.lists else ''
        return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetPr><pageSetUpPr fitToPage="1"/></sheetPr><sheetViews><sheetView showGridLines="0"{" tabSelected=" + chr(34) + "1" + chr(34) if first else ""} workbookViewId="0">{pane}</sheetView></sheetViews><sheetFormatPr defaultRowHeight="18" customHeight="1"/><cols>{"".join(f"<col min={chr(34)}{i}{chr(34)} max={chr(34)}{i}{chr(34)} width={chr(34)}{w}{chr(34)} customWidth={chr(34)}1{chr(34)}/>" for i, w in enumerate(self.widths, 1))}</cols><sheetData>{"".join(out)}</sheetData>{lists}<pageMargins left="0.5" right="0.5" top="0.5" bottom="0.5" header="0.3" footer="0.3"/><pageSetup orientation="{"landscape" if self.landscape else "portrait"}" fitToWidth="1" fitToHeight="0"/></worksheet>'

def book(path, title, sheets):
    kind, rel = 'application/vnd.openxmlformats-officedocument.spreadsheetml', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    head, n = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', range(1, len(sheets) + 1)
    parts = {
        '[Content_Types].xml': f'{head}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="{kind}.sheet.main+xml"/>' + ''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="{kind}.worksheet+xml"/>' for i in n) + f'<Override PartName="/xl/styles.xml" ContentType="{kind}.styles+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>',
        '_rels/.rels': f'{head}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="{rel}/officeDocument" Target="xl/workbook.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>',
        'docProps/core.xml': f'{head}<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{escape(title)}</dc:title><dc:creator>Roamsquad</dc:creator></cp:coreProperties>',
        'xl/workbook.xml': f'{head}<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="{rel}"><sheets>' + ''.join(f'<sheet name="{escape(s.name)}" sheetId="{i}" r:id="rId{i}"/>' for i, s in enumerate(sheets, 1)) + '</sheets><calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>',
        'xl/_rels/workbook.xml.rels': f'{head}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(f'<Relationship Id="rId{i}" Type="{rel}/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in n) + f'<Relationship Id="rId{len(sheets) + 1}" Type="{rel}/styles" Target="styles.xml"/></Relationships>',
        'xl/styles.xml': styles(), **{f'xl/worksheets/sheet{i}.xml': s.xml(i == 1) for i, s in enumerate(sheets, 1)}}
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for k, v in parts.items(): z.writestr(zipfile.ZipInfo(k, WHEN), v, zipfile.ZIP_DEFLATED)

def top(s, title, note):
    s.add(('title', title), high=30); s.add(('note', note), high=20)

def itinerary():
    plan = Sheet('Plan', [14, 20, 34, 11, 26, 26, 12], freeze=5)
    top(plan, 'Group trip itinerary', 'Type in the yellow cells. Change the first day and every date follows. The grey line is an example, so delete it.')
    start = datetime.date(2027, 6, 11)
    plan.add(('label', 'First day'), ('inputdate', start)); plan.add()
    plan.add(*[('head', x) for x in ('Date', 'Where', 'The one thing we’re doing', 'Time', 'Where we sleep', 'Who’s booking it', 'Booked?')], high=32)
    plan.add(*[('example', x) for x in ('Example', 'Lisbon', 'Old town walk, then one booked dinner', '8 p.m.', 'The flat in Alfama', 'Sam books dinner by May 1', 'Yes')], high=32)
    for i in range(14):
        r = len(plan.rows) + 1
        plan.add(('date', f'=IF($B$3="","Day {i + 1}",$B$3+{i})', serial(start) + i), *[('input', '')] * 5, ('check', ''), high=32)
    plan.lists.append((f'G7:G{len(plan.rows)}', ['Yes', 'Not yet', 'No need']))
    plan.add(); plan.add(('note', f'One fixed thing a day is plenty for a group. Free template from {SITE}/group-trip-itinerary-template/'))
    who = Sheet('Who arrives when', [22, 30, 30, 18, 30], freeze=3)
    top(who, 'Who arrives when', 'One line each. Send it round the day before you go.')
    who.add(*[('head', x) for x in ('Name', 'Arrives: day, time, flight or train', 'Leaves: day, time, flight or train', 'Needs a ride?', 'Someone at home to call')], high=32)
    who.add(*[('example', x) for x in ('Example: Sam', 'Fri 4:10 p.m., flight TP 210', 'Mon 11 a.m., train', 'Yes', 'Sister, number in the group chat')], high=32)
    for _ in range(12): who.add(*[('input', '')] * 5, high=24)
    who.add(); who.add(('note', 'Keep passport numbers, door codes and card details out of a shared sheet. Send those to one person.'))
    got = Sheet('Bookings', [30, 24, 20, 20, 14, 24], freeze=3)
    top(got, 'Bookings', 'Give every booking one owner and a date. “We should book that” means nobody will.')
    got.add(*[('head', x) for x in ('What', 'Day and time', 'Who books it', 'Book it by', 'Paid?', 'Free to cancel until')], high=32)
    got.add(*[('example', x) for x in ('Example: dinner for six', 'Sat, 8 p.m.', 'Sam', 'May 1', 'Deposit', 'The day before')], high=32)
    for _ in range(14): got.add(*[('input', '')] * 6, high=24)
    got.lists.append((f'E5:E{len(got.rows)}', ['Yes', 'Deposit', 'Not yet']))
    sos = Sheet('If it goes wrong', [38, 60], landscape=False)
    top(sos, 'If something goes wrong', 'Fill this in before you leave, and save it offline.')
    sos.add()
    for x in ('Local emergency number', 'Nearest hospital', 'Address where we’re staying', 'Who the booking is under', 'Travel insurance, and who has the number', 'Our country’s embassy or consulate', 'Where we meet if phones don’t work'): sos.add(('label', x), ('input', ''), high=30)
    book(OUT / 'group-trip-itinerary-template.xlsx', 'Group trip itinerary template', [plan, who, got, sos])

def budget():
    s = Sheet('Budget', [36, 16, 20, 18, 18], landscape=False)
    top(s, 'Group trip budget', 'Change the yellow cells. Blue cells work themselves out. The amounts are only examples, in any currency.')
    s.add()
    people, nights = 4, 3
    s.add(('label', 'People'), ('input', people)); s.add(('label', 'Nights'), ('input', nights)); s.add()
    lines = []
    def block(title, items, shared):
        s.add(*[('head', x) for x in (title, 'Amount', 'Counted', 'Whole group', 'Each person')], high=26); a = len(s.rows) + 1
        for name, amount, per in items:
            r = len(s.rows) + 1
            times, f = {'Once': (1, '1'), 'Every night': (nights, '$B$5'), 'Every day': (nights + 1, '($B$5+1)')}[per]
            each = amount * times / people if shared else amount * times
            test = f'IF(C{r}="Every night",$B$5,IF(C{r}="Every day",$B$5+1,1))'
            s.add(('input', name), ('money', amount), ('input', per), ('sum', f'=B{r}*{test}' + ('' if shared else '*$B$4'), each * people), ('sum', f'=IF($B$4>0,D{r}/$B$4,0)', each)); lines.append(each)
        z = len(s.rows); s.lists.append((f'C{a}:C{z}', ['Once', 'Every night', 'Every day'])); s.add(); return a, z
    a1, z1 = block('Shared by the group', [('Places to stay', 180, 'Every night'), ('Car or van', 320, 'Once'), ('Fuel, tolls and parking', 90, 'Once'), ('Groceries', 120, 'Once'), ('', 0, 'Once'), ('', 0, 'Once')], True)
    a2, z2 = block('Each person pays', [('Flights or trains', 250, 'Once'), ('Food and drinks', 45, 'Every day'), ('Tickets and activities', 110, 'Once'), ('Insurance', 35, 'Once'), ('', 0, 'Once'), ('', 0, 'Once')], False)
    each = sum(lines)
    r = s.add(('label', 'Extra for surprises, percent'), ('input', 10)); s.add()
    t = s.add(('label', 'Each person'), ('sumbold', f'=SUM(E{a1}:E{z1})+SUM(E{a2}:E{z2})', each), high=24)
    c = s.add(('label', 'Each person, with the extra'), ('big', f'=B{t}*(1+B{r}/100)', each * 1.1), high=28)
    s.add(('label', 'Whole group, with the extra'), ('sumbold', f'=B{c}*$B$4', each * 1.1 * people), high=24)
    s.add(); s.add(('note', '“Every day” counts one more than the nights. Three nights is four days of eating.')); s.add(('note', f'Free template from {SITE}/group-trip-budget-template/. It has hotel taxes by city too.'))
    paid = Sheet('Who paid what', [20, 30, 16, 34], freeze=3, landscape=False)
    top(paid, 'Who paid what', 'Write it down the same day. Delete the grey example.')
    paid.add(*[('head', x) for x in ('Who paid', 'What for', 'How much', 'Who it was for')], high=26)
    paid.add(('example', 'Example: Sam'), ('example', 'Taxi from the airport'), ('example', '24'), ('example', 'Everyone except Lee'))
    for _ in range(30): paid.add(('input', ''), ('input', ''), ('money', ''), ('input', ''), high=20)
    z = len(paid.rows); paid.add(('label', 'Total'), None, ('sumbold', f'=SUM(C5:C{z})', 0)); paid.add(('note', f'To see who owes whom, use {SITE}/split-trip-costs/'))
    book(OUT / 'group-trip-budget-template.xlsx', 'Group trip budget template', [s, paid])
    return each

def expenses():
    """Who paid, who was in on it, and who pays whom. The answers saved in the file are worked out here too."""
    names, n, rows = ['Sam', 'Ana', 'Jo', 'Lee'], 8, 40
    costs = [('Jun 11', 'Cabin, three nights', 'Sam', 600, {}), ('Jun 11', 'Groceries', 'Ana', 120, {}), ('Jun 12', 'Boat trip. Lee stayed home', 'Jo', 90, {3: 0})]
    L, last = [col(4 + i) for i in range(n)], 4 + rows
    s = Sheet('Costs', [12, 32, 14, 13] + [9] * n + [13], freeze=4)
    top(s, 'Trip expenses', 'Type everyone’s name in the yellow boxes at the top, then one line for each cost. The three costs are examples, so type over them.')
    s.add(('note', 'Leave the box under a name empty if they were in on it. Put 0 if they weren’t, or 2 for a couple who pay together. The Settle up page does the rest.'), high=20)
    s.add(*[('head', x) for x in ('Date', 'What for', 'Who paid', 'How much')], *[('input', names[i] if i < len(names) else '') for i in range(n)], ('head', 'For one share'), high=28)
    paid, share = [0] * n, [0] * n
    for k in range(rows):
        d, what, who, amount, part = costs[k] if k < len(costs) else ('', '', '', '', {})
        parts = [part.get(i, 1) if i < len(names) else 0 for i in range(n)]; one = (amount or 0) / sum(parts)
        if who: paid[names.index(who)] += amount
        for i in range(n): share[i] += one * parts[i]
        q = k + 5; f = f'SUMPRODUCT(($E$4:$L$4<>"")*((E{q}:L{q}="")+E{q}:L{q}))'
        s.add(('input', d), ('input', what), ('input', who), ('cents', amount), *[('check', part.get(i, '')) for i in range(n)], ('sumcents', f'=IF({f}>0,D{q}/{f},0)', one), high=20)
    s.lists.append((f'C5:C{last}', '$E$4:$L$4'))
    u = Sheet('Settle up', [24, 18, 18, 18, 18] + [11] * n, landscape=False)
    top(u, 'Who pays whom', 'You don’t type anything here. It follows the other two pages.')
    u.add()
    u.add(*[('head', x) for x in ('Name', 'Paid', 'Their share', 'Paid back', 'Still owed (minus: owes)')], high=34)
    bal = [paid[i] - share[i] for i in range(n)]
    for i in range(n):
        q = i + 5; me = names[i] if i < len(names) else ''; c = L[i]
        u.add(('bold', f'=IF(Costs!{c}$4="","",Costs!{c}$4)', me), ('sumcents', f'=IF(A{q}="",0,SUMIF(Costs!$C$5:$C${last},A{q},Costs!$D$5:$D${last}))', paid[i]),
              ('sumcents', f'=IF(A{q}="",0,SUMPRODUCT(Costs!$M$5:$M${last}*((Costs!{c}$5:{c}${last}="")+Costs!{c}$5:{c}${last})))', share[i]),
              ('sumcents', f"=IF(A{q}=\"\",0,SUMIF('Paid back'!$A$4:$A$33,A{q},'Paid back'!$C$4:$C$33)-SUMIF('Paid back'!$B$4:$B$33,A{q},'Paid back'!$C$4:$C$33))", 0), ('sumcents', f'=B{q}-C{q}+D{q}', bal[i]))
    u.add(('label', 'The whole trip'), ('sumcents', f'=SUM(Costs!D5:D{last})', sum(paid)))
    u.add(('label', 'Does it add up?'), ('bold', f'=IF(AND(ABS(B13-SUM(B5:B12))<0.01,ABS(B13-SUM(C5:C12))<0.01,ABS(SUM(D5:D12))<0.01),"Yes","No. Check every cost has a name from the top row, and someone in on it")', 'Yes'))
    u.add()
    u.add(*[('head', x) for x in ('Who pays', 'Gives it to', 'How much')], None, ('note', 'Workings'), *[('note', f'=IF(A{5 + i}="","",A{5 + i})', names[i] if i < len(names) else '') for i in range(n)], high=26)
    W = [col(5 + i) for i in range(n)]
    u.add(('note', 'Starting from'), None, None, None, None, *[('note', f'=ROUND(E{5 + i},2)', round(bal[i], 2)) for i in range(n)])
    now = [round(b, 2) for b in bal]
    for k in range(n - 1):
        q = k + 18; o = q - 1; b = f'F{o}:M{o}'
        lo, hi = now.index(min(now)), now.index(max(now)); m = round(min(now[hi], -now[lo]), 2); go = m > .01
        u.add(('bold', f'=IF(C{q}>0,INDEX($A$5:$A$12,MATCH(MIN({b}),{b},0)),"")', names[lo] if go else ''), ('bold', f'=IF(C{q}>0,INDEX($A$5:$A$12,MATCH(MAX({b}),{b},0)),"")', names[hi] if go else ''),
              ('sumcents', f'=IF(MIN(MAX({b}),-MIN({b}))>0.01,ROUND(MIN(MAX({b}),-MIN({b})),2),0)', m if go else 0), None, None,
              *[('note', f'={W[i]}{o}+IF($C{q}>0,IF($A{q}={W[i]}$16,$C{q},0)-IF($B{q}={W[i]}$16,$C{q},0),0)', 0) for i in range(n)])
        if go: now[lo] = round(now[lo] + m, 2); now[hi] = round(now[hi] - m, 2)
        cells, high = u.rows[-1]; u.rows[-1] = (cells[:5] + tuple((c[0], c[1], now[i]) for i, c in enumerate(cells[5:])), high)
    u.add(); u.add(('note', f'Free template from {SITE}/split-trip-costs/'))
    b = Sheet('Paid back', [24, 24, 16, 34], freeze=3, landscape=False)
    top(b, 'Money already paid back', 'When someone settles part of it during the trip, write it here. For example: Ana, Sam, 50.')
    b.add(*[('head', x) for x in ('Who gave it', 'Who got it', 'How much', 'Note')], high=26)
    for _ in range(30): b.add(('input', ''), ('input', ''), ('cents', ''), ('input', ''), high=20)
    b.lists.append(('A4:B33', 'Costs!$E$4:$L$4'))
    book(OUT / 'trip-expense-spreadsheet.xlsx', 'Trip expense spreadsheet', [s, u, b])

def party(kind, who, cap, page, file, extra, calm):
    s = Sheet('Budget', [34, 14, 20, 20, 16, 16])
    top(s, f'{kind} budget', 'Change the yellow cells. Blue cells work themselves out. The amounts are only examples, in any currency.')
    guests = 8; s.add(('label', f'Guests, without {who}'), ('input', guests)); s.add()
    s.add(*[('head', x) for x in ('What', 'Amount', 'Is that price for', f'Guests cover {who}?', 'Each guest pays', f'{cap} pays')], high=34)
    a, tg, tb = len(s.rows) + 1, 0, 0
    for what, amount, per, cover in [('House or rooms', 1800, 'The group', 'Yes'), ('Party boat, tour or class', 110, 'Each person', 'Yes'), ('Spa or second activity', 60, 'Each person', 'No'), ('Saturday dinner', 65, 'Each person', 'Yes'), ('Groceries and drinks', 240, 'The group', 'Yes'), ('Decorations and extras', 120, 'The group', 'Yes'), ('Rides', 160, 'The group', 'No')] + [('', 0, 'The group', 'Yes')] * 4:
        r, yes, each = len(s.rows) + 1, cover == 'Yes', per == 'Each person'
        g = amount + (amount / guests if yes else 0) if each else amount / (guests if yes else guests + 1); b = 0 if yes else amount if each else amount / (guests + 1); tg += g; tb += b
        s.add(('input', what), ('money', amount), ('input', per), ('input', cover), ('sumcents', f'=IF($B$3<1,0,IF(C{r}="Each person",B{r}+IF(D{r}="Yes",B{r}/$B$3,0),IF(D{r}="Yes",B{r}/$B$3,B{r}/($B$3+1))))', g), ('sumcents', f'=IF(D{r}="Yes",0,IF(C{r}="Each person",B{r},B{r}/($B$3+1)))', b), high=22)
    z = len(s.rows); s.lists += [(f'C{a}:C{z}', ['The group', 'Each person']), (f'D{a}:D{z}', ['Yes', 'No'])]
    t = s.add(('bold', 'Total for each'), None, None, None, ('sumcents', f'=SUM(E{a}:E{z})', tg), ('sumcents', f'=SUM(F{a}:F{z})', tb), high=26)
    s.add(); s.add(('note', f'Flights and {who}’s own travel aren’t in here. Say so when you send the total.'))
    s.add(('note', f'Free template from {SITE}/{page}/{extra}'))
    p = Sheet('Guests', [24, 14, 14, 14, 14, 34], freeze=3)
    top(p, 'Guests', 'Ask about money one to one. This page is for you, so don’t share it with the group.')
    p.add(*[('head', x) for x in ('Name', 'Coming?', 'Owes', 'Has paid', 'Still to pay', 'Allergies, no alcohol, room, arrival')], high=34)
    p.add(*[('example', x) for x in ('Example: Priya', 'Yes', 'Fills in', '100', 'Fills in', 'No nuts. Sharing with Kat. Fri 5 p.m.')], high=22)
    for _ in range(16):
        r = len(p.rows) + 1; p.add(('input', ''), ('check', ''), ('sumcents', f'=IF(B{r}="Yes",Budget!$E${t},0)', 0), ('cents', ''), ('sumcents', f'=C{r}-D{r}', 0), ('input', ''), high=22)
    z = len(p.rows); p.lists.append((f'B5:B{z}', ['Yes', 'No', 'Waiting']))
    p.add(('bold', 'Total'), ('bold', f'=COUNTIF(B5:B{z},"Yes")', 0), *[('sumcents', f'=SUM({c}5:{c}{z})', 0) for c in 'CDE'], high=24)
    w = Sheet('The weekend', [16, 30, 14, 30, 24], freeze=3)
    top(w, 'The weekend', calm)
    w.add(*[('head', x) for x in ('When', 'Plan', 'Time', 'Where, and how we get there', 'Who’s in charge')], high=26)
    for x, y in (('Friday evening', 'Arrive, easy dinner at the house'), ('Saturday morning', 'Slow breakfast'), ('Saturday day', 'The big activity'), ('Saturday night', 'Dinner out'), ('Sunday morning', 'Brunch, photos, clean up'), ('', ''), ('', ''), ('', '')): w.add(('input', x), ('input', y), *[('input', '')] * 3, high=34)
    book(OUT / file, f'{kind} budget', [s, p, w])

def road():
    s = Sheet('Route', [17, 22, 22, 11, 13, 12, 16, 24, 13, 28], freeze=10)
    top(s, 'Road trip planner', 'Change the yellow cells. Blue cells work themselves out. The route and prices are only examples.')
    people, mpg, price, speed, start = 4, 28, 3.2, 50, datetime.date(2027, 6, 11)
    for a, v, look in (('First day', start, 'inputdate'), ('People', people, 'input'), ('Miles per gallon', mpg, 'input'), ('Gas, a gallon', price, 'cents'), ('Average speed', speed, 'input')): s.add(('label', a), None, (look, v), high=20)
    s.add(('note', 'In kilometers? Type kilometers per liter, the price of a liter and your speed in km/h. The sums work the same.')); s.add()
    s.add(*[('head', x) for x in ('Day', 'From', 'To', 'Miles', 'Hours driving', 'Gas', 'Who drives', 'Where we sleep', 'Room cost', 'Stops worth making')], high=34)
    legs = [('San Francisco', 'Monterey', 120, 'Sam', 'Two rooms by the harbor', 260, 'Lunch in Half Moon Bay'), ('', 'San Luis Obispo', 145, 'Ana', 'Motel with parking', 190, 'Check the coast road is open'), ('', 'Los Angeles', 190, 'Jo, then Lee', 'Friend’s sofa', 0, 'Swap drivers halfway')]
    miles = gas = rooms = 0; was = ''
    for i in range(14):
        r = i + 11; a, b, m, who, bed, cost, stop = legs[i] if i < 3 else ('', '', '', '', '', '', ''); m0 = m or 0; miles += m0; gas += m0 / mpg * price; rooms += cost or 0
        s.add(('date', f'=IF($C$3="","Day {i + 1}",$C$3+{i})', serial(start) + i), ('input', a) if not i else ('bold', f'=IF(C{r - 1}="","",C{r - 1})', was), ('input', b), ('money', m), ('sum1', f'=IF($C$7>0,D{r}/$C$7,0)', m0 / speed), ('sumcents', f'=IF($C$5>0,D{r}/$C$5*$C$6,0)', m0 / mpg * price), ('input', who), ('input', bed), ('money', cost), ('input', stop), high=24)
        was = b
    s.add(('bold', 'Total'), None, None, ('sum', '=SUM(D11:D24)', miles), ('sum1', '=SUM(E11:E24)', miles / speed), ('sumcents', '=SUM(F11:F24)', gas), None, None, ('sum', '=SUM(I11:I24)', rooms), high=24)
    s.add(('bold', 'Each person'), None, None, None, None, ('sumcents', '=IF($C$4>0,F25/$C$4,0)', gas / people), None, None, ('sumcents', '=IF($C$4>0,I25/$C$4,0)', rooms / people), high=24)
    s.add(); s.add(('note', 'Hours are only driving. Add time for food, gas and getting lost. If a day goes over five or six hours, plan two drivers or a shorter day.'))
    s.add(('note', f'Free template from {SITE}/road-trip-gas-split-calculator/'))
    book(OUT / 'road-trip-planner.xlsx', 'Road trip planner', [s])

def payments():
    s = Sheet('Payments', [26, 16, 16, 16, 16, 16, 16], freeze=8)
    top(s, 'Group trip payment tracker', 'Fill in the yellow cells. When someone pays, type the amount beside their name. The names and amounts are examples.')
    s.add(('label', 'Total from each person'), ('money', 750)); s.add(('label', 'Deposit'), ('money', 150)); s.add()
    s.add(*[('head', x) for x in ('', 'Deposit', 'Payment 2', 'Payment 3', 'Last payment', 'Paid so far', 'Still to pay')], high=26)
    s.add(('label', 'Pay by'), *[('inputdate', datetime.date(2027, m, 15)) for m in (2, 3, 4, 5)], high=22)
    s.add(('label', 'Amount'), ('sumcents', '=$B$4', 150), ('sumcents', '=ROUND(($B$3-$B$4)/3,2)', 200), ('sumcents', '=ROUND(($B$3-$B$4)/3,2)', 200), ('sumcents', '=$B$3-B8-C8-D8', 200), high=22)
    had = 0
    for i in range(20):
        r = i + 9; n, got = [('Ana', [150, 200]), ('Ben', [150]), ('Chloe', [150]), ('Dev', [])][i] if i < 4 else ('', []); had += sum(got)
        s.add(('input', n), *[('cents', got[k] if k < len(got) else '') for k in range(4)], ('sumcents', f'=SUM(B{r}:E{r})', sum(got)), ('sumcents', f'=IF(A{r}="",0,$B$3-F{r})', 750 - sum(got) if n else 0), high=22)
    s.add(('bold', 'Total'), *[('sumcents', f'=SUM({c}9:{c}28)', v) for c, v in zip('BCDEFG', (450, 200, 0, 0, had, 3000 - had))], high=24)
    s.add(); s.add(('note', 'No deposit, no place. Make your last date at least a week before the one on your booking.')); s.add(('note', f'Free template from {SITE}/collect-money-for-a-group-trip/'))
    book(OUT / 'group-trip-payment-tracker.xlsx', 'Group trip payment tracker', [s])

def reunion():
    s = Sheet('Costs', [34, 14, 14, 16, 16, 16])
    top(s, 'Family reunion costs by household', 'Change the yellow cells. Blue cells work themselves out. The names and amounts are only examples.')
    s.add(*[('head', x) for x in ('Shared costs', 'Total')], high=26)
    costs = [('House or cabins', 3600), ('Groceries', 700), ('One big dinner', 400), ('T-shirts, games, photos', 100), ('', 0), ('', 0)]
    for n, v in costs: s.add(('input', n), ('money', v), high=22)
    whole = sum(v for _, v in costs); s.add(('bold', 'All together'), ('sumbold', '=SUM(B4:B9)', whole), high=24); s.add()
    s.add(('label', 'A child counts as'), ('input', .5), ('note', '0.5 is half an adult. Put 1 for the same as an adult, or 0 for free.'), high=22)
    s.add(*[('head', x) for x in ('Household', 'Adults', 'Children', 'Their share', 'Has paid', 'Still to pay')], high=26)
    homes = [('Grandma and Grandpa', 2, 0), ('The Riveras', 2, 2), ('Aunt June', 1, 0)]; parts = sum(a + k / 2 for _, a, k in homes)
    for i in range(14):
        r = i + 14; n, a, k = homes[i] if i < 3 else ('', '', ''); v = whole * (a + k / 2) / parts if n else 0
        s.add(('input', n), ('check', a), ('check', k), ('sumcents', f'=IF(SUM($B$14:$B$27)+SUM($C$14:$C$27)*$B$12>0,$B$10*(B{r}+C{r}*$B$12)/(SUM($B$14:$B$27)+SUM($C$14:$C$27)*$B$12),0)', v), ('cents', ''), ('sumcents', f'=D{r}-E{r}', v), high=22)
    s.add(('bold', 'Everyone'), *[('sum', f'=SUM({c}14:{c}27)', v) for c, v in (('B', 5), ('C', 2))], *[('sumcents', f'=SUM({c}14:{c}27)', v) for c, v in (('D', whole), ('E', 0), ('F', whole))], high=24)
    s.add(); s.add(('note', f'Free template from {SITE}/family-reunion-trip-planner/'))
    j = Sheet('Who does what', [24, 56, 24, 12], freeze=3)
    top(j, 'Who does what', 'Give each job to one person, not to “the cousins”.')
    j.add(*[('head', x) for x in ('When', 'Job', 'Who', 'Done?')], high=26)
    for a, b in (('A year before', 'Offer two or three weekends and pick one'), ('Nine months before', 'Choose the place and set a price limit'), ('Six months before', 'Collect deposits, then book'), ('Three months before', 'Ask about food, stairs, wheelchairs, cots and medicine'), ('One month before', 'Share the plan, the rooms and the cooking turns'), ('Two weeks before', 'Order the big dinner and the T-shirts'), ('The week before', 'Send the address, arrival times and one phone number'), ('On the day', 'Take the big photo before anyone leaves'), *[('', '')] * 8): j.add(('input', a), ('input', b), ('input', ''), ('check', ''), high=24)
    j.lists.append((f'D4:D{len(j.rows)}', ['Yes', 'Not yet']))
    c = Sheet('Who’s coming', [26, 12, 22, 22, 40], freeze=3)
    top(c, 'Who’s coming', 'One line for each person, so nobody’s forgotten.')
    c.add(*[('head', x) for x in ('Name', 'Age', 'Arrives', 'Leaves', 'Food, stairs, medicine, a ride')], high=26)
    for _ in range(40): c.add(*[('input', '')] * 5, high=20)
    book(OUT / 'family-reunion-budget.xlsx', 'Family reunion budget', [s, j, c])

def ski():
    s = Sheet('Ski trip', [30, 13, 14, 13, 13, 15, 13, 15])
    top(s, 'Group ski trip budget', 'Change the yellow cells. Blue cells work themselves out. The amounts are only examples, in any currency.')
    s.add(('head', 'Shared by everyone'), ('head', 'Total'), None, ('head', 'Skiing'), ('head', ''), ('head', 'Price'), high=26)
    P = dict(lodging=2400, cars=400, food=360, lift=140, gear=55, lesson=180)
    for (a, k), (b, j) in zip((('Lodging', 'lodging'), ('Cars or transfers', 'cars'), ('Groceries', 'food')), (('Lift ticket, a day', 'lift'), ('Rental gear, a day', 'gear'), ('Lessons, total', 'lesson'))):
        s.add(('label', a), ('money', P[k]), None, ('label', b), ('label', ''), ('money', P[j]), high=32)
    s.add(); s.add(*[('head', x) for x in ('Name', 'Days skiing', 'Has a pass?', 'Rents gear?', 'Lessons?', 'Getting there', 'Eating out', 'Their total')], high=34)
    people = [('Sam', 3, 'Yes', 'No', 'No', 150, 120), ('Ana', 3, 'No', 'Yes', 'No', 150, 120), ('Jo', 2, 'No', 'Yes', 'Yes', 210, 120), ('Lee', 0, 'No', 'No', 'No', 150, 160)]
    a, z, shared, total = len(s.rows) + 1, len(s.rows) + 12, sum(P[k] for k in ('lodging', 'cars', 'food')), 0
    for i in range(12):
        r = a + i; n, d, own, gear, les, go, eat = people[i] if i < len(people) else ('', '', '', '', '', '', '')
        each = (shared / len(people) + d * ((own != 'Yes') * P['lift'] + (gear == 'Yes') * P['gear']) + (les == 'Yes') * P['lesson'] + go + eat) if n else 0; total += each
        s.add(('input', n), ('check', d), ('check', own), ('check', gear), ('check', les), ('money', go), ('money', eat),
              ('sum', f'=IF(A{r}="",0,SUM($B$4:$B$6)/SUMPRODUCT(($A${a}:$A${z}<>"")*1)+B{r}*(IF(C{r}="Yes",0,$F$4)+IF(D{r}="Yes",$F$5,0))+IF(E{r}="Yes",$F$6,0)+F{r}+G{r})', each), high=22)
    s.lists.append((f'C{a}:E{z}', ['Yes', 'No']))
    s.add(('bold', 'The whole trip'), *[None] * 6, ('sumbold', f'=SUM(H{a}:H{z})', total), high=24)
    s.add(); s.add(('note', 'Not skiing? Put 0 days. They still share the house, the cars and the groceries.'))
    s.add(('note', f'Free template from {SITE}/ski-trip-with-friends/, with the quiet weeks of 2027 and passes that come with friend tickets.'))
    book(OUT / 'ski-trip-budget.xlsx', 'Group ski trip budget', [s])

def checklist():
    from planning_guides import STEPS
    s = Sheet('Checklist', [18, 62, 20, 12], freeze=5)
    top(s, 'Trip planning checklist', 'Change the day you leave and every date follows. Give each job one name, not “us”.')
    leave = datetime.date(2027, 6, 11)
    s.add(('label', 'We leave on'), ('inputdate', leave)); s.add()
    s.add(*[('head', x) for x in ('Do it by', 'Job', 'Who', 'Done?')], high=26)
    for d, job in STEPS: s.add(('date', f'=IF($B$3="","{d} days before",$B$3-{d})', serial(leave) - d), ('input', job), ('input', ''), ('check', ''), high=22)
    for _ in range(8): s.add(('input', ''), ('input', ''), ('input', ''), ('check', ''), high=22)
    s.lists.append((f'D6:D{len(s.rows)}', ['Yes', 'Not yet', 'No need']))
    s.add(('note', f'Free template from {SITE}/trip-planning-checklist/'))
    book(OUT / 'trip-planning-checklist.xlsx', 'Trip planning checklist', [s])

def packing():
    one = Sheet('Who brings what', [44, 24, 14, 34], freeze=3, landscape=False)
    top(one, 'Who’s bringing what', 'One of each for the whole group. Put a name beside it. Delete what you don’t need.')
    one.add(*[('head', x) for x in ('Shared thing', 'Who’s bringing it', 'Packed?', 'Note')], high=26)
    one.add(*[('example', x) for x in ('Example: corkscrew and a sharp knife', 'Sam', 'Yes', 'Checked bag only')])
    for x in ('First aid kit', 'Plug adapter with several sockets', 'Laundry soap', 'Playing cards or a board game', 'Sunscreen, large', 'Phone mount and charger for the car', 'Paper towels, toilet paper and trash bags', 'Coffee, and filters to go with it', 'Dish soap, sponge and dishwasher tablets', 'Cooking oil, salt and pepper', 'Foil and food bags', 'Cooler and ice packs', 'Charcoal and a lighter', 'Bug spray', 'Flashlight or lantern', 'Floats, and a pump', 'Beach umbrella or canopy', 'Ice scraper and snow brush', *[''] * 8): one.add(('input', x), ('input', ''), ('check', ''), ('input', ''), high=20)
    one.lists.append((f'C5:C{len(one.rows)}', ['Yes', 'Not yet', 'No need']))
    one.add(('note', f'Free template from {SITE}/group-trip-packing-list/'))
    own = Sheet('My own bag', [48, 14, 34], freeze=3, landscape=False)
    top(own, 'My own bag', 'Everyone makes a copy of this page. Right-click the tab, then Duplicate.')
    own.add(*[('head', x) for x in ('What', 'Packed?', 'Note')], high=26)
    for x in ('Passport or ID, and a copy kept somewhere else', 'Bank card, and a second one kept apart', 'Insurance details', 'My medicine, in its original packaging', 'Phone, cable and power bank', 'Refillable water bottle', 'Shoes I’ve already walked in', 'Rain jacket', 'A warm layer, even for hot places', 'Earplugs and an eye mask', 'Small day bag', 'Swimwear', 'Sheets and a towel, if the house doesn’t supply them', 'Shampoo and soap', *[''] * 10): own.add(('input', x), ('check', ''), ('input', ''), high=20)
    own.lists.append((f'B4:B{len(own.rows)}', ['Yes', 'Not yet']))
    book(OUT / 'group-trip-packing-list.xlsx', 'Group trip packing list', [one, own])

def meals():
    m = Sheet('Meals', [14, 30, 20, 20, 20, 30], freeze=5)
    top(m, 'Group trip meal plan', 'Type in the yellow cells. Change the first day and every date follows. Whoever cooks doesn’t wash up.')
    start = datetime.date(2027, 6, 11)
    m.add(('label', 'First day'), ('inputdate', start)); m.add()
    m.add(*[('head', x) for x in ('Day', 'Dinner', 'Who cooks', 'Who washes up', 'Who buys the food', 'Breakfast, lunch and notes')], high=32)
    m.add(*[('example', x) for x in ('Example', 'Tacos', 'Sam and Lee', 'Ana and Jo', 'Sam', 'Eggs. Everyone makes their own lunch')], high=28)
    for i in range(10): m.add(('date', f'=IF($B$3="","Day {i + 1}",$B$3+{i})', serial(start) + i), *[('input', '')] * 5, high=32)
    m.add(('note', f'Free template from {SITE}/group-trip-meal-planner/'))
    buy = Sheet('Shopping', [36, 16, 22, 14, 16], freeze=3, landscape=False)
    top(buy, 'Shopping', 'One list, so nobody brings the third bottle of ketchup.')
    buy.add(*[('head', x) for x in ('What', 'How much', 'Who’s buying it', 'Got it?', 'Cost')], high=26)
    buy.add(('example', 'Example: tortillas'), ('example', '24'), ('example', 'Sam'), ('example', 'Yes'), ('example', '6'))
    for _ in range(30): buy.add(('input', ''), ('input', ''), ('input', ''), ('check', ''), ('money', ''), high=20)
    z = len(buy.rows); buy.lists.append((f'D5:D{z}', ['Yes', 'Not yet'])); buy.add(('label', 'Total'), None, None, None, ('sumbold', f'=SUM(E5:E{z})', 0))
    eat = Sheet('What people can’t eat', [24, 40, 40], freeze=3)
    top(eat, 'What people can’t eat', 'Ask before you shop. Talk about an allergy in person as well.')
    eat.add(*[('head', x) for x in ('Name', 'Can’t eat, or allergic to', 'Doesn’t like')], high=26)
    eat.add(('example', 'Example: Jo'), ('example', 'Peanuts, serious'), ('example', 'Olives'))
    for _ in range(12): eat.add(*[('input', '')] * 3, high=24)
    book(OUT / 'group-trip-meal-planner.xlsx', 'Group trip meal planner', [m, buy, eat])

def word():
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor
    def new(title, wide=False):
        d = Document(); s = d.sections[0]; s.page_width, s.page_height = (Inches(11), Inches(8.5)) if wide else (Inches(8.5), Inches(11))
        if wide: s.orientation = WD_ORIENT.LANDSCAPE
        for m in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'): setattr(s, m, Inches(.8))
        for n, size in (('Normal', 11), ('Title', 24), ('Heading 1', 15)):
            st = d.styles[n]; st.font.name, st.font.size, st.font.color.rgb = 'Arial', Pt(size), RGBColor(0x15, 0x1B, 0x2B)
            f = st.element.get_or_add_rPr().get_or_add_rFonts()
            for k in list(f.attrib):
                if 'Theme' in k: del f.attrib[k]
            for k in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'): f.set(qn(k), 'Arial')
        d.styles['Title'].font.bold = True
        b = d.styles['Title'].element.get_or_add_pPr().find(qn('w:pBdr'))
        if b is not None: b.getparent().remove(b)
        p = d.core_properties; p.title, p.author, p.comments, p.created, p.modified = title, 'Roamsquad', '', *[datetime.datetime(*WHEN)] * 2
        d.add_paragraph(title, 'Title'); return d
    def table(d, heads, rows, widths):
        t = d.add_table(1 + len(rows), len(heads)); t.style = 'Table Grid'; t.autofit = False
        pr = t._tbl.tblPr
        for old in pr.findall(qn('w:tblW')): pr.remove(old)
        def part(tag, kids=(), **at):
            x = OxmlElement(tag)
            for k, v in at.items(): x.set(qn('w:' + k), str(v))
            for k in kids: x.append(k)
            return x
        lay = pr.find(qn('w:tblLayout')); at = list(pr).index(lay)
        pr.insert(at, part('w:tblBorders', [part('w:' + k, val='single', sz=6, space=0, color='AEB6C4') for k in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV')]))
        pr.insert(at, part('w:tblW', w=int(sum(widths) * 1440), type='dxa'))
        for r, line in enumerate([heads] + rows):
            for c, x in enumerate(line):
                cell = t.cell(r, c); cell.width = Inches(widths[c]); p = cell.paragraphs[0]; p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(5); run = p.add_run(x); run.font.size = Pt(10)
                if not r:
                    run.bold = True; run.font.color.rgb = RGBColor(255, 255, 255); sh = OxmlElement('w:shd')
                    for k, v in (('w:val', 'clear'), ('w:color', 'auto'), ('w:fill', '151B2B')): sh.set(qn(k), v)
                    cell._tc.get_or_add_tcPr().append(sh)
                elif rows[0] == line and x.startswith('Example') or (r == 1 and rows[0][0].startswith('Example')): run.italic = True; run.font.color.rgb = RGBColor(0x5B, 0x64, 0x78)
        h = OxmlElement('w:tblHeader'); h.set(qn('w:val'), 'true'); t.rows[0]._tr.get_or_add_trPr().append(h)
        for c, w in enumerate(widths): t.columns[c].width = Inches(w)
        d.add_paragraph()
    def foot(d, text):
        p = d.sections[0].footer.paragraphs[0]; r = p.add_run(text); r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x5B, 0x64, 0x78)

    d = new('Group trip itinerary', True)
    d.add_paragraph('Trip: ______________________     Dates: ______________________     Who’s going: ______________________________')
    table(d, ['Day', 'Where', 'The one thing we’re doing, and when', 'Where we sleep', 'Who’s booking it'], [['Example: Sat, June 12', 'Lisbon', 'Old town walk. Dinner at 8 p.m.', 'The flat in Alfama', 'Sam books dinner by May 1']] + [[''] * 5] * 7, [1.6, 1.4, 3.0, 1.7, 1.7])
    d.add_page_break()
    d.add_heading('Who arrives when', 1)
    table(d, ['Name', 'Arrives: day, time, flight or train', 'Leaves', 'Needs a ride?'], [['Example: Sam', 'Fri 4:10 p.m., flight TP 210', 'Mon 11 a.m., train', 'Yes']] + [[''] * 4] * 6, [2.2, 3.4, 2.4, 1.4])
    d.add_heading('If something goes wrong', 1)
    table(d, ['What', 'Write it here'], [[x, ''] for x in ('Local emergency number', 'Nearest hospital', 'Address where we’re staying', 'Who the booking is under', 'Where we meet if phones don’t work')], [3.4, 6.0])
    foot(d, f'Free template from {SITE}/group-trip-itinerary-template/'); d.save(OUT / 'group-trip-itinerary-template.docx')

    d = new('Group trip agreement')
    d.add_paragraph('This isn’t a contract. It’s seven sentences that save you from having the same argument in a hotel lobby. Fill in the gaps, cross out what doesn’t fit, and send it before anyone pays.')
    for x in ('Trip: ________________________________________', 'Who’s going: ____________________________________________________'): d.add_paragraph(x)
    for head, text in (('Money.', 'We plan around __________ a day each, not counting transport to get there.'), ('Restaurants.', 'We split evenly every time / everyone pays for what they had.'), ('Shared costs.', 'Written down the same day, and settled on the last night / within a week of getting home.'), ('Dropping out.', 'Free until ____________________. After that, you pay your share of what can’t be refunded, unless someone takes your place.'), ('Running late.', 'We wait ______ minutes, then go.'), ('Time apart.', 'One free afternoon every two days / whenever anyone likes. Nobody has to explain.'), ('If something bothers you,', 'say it that day, kindly.')):
        p = d.add_paragraph(style='List Number'); p.paragraph_format.space_after = Pt(9); p.add_run(head + ' ').bold = True; p.add_run(text)
    d.add_heading('Add one or two of these if you need them', 1)
    for x in ('Whoever’s driving picks the music and doesn’t drink. Fines belong to the driver.', 'Any damage to the house is paid by whoever did it. If nobody owns up, by everyone.', 'Ask the group before you invite a partner or a friend.', 'Ask before you post a picture of somebody.', 'Nobody goes home alone, and nobody gets left.'): d.add_paragraph(x, 'List Bullet')
    d.add_heading('Everyone who’s in', 1)
    table(d, ['Name', 'Date'], [['', '']] * 6, [4.6, 2.3])
    foot(d, f'A plain-language template for friends, and not legal advice. From {SITE}/group-trip-agreement/'); d.save(OUT / 'group-trip-agreement-template.docx')

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True); itinerary(); print('budget, each:', budget()); packing(); meals(); expenses(); checklist(); party('Bachelorette trip', 'the bride', 'The bride', 'bachelorette-trip-planning', 'bachelorette-trip-budget.xlsx', ', with prices for 25 activities in 13 cities.', 'One plan for each half day is plenty. Keep a quiet hour for the bride.'); party('Bachelor party', 'the groom', 'The groom', 'bachelor-party-cost-calculator', 'bachelor-party-budget.xlsx', '', 'One plan for each half day is plenty. Everyone needs a slow Sunday.')
    ski(); road(); payments(); reunion(); word(); print(sorted(p.name for p in OUT.iterdir()))
