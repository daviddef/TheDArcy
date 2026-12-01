#!/usr/bin/env python3
"""One flat index over everything this archive can point at.

The sibling archives fold diacritics so a reader typing "Gracisce" finds
"Gračišće". This family's problem is different and worse: the spelling of its
surnames moves about within English. A reader who knows their
great-grandmother as a SANIGER will not find SINNEGAR, and the archive's own
/berkeley page lists eleven forms of that one name. So every entry carries an
alias blob alongside its text, and a search for any form finds all of them.

Writes site/public/searchindex.json.
"""
import json, os, re, sys, unicodedata, html, collections
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import outdir
from autolink_strip import plain as _unlinked
from check_search_text import found_code

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "site", "src", "data")
DIST = outdir.out()
# Written to public/, not src/data/: at ~300 KB this is fetched by the search
# page on demand rather than inlined into every build of the HTML.
OUT = os.path.join(ROOT, "site", "public", "searchindex.json")

# ── Spelling families. Type any member, find every member. ───────────────────
# Sources: /name (D'Arcy coined twice), /berkeley (eleven Saniger forms found in
# the Gloucestershire registers), and the Queensland death index, which spells
# the same woman Mulcahy, Mulchy and Mulchay in three registrations.
ALIASES = [
    ["d'arcy", "darcy", "d arcy", "darcey", "d'arcey", "darci", "dorchaidhe",
     "o dorchaidhe", "arcy"],
    ["sneyd", "snead", "sneed", "snayd", "sneid", "snyde"],
    # Nineteen forms are attested for this family, and the two rarest are the
    # oldest: SANYGER and SYNIGER are the 1608 muster's spellings and appear in
    # no register here. The Swonhunger group is the same name before it wore
    # down — Smyth of Nibley, writing in 1639, calls Saniger the corruption.
    ["saniger", "sainger", "sanigar", "sanigaer", "sinager", "sinneger",
     "sinnegar", "sinegar", "synegar", "synager", "singer",
     "sanigor", "sanigear", "sanigre", "sinagar", "sinigar", "sinnigar",
     "siniger", "sanninger", "sanyger", "syniger", "sannigar", "sanniger",
     "sanegar", "saneger", "sannegar", "sanger", "sineger",
     "swanhanger", "swanhangar", "swonhunger", "swonhungre", "swonhongre",
     "swannanger", "swonhanger",
     # Added 15 September 2026. All three are attested in documents read that
     # day, and the absence of SWANHUNGER cost real work: a sweep of TBGAS
     # volume 6 returned nought and was nearly set aside, because J. H. Cooke
     # spells it Swanhunger throughout — and volume 6 is the article that
     # joins the medieval family to the later one.
     "swanhunger", "swonhangre", "swanhangre",
     # Added 16 September 2026, after fifteen spellings were put to one
     # baptism index and twelve returned entries. Eleven of the twelve
     # were already here; SYNIGAR was not, and it is the oldest register
     # form the sweep found — King's Stanley, 1591 to 1596, four children
     # of a William, which is thirty years before the earliest Berkeley
     # entry under any other spelling.
     "synigar"],
    ["mulcahy", "mulchy", "mulchay", "mulcahey", "mulcahy"],
    ["blum", "blume", "bloom"],
    ["murdoch", "murdock", "murdo"],
    ["atkinson", "atkinsone"],
    ["wakefield", "wakefeild"],
    ["keeling", "keelinge"],
    ["creech", "creagh"],
    ["atwell", "attwell"],
    ["lindesay", "lindsay", "lindsey"],
    ["seigfried", "seigfred", "siegfried"],
]
ALIAS = collections.defaultdict(set)
for grp in ALIASES:
    for w in grp:
        ALIAS[w] |= set(grp)


# The fold comes from the kit so this archive and the search box agree about
# what a letter is. The local one knew ’ and æ but not ø, so «født stuart»
# could not be found by typing fodt. The ALIAS expansion below stays here —
# only this archive knows that SANIGER and SINNEGAR are the same family.
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "site", "node_modules", "@daviddef", "archive-kit", "kit", "tools"))
import searchkit  # noqa: E402

fold = searchkit.fold


def expand(text):
    """Every alias of every word in the text, so any spelling finds the rest."""
    out = set()
    for w in re.findall(r"[a-z']+", fold(text).lower()):
        if w in ALIAS:
            out |= ALIAS[w]
    return " ".join(sorted(out))


rows = []
seen = set()


# ── the living are not in the search index ───────────────────────────────────
# David's ruling, 16 October 2026: a living person's page is noindex, which
# takes it out of the sitemap AND out of this index. Their pages are under
# /people/ and that tree is skipped below; what this removes is the other way a
# name gets in, which is the first 4,000 characters of the text of every OTHER
# page. A family page that names a living wife or a living sister would make
# her findable by name through this box. The tree is read here (it is on the
# machine that builds this, and is gitignored, so CI never runs this tool) and
# every living person's name is cut out of whatever is indexed.
# A name a published dead person ALSO carries is left alone: the string cannot
# tell them apart, and the dead person's name is worth more in the index.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def living_name_pattern():
    from gedcom import load, display, classify_living
    people, families = load()
    flags = classify_living(people, families)
    names = {display(p) for pid, p in people.items() if flags.get(pid)}
    dead = {display(p) for pid, p in people.items() if not flags.get(pid)}
    names = sorted((n for n in names - dead if len(n.split()) >= 2), key=len, reverse=True)
    if not names:
        return None, None, 0
    rx = re.compile(r"(?<![\w'])(?:" + "|".join(re.escape(n) for n in names) + r")(?![\w'])")
    # A living name that sits INSIDE a longer dead one — «Bruce Atwell» in «Eric
    # George Bruce Atwell» — is not a living person turning up. Those dead names
    # are protected, longest first, so the cut does not take a piece out of them.
    protect = sorted((d for d in dead if rx.search(d)), key=len, reverse=True)
    prx = re.compile(r"(?<![\w'])(?:" + "|".join(re.escape(d) for d in protect) + r")(?![\w'])") if protect else None
    return rx, prx, len(names)


try:
    LIVING_RX, PROTECT_RX, N_LIVING_NAMES = living_name_pattern()
except Exception as e:      # no GEDCOM here: say so, and do not pretend to have scrubbed
    LIVING_RX, PROTECT_RX, N_LIVING_NAMES = None, None, 0
    print(f"search index: the tree could not be read ({e}); living names NOT scrubbed")


def scrub(text):
    if not (LIVING_RX and text):
        return text
    held = []
    if PROTECT_RX:
        def keep(m):
            held.append(m.group(0))
            return f"\x00{len(held) - 1}\x00"
        text = PROTECT_RX.sub(keep, text)
    text = LIVING_RX.sub("", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: held[int(m.group(1))], text)


def add(kind, title, sub, href, extra=""):
    title, sub, extra = scrub(title), scrub(sub), scrub(extra)
    key = (kind, title, href)
    if key in seen:
        return
    seen.add(key)
    raw = " ".join(x for x in (title, sub, extra) if x)
    r = searchkit.row(kind, title, sub, href, extra)
    r["s"] = r["s"][:150]          # this archive's subtitles run long
    r["q"] = (r["q"] + " " + expand(raw)).strip()
    rows.append(r)


def L(f):
    p = os.path.join(D, f)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def declared_copies():
    """The slugs of tree people declared to be a duplicate of another (data/same-person.json).
    A copy keeps its address and says so, but it is not offered in search: the person is
    already there under the primary, and two results for one human is how a reader is
    told there were two. Looked up by tree id, never by slug, because a slug is derived."""
    import slugrule
    pairs = (L("same-person.json") or {}).get("pairs", [])
    sl = slugrule.slugs()
    return {sl[x["copy"]] for x in pairs if x["copy"] in sl}


def main():
    # ── people, from the built pages so living-person redaction is honoured ──
    reg = L("register.json") or {"groups": []}
    prov = L("provenance.json") or {}
    copies = declared_copies()

    people = {}
    for g in reg["groups"]:
        for r in g["rows"]:
            if r["kind"] != "tree":
                continue
            slug = r["link"].rsplit("/", 1)[-1]
            if slug in copies:
                continue          # a declared duplicate: kept at its address, not offered in search
            people[slug] = r
            pv = prov.get(slug, {})
            tags = []
            if pv.get("line"):
                tags.append("direct line ancestor")
            if pv.get("graft"):
                tags.append(f"above the {pv['graft']} graft")
            if pv.get("rel"):
                tags.append("relationship written in a record")
            add("Person", r["name"], r["says"], r["link"] + "/",
                g["surname"] + " " + " ".join(tags))

    # ── register entries that are NOT tree people: the non-kin this archive met
    for g in reg["groups"]:
        for r in g["rows"]:
            if r["kind"] == "record":
                add("Register", r["name"], f'{r["says"]} — {r["source"]}',
                    "/register/?q=" + r["name"].replace(" ", "%20"), g["surname"])

    for pl in (L("places.json") or []):
        nm = pl.get("name") or pl.get("place") or ""
        if nm:
            add("Place", nm, pl.get("region") or pl.get("country") or "",
                "/places/", nm)

    for f in (L("families.json") or []):
        add("Family", f["surname"], f"{f.get('published', 0)} people published",
            "/families/", f["surname"])

    # ── every page of the site, from its own built HTML ─────────────────────
    if os.path.isdir(DIST):
        for dirpath, _, files in os.walk(DIST):
            if "index.html" not in files:
                continue
            rel = os.path.relpath(dirpath, DIST).replace(os.sep, "/")
            if rel == ".":
                rel = ""
            if rel.startswith(("people/", "who/")):
                continue                       # already indexed, one row each
            src = open(os.path.join(dirpath, "index.html"),
                       encoding="utf-8", errors="ignore").read()
            if re.search(r'<meta[^>]*name=["\']robots["\'][^>]*noindex', src, re.I):
                continue                       # a noindex page is not indexed here either
            text = _unlinked(src)              # no <script>, no <style>, no linker wrappers
            m = re.search(r"<h1[^>]*>(.*?)</h1>", text, re.S)
            if not m:
                continue
            title = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
            dek = re.search(r'<meta name="description" content="([^"]*)"', src)
            body = html.unescape(re.sub(r"<[^>]+>", " ", text))
            body = re.sub(r"\s+", " ", body)[:4000]
            add("Page", title, html.unescape(dek.group(1)) if dek else "",
                "/" + rel + ("/" if rel else ""), body)

    rows.sort(key=lambda r: (r["k"], r["t"]))
    coded = found_code(rows)
    if coded:                           # refuse before writing: a polluted file gets committed
        print(f"search index: NOT WRITTEN, {len(coded)} entries carry CSS or script text, e.g. "
              + ", ".join(f"{r['h']} ({what})" for r, what in coded[:3]))
        raise SystemExit(1)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))
    kinds = collections.Counter(r["k"] for r in rows)
    size = os.path.getsize(OUT) / 1024
    print(f"search index: {len(rows)} entries, {size:.0f} KB"
          f"  ({N_LIVING_NAMES:,} living name phrases scrubbed from the text)")
    for k, n in kinds.most_common():
        print(f"   {k:10s} {n}")


if __name__ == "__main__":
    main()
