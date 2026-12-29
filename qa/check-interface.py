#!/usr/bin/env python3
"""Regression gate for the 2026-12-29 interface fixes. exit 0 = pass.

Each check is a thing Rodney saw on the live site:
  1. the header tagline was clipped ("...PEOPLE CAN D") at a large browser text size
  2. section headings grew to 80px on some pages and 28px on others
  3. header and footer carried two different slogans
  4. lime side stripes, and lime type in the footer values
  5. every page sat on a different left edge
Added later the same day with the un-slop pass (interface-taste rules 2.1, 2.4, 2.7, 4.5, 5.4):
  6. no small-caps line above a heading, no gradient, no glow, no dot between facts,
     no arrow on a row, and small text comes in one size (--type-small)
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
if re.search(r"box-shadow:\s*inset [2-9]px 0 0", css):
    bad.append("side stripe is back, drawn as an inset shadow")
for m in re.finditer(r"border-left:\s*([2-9]|\d\d)px", css):
    bad.append("colored side stripe is back: " + m.group(0))
if any("--lime" in b for b in rules(".foot-principles dt")):
    bad.append("footer value names are lime again")
for sel in (".site-header", ".site-footer", ".content-page", ".privacy-page", ".section",
            ".page-hero", ".hero", ".lane-band", ".why-chip"):
    if not any("var(--gutter)" in b for b in rules(sel)):
        bad.append("%s is off the shared left edge (--gutter)" % sel)

h1 = re.search(r"--type-h1:[^;]*?([\d.]+)rem\);", css)
if not h1 or float(h1.group(1)) > 2.25:
    bad.append("page titles can grow past 36px (--type-h1). Rodney, 2026-12-29: too big")

# The name is SuperOS, always: never SUPEROS, Super OS or Superos, and never inside a
# label the stylesheet turns to capitals.
for f in sorted(glob.glob("*.html") + glob.glob("pricing/**/*.html", recursive=True)):
    t = re.sub(r"<!--.*?-->", "", open(f).read(), flags=re.S)
    for m in re.finditer(r"super\s?os\b", t, re.I):
        if m.group(0) != "SuperOS" and t[m.start() - 1] not in "/-\"" and t[m.end()] not in "-":
            bad.append("%s: %r must be written SuperOS" % (f, m.group(0)))
    for m in re.finditer(r'class="(eyebrow|terminal-label|lane-band-eyebrow)"[^>]*>[^<]*SuperOS', t):
        bad.append("%s: SuperOS sits in an all-caps label, add eyebrow-name" % f)

# The small-caps line above a heading is gone from every page, and its styles with it.
for f in sorted(glob.glob("*.html") + glob.glob("pricing/**/*.html", recursive=True)):
    t = re.sub(r"<!--.*?-->", "", open(f).read(), flags=re.S)
    if re.search(r'class="[^"]*(eyebrow|terminal-label)', t):
        bad.append("%s: small-caps label above a heading is back" % f)
    if 'class="brand-words"' in t:
        main = t[t.find("<main"):t.find("</main>")]
        if re.search(r"&middot;|\u00b7", main):
            bad.append("%s: dot separator between facts" % f)
        if re.search(r"&rarr;|\u2192", main):
            bad.append("%s: arrow character on a row or button, use .chevron" % f)
if "gradient(" in css:
    bad.append("gradient is back in styles.css")
for m in re.finditer(r"box-shadow:[^;]*\b0 0 \d\dpx[^;]*;", css):
    bad.append("glow is back: " + m.group(0))
for sel in (".offer-rows dt small", ".event-photo-strip figcaption", ".event-detail-list span"):
    if not any("var(--type-small)" in b for b in rules(sel)):
        bad.append("%s is off the one small text size (--type-small)" % sel)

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

# The two Kickstart pages carry no site header, so they were outside every check above
# until 2026-12-29. They share kickstart.css, held to the same rules.
def kickstart_misses(css, page_src):
    out = []
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for pat, why in ((r"border-(left|top|right|bottom):\s*([2-9]|\d\d)px", "colored stripe"),
                     (r"gradient\(", "gradient"), (r"(box|text)-shadow:", "shadow or glow"),
                     (r"[;{]color:\s*(var\(--lime\)|#aef23f)", "lime text")):
        out += ["%s is back: %s" % (why, m.group(0)) for m in re.finditer(pat, css)]
    sizes = set(re.findall(r"font-size:\s*([^;}]+)", css))
    out += ["text size off the scale: " + x for x in sorted(sizes)
            if x not in ("var(--type-h1)", "var(--type-h2)", "var(--type-small)", "1rem")]
    for f, t in page_src.items():
        t = re.sub(r"<!--.*?-->|<svg.*?</svg>|<script.*?</script>", "", t, flags=re.S)
        if "<style" in t or 'href="/kickstart.css"' not in t:
            out.append("%s: styles must come from kickstart.css only" % f)
        if re.search(r"&middot;|\u00b7|&rarr;|\u2192", t):
            out.append("%s: dot separator or arrow character" % f)
        if re.search(r"<p[^>]*>[^<]*</p>\s*<h1", t):
            out.append("%s: small line above the title is back" % f)
    return out

KICK = sorted(glob.glob("kickstart*.html"))
if len(KICK) < 2:
    bad.append("expected both Kickstart pages, found %s" % KICK)
bad += ["kickstart: " + x for x in kickstart_misses(open("kickstart.css").read(),
                                                     {f: open(f).read() for f in KICK})]

print("checked styles.css and %d pages, kickstart.css and %d pages" % (pages, len(KICK)))
for b in bad:
    print("  FAIL ", b)
print("RESULT:", "FAIL" if bad else "PASS - slogan, type scale, stripes, footer color, left edge, labels, gradients, separators")
sys.exit(bool(bad))
