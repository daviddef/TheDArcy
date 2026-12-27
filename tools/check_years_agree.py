#!/usr/bin/env python3
"""Does every page that prints a person's years print the years THEIR page prints?

Written 16 October 2026, and rewritten the same day. It began as a check on one
chart (check_chart_years.py) after /tree drew William Hartley Sneyd as 1838–1902
for weeks while his own page said 1837–1902. Fixing the chart and looking again
found the SAME fault in six more places, which is the real finding: this archive
keeps a corrections map (lib/corrections.js) for where its research overturned
the family tree, and every page that prints a lifespan has to remember to read
it. Person pages did. Pedigree cards did. The chart, /people, /bloodline,
/register, /graves, /sneyd and /families did not. Patching renderers one at a
time is how it recurred; this refuses the whole class.

IT READS ONLY THE BUILT HTML, because the fault lives between two readers of one
fact and no gate that reads one source can see it. For every link to a person
page, anywhere on the site, followed by a lifespan — either just after the link
or inside it, which is how a card is built — the years must be the years that
person's own page prints. It never asks which is right. That is a research
question. It asks only whether the archive agrees with itself.

THREE THINGS IT DOES NOT DO, SAID PLAINLY. It cannot see /bloodline, which embeds its
data as JSON for the browser and prints no person links to compare; that page was fixed
and checked by hand, and a regression there would pass this gate. It compares only a lifespan with
both ends, each a year, a «c.» year or a full date («1837–11 Sep 1902»), and it compares the two
YEARS: a wrong day or month is not checked, nor a «b. 1814» or a lone death year beside a link (the fourth
clause reads those from the person's own page). And it compares what is
printed beside a LINK, so a lifespan in running prose that happens to name
somebody is not seen — which is also why /changes and /corrections can quote the
tree's old year, on purpose, without tripping it.

SECOND CLAUSE, ADDED THE SAME WEEK: THE PROSE CASE. Everything above compares a lifespan printed
beside a LINK, so a birth year typed into a sentence is invisible to it, and that is exactly where
the stale 1810 for Samuel Charles Sneyd survived on two hand-written pages after his correction
was made. So for each person in lib/corrections.js whose birth or death year the archive has
overturned, the TREE's lifespan (and the tree's full dates) must not appear in the text of any
page within 160 characters of that person's name, unless the words around it quote it as the
tree's claim. The pages whose job is narrating errors (/changes, /corrections, /worklist,
/searched, and /whats-new, which is built from those logs) are exempt, because they quote the old
value on purpose and say why. What this cannot
see: a stale year written WITHOUT the person's name beside it, or in a different form than the
tree's own lifespan string; and it does not read data files, only built pages.

THIRD CLAUSE: THE CAUSE, NOT THE SYMPTOM. Four of the six stale years found in two days had one
origin: a record line said "the tree says <year>" for a person the archive had read a register for,
and the person never reached lib/corrections.js, so only the pages that read the map were right. The
prose clause cannot see a person who is not in the map at all. So every record line in register.json
that states what the tree says, with a year the record's own text does not contain, must name a person
who IS in the map. It covers only that phrasing ("the tree says / puts / gives / said / has ..."): a
discrepancy recorded in other words escapes it, and a person genuinely left uncorrected on purpose
belongs in UNRESOLVED below with the reason.

FOURTH CLAUSE: THE PICTURE. The first place this was found was the chart on /tree, and until
30 November 2026 this file refused if no link it compared sat on a chart box. That chart left the
site on 25 November: /tree sends the reader to the Tree Canvas and keeps only its list of walls,
which prints no years. The picture is now drawn in the browser from the tree data embedded in
/roots/view.html, so there is no person link beside a lifespan to read. This clause reads that data
and compares each person's birth and death years in it, drawn or listed as unplaced, with the years their page prints. The data is
a committed file (data/tree-page/roots.html, made by tools/build-tree-page.py) that no site build
regenerates, so it goes stale when a correction is made and the builder is not run again. Each side
the page prints is held on its own, so a page that prints one end only («b. 1928», «d. 1937») is read
too, and where a page prints a year the data may not leave it empty or mark the death as not recorded
(the viewer draws «?»). What it cannot see: a side the page's heading leaves out (it drops dates such as
«BEF 1621», which the data draws at their first year), and what the viewer's script does with the numbers.
It runs last, so a stale picture does not stop the other clauses from reporting.

A check that examined nothing must not pass. It prints how many links and drawn people it compared,
refuses at zero links, and separately refuses if the picture is missing, cannot be read, or yields
no birth year or no death year to compare, because a change of file or field names there must not
silently drop the first place this was found out of the count.

WHERE IT RUNS. Since 1 December 2026 it is `npm run check:years`, a step of `npm run build` in
site/package.json after the pages are built and linked, so the deploy workflow runs it on every push to
main and build.sh runs it on both its passes. Before that only build.sh ran it, and a push could deploy a
disagreement. It reads the built pages and committed data, never the GEDCOM. THE CONSEQUENCE: the drawn tree is
committed output that no build regenerates, so a correction that changes the years of somebody on it fails
the build until `python3 tools/build-tree-page.py --accept-unique` has been run, which needs the Record
Atlas checkout (data/tree-page/README.md), and what it writes has been committed.
"""
import os, re, sys, glob, html, json, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import outdir
    DIST = outdir.out()
except ImportError:
    _o = os.environ.get("ARCHIVE_OUT")
    DIST = os.path.join(os.path.dirname(HERE), "site", _o) if _o else os.path.join(os.path.dirname(HERE), "site", "dist")

# ONE LIFESPAN, HOWEVER ITS ENDS ARE WRITTEN. Until 30 November 2026 this read only a bare «YYYY–YYYY», so a
# page printing a full date at either end was not read at all: 327 of the 461 person pages that print both
# ends, and among them the man this was written for. Either end may be a year, «c. 1665», or «11 Sep 1902»; years() keeps the two years.
DATE = r"(?:c\.\s*)?(?:\d{1,2}\s+[A-Z][a-z]{2,8}\s+)?\d{4}"
Y = r"(%s\s*[–-]\s*%s)" % (DATE, DATE)
H1 = re.compile(r"<h1[^>]*>")
# THE TEXT AFTER THE LINK IS LOOKED AT, NOT CONSUMED. When it was consumed, any link starting inside those
# 170 characters was never examined, which in a list or a table is the next person.
LINK = re.compile(r'<a [^>]*href="/people/([a-z0-9-]+)/?"[^>]*>(.*?)</a>(?=(.{0,170}))', re.S)
TREE_DATA = re.compile(r"\bconst TREE\s*=\s*")
ONE_END = re.compile(r"([bd])\.\s*(%s)" % DATE)


def text(markup):
    return html.unescape(re.sub(r"<[^>]+>", " ", markup))


def years(span):
    """«c. 1628 – 7 May 1660» -> «1628–1660»."""
    return "\u2013".join(re.findall(r"\d{4}", span))


def read(f):
    return open(f, encoding="utf-8", errors="ignore").read()


def truth():
    """slug -> the years that person's own page prints, from its eyebrow."""
    t = {}
    for f in glob.glob(os.path.join(DIST, "people", "*", "index.html")):
        slug = f.split(os.sep)[-2]
        s = read(f)
        m = H1.search(s)
        if not m:
            continue
        # The kit's PersonPage (4 November 2026) prints the lifespan under the name, in <p class="plife">;
        # the older page printed it in an eyebrow above the h1. Read the first, fall back to the second.
        pl = re.search(r'<p class="plife">(.*?)</p>', s, re.S)
        if pl:
            ys = re.findall(Y, text(pl.group(1)))
            if ys:
                t[slug] = years(ys[-1])
            continue
        ys = re.findall(Y, text(s[max(0, m.start() - 400):m.start()]))
        if ys:
            t[slug] = years(ys[-1])
    return t


def one_ended():
    """slug -> «1928–» or «–1937», for a person page that prints one end only. The fourth clause alone reads
    these: the others compare whole lifespans."""
    t = {}
    for f in glob.glob(os.path.join(DIST, "people", "*", "index.html")):
        pl = re.search(r'<p class="plife">(.*?)</p>', read(f), re.S)
        m = pl and ONE_END.fullmatch(text(pl.group(1)).strip())
        if m:
            y = years(m.group(2))
            t[f.split(os.sep)[-2]] = y + "\u2013" if m.group(1) == "b" else "\u2013" + y
    return t


# /whats-new is the kit's digest of the search log, the corrections and the worklist, and holds nothing else.
# Its rows are dated records of what was searched for, the tree's own date included, and are never edited.
NARRATING = {"changes", "corrections", "worklist", "searched", "whats-new"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]


def _fold(x):
    return re.sub(r"\s+", " ", html.unescape(x)).replace("-", "\u2013").lower()


def corrected_people(tr):
    """{slug: (name, [needles])}: for each person whose born/died the corrections map overturns, what the
    TREE says, as strings a page could print. Read from the committed data and corrections.js only."""
    import json
    src = read(os.path.join(os.path.dirname(HERE), "site", "src", "lib", "corrections.js"))
    body = src[src.index("export const CORRECTIONS"):src.index("export const yearOf")]
    slugs = []
    for m in re.finditer(r'^  "([a-z0-9-]+)": \{', body, re.M):
        blk = body[m.end():]
        blk = blk[:blk.index("\n  },")]
        if re.search(r"^\s+(born|died):", blk, re.M):
            slugs.append(m.group(1))
    sys.path.insert(0, HERE)
    import slugrule
    id_by_slug = {v: k for k, v in slugrule.slugs().items()}
    data = os.path.join(os.path.dirname(HERE), "site", "src", "data")
    rows = {}
    for f in ("ancestors", "families", "relatives"):
        d = json.load(open(os.path.join(data, f + ".json"), encoding="utf-8"))
        items = [m for fam in d for m in fam["members"]] if f == "families" else (d if isinstance(d, list) else [])
        for r in items:
            if isinstance(r, dict) and r.get("id") and r["id"] not in rows:
                rows[r["id"]] = r
    out = {}
    for sl in slugs:
        r = rows.get(id_by_slug.get(sl))
        if not r:
            continue
        needles = set()
        if r.get("life"):
            needles.add(_fold(re.sub(r"\s", "", r["life"])))
        # A FULL DATE IS A NEEDLE ONLY FOR THE FIELD THE ARCHIVE OVERTURNED. The first version added the tree's
        # death date for everybody and flagged Robert D'Arcy's 13 May 1827, which is RIGHT: the archive corrected
        # his birth, not his death. A needle that fires on a correct statement teaches people to ignore the gate.
        truth_years = ((tr.get(sl) or "").replace("\u2013", "-").split("-") + ["", ""])[:2]
        for k, ty in (("born", truth_years[0]), ("died", truth_years[1])):
            if not ty or str(ty) in str(r.get(k) or ""):
                continue                          # the finding agrees with the tree on this field
            ty_tree = re.search(r"\d{4}", str(r.get(k) or ""))
            if ty_tree:                           # "born 1787", "b. 1787", "died 1856", "d. 1856"
                for w in (("born", "b.") if k == "born" else ("died", "d.")):
                    needles.add(_fold("%s %s" % (w, ty_tree.group(0))))
            m = re.match(r"^(\d{1,2})\s+([A-Za-z]{3})[A-Za-z]*\s+(\d{4})$", str(r.get(k) or "").strip())
            if m:
                mon = next((x for x in MONTHS if x[:3].lower() == m.group(2).lower()), None)
                if mon:
                    needles.add(_fold("%d %s %s" % (int(m.group(1)), mon, m.group(3))))
        words = re.sub(r"[^\w' -]", " ", r.get("name") or "").split()
        names = {_fold(" ".join(words))}
        if len(words) >= 2:
            names.add(_fold(words[0] + " " + words[-1]))
        tree_years = (re.findall(r"\d{4}", str(r.get("life") or "")) + ["", ""])[:2]
        out[sl] = (r.get("name"), sorted(n for n in needles if n), sorted(n for n in names if n), tree_years)
    return out


def stale_prose(pages, tr):
    """Pages that print a corrected person's TREE year beside their name, as if it were the finding."""
    people = corrected_people(tr)
    # a needle is only a fault where the archive actually disagrees with it
    live = {}
    for sl, (nm, needles, names, tree_years) in people.items():
        truth = tr.get(sl)
        live[sl] = (nm, [n for n in needles if n != truth], names)
    n_needles = sum(len(v[1]) for v in live.values())
    # the corrected years, per person, for the comparison exemption
    # ONLY A YEAR THAT DIFFERS FROM THE TREE'S COUNTS AS «THE CORRECTED VALUE STATED BESIDE IT». The first version
    # took every year of the corrected lifespan, so a stale «1810–1885» was excused by the 1885 inside itself,
    # which the archive never changed. A planted fault found it: the gate passed a statement it should refuse.
    truth_tokens = {}
    for sl in live:
        yrs = re.findall(r"\d{4}", tr.get(sl) or "")
        ty = people[sl][3]
        truth_tokens[sl] = {y for i, y in enumerate(yrs[:2]) if i < 2 and y != ty[i]}
    bad = []
    for f in pages:
        page = os.path.relpath(f, DIST).replace(os.sep, "/").replace("/index.html", "") or "/"
        if page in NARRATING:
            continue
        s = read(f)
        mk = s.find("Corrected against the family tree")
        if mk != -1:                          # the correction box quotes the tree's year on purpose
            end = s.find("</ul>", mk)
            s = s[:mk] + s[end:] if end != -1 else s[:mk]
        # THE «EVERYWHERE X APPEARS» SECTION IS EXCERPTS OF OTHER PAGES, gathered by a script. A snippet is cut at
        # a fixed length, so it can quote a narrating page's old value and lose the words that said it was old.
        # The page it was cut from is checked in its own right (or exempt as a narrating page), so nothing is lost.
        em = re.search(r"<h2>Everywhere .{0,80}? appears in this archive</h2>.*?</section>", s, re.S)
        if em:
            s = s[:em.start()] + s[em.end():]
        # The kit's PersonPage (4 November 2026) draws the same excerpts as <section data-section="more">.
        s = re.sub(r'<section[^>]*data-section="more".*?</section>', " ", s, flags=re.S)
        # THE «WHERE WE HAVE LOOKED» SECTION (26 December 2026) prints the search register's own rows (the
        # kit's #looked, built from searched.json). /searched holds them in full and is in NARRATING, so this
        # is excerpts of a narrating page, like the section above: a book title may carry the tree's year
        # on purpose («The gallant Major George Pitt D'Arcy 1783–1849», Macqueen 2020), and the register
        # row is checked in its own right.
        lm = re.search(r'<section[^>]*id="looked"[^>]*>', s)
        if lm:                                # the section holds a nested <section>: close at its own end tag
            depth, pos = 1, lm.end()
            for tm in re.finditer(r"<(/?)section\b", s[pos:]):
                depth += -1 if tm.group(1) else 1
                if depth == 0:
                    end = s.find(">", pos + tm.end())
                    s = s[:lm.start()] + " " + s[end + 1:]
                    break
        t = _fold(re.sub(r"<[^>]+>", " ", re.sub(r"<style.*?</style>|<script.*?</script>", " ", s, flags=re.S)))
        for sl, (nm, needles, names) in live.items():
            for nd in needles:
                for m in re.finditer(re.escape(nd), t):
                    lo, hi = max(0, m.start() - 160), m.end() + 160
                    if not any(name in t[lo:hi] for name in names):
                        continue
                    if re.search(r"\btree\b|\btree's\b", t[max(0, m.start() - 230):m.end() + 80]):
                        continue              # quoted as the tree's claim
                    if any(re.search(r"\b%s\b" % re.escape(y), t[max(0, m.start() - 220):m.end() + 220])
                               for y in truth_tokens.get(sl, ())):
                            continue
                    if any(re.search(r"\b%s\b" % re.escape(y), t[max(0, m.start() - 220):m.end() + 220])
                           for y in truth_tokens.get(sl, ())):
                        # "born 1782, not 1787" / "as 1838-1902 and his own page said 1837-1902": the old value is
                        # quoted AS the old value, with the corrected one stated right beside it. That is a
                        # comparison and not a stale claim.
                        continue
                    bad.append((page, sl, nd, t[max(0, m.start() - 70):m.end() + 40]))
    return bad, len(live), n_needles


# A person whose record line says the tree is wrong, left uncorrected ON PURPOSE. Name: reason.
UNRESOLVED = {
    # The records disagree among themselves, so there is no one year to print: the 1861 census (Fort Street, Ayr) gives
    # an age of 27 (about 1834), the 1851 census at Sorn a Francis Murdoch of 23 (about 1828) who is not joined to him,
    # and the tree about 1824. The page keeps the tree's year, labelled as the tree's, until the baptism is read.
    "Francis Murdoch": "the 1861 census age (about 1834) and the tree's year (about 1824) differ, and the 1851 Sorn Francis (about 1828) is not joined to him; no single year is settled",
}
TREE_CLAIM = re.compile(r"\bthe tree (?:says|puts|gives|said|has|had|wrote|dates|records|calls)\b([^;\u00b7\u2014]{0,100}?)(\b1[5-9]\d{2}\b)", re.I)


def pending_corrections():
    """Record lines that say 'the tree says <year>' with a year the record's own text lacks, for a person who is
    not in lib/corrections.js. Returns (pending, total_lines, disagreeing_lines)."""
    import json
    src = read(os.path.join(os.path.dirname(HERE), "site", "src", "lib", "corrections.js"))
    body = src[src.index("export const CORRECTIONS"):src.index("export const yearOf")]
    mapped = {m.group(1) for m in re.finditer(r'^  "([a-z0-9-]+)": \{', body, re.M)}
    reg = json.load(open(os.path.join(os.path.dirname(HERE), "site", "src", "data", "register.json"), encoding="utf-8"))
    tree = {}
    for g in reg["groups"]:
        for r in g["rows"]:
            if r["kind"] == "tree":
                tree.setdefault(r["name"], []).append(r["link"].rsplit("/", 1)[-1])
    total = disagree = 0
    pending = []
    for g in reg["groups"]:
        for r in g["rows"]:
            if r["kind"] != "record":
                continue
            t = str(r.get("says"))
            m = TREE_CLAIM.search(t)
            if not m:
                continue
            total += 1
            own = set(re.findall(r"\b1[5-9]\d{2}\b", t[:m.start()]))
            if m.group(2) in own:
                continue                           # the record agrees with the tree on the year
            disagree += 1
            if r["name"] in UNRESOLVED:
                continue
            if not any(sl in mapped for sl in tree.get(r["name"], [])):
                pending.append((r["name"], m.group(2)))
    return pending, total, disagree


def picture(tr):
    """The years the drawn tree carries, against the years each person's page prints.
    Returns (born_compared, died_compared, people_compared, bad), or a string saying why it could not read."""
    f = os.path.join(DIST, "roots", "view.html")
    if not os.path.isfile(f):
        return "/roots/view.html was not built"
    s = read(f)
    m = TREE_DATA.search(s)
    if not m:
        return "/roots/view.html holds no «const TREE =» data"
    try:
        tree = json.JSONDecoder().raw_decode(s, m.end())[0]
        people = tree["people"] + tree.get("undrawn", [])      # the unplaced cards carry years too
    except (ValueError, KeyError, TypeError):
        return "the tree data in /roots/view.html is not an object with a list of people"
    born = died = seen = 0
    bad = []
    printed = dict(one_ended(), **tr)
    for p in people:
        page_says = printed.get(p.get("slug"))
        if not page_says:
            continue
        # only a side the page prints is judged; an unplaced card has the key only where a year is recorded
        sides = {k: py for k, py in zip(("by", "dy"), page_says.split("\u2013")) if py and k in p}
        born += "by" in sides
        died += "dy" in sides
        seen += bool(sides)
        unrecorded = {"dy"} if p.get("dye") else set()          # drawn as «?», whatever number it carries
        if any(k in unrecorded or str(p[k]) != py for k, py in sides.items()):
            shown = "\u2013".join("?" if k in unrecorded or p.get(k) is None else str(p[k]) for k in ("by", "dy"))
            bad.append((p["slug"], shown, page_says))
    return born, died, seen, bad


def main():
    pages = glob.glob(os.path.join(DIST, "**", "index.html"), recursive=True)
    if not pages:
        print(f"  FAIL  years      no built pages under {DIST} — nothing was examined")
        return 1
    tr = truth()
    if not tr:
        print("  FAIL  years      no person page prints a lifespan in the eyebrow — the markup this "
              "reads has changed, so nothing can be compared")
        return 1
    compared = 0
    bad = collections.defaultdict(set)
    for f in pages:
        page = os.path.relpath(f, DIST).replace(os.sep, "/").replace("/index.html", "") or "/"
        s = read(f)
        # the correction box prints the tree's year on purpose, beside the finding
        s = re.sub(r"Corrected against the family tree.*?Set out in full", "", s, flags=re.S)
        for m in LINK.finditer(s):
            slug = m.group(1)
            if slug not in tr:
                continue
            inner = text(m.group(2))
            after = text(m.group(3))
            mm = re.search(Y, inner) or re.match(r"\s*[·|(\[]?\s*" + Y, after)
            if not mm:
                continue
            compared += 1
            shown = years(mm.group(1))
            if shown != tr[slug]:
                grp = page if not page.startswith("people/") else "people/*"
                bad[(grp, slug, shown, tr[slug])].add(page)
    if compared == 0:
        print("  FAIL  years      no person link followed by a lifespan could be compared — the "
              "markup has changed, or nothing was built, and that is this gate failing and not the "
              "archive passing")
        return 1
    if bad:
        print(f"  FAIL  years      {len(bad)} place(s) print a lifespan that the linked person's own page contradicts")
        for (grp, slug, shown, page_says), where in sorted(bad.items())[:8]:
            print(f"          /{grp}: {slug} — prints {shown!r}, the page says {page_says!r} ({len(where)} page(s))")
        print("          lib/corrections.js is what the person pages read; whatever prints a lifespan must too.")
        return 1
    prose, n_people, n_needles = stale_prose(pages, tr)
    if n_people == 0 or n_needles == 0:
        print("  FAIL  years      the corrections map yielded no overturned year to look for in prose \u2014 the "
              "map's layout or the data it is read against has changed, so the prose clause examined nothing")
        return 1
    if prose:
        print(f"  FAIL  years      {len(prose)} place(s) in prose print a TREE year the archive has overturned, beside the person's name")
        for page, sl, nd, ctx in prose[:8]:
            print(f"          /{page}: {sl} \u2014 prints the tree's {nd!r}, not the finding")
            print(f"              ...{ctx}...")
        print("          Fix the sentence to say the finding, or word it as the tree's claim.")
        return 1
    pend, n_lines, n_dis = pending_corrections()
    if n_lines == 0:
        print("  FAIL  years      no record line states what the tree says, so the cause clause examined nothing \u2014 "
              "the register's wording or layout has changed")
        return 1
    if pend:
        print(f"  FAIL  years      {len(pend)} record line(s) say the tree is wrong for a person who is NOT in lib/corrections.js")
        for name, yr in pend[:8]:
            print(f"          {name}: the record says the tree's {yr} is wrong, and the person pages still print it")
        print("          Add them to the map, or to UNRESOLVED in this file with the reason.")
        return 1
    pic = picture(tr)
    if isinstance(pic, str):
        print(f"  FAIL  years      {pic}, so the drawn tree, the first place this fault was found, "
              "is not being read")
        return 1
    n_born, n_died, n_drawn, pic_bad = pic
    if n_born == 0 or n_died == 0:
        print(f"  FAIL  years      the drawn tree in /roots/view.html yielded {n_born} birth year(s) and {n_died} "
              "death year(s) to compare \u2014 its field names or slugs have changed, so the picture clause "
              "examined nothing")
        return 1
    if pic_bad:
        print(f"  FAIL  years      {len(pic_bad)} person(s) are drawn on the tree with years their own page contradicts")
        for slug, shown, page_says in sorted(pic_bad)[:8]:
            print(f"          /roots/view.html: {slug} \u2014 draws {shown!r}, the page says {page_says!r}")
        print("          Rebuild the committed tree data: python3 tools/build-tree-page.py --accept-unique")
        return 1
    print(f"  ok    years      {compared} person link(s) with a lifespan and {n_drawn} person(s) on the drawn tree, "
          f"all carry the years the person's page carries; in prose, {n_people} corrected people ({n_needles} tree "
          f"value(s)) are printed nowhere as fact; and of {n_lines} record lines that state the tree's year, "
          f"{n_dis} disagree and every one is in the map")
    return 0


if __name__ == "__main__":
    sys.exit(main())
