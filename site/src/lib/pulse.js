/* What is new here, and the archive in numbers: the kit computes it at build time from this archive's own logs (kit/docs/whats-new.md).
   This file is the only D'Arcy-specific part: which data is which, and the counts no log holds.
   The search log's rows call their date `when` (already the kit's first choice) and their outcomes yield/null/empty/blocked, all words the kit knows.
   There is no corrections.json: the corrections list is OWN in src/lib/errors.js (what /corrections/ prints), each with a long-form `when` and `what`. */
import { buildPulse } from "@daviddef/archive-kit/lib/pulse.js";
import { loadReceipts } from "@daviddef/archive-kit/lib/receipts.js";
import searched from "../data/searched.json";
import worklist from "../data/worklist.json";
import sources from "../data/sources.json";
import { OWN } from "./errors.js";
import { nPeople, people } from "./people.js";
import { livingGuardOf } from "./living-guard.js";

export const pulse = buildPulse({
  searched, corrections: OWN, worklist,
  counts: { people: nPeople, sources: sources.recordSets.length },
  /* What's new v3: the people the archive withholds (the living flag the person pages read) never show in the people strip, the "found for" chips or the feed
     (tools/check_pulse_living.mjs proves it on a made-up fixture and on the built site). No snapshot rows: snapshots.json holds none (rows: []), so no row has a thumbnail. */
  living: livingGuardOf(people),
  /* the Record Atlas's receipts for this archive (id "darcy"): the state under each search row. null when the Atlas cannot be read: the build
     carries on and the row shows no Atlas line (kit/docs/whats-new-receipts.md). */
  receipts: await loadReceipts("darcy"),
});
