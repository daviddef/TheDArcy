#!/usr/bin/env python3
"""The names of everybody the tree holds who is living or held out, written OUTSIDE the repository, for tools/looked_adapter.py to refuse a
register row whose text names one of them («Where we have looked», the Archive Kit's tools/build_looked.py).

    python3 tools/looked_living.py [--ged PATH]     write the file, print how many names
    python3 tools/looked_living.py --path           print where it is ($LOOKED_LIVING overrides it)

Why the TREE and not the published data: this archive names its living people (a name, a town and a country), but the tree holds hundreds more that it
publishes nowhere, and a register row can name any of them. Who is living is the kit's rule (tools/gedcom.py classify_living, held_out), applied to
every one of the tree's people, as tools/check_living.py does. A full name only (two words or more); a single word is never treated as a person.

The file is names only, never published, never committed, not an input the build hashes (CI has no tree). If the tree changes, run this again before
rebuilding site/src/data/looked.json. The GEDCOM is gitignored (sources/), so a build from a worktree names it with --ged."""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gedcom as g  # noqa: E402


def path():
    return os.environ.get("LOOKED_LIVING") or os.path.join(os.path.expanduser("~"), ".local", "state", "darcy-archive", "looked-living.json")


def names(ged):
    people, families = g.load(ged)
    living = g.classify_living(people, families)
    held = g.held_out(people, living=living)
    out = set()
    for pid, p in people.items():
        if not (living.get(pid) or pid in held):
            continue
        forms = [g.display(p), p.get("name") or "", ("%s %s" % (p.get("given") or "", p.get("surname") or "")).strip()]
        forms += [a if isinstance(a, str) else (a.get("name") or "") for a in (p.get("alt_names") or [])]
        for f in forms:
            f = re.sub(r"\s*\*+\s*", " ", re.sub(r"[/\"“”]", " ", f or "")).strip()
            f = re.sub(r"\s+", " ", f)
            if len(f.split()) >= 2:
                out.add(f)
    return sorted(out), sum(1 for v in living.values() if v), len(held)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ged", default=g.GED)
    ap.add_argument("--path", action="store_true")
    a = ap.parse_args()
    if a.path:
        print(path())
        return 0
    ns, nl, nh = names(a.ged)
    os.makedirs(os.path.dirname(path()), exist_ok=True)
    with open(path(), "w", encoding="utf-8") as fh:
        json.dump({"names": ns}, fh, ensure_ascii=False)
    print("looked_living: %d living and %d held out in the tree; %d name forms written to %s" % (nl, nh, len(ns), path()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
