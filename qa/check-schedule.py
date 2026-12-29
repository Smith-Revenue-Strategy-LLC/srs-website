#!/usr/bin/env python3
"""Every /schedule row must open a real, separate booking page. Fails on a placeholder.

It cannot see whether a booking page says Zoom or Google Meet: Google shows that only to
the owner. Check that by eye in Google Calendar before publishing.
"""
import glob, os, re, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
OK = re.compile(r"https://(calendar\.app\.google/\w+|calendar\.google\.com/calendar/appointments/schedules/[\w-]+)$")
rows = re.findall(r'class="schedule-row" href="([^"]+)".*?<strong>([^<]+)', open("schedule.html", encoding="utf-8").read(), re.S)
bad = [] if len(rows) == 5 else ["expected 5 rows, found %d" % len(rows)]
bad += ["%s: no booking link yet (%s)" % (n, u) for u, n in rows if not OK.match(u)]
if len({u for u, _ in rows}) != len(rows):
    bad.append("two rows share one link")
for p in glob.glob("*.html"):
    if p != "schedule.html" and "#link-needed" in open(p, encoding="utf-8").read():
        bad.append(p + ": placeholder link")
sup = open("superos.html", encoding="utf-8").read()
if not any(n == "SuperOS" and sup.count('href="%s"' % u) == 2 for u, n in rows):
    bad.append("superos.html buttons do not match the SuperOS row")
print("checked %d rows" % len(rows))
print("\n".join("FAIL " + b for b in bad) or "PASS")
sys.exit(bool(bad))
