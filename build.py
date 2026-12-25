"""Builds Covered's public pages (support, privacy, terms) from the app repo's legal text.

Usage: python3 build.py <path to the summer-camp-planner repo>
Rebuild after any change to docs/legal/*.md in the app repo, so the web copy matches the in-app copy.
"""
import html
import pathlib
import sys

import markdown

APP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '../summer-camp-planner')
OUT = pathlib.Path(__file__).parent
EMAIL = 'mike@formeragencyexecs.com'
NAME = 'Covered: Summer Camp Planner'


def page(sub, body):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(sub)} · {html.escape(NAME)}</title><link rel="stylesheet" href="style.css"></head><body><main>
<header><img src="icon.png" alt=""><div><h1>Covered</h1><small>{html.escape(sub)}</small></div></header>
{body}
<nav><a href="index.html">Home</a><a href="support.html">Support</a><a href="privacy.html">Privacy Policy</a><a href="terms.html">Terms of Use</a></nav>
</main></body></html>
"""


for name, file in (('privacy', 'privacy-policy'), ('terms', 'terms-of-service')):
    text = (APP / 'docs' / 'legal' / f'{file}.md').read_text()
    title = text.splitlines()[0].lstrip('# ').strip()
    body = markdown.markdown('\n'.join(text.splitlines()[1:]), extensions=['extra'])
    (OUT / f'{name}.html').write_text(page(title, body))

support = f"""<p>Covered helps parents plan summer camp: a week-by-week grid that checks camp hours against your work hours, registration countdowns with alarms, Quick Fill for camp forms, and money and Dependent Care FSA tracking. Your family's details stay on your iPhone.</p>
<h2>Contact</h2>
<p>Email <a href="mailto:{EMAIL}">{EMAIL}</a>. We usually reply within two business days. Please don't email your kids' health or contact details.</p>
<h2>Common questions</h2>
<p><strong>What's free, and what is Covered+?</strong><br>Free covers one kid, up to four camps and registration alarms for one camp, plus the grid, hour gaps, money and FSA tracking. Covered+ adds unlimited kids, camps and alarms. It's an auto-renewable subscription, monthly or yearly, with a 2-week free trial of the yearly plan for new subscribers. The price is shown in the app before you buy.</p>
<p><strong>How do I cancel or change my subscription?</strong><br>Go to <a href="https://apps.apple.com/account/subscriptions">your App Store subscriptions</a>. Cancel at least 24 hours before the period ends to avoid the next charge. What you added stays viewable and editable if you cancel. Alarms may be limited to the 1 camp the free plan includes.</p>
<p><strong>I subscribed on another device. How do I get it here?</strong><br>Open Settings in Covered and tap Restore purchases while signed in with the same Apple ID.</p>
<p><strong>My alarm didn't show. What should I check?</strong><br>Open Sign-ups in Covered: it says so if notifications are off. A Focus such as Sleep can also hold alerts back, so don't rely on the app as your only reminder.</p>
<p><strong>Where is my family's information stored?</strong><br>On your iPhone. We never receive it. If you back up your iPhone, that backup includes your plan so it can come back on a new phone, but not allergies, medications, doctor, insurance or kid notes. Use Settings › Export everything to keep a full copy, and Settings › Erase everything to delete it.</p>
<p><strong>Does Covered give tax advice?</strong><br>No. The Dependent Care FSA tracker helps you keep records using published IRS rules. Your plan administrator decides what is reimbursed.</p>
<p><strong>What does "Share anonymous usage data" do?</strong><br>When it's on, Covered sends anonymous events about which screens and features are used, so we know what to improve. It never includes names, kids' details, camp names or amounts. Turn it off any time in Settings.</p>
"""
(OUT / 'support.html').write_text(page('Support', support))
print('built', sorted(p.name for p in OUT.glob('*.html')))
