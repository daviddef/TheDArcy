#!/usr/bin/env python3
"""IS THE SEARCH INDEX MADE OF PAGE TEXT, OR OF THE PAGE'S CODE?

1 December 2026. build_search.py turned every tag into a space and kept what stood between them, so each page's print CSS,
JSON-LD block and scripts were indexed as its words, and the kit's typesetter then put a <style> at the top of every person
and place page. Nothing failed: the file parses, every address resolves, and the search box draws what it always drew. The
cost is that part of the 4,000 characters of each page is code instead of the page.

CI builds the site and does not run build_search.py, so what ships is the COMMITTED site/public/searchindex.json. This reads
that file, and holds the stripper (tools/autolink_strip.py) to an invented page first, so a pass is not taken on trust.
build_search.py calls the same test on its rows and writes nothing if one fails.

IF IT REFUSES, repair the cause, then rewrite the index from the pages the failing run has just built:
    python3 tools/build_search.py
"""
import html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import outdir
from autolink_strip import plain

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "site", "public", "searchindex.json")

# Marks that CSS, JSON-LD and the pages' scripts leave and a sentence about a family does not. An index row is cut at a fixed
# length, so none of them needs the block to be closed.
CODE = (
    ("a CSS rule or a JSON object", re.compile(r'\{\s*"?@?[a-z-]+"?\s*:', re.I)),
    ("a CSS keyword", re.compile(r"!important\b|@(?:media|font-face|keyframes)\b|\bvar\(--", re.I)),
    ("a script", re.compile(r"\b(?:addeventlistener|queryselector(?:all)?|getelementbyid)\(|\bfunction\s*[\w$]*\([^)]{0,60}\)\s*\{", re.I)),
)


def found_code(rows):
    """[(row, what)] for every row whose title, subtitle or search text carries code."""
    out = []
    for r in rows:
        blob = " ".join(str(r.get(k, "")) for k in ("t", "s", "q"))
        for what, rx in CODE:
            if rx.search(blob):
                out.append((r, what))
                break
    return out


def selftest():
    """[what went wrong] on invented pages and rows. Empty is a pass."""
    page = ('<html><head><style data-typeset>main .ts-p{display:block}</style>'
            '<STYLE media="print">a[href^="/"]::after{content:attr(href) !important}</STYLE >'
            '<script type="application/ld+json">{"@context":"https://schema.org"}</script></head><body>'
            '<h1>An <style>.x{color:red}</style>invented page</h1><p>Before.</p>'
            '<script>var s = "<style>"; document.addEventListener("click", function (e) {});\n</script>'
            '<p>Between.</p><style>\n.y { margin: 0 }\n</style><p>After.</p></body></html>')
    text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", plain(page))).split())
    bad = []
    if text != "An invented page Before. Between. After.":
        bad.append(f"the stripper read the invented page as: {text[:300]}")
    for planted in ("main .ts-p{display:block}", '{"@context":"https://schema.org"}', "x { margin-top: .75em",
                    "color:red !important", "@media print", "var(--sans)", 'document.addeventlistener("click"',
                    "(function () { go(); })"):
        if not found_code([{"q": f"a name {planted}"}]):
            bad.append(f"the test did not see: {planted}")
    clean = ("D'Arcy, Robert: baptised 1776 {sic}; see WO 12/8483 (a function of the office): “the media” said so. "
             "darcy@example.org")
    if found_code([{"t": clean, "s": clean, "q": clean}]):
        bad.append("the test refused an ordinary sentence")
    return bad


def main():
    outdir.strict_argv()
    bad = selftest()
    if bad:
        for b in bad:
            print(f"  FAIL  searchtext self-test: {b}")
        return 1
    with open(INDEX, encoding="utf-8") as f:
        rows = json.load(f)
    pages = sum(r.get("k") == "Page" for r in rows)
    if not pages:
        print("  FAIL  searchtext  the index holds no page row: nothing was examined")
        return 1
    hits = found_code(rows)
    if hits:
        print(f"  FAIL  searchtext  {len(hits)} of {len(rows)} search index entries carry CSS or script text")
        for r, what in hits[:8]:
            print(f"        {r.get('h')}  ({what})")
        print("        Repair tools/autolink_strip.py if it let a block through, then: python3 tools/build_search.py")
        return 1
    print(f"  ok    searchtext {len(rows)} search index entries ({pages} pages), none carrying CSS or script text")
    return 0


if __name__ == "__main__":
    sys.exit(main())
