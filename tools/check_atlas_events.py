#!/usr/bin/env python3
"""site/src/data/atlas-events.json holds, in full, every Record Atlas event the Roots & Routes slice says touches one of this archive's places
(the input of «What was happening around them» on a person's page).

    python3 tools/check_atlas_events.py              # offline (CI): every event id the slice names is in the file, complete
    (with a Record Atlas checkout at $RECORD_ATLAS or ~/Projects/Family Projects/Record Atlas it also runs the Kit's build_atlas_events.py --check)

Rebuild it with:  python3 site/node_modules/@daviddef/archive-kit/kit/tools/build_atlas_events.py --slice data/tree-page/atlas-data.json --out site/src/data/atlas-events.json
"""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLICE = os.path.join(ROOT, "data", "tree-page", "atlas-data.json")
OUT = os.path.join(ROOT, "site", "src", "data", "atlas-events.json")
TOOL = os.path.join(ROOT, "site", "node_modules", "@daviddef", "archive-kit", "kit", "tools", "build_atlas_events.py")
ATLAS = os.path.expanduser(os.environ.get("RECORD_ATLAS") or "~/Projects/Family Projects/Record Atlas")


def main():
    sl = json.load(open(SLICE, encoding="utf-8"))
    have = json.load(open(OUT, encoding="utf-8"))
    want = {i for p in sl["places"] for i in p.get("ev", [])}
    bad = [i for i in sorted(want) if i not in have or not all(k in have[i] for k in ("name", "type", "from", "to", "says"))]
    extra = sorted(set(have) - want)
    if bad or extra:
        print("check_atlas_events: FAIL. missing or incomplete: %s; not wanted by the slice: %s" % (bad or "none", extra or "none"))
        return 1
    print("check_atlas_events: ok, %d events, every one the slice names" % len(have))
    if os.path.exists(os.path.join(ATLAS, "data", "mass-death-events.json")):
        return subprocess.call([sys.executable, TOOL, "--check", "--slice", SLICE, "--out", OUT, "--atlas", ATLAS])
    return 0


if __name__ == "__main__":
    sys.exit(main())
