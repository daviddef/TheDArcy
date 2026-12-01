#!/usr/bin/env bash
# The whole pipeline, in the only order that works.
#
# Two passes are unavoidable: build_mentions.py and build_search.py both read
# the BUILT HTML, so the site has to exist before they can run, and their output
# has to exist before the final build can use it.
set -euo pipefail
cd "$(dirname "$0")"

# A build that is KILLED and a build that REFUSES look the same in a log, and
# they are not the same thing at all. Several archives share this machine and
# every one of them runs `astro build`; a stray `pkill -f "astro build"` or
# `pkill -f build.sh` — this session ran the second of those twice on
# 21 September 2026 — reaps every one of them. The SIGTERM lands inside a gate
# chain, so the run exits non-zero AFTER several checks have already printed
# `ok`, and the log reads like a clean run that failed on data at the end.
# The Lerena session lost three verify runs to it and spent two rounds hunting
# a fault in their own data.
#
# So say which it was, in the log, where the next reader will see it.
# To stop this archive's build without touching anybody else's, use
# scripts/stop-my-build.sh, which matches the absolute project path.
# The first version of this trap read $? in an EXIT handler, and that is only
# the exit status of the last CHILD. When the SCRIPT ITSELF is signalled — which
# is what `pkill -f build.sh` does, the pattern this session actually ran twice
# — $? is the status of whatever finished last, usually 0, so the trap said
# "every gate passed" over a build that had been killed mid-run. An instrument
# built to tell a killed build from a refusing one, answering a question nobody
# asked. Found by testing the fourth branch instead of the three that worked.
_signal=0
on_signal() { _signal=$1; exit $((128 + $1)); }
on_exit() {
  local code=$?
  if [ "$_signal" -ne 0 ]; then
    # The two kill paths get different sentences because they have different
    # remedies, which is the whole value of telling them apart.
    echo "EXIT=$((128 + _signal))  KILLED by signal $_signal, sent to THIS SCRIPT."
    echo "         Nothing is wrong with the data. Somebody reaped the script"
    echo "         itself, and a bare \`pkill -f build.sh\` or \`pkill -f astro\`"
    echo "         on this machine matches EVERY archive here, not one. Scope it"
    echo "         to a path — scripts/stop-my-build.sh does. Then re-run."
  elif [ "$code" -gt 128 ]; then
    echo "EXIT=$code  KILLED by signal $((code - 128)) in a step below — a build"
    echo "         process was reaped, not a gate refusing. Nothing is wrong with"
    echo "         the data. Re-run it."
  elif [ "$code" -ne 0 ]; then
    # NOT "a gate refused". That was this trap's second wording and it was a
    # confident label on something adjacent, which is the fault /method exists
    # to name. The tests above separate KILLED from NOT KILLED and nothing else:
    # a missing file, a step run from the wrong directory, a typo in a tool and
    # a gate saying no all land here. The Booyzen session had this trap mislabel
    # an exit 2 within an hour of adopting it, and said so.
    echo "EXIT=$code  NOT killed. A gate may have refused — or a tool may have"
    echo "         failed to run at all: a missing file, a wrong directory, a"
    echo "         typo. READ THE OUTPUT ABOVE before believing either."
  else
    echo "EXIT=0  every gate passed."
  fi
}
trap 'on_signal 15' TERM
trap 'on_signal 2'  INT
trap 'on_signal 1'  HUP
trap on_exit EXIT

echo "── data from the GEDCOM"
python3 tools/build_site_data.py
python3 tools/build_register.py          # also writes provenance.json
python3 tools/build_dossiers.py          # needs register.json
python3 tools/build_person_records.py     # needs register.json; the records build_dossiers drops
python3 tools/build_family_pages.py
python3 tools/build_dna.py
# The mini flags on the ribbon cards (the kit's ribbonflags.py on the story's and the family ribbons' cards, with this archive's
# two tables) -> site/src/data/ribbon-flags.json. `npm run check:ribbonflags-data` refuses a stale file.
python3 tools/build_ribbon_flags.py

echo "── first pass"
# `npm run build` ends with the name linking the browser used to do: tools/autolink_pass.py runs the kit's
# autolink.py over the built HTML right after astro build (so every gate after it reads the linked pages), and
# its ratchet gate (check:names, floor .linkfloor.json) runs last. build_mentions.py and build_search.py read
# the linked pages as if the links were not there (tools/autolink_strip.py), so nothing below depends on them.
# THE BRACKETS ARE LOAD-BEARING, and this is not a style choice. Under
# `set -e` a failing command inside an `&&` LIST DOES NOT ABORT THE SCRIPT:
#     cd site && sh -c "exit 143" && cd ..
#     echo "reached"          # this runs, in the wrong directory, and the
#                             # script exits 0
# A subshell propagates instead. The Booyzen session had the list form, had a
# build process reaped inside it, walked past the failure, and failed two steps
# later in python — so the trap faithfully named the wrong step, and a luckier
# run would have printed "build complete" over a build that never finished.
# VERIFIED HERE ON 21 SEPTEMBER by killing only the astro child of a live
# build: this script stopped at once, exited 143, and named the right branch.
# Checked, not assumed — the whole of today says the difference matters.
( cd site && npm run build --silent )

# IF THE FIRST PASS REFUSES WITH "searchindex ... point at pages that were not
# built", the build has not broken — it has lagged. site/public/searchindex.json
# is a committed artefact, validated during the FIRST pass and regenerated below
# during the second, so any change that REMOVES a page fails once before the
# index catches up. Folding ten duplicate atlas places on 21 September 2026 did
# exactly that. The recovery is to regenerate FROM THE DIST THIS FAILING RUN
# JUST BUILT, then run again:
#     python3 tools/build_search.py && ./build.sh
# ORDER MATTERS AND IT IS NOT OBVIOUS. Running build_search.py BEFORE the first
# build of a change does nothing — it reads dist/, which still holds the pages
# the change removes. The failing run is what produces the dist the regeneration
# needs. Learned the hard way twice on 21 September: pre-running it, then
# failing anyway, then running it again on the same command and passing.
echo "── indexes that read the built HTML"
python3 tools/build_mentions.py
python3 tools/audit.py
python3 tools/build_search.py

echo "── second pass"
# Brackets load-bearing — see the first pass. A list form walks past a
# reaped build and exits 0.
( cd site && npm run build --silent )

# A null must name the test that could have disproved it. /method has promised
# this for weeks and nothing enforced it, which is how 59 uncontrolled nulls
# accumulated. The 62 that predate the rule are grandfathered by name; this
# refuses the sixty-third. Control-tested by adding a bad row: exit 1.
echo "── control check"
python3 tools/check_controls.py

echo "── link check"
python3 tools/check_links.py

# The code, the data and every built page. Not a unit-test suite — there is no
# unit-test framework in this project and saying otherwise would be a claim this
# archive could not support. It compiles every tool, refuses a duplicate key in
# any data file (json.load keeps the last and drops the rest, which is how a map
# in the person page lost half of Hannah Saniger's links), and refuses a page
# showing a reader "undefined", "[object Object]" or literal **markdown** — the
# fault the shared kit records in three other archives in this estate, and which
# stood at 307 pairs across ten pages here until 20 September 2026.
echo "── self-test"
python3 tools/selftest.py

# Has the research reached the site? Three ways it does not: a data file no page
# imports, a signpost pointing at a page that is not built, and a signpost
# pointing at a page that says nothing about its subject. The third is a warning
# because prose may say a thing in its own words; the first two are failures.
# Run for the first time on 20 September 2026 it found no orphans and no broken
# signposts — and three rows pointing at a REDIRECT instead of the page, and a
# whole body of tax-record research (E 179, the hearth tax, the 1381 poll tax)
# whose signposts pointed at a page that never mentioned any of it.
# A refusal that nothing reads is a refusal the next session will overturn.
# namefold-deny.json sat as an ORPHAN until 21 September 2026 — two folds this
# archive had read and refused, with the reasons written out, and nothing on
# earth consulting them. This is the reader.
# The map's own claim about itself. A gazetteer that has not heard of a place
# answers with the smallest thing it did recognise and the confidence field
# records that the LOOKUP succeeded — so Berkeley spent weeks on the geocode
# for the word ENGLAND, with six people on it, stamped exact. atlas_pins.mark()
# re-stamps those `parent`; this refuses the build if one slips back.
# The living rule, as a value rather than as a filter copied into each page.
# On 22 September a page written in this repository rendered every member of
# families.json and published forty-four living people. It was not careless:
# the rule existed only as a line of presentation code, written out again in
# every page that needed it, and the new page inherited none of them. This
# refuses a page that goes back to deciding for itself.
echo "── living rule"
python3 tools/check_living_rule.py

echo "── atlas check"
python3 tools/check_atlas.py

echo "── namefold check"
python3 tools/check_namefold.py

echo "── published check"
python3 tools/check_published.py

# A reading this archive has WITHDRAWN, stated again as fact. The hazard is
# peculiar to an archive that publishes its own errors: the retracted wording is
# still in the building, on /corrections and in every dated log that recorded
# it, and gets copied into new prose by somebody who read it without the
# retraction around it. Quoted is not asserted — this archive's rule is that an
# error stays on the page where it was made, so a retired phrase inside
# guillemets is the rule working. Dated logs are exempt outright: they record
# what was believed on a day and must never be edited when the belief changes.
echo "── retired readings"
python3 tools/check_retired.py

# The five values in this archive that are a DECISION and not a measurement —
# the kit pin, the living-person policy, the six named on purpose, the two
# rejected grafts and their published counts, and the pages exempt from the
# retired-reading gate. Everything else in this output moves every run for
# good reasons, which is why a general delta report would be turned off within
# a week. These do not move unless somebody decides they should. Own error 48:
# the pin moved inside a commit about a chart and three builds printed it
# correctly while nobody read the line.
# No credential in a tracked file. This repository is public and a key that
# reaches it is published on the next push and cannot be unpublished.
echo "── secrets"
python3 tools/check_secrets.py

echo "── decisions"
python3 tools/check_decisions.py

# WHOSE READERS IS THIS ARCHIVE COUNTING? Reads the BUILT HTML, because the
# fault it exists for was invisible in the source and in four other fields of
# the same output: moving to a custom domain set base to "", five archives
# shared that key, and the layout picked the first of them — so this archive
# logged its pageviews to another family's GoatCounter for several hours on
# 12 October. Visits logged to somebody else's account cannot be got back.
echo "── counter"
python3 tools/check_counter.py

# DOES EVERY PAGE THAT PRINTS A PERSON'S YEARS PRINT THE YEARS THEIR PAGE PRINTS?
# Two OUTPUTS compared, because the fault lives between two readers of one fact:
# the person pages read lib/corrections.js and nothing forced anything else to.
# It started as one chart drawing a man born 1838 whose own page said 1837, and
# a look at the rest of the site found the same thing in six more places.
# NOT CALLED FROM HERE SINCE 1 DECEMBER 2026: it is `npm run check:years`, inside
# `npm run build` in site/package.json, so both passes above run it and so does
# the deploy workflow, which runs nothing in this file. If the FIRST pass refuses
# on a person page's «Everywhere ... appears» excerpt after a change of years,
# the committed mentions.json may be a pass behind: regenerate it from that build
# (python3 tools/build_mentions.py), then run this script again.
# See tools/check_years_agree.py.

# DO THE DECLARED DUPLICATES BEHAVE AS DECLARED, AND ONLY THOSE? A declaration is a claim
# nothing else verifies, so this reads it against the built site: each copy carries the
# notice and a canonical to its primary and is out of the sitemap and the search index,
# each primary is untouched and in both, and no other page names a foreign canonical.
# See tools/check_same_person.py and site/src/data/same-person.json.
echo "── sameperson"
python3 tools/check_same_person.py

# THE «ALSO DOCUMENTED IN» POINTER. The kit draws it for a confirmed pair and is silent
# for everything else, so a template that never hands over its props renders nothing and
# looks identical to a correct page with no pair. Only the built page can tell them apart.
# See tools/check_also_in.py.
echo "── alsoin"
python3 tools/check_also_in.py

# Reports, never gates. agree.py reads the archive against itself and prints
# every (person, event) pair carrying more than one year or more than one
# place. Most of what it prints is noise — repeated forenames, adjacent
# events, a birth and a late baptism — which is why it does not fail a build.
# It is here because the one real thing it found, a commission date printed
# two ways on six files, had sat unnoticed for weeks with nothing able to see
# it, and because the second thing it found was a place split three ways in
# the gazetteer. Read it; do not obey it.
# Reports, never gates. Prose written into a data file and rendered by no
# template is committed, deployed and invisible — which is how 46 errand
# stakes lines and Hannah's mother's death registration sat unpublished.
# Reports, never gates. check_cites.py tests the links OUT of this site — a
# dead citation looks exactly like a live one on the page. It reads a cache
# and takes a tenth of a second here; the network sweep is a separate,
# deliberate run (`--refresh --all`, about two minutes) and the report says
# how old its numbers are, loudly past sixty days.
#
# It was briefly wired in on 9 October and taken straight back out for being
# too slow: 581 URLs, one at a time, nothing printed until the last returned,
# a run abandoned at eight minutes. That was the smaller of its two faults.
# THE LARGER ONE WAS THAT ITS HEADLINE WOULD HAVE BEEN WRONG ABOUT THREE
# QUARTERS OF THIS ARCHIVE'S CITATIONS. It read status codes only, and
# myheritage.com — 428 of the 581, carried in from the GEDCOM rather than
# chosen here — answers a robot with 200 and an Incapsula block body. Every
# one would have been counted as resolving. A status code is not a page.
# Reports, never gates. check_cites.py asks whether a citation still resolves
# TODAY. snapshot.py asks the harder question: if it stops resolving tomorrow,
# can the reader still see what this archive saw? It reads a committed cache
# and takes no network here; `--check` and `--save` are deliberate runs.
#
# It counts only the citations THIS ARCHIVE CHOSE, and it counts an
# archive.org citation as already permanent, because it is — the first run
# asked the Wayback Machine to capture twelve archive.org URLs and got twelve
# 523s back, which is the Internet Archive declining to snapshot itself.
echo "── permanent copies of our sources (informational, cached)"
python3 tools/snapshot.py || true

echo "── outward citations (informational, cached)"
python3 tools/check_cites.py || true

echo "── unpublished prose (informational)"
python3 tools/check_unpublished.py || true

echo "── agreement report (informational)"
python3 tools/agree.py --min 2 || true
