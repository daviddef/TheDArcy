# -*- coding: utf-8 -*-
"""D'Arcy's adapter for the Archive Kit's tools/build_looked.py («Where we have looked», the #looked section of a person page).

    python3 tools/looked_living.py --ged PATH-TO-THE-GEDCOM          (once, and again when the tree changes: writes the living names OUTSIDE the repository)
    python3 site/node_modules/@daviddef/archive-kit/kit/tools/build_looked.py --root . --adapter tools/looked_adapter.py     (needs the Record Atlas checkout, read-only)

What it reads: site/src/data/searched.json (the search register: {src, what, when, outcome, got, href, key, url?, tags[]?}), the people records the pages are built from
(site/src/data/ancestors.json, relatives.json and families.json: surname and the places born, died, buried and married at, for people who are not living), data/tree-page/atlas-data.json
and place_map.json (the Atlas volumes by place), and the names of everybody the tree holds who is living or held out (tools/looked_living.py; names only, never published, NOT an input the
build hashes: read here only to refuse a register row whose text names one of them).

THE LIVING GUARD IS NOT OPTIONAL. This archive names its living people on their pages (a name, a town, a country), but the tree holds hundreds more that it publishes nowhere, so the published data is
not the list. If tools/looked_living.py has not written its file, this adapter stops instead of building without the guard.

Outcome words (this archive's own, as /searched/ states them): yield = found something; null = found nothing (the control is named on the row); blocked = could not be reached; empty = the source does not
cover it. So:
  yield   -> yield
  null    -> nothing   (drawn «looked, nothing found» only where the Atlas catalogue's `cover` would exit 0 for the spellings the row itself names; otherwise «not under every spelling» or «unknown»)
  blocked -> blocked
  empty   -> not shown: «the register does not hold it» says the book is missing or out of scope, not that the name is absent from the record
Only the row's `src`, `what` and `when` (and an external `url`) are carried; `got`, which states the finding in full, is not.

Place tags. Most of this register is tagged by SOURCE (findmypast, trove, tna), not by place, so a row reached a person page only when its author had also tagged a place. The place a row was
searched at is usually stated in its SOURCE LINE («Findmypast Shropshire marriages and burials», «the Atwell household at Wilmington Square, Clerkenwell»), so the adapter adds a place tag when a place
that this archive's own people records hold (a comma-separated part of a birth, death, burial or marriage place, living people left out) appears in the source line as a whole word. It is deliberately
narrow, and each rule below exists because a row broke it (26 Dec 2026):
  * ONLY the source line is read, never `what`: that line narrates who was sought («born at Teddington», «a woman born at Aller»), a person's place and not the place searched.
  * Countries, nations, states and continents are not places for this purpose (England, Queensland, Ireland, India, America, New Zealand, Victoria...): a row «at Queensland» is not a search at one place.
  * Counties and other region-sized names are not places for this purpose either (Staffordshire, Somerset, Surrey, Midlothian, County Limerick, a province, a Kreis, a council or shire area, the Caribbean):
    a row searched «in Staffordshire» is a search of a whole county, which says nothing about any one parish a person page names. A town, parish or city that is ALSO a county's name (Limerick, Cork, Dublin) stays,
    unless the source line writes it as the county («County Limerick», «the County of Gloucester»). (David, 26 Dec 2026: the county tags were the loosest matches.)
  * A place that is the name of a PERIODICAL, MUSEUM, SCHOOL or COLLEGE is not a place searched (The London Gazette, the Dublin Journal, the Sydney Herald, St Paul's School, the Victoria and Albert
    Museum): a periodical word within three words before it or six after it rules the match out. A street named for a place («Fort Street») is not the place, and neither is where someone
    was BORN («a Limerick-born Atkinson»): the row was not searched there.
  * A word that is also a SURNAME in the tree (Kent: the builder would read the tag as the Kent family) is not a place here; a word that is also a given or middle name (Thomas, Douglas,
    Keele, Brisbane) counts as a place only when no capitalised word sits right next to it («Thomas Sanniger» is a person; «the Keele baptisms» and «the Sneyd family of Brisbane» are
    places); and a place word between two capitalised words is a middle name («William Douglas Veitch»). The dedication of a church («St Mary the Virgin») is not a place.
  * It must be written with a capital letter; the longest place wins («Long Ashton» is not also «Ashton»); a place of fewer than four letters is not matched.
  Nothing is read from the record's years, a surname or a resemblance; no alias is guessed. A row's own place tags are kept as they are.
"""
import io, json, os, re, sys, unicodedata

OUT = "site/src/data/looked.json"
INPUTS = ["site/src/data/searched.json", "site/src/data/ancestors.json", "site/src/data/relatives.json", "site/src/data/families.json",
          "data/tree-page/atlas-data.json", "data/tree-page/place_map.json"]
PLACE_ALIAS = {}
NOT_WANTED = ()

VERDICT = {"yield": "yield", "null": "nothing", "blocked": "blocked"}   # `empty` is deliberately absent


def _f(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if not unicodedata.combining(c)).lower())


# countries, nations, states, provinces, islands and continents that a place string holds but that are not one place
_BROAD = {_f(x) for x in (
    "England", "Scotland", "Wales", "Ireland", "United Kingdom", "UK", "Great Britain", "Kingdom of Great Britain", "Britain", "Eng", "Greater London",
    "Australia", "Aust", "Queensland", "Qld", "New South Wales", "NSW", "Victoria", "Tasmania", "South Australia", "Western Australia", "New Zealand",
    "Italy", "Italia", "Campania", "Germany", "Deutschland", "Deutschland(HRR)", "Baden", "Baden-Württemberg", "Pfalz", "Brandenburg", "France", "Spain", "Portugal",
    "United States", "USA", "America", "Canada", "India", "Ceylon", "Persia", "Gambia", "Europe", "Africa", "Asia", "Barbados", "Madeira", "Minorca", "Jamaica",
    "North Riding", "West Riding", "East Riding")}
# counties, shires, provinces and other region-sized names that a place string holds (the «-shire» counties, and every name below, are also caught by _regional)
_COUNTY = {_f(x) for x in (
    "Cornwall", "Devon", "Dorset", "Essex", "Fife", "Gwynedd", "Lothian", "Midlothian", "Middlesex", "Northumberland", "Somerset", "Surrey", "Sussex", "East Sussex", "West Sussex",
    "Tyrone", "Rathdown", "Yorks", "Yorks Co", "Leics", "Kent", "Norfolk", "Suffolk", "Cumberland", "Westmorland", "Rutland", "Durham", "Berkshire", "West Berkshire", "Caribbean",
    "Darling Downs", "Picardie", "Somme", "Hessen", "Bayern", "Thüringen", "Kärnten", "Rheinhessen", "Böhmen", "Prussia", "Upper Palatinate", "South Holland", "Zuid Holland",
    "Western Province", "Northern Ceylon", "Southern Ceylon", "Western Ceylon", "Maharashtra", "National Capital District", "Terra Di Lavoro", "Bailiwick of Jersey",
    "Connecticut", "Georgia", "Indiana", "Maine", "Maryland", "Pennsylvania", "New York", "Washington", "Norway", "Greece", "Russia", "Iran", "Austria", "Wuertt", "Wurtemburg")}
_REGIONAL_WORDS = {_f(x) for x in ("County", "Co", "Province", "Provincia", "Region", "Regional", "Council", "District", "Kreis", "Bailiwick", "Kingdom", "Shire", "Riding")}


def _regional(part):
    """True for a county, shire, province or other region-sized name: a name ending in «shire» (Staffordshire, Ayrshire), a name on the _COUNTY list, or one that carries a word like
    County, Province, Regional or Council («County Limerick», «Toowoomba Region», «Bega Valley Shire Council»)"""
    f = _f(part)
    if f in _COUNTY or (f.endswith("shire") and f != "shire"):
        return True
    return any(_f(w) in _REGIONAL_WORDS for w in re.findall(r"[^\W_]+", str(part or "")))


# a place that is also the name of a periodical, museum, school or college is not a place searched
_TITLE = {_f(x) for x in (
    "Gazette", "Gazettes", "Journal", "Herald", "Monitor", "Chronicle", "Courier", "Courant", "Times", "Magazine", "Magazines", "Review", "Observer", "Advertiser", "Telegraph",
    "Mercury", "Examiner", "Express", "Evening", "Morning", "Standard", "Museum", "School", "College", "University", "Albert", "Directory", "Gazetteer")}
# a place word followed by one of these is a street or a building named for the place, not the place («Fort Street, Ayr»)
_STREET = {_f(x) for x in ("Street", "Road", "Square", "Lane", "Terrace", "Avenue", "Crescent", "Court", "Place")}
# ordinary words that a place string holds (a cemetery section, a compass point, a grave marker) and that are never one place
_GENERIC = {_f(x) for x in ("Down", "Section", "Sect", "Grave", "Portion", "Plot", "North", "South", "East", "West", "City", "Town", "County", "Park", "Hill", "Hall", "Street", "Road", "Church")}


def _toks(s):
    """the word tokens of a string, each as (original, folded, start, end)"""
    return [(m.group(), _f(m.group()), m.start(), m.end()) for m in re.finditer(r"[^\W_]+", str(s or ""))]


def _name_tokens(root):
    """every word of every name (and surname) in the tree's people records, living people left out: a place word that is also one of these may be a person"""
    out = set()
    def add(p):
        if p and not p.get("living"):
            for _, f, _s, _e in _toks((p.get("name") or "") + " " + (p.get("surname") or "")):
                if len(f) >= 3:
                    out.add(f)
    for rel in ("ancestors", "relatives"):
        for p in _jl(root, "site/src/data/%s.json" % rel):
            add(p)
    for fm in _jl(root, "site/src/data/families.json"):
        for m in fm.get("members") or []:
            add(m)
    return out


def place_vocabulary(people):
    """{folded place: (name, tokens)}: every comma-separated part of every place string the (not living) people records hold, minus countries, regions, ordinary words,
    the dedications of churches («St Mary») and any word that is ALSO a surname in the tree (the builder reads a tag that is a surname as a surname, so «Kent» the county
    would turn a row into a search for the Kent family)"""
    surnames = {_f(p["surname"]) for p in people if p["surname"]}
    out = {}
    for p in people:
        for s in p["places"]:
            for part in str(s).split(","):
                part = re.sub(r"\d+", "", part).strip()
                f = _f(part)
                if len(f) >= 4 and f not in _BROAD and f not in _GENERIC and f not in surnames and f not in out and not _regional(part) and not re.match(r"(?i)^(st\b|saint\b)", part):
                    out[f] = (part, [x[1] for x in _toks(part)])
    return out


def place_tags(source, vocab, nametoks):
    """the places a SOURCE LINE names (see the docstring for what is left out), as the place's own spelling in the people records"""
    text = str(source or "")
    toks = _toks(text)
    folded = [t[1] for t in toks]
    taken = [False] * len(toks)
    found = []
    def side(j, after):
        """the neighbouring token on one side, only if nothing but white space lies between it and the place"""
        if j < 0 or j >= len(toks):
            return None
        a, b = (toks[j - 1][3], toks[j][2]) if after else (toks[j][3], toks[j + 1][2])
        return toks[j] if text[a:b].strip() == "" else None
    for f, (name, ptoks) in sorted(vocab.items(), key=lambda kv: (-len(kv[1][1]), -len(kv[0]))):
        n = len(ptoks)
        if not n:
            continue
        for i in range(len(toks) - n + 1):
            if folded[i:i + n] != ptoks or any(taken[i:i + n]):
                continue
            if not toks[i][0][:1].isupper():
                continue                                                   # a place is written with a capital
            if _TITLE & set(folded[max(0, i - 3):i]) or _TITLE & set(folded[i + n:i + n + 6]):
                continue                                                   # the name of a periodical, museum, school or college
            if i + n < len(toks) and folded[i + n] in _STREET:
                continue                                                   # a street or building named for it
            if (i > 0 and folded[i - 1] in ("county", "co")) or (i > 1 and folded[i - 1] == "of" and folded[i - 2] == "county"):
                continue                                                   # «County Limerick», «Co. Cork», «the County of Gloucester»: the county, not the town of that name
            if (i > 0 and folded[i - 1] == "born") or (i > 1 and folded[i - 2] == "born") or (i + n < len(toks) and folded[i + n] == "born"):
                continue                                                   # «Limerick-born», «born at Aller»: where someone was born, not where the search was
            if n == 1:
                before = side(i - 1, False)
                after = side(i + 1, True)
                near = [x for x in (before, after) if x and x[0][:1].isupper()]
                if f in nametoks and near:
                    continue                                               # a word that is a name in the tree, next to another capitalised word: a person
                if before and after and before[0][:1].isupper() and after[0][:1].isupper():
                    continue                                               # between two capitalised words: a middle name («William Douglas Veitch»)
            for k in range(i, i + n):
                taken[k] = True
            found.append(name)
            break
    return found


def _jl(root, rel):
    with io.open(os.path.join(root, rel), encoding="utf-8") as fh:
        return json.load(fh)


def _fold(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if not unicodedata.combining(c)).lower())


def _people(root):
    """the people records the pages are built from, once each, living people left out (a living person's places are never read)"""
    seen, out = set(), []
    def add(p):
        if not p or p.get("living") or p.get("id") in seen:
            return
        seen.add(p.get("id"))
        places = [p.get("bornPlace"), p.get("diedPlace"), p.get("place"), p.get("burial")]
        places += [s.get("marriedPlace") for s in (p.get("spouses") or []) if isinstance(s, dict) and not s.get("living")]
        out.append({"surname": p.get("surname") or "", "places": [x for x in places if isinstance(x, str) and x.strip()]})
    for rel in ("ancestors", "relatives"):
        for p in _jl(root, "site/src/data/%s.json" % rel):
            add(p)
    for f in _jl(root, "site/src/data/families.json"):
        for m in f.get("members") or []:
            add(m)
    return out


def _living_names(root):
    sys.path.insert(0, os.path.join(root, "tools"))
    import looked_living                      # noqa: E402
    fp = looked_living.path()
    if not os.path.exists(fp):
        raise SystemExit("looked_adapter: %s is not here. Run tools/looked_living.py --ged PATH first: the living guard cannot be skipped." % fp)
    names = [n for n in (json.load(io.open(fp, encoding="utf-8")).get("names") or []) if isinstance(n, str)]
    # whoever the published data itself flags as living, and the people the archive names on purpose in prose, belt and braces
    for rel in ("ancestors", "relatives"):
        names += [p["name"] for p in _jl(root, "site/src/data/%s.json" % rel) if p.get("living") and p.get("name")]
    for f in _jl(root, "site/src/data/families.json"):
        names += [m["name"] for m in f.get("members") or [] if m.get("living") and m.get("name")]
    names += [x["phrase"] for x in (_jl(root, "site/src/data/living.json").get("named") or []) if x.get("living") and x.get("phrase")]
    return sorted({n for n in names if len(n.split()) >= 2})


def load(root):
    people = _people(root)
    vocab, nametoks = place_vocabulary(people), _name_tokens(root)
    rows = []
    for r in _jl(root, "site/src/data/searched.json")["rows"]:
        v = VERDICT.get(r.get("outcome"))
        if v is None:
            continue
        tags = r.get("tags") or []
        tags = [str(t) for t in (tags if isinstance(tags, list) else re.findall(r"[\w'’\-]+", str(tags)))]
        for pl in place_tags(r.get("src"), vocab, nametoks):
            if _f(pl) not in {_f(x) for x in tags}:
                tags.append(pl)
        rows.append({"src": r.get("src") or "", "what": r.get("what") or "", "when": r.get("when") or "", "outcome": v,
                     "tags": tags, "url": r.get("url") or "", "waypoint": "", "key": r.get("key") or ""})
    fams = [{"slug": _fold(f["surname"]), "label": f["surname"]} for f in _jl(root, "site/src/data/families.json") if f.get("surname")]
    return {"rows": rows, "holdings": [], "people": people, "families": fams, "living_names": _living_names(root),
            "atlas_places": _jl(root, "data/tree-page/atlas-data.json")["places"], "place_map": _jl(root, "data/tree-page/place_map.json")}
