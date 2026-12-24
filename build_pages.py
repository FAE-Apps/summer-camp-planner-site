"""Builds the home page, the sign-up-date pages with their calendar files, and the sitemap.

Usage: python3 build_pages.py
Dates live in dates/*.json. Every row needs a source page; recheck each source before changing "checked".
"""
import datetime as dt
import html
import json
import pathlib
from zoneinfo import ZoneInfo

OUT = pathlib.Path(__file__).parent
SITE = 'https://fae-apps.github.io/summer-camp-planner-site/'
STORE = 'https://apps.apple.com/app/id6846270069'
e = html.escape
NAV = '<nav><a href="index.html">Home</a><a href="support.html">Support</a><a href="privacy.html">Privacy Policy</a><a href="terms.html">Terms of Use</a></nav>'


def page(name, title, desc, body, wide=False):
    url = SITE + ('' if name == 'index.html' else name)
    (OUT / name).write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta property="og:image" content="{SITE}icon.png">
<meta name="twitter:card" content="summary"><meta name="apple-itunes-app" content="app-id=6846270069"><link rel="icon" href="icon.png"><link rel="stylesheet" href="style.css"></head><body><main{' class="wide"' if wide else ''}>
{body}
{NAV}
</main></body></html>
""")


def when(row, tz):
    d = dt.date.fromisoformat(row['date'])
    text = f"{d:%a}, {d:%b} {d.day}"
    if row.get('time'):
        t = dt.time.fromisoformat(row['time'])
        text += f", {t.hour % 12 or 12}:{t.minute:02d} {'AM' if t.hour < 12 else 'PM'}"
    return text


def ics(area):
    """All openings that have a date, each with reminders a day and 15 minutes before."""
    esc = lambda s: s.replace('\\', '\\\\').replace(',', '\\,').replace(';', '\\;')
    tz = ZoneInfo(area['tz'])
    out = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Covered//Camp sign-up dates//EN', 'CALSCALE:GREGORIAN', f"X-WR-CALNAME:{esc(area['area'])} camp sign-ups 2027"]
    stamp = area['checked'].replace('-', '') + 'T000000Z'
    for i, r in enumerate(area['rows']):
        d = r['date'].replace('-', '')
        out += ['BEGIN:VEVENT', f"UID:{area['slug']}-{i}-{d}@covered", f'DTSTAMP:{stamp}']
        if r.get('time'):
            at = dt.datetime.fromisoformat(f"{r['date']}T{r['time']}").replace(tzinfo=tz).astimezone(dt.timezone.utc)
            out += [f'DTSTART:{at:%Y%m%dT%H%M%SZ}', f'DTEND:{at + dt.timedelta(minutes=30):%Y%m%dT%H%M%SZ}']
        else:
            out += [f'DTSTART;VALUE=DATE:{d}']
        out += [f"SUMMARY:{esc(r['camp'] + ' sign-ups open: ' + r['who'])}", f"DESCRIPTION:{esc('Checked ' + area['checked'] + '. Confirm on the camp page: ' + r['url'])}", f"URL:{r['url']}"]
        for trig in (['-P1D', '-PT15M'] if r.get('time') else ['-PT15H']):
            out += ['BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:Camp sign-up', f'TRIGGER:{trig}', 'END:VALARM']
        out += ['END:VEVENT']
    out += ['END:VCALENDAR']

    def fold(line):  # 75 bytes a line (RFC 5545)
        parts, cur = [], ''
        for ch in line:
            if len((cur + ch).encode()) > 73:
                parts.append(cur)
                cur = ''
            cur += ch
        return '\r\n '.join(parts + [cur])
    (OUT / f"{area['slug']}.ics").write_bytes(('\r\n'.join(map(fold, out)) + '\r\n').encode())


areas = [json.loads(p.read_text()) for p in sorted((OUT / 'dates').glob('*.json'))]
for a in areas:
    a['rows'].sort(key=lambda r: (r['date'], r.get('time') or '99'))
    ics(a)
    checked = dt.date.fromisoformat(a['checked'])
    checked_text = f'{checked:%B} {checked.day}, {checked.year}'
    rows = ''.join(f"<tr><td><strong>{e(when(r, a['tz']))}</strong></td><td>{e(r['camp'])}<br><small>{e(r['who'])}</small></td><td><a href=\"{e(r['url'])}\">Source</a></td></tr>" for r in a['rows'])
    soon = ''.join(f"<li>{e(r['camp'])}: {e(r['note'])} (<a href=\"{e(r['url'])}\">source</a>)</li>" for r in a['undated'])
    body = f"""<p class="crumb"><a href="index.html">Covered</a> · Sign-up dates</p>
<h1>{e(a['area'])} summer camp sign-up dates, 2027</h1>
<p>When registration opens for summer 2027, taken from each camp's own page. <strong>Last checked {checked_text}.</strong> Camps change these, so confirm on the source page before the day.</p>
<p><a class="btn" href="{a['slug']}.ics">Add these dates to my calendar</a></p>
<div class="scroll"><table><thead><tr><th>Opens ({e(a['tzname'])})</th><th>Camp</th><th></th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Announced, no exact day yet</h2><ul>{soon}</ul>
<h2>The night before</h2>
<ul><li>Log in to the camp's site and check that your password and saved card work.</li><li>Have birthday, shirt size, allergies, doctor and emergency contacts ready to paste.</li><li>Write down a backup camp for the same week.</li><li>Check the hours. A 9-to-3 camp leaves a gap if you work until 5:30.</li></ul>
<div class="box"><p><strong>We make Covered,</strong> an iPhone app that shows which summer weeks and hours still need care, and sets alarms for the sign-up dates you add. The free plan covers 1 kid, 4 camps and alarms for 1 camp.</p><p><a href="{STORE}">See Covered on the App Store</a></p></div>
<p class="muted">Know a date we missed, or see one that changed? Email <a href="mailto:mike@formeragencyexecs.com">mike@formeragencyexecs.com</a>. No camp paid to be listed.</p>"""
    page(f"{a['slug']}.html", f"{a['area']} summer camp registration dates 2027", f"When 2027 summer camp sign-ups open in {a['area']}, with sources and a calendar file. Last checked {checked_text}.", body)

links = ''.join(f"<li><a href=\"{a['slug']}.html\">{e(a['area'])}</a>: {len(a['rows'])} dates, with sources and a calendar file</li>" for a in areas)
home = f"""<section class="hero"><div><p class="crumb"><img src="icon.png" alt="" width="28" height="28"> Covered: Summer Camp Planner</p>
<h1>Camp ends at 3. You work until 5:30.</h1>
<p class="lead">Covered shows which summer weeks and hours still need care, for every kid, and reminds you before each camp's registration opens.</p>
<p><a class="btn" href="{STORE}">Get Covered on the App Store</a></p>
<p class="muted">For iPhone, iOS 16.4 or later. Free for 1 kid, 4 camps and alarms for 1 camp. Covered+ adds more: $2.99 a month or $14.99 a year in the US, with a 1-week free trial for new subscribers.</p></div>
<img class="shot" src="shots/03-week.png" alt="A week in Covered: camp hours checked against work hours, with the uncovered time marked" width="1320" height="2868"></section>
<section class="three">
<div><h2>See the gaps</h2><p>Add your work hours and commute. Covered checks every camp day against them and marks the time nobody is covering.</p></div>
<div><h2>Be ready on sign-up day</h2><p>Add a camp's opening time and get alarms a week, a day and 15 minutes before, plus one when it opens. Your kid's details are ready to paste into the form.</p></div>
<div><h2>Track the money</h2><p>Deposits, what's due and lost deposits, plus which camp costs may count toward a Dependent Care FSA.</p></div></section>
<p><strong>No account and no ads.</strong> Your family's details stay on your phone. <a href="privacy.html">How privacy works</a></p>
<h2>2027 camp sign-up dates</h2><ul>{links}</ul>
<h2>Questions?</h2><p>See <a href="support.html">common questions</a> or email <a href="mailto:mike@formeragencyexecs.com">mike@formeragencyexecs.com</a>.</p>"""
page('index.html', 'Covered: Summer Camp Planner for iPhone', 'See which summer weeks and hours still need care, for every kid, and get alarms before camp registration opens. No account.', home, wide=True)

urls = [''] + [f"{a['slug']}.html" for a in areas] + ['support.html', 'privacy.html', 'terms.html']
(OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{u}</loc></url>' for u in urls) + '</urlset>\n')
print('built', [a['slug'] for a in areas])
