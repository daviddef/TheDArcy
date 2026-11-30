/* This archive's light markup: the kit's md()/mdp() PLUS markdown links.

   The kit's md() renders **bold**, *italic*, «quotes» and `code`, but not
   [text](/path) — only its mdNote() links, and that returns block HTML that
   cannot sit inside a <p>, a <td> or a <span>. So data written with links in
   it printed them as brackets on 19 pages (16 October 2026 audit), and two
   pages had each grown a private link() to cope. This is the one copy.

   Everything the kit escapes stays escaped; only the link markers become
   tags. Links inside a <code> span are left alone, because a code span that
   shows a link (`[text](/path)`) is demonstrating one. Hrefs: a site path
   (/x), a fragment (#x), https:// or, since 18 October 2026, rec:ID, a record
   of src/data/records.json (below). Site paths go through u() so the base
   is applied, and are NOT given a trailing slash here: /x#q1 and /file.json
   are not folders. */
import { md as kitMd, mdp as kitMdp, plain as kitPlain } from "@daviddef/archive-kit/lib/md.js";
import { index as recIndex, describe as recDescribe, esc as recEsc } from "@daviddef/archive-kit/lib/rec.js";
import { u } from "./url.js";
import records from "../data/records.json";

/* [the words](rec:ID) is the record link of the linking standard (L3) inside a data file's string: the same <a> the kit's Rec draws
   (class lk-rec, data-rec, data-cite), resolved against src/data/records.json by the kit's own describe(), so an id the table does
   not hold stops the build and a row flagged living or hold draws nothing. Only the words the author wrote are inside it. */
const LINK = /\[([^\]\n]+)\]\((\/[^)\s]*|#[^)\s]*|https:\/\/[^)\s]+|rec:[A-Za-z0-9_.\-]+)\)/g;

const recLink = (t, id) => {
  const d = recDescribe(recIndex(records), { id }, { root: u });
  if (d.state === "blocked") return "";
  return `<a class="lk-rec" href="${recEsc(d.href)}" data-rec="${recEsc(d.id)}" data-cite${d.kind ? ` data-kind="${recEsc(d.kind)}"` : ""}`
    + `${d.label ? ` title="${recEsc(d.label)}"` : ""}${d.external ? ' rel="noopener"' : ""}>${t}</a>`;
};

const linkify = (html) =>
  html
    .split(/(<code>[\s\S]*?<\/code>)/)
    .map((seg, i) =>
      i % 2
        ? seg
        : seg.replace(LINK, (_, t, h) =>
            h.startsWith("rec:")
              ? recLink(t, h.slice(4))
              : h.startsWith("https://")
                ? `<a href="${h}" rel="noopener">${t}</a>`
                : `<a href="${h.startsWith("#") ? h : u(h)}">${t}</a>`),
    )
    .join("");

export const md = (x) => linkify(kitMd(x));
export const mdp = (x) => linkify(kitMdp(x));
/* The kit's plain() strips only site-path links; a link to a fragment or to
   another site printed its brackets in a meta line. */
export const plain = (x) =>
  kitPlain(String(x ?? "").replace(/\[([^\]\n]{1,120})\]\((?:#|https?:\/\/|rec:)[^)\s]{0,200}\)/g, "$1"));

/* A search-log field as plain text (/searched/). The kit's plain() pairs ANY
   two runs of asterisks, so a wildcard in a query (`S*N*G*R`, D*ARCY, SAN*)
   took one side of a ** pair with it: the wildcard vanished and the other **
   was printed. The asterisks that are part of a query are held out while the
   markers are stripped: every one inside a code span, and, outside one, those
   in a word of capitals (so write a lower-case wildcard in backticks, and do
   not end an italic run on a word of capitals). The rows themselves are never
   edited: editing one changes its Atlas key. */
const HELD = "\u0001";
const hold = (s) => s.replaceAll("*", HELD);
const WILDCARD = /(?<![\p{L}\p{N}*])\p{Lu}+(?:\*(?!\*)\p{Lu}*)+/gu;

export const logText = (x) =>
  plain(
    String(x ?? "")
      .split(/(`[^`\n]+`)/)
      .map((seg, i) => (i % 2 ? hold(seg) : seg.replace(WILDCARD, hold)))
      .join(""),
  ).replaceAll(HELD, "*");
