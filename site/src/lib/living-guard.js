/* WHO WHAT'S NEW MUST NOT SHOW (What's new v3, 28 December 2026): the people this archive withholds from a list of names.
   The kit's buildPulse({ living }) drops them from the people strip, the "found for" chips, the was/now chips and the feed.
   The source is the SAME flag the person pages read (lib/people.js `living`, set at the boundary by tools/build_site_data.py from the kit's one
   living rule), so this holds no list of people and no name: it is computed at build time from `people`. The line for a year on a chip is the kit's
   own cutoffYear() (this year minus 80: 1946 in 2026), the line the person pages use.
   A pure function of its input, so tools/check_pulse_living.mjs can run it over a made-up fixture. */
import { cutoffYear } from "@daviddef/archive-kit/lib/person.js";

export function livingGuardOf(people, todayYear = null) {
  const living = (people || []).filter((p) => p && p.living && p.slug);
  return {
    /* a person's page is /people/<slug>/, and the name index's /who/<slug>/ stands for the same person */
    paths: living.flatMap((p) => [`/people/${p.slug}/`, `/who/${p.slug}/`]),
    slugs: living.map((p) => p.slug),
    names: [...new Set(living.map((p) => p.name).filter(Boolean))],
    cutoffYear: cutoffYear(todayYear),
  };
}
