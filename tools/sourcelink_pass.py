#!/usr/bin/env python3
"""The source-linking pass of the build: the kit's sourcelink.py over the built HTML.

    python3 tools/sourcelink_pass.py            # the build in ARCHIVE_OUT (default site/dist)
    python3 tools/sourcelink_pass.py --check    # change nothing; say what it would link
    python3 tools/sourcelink_pass.py --report private-report.json   # page by page; do not commit it

30 November 2026. It runs straight after the autolink pass, so everything that reads the built HTML sees the links. It links the record
numbers, volumes, films and titles a page names, and only to an address this archive already holds: site/src/data/records.json, a public
identifier printed on the page, or site/src/data/source-links.json (the titles, and where each can be followed; an entry with an empty
url has no address held and is only reported). Each link says whether it opens the record, the register, a collection or a search page.
The rules are site/node_modules/@daviddef/archive-kit/kit/docs/source-links.md.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import outdir  # noqa: E402

KIT = os.path.join(ROOT, "site", "node_modules", "@daviddef", "archive-kit", "kit", "tools", "sourcelink.py")
RULES = os.path.join(ROOT, "site", "src", "data", "source-links.json")

for needed in (KIT, RULES):
    if not os.path.isfile(needed):
        sys.exit("sourcelink: %s is missing" % os.path.relpath(needed, ROOT))
sys.exit(subprocess.call([sys.executable, KIT, "--dist", outdir.out(), "--root", ROOT] + sys.argv[1:]))
