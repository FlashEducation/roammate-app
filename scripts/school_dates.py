"""The page of school spring break dates, made from districts_data.py. Add a district there and every count here follows."""
import datetime as D
import districts as S
from spring_break import TOTAL as COLLEGES

N, US = S.COUNT, len(S.US)
WEEK = {m: n for m, n in S.WEEKLY.items() if n}
# States with at least one district off that week, so that a state with many districts on the list doesn't decide which week is busiest.
STATES = {m: len({r[2] for r in S.US if sum(S.day(r[3]) <= m + D.timedelta(i) <= S.day(r[4]) for i in range(5)) >= 3}) for m in WEEK}
TOP = sorted(WEEK, key=lambda m: -STATES[m])[:2]
def say(d): return f'{d:%B} {d.day}'
def weeks():
    top = max(WEEK.values())
    rows = ''.join(f'<tr><th scope="row">{S.span(str(m), str(m + D.timedelta(4)))}</th><td>{n}<br><span aria-hidden="true" style="display:block;height:8px;border-radius:4px;background:var(--teal);width:{max(3, round(100 * n / top))}%"></span></td><td>{STATES[m]}</td></tr>' for m, n in sorted(WEEK.items()))
    return f'<table><thead><tr><th scope="col">Week</th><th scope="col">Districts off, of {US}</th><th scope="col">States</th></tr></thead><tbody>{rows}</tbody></table>'

def rows(k): return sorted((r for r in S.ROWS if r[2] == k), key=lambda r: (r[3], r[0]))
def one(r): return f'<a href="{r[6]}" rel="noopener">{r[0]}</a>: {S.span(r[3], r[4])}' + (f' (also {r[5]})' if r[5] else '')
BIG = [k for k in sorted(S.NAMES, key=S.NAMES.get) if len(rows(k)) >= 4]
REST = [k for k in sorted(S.NAMES, key=S.NAMES.get) if 0 < len(rows(k)) < 4]
JUMP = '<p>Jump to: ' + ', '.join(f'<a href="#{S.NAMES[k].lower().replace(" ", "-")}">{S.NAMES[k]}</a>' for k in BIG) + ', <a href="#other-states">other states</a> or <a href="#canada">Canada</a>.</p>'
LISTS = ''.join(f'<h3 id="{S.NAMES[k].lower().replace(" ", "-")}">{S.NAMES[k]} school spring break 2027</h3><ul>' + ''.join(f'<li>{one(r)}</li>' for r in rows(k)) + '</ul>' for k in BIG)
LISTS += '<h3 id="other-states">Other states</h3><ul>' + ''.join(f'<li>' + (f'<strong>{S.NAMES[k]}.</strong> ' if rows(k)[0][0] != S.NAMES[k] else '') + '. '.join(one(r) for r in rows(k)) + '.</li>' for k in REST) + '</ul>'
LISTS += '<h3 id="canada">March break in Canada</h3>' + S.listed(S.CANADA)

def short(k):
    """One sentence on a state for the questions: districts by their dates, earliest first."""
    by = {}
    for r in rows(k): by.setdefault(S.span(r[3], r[4]), []).append(r[0].replace(' (Orlando)', '').replace(' (Texas)', ''))
    def names(x): return x[0] if len(x) == 1 else ', '.join(x[:-1]) + ' and ' + x[-1]
    return ' '.join(f'{d}: {names(x)}.' for d, x in by.items())
def ask(k, name): return (f'When is spring break 2027 for {name} schools?', f'Each district picks its own week. {short(k)}')
