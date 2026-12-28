/* A living person never shows on What's new: not in the people strip, the "found for" chips, a was/now chip or the feed (What's new v3, 28 December 2026).
 *
 *   node --import ./tools/jsonhooks.mjs tools/check_pulse_living.mjs [--dist site/dist]
 *
 * 1. THE FIXTURE (always). A made-up archive: two invented living people and one invented dead one, rows found for each, a correction whose chips name a
 *    living person and one that carries a year after the living line. buildPulse is given the guard THIS ARCHIVE builds from its people (lib/living-guard.js),
 *    and the people strip, the entries and the feed are read back: the living are in none of them, the dead is in all. A control run WITHOUT the guard shows
 *    the living, so the check can fail (a test that cannot fail proves nothing). No real person is named in this file.
 * 2. THE BUILT SITE (with --dist). The real living list (lib/people.js, the flag the person pages read) is read in memory and never printed; the built
 *    /whats-new/ page, every /whats-new-older/ file and /whats-new.atom must hold no link to a living person's page and none of their names (a name a
 *    dead person also carries is left out of the name test, since a dead namesake may stand there). Run it after `astro build`.
 */
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const SITE = join(ROOT, "site");
const KIT = join(SITE, "node_modules", "@daviddef", "archive-kit", "kit", "lib");
const { buildPulse } = await import(join(KIT, "pulse.js"));
const { feedEntries, atomFeed, peopleOf } = await import(join(KIT, "wn.js"));
const { livingGuardOf } = await import(join(SITE, "src", "lib", "living-guard.js"));

let bad = 0;
const ok = (c, msg) => { console.log(`  ${c ? "ok  " : "FAIL"}  ${msg}`); if (!c) bad++; };

/* ---- 1. the fixture: every name and slug below is invented */
const PEOPLE = [
  { slug: "zephyrine-quillfeather", name: "Zephyrine Quillfeather", living: true },
  { slug: "barnaby-wrenfold-living", name: "Barnaby Wrenfold", living: true },
  { slug: "obadiah-thistlewick-1801", name: "Obadiah Thistlewick", living: false },
];
const P = (p) => [`/people/${p.slug}/`, p.name];
const searched = [
  { when: "21 Dec 2026", outcome: "yield", src: "Fixture Register, Aldermere", what: "Baptisms 1801-1802 read", pages: "5-9", for: [P(PEOPLE[0]), P(PEOPLE[2])] },
  { when: "22 Dec 2026", outcome: "yield", src: "Fixture Register, Aldermere", what: "A marriage for the second invented person", pages: "11", for: [P(PEOPLE[1])] },
  { when: "23 Dec 2026", outcome: "yield", src: "Fixture Index", what: "Zephyrine Quillfeather appears in the index", pages: "2", for: [P(PEOPLE[0])] },
];
const corrections = [
  { when: "22 December 2026", what: "The tree gave a wrong year.", wasChip: "Barnaby Wrenfold, 1991", nowChip: "1992" },
  { when: "23 December 2026", what: "A year was off.", wasChip: "born 1958", nowChip: "born 1960" },
  { when: "24 December 2026", what: "A dead man's year.", wasChip: "Obadiah Thistlewick, 1801", nowChip: "1802", href: "/people/obadiah-thistlewick-1801/" },
];
const build = (extra) => buildPulse({ searched, corrections, worklist: [], counts: { people: 3, sources: 1 }, today: "2026-12-28", ...extra });
const living = livingGuardOf(PEOPLE, 2026);
ok(living.cutoffYear === 1946 && living.slugs.length === 2 && living.paths.length === 4 && !living.names.includes("Obadiah Thistlewick"), "the guard holds the 2 living (not the dead one) and the 1946 line");

const text = (pulse) => {
  const items = feedEntries(pulse, { guard: pulse.guard, at: (e) => "https://x.test/whats-new/#d" + e.iso });
  const strip = peopleOf(pulse.entries, pulse.guard);
  const atom = atomFeed(items, { site: "https://x.test/", title: "Fixture", self: "https://x.test/whats-new.atom", page: "https://x.test/whats-new/" });
  /* what the guard covers on the page: each row's "found for" people and a correction's was/now chips. A row's own sentence is the archive's log text and is
     not rewritten (the feed, which repeats it, is: see the third fixture row); the archive's living-person gates scan the built page for that. */
  const rows = JSON.stringify(pulse.entries.map((e) => [e.people && e.people.list, e.wasChip, e.nowChip]));
  return { strip: JSON.stringify(strip), atom, rows };
};
const leaks = (t, p) => [["strip", t.strip], ["atom", t.atom], ["rows", t.rows]].filter(([, s]) => s.includes(p.slug) || s.includes(p.name)).map(([k]) => k);
const g = text(build({ living }));
ok(!leaks(g, PEOPLE[0]).length && !leaks(g, PEOPLE[1]).length, "with the guard: neither living person is in the strip, a row's found-for people, a chip or the feed (a feed line that repeats a log sentence naming one is left out)");
ok(leaks(g, PEOPLE[2]).length > 0, "with the guard: the dead person still is (the guard drops the living, not everyone)");
ok(!/born 1958|born 1960|1991/.test(g.rows + g.atom), "with the guard: a was/now chip with a year on or after 1946 is dropped, and its partner with it");
ok(/1801/.test(g.rows) && /1802/.test(g.rows), "with the guard: a dead man's was/now chips (1801 / 1802) stay, both of them");
const c = text(build({}));
ok(leaks(c, PEOPLE[0]).length && leaks(c, PEOPLE[1]).length, "control, no guard: the living ARE shown (so this check can fail)");

/* ---- 2. the built site */
const i = process.argv.indexOf("--dist");
if (i > 0) {
  const dist = join(ROOT, process.argv[i + 1] || "site/dist");
  const P2 = await import(join(SITE, "src", "lib", "people.js"));
  const live = P2.people.filter((p) => p.living && p.slug);
  const deadNames = new Set(P2.people.filter((p) => !p.living).map((p) => String(p.name).toLowerCase()));
  const files = [["whats-new/index.html"], ["whats-new.atom"]];
  const older = join(dist, "whats-new-older");
  if (existsSync(older)) for (const f of readdirSync(older)) files.push(["whats-new-older/" + f]);
  const missing = files.filter(([f]) => !existsSync(join(dist, f)));
  ok(live.length > 0 && !missing.length, `built site: ${live.length} living people read from the archive's own data; ${files.length} What's new files to scan (${files.length - 2} older-day files)`);
  let nLink = 0, nName = 0;
  for (const [f] of files) {
    if (!existsSync(join(dist, f))) continue;
    const s = readFileSync(join(dist, f), "utf8"), low = s.toLowerCase();
    for (const p of live) {
      if (s.includes(`/people/${p.slug}/`) || s.includes(`/who/${p.slug}/`) || s.includes(`/people/${p.slug}"`)) nLink++;
      const nm = String(p.name).toLowerCase();
      if (nm.length >= 3 && !deadNames.has(nm) && low.includes(nm)) nName++;
    }
  }
  ok(nLink === 0, `built site: no link to a living person's page in /whats-new/, its older-day files or the feed (${nLink} found)`);
  ok(nName === 0, `built site: no living person's name in them (${nName} found; names a dead person also carries are not counted)`);
}
console.log(bad ? `\ncheck_pulse_living: ${bad} FAILED` : "\ncheck_pulse_living: ok");
process.exit(bad ? 1 : 0);
