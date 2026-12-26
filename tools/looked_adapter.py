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
"""
import io, json, os, re, sys, unicodedata

OUT = "site/src/data/looked.json"
INPUTS = ["site/src/data/searched.json", "site/src/data/ancestors.json", "site/src/data/relatives.json", "site/src/data/families.json",
          "data/tree-page/atlas-data.json", "data/tree-page/place_map.json"]
PLACE_ALIAS = {}
NOT_WANTED = ()

VERDICT = {"yield": "yield", "null": "nothing", "blocked": "blocked"}   # `empty` is deliberately absent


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
    rows = []
    for r in _jl(root, "site/src/data/searched.json")["rows"]:
        v = VERDICT.get(r.get("outcome"))
        if v is None:
            continue
        tags = r.get("tags") or []
        tags = [str(t) for t in (tags if isinstance(tags, list) else re.findall(r"[\w'’\-]+", str(tags)))]
        rows.append({"src": r.get("src") or "", "what": r.get("what") or "", "when": r.get("when") or "", "outcome": v,
                     "tags": tags, "url": r.get("url") or "", "waypoint": "", "key": r.get("key") or ""})
    fams = [{"slug": _fold(f["surname"]), "label": f["surname"]} for f in _jl(root, "site/src/data/families.json") if f.get("surname")]
    return {"rows": rows, "holdings": [], "people": _people(root), "families": fams, "living_names": _living_names(root),
            "atlas_places": _jl(root, "data/tree-page/atlas-data.json")["places"], "place_map": _jl(root, "data/tree-page/place_map.json")}
