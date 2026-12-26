/* Where research has overturned the exported tree, the person page shows the
   archive's finding and prints the tree's version underneath — the same rule
   /direct-line follows. Correcting silently would hide the one thing this site
   exists to show, and leaving the tree's value alone would make a person page
   contradict the narrative page about the same person. */
export const CORRECTIONS = {
  "joseph-d-arcy": {
    died: ["7 February 1848", "the tree says 17 February 1848. The London Evening Standard of 11 February 1848 prints the death as \u00abOn the 7th inst.\u00bb, and the Gentleman's Magazine and the Morning Herald give the 7th as well. A notice of the 11th cannot report a death on the 17th. The Milford History society's page transcribes his memorial at All Saints, Milford, as «Died Feb 7th 1848 at Home Mead Lymington»", "/joseph-darcy"],
  },
  "george-abbas-kooli-d-arcy": {
    died: ["22 October 1885, in Devon", "the tree says Penzance. The GRO index of deaths, as this archive read it, puts the death in Devon, and Penzance is in Cornwall; the tree's own note, Wikipedia and the Milford history society say he died at Plymouth. The Dictionary of Falklands Biography says he retired to Penzance, which is where the tree's place most likely came from. The district and the street are not read from a record", "/abbas-kooli"],
  },
  "frank-hyde-d-arcy": {
    died: ["15 June 1868", "the tree says 15 May 1868. The calendar of wills and administrations for 1868 prints the death as \u00abdied 15 June 1868 at Bevere Firs\u00bb in the parish of Claines, Worcestershire, with probate granted on 24 July, and his son\u2019s baptism at Croydon Common on 26 November 1868 is entered as five months after the father died. The reading is from a 600-pixel page image", "/joseph-darcy"],
  },
  "margaret-maria-isabella-d-arcy": {
    died: ["1 February 1843", "the tree says only 1843. The death register of Ingouville, act 43, records her death that day at her own house in the rue de l'Hôpital, as the wife of John Maddack Jones", "/margaret-jones"],
    diedPlace: ["Ingouville, above Le Havre, France", "the tree says England. The same death act places it at her home at Ingouville", "/margaret-jones"],
  },
  "maj-john-maddock-jones": {
    born: ["about 1774 or 1779 \u2014 unresolved", "the tree says 28 July 1779. His French death act gives his age as 68 on 21 March 1843, which puts his birth about 1774, on the word of two declarants who were not relatives. Nothing read settles it", "/margaret-jones"],
    bornPlace: ["not known", "the tree says Washington, Maryland. His death act enters his birthplace as unknown, and nothing read shows that the Maryland birth, any more than the Indiana death, belongs to this man", "/margaret-jones"],
    died: ["21 March 1843", "the tree says 1828. He signed his will on 21 November 1829 (PROB 11/1991/312), and the death register of Ingouville, act 113, records his death on 21 March 1843 as the widower of Margaret D'Arcy", "/margaret-jones"],
    diedPlace: ["Ingouville, above Le Havre, France", "the tree says Rush, Indiana, United States", "/margaret-jones"],
  },
  "maj-john-maddock-jones-1779": {
    born: ["about 1774 or 1779 \u2014 unresolved", "the tree says 28 July 1779. His French death act gives his age as 68 on 21 March 1843, which puts his birth about 1774, on the word of two declarants who were not relatives. Nothing read settles it", "/margaret-jones"],
    bornPlace: ["not known", "the tree says Washington, Maryland. His death act enters his birthplace as unknown, and nothing read shows that the Maryland birth, any more than the Indiana death, belongs to this man", "/margaret-jones"],
    died: ["21 March 1843", "the tree says 1828. He signed his will on 21 November 1829 (PROB 11/1991/312), and the death register of Ingouville, act 113, records his death on 21 March 1843 as the widower of Margaret D'Arcy. The wife this entry gives him, Anna Maria D'Arcy, is dead in 1800 in the same tree, six years before the marriage", "/margaret-jones"],
    diedPlace: ["Ingouville, above Le Havre, France", "the tree says Rush, Indiana, United States", "/margaret-jones"],
  },
  "william-hartley-sneyd": {
    born: ["30 September 1837", "the tree says 1838. His Queensland death registration 1902/B/2776 records the date of birth outright, and this archive briefly published 1838 against it and was wrong", "/inquest-1902"],
    occupation: ["Fount-room Overseer, Queensland Government Printing Office — a contractor later", "the tree records no trade at all. The Blue Books have him in the Government Printing Office on £225, in the public service from 1 February 1862 and last listed in 1890", "/sergeant-sneyd"],
  },
  "vivian-ernest-william-sneyd": {
    born: ["about October 1890", "the tree says between 1890 and 1892. He gave his age as 25 years 2 months on 4 December 1915", "/great-war"],
    died: ["16 February 1920", "the tree says between 1919 and 1921. Queensland death registration 1920/B/31382", "/great-war"],
  },
  "james-buckley-falcon-atwell": {
    born: ["about 1834", "the tree says 1832. He was baptised as James Buckley Falconer Atwell at Kennington on 19 March 1834, to Joseph and Elizabeth; the census of 1841 gives him 7 and that of 1851 gives him 17, both in his parents\u2019 household, which agree with the baptism. Two later sources point earlier: his marriage licence of September 1859 gives his age as 27, and the death notice of December 1860 gives 27 as well, which would put his birth in 1832 or 1833. A baptism and two census ages against two stated ages: the first is the better evidence, and the year is printed as about 1834, the tree\u2019s 1832 being left as it stands below", "/families/atwell"],
    bornPlace: ["Lambeth, Surrey \u2014 baptised at Kennington", "the tree says Devonshire. The census of 1851 gives Lambeth, Surrey, and the baptism is at Kennington, in that parish; nothing read puts him in Devon until the death notice of 1860, which is dated Lympstone", "/families/atwell"],
  },
  "francis-murdoch-1824": {
    born: ["about 1834", "the tree says about 1824. Five census returns give his age: 16 in 1851, 27 in 1861, 47 in 1881, 57 in 1891 and 67 in 1901, which put his birth about 1834 or 1835, the Sorn he gave as his birthplace in every one that gives it. A man\u2019s age on a census can be a year or two out, not ten. Whether he was a son of Claud Murdoch, who married Janet Walker at Sorn on 16 December 1831, is not settled: a birth about 1834 would fall after that marriage, and the Sorn baptism has not been found", "/murdoch"],
  },
  "francis-claudius-frank-murdoch": {
    born: ["29 October 1891", "the tree says 29 October 1892. The Queensland birth index registers him as Francis Claudious Murdock, mother Katherine Jane Matson, father William Murdock, born 29 October 1891 (registration 1891/C/5677): the same day and month, a year earlier, and the same parents the tree gives him", "/searched"],
  },
  "vivian-claude-sneyd": {
    bornPlace: ["Windsor, Brisbane", "the tree says Rockhampton. His own Service and Casualty Form gives Windsor, Brisbane", "/great-war"],
  },
  "george-pitt-d-arcy-1783": {
    born: ["1780 or 1783 — unresolved", "the tree says 18 February 1783. The six colonial death notices of 1849 give his age as 69, which puts his birth about 1780; the notices printed in Britain (Spectator, Gentleman's Magazine, Annual Register, Albion) give 66, or «in his 67th year», which is 1783. The archive has no register for either and publishes the conflict rather than choosing", "/australia"],
    bornPlace: ["unknown — Portsmouth or the West Indies", "the tree offers both, joined by \u201cor\u201d, which is the tree admitting it does not know", "/australia"],
    burial: ["Parramatta, New South Wales — the exact ground is not established", "the tree says only \u201cAustralia\u201d", "/australia"],
  },
  "samuel-sneyd": {
    born: ["1781 \u2014 baptised at Madeley All Saints on 4 June", "the tree says 1769, which is his eldest brother's year. The Madeley register baptises a Samuel, son of William Sneyd, weaver, on 4 June 1781. His burial and the 1851 census put his birth nearer 1778 or 1779, about three years before the baptism, and ages in those records drift, so the baptism is taken as the better document", "/how-far-back"],
    died: ["buried 23 September 1855, aged 77", "the tree says 20 September 1856 at No 3 Well Street. The Hanley burial register (entry 2330) and the GRO death index both give 1855, and the 1851 census has him alive in his own shop four years before the tree's date", "/sneyds"],
  },
  "john-saniger": {
    died: ["buried 16 January 1825, aged 55", "the tree says he died on 10 March 1824, ten months before the Berkeley burial. The age at burial agrees with his baptism of 18 May 1769, so the person is right and the death date is not", "/sanigers"],
  },
  "samuel-charles-sneyd-1810": {
    born: ["13 March 1811 \u2014 baptised at Hanley St John on 28 April", "the tree says 15 March 1810, a day and a year out. The Hanley baptism names his parents as Samuel and Elizabeth of Hanley, the very parents the tree gives him, and the same register baptises his sister Mary in 1814, the sister the tree gives him too. This slug still carries the tree's 1810 because an address that has been published is never moved", "/sneyds"],
    occupation: ["Soldier of the 4th (King's Own); sergeant of the NSW Mounted Police; chief constable at Moreton Bay; Governor of Brisbane Gaol", "the tree records no trade at all for a man with four careers", "/sergeant-sneyd"],
  },
  "arthur-hartley-sneyd": {
    occupation: ["Typist", "the tree says Clerk. His own attestation paper of 16 September 1915 says typist", "/great-war"],
    burial: ["No known grave — commemorated at Villers-Bretonneux", "the tree says \u201cFrance\u201d. The Army Form B.2090A gives his burial place as \u201cNot yet to hand\u201d, and it never came to hand", "/finding-arthur"],
    diedPlace: ["\u201cIn the field, France\u201d — and a sergeant of the 10th Battalion reported Mouquet Farm", "the tree says Pozi\u00e8res. The army's own report of death says only \u201cin the field\u201d, and the only witness to a burial named Mouquet Farm on the 22nd, not Pozi\u00e8res on the 20th", "/finding-arthur"],
  },
  "james-wakefield": {
    born: ["1806 \u2014 baptised at Stroud on 6 April", "the tree says 1799 and cites nothing for it. Every record this archive holds on him points the other way: the baptism, aged 35 in the 1841 census, 45 in 1851 and 48 on the 1854 passenger register. A birth in 1799 would make him 42, 52 and 55", "/wakefields"],
    bornPlace: ["Stroud, Gloucestershire", "the tree says only \u201cGloucestershire, England\u201d. The 1851 census gives his birthplace as Stroud, and a baptism there on 6 April 1806 names a father Richard \u2014 the name his Queensland death registration gives for his father", "/wakefields"],
  },
  "elizabeth-margaret-oliver": {
    born: ["17 May 1782 \u2014 baptised at Oswestry on 19 May", "the tree says 7 May 1787. The baptism is in two independent transcriptions, a FindMyPast index of the register image and the printed St Asaph volume, both naming her father David Oliver, cooper, of Cross Street, and her mother Mary, and both under 1782. The tree\u2019s date is two digits from the register\u2019s, and a birth in 1787 would make her 6 at the birth of the first child it gives her", "/sneyds"],
  },
  "ralph-sneyd-1793": {
    parents: ["Walter Sneyd of Keele Hall and the Hon. Louisa Bagot — not Samuel Sneyd and Elizabeth Oliver", "the tree gives him Samuel Sneyd and Elizabeth Margaret Oliver and cites nothing for it; she was eleven in 1793. A printed history of Wolstanton (1908) says Ralph Sneyd of Keele Hall, born 6 October 1793, died unmarried in July 1870, was the son of Walter Sneyd of Keele Hall by the Hon. Louisa Bagot. The tree already holds that Ralph a second time, on those parents. The source is printed and secondary, not a baptism", "/how-far-back"],
  },
  "walter-sneyd-1809": {
    parents: ["a son of Walter Sneyd of Keele Hall — not of Samuel Sneyd and Elizabeth Oliver (an inference from the same printed page)", "the tree gives him Samuel Sneyd and Elizabeth Margaret Oliver, who married on 22 October 1809, the year he was born. The 1908 Wolstanton history says that Ralph Sneyd of Keele Hall, a son of Walter Sneyd of Keele Hall, was succeeded in 1870 by his brother the Rev. Walter Sneyd, and the tree’s own sources call this man the Rev. Walter Sneyd. A brother has the same father. The tree also holds a Walter Sneyd of Keele Hall with the same birth date and death year, on Walter Sneyd of Keele Hall", "/how-far-back"],
  },
  "constantine-d-arcy-1759": {
    died: ["after 1778", "the tree gives 1778 as the year of death. T.A., a correspondent, wrote on 30 November 2026 that they think the year comes from their own tree, which has «After 1778» because they had no date of death. It is a limit and not a date. The Chatham death and burial places beside it are the tree’s, and nothing read supports them", "/hornby"],
  },
  "martha-garden": {
    born: ["christened 15 May 1728 at South Leith", "the tree says about 1730. The index to the South Leith baptisms has Martha Gairden, daughter of William Gairden, on that day. That it is this Martha rests on the name, the father and the parish", "/jean-ward"],
    parents: ["William Gairden and Jean Ferrie", "the tree names the mother Jean Veitch. The index to Martha’s baptism names her Jean Ferrie, as do those to three more of William Gairden’s children at South Leith, 1730 to 1732, one of them spelt Ferry", "/jean-ward"],
  },
  "jean-veitch": {
    name: ["Jean Ferrie", "the tree calls her Jean Veitch. The South Leith baptisms of four children of William Gairden, 1728 to 1732, name the mother Jean Ferrie. This page keeps the address it was published at", "/jean-ward"],
  },
  "g-norman-d-arcy": {
    died: ["15 January 1876", "the tree says 1870, the year before the marriage it records for him and two years before a daughter\u2019s birth. The Queensland index registers the death of George Norman Joseph D'Arcy, son of Robert West D'Arcy and Annie Hewish Adams, on that day (1876/B/10332). The index was read, not the certificate", "/searched"],
  },
  "joseph-william-d-arcy": {
    born: ["5 January 1841", "the tree says 5 January 1840, the right day and month a year early. The Gentleman's Magazine of February 1841 prints among its births «Jan. 5. At Priestlands, near Lymington, the wife of Lieut.-Col. D\u2019Arcy, K.L.S. a son»; the 1841 census household at Priestlands, taken that June, lists a Joseph aged 0; and the GRO index of deaths has a Joseph William D\u2019Arcy aged 42 in the December quarter of 1883, which a January 1841 birth fits and a January 1840 birth does not. That it is this son rests on the day and month, the house and the name", "/joseph-darcy"],
  },
  "richard-wellesley-d-arcy": {
    died: ["13 May 1857, at St Helier, Jersey", "the tree says 1859. The Saint James\u2019s Chronicle of 23 May 1857 prints \u00abMay 13, at St. Helier\u2019s, Jersey, Richard, third son of the late Lieut. Col. D\u2019Arcy, Royal Artillery, and Lady Catherine, sister of the present Earl De La Warr, aged 33\u00bb, which fits the tree\u2019s birth of 23 January 1824. The Milford history society gives 1857 too. This archive held the notice on the Joseph D\u2019Arcy page and left the person page at the tree\u2019s year", "/joseph-darcy"],
  },
  "robert-d-arcy": {
    born: ["by 1758, and probably earlier", "the tree says 1751 in North Yorkshire. The 1751 is arithmetic from an age on a burial register, not a birth record, and nothing places him in Yorkshire", "/hornby"],
  },
};

/* A corrected birth or death year has to travel with the person wherever they
   are drawn. A pedigree card that still prints the tree's year, two clicks from
   the page that overturned it, is the archive contradicting itself. */
const yr = (v) => (String(v || "").match(/\d{4}/) || [""])[0];
export const isAfter = (v) => /^after\b/i.test(String(v || ""));

/* The chart must read THIS map and not the tree's raw year. On 16 October 2026
   /tree drew William Hartley Sneyd as 1838\u20131902 while his own page said
   1837\u20131902, because the kit's ahnen() builds a box from the tree row and
   knew nothing of what this file overturns. The comment above says what that
   is: the archive contradicting itself two clicks from the page that
   overturned it. ahnen() takes a reader per field, so the chart passes these. */
export const yearOf = (slug, field, fallback) => {
  const c = CORRECTIONS[slug] && CORRECTIONS[slug][field];
  if (c && isAfter(c[0])) return "";   // «after 1778» is a limit, not the year it happened: a chart draws no year
  return (c && yr(c[0])) || yr(fallback);
};

/* Where the archive knows the NAMES of a person's parents from a record but the
   family tree does not hold them, so there is no box to draw. The kit's wall
   text for such a person reads «No parents are recorded in this archive», which
   is false: they are recorded, as record lines, and a record line is not an
   edge. This says what is actually known and where the chart has to stop. */
export const NAMED_ABOVE = {
  "james-wakefield": {
    label: "Stroud 1806 \u00b7 parents named",
    note: "**Richard Wakefield** and **Elizabeth Webb** are named as **James Wakefield**\u2019s parents in a baptism at Stroud on 6 April 1806, from an index entry and not the register itself; his Queensland death registration 1857/B/135 independently names the father as Richard. They are held here as record lines only \u2014 the family tree has neither, so there is no box to draw. Nothing above them has been established: one Richard Wakefield turns up in the free Gloucestershire transcripts, baptised at Chedworth in 1770, and nothing connects him to this family but a name.",
  },
};

export function lifeOf(o) {
  const c = CORRECTIONS[o.slug];
  if (!c) return o.life || "";
  const [lb, ld] = String(o.life || "").split("\u2013");
  const b = yr(c.born ? c.born[0] : o.born) || yr(lb);
  const d = c.died && isAfter(c.died[0]) ? "aft. " + yr(c.died[0]) : yr(c.died ? c.died[0] : o.died) || yr(ld);
  if (!b && !d) return o.life || "";
  return `${b || "?"}\u2013${d || ""}`.replace(/\u2013$/, "");
}

/* Where two things the tree says about one person cannot both be true, and no record
   settles which is wrong, nothing above is changed: the person page prints the tree's
   facts as they stand and says so beneath them. */
export const CAUTIONS = {
  "charlotte-maria-d-arcy-1825": {
    head: "The birthplace may be wrong.",
    text: "The family tree gives Chatham, where she was christened on 31 March 1826, eleven months after the birth date on that entry, 29 April 1825. The Southern Reporter of 19 May 1825 prints a daughter born at Buttevant to \u00abthe Lady of Major D'Arcy, 39th Foot\u00bb. The notice does not name the child or give the day, so that she is this child is an inference. The birthplace is printed as the tree has it.",
    links: [["/george-pitt/#two-notices", "The notice"]],
  },
  "maria-or-mary-le-meassier": {
    head: "A notice of 1816 may record her death.",
    text: "The Hampshire Chronicle of 12 August 1816 prints the death \u00abat Duval, in France\u00bb of \u00abMrs. G. D'Arcy, wife of Major George D'Arcy, of the 39th regiment\u00bb. It gives no forename. This archive takes her to be very probably the Miss Ludlam married in 1805, whom the tree enters under this name; that is an inference. A 2020 biography says the name Le Mesurier came only from her son's death certificate and was her mother's family name; the tree's use of it for her is probably an error. The London Courier of 6 August 1816 prints the notice too.",
    links: [["/george-pitt/#two-notices", "The notice"]],
  },
  "marion-watt": {
    head: "The birth year and the marriage sit badly together.",
    text: "A birth in 1840 would make her thirteen or fourteen at the marriage of 6 May 1854. The year of birth is the family tree\u2019s alone, no baptism or census entry for her has been read, and it is the figure to doubt first. It is printed as the tree has it.",
    links: [["/murdoch", "The Murdochs"]],
  },
  "john-hyde-d-arcy": {
    head: "The place of death may be wrong.",
    text: "The family tree gives Lymington, with the year 1852 and no day. The GRO index of deaths, as read on FreeBMD on 11 December 2026, has one John Hyde Darcy (no apostrophe) in the June quarter of 1852, in the Southampton district, volume 2c, page 18, and no age shown; the Milford history society also says Southampton. That the entry is this man is an inference from the two given names, the surname and the year. No certificate has been read. It is printed as the tree has it.",
    links: [["/joseph-darcy", "The family"]],
  },
  "josephine-d-arcy": {
    head: "The place of death may be wrong.",
    text: "The family tree gives London, on 5 November 1903. The GRO index of deaths, as read on FreeBMD on 11 December 2026, has one Josephine Anderson in the December quarter of 1903 with an age of 70, in the South Stoneham district (volume 2c, page 26), and no other of that name and age. The district takes in Hound, the parish of Netley, where the Milford history society says she died on that day; she married a Lieutenant-Colonel Thomas Anderson in 1858. The tree has her born on 6 July 1834, which makes 69, so the age is a year out. No certificate has been read. It is an inference, and the page prints the tree\u2019s place.",
    links: [["/joseph-darcy", "The family"]],
  },
  "joseph-william-d-arcy": {
    head: "The place and the year of death may be wrong.",
    text: "The family tree gives Brentwood, in Middlesex, in 1882; Brentwood is in Essex. The GRO index of deaths, as read on FreeBMD on 11 December 2026, has one Joseph William D\u2019Arcy, aged 42, in the December quarter of 1883, in the Brentford district of Middlesex (volume 3a, page 44), and none of that name from 1880 to 1884 under D\u2019Arcy besides it. The tree\u2019s birth, 5 January 1840, would make him 43 that December; with the birth corrected to 5 January 1841 (a printed birth notice, above) the age fits. It is probably this man, and \u00abBrentwood\u00bb may be a slip for \u00abBrentford\u00bb; neither is shown. No certificate has been read. The page prints the tree\u2019s year and place.",
    links: [["/joseph-darcy", "The family"]],
  },
  "catherine-georgiana-west": {
    head: "The marriage was in October 1817, not November.",
    text: "The family tree gives November 1817 at Bath. The newspapers print the marriage from 20 October 1817: the Morning Post of that day, then the Oxford and Lancaster papers of 25 October and others to 31 October, naming Lieutenant-Colonel D\u2019Arcy of the Royal Artillery and Lady Catherine Georgiana West, daughter of the late and sister of the present Earl De La Warr, at the house of the Dowager Countess Delawarr at Bath. A marriage cannot follow its own notice, so October is the latest it can have been; the date above is the tree\u2019s and is left as it stands. Read from the search results\u2019 text on Findmypast, not from the page images.",
    links: [["/joseph-darcy", "The family"]],
  },
  "anna-maria-d-arcy-1792": {
    head: "The death and the marriage above cannot both be right.",
    text: "The family tree gives this Anna Maria a death in 1800 and a marriage to Maj. John Maddock Jones on 23 October 1806. The record this archive holds for that day names another bride: FreeREG\u2019s transcription of the Chatham St Mary entry has Jones marrying Margaret Maria Isabella D'Arcy, with Joseph D'Arcy as a witness, and a newspaper notice of November 1806 calls the bride Colonel D'Arcy's eldest daughter. Nothing read puts an Anna Maria in that marriage. The death in 1800 rests on the tree alone.",
    links: [["/margaret-jones", "The 1806 marriage, set out in full"]],
  },
};
