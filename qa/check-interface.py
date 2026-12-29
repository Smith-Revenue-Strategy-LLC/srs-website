#!/usr/bin/env python3
"""Regression gate for the 2026-12-29 interface fixes. exit 0 = pass.

Each check is a thing Rodney saw on the live site:
  1. the header tagline was clipped ("...PEOPLE CAN D") at a large browser text size
  2. section headings grew to 80px on some pages and 28px on others
  3. header and footer carried two different slogans
  4. lime side stripes, and lime type in the footer values
  5. every page sat on a different left edge
Pages are read from disk, never from a list.
"""
import glob, os, re, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
css = re.sub(r"/\*.*?\*/", "", open("styles.css").read(), flags=re.S)
bad = []

def rules(sel):
    """Bodies of every rule whose selector list contains sel exactly."""
    return [b for s, b in re.findall(r"([^{}]+)\{([^{}]*)\}", css)
            if sel in [x.strip() for x in s.split(",")]]

for b in rules(".brand-words"):
    if re.search(r"overflow:\s*hidden|max-width:", b):
        bad.append(".brand-words can clip the tagline again (max-width or overflow: hidden)")
for tag, tok in (("h1", "--type-h1"), ("h2", "--type-h2"), ("h3", "--type-h3"),
                 (".collapsible-heading", "--type-h2")):
    sizes = re.findall(r"font-size:\s*([^;]+);", " ".join(rules(tag)))
    if sizes != ["var(%s)" % tok]:
        bad.append("%s must be sized once, by %s. Found %s" % (tag, tok, sizes))
for sel in (".content-page h1", ".page-hero h1", ".lane-band h2"):
    if any("font-size" in b for b in rules(sel)):
        bad.append("%s overrides the type scale" % sel)
for m in re.finditer(r"border-left:\s*([2-9]|\d\d)px", css):
    bad.append("colored side stripe is back: " + m.group(0))
if any("--lime" in b for b in rules(".foot-principles dt")):
    bad.append("footer value names are lime again")
for sel in (".site-header", ".site-footer", ".content-page", ".privacy-page", ".section",
            ".page-hero", ".hero", ".lane-band", ".why-chip"):
    if not any("var(--gutter)" in b for b in rules(sel)):
        bad.append("%s is off the shared left edge (--gutter)" % sel)

pages = 0
for f in sorted(glob.glob("**/*.html", recursive=True)):
    s = open(f).read()
    top = re.search(r'class="brand-words".*?<small>(.*?)</small>', s, re.S)
    foot = re.search(r'class="foot-brand-name">.*?</p>\s*<p>(.*?)</p>', s, re.S)
    if not (top or foot) or f.startswith("qa/"):
        continue
    pages += 1
    if not (top and foot) or top.group(1).strip() != foot.group(1).strip():
        bad.append("%s: header and footer slogans differ" % f)
if pages < 7:
    bad.append("only %d pages found with a header, expected 7 or more" % pages)

print("checked styles.css and %d pages" % pages)
for b in bad:
    print("  FAIL ", b)
print("RESULT:", "FAIL" if bad else "PASS - slogan, type scale, stripes, footer color, left edge")
sys.exit(bool(bad))
