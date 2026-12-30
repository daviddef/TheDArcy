#!/usr/bin/env python3
"""Assemble the register: every named individual this archive has found, anywhere.

Two kinds of entry, and the distinction is the whole point:

  * "family tree"  — a person carried in the family's MyHeritage export. What the
                     family believes, not what a record proves. Treat as a claim
                     until the same person turns up on this page with a source.
  * everything else — a person this archive met in an actual record it read: a
                     civil registration, a parish register, a service dossier, a
                     coroner's file, a newspaper, a payroll.

Living people are excluded from the tree side entirely, exactly as everywhere
else in this build.

Writes site/src/data/register.json. Matches the shape of the Falco archive's
register so the two sites read the same way.
"""
import json, os, sys, re, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from gedcom import load, display, lifespan
import slugrule

OUT = os.path.join(ROOT, "site", "src", "data", "register.json")

# ── Entries from records this archive has actually read ──────────────────────
# name, what the source says, source label, link (or "" when there is none)
R = []

def rec(name, says, source, link="", page=None, sur=None, snap=None):
    """`page` (optional) is the narrative page on which this archive reads the name in running prose; the person's /who/ page
    links back to it. Rows made before 18 October 2026 have none."""
    row = {"name": name, "says": says, "source": source, "link": link, "kind": "record"}
    if page:
        row["page"] = page
    if sur:
        row["sur"] = sur          # only where the last word of the name is not the surname («Robert, 4th Earl of ... Darcy»)
    if snap:
        row["snap"] = snap        # one cropped line of a held image, shown on the person's /who/ page (30 December 2026, David's ruling for IR 27/223/3)
    R.append(row)

QBDM = "Queensland death index"
QBDM_L = "https://www.familyhistory.bdm.qld.gov.au/"

# --- Queensland civil registration, searched 9 September 2026 ----------------
for n, d, reg, mum, dad in [
    ("William Hartley Sneyd", "11/09/1902 · b. 30/09/1837", "1902/B/2776", "Catherine", "Samuel Sneyd"),
    ("Samuel Charles Sneyd", "04/07/1885", "1885/C/4045", "—", "Samuel Sneyd"),
    ("Miriam Wakefield", "12/08/1909", "1909/C/1054", "Hannah Saniger", "James Wakefield"),   # registered as MIRIAM SNEYD née WAKEFIELD; filed under the tree's name so it reaches her page
    ("Thomas George Sneyd", "18/10/1927", "1927/B/2729", "Miriam Wakefield", "William Hartley Sneyd"),
    ("Arthur William Hartley Sneyd", "27/05/1922", "1922/B/37152", "Miriam Wakefield", "William Hartley Sneyd"),
    ("Vivian Claude Sneyd", "10/02/1949", "1949/B/20695", "Martha Blum", "Arthur"),
    ("Vivian Ernest William Sneyd", "16/02/1920", "1920/B/31382", "Annie Spalding", "Thomas George Sneyd"),
    ("Kenneth Seigfred Sneyd", "04/02/1935", "1935/B/26753", "Martha Blum", "Arthur William Hartley"),
    ("Ernest Ephraim Sneyd", "20/10/1946", "1946/B/8931", "Miriam Wakefield", "William Hartley"),
    ("Martha Sneyd, née Blum", "19/12/1904", "1904/C/1454", "Mary Ann O'Brien", "John Blum"),
    ("Joseph Samuel Sneyd", "18/07/1905", "1905/B/5838", "Catherine Mulcahy", "Samuel Sneyd"),
    ("Gladys Beryl Sneyd", "13/12/1897", "1897/C/1623", "Annie Spalding", "Thomas George Sneyd"),
    ("Beryl Sneyd", "13/08/1905", "1905/C/3798", "Martha Blume", "Arthur Sneyd"),
    ("Samuel Hanley Stafford Sneyd", "31/07/1901", "1901/B/1543", "Catherine Mulchy", "Samuel Sneyd"),
    ("Arthur Sneyd", "16/09/1896", "1896/B/29077", "Mary Mulchay", "Samuel Sneyd"),
    ("Alice Catherine Irene Sneyd", "12/10/1914", "1914/B/20133", "Ellen Maria Corbett", "Joseph Samuel Sneyd"),
    ("Florence Elsie Sneyd, née Knight", "29/09/1996 · b. 01/07/1899", "1996/9852", "Henrietta Hickman", "Alger Lambert Knight"),
    ("Roy Sneyd", "07/09/1964", "1964/C/4344", "Jessie Steel", "Robert McDowall"),
]:
    rec(n, f"died {d} · parents: {mum} · {dad}", f"record · {QBDM} {reg}", QBDM_L)


# --- Queensland civil registration, the Wakefield family, 13 September 2026 --
# Five of Hannah's children died in Queensland and every one of their death
# registrations names their mother. Five clerks, five years, four spellings —
# which is what a real name looks like when it is written down by ear.
for n, says, reg in [
    ("Ephraim Wakefield", "died 26/05/1868 · mother: Anna Sanniger · father: James Wakefield", "1868/B/4544"),
    ("Aaron Wakefield", "died 21/09/1896 · mother: Hannah Sanegar · father: James Wakefield", "1896/C/3402"),
    ("Zillah Frederich, née Wakefield", "died 27/06/1900 · mother: Hannah Saniger · father: James Wakefield", "1900/C/3322"),
    ("Hiram Wakefield", "died 25/06/1905 · mother: Hannah Sanigar · father: James Wakefield", "1905/B/5782"),
    ("Jabez Wakefield", "died 08/02/1903 · mother: Hannah (no surname given) · father: James Wakefield", "1903/C/5058"),
    ("Hannah Wakefield", "died 04/07/1873 · father entered as “John Jenniger” — John Saniger, written by ear · mother not given", "1873/C/603"),
    ("James Wakefield", "died 08/07/1857 · father: Richard Wakefield — a generation the archive did not have", "1857/B/135"),
    ("Richard Wakefield", "named as the father of James Wakefield on his 1857 Queensland death registration — the only Gloucestershire candidate is a Richard baptised at Chedworth, 21 Dec 1770, and nothing but a name connects them", "1857/B/135"),
]:
    rec(n, says, f"record · {QBDM} {reg}", QBDM_L)

# --- Queensland civil registration, the whole Australian line, 13 Sep 2026 ---
# The two earlier sweeps went surname by surname, which finds a man and loses
# his wife: she is registered under the name she died with, not the one this
# archive files her under. So this pass searched by DEATH DATE ALONE — every
# Queensland death on the exact day, then matched on the parents' names — and
# it found twenty-six of twenty-six. Eighteen were new.
#
# Every row below was confirmed by its PARENT FIELDS agreeing with the tree,
# never by name and date alone. Read down the list and the couples chain into
# each other, which is the check: Ida Kathleen's parents are Jane Creech and
# Paul Atkinson, and Jane Creech and Paul Cole Atkinson are two rows of their own.
for n, d, reg, mum, dad in [
    ("Maria D'Arcy, née White", "04/09/1856", "1856/B/50", "Maria Gardener", "John Javis White"),
    ("Catherine Sneyd, née Mulcahy", "25/07/1858", "1858/B/253", "Ellen Regan", "Thomas Mulcahy"),
    ("Jane Atkinson, née Creech", "16/08/1885", "1885/B/18064", "—", "Samuel Creech"),
    ("Maria Atwell, née Rossiter", "24/03/1889", "1889/B/21863", "Maria Beecham", "James Rossiter"),
    ("George Lindesay D'Arcy", "13/07/1901", "1901/B/1510", "—", "George Pitt D'Arcy"),
    ("Paul Cole Atkinson", "14/05/1906", "1906/B/6762", "Ann Kent", "Richard Atkinson"),
    ("James Atwell", "16/07/1907", "1907/C/1215", "Maria Rossiter", "John Atwell"),
    ("Catherine Jane Murdoch, née Matson", "07/08/1914", "1914/B/19789", "Mary Abbot", "William Matson"),
    ("Eliza D'Arcy, née Keeling", "01/07/1918", "1918/B/27431", "—", "— Keeling"),
    ("William Murdoch", "22/04/1918", "1918/C/2318", "Marion Fleming Watt", "Francis Murdoch"),
    ("Mary Ann Blume, née O'Brien", "21/08/1927", "1927/B/2193", "Hannah Scanlan", "Timothy O'Brien"),
    ("George Pitt D'Arcy", "21/03/1931", "1931/B/13634", "Eliza Keeling", "George Lindesay D'Arcy"),
    ("Lindsay Atkinson D'Arcy", "10/11/1936", "1936/B/33575", "Ida Kathleen Atkinson", "George Pitt"),
    ("Ida Kathleen Darcy, née Atkinson", "13/01/1937", "1937/B/34178", "Jane Creech", "Paul Atkinson"),
    ("Sarah Atwell, née Wright", "12/05/1941", "1941/C/2242", "Agnes Scott", "John Wright"),
    ("William James Frazer Murdoch", "26/05/1946", "1946/B/6628", "Catherine Jane Matson", "William"),
    ("Ivy Miriam D'Arcy, née Sneyd", "11/06/1979", "1979/B/96370", "Martha Blum", "Arthur William Hartley Sneyd"),
    ("Barbara Murdoch, née Atwell", "17/10/1989 · b. 1898", "1989/58109", "Sarah Wright", "James Atwell"),
]:
    rec(n, f"died {d} · parents: {mum} · {dad}", f"record · {QBDM} {reg}", QBDM_L)

# The one search of the twenty-six that returned nothing, and why that is the
# find rather than the failure. This archive gives Carminantonio Falco's death
# as 27 April 1988. Queensland has no death of that name on that day — because
# he died on 27 April 1985, as both Nudgee Cemetery and his own registration
# say. The wrong year reached here the same way it reached the Falco archive:
# out of the shared family tree. See /searched.
rec("Carmine Antonio (Carminantonio) Falco",
    "died 27/04/1985, NOT 1988 as this archive had it · registration 1985/3063 · father: Raffaele Falco",
    f"record · {QBDM} 1985/3063", QBDM_L)

QMAR = "Queensland marriage index"
for n, says, reg in [
    ("Miriam Wakefield", "married William Hartley Sneyd · 15 November 1859 · Brisbane — she was nineteen", "1859/B/255"),
    ("William Hartley Sneyd", "married Miriam Wakefield · 15 November 1859 · Brisbane", "1859/B/255"),
    ("Hiram Wakefield", "married Margaret Birch · 29 March 1861 · Brisbane", "1861/B/129"),
    ("Aaron Wakefield", "married Elizabeth Ann Birch · 11 July 1861 · Brisbane — two brothers, two Birch sisters, four months apart", "1861/B/142"),
    ("Jabez Wakefield", "married Margaret Fraser · 22 April 1863 · Brisbane", "1863/B/539"),
    ("Zillah Wakefield", "married John Ludwig Frederick · 25 October 1871 · Brisbane", "1871/B/3366"),
]:
    rec(n, says, f"record · {QMAR} {reg}", QBDM_L)

# --- The Queensland marriage index, swept 17 December 2026 (a marriage is searched by one party, so every couple was looked up by the husband) ---
rec("Lindesay Atkinson D'Arcy", "married Ivy Miriam Sneyd · 18 March 1916",
    "record · Queensland marriage index 1916/C/297", QBDM_L)
rec("Ivy Miriam Sneyd", "married Lindesay Atkinson D'Arcy · 18 March 1916",
    "record · Queensland marriage index 1916/C/297", QBDM_L)
rec("William James Fraser \"Bill\" Murdoch", "married Barbara (nickname 'Goldie') Atwell · 11 April 1922",
    "record · Queensland marriage index 1922/C/1665", QBDM_L)
rec("Barbara (nickname 'Goldie') Atwell", "married William James Fraser Murdoch · 11 April 1922",
    "record · Queensland marriage index 1922/C/1665", QBDM_L)
rec("George Pitt D'Arcy", "married Ida Kathleen Atkinson · 10 October 1888",
    "record · Queensland marriage index 1888/B/12701", QBDM_L)
rec("Ida Kathleen Atkinson", "married George Pitt D'Arcy · 10 October 1888",
    "record · Queensland marriage index 1888/B/12701", QBDM_L)
rec("Arthur William Hartley Sneyd", "married Martha Blum · 20 January 1891",
    "record · Queensland marriage index 1891/C/1", QBDM_L)
rec("Martha Blum", "married Arthur William Hartley Sneyd · 20 January 1891",
    "record · Queensland marriage index 1891/C/1", QBDM_L)
rec("Hilda Georgina D'Arcy", "married Percy Norman Chambers · 20 February 1917",
    "record · Queensland marriage index 1917/B/19833", QBDM_L)
rec("John Blum", "married Mary Ann O'Brien · 8 June 1867",
    "record · Queensland marriage index 1867/C/457", QBDM_L)
rec("Mary Ann O'Brien", "married John Blum · 8 June 1867",
    "record · Queensland marriage index 1867/C/457", QBDM_L)
rec("Vivian Claude Sneyd", "married Florence Elsie Hickman Knight · 21 June 1924 · the tree has only the year",
    "record · Queensland marriage index 1924/B/34957", QBDM_L)
rec("Kenneth Seigfried Sneyd", "married Alys Maud Farrow · 7 May 1924",
    "record · Queensland marriage index 1924/C/1241", QBDM_L)
rec("Catherine Isabel Sneyd", "married Ebenezer Charles Chambers · 6 March 1889 · the index writes the bride «Catharine Isabel Sneyd»",
    "record · Queensland marriage index 1889/B/13064", QBDM_L)
rec("Joseph Samuel1 Sneyd", "married Ellen Marian Corbett · 6 April 1871",
    "record · Queensland marriage index 1871/B/3232", QBDM_L)
rec("Thomas George Sneyd", "married Annie Spaulding · 11 December 1884 · the index writes the bride «Annie Spalding»",
    "record · Queensland marriage index 1884/B/9345", QBDM_L)
rec("Louisa Miriam Sneyd", "married Daniel McNaught · 20 September 1887",
    "record · Queensland marriage index 1887/B/11740", QBDM_L)
rec("Ernest Ephraim Sneyd", "married Maude Equator Carter · 28 September 1894 · the index writes the bride «Maud Equator Carter»; the tree has 20 September 1894, eight days earlier",
    "record · Queensland marriage index 1894/C/1835", QBDM_L)
rec("Ernest Ephraim Sneyd", "married Mabel Catherine McCasskill · 1 July 1933 · the index writes the bride «Mabel Catherine McCaskill»",
    "record · Queensland marriage index 1933/B/15983", QBDM_L)
rec("Ada Zillah Sneyd", "married John Edwin Burnard · 9 November 1897",
    "record · Queensland marriage index 1897/B/18945", QBDM_L)
rec("William Charles Henry Corbett Sneyd", "married Matilda Carrie Weaber · 9 October 1899",
    "record · Queensland marriage index 1899/B/20317", QBDM_L)
rec("Jessie Camile Corbett Sneyd", "married Ernest William Drew · 16 November 1912 · the tree has only the year",
    "record · Queensland marriage index 1912/B/12490", QBDM_L)
rec("Samuel Charles Sneyd", "married Margaret Hyland · 24 November 1859",
    "record · Queensland marriage index 1859/B/244", QBDM_L)
rec("Ellen Mary Sneyd", "married Charles Augustus Davies · 5 July 1866",
    "record · Queensland marriage index 1866/B/1780", QBDM_L)
rec("Elizabeth Margaret Sneyd", "married James Alexander McIntyre · 9 October 1872",
    "record · Queensland marriage index 1872/C/151", QBDM_L)
rec("Arthur Oliver Sneyd", "married Annie Mary Chapman · 12 August 1882 · the tree has only the year",
    "record · Queensland marriage index 1882/B/7872", QBDM_L)
rec("Hugh Herbert Hanley Sneyd", "married Violet Annie Eales · 25 June 1898 · the index writes the groom «Herbert Hugh Hanley Sneyd»",
    "record · Queensland marriage index 1898/C/758", QBDM_L)
rec("Vera Evelyn Sneyd", "married Charles Richard Ballard · 24 February 1910",
    "record · Queensland marriage index 1910/B/8560", QBDM_L)
rec("John Nelson Sneyd", "married Pearley Raymond · 22 April 1933",
    "record · Queensland marriage index 1933/C/1417", QBDM_L)
rec("Robert Raymond Sneyd", "married Elsie Eileen Scott · 14 December 1935 · the tree has only the year",
    "record · Queensland marriage index 1935/C/4365", QBDM_L)
rec("Ada Isabell Corbett Sneyd", "married Robert Rouse Dyson · 25 February 1896",
    "record · Queensland marriage index 1896/B/17878", QBDM_L)
rec("Roy Sneyd", "married Alice Lucy Howard · 27 July 1926",
    "record · Queensland marriage index 1926/C/2407", QBDM_L)
rec("James Atwell", "married Sarah Wright · 23 July 1879",
    "record · Queensland marriage index 1879/C/320", QBDM_L)
rec("Sarah Wright", "married James Atwell · 23 July 1879",
    "record · Queensland marriage index 1879/C/320", QBDM_L)
rec("William Murdoch", "married Catherine Jane Matson · 26 December 1890",
    "record · Queensland marriage index 1890/C/1616", QBDM_L)
rec("Catherine Jane Matson", "married William Murdoch · 26 December 1890",
    "record · Queensland marriage index 1890/C/1616", QBDM_L)
rec("Jessie Atwell", "married Ernest Page · 21 April 1924 · the tree has only the year",
    "record · Queensland marriage index 1924/C/1738", QBDM_L)
rec("Sarah Atwell", "married Vincent Smith · 23 June 1919 · the tree has only the year",
    "record · Queensland marriage index 1919/B/23150", QBDM_L)
rec("George Atwell", "married Mabel Martha Dean · 3 June 1913",
    "record · Queensland marriage index 1913/C/4015", QBDM_L)
rec("Robert Leslie Atwell", "married Fanny May Patterson · 21 April 1930 · the index writes the bride «Fanny May Paterson»",
    "record · Queensland marriage index 1930/C/1232", QBDM_L)
rec("Lily Atwell", "married Gilbert Arthur Perrins · 19 May 1925 · the index writes the bride «Lilly Atwell»",
    "record · Queensland marriage index 1925/C/1882", QBDM_L)
rec("Emma Atwell", "married Hiram Philp · 21 November 1888",
    "record · Queensland marriage index 1888/C/683", QBDM_L)
rec("Beryl Alice Atwell", "married Bernard Kearney · 27 March 1937 · the tree has only the year",
    "record · Queensland marriage index 1937/C/2259", QBDM_L)
rec("Emma Martha Sneyd", "married Robert Bruce Brady · 14 November 1867",
    "record · Queensland marriage index 1867/B/2267", QBDM_L)
rec("William Joseph George Sneyd", "married Margaret Matilda Mayo · 29 October 1927",
    "record · Queensland marriage index 1927/B/2121", QBDM_L)
rec("Robert Mcdowell Sneyd", "married Jessie Brown Steele · 24 December 1894 · the tree has only the year",
    "record · Queensland marriage index 1894/C/1266", QBDM_L)
rec("Marion Janet Murdoch", "married Eric Monty Perina · 14 July 1938 · the index writes the groom «Montie Perina»",
    "record · Queensland marriage index 1938/C/3639", QBDM_L)
rec("Annie Kathleen Murdoch", "married George Henry Arthur Perina · 19 April 1924 · the tree has only the year",
    "record · Queensland marriage index 1924/C/1733", QBDM_L)
rec("Vivian Lindsay D'Arcy", "married Hazel Isobel Keir · 15 January 1944",
    "record · Queensland marriage index 1944/B/57942", QBDM_L)
rec("Henry Wallace Atkinson", "married Martha Jane Hipwood · 30 April 1891",
    "record · Queensland marriage index 1891/C/1672", QBDM_L)
rec("Kenneth Seigfried Sneyd", "married Ellen (Nell) Olive Blake · 15 September 1934",
    "record · Queensland marriage index 1934/C/3326", QBDM_L)
rec("Paul Cole Atkinson", "married Mary Ann Cochrane · 3 February 1886 · the index writes the bride «Mary Ann Craig» — the widow of Robert Jackson Craig, whom she married as Mary Ann Cochrane on 4 October 1865 (Queensland marriage index 1865/B/1448); the tree has her under the maiden name",
    "record · Queensland marriage index 1886/B/10331", QBDM_L)
rec("Paul Cole Atkinson", "married Eliza · 29 June 1898 · the index writes the bride «Eliza Hendren»; the tree gives her no surname",
    "record · Queensland marriage index 1898/B/19336", QBDM_L)
rec("Ida Joyce D'Arcy", "married Cecil George Edgar · 26 April 1930",
    "record · Queensland marriage index 1930/B/8454", QBDM_L)
rec("Edwin Francis D'Arcy", "married Elizabeth Mary Harries · 26 April 1894",
    "record · Queensland marriage index 1894/B/16778", QBDM_L)
rec("Charlotte Maria D'Arcy", "married Thomas Edward Jones · 14 January 1888",
    "record · Queensland marriage index 1888/B/12057", QBDM_L)
rec("John Blum", "married Margaret Jackson · 3 August 1895 · the index writes the bride «Maggie Jackson»",
    "record · Queensland marriage index 1895/C/1157", QBDM_L)
rec("George Lindsay D'Arcy", "married Eliza Keeling · 7 June 1863",
    "record · Queensland marriage index 1863/B/604", QBDM_L)
rec("Eliza Keeling", "married George Lindsay D'Arcy · 7 June 1863",
    "record · Queensland marriage index 1863/B/604", QBDM_L)

# --- Three men read from Trove on 17 December 2026, settled in the Queensland index ---
rec("Francis Edgar Eales", "birth · 10 May 1879 · MOTHER MARY ANN THOMPSON, FATHER GEORGE EALES · the day the Isis Recorder obituary gives; the family tree has 5 October 1879",
    "record · Queensland birth index 1879/C/4041", QBDM_L)
rec("Francis Edgar Eales", "death · 12 June 1943 · MOTHER MARY ANN THOMPSON, FATHER GEORGE · the day the obituary gives; the family tree has 6 December 1943",
    "record · Queensland death index 1943/C/2385", QBDM_L)
rec("Henry George Weaber", "birth · 12 February 1875 · MOTHER ANNIE RUTH RICHARDS, FATHER WILLIAM WEABER · the tree's day",
    "record · Queensland birth index 1875/C/1844", QBDM_L)
rec("Henry George Weaber", "death · 1 March 1934 (born 1875) · MOTHER ANNIE RUTH RICHARDS, FATHER WILLIAM WEABER · the family tree records no death for him; the probate notice of December 1934 is the Courier-Mail's",
    "record · Queensland death index 1934/B/23454", QBDM_L)
rec("Charles Joseph Rode", "birth · 31 May 1861 · MOTHER ELLEN TRUNDLE, FATHER JOHN JULIUS FRANZ RODE · the tree's day",
    "record · Queensland birth index 1861/B/600", QBDM_L)
rec("Charles Joseph Rode", "death · 6 April 1922 · MOTHER ELLEN TRUNDLE, FATHER JOHN JULIUS FRANZ RODE · the tree's day; he was alive for the 1916 Homann will suit",
    "record · Queensland death index 1922/B/36841", QBDM_L)

# --- FreeREG, Berkeley St Mary, Gloucestershire (transcript 1600–1677) -------
FR = "https://www.freereg.org.uk/"
for n, says in [
    ("William Sainger", "baptised 24 May 1655 · Berkeley St Mary · father Edward Sainger · abode Wanswell"),
    ("William Sainger", "baptised 25 Jun 1657 · Berkeley St Mary · father Edward Sainger · abode Berkeley"),
    ("William Sainger", "baptised Jan 1664/5 · Berkeley St Mary · father Edward Sainger · noted “Mr Edward”"),
    ("Edward Sainger", "of Wanswell · father of the William baptised 24 May 1655"),
    ("Edward Sainger", "married Hester T* · Berkeley St Mary · 21 Feb 1654/55"),
    ("Edward Sainger", "married Mary Smyth · Berkeley St Mary · 30 Jul 1655"),
    ("Mary Smyth", "married Edward Sainger · Berkeley St Mary · 30 Jul 1655"),
    ("Agnis Sainger", "married John Winstone · Berkeley St Mary · 15 Nov 1655"),
    ("John Winstone", "married Agnis Sainger · Berkeley St Mary · 15 Nov 1655"),
    ("Richard Sainger", "baptised 1 Jun 1656 · Berkeley St Mary; buried 6 Jun 1656"),
    ("Mary Sainger", "baptised 31 Aug 1656 · Berkeley St Mary"),
    ("Edward Sainger", "baptised 24 Jun 1657 · Berkeley St Mary"),
    ("Joseph Sainger", "baptised 2 Sep 1657 · Berkeley St Mary; buried 16 Oct 1670"),
    ("Samuell Sainger", "baptised 22 Jan 1659/60 · Berkeley St Mary"),
    ("Elizabeth Sainger", "baptised 8 Mar 1662/63 · Berkeley St Mary"),
    ("Ann Sainger", "baptised 17 Aug 1667 · Berkeley St Mary"),
    ("Esther Sainger", "baptised 5 Mar 1669/70 · Berkeley St Mary"),
    ("Joane Sainger", "baptised 26 May 1670 · Berkeley St Mary"),
    ("James Sainger", "baptised 19 Aug 1671 · Berkeley St Mary"),
    ("Morgan Sainger", "baptised 30 Mar 1672 · Berkeley St Mary; a Morgan buried 23 May 1655"),
    ("Mary Sainger", "buried 27 Nov 1653 · Berkeley St Mary"),
    ("John Sainger", "buried 31 Jul 1656 · Berkeley St Mary; another buried 30 Jan 1663/64"),
    ("Grace Sainger", "buried 13 Nov 1657 · Berkeley St Mary"),
    ("Elinor Sainger", "buried 26 Apr 1661 · Berkeley St Mary"),
    ("Avis Sainger", "buried 19 Aug 1665 · Berkeley St Mary"),
    ("Margarett Sainger", "buried 15 Feb 1665/66 · Berkeley St Mary"),
    ("Agnies Sainger", "buried 2_ May 1655 · Berkeley St Mary · entered “wife of” TYLER — NOT a Sainger wife"),
    ("Thomas Sinnegar", "baptised 17 Mar 1711/12 · Dursley St James"),
    ("William Sinnegar", "baptised 6 Nov 1743 · Dursley St James"),
    ("William Sanigaer", "baptised 27 Sep 1770 · Dursley St James"),
    ("John Sinneger", "baptised 24 Feb 1677/78 · Cam St George; another 14 Nov 1680"),
]:
    rec(n, says, "record · FreeREG, parish register transcript", FR)


# --- The 1841 census, St Paul, Bristol — the people in the house ------------
CEN = "record · 1841 census, HO107/374, ED 13 p.10, Drivers Fields, St Paul, Bristol"
CEN_L = "https://www.freecen.org.uk/"
for n, says in [
    ("Lyddya Sinegar", "aged 70 · “Independent” · born outside the county · living in the Wakefield household — one of the eleven spellings of Saniger, and the tree names Hannah's mother Lydia"),
    ("James Wakefield", "aged 35 · mason journeyman · born in Gloucestershire"),
    ("Hannah Wakefield", "aged 35 · born outside the county — which is why she cannot be found in the Gloucestershire registers"),
    ("Hiram Wakefield", "aged 4 · born in Gloucestershire"),
    ("Matilda Webb", "aged 2 · born in Gloucestershire · in the household, relationship not recorded — the 1841 census records none"),
    ("Aaron Wakefield", "aged 1 · born in Gloucestershire"),
    ("Miriam Wakefield", "aged 1 · born in Gloucestershire"),
]:
    rec(n, says, CEN, CEN_L)

rec("Miriam Wakefield", "birth registered June quarter 1840 · Bristol district · volume 11, page 183 — the only Miriam Wakefield registered in England between 1839 and 1843",
    "record · FreeBMD, GRO birth index", "https://www.freebmd.org.uk/")
rec("Joseph D'Arcy", "baptised Portsea St Mary, 19 March 1780 · father Robert · mother Jean",
    "record · FreeREG, Portsea St Mary parish register", FR)
rec("William Sneyd", "married Mary Blackbourne · Madeley All Saints, 27 March 1769, entry 68 · WEAVER · witnesses Robert Sneyd and John Kidd",
    "record · FreeREG, Madeley All Saints parish register", FR)
rec("Mary Blackbourne", "married William Sneyd, weaver · Madeley All Saints, 27 March 1769",
    "record · FreeREG, Madeley All Saints parish register", FR)
rec("Robert Sneyd", "witness to the marriage of William Sneyd and Mary Blackbourne, Madeley, 27 March 1769",
    "record · FreeREG, Madeley All Saints parish register", FR)
rec("Samuel Sneyd", "baptised Madeley All Saints, 4 June 1781 · father William Sneyd, weaver — the tree puts him in 1769, which is his eldest brother's year",
    "record · FreeREG, Madeley All Saints parish register", FR)
rec("William Sneyd", "weaver of Madeley · thirteen children baptised there 1769-1794, the 1779 entry naming the mother Mary",
    "record · FreeREG, Madeley All Saints parish register", FR)
rec("Samuel Charles Sneyd", "born 13 March 1811 · baptised Hanley St John the Evangelist 28 April 1811 · father Samuel · mother Elizabeth · abode Hanley — the tree says 15 March 1810",
    "record · FreeREG, Hanley St John the Evangelist, Bishop's Transcript", FR)
# The Statistical Registers of Queensland, 1860-67 (Internet Archive, full text), the civil-establishment lists
SR_L = "https://archive.org/details/1862-statistical-register-1862"
rec("Samuel Charles Sneyd", "Gaoler of Brisbane Gaol, appointed by the Sheriff, in the Queensland civil establishment list for 1862 and every year to 1867 (salary £270 in 1864) · and from November 1860 Superintendent of the Lunatic Asylum, Brisbane, without a salary · the lists give his entry to the public service as 1 May 1832, the year he came to New South Wales with the 4th (King's Own) — so he was still gaoler in 1867 · the same lists name Margaret Sneyd as Matron of the gaol, appointed 25 November 1859, the day after the marriage",
    "record \u00b7 Statistical Register of Queensland 1862 (and the volumes 1860-67)", SR_L)
rec("Mary Sneyd", "baptised Hanley 18 February 1814 · father Samuel, a SERVANT · mother Elizabeth — sister to Samuel Charles",
    "record · FreeREG, Hanley St John the Evangelist, Bishop's Transcript", FR)
rec("William Sneyd", "baptised Madeley All Saints, 12 September 1742 · father William Sneyd — and a William son of William buried there 29 September 1744",
    "record · FreeREG, Madeley All Saints parish register", FR)


# --- The General Hewitt, Brisbane, 16 December 1854 -------------------------
GH = "record · QSA S13086/ITM18474, passenger register, image DR38490"
GH_L = "https://www.archivessearch.qld.gov.au/api/download_file/DR38490"
for n, says in [
    ("James Wakefield", "aged 48 · MASON · county Gloucester · arrived Brisbane 16 Dec 1854 on the General Hewitt"),
    ("Hannah Wakefield", "aged 48 · county entered as a ditto under her husband's Gloucester — not a statement of her birthplace"),
    ("Jabez Wakefield", "aged 11 · aboard the General Hewitt"),
    ("Zillah Wakefield", "aged 8 · aboard the General Hewitt"),
    ("Ephraim Wakefield", "aged 5 · aboard the General Hewitt"),
    ("Hiram Wakefield", "aged 16 · PLUMBER · native place BRISTOL · entered among the single men"),
    ("Aaron Wakefield", "aged 14 · farm labourer · native place BRISTOL · entered among the single men"),
    ("Marion Wakefield", "aged 14 · DOMESTIC · native place BRISTOL · entered among the single women — this is Miriam"),
]:
    rec(n, says, GH, GH_L)


# --- Chatham St Mary the Virgin, Kent ---------------------------------------
CH = "record · FreeREG, Chatham St Mary the Virgin"
for n, says in [
    ("Robert D'Arcy", "buried Chatham St Mary the Virgin, 19 May 1827, entry 1571 · AGE 76 · abode Chatham — the register the tree's 1751 has always rested on"),
    ("Jean Ward", "buried as Jane D'Arcy, Chatham, 21 March 1823, entry 791 · AGE 66 · abode Chatham"),
    ("Constantine D'Arcy", "buried Chatham, 9 May 1805 · entered as Lt in the Royal Engineers"),
    ("Margarett Maria Isabella D'Arcy", "spinster · married John Maddock Jones Esq. of Penybryn, Ruabon, Denbighshire · Chatham, 23 October 1806, by licence · witness Joseph D'Arcy"),
    ("John Maddock Jones", "bachelor, Esq., of Penybryn in the parish of Ruabon, Denbighshire · married Margarett Maria Isabella D'Arcy at Chatham, 23 October 1806"),
    ("Richd Lovett", "second witness to the D'Arcy-Jones marriage, Chatham, 23 October 1806"),
    ("Frederick Robert D'Arcy", "baptised Chatham, 2 July 1811 · father George · mother MARY — the first wife"),
    ("Charlotte Maria D'Arcy", "christened “Charlotte” · born 29 April 1825 · baptised Chatham 31 March 1826 · father GEORGE PITT D'ARCY, Bt: Major 39th Foot · mother MARIA · eight days before the England sailed"),
    ("George Pitt D'Arcy", "named in the Chatham register 31 March 1826 as Bt: Major 39th Foot, of Chatham"),
]:
    rec(n, says, CH, FR)


# --- The London Gazette, and the Birch household ----------------------------
LG = "https://www.thegazette.co.uk/"
rec("Robert D'Arcy", "London Gazette, 19 July 1813, issue 16755 page 1431 — “Brevet Colonel Robert D'Arcy to be Colonel, vice Evelegh”, in an Office of Ordnance list of Royal Engineers promotions. Ten Gazette notices name him between 1793 and 1819.",
    "record · The London Gazette, issue 16755 p.1431", LG)
QMAR2 = "Queensland death index"
rec("Margaret Birch", "married Hiram Wakefield 29 March 1861 · her own death registration 1898/B/30356 names her parents as JOHN BIRCH and ANNIE REEVES",
    "record · Queensland death index 1898/B/30356", QBDM_L)
rec("John Birch", "named with Annie Reeves as the parents of Margaret Birch, who married Hiram Wakefield",
    "record · Queensland death index 1898/B/30356", QBDM_L)
rec("Annie Reeves", "named with John Birch as the parents of Margaret Birch, who married Hiram Wakefield",
    "record · Queensland death index 1898/B/30356", QBDM_L)
rec("Elizabeth Ann Birch", "married Aaron Wakefield 11 July 1861 — sister to Margaret, who married his brother Hiram four months earlier",
    "record · Queensland marriage index 1861/B/142", QBDM_L)


# --- The Berkeley estate deeds, and Saniger the place -----------------------
GA = "record · Gloucestershire Archives D2957/41 (catalogue description)"
GA_L = "https://discovery.nationalarchives.gov.uk/"
for n, says in [
    ("John Saniger", "of Berkeley, YEOMAN · release of 2 November 1601 with John Smithe of Panthurste — the earliest Saniger this archive has found"),
    ("Edward Saniger", "of SANIGER, Berkeley, CLOTHIER · mortgage with Richard Holliday of Berkeley, cooper, 9 August 1692"),
    ("Edward Saniger", "of Saniger, Berkeley, GENT · mortgage with Nicholas Morse of Wicks Elme, 13 December 1709; exchange with Isaac Smyth of Dursley, clothier, 13 November 1716"),
    ("Maurice Saniger", "and Jane his wife · a suit brought by John Hardinge, Easter term 1731"),
    ("William Cowley", "of SANIGER, BERKELEY · lease from Daniel Woodward of Bristol city, wine merchant, 28 February 1749"),
    ("Elizabeth Saniger", "widow, of Thornbury, Gloucestershire · will proved 24 December 1833, TNA PROB 11/1825/326"),
]:
    rec(n, says, GA, GA_L)

rec("Robert D'Arcy", "listed among the Second Lieutenants and Practitioner Engineers of the Corps of Engineers in the printed Army List of 1778",
    "record · A List of the Officers of the Army, 1778", "https://archive.org/details/alistofficersar00offigoog")
rec("Francis D'Arcy", "listed in a half-pay section of the same 1778 Army List — a different man from Robert, and the archive was right to separate them",
    "record · A List of the Officers of the Army, 1778", "https://archive.org/details/alistofficersar00offigoog")
rec("John Maddock Jones", "of Ruabon, Denbighshire · will proved 24 January 1844, TNA PROB 11/1991/312 · and “of Penybryn esq” in a Shropshire deed of 18 February 1829, SRO 2847/7/173",
    "record · TNA PROB 11/1991/312", "https://discovery.nationalarchives.gov.uk/")
rec("John Maddock Jones", "PROMOTED CAPTAIN, ROYAL DENBIGHSHIRE REGIMENT, 10 MARCH 1803 \u00b7 John Maddock Jones, Esq., commission signed by the Lord Lieutenant and announced in the London Gazette of 14 January 1804 (issue 15666, page 63) \u00b7 from the Findmypast index of army officer promotions, 1800 to 1815; the Gazette page itself was not opened; the regiment, the rank and the name are those of the Captain J. M. Jones of the Royal Denbigh Militia who married at Chatham in 1806, which is the only link made",
    "record \u00b7 London Gazette, 14 January 1804, issue 15666, p.63 (via the Findmypast index British Army Officer Promotions 1800-1815)", "https://www.thegazette.co.uk/London/issue/15666/page/63")
rec("John Maddock Jones", "BURIED AT LE HAVRE, 23 MARCH 1843 \u00b7 Esq., residence written Sanvic, in the consular and overseas register RG 33/57, page 4 \u00b7 two days after the death of 21 March 1843 that the French act enters at Ingouville; the index gives no age and no parents, and Sanvic is a different commune name from the Ingouville of that act, which it does not explain",
    "record \u00b7 TNA RG 33/57 p.4, British Armed Forces and Overseas Deaths and Burials (via the Findmypast index)", "https://discovery.nationalarchives.gov.uk/")
rec("John Maddock Jones", "THE INDEX TO DEATH DUTY REGISTERS, GRANT YEAR 1844 \u00b7 resident at \u2018House De Grace\u2019, France (as indexed, for Havre de Grace), court PCC and Country Courts, TNA IR 27/269 \u00b7 an index entry only: the register behind it would give the estate and the executors, and has not been seen",
    "record \u00b7 TNA IR 27/269, Index to Death Duty Registers 1796-1903 (via the Findmypast index)", "https://discovery.nationalarchives.gov.uk/")

FC = "record · 1851 census, HO107/1954, 7 Oxford Road, St Philip and Jacob Out, Bristol"
FC_L = "https://www.freecen.org.uk/"
for n, says in [
    ("Thomas Sinegar", "head, aged 42, LABOURER · BORN AT BERKLEY, GLOUCESTERSHIRE · of 7 Oxford Road, Bristol"),
    ("Martha Sinegar", "wife, aged 42, CORDWAINER · born at Berkley, Gloucestershire"),
    ("Samuel Saniger", "aged 50, SHOEMAKER, at Berkeley in 1841 — with his son Samuel, 15, a butcher"),
]:
    rec(n, says, FC, FC_L)


# --- Berkeley Castle Muniments, and Bigland's monuments ---------------------
BCM = "record · Berkeley Castle Muniments (catalogue description)"
BIG = "record · Bigland, Collections relative to the County of Gloucester, 1791"
BIG_L = "https://archive.org/details/bim_eighteenth-century_historical-monumental-a_bigland-ralph_1791_1"
for n, says in [
    ("Robert Gamel", "of Saniger · his daughter Juliana named in a Berkeley deed, late 13th century — the earliest inhabitant of the place this archive has found"),
    ("Geoffrey Nel", "of Saniger IN THE PARISH OF BERKELEY · deed of 1272–1307, which is what fixes Saniger as a place"),
    ("Martin Waleys", "of Saniger · deed with Nigel de Staniteford, before 1291"),
    ("Walter Hevyner", "of Saniger, and Maud his wife · deeds with William Doly, burgess of Berkeley, 1443"),
    ("Richard Webbe", "of Saniger, Margaret his wife · deed with John Doly, burgess of Berkeley, 1473"),
]:
    rec(n, says, BCM, GA_L)
for n, says in [
    ("Edward Saniger", "of Saniger, Gent. · his wife ESTHER died 13 June 1693 and his daughter Esther was buried 16 August 1692 — Berkeley monumental inscriptions"),
    ("Edward Saniger", "of Saniger, Gent. · buried 3 December 1739, AGED 48 · his relict SUSANNA died 14 May 1744 aged 58; his daughter JANE died 15 June 1750 aged 24"),
    ("Edward Saniger", "freeholder for the tithing of Hinton at the Berkeley election of 1776"),
    ("Esther Saniger", "wife of Edward Saniger of Saniger, Gent. · died 13 June 1693"),
    ("Susanna Saniger", "relict of Edward Saniger, Gent. · died 14 May 1744, aged 58"),
    ("Jane Saniger", "daughter of Edward Saniger of Saniger, Gent. · died 15 June 1750, aged 24"),
]:
    rec(n, says, BIG, BIG_L)


# --- The older name, the estate deeds, probate, and the Hanley census ------
TNA_L = "https://discovery.nationalarchives.gov.uk/"
SWAN = "record · Berkeley Castle Muniments / Birmingham MS 3549 (catalogue descriptions)"
for n, says in [
    ("Elias de Swonhongre", "of Swanhanger · grants a messuage to William Panyter for life, 11 April 1377 — the deed Berkeley catalogues under the man and Birmingham under the PLACE, which is what proves Swanhanger and Saniger are one word"),
    ("Thomas de Swonhungre", "of Swanhanger · granted the land of Hekeriche by Sir Thomas de Berkeley, 23 November 1299"),
    ("John de Swonhungre", "of Swanhanger · leased 48 acres 45 perches by Thomas lord of Berkeley, 1 September 1316"),
    ("William Swonhungre", "of Swanhanger · brother and heir of Thomas Swonhungre of Wanswell, 1356"),
    ("William Swannanger", "of Swannanger in Gloucestershire, ESQUIRE · bound with William Newport of Lichfield for £400 to a London goldsmith, 28 November 1385; the sheriff could not find him"),
]:
    rec(n, says, SWAN, TNA_L)

DEED = "record · Gloucestershire Archives D2957/41 (catalogue description)"
for n, says in [
    ("Edward Saniger", "of Saniger, Berkeley, CLOTHIER · lends £100 on mortgage to Richard Holliday of Berkeley, cooper, 9 August 1692"),
    ("Edward Saniger", "of Saniger, Berkeley, GENT. · lends £60 on mortgage to Nicholas Morse of Wicks Elme, 13 December 1709 — the same address, seventeen years, and a different rank"),
    ("Edward Saniger", "of Saniger, Berkeley, gent. · exchanges land in Oakhunger field with Isaac Smyth of DURSLEY, clothier, 13 November 1716"),
    ("Maurice Saniger", "and JANE his wife · a fine with John Hardinge over two messuages and land in Berkeley AND DURSLEY, Easter term 1731"),
]:
    rec(n, says, DEED, TNA_L)

PRO = "record · The National Archives, PROB 11 / Gloucester Diocesan Records (catalogue)"
rec("Elizabeth Saniger", "widow, of THORNBURY, Gloucestershire · will proved 24 December 1833 (PROB 11/1825/326)", PRO, TNA_L)
rec("Samuel Sanigear", "gentleman, of CHIPPING SODBURY, Gloucestershire · will proved 6 November 1832 (PROB 11/1808/232)", PRO, TNA_L)
rec("Christian Saniger", "plaintiff in a defamation suit against Mary Millard in the Gloucester consistory court, 1768 (GDR/B4/1/387)", PRO, TNA_L)

CEN61 = "record · 1861 census, Hanley, Staffordshire (FreeCEN)"
CEN61_L = "https://www.freecen.org.uk/"
rec("Elizabeth Margaret Oliver", "WIDOW, aged 82, born Shropshire · living at Well St, Hanley, in a grocer's shop with her son James on 7 April 1861 — the street and the trade the tree gives her husband, five years after he died there", CEN61, CEN61_L)

GAZ = "record · The London Gazette, issue 16755, 19 July 1813"
GAZ_L = "https://www.thegazette.co.uk/London/issue/16755/page/1431"
rec("Robert D'Arcy", "\u201cBrevet Colonel Robert D'Arcy to be Colonel, vice Evelegh\u201d \u00b7 Office of Ordnance, Corps of Royal Engineers, gazetted 19 July 1813", GAZ, GAZ_L)


# --- The Sneyd deaths at Hanley, and the Sanigers of Chew Magna ------------
HAN = "record · Hanley St John the Evangelist, burial register (FreeREG), entry 2330"
HAN_L = "https://www.freereg.org.uk/"
rec("Samuel Sneyd", "buried 23 September 1855, AGED 77, of 91 WELL ST., Hanley \u00b7 the tree said 20 September 1856 at No 3 Well St, and the year is wrong", HAN, HAN_L)

GRO = "record · General Register Office death index (FreeBMD)"
GRO_L = "https://www.freebmd.org.uk/"
rec("Samuel Sneyd", "death registered September quarter 1855, Stoke upon Trent, volume 6b page 75 \u00b7 the only Samuel Sneyd death registered in England and Wales between 1854 and 1858", GRO, GRO_L)
rec("Elizabeth Margaret Oliver", "death registered December quarter 1861, Stoke upon Trent, volume 6b page 66 \u00b7 the tree's 1 December 1861 confirmed, eight months after the census found her at Well Street", GRO, GRO_L)

CM = "record · 1851 census, St Philip and Jacob, Bristol \u2014 HO107/1954 f.562 p.30 sch.102"
CM_L = "https://www.freecen.org.uk/"
for n, says in [
    ("William Saniger", "head, aged 27, SMITH JOURNEYMAN, of Oxford Road \u00b7 born CHEW MAGNA, SOMERSET"),
    ("Caroline Saniger", "his wife, aged 28 \u00b7 born Fishponds, Gloucestershire"),
    ("Elizabeth Saniger", "his mother, WIDOW, aged 60 \u00b7 born CHEW MAGNA, SOMERSET \u2014 the first Saniger this archive has found with a birthplace outside Gloucestershire"),
]:
    rec(n, says, CM, CM_L)

COLL = "record · Collinson, History and Antiquities of the County of Somerset (1791), vol. II"
COLL_L = "https://archive.org/details/historyantiqutit02colluoft"
rec("Chew Magna", "\u201ca large and populous parish \u2026 six miles south-west from Bristol \u2026 one hundred and seventy houses, and eight hundred and thirty inhabitants\u201d \u00b7 and \u201cin former days \u2026 a LARGE CLOTHING TOWN\u201d", COLL, COLL_L)


C41 = "record \u00b7 1841 census, Chew Magna, Somerset \u2014 piece 938 book 6 folio 6 page 6"
rec("Elizabeth Saniger", "aged 45, born Somerset \u00b7 at BATTLES LANE, CHEW MAGNA in 1841, in the house of Thomas Veale, spade maker \u2014 ten years before she appears at Oxford Road, Bristol", C41, "https://www.freecen.org.uk/")


# --- FindMyPast: the 1851 census, and the marriage --------------------------
FMP51 = "record \u00b7 1851 census, Drivers Fields, St Paul, Bristol \u2014 HO107/1949 f.478 p.14 sch.66 (FindMyPast)"
FMP_L = "https://www.findmypast.com.au/"
rec("Hannah Saniger", "wife, aged 45 \u00b7 BORN AT BERKELEY, GLOUCESTERSHIRE \u2014 the census that finally states her birthplace instead of ticking a column", FMP51, FMP_L)
rec("James Wakefield", "head, aged 45, MASON \u00b7 born at STROUD, GLOUCESTERSHIRE", FMP51, FMP_L)
rec("Miriam Wakefield", "daughter, aged 10, SERVANT \u00b7 already in work three years before she sailed", FMP51, FMP_L)
for n, says in [
    ("Hiram Wakefield", "son, aged 13, errand boy"),
    ("Aaron Wakefield", "son, aged 10, errand boy"),
    ("Jabez Wakefield", "son, aged 8 \u00b7 a child this archive had never heard of"),
    ("Zillah Wakefield", "daughter, aged 5, scholar \u00b7 a child this archive had never heard of"),
]:
    rec(n, says, FMP51, FMP_L)

FMPM = "record \u00b7 England Marriages 1538-1973 (FindMyPast)"
rec("Hannah Saniger", "married JAMES WAKEFIELD at Bristol, 17 OCTOBER 1831 \u00b7 the first English record of the marriage, and the first of any kind in England to give her the surname Saniger", FMPM, FMP_L)

FMPB = "record \u00b7 England Births & Baptisms 1538-1975, Berkeley (FindMyPast)"
rec("Daniel Saniger", "baptised at Berkeley 21 November 1821 \u00b7 father EDWARD Saniger, mother KITURA \u2014 from the stretch of the Berkeley register FreeREG does not reach", FMPB, FMP_L)


# --- FindMyPast: Portsea, and Berkeley after 1677 --------------------------
HGS = "record \u00b7 Hampshire Marriages / Baptisms, Hampshire Genealogical Society (FindMyPast)"
FMP_L2 = "https://www.findmypast.com.au/"
rec("Robert D'Arcy", "married JEAN WARD at PORTSEA ST MARY, 21 JUNE 1779 \u00b7 the marriage this archive has carried on a family tree since it began, nine months before their son Joseph was christened in the same church", HGS, FMP_L2)
rec("Jean Ward", "married ROBERT D'ARCY at Portsea St Mary, 21 June 1779", HGS, FMP_L2)
rec("Joseph D'Arcy", "baptised Portsea St Mary 19 March 1780, SON \u00b7 father ROBERT, mother JEAN \u2014 the Hampshire Genealogical Society's transcription, independent of FreeREG's", HGS, FMP_L2)

BKY = "record \u00b7 Berkeley St Mary the Virgin, after 1677 (FindMyPast \u2014 England Births & Baptisms / Marriages; National Burial Index, Gloucestershire FHS)"
for n, says in [
    ("Thomas Saniger", "baptised at Berkeley 23 AUGUST 1744, father THOMAS Saniger \u00b7 the tree gives the same day"),
    ("Thomas Saniger", "married CATHERINE COTTON at Berkeley, 10 APRIL 1769 \u00b7 a name this archive never had, and the mother of John"),
    ("Catherine Cotton", "married Thomas Saniger at Berkeley, 10 April 1769"),
    ("John Saniger", "baptised at Berkeley 18 MAY 1769, father THO'S Saniger \u00b7 the tree gives his birth as 15 May 1769"),
    ("Thomas Saniger", "buried at Berkeley St Mary the Virgin, 24 JANUARY 1819, AGED 75"),
    ("John Saniger", "buried at Berkeley St Mary the Virgin, 16 JANUARY 1825, AGED 55 \u00b7 the tree says 10 March 1824, ten months early"),
    ("William Saniger", "baptised at Berkeley 6 SEPTEMBER 1801, father JOHN Saniger \u00b7 Hannah's brother"),
    ("John Saniger", "baptised at Berkeley 18 SEPTEMBER 1803, father JNO Saniger \u00b7 Hannah's brother"),
    ("Thomas Saniger", "baptised at Berkeley 3 JULY 1808, father JOHN Saniger \u00b7 Hannah's brother"),
]:
    rec(n, says, BKY, FMP_L2)


# --- FindMyPast: the Sneyds at Well Street, and Elizabeth Oliver -----------
S51 = "record \u00b7 1851 census, Well Street, Hanley \u2014 HO107/2004 f.138 p.13 sch.46 (FindMyPast)"
FMP_L3 = "https://www.findmypast.com.au/"
rec("Samuel Sneyd", "head, aged 72, GROCER, of WELL STREET, Hanley \u00b7 born MADELEY, STAFFORDSHIRE \u2014 alive in his own shop four years before he died", S51, FMP_L3)
rec("Elizabeth Margaret Oliver", "wife, aged 71 \u00b7 born OSWESTRY, SHROPSHIRE \u2014 which settles the unreadable \u201cStaly Cladwin\u201d of the 1861 census", S51, FMP_L3)
rec("James Sneyd", "son, aged 33, ENGRAVER \u00b7 born Hanley \u2014 Samuel Charles Sneyd's brother, who stayed and kept the shop", S51, FMP_L3)

OSW = "record \u00b7 Shropshire Baptisms, Oswestry St Oswald's \u2014 Shropshire Archives P214/A/2/1 p.18 (FindMyPast)"
rec("Elizabeth Margaret Oliver", "born 17 MAY 1782, baptised 19 May 1782 at Oswestry St Oswald's \u00b7 father DAVID OLIVER, mother MARY \u2014 the tree says 7 May 1787, two digits away", OSW, FMP_L3)
rec("David Oliver", "of Oswestry \u00b7 father of Elizabeth, baptised there 19 May 1782 \u2014 a generation this archive did not have", OSW, FMP_L3)


STR = "record \u00b7 England Births & Baptisms 1538-1975, Stroud (FindMyPast)"
FMP_L4 = "https://www.findmypast.com.au/"
MAR_ST = "record \u00b7 England Marriages 1538-1973, Stroud (FindMyPast; the index of FamilySearch)"
BUR_ST = "record \u00b7 England Deaths & Burials 1538-1991, Stroud (FindMyPast; the index of FamilySearch)"
rec("James Wakefield", "baptised at STROUD 6 APRIL 1806 \u00b7 father RICHARD WAKEFIELD, mother ELIZABETH WEBB \u2014 matching the birthplace the 1851 census gives him, and naming a generation this archive did not have", STR, FMP_L4)
rec("Richard Wakefield", "of Stroud \u00b7 father of James, baptised there 6 April 1806", STR, FMP_L4)
rec("Elizabeth Webb", "of Stroud \u00b7 mother of James Wakefield \u2014 and a Matilda WEBB, aged two, is living in James's house at Drivers Fields in 1841", STR, FMP_L4)
rec("Richard Wakefield", "HIS MARRIAGE TO ELIZABETH WEBB AT STROUD, 29 JULY 1794 \u00b7 the index of the Stroud register has Richard Wakefield, his father named James, and Elizabeth Webb, her father named Daniel Webb, married at Stroud on 29 July 1794, twelve years before the baptism of James Wakefield there with the same two names as his parents \u00b7 an index entry only, with no ages or trades; the Richard Wakefield baptised at Chedworth on 21 December 1770, whom this archive held as the one candidate, is the son of a John and a Sarah, so unless the index misreads the father he is not this man", MAR_ST, FMP_L4)
rec("Elizabeth Webb", "HER MARRIAGE TO RICHARD WAKEFIELD AT STROUD, 29 JULY 1794, AND A BAPTISM OF 1772 \u00b7 married as above, her father written Daniel Webb \u00b7 an Elizabeth Webb was baptised at Stroud on 20 September 1772, her father Daniel Webb and her mother Betty, the only baptism of that name at Stroud in the index list for 1764 to 1776 (eighteen results, read), which agrees with the father named in the marriage; the marriage entry states no age, so the match rests on the name of the father and the parish", STR, FMP_L4)
rec("Daniel Webb", "NAMED AS THE FATHER OF ELIZABETH WEBB \u00b7 in the index of her baptism at Stroud on 20 September 1772 (with a mother Betty) and in the index of her marriage there to Richard Wakefield on 29 July 1794; nothing else is known of him here", STR, FMP_L4)
rec("Betty Webb", "NAMED AS THE MOTHER OF ELIZABETH WEBB \u00b7 in the index of the baptism at Stroud on 20 September 1772, the mother written Betty, the father Daniel Webb; the name Betty is a form of Elizabeth, and nothing else is known of her here", STR, FMP_L4)
rec("Richard Wakefield", "EIGHT CHILDREN CHRISTENED AT STROUD, 1795 TO 1811 \u00b7 the index of the Stroud christenings has, to a Richard Wakefield (written Richd) and an Elizabeth (Elizth, Eliz, and Elizabeth Webb on the later three), William 19 July 1795, Anne 15 April 1797, Susanna 22 April 1798, Joseph 8 March 1801, Sarah 21 August 1803, James 6 April 1806, Daniel 25 December 1808 and Eliza 11 August 1811; the first five name the mother only as Elizabeth and join the later three by the father's name, the parish and the run of years, not by a maiden name \u00b7 index entries, the register images not opened", "record \u00b7 England, Births and Christenings 1538-1975, Stroud (FamilySearch index)", "https://www.familysearch.org/")
rec("William Wakefield", "christened at STROUD 19 JULY 1795 \u00b7 indexed Will, son of Richd Wakefield and Eliz, the eldest child in the Stroud list of Richard and Elizabeth; a brother of James; nothing further is known of him here, and a William Wakefield born at Stroud about 1798 in the 1851 census is not joined to him", "record \u00b7 England, Births and Christenings 1538-1975, Stroud (FamilySearch index)", "https://www.familysearch.org/")
rec("Anne Wakefield", "christened at STROUD 15 APRIL 1797, and died on 23 APRIL 1797 \u00b7 daughter of Richd Wakefield and Elizth; an infant who lived eight days, by the dates the index gives", "record \u00b7 England, Births and Christenings 1538-1975, Stroud (FamilySearch index)", "https://www.familysearch.org/")
rec("Susanna Wakefield", "christened at STROUD 22 APRIL 1798 \u00b7 daughter of Richd Wakefield and Elizth, a sister of James; a Susanna Wakefield born at Stroud about 1798 in the 1851 census is not joined to her", "record \u00b7 England, Births and Christenings 1538-1975, Stroud (FamilySearch index)", "https://www.familysearch.org/")
rec("Joseph Wakefield", "christened at STROUD 8 MARCH 1801 \u00b7 son of Richd Wakefield and Elizth, a brother of James; nothing further is known of him here", "record \u00b7 England, Births and Christenings 1538-1975, Stroud (FamilySearch index)", "https://www.familysearch.org/")
rec("Sarah Wakefield", "christened at STROUD 21 AUGUST 1803 \u00b7 daughter of Richd Wakefield and Elizth, a sister of James; nothing further is known of her here", "record \u00b7 England, Births and Christenings 1538-1975, Stroud (FamilySearch index)", "https://www.familysearch.org/")
rec("Daniel Wakefield", "baptised at STROUD 25 DECEMBER 1808 \u00b7 father RICHARD WAKEFIELD, mother ELIZABETH WEBB, the same parents as James Wakefield of 1806; a brother of James, not followed beyond the index entry", STR, FMP_L4)
rec("Richard Wakefield", "TWO STROUD ENTRIES OF 1831 AND 1832, NOT JOINED \u00b7 a Richard Wakefield buried at Stroud on 14 October 1831 (England Deaths & Burials index, no age given) and a Richard Wakefield of Stroud in the index to the death duty registers, grant year 1832 (TNA IR 27/223); either could be the father of James and the husband of Elizabeth Webb, and neither says so: no age, wife or son is named in either index entry", BUR_ST, FMP_L4)
SNAP_IR27_1832 = {
    "src": "/img/ir-27-223-3-richard-wakefield-1832.jpg", "w": 2310, "h": 84,
    "alt": "One line of a handwritten ledger. It reads: Wakefield, Richard; Ann Wakefield, Stroud, Glos; C Glos; a ditto mark; 631.",
    "cap": "The one line, cropped by this archive from the National Archives' free download of IR 27/223/3, image 22 (the Wai to Wak page of the 1832 index). Left to right: the testator, the executor and where she lived, the court (Gloucester Consistory), the register (a ditto mark for the 4 above) and the folio. The rest of the page is not shown; the folio is hand-written and may be misread.",
}
rec("Richard Wakefield", "THE 1832 DEATH DUTY INDEX, READ ON THE PAGE \u00b7 under Wakefield, Richard, the index names as executor ANN WAKEFIELD of Stroud, Glos', the court written C Glos' (the Consistory Court of Gloucester), register 4, folio 631 (the folio is read from a hand-written figure, and the line above reads 635, so one of the two may be misread) \u00b7 the Findmypast index of the same line prints the place as the residence of the testator; on the page it is the executor's \u00b7 the entry gives no age, trade, wife or son, and does not say which Richard Wakefield of Stroud this is; his burial there on 14 October 1831 fits it in time and place, no more", "record \u00b7 TNA IR 27/223/3, Index to Death Duty Registers, 1832 (digitised, free download)", "https://discovery.nationalarchives.gov.uk/details/r/C15637120", snap=SNAP_IR27_1832)
rec("Ann Wakefield", "NAMED AS EXECUTOR FOR RICHARD WAKEFIELD OF STROUD IN THE 1832 DEATH DUTY INDEX \u00b7 written Ann Wakefield, Stroud, Glos'; how she was related to him is not stated, and no Ann Wakefield is held here as his wife or daughter (the wife named at the marriage of 1794 is Elizabeth Webb, and the Anne of 1797 died at eight days old)", "record \u00b7 TNA IR 27/223/3, Index to Death Duty Registers, 1832 (digitised, free download)", "https://discovery.nationalarchives.gov.uk/details/r/C15637120")
rec("Jabez Wakefield", "birth registered at Bristol, 1843", "record \u00b7 England & Wales Births 1837-2006 (FindMyPast)", FMP_L4)


BRI = "record \u00b7 Gloucestershire Burials / England Births & Baptisms, Bristol (FindMyPast)"
FMP_L5 = "https://www.findmypast.com.au/"
rec("Ellen Wakefield", "baptised at Bristol 26 OCTOBER 1834 \u00b7 father JAMES WAKEFIELD, mother HANNAH \u2014 the first baptism of any of their children found", BRI, FMP_L5)
rec("Ellen Wakefield", "buried at BRISTOL, ST PAUL, PORTLAND SQUARE, 12 JULY 1840, AGED 5 \u00b7 Bristol Archives P/St P/R/3/3 \u2014 she did not stay behind in 1854; she died fourteen years before the ship", BRI, FMP_L5)


BNA = "record \u00b7 British Newspaper Archive, 17 notices, May\u2013June 1827 (FindMyPast)"
BNA_L = "https://www.findmypast.com.au/search-newspapers"
rec("Robert D'Arcy", "\u201cAt Chatham, on the 13th instant, Major-General D'Arcy, late of the Corps of Royal Engineers\u201d \u00b7 Morning Chronicle, 17 May 1827 \u2014 his death date from the contemporary press rather than from Connolly's book of 1898", BNA, BNA_L)
rec("Robert D'Arcy", "\u201cOn Saturday Major-General D'Arcy, whose death we announced last week, WAS INTERRED AT CHATHAM WITH MILITARY HONOURS\u201d \u00b7 Kent Herald, 24 May 1827 \u2014 the Saturday was 19 May, the date of entry 1571 in Chatham's burial register", BNA, BNA_L)
rec("Robert D'Arcy", "\u201cAt Chatham, AT AN ADVANCED AGE, Major General D'Arcy\u201d \u00b7 Kent Herald, 17 May 1827 \u2014 and not one of the seventeen notices gives his forename or names a single relative", BNA, BNA_L)


BKY2 = "record \u00b7 Berkeley St Mary the Virgin, England Births & Baptisms 1538-1975 (FindMyPast)"
FMP_L6 = "https://www.findmypast.com.au/"
rec("William Saniger", "baptised at Berkeley 12 OCTOBER 1679, father WILLIAM Saniger \u00b7 the family tree gives 12 October 1679 \u2014 the same day", BKY2, FMP_L6)
rec("Thomas Saniger", "baptised at Berkeley 12 DECEMBER 1711, father WILLIAM Saniger \u00b7 the tree gives his birth as 11 December 1711", BKY2, FMP_L6)

QLD2 = "record \u00b7 Queensland Marriages / Burials & Memorials (FindMyPast)"
rec("Jabez Wakefield", "married in Queensland 1863 and buried there 1903 \u00b7 born Bristol 1843, he sailed on the General Hewitt at eleven", QLD2, FMP_L6)
rec("Zillah Wakefield", "married in Queensland 1871 \u00b7 born Bristol 1845, she sailed on the General Hewitt at eight", QLD2, FMP_L6)


ARMY = "record · British Army Lists & Commission Registers 1661-1826 / Officer Promotions 1800-1815 (FindMyPast), citing the London Gazette"
FMP_L7 = "https://www.findmypast.com.au/"
for _says in [
    "17 JANUARY 1776 · PRACTITIONER ENGINEER AND SECOND LIEUTENANT, The Corps of Engineers — his first commission, and the earliest record of him in this archive. The seniority date is printed in the Army Lists of 1778 and 1781",
    "8 May 1802 · Captain promoted MAJOR IN THE ARMY, Royal Engineers · War Office 11 May 1802 · London Gazette 15478 p.468",
    "1 March 1805 · Brevet Major promoted LIEUTENANT-COLONEL, Corps of the Royal Engineers, vice Nepean · Ordnance Office 18 March 1805 · London Gazette 15789 p.351",
    "4 June 1813 · Lieutenant-Colonel promoted COLONEL IN THE ARMY BY BREVET by the Prince Regent · War Office 7 June 1813 · London Gazette 16737 p.1100",
]:
    rec("Robert D'Arcy", _says, ARMY, FMP_L7)
rec("Joseph D'Arcy", "ROYAL ARTILLERY · in the officers' list from 1795, the Army List of 1798, the commission registers of 1802, 1803 and 1826, and the Army Lists of 1840–1844 — commissioned at about fifteen and still listed at sixty-four", "record · British Army Royal Artillery Officers 1716-1899 and Army Lists (FindMyPast, index only)", FMP_L7)


SCO = "record · Scotland, Parish Births & Baptisms 1564-1929, South Leith (FindMyPast)"
FMP_L8 = "https://www.findmypast.com.au/"
rec("Jean Ward", "baptised at SOUTH LEITH, MIDLOTHIAN, 19 JULY 1754 · father JOSEPH WARD, mother MARTHA GARDEN — the parish this archive had repeatedly reported as untranscribed", SCO, FMP_L8)
rec("Joseph Ward", "of South Leith, Midlothian · father of Jean, baptised there 19 July 1754 — and the man her eldest son was named for", SCO, FMP_L8)
rec("Martha Garden", "of South Leith, Midlothian · mother of Jean Ward", SCO, FMP_L8)
rec("George Pitt D'Arcy", "39TH FOOT, Peninsular War officers' roll, 1808 · the same regiment he commanded a detachment of aboard the convict ship England in 1826", "record · Peninsular War, British Army Officers 1808-1814 (RUSI, via FindMyPast)", FMP_L8)


SCO2 = "record · Scotland, Parish Marriages & Banns 1561-1893, South Leith (FindMyPast)"
FMP_L9 = "https://www.findmypast.com.au/"
rec("Joseph Ward", "married MARTH[A] GAIRDEN at SOUTH LEITH, 27 OCTOBER 1747 · her father WILLIAM GAIRDEN — seven years before their daughter Jean was christened in the same parish", SCO2, FMP_L9)
rec("Martha Garden", "married Joseph Ward at South Leith, 27 October 1747 · entered as MARTH GAIRDEN, daughter of WILLIAM GAIRDEN", SCO2, FMP_L9)
rec("William Gairden", "of South Leith, Midlothian · named as Martha's father at her marriage in 1747 — the oldest Scot in this archive", SCO2, FMP_L9)

# --- Martha Gairden's mother, read in the FamilySearch index on 1 December 2026 -
SCB = "record · Scotland, Births and Baptisms, 1564-1950 (FamilySearch index)"
SCM = "record · Scotland, Marriages, 1561-1910 (FamilySearch index)"
FS = "https://www.familysearch.org/ark:/61903/1:1:"
rec("Martha Garden", "christened at SOUTH LEITH, 15 MAY 1728, as MARTHA GAIRDEN · parents WILLIAM GAIRDEN and JEAN FERRIE", SCB, FS + "FQM8-DLQ", "jean-ward")
rec("Jean Ferrie", "mother of MARTHA GAIRDEN, christened at South Leith, 15 May 1728 · the father William Gairden", SCB, FS + "FQM8-DLQ", "jean-ward")
rec("Jacobina Gairden", "christened at South Leith, 12 January 1730 · parents William Gairden and Jean Ferrie", SCB, FS + "FQMZ-168", "jean-ward")
rec("Jean Gairden", "christened at South Leith, 14 June 1731 · parents William Gairden and «Jean Ferry»", SCB, FS + "FQM8-8QH", "jean-ward")
rec("Isabella Gairden", "christened at South Leith, 28 November 1732 · parents William Gairden and Jean Ferrie", SCB, FS + "FQMZ-1FP", "jean-ward")
rec("Jean Ferrie", "married William Gairden at South Leith, 1727 · entered as «JEAN FERRIE OR WALKER»", SCM, FS + "XYS9-GP8", "jean-ward")
rec("William Gairden", "married «Jean Ferrie or Walker» at South Leith, 1727", SCM, FS + "XYS9-GP8", "jean-ward")
rec("Issobella Ferrie", "christened at Edinburgh, 19 July 1692 · parents DAVID FERRIE and AGNES VEITCH", SCB, FS + "XTPK-K6P", "jean-ward")
rec("David Ferrie", "named as father of Issobella, christened at Edinburgh, 19 July 1692", SCB, FS + "XTPK-K6P", "jean-ward")
rec("Agnes Veitch", "named as mother of Issobella Ferrie, christened at Edinburgh, 19 July 1692", SCB, FS + "XTPK-K6P", "jean-ward")


BRI2 = "record · England Births & Baptisms / Deaths & Burials 1538-1991, Bristol (FindMyPast)"
FMP_LA = "https://www.findmypast.com.au/"
rec("Eliza Wakefield", "baptised at Bristol 14 OCTOBER 1832 · father JAMES WAKEFIELD, mother HANNAH", BRI2, FMP_LA)
rec("Eliza Wakefield", "buried at Bristol 4 MAY 1834, AGED 19 MONTHS · the eldest of the three daughters this archive believed had been left behind in 1854", BRI2, FMP_LA)

SN71 = "record · 1871 and 1881 censuses, Well Street, Hanley — RG10/2857 f.37 p.10; RG11/2719 f.12 p.18 (FindMyPast)"
rec("James Sneyd", "of WELL STREET, Hanley · engraver at 53 in 1871 with his son James A, also an engraver; ENGRAVER (POTTER) at 63 in 1881 at No. 20, with his granddaughter Mary Elizabeth MULLOCK (Sneyd) · his father kept the grocer's shop in the same street in 1851", SN71, FMP_LA)


SIN = "record · 1841 census and Bristol parish registers, St Philip and Jacob (FindMyPast)"
FMP_LB = "https://www.findmypast.com.au/"
rec("Thomas Saniger", "THOMAS SINEGAR, 30, at Sion Road, Johns Place, St Philip & Jacob Without, 1841 · with Martha 31, James 11, LYDIA 9, Thomas 7, Martha 2 — HO107/378 bk5 f.40 p.26 sch.1633 · and in 1851, aged 42, a labourer at 7 Oxford Road BORN BERKLEY, GLOUCESTERSHIRE", SIN, FMP_LB)
rec("Lydia Sinegar", "baptised at Bristol, St Philip and Jacob, 28 JANUARY 1866 · father JAMES SINEGAR, mother Laura — Bristol Archives P/St P&J/R/2/24 · the third Lydia in three generations of this Bristol household", SIN, FMP_LB)
rec("Thomas Sinegar", "married JULIA MARSH at Bristol, St Matthias, 28 MAY 1871 · father THOMAS SINEGAR — Bristol Archives P/St.Mat/R/2/b", SIN, FMP_LB)


HB = "record · England Births & Baptisms 1538-1975, Berkeley — confirmed on FamilySearch and FindMyPast"
FMP_LC = "https://www.findmypast.com.au/"
rec("Hannah Saniger", "baptised HANNAH SANIGOR at BERKELEY, 18 AUGUST 1804 · father JNO SANIGOR — the baptism this archive twice declared missing, indexed under a spelling its own alias list did not carry", HB, FMP_LC)
rec("Ann Saniger", "baptised at Berkeley 1798, father John Saniger · Hannah's eldest sister", HB, FMP_LC)
rec("Martha Golding", "married THOMAS SANIGER at Bristol St James, 24 August 1828 · the mother of his eleven children, two of whom he named JOHN and one LYDIA and one HANNAH", "record · FamilySearch Family Tree (marriage unsourced there)", "https://www.familysearch.org/tree/person/details/KZ2H-JBP")
rec("Thomas Saniger", "died 1 OCTOBER 1881 at Waterloo Lane, Bristol, and was buried at Greenbank Cemetery, Eastville · baptised Berkeley 3 July 1808, son of John", "record · FamilySearch Family Tree", "https://www.familysearch.org/tree/person/details/KZ2H-JBP")


TSM = ("record · England Marriages 1538-1973 (FamilySearch index, free) — the same index is "
       "served by FindMyPast, which is one reading and not two")
rec("Thomas Saniger", "married MARTHA GOLDING at BRISTOL, 24 AUGUST 1828, indexed THOMAS SANIGRE, written SANIGAR in the register · Hannah's brother, baptised Berkeley 3 July 1808 son of John", TSM, "https://www.familysearch.org/")
rec("Martha Golding", "married Thomas Sanigar at Bristol, 24 August 1828, by banns · mother of his eleven children", TSM, "https://www.familysearch.org/")


SWJ = "record · Salisbury and Winchester Journal, 23 September 1805, p.3 (British Newspaper Archive)"
BNA2 = "https://www.findmypast.com.au/search-newspapers"
rec("George Pitt D'Arcy", "“Lately, Captain GEORGE D'ARCY, [of] the [—] foot, SON [of] LIEUT. COLONEL D'ARCY, [to] MISS LUDLAM, OF GUERNSEY” · the first record to make him anyone's son, and Robert D'Arcy had been gazetted Lieutenant-Colonel six months before", SWJ, BNA2)
rec("Mary Ludlam", "of GUERNSEY · married Captain George D'Arcy, announced September 1805 — the Chatham baptism of 1811 gives Frederick Robert's mother as MARY", SWJ, BNA2)

# --- Guernsey registers and conveyances, and the NSW Gazette index, read on FindMyPast, 22 December 2026 -------------------
_FMPT = "https://www.findmypast.com/transcript?id="
GPM = "record \u00b7 Bailiwick of Guernsey, Parish Marriages (FindMyPast; La Soci\u00e9t\u00e9 Guernesiaise transcript of the St Peter Port Town Church register, Priaulx Library)"
GPB = "record \u00b7 Bailiwick of Guernsey, Parish Baptisms (FindMyPast; La Soci\u00e9t\u00e9 Guernesiaise transcript of the St Peter Port Town Church register, Priaulx Library)"
GPU = "record \u00b7 Bailiwick of Guernsey, Parish Burials (FindMyPast; La Soci\u00e9t\u00e9 Guernesiaise transcript, Priaulx Library)"
GLR = "record \u00b7 Guernsey, Land Records, Conveyances 1800-1840 (Greffe, via FindMyPast; an index entry: buyer or seller and the other party)"
NSWGG = "record \u00b7 New South Wales Government Gazette Indexes 1832-1863 (Society of Australian Genealogists, via FindMyPast; an index entry, the notice itself not read)"
rec("George Pitt D'Arcy", "married MARY LUDLAM at St Peter Port Town Church, Guernsey, 7 August 1805 \u00b7 the register's transcript indexes the groom as \u00abGeorge D'Arcy.\u00bb, parish \u00abFoot\u00bb (a regiment, not a parish), and gives the bride's father as Peter \u2014 the wedding the Salisbury and Winchester Journal announced six weeks later", GPM, _FMPT + "PRS%2FGUERNSEY%2FPAR%2FFHS%2FMAR%2F027463%2F2")
rec("Mary Ludlam", "baptised 20 April 1785 at St Peter Port Town Church, born 14 April, daughter of Pierre Ludlam and Rachel le Mesurier (Marie in the register) \u00b7 married George D'Arcy there on 7 August 1805 \u00b7 her brothers and sister baptised at the same church: William Henry (born 21 October 1783), Marthe (born 26 September 1786) and Jean (born 19 September 1790, his father written Jean Pierre)", GPB, _FMPT + "PRS%2FGUERNSEY%2FPAR%2FFHS%2FBAP%2F060913")
rec("Pierre Ludlam", "of St Peter Port, Guernsey \u00b7 married Rachel le Mesurier at the Town Church on 25 September 1776 \u00b7 father of Mary (baptised 1785) \u00b7 a Peter Ludlam was buried there on 16 May 1807 and his will is indexed in the Guernsey wills of 27 June 1807", GPM, "https://www.findmypast.com/")
rec("Rachel le Mesurier", "married Pierre Ludlam at St Peter Port Town Church, Guernsey, 25 September 1776 \u00b7 mother of William Henry (1783), Marie (1785), Marthe (1786) and Jean (1790), baptised there", GPM, "https://www.findmypast.com/")
rec("George Pitt D'Arcy", "in the Guernsey conveyances as \u00abGeo Pitt Darcy\u00bb: bought from Thos H Le Messurier on 28 October 1815 and sold to Danl Moullin the same day; sold to Marthe Allez on 10 December 1815; bought from Jean Ludlam and from J T H Le Messurier on 11 September 1818 \u00b7 two of the sellers carry his wife's brother's name and her mother's family name, which is why the entries are taken to be the Major's", GLR, "https://www.findmypast.com/")
rec("George Pitt D'Arcy", "in the New South Wales Government Gazette index: land transactions on 24 March 1834 (Argyle County, two entries of that date) and 4 December 1835 (place indexed \u00abCottle Wolley\u00bb), and bankruptcy entries at Parramatta on 30 October 1847 and, as G P D'Arcy, on 10 February 1848 \u00b7 two years before his death there", NSWGG, "https://www.findmypast.com/")
rec("Frederick Robert D'Arcy", "in the New South Wales Government Gazette index (taken to be the Frederick Robert D'Arcy of the Chatham baptism of 1811, from the full name on the 1836 entry and the Hartley and Rylstone places that follow; the index gives a name, not a person): Sydney 17 September 1836; Sydney post office (GPO) 13 June 1838; Melbourne, land transactions, 29 January 1839; Pokataroo 5 January 1847; Wagga Wagga 19 July 1848; Hartley on seven entries between 1 January 1849 and 25 November 1851 (one indexed F B); BANKRUPTCY at Hartley 28 July 1852; Rylstone 9 August 1855; Sydney post office 1 December 1855 \u00b7 the index gives only the category and place of each entry (the first and most are filed under Job/Occupation); the notices were not read", NSWGG, "https://www.findmypast.com/")
QIW="record \u00b7 Queensland Intestacies & Wills index (Queensland Family History Society, via FindMyPast; an index entry, the file itself not read)"
rec("Frederick Robert D'Arcy", "in the Queensland Intestacies and Wills index, four insolvency entries, all as a surveyor: 4 October 1862 (Brisbane, page 561), 12 October 1867 (Brisbane, page 914), 26 October 1867 (indexed Frederick R., Brisbane, page 954) and 28 March 1868 (licensed surveyor, page 331) \u00b7 the index lists the insolvent, not the papers; with the New South Wales bankruptcy index entry at Hartley on 28 July 1852 it makes five insolvency entries in sixteen years; the files were not read", QIW, "https://www.findmypast.com/")
rec("Frank Hyde D'Arcy", "in the Index to Death Duty Registers, 1868 grant, of Claines, Worcestershire (Court of Probate; The National Archives IR 27/364), and in a death notice in the Home News for India, China and the Colonies of 26 June 1868, page 26: died 15 June 1868 at Worcester, the notice naming his father's surname D'Arcy \u00b7 the register is the Inland Revenue's index, read here only as an index entry; the register page was not seen", "record \u00b7 Index to Death Duty Registers 1796-1903 and British Newspaper Death & In Memoriam Notices (via FindMyPast; index and transcript entries, the pages not seen)", "https://www.findmypast.com/")
rec("Robert West D'Arcy", "THE INDIA OFFICE'S OWN TRANSCRIPT OF THE BOMBAY MARRIAGE, opened on FindMyPast: married at Bombay on 26 JANUARY 1846 (the Gentleman's Magazine index and three newspaper notices print the 20th) to Anne Hewish Adams, DAUGHTER OF EDWARD HEWISH ADAMS; the groom's father is named Joseph D'Arcy; parish register transcripts of the Presidency of Bombay, reference N/3/20, folio 65 \u00b7 two dates for one marriage: the transcript is the India Office's copy of the register, the others printed announcements, and no page was seen; the Society of Genealogists' index British In India repeats the marriage with the same names", "record \u00b7 British India Office Marriages (Presidency of Bombay parish register transcripts, N/3/20) and British In India (Society of Genealogists), via FindMyPast; index transcripts, the register page not seen", "https://www.findmypast.com/")
rec("Robert West D'Arcy", "THE MARRIAGE IN THE EXETER PRESS, and what it adds about the bride's family · \u00abJan. 20, at the Cathedral, Bombay, by the Ven. the Archdeacon, Robert West D'Arcy, Esq., Lieut. 1st Grenadiers, N.I., second son of Col. D'Arcy, K.L.S., to Anne Hewish, daughter of Edward H. Adams, Esq., Heavitree\u00bb \u00b7 the same notice in three Devon and Dorset papers in March 1846, which makes the bride's father of Heavitree, Exeter, and names the groom the SECOND SON of a colonel styled K.L.S. (Knight of the Lion and Sun), which fits his father Joseph, and George Abbas Kooli, baptised in 1818, as the elder \u00b7 the three notices all give the 20th", "record \u00b7 Exeter Flying Post 12 March 1846 p.2; Sherborne Mercury and Exeter and Plymouth Gazette 14 March 1846 (British Newspaper Archive, via FindMyPast; the OCR text)", "https://www.findmypast.com/search-newspapers")
rec("Robert West D'Arcy", "two birth notices · \u00abMay 27, at Dhoolia, Bombay, the lady of Robert West D'Arcy, Esq., 1st Regt. (Grenadiers) N.I., of a son\u00bb (Flindell's Western Luminary, 1 August 1848, p.3) and \u00abAt Homemead, Lymington, the wife of Lieutenant Robert West D'Arcy, H.E.I.C.S., of a daughter\u00bb (Globe, 1 January 1852, p.4; Cork Constitution, 3 January 1852, p.2) \u00b7 neither child is named; the son of 1848 is taken to be George Norman Joseph, who died aged 27 in 1876, but a notice of his death calls him the eldest and only SURVIVING son, so there were brothers", "record \u00b7 Flindell's Western Luminary, Globe and Cork Constitution (British Newspaper Archive, via FindMyPast; the OCR text)", "https://www.findmypast.com/search-newspapers")
rec("G Norman D'Arcy", "marriage · 9 November 1871, St George's, Campden Hill, London · \u00abD'ARCY\u2014FITZGERALD\u00bb · Norman D'Arcy of Homemead, Brisbane, Queensland, only son of the late Captain Robert West D'Arcy, 1st Grenadier Regiment H.E.I.C.S., to Deborah, youngest daughter of the late William [middle name garbled] Fitzgerald, Clerk of the Peace for a county the text does not carry · married by the Rev. W. J. Frampton \u00b7 the Morning Advertiser's machine text runs the officiant into the groom's name", "record \u00b7 Northern Whig 18 November 1871 p.8; Saunders's News-Letter 13 November 1871 p.3; Morning Advertiser 11 November 1871 p.8 (British Newspaper Archive, via FindMyPast; the OCR text)", "https://www.findmypast.com/search-newspapers")
rec("G Norman D'Arcy", "death · 15 January 1876 at Brisbane · \u00abGeorge Norman Joseph D'Arcy, of Homemead, Brisbane, eldest and only surviving son of the late Captain Robert West D'Arcy, 1st Bombay Grenadiers\u00bb \u00b7 one London notice adds \u00abof brain fever\u00bb and the Indian paper prints his age, 27 \u00b7 so his full name is George Norman Joseph, and 27 in January 1876 puts his birth in 1848 or the weeks before 15 January 1849, where the tree has 1849", "record \u00b7 London Evening Standard and The Hour 31 March 1876; Allen's Indian Mail 1 April 1876 p.19 (British Newspaper Archive, via FindMyPast; the OCR text)", "https://www.findmypast.com/search-newspapers")
rec("Elizabeth Eleanor D'Arcy", "marriage notice · \u00abRuck\u2014D'Arcy. Arthur Ashley Ruck, Lieut. (The King's) 8th Regt., son of Laurence Ruck, to Elizabeth Eleanor (Elly), daughter of the late Capt. Robert West D'Arcy, 1st Bombay (Grenadiers) N.I., Penzance, Aug. 23\u00bb \u00b7 printed on 31 August 1877, eight days after the wedding the tree dates 23 August 1877", "record \u00b7 Allen's Indian Mail 31 August 1877 p.18 (British Newspaper Archive, via FindMyPast; the OCR text)", "https://www.findmypast.com/search-newspapers")
rec("George Pitt D'Arcy", "DEATH NOTICES IN THE LONDON PRESS · \u00abJuly 22, at Parramatta, aged 66, Major George Pitt D'Arcy, formerly of the 39th Regiment of Foot\u00bb (St James's Chronicle, 11 December 1849, p.4); the Morning Post of the same day prints \u00abin his 67th year\u00bb, the Shipping and Mercantile Gazette of 10 December the same notice \u00b7 the Parramatta obituary in Trove says aged 69; 66 or 67 fits the 1783 baptism, 69 does not", "record \u00b7 St James's Chronicle and Morning Post 11 December 1849 p.4; Shipping and Mercantile Gazette 10 December 1849 p.4 (British Newspaper Archive, via FindMyPast; the OCR text)", "https://www.findmypast.com/search-newspapers")
rec("Samuel Charles Sneyd", "marriage index entry \u00b7 Samuel Sneyd and Catherine MULCAHY, Church of England, 1837, registration district DAPTO (Wollongong), volume reference V18371716 21 \u00b7 the tree has the marriage at Camden on 13 February 1837; the index names a district, not a church or a day, so the two are not yet reconciled and neither is struck out", "record \u00b7 New South Wales Marriages 1788-1945 (via FindMyPast; the index entry, not the register page)", "https://www.findmypast.com/")
rec("Samuel Charles Sneyd", "CHIEF CONSTABLE on 17 May 1850 \u00b7 listed in Queensland Early Pioneers as Samuel Sneyd, Chief Constable, British (Scottish/Irish) \u00b7 the entry's source is given as the Brisbane Circuit Court sittings 1850-1857 and the New South Wales Crown Lands records for the Darling Downs 1845-52 (Queensland State Library microfilm A75), so he is named in a court's own papers in his first year in the district", "record \u00b7 Queensland Early Pioneers (Queensland Family History Society, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Samuel Charles Sneyd", "A CANDIDATE, NOT COUNTED: a Samuel Sneyd, 11th Foot, aged 39, of the parish of Stoke, Staffordshire, admitted in 1850 to a pension payable in the colonies (admission book, 1848-1853) \u00b7 the age and the parish fit the 1811 Hanley baptism, and a pension payable in the colonies fits a man in New South Wales; the regiment does not fit the 80th Foot of his 1841 muster entry or the 4th of the Colonial Secretary's index, so it is one man with a regiment misread or two men, and the Royal Hospital's papers would say. The same index also holds a Samuel Sneyd of the 54th Foot on the Royal Hospital's payment returns for the Dublin second district, pension year 1850, returns of October 1850 and March and April 1853 (WO 22/169): a pensioner paid in Ireland, so not the man who was Chief Constable at Brisbane in 1850, and not counted", "record \u00b7 Royal Hospital Chelsea admission book WO 23/150 (via FindMyPast, British Army Service Records; an index entry, the page not seen)", "https://www.findmypast.com/")
rec("Samuel Charles Sneyd", "in the Queensland Wills Index, Southern district, will number 3720, Queensland State Archives SCT/P106, microfilm Z127 \u00b7 the index gives a name and no year, so it may be his (died 1885) or his grandson Samuel Charles Sneyd's (1863-1938), and it is not counted for either; the will itself was not read", "record \u00b7 Queensland Wills Index 1857-1940 (Queensland State Archives, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("George Abbas Kooli D'Arcy", "THE 1881 CENSUS AT PENZANCE, and the wife the archive had called unknown \u00b7 9 Albert Terrace: George D'Arcy, head, married, 62, RETIRED COLONEL, born London; CAROLINE N. D'Arcy, wife, 52, born London; Alice COULSON, ADOPTED DAUGHTER, 11, born STANLEY, South America (the Falklands); and one servant \u00b7 the census names the wife and not her maiden name; the adopted girl's birthplace is the Falklands' capital in the years he governed there, 1870-76; RG 11/2346, folio 49, page 48, schedule 469", "record \u00b7 1881 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("George Abbas Kooli D'Arcy", "HIS DEATH, IN THE SERVICE PAPER OF THE DAY \u00b7 died in October 1885 AT PLYMOUTH, on the way home to Penzance from Bath, where he had gone for the waters, after a lingering and painful illness (the day is lost in the machine text); styled the eldest son of Colonel D'Arcy of the Persian service, who was given a sword of honour by the Shah, and so first cousin of the Earl De La Warr and the Countess of Derby; staff service in India under Sir Bartle Frere and General Chamberlayne; the Tubabecolong fight of 1867 and the Colonists' sword; painted by Desanges and shown at the Crystal Palace in 1871; Governor of the Falklands until May 1876 \u00b7 the obituary calls his father an Engineer where this archive has the Artillery, and dates his Major's step to 1856 where the Gazette gives 1852, so it is taken for the place of death and the family, not for the service", "record \u00b7 Naval & Military Gazette and Weekly Chronicle of the United Service, 11 November 1885, p.22 (British Newspaper Archive, via FindMyPast; the OCR text)", "https://www.findmypast.com/search-newspapers")
rec("George Pitt D'Arcy", "THE 1820 MARRIAGE, WITH HIS WHOLE NAME, three weeks after the wedding \u00b7 \u00abnear Castlebar, by the Rev. John Ashe, Brevet-Major George Pitt D'Arcy of the 59th Regiment, son of General D'Arcy, of Chatham, to Maria, eldest daughter of John White of Wakefield-cottage, Esq. near Castlebar\u00bb \u00b7 the Dublin Journal of 17 November 1820 (page 3) is the earlier printing: the Military Register of 3 December prints him as Pitt D'Arcy, and both print the 59th where this archive has the 39th; the Journal's notice is the one that gives the Christian names in full", "record \u00b7 Dublin Journal, 17 November 1820, p.3 (British Newspaper Archive, via FindMyPast; the OCR text)", "https://www.findmypast.com/search-newspapers")
rec("Paul Cole Atkinson", "THE LIMERICK BAPTISM \u00b7 baptised 9 July 1832 at St Mary's, Limerick, father Richard, mother Anne (the register is transcribed with no surnames for the parents beyond Atkinson) \u00b7 it agrees with the tree's parents, Richard Atkinson and Ann Kent, and with his birth year; the transcript gives the baptism day, not the birth", "record \u00b7 Irish Parish Register Baptisms & Confirmations, Ffolliott Collection (via FindMyPast; a transcript of Limerick St Mary baptisms)", "https://www.findmypast.com/")
rec("Paul Cole Atkinson", "BOUGHT A TOWN LOT AT COOLANGATTA IN 1884 \u00b7 a two-rood town lot at Coolangatta, parish of Tallebudgera, county of Ward, Southern district, deed 56217, volume 511 page 96, in the Crown land sales register \u00b7 he is in the Queensland electoral rolls at Wickham (1875-78), Bulimba and Brisbane (1895-1903); the land index gives only the name and the lot, so it is taken to be him and is not proved", "record \u00b7 Queensland Land Records, Crown Land Sales in Queensland 1860-1911 (Gould Genealogy & History, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Paul Cole Atkinson", "A WILL INDEX ENTRY OF 14 OCTOBER 1893, in which his is NOT the principal name \u00b7 Brisbane, page 500 of the index \u00b7 the entry belongs to another person's will, so it says nothing of his own death in 1906; the will it names is not read", "record \u00b7 Queensland Intestacies & Wills index (Queensland Family History Society, via FindMyPast; an index entry, the file itself not read)", "https://www.findmypast.com/")
rec("Richard Atkinson", "THE BAPTISM, 6 JANUARY 1802, at St Munchin's, Limerick \u00b7 father Richard, mother Rose \u00b7 it agrees with the tree's parents (Richard Atkinson and Rose Cole) and with a birth in 1801; the transcript gives the baptism day, not the birth", "record \u00b7 Irish Parish Register Baptisms & Confirmations, Ffolliott Collection (via FindMyPast; a transcript of Limerick St Munchin baptisms)", "https://www.findmypast.com/")
rec("Richard Atkinson", "HIS MARRIAGE, 2 JANUARY 1826, at St Mary's (the Cathedral), Limerick, to Anne Kent \u00b7 two indexes carry it, the ffolliott transcript of the St Mary's register (groom Richard Atkinson, spouse Anne Kent) and the Ireland Marriages 1619-1898 index (marriage place Cathedral St Mary, Limerick); the day agrees with the tree, which had no record behind it", "record \u00b7 Irish Parish Register Marriages, Ffolliott Collection, and Ireland Marriages 1619-1898 (via FindMyPast; index entries, the register not seen)", "https://www.findmypast.com/")
rec("Ann Kent", "HER MARRIAGE, 2 JANUARY 1826, at St Mary's (the Cathedral), Limerick, to Richard Atkinson \u00b7 written Anne Kent in both indexes, the ffolliott transcript of the St Mary's register and the Ireland Marriages 1619-1898 index; the tree had the day with no record behind it", "record \u00b7 Irish Parish Register Marriages, Ffolliott Collection, and Ireland Marriages 1619-1898 (via FindMyPast; index entries, the register not seen)", "https://www.findmypast.com/")
rec("Richard Atkinson", "BURIED 24 JANUARY 1826 at St Munchin's, Limerick \u00b7 the transcript gives the name and the day and no age or parents, so it is taken to be him because the day is the tree's day of death, which this is probably the burial day of; it is not proved", "record \u00b7 Irish Parish Register Burials, Ffolliott Collection (via FindMyPast; a transcript of Limerick St Munchin burials)", "https://www.findmypast.com/")
rec("Rosanna Atkinson", "THE BAPTISM, 28 MAY 1827, at St Mary's, Limerick \u00b7 mother Anne \u00b7 the transcript gives the mother's first name and the baptism day, and agrees with the tree's parents (Richard Atkinson and Ann Kent, married the year before) and with a birth in 1827; a Methodist subscriber of the same name in Mountrath Street, Limerick, in 1844 is not counted", "record \u00b7 Irish Parish Register Baptisms & Confirmations, Ffolliott Collection (via FindMyPast; a transcript of Limerick St Mary baptisms)", "https://www.findmypast.com/")
rec("Richard Kent Atkinson", "HIS DEATH, 16 MAY 1888, AT LISBURN \u00b7 the civil index gives the death registered at Lisburn (Antrim and Down) in April-June 1888, aged 52, volume 1 page 544; the Downpatrick Recorder of 19 May 1888, page 2, prints the notice, naming Lisburn and Woodvale, Lancashire \u00b7 the age agrees with the tree's birth year, 1836; the tree had a year of death and no place", "record \u00b7 Irish Deaths 1864-1958 (FamilySearch index) and Irish Newspaper Death & In Memoriam Notices (both via FindMyPast; the notice text itself not read)", "https://www.findmypast.com/")
rec("Richard Kent Atkinson", "A MARRIAGE IN THE WEXFORD DISTRICT, JULY-SEPTEMBER 1886 \u00b7 volume 4 page 375 of the civil index, which names the bride only through its finder, as Helen Lavinia Warren \u00b7 the index does not state his age or parents, so it is taken to be him on the name and the 1888 death, and is not proved; the tree gives no marriage for him", "record \u00b7 Irish Marriages 1845-1958 (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("John Atwell", "THE 1851 CENSUS AT LONG ASHTON, THE HEAD, 35 \u00b7 EXCAVATOR (a railway navvy), born Somerset, married, with his wife Maria (27, born Long Ashton), their sons William (8, born West Leigh, Devon) and John (3, born Yeovil, Somerset) and four lodgers, all of them excavators, two of them with their wives \u00b7 HO 107/1946, folio 45 \u00b7 the census gives his age as 35 (about 1816); the 1824 the page prints is the family tree's, and the two are not reconciled here; the wife, the Long Ashton birthplace and the son born at Yeovil in 1848 settle the household", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("John Atwell", "THE 1851 CENSUS AT LONG ASHTON, THE SON JOHN, 3, born Yeovil, Somerset \u00b7 in his father John's household (an excavator, with four lodgers, all excavators, and two lodgers' wives under the same roof), with his mother Maria and his brother William, 8 \u00b7 HO 107/1946, folio 45", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Maria Rossiter", "THE 1851 CENSUS AT LONG ASHTON, as Maria ATWELL, 27, born Long Ashton, wife of John Atwell, an excavator, with sons William (8, born West Leigh, Devon) and John (3, born Yeovil) \u00b7 HO 107/1946, folio 45, Bedminster registration district \u00b7 it agrees with the tree's birth year and place and with the marriage of 1841", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Maria Rossiter", "SHE CAME TO QUEENSLAND IN 1874 \u00b7 the Queensland Register of Immigrants lists Maria Atwell, 48 (born about 1826), arriving 4 September 1874, the applicant or depositor named as William Atwell \u00b7 a William Atwell is the eldest son in the 1851 household, so the applicant may be her son, but the register does not say so; her age is two years off the page's 1824, which is the family tree's", "record \u00b7 Queensland Register of Immigrants 1864-1878 (Queensland State Archives, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("William Murdoch", "THE CIVIL BIRTH INDEX, 1856, ST QUIVOX AND NEWTON \u00b7 father Francis Murdoch, mother Marion, her maiden name Watt, born at St Quivox and Newton, Ayrshire \u00b7 it settles the parents the tree gives and the birth place the page prints; two other William Murdoch births in Ayrshire in 1856 (to a William and Euphemia Gray at Dundonald, and to a John and Agnes Drennan at Kilmarnock) are not his", "record \u00b7 Scotland, Modern and Civil Births 1855-2019 (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Marion Fleming Murdoch", "THE CIVIL BIRTH INDEX, 1859, AYR \u00b7 father Francis Murdoch, mother Marion Watt, registered at Ayr \u00b7 the tree's parents; the daughter bears the middle name Fleming that her brother William's 1918 death registration gives their mother", "record \u00b7 Scotland, Modern and Civil Births 1855-2019 (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("James Murdoch", "THE CIVIL BIRTH INDEX, 1861, AYR \u00b7 father Francis Murdoch, mother Marion Watt, registered at Ayr", "record \u00b7 Scotland, Modern and Civil Births 1855-2019 (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Francis Murdoch", "BORN 1863 AT AYR, in the civil birth index \u00b7 father Francis Murdoch, mother Marion Watt, registered at Ayr", "record \u00b7 Scotland, Modern and Civil Births 1855-2019 (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Janet Murdoch", "THE CIVIL BIRTH INDEX, 1867, AYR \u00b7 father Francis Murdoch, mother Marion Watt, registered at Ayr", "record \u00b7 Scotland, Modern and Civil Births 1855-2019 (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("George Murdoch", "THE CIVIL BIRTH INDEX, 1868, AYR \u00b7 father Francis Murdoch, mother Marion Watt, registered at Ayr", "record \u00b7 Scotland, Modern and Civil Births 1855-2019 (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Jeanie Murdoch", "THE CIVIL BIRTH INDEX, 1870, AYR \u00b7 father Francis Murdoch, mother Marion Watt, registered at Ayr \u00b7 the index returns these seven births and no others to a Murdoch and a Watt in Ayrshire from 1855 to 1875, so the tree's seven children are the whole set the index holds", "record \u00b7 Scotland, Modern and Civil Births 1855-2019 (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Ralph Sneyd", "THE KEELE BAPTISM, 16 OCTOBER 1793 (born 9 October) \u00b7 St John the Baptist, Keele, page 8 of the register (Staffordshire Record Office D3514/1/3) \u00b7 father Walter, mother Louisa \u00b7 the same baptism, with the same dates and parents, is entered in St Augustine's, Rugeley (D1454/1/3), so one child has two register entries; it agrees with the parents this page gives and not with the Madeley parents the family tree gave, and it does not touch the other Ralph Sneyd of 1793", "record \u00b7 Staffordshire Baptisms (Staffordshire Record Office transcriptions, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Walter Sneyd", "THE KEELE BAPTISM, 20 AUGUST 1809 (born 23 July) \u00b7 St John the Baptist, Keele, page 78 of the register (Staffordshire Record Office D3514/1/3) \u00b7 father Walter, mother Louisa \u00b7 the Keele Hall Sneyds, a brother of the Ralph baptised there in 1793", "record \u00b7 Staffordshire Baptisms (Staffordshire Record Office transcriptions, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("John Blum", "BURIED 17 JANUARY 1899 AT CHARTERS TOWERS (the Lynd register), AGED 56 \u00b7 register reference 27 in the Genealogical Society of Queensland's burial indexes \u00b7 the page has held 17 January 1899 as a death date only \u201cif this is the correct John Blum\u201d; the age fits a birth in 1842 or 1843, and the date is a burial date, so it is the burial that this record gives, not the death", "record \u00b7 Queensland Burials & Memorials (Genealogical Society of Queensland, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("John Blum", "A TIMBER LICENCE AT CLERMONT, 1 MAY 1886 \u00b7 granted, to cut and split, fifteen shillings, page 1590 of the Queensland licences index \u00b7 a John Blum of this district is taken to be him, because his son of the same name was fourteen; the index gives no trade or birth and it is not proved", "record \u00b7 Queensland Licences (Queensland Family History Society, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("John Blum", "A CATTLE BRAND AT CHARTERS TOWERS, 23 MAY 1893 \u00b7 brand L4Q, certificate B33814, the run called Gold Fields, page 203 of Queensland Horse and Cattle Brands 1872-1899 \u00b7 taken to be the father, who was buried at Charters Towers in 1899; a son of the same name was twenty-one, so the brand may be his, and it is not proved", "record \u00b7 Queensland Brands Directories (Queensland Family History Society, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Sophia Maria Louisa D'Arcy", "HER BAPTISM, JULY 1844, AT MARSFIELD, NEW SOUTH WALES \u00b7 father Frederick Robert Darcy, mother Sophia (no surname given), born, the index says, in Van Diemen's Land (Tasmania) \u00b7 the parents are the surveyor and his wife, so the record is hers; the page gives a birth in New South Wales on 1 June 1842, and the index's birth place and the page's differ, and the two are not reconciled here", "record \u00b7 Australia, Births & Baptisms 1792-1981 (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Sophia Maria Louisa D'Arcy", "A CANDIDATE, NOT COUNTED: the Sydney marriage index of 1860 has a Sophia Maria E. Darcy marrying Farquhar Alexander M. Macqueen, registration 403 of 1860 \u00b7 the name and an age of eighteen would fit, but the middle initial is E where her page has Louisa, the index gives no parents, and nothing else ties the couple to this family", "record \u00b7 New South Wales Marriages 1788-1945 (via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Jane Creech", "BAPTISED 3 MAY 1830 AT BALLYMODAN (Bandon), COUNTY CORK \u00b7 father Samuel, mother Elizabeth \u00b7 the parents are the ones her page names, so the record is taken to be hers; her page places her birth at Limerick, and this register is Bandon's, so the two are not reconciled here", "record \u00b7 Irish Parish Register Baptisms & Confirmations, Ffolliott Collection (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Samuel Creech", "BURIED 20 JANUARY 1847 AT BALLYMODAN (Bandon), COUNTY CORK \u00b7 the date and the parish her father's page gives for his death; the index gives no age and no wife, so the match rests on the date and parish alone", "record \u00b7 Irish Parish Register Burials, Ffolliott Collection (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Anne Creech", "BAPTISED 11 JULY 1834 AT BALLYMODAN (Bandon), COUNTY CORK \u00b7 mother Elizabeth; the father's name is not in the part of the entry read here \u00b7 taken to be the daughter on this page, who is dated only to 1834; a second Anne Creech was baptised there in 1837 and is not counted", "record \u00b7 Irish Parish Register Baptisms & Confirmations, Ffolliott Collection (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Charles Atkinson", "BAPTISED 18 MAY 1839 AT LIMERICK, ST MICHAEL \u00b7 father Richd, mother Anne \u00b7 taken to be the child on this page, whose birth the page puts a year earlier; the two are not reconciled here. Two other Atkinson baptisms in St Michael, Richard William (25 November 1838) and Paul (4 July 1841), name a mother Jane and are a different couple's, not counted", "record \u00b7 Irish Parish Register Baptisms & Confirmations, Ffolliott Collection (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Elizabeth Rossiter", "BAPTISED 28 DECEMBER 1817 AT LONG ASHTON, SOMERSET \u00b7 father James, a labourer, and a mother written Harriet \u00b7 the parents' marriage is dated 18 May 1817 on the page, so the timing fits; the page's mother is Maria, and the index's Harriet is not reconciled with it here", "record \u00b7 England Births & Baptisms 1538-1975, Long Ashton (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Charlotte Rossiter", "BAPTISED 4 DECEMBER 1825 AT LONG ASHTON, SOMERSET \u00b7 father James, a labourer, mother Maria \u00b7 the date the page prints as her birth is this baptism date", "record \u00b7 England Births & Baptisms 1538-1975, Long Ashton (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Louisa Rossiter", "BORN 5 DECEMBER 1827, BAPTISED 13 MARCH 1828, AT LONG ASHTON, SOMERSET \u00b7 father James Rossiter, a labourer \u00b7 register L ASH 2/1/3, page 51, in the Somerset Archives \u00b7 the page gives 1828 only; the mother's name is not in the part of the entry read here", "record \u00b7 Somerset Archives, Long Ashton baptisms, L ASH 2/1/3 (via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Emma Rossiter", "BAPTISED 21 FEBRUARY 1836 AT LONG ASHTON, SOMERSET \u00b7 father James, a labourer, mother Maria \u00b7 the page dates her birth to 1836 only", "record \u00b7 England Births & Baptisms 1538-1975, Long Ashton (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Gregory Haines Atwell", "BAPTISED 26 FEBRUARY 1837 AT KENNINGTON \u00b7 father Joseph, mother Elizabeth \u00b7 the parents his page names; the baptism does not say where in Surrey or London the family lived", "record \u00b7 England Births & Baptisms 1538-1975, Kennington (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Gregory Haines Atwell", "A SURGEON AND PHYSICIAN \u00b7 the Medical Register entry (registered 27 October 1860, printed again in the 1881 volume) gives a Member of the Royal College of Surgeons of England from 1859, a licence in midwifery from 1860 and a Licentiate of the Royal College of Physicians of London from 1862, at Altrincham, Cheshire; the 1866 Medical Directory lists him there as Resident Medical Officer, Church Street \u00b7 his page names no profession; the name is a rare one and the baptism above names his parents, so the entries are taken to be his", "record \u00b7 The Medical Register 1860 and the London (and Provincial) Medical Directory 1866 (University College London copies, via FindMyPast; index entries)", "https://www.findmypast.com/")
rec("Gregory Haines Atwell", "A MARRIAGE NOTICE, LONDON EVENING STANDARD, 13 OCTOBER 1868, PAGE 5 \u00b7 at Lewisham, Kent, to Elizabeth Louisa, daughter of John Fitzgerald Booth; his residence is given as Cheshire, which fits Altrincham \u00b7 his page names no wife, and the notice is the index's transcription, not the newspaper's page", "record \u00b7 British Newspaper Marriage Notices (British Newspaper Archive index, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Henry Atkinson", "THE 1871 CENSUS, BROAD STREET, SOMERTON, SOMERSET \u00b7 head, aged 27, BORN IN IRELAND, FOREMAN IN COLLAR FACTORY; wife Grace A., 27, born in Ireland, dealer in earthenware; children born at Somerton: Henry W. (2), Kathleen (1), Eleanor G. (under 1); two more in the household not read here \u00b7 piece RG10/2392, folio 14, page 19, schedule 101 \u00b7 taken to be him because the 1911 census gives the same name, place and a Limerick birth; the ages put his birth about 1844 where the page prints 1843, the family tree's year, and the two are not reconciled", "record \u00b7 1871 England, Wales & Scotland Census, RG10/2392 (via FindMyPast; a transcript)", "https://www.findmypast.com/")
rec("Henry Atkinson", "THE 1911 CENSUS, SOMERTON, SOMERSET \u00b7 head, aged 67, BORN IN LIMERICK CITY, an employer and a director of a linen collar factory (the occupation is cut short in the index), married twice, twelve years in the present marriage, married in 1899, two in the household \u00b7 piece RG14/14328, schedule 270 \u00b7 the page puts his death at Somerton in 1916, which fits; the index also lists him at Somerton in 1881, 1891 and 1901, not opened here", "record \u00b7 1911 Census for England & Wales, RG14/14328 (via FindMyPast; a transcript)", "https://www.findmypast.com/")
rec("Joseph William D'Arcy", "DIED 19 OCTOBER 1883 AT TWICKENHAM, MIDDLESEX, AGED 42 \u00b7 the death notice in the St James's Gazette of 23 October 1883 (page 14) gives the date, the place and the age, and the General Register Office's death index has a Joseph William D'Arcy, aged 42, in the Brentford district (which takes in Twickenham) for the December quarter of 1883, volume 3A, page 44 \u00b7 the page prints 1882 and Brentwood, the family tree's year and place, and does not agree; the burial at Twickenham on his page fits the notice \u00b7 a second notice in the Homeward Mail of 26 October 1883 (page 21), indexed as a marriage, has the same date and place and is taken to be the same death notice misfiled, not counted", "record \u00b7 British Newspaper Death & In Memoriam Notices and England & Wales Deaths 1837-2007 (via FindMyPast; index entries)", "https://www.findmypast.com/")
rec("Joseph William D'Arcy", "A MARRIAGE IN THE CHELSEA DISTRICT, DECEMBER QUARTER 1871 \u00b7 volume 1A, page 411 \u00b7 the index names no bride; the Findmypast Finder lists two names that share the page, Mary Elizabeth Clark and Maria Preece, and Mary Elizabeth Clark is the wife his page names, which fits but is the Finder's list and not a stated spouse \u00b7 a Joseph William D'Arcy who passed a Civil Service clerkship examination on 19 October 1880 (London Gazette, page 5572) is not counted, as no age is given", "record \u00b7 England & Wales Marriages 1837-2005, Chelsea (General Register Office index, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Richard Wellesley D'Arcy", "BAPTISED 17 MARCH 1824 AT WALCOT, BATH, SOMERSET \u00b7 father Joseph, Lieutenant Colonel in the Royal Artillery, of No. 33 Marlborough Buildings; mother Catharine Georgina \u00b7 the Bishop's transcript for 1819-33, page 263 (Somerset Archives D/D/RR 430A), two months after the birth on 23 January his page gives, and the year of his mother's death on her page", "record \u00b7 Somerset Baptisms, Walcot, Bishop's transcripts (Somerset Archives, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Richard Wellesley D'Arcy", "A SECOND DEATH NOTICE, THE CARLISLE JOURNAL, 29 MAY 1857, PAGE 8 \u00b7 died at Jersey on 13 May 1857, aged 33 \u00b7 the date, the place and the age of the St James's Chronicle notice his page prints, in a second paper; the index transcript names the family and no first name beyond Richard, and a sibling \u00ab Earl \u00bb, so it is taken to be the same notice sent to more than one paper", "record \u00b7 British Newspaper Death & In Memoriam Notices (British Newspaper Archive index, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Mary Catherine Georgina D'Arcy", "THE 1891 CENSUS, THE WORKING GIRLS' HOME, 49 NELSON SQUARE, CHRIST CHURCH, SOUTHWARK \u00b7 head, single, aged 41, BORN AT LYMINGTON, HAMPSHIRE, a SISTER OF MERCY \u00b7 piece RG12/341, folio 10, page 16, schedule 1 \u00b7 the age fits her birth on 28 March 1850 at Lymington on her page, and the three given names are the same; the rest of the household was not read here", "record \u00b7 1891 England, Wales & Scotland Census, RG12/341 (via FindMyPast; a transcript)", "https://www.findmypast.com/")
rec("Mary Catherine Georgina D'Arcy", "THE SOUTHWARK POOR RATE BOOKS, CHRIST CHURCH PARISH, MARCH 1895 \u00b7 the occupier of 49 (and 23 Surrey Row) Nelson Square, folio 110, in the book for 1893-95 \u00b7 the address of the Working Girls' Home in 1891; the index lists her at Christ Church again in 1900, not opened here \u00b7 her page places her death in West Ham in 1927 and names no home or vocation", "record \u00b7 Southwark Rate Books (Southwark Archives, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Isabel Clara Sneyd", "BORN 12 DECEMBER 1862, BAPTISED 22 JANUARY 1863, AT KEELE, ST JOHN THE BAPTIST, STAFFORDSHIRE \u00b7 father Walter, mother Henrietta Elizabeth \u00b7 the Keele register, page 12 (Staffordshire Record Office D3514/1/5) \u00b7 the General Register Office's birth index has an Isabel Clara Sneyd, mother's maiden name Sneyd, registered in the Headington district of Oxfordshire in the March quarter of 1863 (volume 3A, page 539); Denton, where her page places the birth, lies in that district, so the two agree on the place and the baptism took place at Keele", "record \u00b7 Staffordshire Baptisms, Keele, and England & Wales Births 1837-2006 (via FindMyPast; index entries)", "https://www.findmypast.com/")
rec("Julia Hetty Sneyd", "A BAPTISM AT KINGSWINFORD, STAFFORDSHIRE, 6 APRIL 1892 \u00b7 father WILLIAM Sneyd, mother MARTHA \u00b7 her page gives this date and this church as her birth, but names her parents as Arthur William Hartley Sneyd and Martha Blum, who married in Queensland in 1891 and are held in Queensland in 1892 (a land file at Aramac, 1892-95); the index names a father William, not Arthur, so this baptism may belong to a daughter of another William and Martha Sneyd, and the page may join two people. Not decided here", "record \u00b7 England Births & Baptisms 1538-1975, Kingswinford (FamilySearch index, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Catherine Lucy Jane D'Arcy", "THE 1841 CENSUS, AGED 9 \u00b7 PRIESTLANDS, MILFORD, LYMINGTON, HAMPSHIRE, in the household of Joseph D'Arcy, 61, born in Hampshire, with Catherine, 42, and a Richard D'Arcy, 57; the children Catherine (9), John (8), Josephine (6), Frank (2) and Joseph (under 1), all but Frank born in Hampshire; and twelve others of other surnames, among them a Joseph Hyde, 44 \u00b7 piece HO107/393, book 4, folio 3, page 1, schedule 352 \u00b7 the age fits her birth on 29 October 1831", "record \u00b7 1841 England, Wales & Scotland Census, HO107/393 (via FindMyPast; a transcript)", "https://www.findmypast.com/")
rec("John Hyde D'Arcy", "THE 1841 CENSUS, AGED 8 \u00b7 PRIESTLANDS, MILFORD, LYMINGTON, HAMPSHIRE, in the household of Joseph D'Arcy, 61, born in Hampshire, with Catherine, 42, and a Richard D'Arcy, 57; the children Catherine (9), John (8), Josephine (6), Frank (2) and Joseph (under 1), all but Frank born in Hampshire; and twelve others of other surnames, among them a Joseph Hyde, 44 \u00b7 piece HO107/393, book 4, folio 3, page 1, schedule 352 \u00b7 the age fits a birth in 1832 or 1833, the dates his page and his baptism give", "record \u00b7 1841 England, Wales & Scotland Census, HO107/393 (via FindMyPast; a transcript)", "https://www.findmypast.com/")
rec("Josephine D'Arcy", "THE 1841 CENSUS, AGED 6 \u00b7 PRIESTLANDS, MILFORD, LYMINGTON, HAMPSHIRE, in the household of Joseph D'Arcy, 61, born in Hampshire, with Catherine, 42, and a Richard D'Arcy, 57; the children Catherine (9), John (8), Josephine (6), Frank (2) and Joseph (under 1), all but Frank born in Hampshire; and twelve others of other surnames, among them a Joseph Hyde, 44 \u00b7 piece HO107/393, book 4, folio 3, page 1, schedule 352 \u00b7 the age fits her birth on 6 July 1834", "record \u00b7 1841 England, Wales & Scotland Census, HO107/393 (via FindMyPast; a transcript)", "https://www.findmypast.com/")
rec("Frank Hyde D'Arcy", "THE 1841 CENSUS, AGED 2, no birthplace given \u00b7 PRIESTLANDS, MILFORD, LYMINGTON, HAMPSHIRE, in the household of Joseph D'Arcy, 61, born in Hampshire, with Catherine, 42, and a Richard D'Arcy, 57; the children Catherine (9), John (8), Josephine (6), Frank (2) and Joseph (under 1), all but Frank born in Hampshire; and twelve others of other surnames, among them a Joseph Hyde, 44 \u00b7 piece HO107/393, book 4, folio 3, page 1, schedule 352 \u00b7 the age fits his birth on 14 December 1838; the transcript gives no place, where his page has Madeira", "record \u00b7 1841 England, Wales & Scotland Census, HO107/393 (via FindMyPast; a transcript)", "https://www.findmypast.com/")
rec("Joseph William D'Arcy", "THE 1841 CENSUS, UNDER ONE YEAR \u00b7 PRIESTLANDS, MILFORD, LYMINGTON, HAMPSHIRE, in the household of Joseph D'Arcy, 61, born in Hampshire, with Catherine, 42, and a Richard D'Arcy, 57; the children Catherine (9), John (8), Josephine (6), Frank (2) and Joseph (under 1), all but Frank born in Hampshire; and twelve others of other surnames, among them a Joseph Hyde, 44 \u00b7 piece HO107/393, book 4, folio 3, page 1, schedule 352 \u00b7 the age fits his birth on 5 January 1841", "record \u00b7 1841 England, Wales & Scotland Census, HO107/393 (via FindMyPast; a transcript)", "https://www.findmypast.com/")
rec("James Goulbourn Sneyd", "MARRIED ELIZABETH ANN GOULDING IN QUEENSLAND, 18 JUNE 1861 \u00b7 registration 1861/000104 \u00b7 the wife his page names", "record \u00b7 Queensland Marriages 1829-1939 (via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("James Goulbourn Sneyd", "A DEATH REGISTERED AT EMMAVILLE, NEW SOUTH WALES, 1925, AGED 85 \u00b7 registration 20426 of 1925 \u00b7 the district, the year and the age fit the death and the birth his page gives; the index names no parents", "record \u00b7 New South Wales Deaths (NSW Registry of Births, Deaths and Marriages, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Louisa Caroline Sneyd", "MARRIED CHARLES JOHN WISE AT WARWICK, ST MARY, 7 JUNE 1859 \u00b7 she is named a daughter of Richard Malone Sneyd, as her page has, and he a son of Mathew Wise, both of Leamington Priors \u00b7 the Warwickshire marriage index; her page names no husband", "record \u00b7 Warwickshire Marriages 1538-1900 (via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Louisa Caroline Sneyd", "THE MARRIAGE NOTICE, LEAMINGTON ADVERTISER, 9 JUNE 1859, PAGE 3 \u00b7 the same marriage on 7 June 1859, to Charles John Wise, son of Matthew Wise, with the notice index's transcript of the names; the General Register Office's index also has a Louisa Caroline Sneyd marrying in the Warwick district in 1859, not opened here", "record \u00b7 British Newspaper Marriage Notices (British Newspaper Archive index, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Richard Malone Sneyd", "A DEATH AT LEAMINGTON, WARWICKSHIRE, 1861 \u00b7 The Sun (London) of 24 October 1861, page 8, prints the death of a Richard Malone Sneyd at Leamington, the day after the 23 October his page gives; the Staffordshire Monumental Inscriptions index has a Richard Malone Sneyd, died 1861, at Keele, St John the Baptist; the General Register Office's death index (the Warwick district, which takes in Leamington) and the Index to Death Duty Registers (Warwickshire) also list one in 1861, not opened here \u00b7 the Irish Landed Estates Court rentals of 1850-85 name a Richard Malone Sneyd as well, not opened", "record \u00b7 British Newspaper Death & In Memoriam Notices and Staffordshire Monumental Inscriptions (via FindMyPast; index entries)", "https://www.findmypast.com/")
rec("Richard Malone Sneyd", "A CANDIDATE, NOT COUNTED: a Cheshire marriage licence of 29 December 1838 for a Richard Malone Sneyd, groom aged 21, with Anne Dod, aged 21 \u00b7 a man born about 1817 cannot be the one who married at Colombo in 1827 and had a daughter in Ceylon in 1829, so it is another Richard Malone Sneyd, perhaps of the same family", "record \u00b7 Cheshire Marriage Licence Bonds and Allegations 1606-1905 (via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Walter Sneyd", "THE MARRIAGE NOTICE, BUCKS HERALD, 25 OCTOBER 1856, PAGE 3 \u00b7 married on 14 October 1856 to Henrietta Elizabeth Sneyd, the notice index naming the place as Aylesbury, where his page has St George, Hanover Square (the General Register Office's index lists a Henrietta Elizabeth Sneyd marrying in that district in 1856); the two places are not reconciled here", "record \u00b7 British Newspaper Marriage Notices (British Newspaper Archive index, via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec("Walter Sneyd", "A DEATH AT MARYLEBONE, LONDON, 1888, AGED ABOUT 78, AND A BURIAL AT KEELE, STAFFORDSHIRE, 1888 \u00b7 the General Register Office's death index and the Staffordshire burial index each list a Walter Sneyd born about 1810 and dying in 1888, the year and the district his page gives; neither entry was opened, and the burial index gives no parents", "record \u00b7 England & Wales Deaths 1837-2007 and Staffordshire Burials (via FindMyPast; index entries)", "https://www.findmypast.com/")
rec("Isabel Clara Sneyd", "THE 1911 CENSUS, ST MARYLEBONE, LONDON \u00b7 a single woman of 48 living on private means, born at Cuddesdon, Oxfordshire, in the household of her mother Henrietta E. Sneyd, a widow of 82 born in Ceylon; Denton, where her page places the birth, lies in Cuddesdon parish \u00b7 nine people in the household, the rest servants \u00b7 piece RG14/518", "record \u00b7 1911 Census for England & Wales (via FindMyPast; a transcript)", "https://www.findmypast.com/")
rec("Samuel Hartley Hanley Stafford Sneyd", "MARRIED ALICE LUCY HENNESSEY IN QUEENSLAND, 16 MARCH 1875 \u00b7 registration 1875/B004708 \u00b7 the Queensland index names him Samuel Hanley Stafford; a Queensland Government Gazette entry of 1878, volume XXII page 945, \u201cAppointed Clerk and Locker, Customs Department\u201d at Gladstone, names a Samuel Hanley Sneyd, and a registered-teachers index of 1860-1905 also has a Samuel Hanley Stafford Sneyd, not opened", "record \u00b7 Queensland Marriages 1829-1939 and Queensland Government Gazettes (via FindMyPast; index entries)", "https://www.findmypast.com/")
rec("Henry Atkinson", "THE 1881 CENSUS, BROAD STREET, SOMERTON, SOMERSET \u00b7 head, 37, foreman in a linen shirt-collar factory, born Limerick; wife Grace A., 37, born in Ireland; the children Henry W. (12), Kathleen M. (11) and Eleanor G. (10), all born at Somerton; twelve in the household", "record \u00b7 1881 England, Wales & Scotland Census (via FindMyPast; a transcript, the piece number not read)", "https://www.findmypast.com/")
rec("Henry Atkinson", "THE 1891 CENSUS, SOMERTON, SOMERSET \u00b7 head, 47, foreman in a linen collar factory, born in Ireland; wife Grace Ann, 47; the children Eleanor Gertrude (20), Albert Edward (17, clerk in the factory) and Harold Percy (15); eleven in the household", "record \u00b7 1891 England, Wales & Scotland Census (via FindMyPast; a transcript, the piece number not read)", "https://www.findmypast.com/")
rec("Henry Atkinson", "THE 1901 CENSUS, SOMERTON, SOMERSET \u00b7 head, 57, foreman at the linen collar factory and secretary of the Starr-Bowkett Building Society, born in Ireland; wife Annie M., 44, born at St Albans, Hertfordshire; son Ernest W. (22, clerk at the factory); a servant; the 1911 census says he married a second time in 1899, which the wife's change from Grace Ann fits", "record \u00b7 1901 England, Wales & Scotland Census (via FindMyPast; a transcript, the piece number not read)", "https://www.findmypast.com/")
rec("Joseph D'Arcy", "THE 1841 CENSUS, AGED 61 \u00b7 PRIESTLANDS, MILFORD, LYMINGTON, HAMPSHIRE, the head of a household of twenty, born in Hampshire, with Catherine, 42, a Richard D'Arcy, 57, and the children Catherine (9), John (8), Josephine (6), Frank (2) and Joseph (under 1), and twelve others of other surnames \u00b7 piece HO107/393, book 4, folio 3, page 1, schedule 352 \u00b7 the ages fit his baptism of 1780 and the births of the five children on their pages", "record \u00b7 1841 England, Wales & Scotland Census, HO107/393 (via FindMyPast; a transcript)", "https://www.findmypast.com/")
rec("Charlotte Maria D'Arcy", "A MARRIAGE IN NEW SOUTH WALES, 1854, THE TAMWORTH DISTRICT (LIVERPOOL PLAINS) \u00b7 Charlotte M. D'Arcy and William C. Johnson, Church of England, volume reference V18541126 41B \u00b7 the page has the marriage on 10 May 1854 to William Cox Johnson; the index gives only the year and the district", "record \u00b7 New South Wales Marriages 1788-1945 (via FindMyPast; an index entry)", "https://www.findmypast.com/")
rec('Paul Cole Atkinson', "THE VOYAGE TO BRISBANE, 1862 \u00b7 a passenger list names Paul Atkinson, aged 31, married, a labourer, born in Ireland, on the Chatsworth (master Richard Tucker), which sailed from Liverpool on 5 April 1862 by Queenstown on 11 April and reached Brisbane on 4 September 1862; the family joined at Queenstown · with him are a wife aged 32 and four children (Eliza 7, William 5, Ann C 3, Francis 2, the last written as a boy) · the names, the ages and the wife's age agree with this page's family, Jane Creech and four children born 1854 to 1860, so the list is taken to be theirs; the list gives the trade as labourer where this page has an organist, and its arrival day is the 4th where the page prints 2 September 1862, and neither is reconciled here", "record \u00b7 Australia, Inward, Outward & Coastal Passenger Lists 1826-1972 (Queensland Customs House Shipping 1852-1885: Passengers And Crew), via Findmypast", "https://www.findmypast.com/")
rec('Jane Creech', "ON THE CHATSWORTH, 1862 \u00b7 a passenger list carries a married woman, Mrs Atkinson, aged 32, wife, born in Ireland, with Paul Atkinson (31) and four children, on the Chatsworth (master Richard Tucker), which sailed from Liverpool on 5 April 1862 by Queenstown on 11 April and reached Brisbane on 4 September 1862; the family joined at Queenstown · the age agrees with a birth in 1830 and with the husband and children on this page, so it is taken to be her; the list gives no first name", "record \u00b7 Australia, Inward, Outward & Coastal Passenger Lists 1826-1972 (Queensland Customs House Shipping 1852-1885: Passengers And Crew), via Findmypast", "https://www.findmypast.com/")
rec('Elizabeth Atkinson', "ON THE CHATSWORTH, 1862 \u00b7 a passenger list names Eliza Atkinson, aged 7, a child born in Ireland, with Paul Atkinson (31), a wife (32) and three other children, on the Chatsworth (master Richard Tucker), which sailed from Liverpool on 5 April 1862 by Queenstown on 11 April and reached Brisbane on 4 September 1862; the family joined at Queenstown · the age agrees with a birth in 1854 or 1855 and the family with her parents on this page, so it is taken to be her", "record \u00b7 Australia, Inward, Outward & Coastal Passenger Lists 1826-1972 (Queensland Customs House Shipping 1852-1885: Passengers And Crew), via Findmypast", "https://www.findmypast.com/")
rec('William Robert Atkinson', "ON THE CHATSWORTH, 1862 \u00b7 a passenger list names William Atkinson, aged 5, a child born in Ireland, with Paul Atkinson (31), a wife (32) and three other children, on the Chatsworth (master Richard Tucker), which sailed from Liverpool on 5 April 1862 by Queenstown on 11 April and reached Brisbane on 4 September 1862; the family joined at Queenstown · the age agrees with a birth in 1856 or 1857 and the family with his parents on this page, so it is taken to be him", "record \u00b7 Australia, Inward, Outward & Coastal Passenger Lists 1826-1972 (Queensland Customs House Shipping 1852-1885: Passengers And Crew), via Findmypast", "https://www.findmypast.com/")
rec('Ann Creech Atkinson', "ON THE CHATSWORTH, 1862 \u00b7 a passenger list names Ann C Atkinson, aged 3, a child born in Ireland, with Paul Atkinson (31), a wife (32) and three other children, on the Chatsworth (master Richard Tucker), which sailed from Liverpool on 5 April 1862 by Queenstown on 11 April and reached Brisbane on 4 September 1862; the family joined at Queenstown · the age agrees with a birth in 1858 or 1859 and the initial with her middle name, so it is taken to be her; she is the child whose death on 28 October 1863 this page prints, 14 months after the landing", "record \u00b7 Australia, Inward, Outward & Coastal Passenger Lists 1826-1972 (Queensland Customs House Shipping 1852-1885: Passengers And Crew), via Findmypast", "https://www.findmypast.com/")
rec('Frances Charlotte Atkinson', "ON THE CHATSWORTH, 1862 \u00b7 a passenger list names Francis Atkinson, aged 2, a child born in Ireland, with Paul Atkinson (31), a wife (32) and three other children, on the Chatsworth (master Richard Tucker), which sailed from Liverpool on 5 April 1862 by Queenstown on 11 April and reached Brisbane on 4 September 1862; the family joined at Queenstown · the age agrees with a birth in 1860 and the family with her parents on this page, so it is taken to be her; the list writes the name Francis and the sex as male, which is probably the transcriber's and is not settled here", "record \u00b7 Australia, Inward, Outward & Coastal Passenger Lists 1826-1972 (Queensland Customs House Shipping 1852-1885: Passengers And Crew), via Findmypast", "https://www.findmypast.com/")
rec("Ephraim Wakefield", "AN INQUEST FILE, 1868 \u00b7 the Queensland State Archives' inquest index lists an Ephraim Wakefield for 1868, file 126, item 348618 (series JUS/N19, microfilm Z3384) · the index gives the name, the year and the file number only, with no date, place or finding · it is taken to be him because the name is rare and 1868 is the year of his death on this page, which says he was killed after falling off his horse; the file itself has not been read", "record \u00b7 Queensland, Inquests 1859-1897 (Queensland State Archives, JUS/N19), via Findmypast", "https://www.findmypast.com/")
rec('Louisa Georgina Sneyd', "THE KEELE BAPTISM, 26 JUNE 1861 \u00b7 the baptism entry gives her as born 30 May 1861, daughter of Walter and Henrietta Elizth, at Keele St John the Baptist (D3514/1/5 page 12) · it carries the birth day this page prints and the parents of the Keele Sneyds, and it names no birthplace", "record \u00b7 Staffordshire Baptisms (Keele St John the Baptist, D3514/1/5), via Findmypast", "https://www.findmypast.com/")
rec('Louisa Georgina Sneyd', "HER BIRTH REGISTRATION, JUNE QUARTER 1861 \u00b7 the General Register Office index puts the registration in the Hardingstone district, Northamptonshire, volume 3A page 542, mother's maiden name Sneyd · this page puts the birth at Denton, Oxfordshire; Denton is a place in both counties and the transcript's volume is one the Oxfordshire districts use, so the two are not reconciled here", "record \u00b7 England & Wales Births 1837-2006 (GRO index), via Findmypast", "https://www.findmypast.com/")
rec('Louisa Georgina Sneyd', "HER MARRIAGE AT KEELE, 6 OCTOBER 1881 \u00b7 she is entered as aged 20, of Keele, daughter of Walter Sneyd; he is Robert Mowbray Howard, of full age, of Seale in Surrey, son of Henry Howard (page 232 of the transcribed register) · it agrees with the day, the place and the husband this page prints", "record \u00b7 Staffordshire Marriages and Banns (Keele), via Findmypast", "https://www.findmypast.com/")
rec('Louisa Georgina Sneyd', "IN THE 1901 CENSUS AT SEALE · she is entered as Louisa G Howard, wife, aged 39, married, at Broad Oak, Seale, Farnham, Surrey (RG13 piece 615, folio 95, page 5, schedule 29) · her birthplace is transcribed Dinton, Oxfordshire, where this page has Denton, Oxfordshire; the age fits a birth in 1861 or early 1862, and the house is her husband's parish, so it is taken to be her", "record \u00b7 1901 census, Seale, Surrey (RG13/615), via Findmypast", "https://www.findmypast.com/")
rec('Louisa Georgina Sneyd', "HER DEATH AND BURIAL IN 1910 \u00b7 the government probate index has Louisa Georgina Howard of Farnham, Surrey, with a death day of 30 June and a probate at London on 18 August 1910; the index prints the death year 1903, which looks like a misprint for 1910, the year of the probate and of a Farnham death registration, a burial at Seale St Lawrence and an inscription at Keele St John the Baptist, all indexed under her name that year · the day and the place agree with this page, which prints 30 June 1910 at Farnham", "record \u00b7 England & Wales Government Probate Death Index 1858-2019, with the Surrey burial and Staffordshire inscription indexes, via Findmypast", "https://www.findmypast.com/")
rec('Louisa Georgina Sneyd', "HER HUSBAND'S SECOND MARRIAGE, 20 SEPTEMBER 1912 \u00b7 Robert Mowbray Howard, aged 58 and a widower, married by licence at Chiddingfold St Mary (Surrey History Centre CHID/2/4), the bride's father a Bengal civil servant · it names him a widower two years after the death on this page, so it is consistent with her death before September 1912 and says nothing more of her", "record \u00b7 Surrey Marriages (Chiddingfold, CHID/2/4), via Findmypast", "https://www.findmypast.com/")
rec('Ralph Sneyd', "THE KEELE BAPTISM, 25 JANUARY 1864 \u00b7 born 10 December 1863, son of Walter and Henrietta Elizth, at Keele St John the Baptist (D3514/1/5 page 12) · the birth day agrees with the Ralph Sneyd born 10 December 1863 on this archive's pages, and it names the Keele parents", "record \u00b7 Staffordshire Baptisms (Keele St John the Baptist, D3514/1/5), via Findmypast", "https://www.findmypast.com/")
rec('Ralph Sneyd', "IN THE 1881 CENSUS AT HYDE HALL, SAWBRIDGEWORTH, Hertfordshire · Ralph Sneyd, single, aged 17, a scholar (the occupation reads \u2018student scholar lieut militia\u2019), born at \u2018Cuddestone\u2019, Oxfordshire (RG11 piece 1404, folio 64, page 32, schedule 536) · the age, the Oxfordshire birth and the name agree with a birth in December 1863 at Cuddesdon, and the militia rank with a young man of Keele Hall, so it is taken to be him", "record \u00b7 1881 census, Sawbridgeworth (RG11/1404), via Findmypast", "https://www.findmypast.com/")
rec('Ralph Sneyd', "IN THE 1891 CENSUS AT KEELE HALL \u00b7 Ralph Sneyd, head, aged 27, married, living on his own means, born at \u2018Luddesden\u2019 (Cuddesdon), Oxfordshire, at Keele in the Newcastle-under-Lyme district (RG12 piece 2150, folio 70, page 13) · it is the same man at his father's house, now married and the head of it, so it puts his marriage before April 1891", "record \u00b7 1891 census, Keele (RG12/2150), via Findmypast", "https://www.findmypast.com/")
rec('Ralph Sneyd', "HIS DEATH, DECEMBER QUARTER 1949 \u00b7 the General Register Office index has a Ralph Sneyd, aged 85, death registered at Warminster, Wiltshire (volume 7C, page 592) · the age fits a birth in 1863 or early 1864; Codford, where the second page for him places the death, lies in the Warminster district, and the index gives no day, so this page's 25 December 1949 is not tested", "record \u00b7 England & Wales Deaths 1837-2007 (GRO index), via Findmypast", "https://www.findmypast.com/")
rec("Catherine Maria D'Arcy", "HER MARRIAGE IN 1846 AT PARRAMATTA \u00b7 the New South Wales marriage index has Catherine M D Arcy and John F Mc Dougall, Church of England, registered at Parramatta St John's in 1846 (volume reference V1846156 31C) · it agrees with the year, the place and the husband this page prints; the index gives no day", "record \u00b7 New South Wales Marriages 1788-1945, via Findmypast", "https://www.findmypast.com/")
rec("Catherine Maria D'Arcy", "A GRAVE-INDEX ENTRY FOR 1900 AT TOOWONG \u00b7 the Billion Graves cemetery index has a Catherine Maria McDougall, 1828 to 1900, at Toowong Cemetery, Brisbane · the name, the death year and Brisbane agree with this page, which has her dying at Brisbane in 1900; the page's burial place is Toowoomba, a different town, and the index has the birth a year after the page's 23 September 1827, so the burial place is not reconciled here", "record \u00b7 Australia Billion Graves Cemetery Index (Toowong, Brisbane), via Findmypast", "https://www.findmypast.com/")
rec('Ellen Mary Sneyd', "HER BIRTH REGISTRATION, 1844 \u00b7 the New South Wales births index has Ellen M Sneyd, 1844, Roman Catholic, registered at Sydney St Mary's (volume reference V18441223 134), father Samuel, mother Catharine · the parents are Samuel Sneyd and Catherine Mulcahy of this archive, and the place agrees with the Sydney birth this page prints", "record \u00b7 New South Wales Births, via Findmypast", "https://www.findmypast.com/")
rec('Joseph Samuel1 Sneyd', "HIS BIRTH REGISTRATION, 1846, AT EAST MAITLAND \u00b7 the New South Wales births index has Joseph S Sneyd, 1846, Roman Catholic, registered at East Maitland (volume reference V18461840 63), father Samuel, mother Catherine · it agrees with his parents and the year; the pages for him put the birth in Staffordshire and at Goulburn, and neither is reconciled with an East Maitland registration here", "record \u00b7 New South Wales Births, via Findmypast", "https://www.findmypast.com/")
rec('Emma Martha Sneyd', "HER BIRTH REGISTRATION, 1848, AT GOULBURN \u00b7 the New South Wales births index has Emma Sneyd, 1848, Roman Catholic, registered at Goulburn (volume reference V18481228 65), father Samuel, mother Catherine · it agrees with the Goulburn place this page prints and with her parents; the page has 1847, a year earlier, and that is not reconciled here", "record \u00b7 New South Wales Births, via Findmypast", "https://www.findmypast.com/")
rec('Arthur Oliver Sneyd', "HIS BIRTH REGISTRATION, 1855, AT BRISBANE \u00b7 the New South Wales births index has Arthur O Sneyd, 1855, Church of England, registered at Brisbane St John's (volume reference V18554497 42B, filed in the Queensland section), father Samuel, mother Catherine · the parents agree with this archive's, and the denomination is Church of England where the first three children's were Roman Catholic; his death notice of 1896 gives an age of 39, which suits a birth a year or so after 1855, and that is not reconciled here", "record \u00b7 New South Wales Births, via Findmypast", "https://www.findmypast.com/")
rec('Samuel Charles Sneyd', "FOUR CHILDREN REGISTERED AT FOUR PLACES, 1844 TO 1855 \u00b7 the New South Wales births index puts the children of Samuel and Catherine Sneyd at Sydney St Mary's in 1844, East Maitland in 1846, Goulburn in 1848 and Brisbane St John's in 1855, the first three Roman Catholic and the last Church of England · set beside the Dapto marriage of 1837 and the Chief Constable of 1850 on this page, they show where the family was registering births; no record read here says what posts he held in those places", "record \u00b7 New South Wales Births, via Findmypast", "https://www.findmypast.com/")
rec('Walter Sneyd', "HIS PROBATE, 1888 \u00b7 the government probate index has Walter Sneyd, of Stafford in Staffordshire, dying on 2 July 1888, with probate at London on 14 December 1888 · it gives the day this page lacks (the page prints only 1888, at Marylebone) and a Staffordshire residence beside the London death; the index carries no age or place of death, and the Marylebone death and the Keele burial are the ones already on this page", "record \u00b7 England & Wales Government Probate Death Index 1858-2019, via Findmypast", "https://www.findmypast.com/")
rec('Richard Malone Sneyd', "HIS PROBATE, 1861 \u00b7 the government probate index has Richard Malone Sneyd, of Warwick, dying on 22 October 1861, with probate at Birmingham on 11 November 1861, and links Walter Sneyd as the other person named · it puts the death on the 22nd, where this page prints the 23rd and The Sun of 24 October reports a death at Leamington, so three days are in play and none is chosen here", "record \u00b7 England & Wales Government Probate Death Index 1858-2019, via Findmypast", "https://www.findmypast.com/")
rec("George Abbas Kooli D'Arcy", "THE EARLIEST DATED NOTICE OF HIS BOMBAY STAFF POST, 1843 \u00b7 a paragraph of Army news in the Dublin Evening Mail of 5 May 1843 says that George Abbas Kooli D\u2019Arcy, of the 94th Regiment, has been appointed an extra aide-de-camp to the Governor of Bombay, Sir George Arthur \u00b7 the Colonial Office List says he served five Governors of Bombay in turn and gives no year for the first, so this is the first printed date found; read in the search result\u2019s text snippet, not at the page image", "record \u00b7 Dublin Evening Mail, 5 May 1843, p.4, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec('Louisa Georgina Sneyd', "HER WEDDING IN FOUR NEWSPAPERS, OCTOBER 1881 \u00b7 the Lady\u2019s Pictorial (15 October, p.24), the Manchester Evening News (7 October), the Cumberland and Westmorland Herald (8 October) and the Cumberland and Westmorland Advertiser (11 October) report the marriage of Miss Louisa Georgina Sneyd, eldest daughter of the Rev. Walter Sneyd, of Keele Park, to R. Mowbray Howard, of Hampton Lodge, Farnham, third son of the late Henry Howard, of Greystoke Castle, Cumberland \u00b7 the Bishop of Lichfield officiated with the local clergy and the church was crowded; the Manchester paper prints the groom\u2019s father as George Howard, which the other three and the marriage register (Henry) do not \u00b7 they call her father a gentleman of large wealth and the representative of a very old Staffordshire family; read in the search results\u2019 text snippets, not at the page images", "record \u00b7 Lady\u2019s Pictorial, 15 October 1881, p.24; Manchester Evening News, 7 October 1881; Cumberland and Westmorland Herald, 8 October 1881; Cumberland and Westmorland Advertiser, 11 October 1881, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec('Jane Atkinson', "HER MARRIAGE NOTICE, JUNE 1893 \u00b7 the Evening Mail (5 June, p.8), the British Australasian (8 June, p.17) and the Stamford Mercury (9 June, p.4) print the marriage of Charles James Parke, M.R.C.S. Eng. and L.S.A. Lond., eldest son of the late Charles James Parke, of Hougham, Grantham, to Jane, fourth daughter of Paul Cole Atkinson, of Brisbane, Australia \u00b7 the Stamford Mercury\u2019s column puts the wedding at Plymouth on 3 June 1893 \u00b7 the notices give no birth year; this archive reads the bride as its Jane (born 1862), the only Jane among Paul Cole Atkinson\u2019s children and the fourth daughter in the order of the 1862 Chatsworth list; read in the search results\u2019 text snippets, which are garbled in places, not at the page images", "record \u00b7 Evening Mail, 5 June 1893, p.8; British Australasian, 8 June 1893, p.17; Stamford Mercury, 9 June 1893, p.4, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec('Walter Sneyd', "THE MARRIAGE OF OCTOBER 1856 IN SIX MORE NEWSPAPERS \u00b7 the Sun (London, 15 October, pages 4 and 8), the Morning Herald (16 October, p.8), Saint James\u2019s Chronicle (16 October), the Derbyshire Advertiser and Journal (17 October), the Derby and Chesterfield Reporter (24 October, p.4) and the Derbyshire Courier (25 October, p.3) each print the marriage of a Walter Sneyd, of Staffordshire, to Henrietta Elizabeth, eldest daughter of Richard Malone Sneyd, Esq. \u00b7 they print her as a Sneyd and give her no other surname, where the family tree names her Henrietta Elizabeth Judge; none of the snippets read carries the church or the day (the Bucks Herald notice already on this page gives 14 October and Aylesbury); read in the search results\u2019 text snippets, not at the page images", "record \u00b7 the Sun (London), 15 October 1856, pp.4 and 8; Morning Herald, 16 October 1856, p.8; Saint James\u2019s Chronicle, 16 October 1856; Derbyshire Advertiser and Journal, 17 October 1856; Derby and Chesterfield Reporter, 24 October 1856, p.4; Derbyshire Courier, 25 October 1856, p.3, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec('Richard Malone Sneyd', "THE DEATH NOTICE GIVES HIS HOUSE AND AGE \u00b7 the Sun (24 October 1861, pages 4 and 8) and the Morning Herald (25 October 1861, p.8) print the death on the 23rd of Richard Malone Sneyd, Esq., at 21 Clarendon Square, Leamington, aged 65 \u00b7 an age of 65 would put his birth about 1796, where this page prints 1800; the same notices give the 23rd, a day later than the probate index\u2019s 22nd; read in the search results\u2019 text snippets, not at the page images", "record \u00b7 the Sun (London), 24 October 1861, pp.4 and 8; Morning Herald, 25 October 1861, p.8, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec('Louisa Caroline Sneyd', "HER DEATH NOTICE, NOVEMBER 1907 \u00b7 the Leamington Spa Courier of 29 November 1907 (page 5) prints a death on the 25th of Louisa Caroline Wise, widow of the late Charles John Wise, of Shrubland Hall, Leamington, and daughter of the late Richard Malone Sneyd \u00b7 the month is cut from the snippet read (the paper is dated 29 November); read in the search result\u2019s text snippet, not at the page image", "record \u00b7 Leamington Spa Courier, 29 November 1907, p.5, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec("Joseph William D'Arcy", "HIS DEATH IN FIVE MORE NEWSPAPERS, OCTOBER 1883 \u00b7 the London Evening Standard (23 October, p.1), the Portsmouth Evening News and the Portsmouth Times and Naval Gazette (both 24 October), the Homeward Mail from India (26 October) and the Surrey Advertiser (27 October, p.8) print the death on 19 October 1883, at his residence, Milford Lodge, Twickenham, of Joseph William D\u2019Arcy, R.N., youngest son of the late Lieutenant-Colonel D\u2019Arcy, R.A. \u00b7 two of them add \u201cBorn Jan. 5th, 1841\u201d, the birth date this page prints; the notices put the death in 1883 at Twickenham, where this page\u2019s Died row prints 1882 at Brentwood; read in the search results\u2019 text snippets, not at the page images", "record \u00b7 London Evening Standard, 23 October 1883, p.1; Portsmouth Evening News and Portsmouth Times and Naval Gazette, 24 October 1883; Homeward Mail from India, 26 October 1883; Surrey Advertiser, 27 October 1883, p.8, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec("Joseph William D'Arcy", "NAMED AS ONE OF THREE EXECUTORS OF A WILL IN 1868, AND AS A DEFENDANT IN A CHANCERY CAUSE IN 1872 \u00b7 the Worcester Journal (1, 8 and 15 August 1868, p.1) and the Hampshire Advertiser (1 and 8 August 1868, p.1) print a notice to creditors in the matter of a will proved in 1868, the executors named being Anna Maria D\u2019Arcy, Joseph William D\u2019Arcy and George Jeremiah Stiles; the Worcester Journal of 1 February 1873 (p.1) prints a Court of Chancery notice in the cause of Emily Lucy Blanche D\u2019Arcy and another against Joseph William D\u2019Arcy, George Jeremiah Stiles and others (1872), calling on the creditors of Frank Hyde D\u2019Arcy, late of Lymington, Hampshire \u00b7 the 1873 notice, which names Joseph William and Stiles but not Anna Maria, is about Frank Hyde D\u2019Arcy\u2019s creditors, which ties these two to his estate; the 1868 notices as read give no name for the dead man, and none of them calls Joseph William his brother (the 1841 census household does); read in the search results\u2019 text snippets, not at the page images", "record \u00b7 Worcester Journal, 1, 8 and 15 August 1868 and 1 February 1873, p.1; Hampshire Advertiser, 1 and 8 August 1868, p.1, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec("Frank Hyde D'Arcy", "HIS EXECUTORS AND CREDITORS, IN NEWSPAPER NOTICES OF 1868 AND 1873 \u00b7 five notices to creditors in the Worcester Journal and the Hampshire Advertiser (1 to 15 August 1868, p.1) name the executors of a will proved in 1868 as Anna Maria D\u2019Arcy, Joseph William D\u2019Arcy and George Jeremiah Stiles, and a Court of Chancery notice in the Worcester Journal of 1 February 1873 (p.1) calls the creditors of Frank Hyde D\u2019Arcy, late of Lymington, Hampshire, in the cause of Emily Lucy Blanche D\u2019Arcy and another against Joseph William D\u2019Arcy and Stiles \u00b7 the Anna Maria of the executors is the name of the wife this page gives him (married 1863); the notices do not say so, nor how Emily Lucy Blanche is related; read in the search results\u2019 text snippets, not at the page images", "record \u00b7 Worcester Journal, 1, 8 and 15 August 1868 and 1 February 1873, p.1; Hampshire Advertiser, 1 and 8 August 1868, p.1, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec('Henry Atkinson', "A MARRIAGE NOTICE, AUGUST 1898 \u00b7 the Somerton column of Pulman\u2019s Weekly News and Advertiser of 9 August 1898 (page 7) reports the wedding of Mr. Henry Atkinson, of Broad Street, Somerton, to Miss A. M. Smith, of Stamford Brook Road, solemnised at Stamford Brook \u00b7 Broad Street, Somerton, is the address of his censuses of 1871 and 1881, and the 1901 census gives his wife as Annie M., 44, born at St Albans, with the first wife Grace Ann in the censuses to 1891; the OCR of the snippet is garbled in the church\u2019s name; read in the search result\u2019s text snippet, not at the page image", "record \u00b7 Pulman\u2019s Weekly News and Advertiser, 9 August 1898, p.7, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec('Henry Atkinson', "TWIN INFANTS BURIED AT SOMERTON, APRIL 1875 \u00b7 the Somerton column of the Western Gazette of 7 May 1875 (page 7) says that on the Friday before, the male twin infants of Mr. Henry Atkinson, of this town, were interred, the Rev. J. James, of Long Sutton, officiating, with a large number of the inhabitants present \u00b7 the notice names no wife and no street, and the twins are in no census of this page; the match to this Henry rests on Somerton and the name, and on his standing in the town (the Somerton papers name a Mr. Henry Atkinson as a society\u2019s officer, 1879 to 1891); read in the search result\u2019s text snippet, not at the page image", "record \u00b7 Western Gazette, 7 May 1875, p.7, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec('Gregory Haines Atwell', "HIS WEDDING OF 10 OCTOBER 1868, IN TWO MORE PAPERS \u00b7 the Kentish Mercury and the South London Chronicle (both 17 October 1868) report that on the 10th, at the parish church, Lewisham, by the Rev. J. L. Macdonald, Gregory Haines Atwell, Esq., surgeon, of Altrincham, Cheshire, married Elizabeth Louisa, only daughter of John Fitzgerald Booth, Esq., of Eastdown Park \u00b7 they give the day, 10 October, that the London Evening Standard notice already on this page does not; read in the search results\u2019 text snippets, not at the page images", "record \u00b7 Kentish Mercury, 17 October 1868, p.8; South London Chronicle, 17 October 1868, p.7, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec('Gregory Haines Atwell', "HIS DEATH AT STOKE, DEVONPORT, MAY 1887, AND HIS WIDOW\u2019S REMARRIAGE \u00b7 the Northwich Guardian of 14 May 1887 (page 5) and the Manchester Courier of 16 May 1887 (page 8) print the death at Stoke, Devonport, on the 10th of May, of Gregory Haines Atwell, L.R.C.P., late of Altrincham, surgeon (the OCR of the house number and street is garbled in both) \u00b7 two papers of July 1889 (Home News for India, China and the Colonies, 12 July; a Sussex weekly, 16 July) report that on 11 July 1889 at the parish church, Swindon, Colonel C. J. Ellis, late Royal Marine Light Infantry, married Elizabeth Louisa, widow of Gregory Haines Atwell, L.R.C.P., of Altrincham \u00b7 so the wife of the 1868 notices lived to remarry; read in the search results\u2019 text snippets, not at the page images", "record \u00b7 Northwich Guardian, 14 May 1887, p.5; Manchester Courier, 16 May 1887, p.8; Home News for India, China and the Colonies, 12 July 1889; Horsham, Petworth and Midhurst weekly, 16 July 1889, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec('James Buckley Falcon Atwell', "HIS DEATH NOTICE, DECEMBER 1860 \u00b7 the Exeter and Plymouth Gazette of 14 December 1860 prints, among the deaths, Atwell, Dec. 9, at Lympstone, James Buckley Falconer Atwell, Esq., surgeon, aged 27 \u00b7 this page prints his death as 6 December 1860 and his birth as 1832, and the notice\u2019s \u201cDec. 9\u201d reads as the date of the death or of the notice\u2019s dispatch, not clearly either; the surgeon\u2019s age of 27 fits a birth about 1833; the name is spelt Falconer in it; read in the search result\u2019s text snippet, not at the page image", "record \u00b7 Exeter and Plymouth Gazette, 14 December 1860, via Findmypast British and Irish Newspapers", "https://www.findmypast.com/")
rec('Rachel le Mesurier', "A BURIAL AT THE TOWN CHURCH SEVEN DAYS AFTER HER LAST CHILD\u2019S BAPTISM, 1790 \u00b7 the St Peter Port Town Church burial register has Rachel Le Mesurier buried on 26 September 1790 (page 157); the baptism register has Jean Ludlam, son of Jean Pierre Ludlam and Rachel le Mesurier, baptised there on 19 September 1790 (page 181), the same day as his birth \u00b7 the burial index names no husband and no age, so it is not stated that she is this Rachel; the week between the two entries makes it likely, and she is not marked here as dead on that ground \u00b7 the index holds other Rachel le Mesuriers buried in other parishes (St Pierre du Bois and St Saviour in 1747, Castel in 1792 and 1832), which this entry is kept apart from; read in the index transcripts, not at the register images", "record \u00b7 Bailiwick of Guernsey, Parish Burials and Parish Baptisms (FindMyPast; La Soci\u00e9t\u00e9 Guernesiaise transcripts of the St Peter Port Town Church registers, Priaulx Library)", "https://www.findmypast.com/")
rec('Ann Peevers', "HER MARRIAGE, 16 AUGUST 1763, AT ST JOHN\u2019S, LIMERICK \u00b7 the ffolliott transcript of the St John\u2019s register has Anne Peevers marrying Robbert Kent on 16 August 1763, and it is the only Peevers marriage in the Limerick indexes \u00b7 William Kent\u2019s baptism of 19 June 1767 at the same church names a father Robert, and the tree gives William a mother Ann Peevers \u00b7 the index gives no age, parents or place of origin for either, and no baptism of Anne Peevers or of Robert Kent was found in the Limerick indexes (Peevers in any year; Kent for 1732 to 1748); read in the index transcript, not at the register image", "record \u00b7 Irish Parish Register Marriages, Ffolliott Collection (Findmypast; Limerick, St John, register of baptisms, marriages and burials, 1697-1837)", "https://www.findmypast.com/")
rec('William Kent', "HIS BAPTISM, 19 JUNE 1767, AT ST JOHN\u2019S, LIMERICK \u00b7 the ffolliott transcript has William, son of Robert Kent, baptised on 19 June 1767 at St John\u2019s, Limerick; it names no mother \u00b7 the father\u2019s name and the year agree with the tree\u2019s Robert Kent and his son William of 1767, and with the marriage of Anne Peevers and Robbert Kent there in 1763; read in the index transcript, not at the register image", "record \u00b7 Irish Parish Register Baptisms and Confirmations, Ffolliott Collection (Findmypast; Limerick, St John, register of baptisms, marriages and burials, 1697-1837)", "https://www.findmypast.com/")
rec('William Kent', "HIS MARRIAGE TO MARY BOWEN, 11 JANUARY 1799, AT ST JOHN\u2019S, LIMERICK \u00b7 the ffolliott transcript has Mary Bowen (bride) and William Kent marrying on 11 January 1799 at St John\u2019s, Limerick, and the Ireland Marriages 1619-1898 index repeats it \u00b7 the index gives no age or parents for either; read in the index transcript, not at the register image", "record \u00b7 Irish Parish Register Marriages, Ffolliott Collection (Findmypast; Limerick, St John, register of baptisms, marriages and burials, 1697-1837)", "https://www.findmypast.com/")
rec('Mary Bowen', "HER MARRIAGE TO WILLIAM KENT, 11 JANUARY 1799, AT ST JOHN\u2019S, LIMERICK \u00b7 the ffolliott transcript of the St John\u2019s register has Mary Bowen, bride, and William Kent marrying on 11 January 1799 \u00b7 the index gives no age, parents or place of origin, and no Bowen baptism of 1764 to 1776 was found in the Limerick indexes, so her parents are not named by any record read here; read in the index transcript, not at the register image", "record \u00b7 Irish Parish Register Marriages, Ffolliott Collection (Findmypast; Limerick, St John, register of baptisms, marriages and burials, 1697-1837)", "https://www.findmypast.com/")
rec('Ellen Gillard', "HER MARRIAGE IN BOYD\u2019S INDEX, 1776, AT ALLER, SOMERSET \u00b7 Boyd\u2019s Marriage Index has Eln Gillard and Aron Rositer marrying at Aller in 1776, which reads as Ellen Gillard and Aaron Rossiter \u00b7 the index gives the year only, where the tree has 10 April 1776, and names no parents; read in the index transcript, not at the register image", "record \u00b7 England, Boyd\u2019s Marriage Indexes, 1538-1850 (Findmypast; Society of Genealogists)", "https://www.findmypast.com/")
rec('Aaron Rossiter', "HIS MARRIAGE IN BOYD\u2019S INDEX, 1776, AT ALLER, SOMERSET \u00b7 Boyd\u2019s Marriage Index has Aron Rositer and Eln Gillard marrying at Aller in 1776, which reads as Aaron Rossiter and Ellen Gillard \u00b7 the index gives the year only, where the tree has 10 April 1776; read in the index transcript, not at the register image", "record \u00b7 England, Boyd\u2019s Marriage Indexes, 1538-1850 (Findmypast; Society of Genealogists)", "https://www.findmypast.com/")
rec('Maria "Beacham" Beecham', "HER MARRIAGE TO JAMES ROSSITER AT CLIFTON, 1817, INDEXED AS BEACHAM \u00b7 the England Marriages 1538-1973 index has James Rossiter and Maria Beacham marrying at Clifton, Gloucestershire, in 1817, spelling her name Beacham as this page does in quotation marks; the index gives the year only, where the tree has 18 May 1817 at St Andrew\u2019s, Clifton \u00b7 no baptism of a Maria Beacham or Beecham of 1792 was found in the Somerset, Bristol or Gloucestershire indexes, so her parents are not named by any record read here; read in the index transcript, not at the register image", "record \u00b7 England Marriages 1538-1973 (Findmypast; index \u00a9 IRI, used by permission of FamilySearch)", "https://www.findmypast.com/")
rec('Mary Blackbourne', "HER BAPTISM, 18 SEPTEMBER 1748, AT MADELEY \u00b7 the England Births and Baptisms index has Mary, daughter of Samuel Blackbourne, baptised at Madeley, Staffordshire, on 18 September 1748; the mother is not named \u00b7 the date, place and father agree with this page\u2019s birth of 18 September 1748 and its father Samuel Blackbourne; read in the index transcript, not at the register image", "record \u00b7 England Births and Baptisms 1538-1975 (Findmypast; index \u00a9 IRI, used by permission of FamilySearch)", "https://www.findmypast.com/")
rec('Mary Blackbourne', "HER MARRIAGE TO WILLIAM SNEYD, 27 MARCH 1769, AT MADELEY \u00b7 the England Marriages 1538-1973 index and the Staffordshire Marriages and Banns index have Mary Blackbourne and William Sneyd marrying at Madeley (All Saints) on 27 March 1769; the index gives no ages or residences \u00b7 read in the index transcripts, not at the register image", "record \u00b7 England Marriages 1538-1973 (Findmypast; index \u00a9 IRI, used by permission of FamilySearch); Staffordshire Marriages and Banns (Findmypast)", "https://www.findmypast.com/")
rec('Margaret Dunning', "A MARRIAGE TO A WILLIAM SNEYD, 17 APRIL 1734, WHERE THE TREE HAS A RALPH \u00b7 the Staffordshire Marriages and Banns index (archive reference D3251/1/5) has Margaret Dunning, of Madely, marrying William Sneyd, of Madely, on 17 April 1734 at St Giles, Newcastle-under-Lyme \u00b7 this page gives her husband as Ralph Sneyd, born 10 December 1723, who would have been ten at the date; a William Sneyd of Madeley marrying her in 1734 would fit as the father of the William Sneyd born at Madeley in 1746 whom this page lists as her son, but no baptism of him in 1744 to 1748 appears in the Madeley index and no record read here joins them; read in the index transcript, not at the register image; this page and Ralph Sneyd\u2019s are NOT changed", "record \u00b7 Staffordshire Marriages and Banns (Findmypast; transcriptions \u00a9 Findmypast)", "https://www.findmypast.com/")
rec('William Matson', "A MARRIAGE TO MARY ABBOTT, 1860, IN THE CASTLEBLAYNEY DISTRICT \u00b7 the Irish Marriages 1845-1958 index has William Matson and Mary Abbott (the index\u2019s spelling) in the Castleblayney registration district, County Monaghan, in 1860 (volume 3, page 359) \u00b7 the index gives no day, age, parents or townland; it falls two years before the birth at Cornacrieve of Catherine Jane Matson on this archive\u2019s pages, and a William Matson also married at Letterkenny in 1854, who is not counted \u00b7 read in the index transcript, not at the register", "record \u00b7 Irish Marriages 1845-1958 (Findmypast; index \u00a9 FamilySearch)", "https://www.findmypast.com/")
rec('Mary Abbot', "A MARRIAGE TO WILLIAM MATSON, 1860, IN THE CASTLEBLAYNEY DISTRICT \u00b7 the Irish Marriages 1845-1958 index has Mary Abbott (the index\u2019s spelling) and William Matson in the Castleblayney registration district, County Monaghan, in 1860 (volume 3, page 359) \u00b7 the index gives no day, age, parents or townland, so her own parents are not named by any record read here; read in the index transcript, not at the register", "record \u00b7 Irish Marriages 1845-1958 (Findmypast; index \u00a9 FamilySearch)", "https://www.findmypast.com/")
rec('John Wright', "A MARRIAGE TO AGNES SCOTT, 12 MARCH 1858, AT DOUGLAS, LANARKSHIRE \u00b7 the Scotland Modern and Civil Marriages 1855-2019 index has John Wright and Agnes Scott marrying at Douglas, Lanark, on 12 March 1858; the index gives no ages or parents \u00b7 it falls four years before the birth at Douglas of Sarah Wright on this archive\u2019s pages; read in the index transcript, not at the register", "record \u00b7 Scotland, Modern and Civil Marriages 1855-2019 (Findmypast; index \u00a9 IRI, used by permission of FamilySearch)", "https://www.findmypast.com/")
rec('Agnes Isabel Scott?', "A MARRIAGE TO JOHN WRIGHT, 12 MARCH 1858, AT DOUGLAS, LANARKSHIRE \u00b7 the Scotland Modern and Civil Marriages 1855-2019 index has Agnes Scott and John Wright marrying at Douglas, Lanark, on 12 March 1858; it gives her as Agnes only, with no middle name, age or parents, so Isabel and her parents are not supported by any record read here; read in the index transcript, not at the register", "record \u00b7 Scotland, Modern and Civil Marriages 1855-2019 (Findmypast; index \u00a9 IRI, used by permission of FamilySearch)", "https://www.findmypast.com/")
rec('Richard Atkinson', "HIS MARRIAGE TO MARY LOVE, 14 MAY 1750, IN THE LIMERICK MARRIAGE INDEX \u00b7 the ffolliott marriage index (Diocese of Limerick, 1600 to 1845) has Richard Atkinson, groom, and Mary Love marrying on 14 May 1750; it names no parish, age or parents \u00b7 it is read as the tree\u2019s Richard of 1725 and the mother of the Richard of 1765, because the names fit, the groom would have been about twenty-five, and it is the only Atkinson and Love marriage in the Limerick indexes; read in the index transcript, not at the register image", "record \u00b7 Irish Parish Register Marriages, Ffolliott Collection (Findmypast; Diocese of Limerick, marriage index 1600-1845)", "https://www.findmypast.com/")
rec('Mary Love', "HER MARRIAGE TO RICHARD ATKINSON, 14 MAY 1750, IN THE LIMERICK MARRIAGE INDEX \u00b7 the ffolliott marriage index (Diocese of Limerick, 1600 to 1845) has Mary Love, bride, and Richard Atkinson marrying on 14 May 1750; it names no parish, age or parents, so her own parents are not named by any record read here; it is the only Atkinson and Love marriage in the Limerick indexes; read in the index transcript, not at the register image", "record \u00b7 Irish Parish Register Marriages, Ffolliott Collection (Findmypast; Diocese of Limerick, marriage index 1600-1845)", "https://www.findmypast.com/")
rec('Francis Murdoch', "HIS MARRIAGE TO MARION WATT, BANNS 6 MAY 1854 AND MARRIAGE 26 MAY 1854, AT MAUCHLEY \u00b7 the Findmypast index of the Mauchline register (OPR 604/4, page 338) has Francis Murdoch, residing at Mauchline, and Marion Watt, residing at Strathaven, with banns on 6 May 1854 and the marriage on 26 May 1854 \u00b7 this page\u2019s date of 6 May 1854 is therefore the date of the banns in this index, and the marriage itself 26 May; the place the FamilySearch index gave, Avondale, is where Strathaven stands, and this index puts the entry in the Mauchline register, where he lived \u00b7 the index gives no ages or parents; read in the index transcript, not at the register", "record \u00b7 Scotland, Parish Marriages & Banns 1561-1893 (Findmypast; Mauchline, Ayrshire, parish register OPR 604/4, page 338)", "https://www.findmypast.com/")
rec('Marion Watt', "HER MARRIAGE TO FRANCIS MURDOCH, BANNS 6 MAY 1854 AND MARRIAGE 26 MAY 1854, AT MAUCHLINE \u00b7 the Findmypast index of the Mauchline register (OPR 604/4, page 338) has Marion Watt, residing at Strathaven, and Francis Murdoch, residing at Mauchline, with banns on 6 May 1854 and the marriage on 26 May 1854; the index gives no ages or parents \u00b7 read in the index transcript, not at the register", "record \u00b7 Scotland, Parish Marriages & Banns 1561-1893 (Findmypast; Mauchline, Ayrshire, parish register OPR 604/4, page 338)", "https://www.findmypast.com/")
rec('Marion Watt', "A MARION MURDOCH BORN AT STRATHAVEN IN 1861, AGED 28, AT FORT STREET, AYR \u00b7 the 1861 census index has Marion Murdoch, wife, aged 28, born at Strathaven, Lanarkshire, living in Fort Street, Ayr, and recorded as a labourer\u2019s wife \u00b7 she fits the Marion Watt who lived at Strathaven in 1854 and married a labourer, but the transcript does not show her husband, so she is not counted as this woman; if she is, she was born about 1833, not in 1840 as this page has it, and was about twenty-one at the marriage \u00b7 read in the index transcript, not at the census page", "record \u00b7 1861 England, Wales & Scotland Census (Findmypast; Ayr, Ayrshire, Fort Street)", "https://www.findmypast.com/")
rec("George Pitt D'Arcy", "THE DEATH NOTICE IN THREE IRISH PAPERS AND A SCOTTISH ONE, DECEMBER 1849 \u00b7 the Dublin Evening Mail of 12 December (p.3) and the Dublin Evening Packet and Correspondent of 11 December print the Parramatta notice at 67 with a line on his service, calling him a brave and gallant soldier who served in the West Indies, the Mediterranean and through the Peninsular War; the Cork Examiner of 17 December (p.2) prints a similar service notice mentioning a medal, though its text is too broken to read further; the Montrose Review of 14 December (p.7) prints the short notice only \u00b7 these add the Irish papers\u2019 fuller wording to the London notices recorded above, and none gives a place of burial or a cause; read in the OCR text of the British Newspaper Archive, not at the page", "record \u00b7 Dublin Evening Mail 12 Dec 1849 p.3; Dublin Evening Packet and Correspondent 11 Dec 1849; Cork Examiner 17 Dec 1849 p.2; Montrose Review 14 Dec 1849 p.7 (British Newspaper Archive, via Findmypast; the OCR text)", "https://www.findmypast.com/search-newspapers")
rec("Catherine Margaret Mulcahy", "BAPTISED 9 JULY 1812 AT ST FINBARR'S (SOUTH), CORK CITY \u00b7 written Catharine, father Thomas Mulcahy, mother Ellen Regan \u00b7 the parents match the pair her death registration names, the year and the city match her page, so the entry is taken to be hers; the same register has an Eliza baptised on 4 September 1813 to a Thomas Mulcahy and an Ellen Roche, a different mother, so that child is not counted here", "record \u00b7 Ireland Roman Catholic Parish Baptisms (National Library of Ireland register, via Findmypast; an index transcript, the register not seen)", "https://www.findmypast.com/")
rec("Thomas Mulcahy", "NAMED AS FATHER IN THE BAPTISM OF CATHARINE MULCAHY, 9 JULY 1812, AT ST FINBARR'S (SOUTH), CORK CITY \u00b7 the mother is Ellen Regan, as the daughter's death registration has it \u00b7 the index gives no occupation, age or address, and the father's own birth year of 1780 is not tested by it", "record \u00b7 Ireland Roman Catholic Parish Baptisms (National Library of Ireland register, via Findmypast; an index transcript, the register not seen)", "https://www.findmypast.com/")
rec("Ellen Regan", "NAMED AS MOTHER IN THE BAPTISM OF CATHARINE MULCAHY, 9 JULY 1812, AT ST FINBARR'S (SOUTH), CORK CITY \u00b7 written Ellen, mother's surname Regan, wife of Thomas Mulcahy \u00b7 the index gives her no age or address", "record \u00b7 Ireland Roman Catholic Parish Baptisms (National Library of Ireland register, via Findmypast; an index transcript, the register not seen)", "https://www.findmypast.com/")
rec("Francis Murdoch", "THE 1861 CENSUS AT FORT STREET, AYR, THE HEAD, 27 \u00b7 LABOURER, born Sorn, Ayrshire, married, with his wife Marion (28, born Strathaven, Lanarkshire) and their son William (4, born St Quivox) and daughter Marion F (2, born Ayr) \u00b7 schedule 11, enumeration district 13 \u00b7 the wife, the son born at St Quivox in 1856 and the daughter born at Ayr in 1859 (each read on their own pages) settle the household as the tree's; the census gives his age as 27 (about 1834) and his birth place as Sorn, where the tree has about 1824 and 'of St Quivox', and the two are not reconciled here; a Francis Murdoch of Sorn born about 1828 is in the 1851 census as the son of a carrier of the same name (see the research log), which fits the birth place and the trade but is not joined to him here", "record \u00b7 1861 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Marion Watt", "THE 1861 CENSUS AT FORT STREET, AYR, AS MARION MURDOCH, 28 \u00b7 a labourer's wife, born Strathaven, Lanarkshire, wife of Francis Murdoch (27, labourer, born Sorn), with their son William (4) and daughter Marion F (2) \u00b7 the birth place agrees with the Strathaven the tree gives for the marriage (indexed at Avondale, the parish in which Strathaven stands); the age of 28 (about 1833) agrees with the doubt this page already holds about the tree's 1840 and not with it", "record \u00b7 1861 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("William Murdoch", "THE 1861 CENSUS AT FORT STREET, AYR, THE SON, 4 \u00b7 born St Quivox, Ayrshire, in the household of Francis Murdoch (27, labourer, born Sorn) and Marion (28, born Strathaven), with his sister Marion F (2, born Ayr) \u00b7 the birth place agrees with his birth at St Quivox in 1856, and an age of 4 at the census agrees with a birth in October 1856", "record \u00b7 1861 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Marion Fleming Murdoch", "THE 1861 CENSUS AT FORT STREET, AYR, THE DAUGHTER, WRITTEN MARION F, 2 \u00b7 born Ayr, in the household of Francis Murdoch (27, labourer, born Sorn) and Marion (28, born Strathaven), with her brother William (4, born St Quivox) \u00b7 the birth place and age agree with her birth at Ayr in 1859; the census abbreviates the middle name to F", "record \u00b7 1861 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Rose Cole", "MARRIED RICHARD ATKINSON, 18 AUGUST 1791, DIOCESE OF LIMERICK \u00b7 she is the bride; the index gives no parish, no age and no parents for either, so the match rests on the two names and the diocese, and the tree's Richard of 1765 and Rose of about 1771 fit it \u00b7 the same index lists a Rose Cole of Dublin born 1738, who is a different woman", "record \u00b7 Irish Parish Register Marriages, Ffolliott Collection (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Richard Atkinson", "MARRIED ROSE COLE, 18 AUGUST 1791, DIOCESE OF LIMERICK \u00b7 the groom; the index gives no parish, no age and no parents for either, so the match rests on the two names and the diocese, and the tree's Richard of 1765 and Rose of about 1771 fit it", "record \u00b7 Irish Parish Register Marriages, Ffolliott Collection (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Lydia Lyon", "BAPTISED 3 MARCH 1683 AT DRAYTON IN HALES (Market Drayton), SHROPSHIRE \u00b7 father Richard (written Richardi); no mother is named in the index \u00b7 the date is the one her page gives, and the register reference is P97/A/1/2, page 91", "record \u00b7 Shropshire Baptisms (via FindMyPast; a transcript, the register not seen)", "https://www.findmypast.com/")
rec("Elizabeth Creech", "BURIED 5 JANUARY 1844 AT BALLYMODAN (Bandon), COUNTY CORK \u00b7 the index gives no age, no husband and no parents, so the match rests on the name and the parish; she is taken to be the mother of the Ballymodan baptisms on this family's pages, and her page gives no death", "record \u00b7 Irish Parish Register Burials, Ffolliott Collection (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Ann Kent", "BAPTISED 30 AUGUST 1805 AT ST MUNCHIN, LIMERICK \u00b7 father William, mother Mary \u00b7 the parents are the ones her page names (William Kent and Mary Bowen), so the record is taken to be hers; her parents married at St John's, Limerick, in 1799, and the same index holds a second entry, 30 September 1805, in the same parish with the same parents (a repeat or a second child; not decided here)", "record \u00b7 Irish Parish Register Baptisms & Confirmations, Ffolliott Collection (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Dinah Sneyd", "BAPTISED 21 FEBRUARY 1772 AT MADELEY ALL SAINTS, STAFFORDSHIRE \u00b7 father William; the surname is transcribed \u201cSneyd Junior\u201d; no mother is named in the index \u00b7 the date is the one her page gives, and the register reference is D3412/1/2; which William Sneyd of Madeley is her father is the question this archive has left open", "record \u00b7 Staffordshire Baptisms (via FindMyPast; a transcript, the register not seen)", "https://www.findmypast.com/")
rec("Theodosia Sneyd", "BAPTISED 29 DECEMBER 1773 AT MADELEY ALL SAINTS, STAFFORDSHIRE \u00b7 father William; no mother is named in the index \u00b7 register D3412/1/2; which William Sneyd of Madeley is her father is the question this archive has left open", "record \u00b7 Staffordshire Baptisms (via FindMyPast; a transcript, the register not seen)", "https://www.findmypast.com/")
rec("Sarah Sneyd", "BAPTISED 3 NOVEMBER 1776 AT MADELEY ALL SAINTS, STAFFORDSHIRE \u00b7 father William; no mother is named in the index \u00b7 register D3412/1/3; which William Sneyd of Madeley is her father is the question this archive has left open", "record \u00b7 Staffordshire Baptisms (via FindMyPast; a transcript, the register not seen)", "https://www.findmypast.com/")
rec("William Creech", "BAPTISED 6 JUNE 1832 AT BALLYMODAN (Bandon), COUNTY CORK \u00b7 father Samuel, mother Elizabeth \u00b7 the date and the parents are the ones his page gives", "record \u00b7 Irish Parish Register Baptisms & Confirmations, Ffolliott Collection (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Joseph Atwell", "A BAPTISM OF A JOSEPH ATWELL, 19 OCTOBER 1784, AT TEDDINGTON, MIDDLESEX \u00b7 son of Joseph and Catherine \u00b7 the same name and the same place as this page, but three years before the 1787 it prints, and the index gives no mother's surname, so it is a candidate and is not taken as his baptism", "record \u00b7 Middlesex Baptisms (via FindMyPast; a transcript, the register not seen)", "https://www.findmypast.com/")
rec("Joseph Atwell", "THE 1851 CENSUS AT WILMINGTON SQUARE, CLERKENWELL, THE HEAD, 64 \u00b7 principal accountant in the Inland Revenue (Excise), born Teddington, Middlesex, married, with his wife Elizabeth (58, born Putney, Surrey), sons William Q (25), J B Falar (17) and Gregory H (14) and two house servants \u00b7 HO107/1517, folio 215, page 10, schedule 28 \u00b7 the birth place is this page's Teddington and the age gives 1787, so it is the man the page describes; the Teddington baptism of 1784 is three years earlier and stays a candidate", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Elizabeth Atwell", "THE 1851 CENSUS AT WILMINGTON SQUARE, CLERKENWELL, THE WIFE, 58 \u00b7 born Putney, Surrey (about 1793, where this page has about 1797), married to Joseph Atwell, a principal accountant in the Inland Revenue, with their sons William Q, J B Falar and Gregory H \u00b7 HO107/1517, folio 215, schedule 28", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("William Atwell", "THE 1851 CENSUS AT WILMINGTON SQUARE, CLERKENWELL, THE SON, 25 \u00b7 written William Q Aswell, unmarried, born in Ireland as the transcript has it (this page has Middlesex), in the household of Joseph Atwell, a principal accountant in the Inland Revenue, and his wife Elizabeth \u00b7 HO107/1517, folio 215, schedule 28", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("James Buckley Falcon Atwell", "THE 1851 CENSUS AT WILMINGTON SQUARE, CLERKENWELL, THE SON, 17 \u00b7 written J B Falar Atwell, unmarried, born Lambeth, Surrey (about 1834, where this page has Devonshire and 1832), in the household of Joseph Atwell and his wife Elizabeth \u00b7 the initials and the Atwell parents agree with this page and the birth place and year do not, so the match rests on the household \u00b7 HO107/1517, folio 215, schedule 28", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Gregory Haines Atwell", "THE 1851 CENSUS AT WILMINGTON SQUARE, CLERKENWELL, THE SON, 14 \u00b7 written Gregory H Aswell, unmarried, born Lambeth, Surrey (about 1837; Kennington, where this page has him, is in Lambeth), in the household of Joseph Atwell and his wife Elizabeth \u00b7 HO107/1517, folio 215, schedule 28", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("James Buckley Falcon Atwell", "BAPTISED 19 MARCH 1834 AT KENNINGTON, SURREY, AS JAMES BUCKLEY FALCONER ATWELL \u00b7 father Joseph, mother Elizabeth \u00b7 the parents and the middle names agree with this page; the year and place do not (this page has 1832 and Devonshire), and with the 1851 census age of 17 at Lambeth they make 1834 at Kennington the likelier birth; the 1841 census gives James as 7 in the same household", "record \u00b7 England Births & Baptisms 1538-1975 (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Joseph Atwell", "THE 1841 CENSUS AT WILMINGTON SQUARE, CLERKENWELL, THE HEAD, 55 \u00b7 born in Middlesex, no occupation given in the transcript, with his wife Elizabeth (45), Elizabeth Cath (20), John (15), William (15), James (7), Gregory (4) and two servants, at Wilmington Square, the street of the 1851 household \u00b7 HO107/659, book 8, folio 7, page 7, schedule 1290 \u00b7 adult ages in this census were usually rounded down to a multiple of five, so the age gives a birth about 1781 to 1786 where the 1851 return gives 1786 or 1787; it does not settle the Teddington baptism of 1784", "record \u00b7 1841 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Elizabeth Atwell", "THE 1841 CENSUS AT WILMINGTON SQUARE, CLERKENWELL, THE WIFE, 45 \u00b7 birth place not given, in the household of Joseph Atwell with their children Elizabeth Cath, John, William, James and Gregory \u00b7 HO107/659, book 8, folio 7, page 7, schedule 1290 \u00b7 a rounded adult age, so a birth about 1791 to 1796, where this page has about 1797", "record \u00b7 1841 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("William Atwell", "THE 1841 CENSUS AT WILMINGTON SQUARE, CLERKENWELL, A SON, 15 \u00b7 birth place not given, in the household of Joseph and Elizabeth Atwell; a John, also 15, is in the same household \u00b7 HO107/659, book 8, folio 7, page 7, schedule 1290 \u00b7 the age gives 1826, which agrees with this page", "record \u00b7 1841 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("James Buckley Falcon Atwell", "THE 1841 CENSUS AT WILMINGTON SQUARE, CLERKENWELL, A SON, 7 \u00b7 written James Atwell, birth place not given, in the household of Joseph and Elizabeth Atwell \u00b7 HO107/659, book 8, folio 7, page 7, schedule 1290 \u00b7 the age gives about 1834, which agrees with the baptism of 19 March 1834 at Kennington and not with the 1832 this page has", "record \u00b7 1841 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Gregory Haines Atwell", "THE 1841 CENSUS AT WILMINGTON SQUARE, CLERKENWELL, A SON, 4 \u00b7 written Gregory Atwell, birth place not given, in the household of Joseph and Elizabeth Atwell \u00b7 HO107/659, book 8, folio 7, page 7, schedule 1290 \u00b7 the age gives about 1837, which agrees with this page", "record \u00b7 1841 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("James Buckley Falcon Atwell", "MARRIED 15 SEPTEMBER 1859 AT WRECCLESHAM, ST PETER, SURREY, BY LICENCE, TO HARRIETT ANDREWS \u00b7 written James Buckley Falcone Atwell, a surgeon, bachelor, 27, his father Joseph Atwell, gentleman; she a spinster of 19, her father Frederick Andrews (his calling transcribed as shop planter); witnesses Frederick, Catherine and Samuel Andrews \u00b7 Surrey History Centre WREC/2/1, page 58 \u00b7 the father, the surgeon's calling and the middle names agree with this page and with the death notice of December 1860 (\u201cEsq., surgeon\u201d); the age of 27 gives 1832, which agrees with this page's year but not with the baptism of 1834 or the 1841 census age of 7; index entries of the same year at Farnham and Haslemere were not opened", "record \u00b7 Surrey Marriages (via FindMyPast; a transcript of the parish register entry)", "https://www.findmypast.com/")
rec("James Rossiter", "THE 1881 CENSUS AT ARCHGROVE, LONG ASHTON, THE HEAD, 87 \u00b7 a widower, formerly a gardener, born Aller, Somerset, with his daughter Sarah Stephens (60, a widowed laundress born Long Ashton) and two boarders \u00b7 RG11/2459, folio 44, page 7, schedule 300 \u00b7 the age gives 1794 and the birth place is this page's Aller, so it is the man the page describes", "record \u00b7 1881 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("James Rossiter", "THE 1851 CENSUS AT ARCH GROVE COTTAGES, LONG ASHTON, THE HEAD, 57 \u00b7 a quarrier, born Aller, Somerset, married, with his wife Maria (59, born Long Ashton), their daughters Ann Waterson (29, married, a laundress), Matilda (20) and Emma (15, a laundress), their son James (17, a labourer) and a grandson Charles Waterman (6) \u00b7 HO107/1946, folio 44, page 3, schedule 10 \u00b7 the age gives 1794 and the birth place is this page's Aller", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("James Rossiter", "THE 1871 CENSUS AT ARCH GROVE, LONG ASHTON, THE HEAD, 77 \u00b7 written as a ruarry man (a quarryman), born Aller, Somerset, with his wife Maria (78) alone in the household \u00b7 RG10/2511, folio 44, page 8, schedule 47 \u00b7 the age gives 1794, as this page has", "record \u00b7 1871 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec('Maria "Beacham" Beecham', "THE 1851 CENSUS AT ARCH GROVE COTTAGES, LONG ASHTON, THE WIFE, 59 \u00b7 born Long Ashton, Somerset (about 1792, as this page has), married to James Rossiter, a quarrier, with their daughters Ann, Matilda and Emma, son James and a grandson Charles Waterman \u00b7 HO107/1946, folio 44, page 3, schedule 10", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec('Maria "Beacham" Beecham', "THE 1871 CENSUS AT ARCH GROVE, LONG ASHTON, THE WIFE, 78 \u00b7 born at Ashton, Somerset, as transcribed (about 1793, where this page has 1792), with her husband James Rossiter, a quarryman, in a household of two \u00b7 RG10/2511, folio 44, page 8, schedule 47", "record \u00b7 1871 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("James Rossiter", "THE 1851 CENSUS AT ARCH GROVE COTTAGES, LONG ASHTON, A SON, 17 \u00b7 a labourer, unmarried, born Long Ashton, Somerset, in the household of James and Maria Rossiter \u00b7 HO107/1946, folio 44, page 3, schedule 10 \u00b7 the age gives about 1834", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Emma Rossiter", "THE 1851 CENSUS AT ARCH GROVE COTTAGES, LONG ASHTON, A DAUGHTER, 15 \u00b7 a laundress, unmarried, born Long Ashton, Somerset, in the household of James and Maria Rossiter \u00b7 HO107/1946, folio 44, page 3, schedule 10 \u00b7 the age gives about 1836, as this page has", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Francis Murdoch", "THE 1841 CENSUS AT STEPENDS, SORN, A CHILD, 6 \u00b7 written Francis Murdoch, born in Ayrshire, in the household of a Janet Murdoch (35, born Ayrshire) with Janet (8), James (3) and George (1) \u00b7 Stepends is the Stopends of the 1851 carrier Francis Murdoch \u00b7 a candidate, not proved: the age gives about 1835, the 1851 return has him born at Sorn and the 1861 and 1901 returns give Sorn and about 1834, and this page's year is earlier", "record \u00b7 1841 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Francis Murdoch", "THE 1851 CENSUS AT HIGH HOLLOWS, MAUCHLINE, A SERVANT, 16 \u00b7 a farm servant, unmarried, born Sorn, Ayrshire, in the household of the farmer Christopher Lindsay at High Hollows, Mauchline, the parish of the marriage of 1854 \u00b7 the age gives about 1835 and the birth place is the Sorn of the 1861 and 1901 returns, so he is probably this man", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Francis Murdoch", "THE 1901 CENSUS AT 4 ELMBANK STREET, AYR, THE HEAD, 67 \u00b7 retired, born Sorn, Ayrshire, married, with his wife Marion Watt (68, born Strathaven, Lanarkshire) and a granddaughter Janet M W W Fraser (6, born Ayr) \u00b7 the wife's name and birth place are those of the Fort Street household of 1861, so it is the same man; the age gives about 1834, as the 1861 return does, and not the earlier year this page has", "record \u00b7 1901 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Marion Watt", "THE 1901 CENSUS AT 4 ELMBANK STREET, AYR, THE WIFE, 68 \u00b7 born Strathaven, Lanarkshire (about 1833, where this page has 1840), married to Francis Murdoch, retired, born Sorn, with a granddaughter Janet M W W Fraser (6, born Ayr)", "record \u00b7 1901 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Samuel Sneyd", "MARRIED 22 OCTOBER 1809 AT AUDLEM, CHESHIRE, TO ELIZABETH OLIVER \u00b7 indexed as Samuel SNEEDE, the husband, and Elizabeth Oliver, with no ages, parents or residences \u00b7 the date and the place are those this page has; the earlier searches under Sneyd found nothing because the index spells the surname Sneede", "record \u00b7 Cheshire Diocese of Chester Parish Marriages (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Elizabeth Margaret Oliver", "MARRIED 22 OCTOBER 1809 AT AUDLEM, CHESHIRE, TO SAMUEL SNEEDE \u00b7 indexed as Elizabeth Oliver marrying Samuel Sneede, with no age, parents or residence \u00b7 the date and the place are those this page has, and the husband is this page's Samuel Sneyd under the spelling the index uses", "record \u00b7 Cheshire Diocese of Chester Parish Marriages (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Francis Murdoch", "THE 1891 CENSUS AT 6 ELMBANK ROAD, NEWTON ON AYR, THE HEAD, 57 \u00b7 a stevedore, born Sorn, Ayrshire, married, with his wife Marion (57, born Strathaven, Lanarkshire) and their daughters Marion F (25, born Ayr) and Janet W (21, born Ayr) \u00b7 the wife's name and birth place are those of the 1861 and 1901 returns, and his age gives about 1834, as they do", "record \u00b7 1891 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Marion Watt", "THE 1891 CENSUS AT 6 ELMBANK ROAD, NEWTON ON AYR, THE WIFE, 57 \u00b7 born Strathaven, Lanarkshire (about 1834, where this page has 1840), married to Francis Murdoch, a stevedore, born Sorn, with their daughters Marion F (25) and Janet W (21), both born Ayr", "record \u00b7 1891 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Francis Murdoch", "THE 1881 CENSUS AT 60 YORK STREET LANE, NEWTON ON AYR, THE HEAD, 47 \u00b7 written Frances Murdoch, a general labourer, born Sorn, Ayrshire, married, with his wife Marion Watt Murdoch (48, born Lanarkshire) and the children Marion (21, dressmaker), James (19, millwright), Frances (17, engineer (fitter)) and Janet (14, scholar), all born Ayr \u00b7 the wife's name and the children's birth place are those of the civil births and of the returns of 1861, 1891 and 1901, and his age gives about 1834, as they do; the Ayr Observer of 1881 prints a Francis Murdoch of 60 York Lane, Newton", "record \u00b7 1881 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Marion Watt", "THE 1881 CENSUS AT 60 YORK STREET LANE, NEWTON ON AYR, THE WIFE, 48 \u00b7 written Marion Watt Murdoch, born Lanarkshire (about 1833, where this page has 1840), married to Frances Murdoch (47, general labourer, born Sorn), with the children Marion (21), James (19), Frances (17) and Janet (14), all born Ayr", "record \u00b7 1881 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Marion Fleming Murdoch", "THE 1881 CENSUS AT 60 YORK STREET LANE, NEWTON ON AYR, THE DAUGHTER, WRITTEN MARION, 21 \u00b7 a dressmaker, unmarried, born Ayr, in the household of Frances Murdoch (47, general labourer, born Sorn) and Marion Watt Murdoch (48), with her brothers James (19) and Frances (17) and her sister Janet (14)", "record \u00b7 1881 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("James Murdoch", "THE 1881 CENSUS AT 60 YORK STREET LANE, NEWTON ON AYR, THE SON, 19 \u00b7 a millwright (written Milwright), unmarried, born Ayr, in the household of Frances Murdoch (47, general labourer, born Sorn) and Marion Watt Murdoch (48), with his sisters Marion (21) and Janet (14) and his brother Frances (17)", "record \u00b7 1881 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Francis Murdoch", "THE 1881 CENSUS AT 60 YORK STREET LANE, NEWTON ON AYR, A SON, WRITTEN FRANCES, 17 \u00b7 an engineer (fitter), unmarried, born Ayr, in the household of Frances Murdoch (47, general labourer, born Sorn) and Marion Watt Murdoch (48), with his sisters Marion (21) and Janet (14) and his brother James (19) \u00b7 the census spells the name Frances for father and son alike", "record \u00b7 1881 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Janet Murdoch", "THE 1881 CENSUS AT 60 YORK STREET LANE, NEWTON ON AYR, THE DAUGHTER, 14 \u00b7 a scholar, unmarried, born Ayr, in the household of Frances Murdoch (47, general labourer, born Sorn) and Marion Watt Murdoch (48), with her sister Marion (21) and her brothers James (19) and Frances (17)", "record \u00b7 1881 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("William Watt", "THE MARRIAGE OF WILLIAM WATT AND MARION FLEMING, 21 APRIL 1815, AT AVONDALE \u00b7 the Findmypast index of the Avondale register (OPR 221/2, item 2, page 199) has William Watt and Marion Fleming married there on 21 April 1815; Avondale is the parish in which Strathaven stands \u00b7 the index gives no ages, parents or residences and names no child, so it does not join the pair to the Marion Watt of Strathaven who married Francis Murdoch; the names are those this archive gives as her parents, and her daughter Marion Fleming Murdoch bears the middle name Fleming", "record \u00b7 Scotland, Parish Marriages & Banns 1561-1893 (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Marion Fleming", "THE MARRIAGE OF WILLIAM WATT AND MARION FLEMING, 21 APRIL 1815, AT AVONDALE \u00b7 the Findmypast index of the Avondale register (OPR 221/2, item 2, page 199) has William Watt and Marion Fleming married there on 21 April 1815; Avondale is the parish in which Strathaven stands \u00b7 the index gives no ages, parents or residences and names no child, so it does not join the pair to the Marion Watt of Strathaven who married Francis Murdoch; the names are those this archive gives as her parents, and her daughter Marion Fleming Murdoch bears the middle name Fleming", "record \u00b7 Scotland, Parish Marriages & Banns 1561-1893 (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Marion Fleming", "THE BURIAL OF MARION (FLEMING) WATT, 31 MAY 1851, AT AVONDALE \u00b7 the Lanarkshire Family History Society index notes her as the widow of William Watt, late weaver, North Town End; it gives no age and names no child \u00b7 it fits the Marion Fleming of the marriage of 1815 by her maiden name and her husband's, but no record read here names a daughter, so the pair are not yet joined to Marion Watt of Strathaven", "record \u00b7 Scotland, Parish Deaths & Burials 1564-2017 (Lanarkshire Family History Society, via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("William Watt", "A DAUGHTER, ANNE, BAPTISED 14 MARCH 1825 AT AVONDALE \u00b7 the Findmypast index of the Avondale register (OPR 221/4, page 175) has Anne, daughter of William Watt, weaver, and Marion Fleming, residing at Strowan; the index lists two older children under the same parents, John (1815) and Jean (1817), which were not opened \u00b7 the trade is that of the \u201clate weaver\u201d of the 1851 burial, which fits the couple of the marriage of 1815; none of these records names a Marion born about 1833, so they are not joined to Marion Watt of Strathaven", "record \u00b7 Scotland, Parish Births & Baptisms 1564-1929 (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Marion Fleming", "A DAUGHTER, ANNE, BAPTISED 14 MARCH 1825 AT AVONDALE \u00b7 the Findmypast index of the Avondale register (OPR 221/4, page 175) has Anne, daughter of William Watt, weaver, and Marion Fleming, residing at Strowan; the index lists two older children under the same parents, John (1815) and Jean (1817), which were not opened \u00b7 the trade is that of the \u201clate weaver\u201d of the 1851 burial, which fits the couple of the marriage of 1815; none of these records names a Marion born about 1833, so they are not joined to Marion Watt of Strathaven", "record \u00b7 Scotland, Parish Births & Baptisms 1564-1929 (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("William Watt", "TWO OLDER CHILDREN, JOHN (BORN 16 SEPTEMBER 1815) AND JEAN (BORN 13 MARCH 1817), BAPTISED AT AVONDALE \u00b7 the Findmypast index of the Avondale register (OPR 221/2, pages 114 and 124) has each as the child of William Watt, weaver, and Marion Fleming, so the couple of the marriage of April 1815 had a son five months after it and a daughter in 1817 \u00b7 with Anne of 1825 these are the three children of the pair that the index holds; none is a Marion born about 1833", "record \u00b7 Scotland, Parish Births & Baptisms 1564-1929 (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Marion Fleming", "TWO OLDER CHILDREN, JOHN (BORN 16 SEPTEMBER 1815) AND JEAN (BORN 13 MARCH 1817), BAPTISED AT AVONDALE \u00b7 the Findmypast index of the Avondale register (OPR 221/2, pages 114 and 124) has each as the child of William Watt, weaver, and Marion Fleming, so the couple of the marriage of April 1815 had a son five months after it and a daughter in 1817 \u00b7 with Anne of 1825 these are the three children of the pair that the index holds; none is a Marion born about 1833", "record \u00b7 Scotland, Parish Births & Baptisms 1564-1929 (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Lewis Sneyd", "THE 1841 CENSUS AT THE VILLAGE, EAST LOCKINGE, BERKSHIRE \u00b7 Lewis Sneyd, aged 50 (an 1841 age is rounded down to five, so about 1788 to 1791), in the household schedule 755 (HO107/30, book 9, folio 6, page 6); the index gives no occupation or birth place \u00b7 the Global Christian Leaders Index places a Lewis Sneyd, Anglican, at East Lockinge for 1827 to 1858", "record \u00b7 1841 England, Wales & Scotland Census (via FindMyPast; a transcript of the entry)", "https://www.findmypast.com/")
rec("Lewis Sneyd", "THE 1851 CENSUS AT HIGH STREET, ST MARY THE VIRGIN, OXFORD, THE HEAD, 62 \u00b7 unmarried, WARDEN OF ALL SOULS COLLEGE, born London, Middlesex, with eight servants in the household (HO107/1728, folio 90, page 31, schedule 122) \u00b7 the age gives about 1789, and the birth place is London, where this page has Keele (see the two baptisms of 1788)", "record \u00b7 1851 England, Wales & Scotland Census (Oxfordshire Family History Society transcription, via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Lewis Sneyd", "A DEATH NOTICE IN THE HEREFORD JOURNAL, 3 MARCH 1858, AGED 70 \u00b7 Lewis Sneyd, aged 70, died 1858; the index gives the notice's date and no place of death (page 4) \u00b7 the age gives about 1788 and the notice follows the death this page has by ten days; the other index entries for the notice call him Louis Sneyd", "record \u00b7 England, Newspaper Death Notices (index \u00a9 IRI, via FindMyPast; an index entry, the page not seen)", "https://www.findmypast.com/")
rec("Lewis Sneyd", "TWO BAPTISMS OF 1788 FOR A LEWIS, SON OF RALPH SNEYD AND PENELOPE \u00b7 at Keele, St John the Baptist, on 14 July 1788 (Staffordshire Archives D3514/1/2, page 82), the date this page prints as his birth, and at St Marylebone, London, on 10 August 1788 (the FamilySearch index of England Births & Baptisms) \u00b7 the Marylebone entry fits the 1851 census (born London) and his mother's Marylebone origin; whether one child was baptised twice or the entries are two children is not settled here, and this page's place of birth is not changed", "record \u00b7 Staffordshire Baptisms (Findmypast transcription, Keele) and England Births & Baptisms 1538-1975 (FamilySearch index, St Marylebone), via FindMyPast; index entries, the registers not seen", "https://www.findmypast.com/")
rec("John Watt", "BORN 16 SEPTEMBER 1815 AND BAPTISED AT AVONDALE \u00b7 the Findmypast index of the Avondale register (OPR 221/2, page 114) has John as the child of William Watt, weaver, and Marion Fleming, five months after their marriage of 21 April 1815 \u00b7 the eldest of the three children of this pair that the index holds, with Jean of 1817 and Anne of 1825; a name read from an index entry, not joined to anyone else of the name, and not the Marion Watt of Strathaven, who was born about 1833", "record \u00b7 Scotland, Parish Births & Baptisms 1564-1929 (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Jean Watt", "BORN 13 MARCH 1817 AND BAPTISED AT AVONDALE \u00b7 the Findmypast index of the Avondale register (OPR 221/2, page 124) has Jean as the child of William Watt, weaver, and Marion Fleming \u00b7 the second of the three children of this pair that the index holds, with John of 1815 and Anne of 1825; a name read from an index entry, with nothing found after the baptism", "record \u00b7 Scotland, Parish Births & Baptisms 1564-1929 (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Anne Watt", "BAPTISED 14 MARCH 1825 AT AVONDALE, RESIDING AT STROWAN \u00b7 the Findmypast index of the Avondale register (OPR 221/4, page 175) has Anne as the daughter of William Watt, weaver, and Marion Fleming, residing at Strowan \u00b7 the youngest of the three children of this pair that the index holds, with John of 1815 and Jean of 1817; a name read from an index entry, with nothing found after the baptism", "record \u00b7 Scotland, Parish Births & Baptisms 1564-1929 (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Claud Murdoch", "HIS MARRIAGE TO JANET WALKER, 16 DECEMBER 1831, AT SORN \u00b7 the Findmypast index of the Sorn register (OPR 613/4, item 2) has Claud Murdoch, residing Sorn, and Janet Walker, residing \u2018Languhan\u2019 (as indexed), married on 16 December 1831 \u00b7 a child of this marriage was born from 1832 on; the Francis Murdoch of Newton on Ayr, whose five censuses give about 1834 and whose page now prints that, could be a child of it is not their son if the page\u2019s year stands; the index gives no ages and no parents", "record \u00b7 Scotland, Parish Marriages & Banns 1561-1893 (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Janet Walker", "HER MARRIAGE TO CLAUD MURDOCH, 16 DECEMBER 1831, AT SORN \u00b7 the Findmypast index of the Sorn register (OPR 613/4, item 2) has Claud Murdoch, residing Sorn, and Janet Walker, residing \u2018Languhan\u2019 (as indexed), married on 16 December 1831 \u00b7 a child of this marriage was born from 1832 on; the Francis Murdoch of Newton on Ayr, whose five censuses give about 1834 and whose page now prints that, could be a child of it is not their son if the page\u2019s year stands; the index gives no ages and no parents", "record \u00b7 Scotland, Parish Marriages & Banns 1561-1893 (via FindMyPast; an index entry, the register not seen)", "https://www.findmypast.com/")
rec("Claud Murdoch", "THE 1841 CENSUS AT THE LIME KILN, MUIRKIRK \u00b7 Claud Murdoch, 40, labourer, born in the county, one of ten names on a schedule that is headed by a William McConnal and holds three Irish labourers; no wife or child of the name is on it \u00b7 the age gives about 1801, as in 1851 and 1861, but whether this is the same man rests on the name and the age", "record \u00b7 1841 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Claud Murdoch", "THE 1851 CENSUS AT CARLEITH COTTAGE, SORN, THE HEAD, 50 \u00b7 married, labourer, born Sorn, with Jannet his wife, 47, born Kilmarnock, and two daughters, Margaret, 8, born Sorn, and Agness, 6, born Galston (schedule 3, Kyle district) \u00b7 no Francis is in the household: a son of seventeen would be elsewhere, which neither joins nor excludes him; the Francis Murdoch of 23 at Stepends in the same parish is another man", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Janet Walker", "THE 1851 CENSUS AT CARLEITH COTTAGE, SORN, THE WIFE OF CLAUD MURDOCH \u00b7 written Jannet, 47, born Kilmarnock, wife of Claud Murdoch, labourer, with two daughters, Margaret, 8, and Agness, 6 \u00b7 the marriage of 1831 gives Claud\u2019s bride as Janet Walker, so she is probably this woman, which neither record states", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Claud Murdoch", "THE 1861 CENSUS AT UPPER TREDOCK, AUCHINLECK, A BROTHER OF THE HEAD, 60 \u00b7 married, thatcher, born Sorn, in the household of William Murdoch, 74, labourer, born Sorn, whose return calls Claud his brother, with a wife, a daughter and a grandson of that house; no wife of Claud is with him \u00b7 so Claud had a brother born at Sorn about 1787; his death on 8 March 1872 at Ayr is on this page and is not in a record read here", "record \u00b7 1861 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Margaret Murdoch", "A DAUGHTER, 8, IN THE 1851 CENSUS AT CARLEITH COTTAGE, SORN \u00b7 Margaret, daughter of Claud Murdoch, labourer, and of his wife Jannet, unmarried, born Sorn about 1843, written as a labourer\u2019s daughter (schedule 3, Kyle district) \u00b7 a name read from a census return; nothing found for her after it, and not joined to any other Margaret Murdoch", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("Agness Murdoch", "A DAUGHTER, 6, IN THE 1851 CENSUS AT CARLEITH COTTAGE, SORN \u00b7 Agness, daughter of Claud Murdoch, labourer, and of his wife Jannet, unmarried, born Galston about 1845, written as a labourer\u2019s daughter (schedule 3, Kyle district) \u00b7 a name read from a census return; nothing found for her after it, and not joined to any other Agnes Murdoch", "record \u00b7 1851 England, Wales & Scotland Census (via FindMyPast; a transcript of the household)", "https://www.findmypast.com/")
rec("George Lindsay D'Arcy", "in the New South Wales Government Gazette index under the Postal heading: a Lindesay D'Arcy at Severn River on 6 October 1848 (the first name only, not clearly the same man), G L D'Arcy at Bingera on 1 January 1855, Rocky River on 15 January 1857, Jerrys Plains on 15 February 1860 and Sydney on 2 June 1860 \u00b7 a New South Wales post-office career before the Queensland Colonial Secretary's Office; the notices were not read", NSWGG, "https://www.findmypast.com/")

# --- three notices read on FindMyPast, 1 December 2026 (page images; link only) -------------------------------------
MR1820 = "record · Military Register, 3 December 1820, page 6 (British Newspaper Archive via FindMyPast, page image)"
MR1820_L = "https://www.findmypast.com.au/image-viewer?issue=BL%2F0002048%2F18201203&page=6&article=010"
HC1816 = "record · Hampshire Chronicle, 12 August 1816, page 3 (British Newspaper Archive via FindMyPast, page image)"
HC1816_L = "https://www.findmypast.com.au/image-viewer?issue=BL%2F0000230%2F18160812&page=3&article=031"
SR1825 = "record · Southern Reporter and Cork Commercial Courier, 19 May 1825, page 3 (British Newspaper Archive via FindMyPast, page image)"
SR1825_L = "https://www.findmypast.com.au/image-viewer?issue=BL%2F0000876%2F18250519&page=3&article=026"
_wed = "«On the 30th of October last, at Turloe, near Castlebar, by the Rev. John Ashe, Brevet-Major Pitt D'Arcy, of the 59th Regiment, son of General D'Arcy, of Chatham, to Maria, eldest daughter of John White, of Wakefield cottage, Esq., near Castlebar» (the paper prints the 59th; he is elsewhere in the 39th)"
rec("George Pitt D'Arcy", "married 30 October 1820 · " + _wed, MR1820, MR1820_L)
rec("Maria (Catherine) Whiite", "married 30 October 1820, as Maria White · " + _wed, MR1820, MR1820_L)
_duval = "«At Duval, in France, Mrs. G. D'Arcy, wife of Major George D'Arcy, of the 39th regiment» (under Deaths; no forename and no date of death is printed)"
rec("George Pitt D'Arcy", "a wife's death · " + _duval, HC1816, HC1816_L)
rec("Mary Ludlam", "very probably her death, which is an inference · " + _duval, HC1816, HC1816_L)
_butt = "«At Buttevant, the Lady of Major D'Arcy, 39th Foot, of a daughter» (the daughter is not named)"
rec("George Pitt D'Arcy", "a daughter born · " + _butt, SR1825, SR1825_L)
rec("Charlotte Maria D'Arcy", "very probably her birth, which is an inference from her birth date of 29 April 1825 · " + _butt, SR1825, SR1825_L)
rec("George Pitt D'Arcy", "commanding a detachment of the 39th Regiment in Ireland · “under the command of Major D'Arcy”, British Press 6 March 1820 and Weekly Freeman's Journal 2 February 1822", "record · British and Irish newspapers, 1820 and 1822", BNA2)


JD = "record · London Evening Standard 11 Feb 1848 and Morning Post 3 Apr 1848 (British Newspaper Archive)"
BNA3 = "https://www.findmypast.com.au/search-newspapers"
rec("Joseph D'Arcy", "died 7 FEBRUARY 1848 at Homestead, Lymington, Hampshire, in his 69th year · LIEUTENANT-COLONEL, LATE ROYAL ARTILLERY, K.L.S. · formerly of Priestlands near Lymington, late of Home Mead, Southampton · his will executed February 1844", JD, BNA3)


JOB = "record · Morning Herald 29 Feb 1848, Saunders's News-Letter 2 Mar 1848, Lincolnshire Chronicle 3 Mar 1848"
BNA4 = "https://www.findmypast.com.au/search-newspapers"
rec("Joseph D'Arcy", "obituary · \u201che commenced his military career at THE TAKING OF ST DOMINGO IN 1793; he served also IN SICILY and at THE TAKING OF WALCHEREN; he was FIVE YEARS IN PERSIA IN THE SERVICE OF PRINCE ABBAS MIRZA, son [of the] King of Persia\u201d", JOB, BNA4)
rec("Katherine D'Arcy", "wife of Lieutenant-Colonel Joseph D'Arcy · he left his \u201cproperty to his wife, Kathe[rine] D'Arcy\u201d by a will executed February 1844 \u2014 Lady's Newspaper, 8 April 1848", "record · Lady's Newspaper and Pictorial Times, 8 April 1848, p.11", BNA4)


PJD = "record · TNA PROB 11/2071/55 (will, read 30 November 2026)"
PJDL = "https://discovery.nationalarchives.gov.uk/details/r/D138095"
rec("Joseph D'Arcy", "will, signed 9 FEBRUARY 1844, «of Priestlands near Lymington», proved 20 March 1848 · all his real and personal estate to «my wife Catherine Lucy Eliza D'Arcy», sole executrix · no child, brother, sister or parent named", PJD, PJDL)
rec("Catherine Lucy Eliza Hyde", "«my wife Catherine Lucy Eliza D'Arcy» in Joseph D'Arcy's will of 9 February 1844: everything left to her, and she the sole executrix · the probate note of 20 March 1848 calls her «Katherine (in the Will written Catherine) Lucy Eliza D'Arcy widow»", PJD, PJDL)


MH43 = "record · Morning Herald (London), 13 February 1843, p.8 (British Newspaper Archive)"
BNA5 = "https://www.findmypast.com.au/search-newspapers"
rec("Margarett Maria Isabella D'Arcy", "\u201cAt Havre, MARGARET, wife of MAJOR JONES, DENBIGH MILITIA, and DAUGHTER OF THE LATE MAJOR-GENERAL D'ARCY, R.E.\u201d", MH43, BNA5)
rec("John Maddock Jones", "\u201c21st, at Ingonville, near Havre, MAJOR MADDOCK JONES, late of the ROYAL DENBIGH MILITIA, and PEN-Y-BRYN, RUABON\u201d \u00b7 Argus, 1 April 1843 \u2014 he died within weeks of his wife, both in Normandy", "record \u00b7 Argus, or Broad-sheet of the Empire, 1 April 1843, p.15", BNA5)
rec("Robert D'Arcy", "named in 1843 as \u201cthe late MAJOR-GENERAL D'ARCY, R.E.\u201d, father of Margaret Jones \u00b7 rank, corps and the fact of his death, in one line of a London paper", MH43, BNA5)


# --- the French civil register, read 9 October 2026 -------------------------
AD76D = "record · Archives départementales de la Seine-Maritime, 4 E 9077 — Le Havre, ancienne commune d'Ingouville, registre des décès 1843"
AD76L = "https://www.archivesdepartementales76.net/ark:/50278/f6143f182c7c35627e8998be27632806"
rec("Margarett Maria Isabella D'Arcy",
    "DEATH ACT N° 43, Ingouville, 1 FEBRUARY 1843 · “Marguéritta Maria Elisabella Darcy, sans profession”, died that day at six in the morning at her home, RUE DE L'HÔPITAL, MAISON LECHEVALIER · AGED SIXTY-ONE — born about 1781 · her birthplace entered as unknown · “épouse de John Maddack Jones” · declared the same day at four in the afternoon by Jean Baptiste Lecordier, rentier, 59, and Jean Olivier Quesney, rentier, 58½, both of Ingouville and neither a relative",
    AD76D + ", view 23", AD76L)
rec("John Maddock Jones",
    "DEATH ACT N° 113, Ingouville, 21 MARCH 1843 · “John Maddack Jones (Major), vivant de son revenu”, died that day at eight in the morning at his home, RUE DU CHAMP DE FOIRE · AGED SIXTY-EIGHT — born about 1774 · his birthplace and both his parents entered as unknown · “veuf de Marguéritta Maria Elisabella Darcy” · declared the same day at three in the afternoon by Généreux Edouard Laillet, appariteur de police, 22, and Jean Philippe Hébert, cultivateur, 48, both of Ingouville and neither a relative",
    AD76D + ", view 58", AD76L)

# --- Australian Imperial Force service records ------------------------------
NAA = "https://recordsearch.naa.gov.au/"
rec("Arthur Hartley Sneyd", "5050 · 9th Battalion · attested Brisbane 16 Sep 1915, aged 21y11m · typist · Baptist · 5ft 7½in · killed in action 20 Aug 1916",
    "record · NAA B2455, item 8088453 (30 pp., read in full)", NAA)
rec("Vivian Claude Sneyd", "1696 · 3rd Australian Field Ambulance · enlisted Brisbane 16 Jul 1915, aged 19y7m · salesman of Windsor · 1914/15 Star · discharged 30 Jul 1919",
    "record · NAA B2455, item 8087524 (21 pp.)", NAA)
rec("Ernest Vivian William Sneyd", "3891 · 31st Battalion · attested 4 Dec 1915, aged 25y2m · labourer · previously rejected on height · albuminuria 1918 · home 5 Jan 1919",
    "record · NAA B2455, item 8087517 (92 pp.)", NAA)
rec("Thomas George Sneyd", "of Landsborough, Queensland · named as next of kin (father) on the attestation of 3891",
    "record · NAA B2455, item 8087517", NAA)
rec("Ivy Marion D'Arcy", "beneficiary of Lindesay Atkinson D'Arcy, 11335 · repatriation pension case file, 1937–38",
    "record · NAA J34, C34558", NAA)
rec("Vivian Claud Sneyd", "1696 · L/Cpl, 3rd Aust. Fld. Ambce. · Bar to the Military Medal, Westhoek, 4 Oct 1917 · endorsed “Awarded”",
    "record · AWM 28 recommendation file", "https://www.awm.gov.au/")
rec("A. Graham Butler", "Lieut-Col., A.D.M.S., 1st Australian Division · signed the Bar recommendation, 12 Oct 1917",
    "record · AWM 28 recommendation file", "https://www.awm.gov.au/")
rec("Vivian Maynard", "3rd Field Ambulance, A.I.F., M.M. · of Bowen Bridge Road · enlisted with Vivian Sneyd in 1915, Gallipoli and France together",
    "record · Brisbane Courier, 18 Jan 1919", "https://nla.gov.au/nla.news-article20275988")

# --- Red Cross Wounded and Missing Enquiry Bureau, AWM 1DRL/0428 ------------
RC = "record · AWM 1DRL/0428, Wounded and Missing file for 5050 Sneyd"
RCL = "https://www.awm.gov.au/"
for n, says in [
    ("P. R. Rhead", "Pte 4280, C Coy, 1 A.D.B.D. · Étaples, 3 Nov 1916 · reported Sneyd killed by a shell"),
    ("R. Kent", "Pte, B Coy, 9th Battalion · the man who said he saw Sneyd killed"),
    ("Clark", "L/Cpl 1328, A Coy · No. 1 Canadian General Hospital, Étaples, 4 Dec 1916 · saw three men struck by one shell"),
    ("George Holloway", "Pte 5377, A Coy · 1 Convalescent Depot, Étaples, 4 Dec 1916 · “his death is mysterious”"),
    ("A. Lee", "Cpl 1370, A Coy 2 Pl · No. 9 General Hospital, Rouen, 16 Dec 1916 · spoke to Sneyd the morning after he was thought dead"),
    ("H. Kendrick", "Cpl, 1st A.D.B.D. · said the pioneers put Sneyd over the parapet and he crawled back next morning"),
    ("George Walsh", "Pte, later Lieut · No. 4 Officer Cadet Battalion, New College, Oxford · Sneyd's closest friend; searched for him for thirteen months"),
    ("Morton", "Sgt, 10th Battalion · reported 1 Sep 1917 that Sneyd was killed at Mouquet Farm on 22 Aug 1916 and buried under a wooden cross"),
]:
    rec(n, says, RC, RCL)

# --- The 1902 coronial file, QSA ITM2736504 / DR103140 ----------------------
QC = "record · QSA coronial file ITM2736504 (DR103140), read in full"
QCL = "https://www.archivessearch.qld.gov.au/items/ITM2736504"
for n, says in [
    ("William Hartley Sneyd", "found dead in Victoria Park, Brisbane, 12 Sep 1902 · contractor · cause “Poisoning (suicide)”"),
    ("Miriam Wakefield", "as MIRIAM SNEYD, widow · sworn deposition naming his father “Samuel Sneyd, Gaol Governor” and his mother Catherine"),
    ("John Williams", "labourer, of Roche Street, Spring Hill · found the body"),
    ("Alfred Hutchison", "walked the railway line in Victoria Park with John Williams and saw the body"),
    ("Edward Law", "retired, of Hartley Street off Gregory Terrace · last to speak to him · signed with his mark"),
    ("Patrick Moroney", "police constable, Brisbane · recovered the body; handed a knife, spectacles and two handkerchiefs to a son"),
    ("Mrs Costello", "caretaker of Victoria Park · the death was first reported to her"),
    ("Dr Dods", "Government Medical Officer · performed the post-mortem, 12 Sep 1902"),
    ("J. Brownlie Henderson", "Government Analyst · found 1¼ oz of crude carbolic acid in the stomach, 22 Sep 1902"),
    ("R. D. Neilson", "J.P. · presided at the magisterial inquiry, Brisbane Police Court, 29 Sep 1902"),
    ("Ahern", "Sub-Inspector · conducted the inquiry"),
    ("E. M. Murray", "Police Magistrate · ordered the post-mortem"),
    ("Hislop", "undertaker · John Hislop & Sons of Peel Street, South Brisbane"),
    ("Peter N. Paulsen", "farmer of Meringandan · an unrelated case bound into the same file"),
]:
    rec(n, says, QC, QCL)

# --- The convict ship England, TNA ADM 101/26/1 -----------------------------
ADM = "record · TNA ADM 101/26/1, surgeon's journal of the England"
ADML = "https://discovery.nationalarchives.gov.uk/details/r/C1958733"
for n, says in [
    ("George Thomson", "Surgeon and Superintendent of the convict ship England, 18 Mar – 29 Sep 1826"),
    ("George Pitt D'Arcy", "B. Major · commanded the detachment of the 39th Foot: 39 men, 6 women, 7 children, embarked 8 Apr 1826 · recovered from gout 16 Aug 1826"),
    ("John Wells", "convict · suspected of breaking open Major D'Arcy's crate of dinner ware, 17 May 1826"),
    ("William Kerr", "convict · suspected with John Wells"),
    ("Robert Hughes", "convict · threatened the surgeon; three knives traced to him"),
    ("Henry Stone", "convict · accused of stealing a pair of trousers"),
    ("John Quin", "convict · accused of giving false evidence"),
    ("John Chapman", "convict · handcuffed 15 May 1826 for taking his irons off"),
]:
    rec(n, says, ADM, ADML)

# --- Queensland Blue Books, 1870–1900 --------------------------------------
BB = "https://archive.org/search?query=queensland+blue+book"
for n, says in [
    ("William Hartley Sneyd", "Fount-room Overseer, Government Printing Office · £225 · in the public service from 1 Feb 1862 · last listed 1890"),
    ("Samuel Hanley Stafford Sneyd", "Clerk and Locker, Customs, at Gladstone · £160 · entered 24 Jan 1877"),
    ("Arthur Sneyd", "Operator and later Officer in Charge, Electric Telegraph · £100 rising to £200 · entered 10 Sep 1880"),
    ("Ernest Ephraim Sneyd", "Line Repairer, Electric Telegraph · £120 rising to £140 · entered 9 Jan 1884"),
]:
    rec(n, says, "record · Queensland Blue Books (civil establishment lists)", BB)

# --- Queensland Blue Books, 1869-1902: the D'Arcy, Atkinson and Wakefield entries (17 December 2026) ---------------------------
BBS = "record \u00b7 Queensland Blue Book (civil establishment list)"
for n, says, vol in [
    ("George Lindsay D'Arcy", "Clerk, Colonial Secretary's Office, in the Blue Books for 1869 to 1901 (the volumes read), called Correspondence Clerk from 1884 · first appointed 1 April 1863 and in his post from 1 March 1864 (1899 and 1884 volumes), the dates his obituary gives · £350 in 1878 and 1884, £375 by 1891 · the 1901 volume still lists him; he died on 13 July 1901", "blue-book-1884_202305"),
    ("George Pitt D'Arcy", "Clerk, Department of Railways, in the Blue Books for 1884 to 1899 (listed from 1879) · entered the public service 1 January 1879, at 14 · his present post dated 27 July 1889 (1891 volume) · £300 in 1902, the Commissioner for Railways his appointing authority", "blue-book-1891_202305"),
    ("Edwin Francis D'Arcy", "Clerk in the Railway Commissioners' office · first appointed 1 February 1897, at 23 · £100, then £110 in the 1901 volume", "blue-book-1901"),
    ("Catherine D'Arcy", "a State School Teacher named Kate D'Arcy stands in the Blue Books for 1890 to 1899 · the 1891 school list puts her at Duaringa, with 21 May 1883 and 21 May 1885 beside her name · taken to be this Catherine, who was 16 in 1883, from the name, the colony and the age; nothing in the list names her father", "blue-book-1891_202305"),
    ("Henry Wallace Atkinson", "Draftsman, Department of Public Works, listed as Atkinson, Henry W. in the Blue Books for 1884 to 1890, at 18 to 24 · taken to be him, the only man of the name in the lists, whose trade the page gives as architect", "blue-book-1885_202305"),
    ("Hiram Wakefield", "Member of the Legislative Assembly for Moreton, elected 13 May 1885 in the seat Thomas Macdonald-Paterson left for the Legislative Council: the Blue Books for 1886 to 1888 list him among the Members · the Wikipedia article on that member gives his dates as 7 May 1837 and 25 June 1905, the tree's, and the tree's note already says he sat in the Assembly", "blue-book-1888"),
]:
    rec(n, says, BBS + " " + vol.replace("blue-book-", "").replace("_202305", ""), "https://archive.org/details/" + vol)

# --- The Army List of March 1799, read at the page (17 December 2026) ---------------------------------------------------------------
rec("George Pitt D'Arcy", "ARMY LIST, MAY 1798 AND MARCH 1799 · among the Lieutenants of the 39th (East Middlesex), then at Demerara and Berbice, in both lists: \u00abGeorge D'Arcy\u00bb, after Richard Meller (and John Spedding in 1798) and before James Lacey or James Hamilton · read on the printed pages (the machine text had not placed the regiment) · a Lieutenant five years after the Ensigncy of 1794 that the Royal Military Calendar gives; the same name in the same regiment, taken to be him",
    "record \u00b7 The Army List, March 1799 (Internet Archive), p. 25; May 1798, p. 25",
    "https://archive.org/details/armylist1799mar")

# --- NSW Colonial Secretary's letters received, 1826-1894: the Museums of History NSW name index (17 December 2026) ------------
rec("Samuel Charles Sneyd", "four letters to the New South Wales Colonial Secretary indexed under Samuel Sneyd (index entries only; the letters are not read): no. 49/11708 of 1849, \u201cEx 4th Regiment\u201d (reel 4/2869) \u00b7 no. 50/50 of 1850, \u201cPolice Moreton Bay\u201d (4/2883) \u00b7 no. 56/7185 of 1856, \u201cRe lighthouse\u201d (4/3336) \u00b7 no. 59/6488 of 1859, \u201cPolice Brisbane\u201d (4/3412), the year he became gaoler \u00b7 a fifth, no. 56/2010 of 1856, is indexed as \u201cConstable Sneyd, Police Brisbane\u201d with no given name, and is not counted",
    "record \u00b7 Colonial Secretary letters received 1826-1894, name index (Museums of History NSW)",
    "https://mhnsw.au/indexes/colonial-secretary/colonial-secretary-letters-received-1826-1896/?query=Sneyd")

# --- Brisbane City Council cemetery database (EverAfter), 18 December 2026 --------------------------------------------------------
BCC_SRC = "record \u00b7 Brisbane City Council Memorial Search (EverAfter), cemetery database"
BCC = "https://brisbane.discovereverafter.com/profile/"
P1 = "the plot Mon 13 - 17, plot 1, which also holds Samuel Sneyd (1885), Arthur Oliver Sneyd (1896), Samuel Hauley Stafford Sneyd (1901), a Margaret Sneyd (1921), an Annie Eda McDowall Sneyd (1950) and a Brindley Stoke Sneyd, aged 89 (1951)"
for n, says, pid in [
    ("Samuel Charles Sneyd", "burial \u00b7 6 July 1885 \u00b7 Toowong Cemetery, Mon 13 - 17, plot 1 \u00b7 entered as SAMUEL SNEYD, age not given \u00b7 taken to be him: the same plot holds his son Arthur Oliver (1896) and a Margaret Sneyd (1921)", "31680171"),
    ("Arthur Oliver Sneyd", "burial \u00b7 18 September 1896 \u00b7 Toowong Cemetery, Mon 13 - 17, plot 1, with Samuel Sneyd (1885) \u00b7 no age given", "31875073"),
    ("Joseph Samuel1 Sneyd", "burial \u00b7 19 July 1905 \u00b7 Toowong Cemetery, Mon 13 - 58, plots 13 and 14 \u00b7 age 58, a year under what a birth on 10 June 1846 gives \u00b7 the plot of his wife Ellen Marian (1931), his daughter Alice Catherine Irene (1914) and five of their children who died as babies", "32006937"),
    ("Alice Catherine Irene Sneyd", "burial \u00b7 13 October 1914 \u00b7 Toowong Cemetery, Mon 13 - 58, plots 13 and 14, her father's plot \u00b7 age 42", "31907518"),
    ("Thomas George Sneyd", "burial \u00b7 19 October 1927 \u00b7 Toowong Cemetery, Mon 1 - 50A, plot 2 \u00b7 age 68, which a birth on 16 October 1859 gives \u00b7 a different plot from his children Gladys Beryl, Roy Reginald and Ernest William Vivian (Mon 13 - 1)", "31829213"),
    ("Arthur William Hartley Sneyd", "burial \u00b7 29 May 1922 \u00b7 Toowong Cemetery, Mon 4 - 35, plots 3 and 4, the plot of Kenneth Seigfred Sneyd (1935)", "31771970"),
    ("Kenneth Seigfried Sneyd", "burial \u00b7 5 February 1935 \u00b7 Toowong Cemetery, Mon 4 - 35, plots 3 and 4 \u00b7 entered as KENNETH SEIGFRED SNEYD, age 37 \u00b7 the plot of Arthur William Hartley Sneyd (1922)", "31986458"),
    ("Gladys Beryl Sneyd", "burial \u00b7 14 December 1897 \u00b7 Toowong Cemetery, Mon 13 - 1, plot 1 \u00b7 the plot also holds Annie Sneyd (1907), Roy Reginald Sneyd (1919) and Ernest William Vivian Sneyd (1920)", "32014469"),
    ("Vivian Ernest William Sneyd", "burial \u00b7 18 February 1920 \u00b7 Toowong Cemetery, Mon 13 - 1, plot 1 \u00b7 entered as ERNEST WILLIAM VIVIAN SNEYD, age not given \u00b7 taken to be him: the plot is his sister Gladys Beryl's, with Annie Sneyd (1907) and Roy Reginald Sneyd (1919) \u00b7 a day within the years 1919 to 1921 that his page gives for his death", "31772339"),
    ("Roy Sneyd", "A ROY REGINALD SNEYD, burial \u00b7 27 January 1919 \u00b7 Toowong Cemetery, Mon 13 - 1, plot 1 \u00b7 funeral director CANNCRIPP, age and date of death not given \u00b7 the plot is that of Gladys Beryl, Annie and Ernest William Vivian Sneyd, the family of Thomas George Sneyd, whose son Roy Reginald was born on 30 June 1900 (Queensland index) \u00b7 the page's Roy of Mackay died at Sarina, so this burial is not shown here to be his", "31974994"),
    ("Brindley Stoke Sneyd", "birth \u00b7 15 July 1888 \u00b7 death and burial \u00b7 26 December 1888 \u00b7 Toowong Cemetery, Mon 13 - 58, plot 14, the plot of Joseph Samuel Sneyd (1905)", "32024009"),
    ("James Hyland2 Sneyd", "birth \u00b7 27 April 1881 \u00b7 death \u00b7 3 January 1882 \u00b7 burial \u00b7 4 January 1882 \u00b7 Toowong Cemetery, Mon 13 - 58, plot 14", "31906698"),
    ("Maurice Norman Fitzroy Sneyd", "birth \u00b7 25 March 1879 \u00b7 death \u00b7 30 September 1879 \u00b7 burial \u00b7 1 October 1879 \u00b7 Toowong Cemetery, Mon 13 - 58, plot 14", "31831336"),
    ("Walter Reginald Brisbane Sneyd", "birth \u00b7 9 December 1877 \u00b7 death \u00b7 10 February 1878 \u00b7 burial \u00b7 11 February 1878 \u00b7 Toowong Cemetery, Mon 13 - 58, plot 14", "31703646"),
    ("Edith Blanche Sneyd", "birth \u00b7 26 April 1887 \u00b7 death \u00b7 2 November 1887 \u00b7 burial \u00b7 3 November 1887 \u00b7 entered as EDITH BLANCHE CORBETT SNEYD \u00b7 Toowong Cemetery, Mon 13 - 58, plot 14, the plot of Joseph Samuel Sneyd", "31727441"),
]:
    rec(n, says, BCC_SRC, BCC + pid)

# Brisbane City Council cemetery database: the other surnames, 18 December 2026
for n, says, pid in [
    ("George Lindsay D'Arcy", "burial \u00b7 14 July 1901 \u00b7 South Brisbane Cemetery (Dutton Park), Mon 8B, plot 333 \u00b7 entered as GEORGE L D'ARCY, no age given \u00b7 the plot also holds Ida Grace D'Arcy (1941) and a Robert L D'Arcy (1913)", "31760647"),
    ("Ida Grace D'Arcy", "burial \u00b7 12 June 1941 \u00b7 South Brisbane Cemetery (Dutton Park), Mon 8B, plot 333, the plot of George Lindsay D'Arcy (1901) \u00b7 age 69, which a birth on 1 April 1872 gives", "31700367"),
    ("Catherine D'Arcy", "burial \u00b7 25 September 1939 \u00b7 South Brisbane Cemetery (Dutton Park), Mon 8B, plot 332, next to the plot of her father George Lindsay D'Arcy \u00b7 the plot also holds an Eliza D'Arcy buried on 2 July 1918", "31886324"),
    ("George Pitt D'Arcy", "burial \u00b7 23 March 1931 \u00b7 South Brisbane Cemetery (Dutton Park), Mon 8B, plot 435 \u00b7 entered as GEORGE P D'ARCY, no age given \u00b7 the plot also holds Ida Kathleen D'Arcy (1937)", "31976023"),
    ("Ida Kathleen Atkinson", "burial \u00b7 14 January 1937 \u00b7 South Brisbane Cemetery (Dutton Park), Mon 8B, plot 435, entered as IDA KATHLEEN D'ARCY \u00b7 the plot of George P D'Arcy (1931)", "31714523"),
    ("Lindesay Atkinson D'Arcy", "burial \u00b7 11 November 1936 \u00b7 Toowong Cemetery, Mon 4 - 35, plots 3 and 4 \u00b7 entered as LINDSAY ATKINSON D'ARCY, age 44 \u00b7 the plot of Arthur William Hartley Sneyd (1922) and Kenneth Seigfred Sneyd (1935)", "31902679"),
    ("Florence Isabel D'Arcy", "burial \u00b7 24 August 1918 \u00b7 Nundah Cemetery, Mon 10 - 6, plot 115 \u00b7 entered as FLORENCE J D'ARCY, no age given \u00b7 taken to be her: the date, the cemetery and the surname agree, and the initial does not", "31777098"),
    ("Frederick Robert D'Arcy", "burial \u00b7 21 September 1875 \u00b7 Toowong Cemetery, Mon 1 - 31, plot 16 \u00b7 the plot also holds a Norman D'Arcy (1876), Robert Joseph D'Arcy (1910) and, in the next plots, a Mary Elizabeth D'Arcy (1914)", "31809525"),
    ("Robert Joseph D'Arcy", "burial \u00b7 8 March 1910 \u00b7 Toowong Cemetery, Mon 1 - 31, plot 16, the plot of Frederick Robert D'Arcy (1875) \u00b7 taken to be him on the plot; a burial in March cannot follow a death on 7 July 1910, so one of the two dates is wrong", "31833207"),
    ("Hiram Wakefield", "burial \u00b7 26 June 1905 \u00b7 Toowong Cemetery, Mon 13 - 73, plot 1 \u00b7 age 68, which a birth on 7 May 1837 gives \u00b7 the plot also holds a Margaret Wakefield (1898) and a William Albert Wakefield (1916)", "32010528"),
    ("Aaron Wakefield", "burial \u00b7 22 September 1896 \u00b7 Toowong Cemetery, Mon 13 - 73, plot 12, no age given \u00b7 the plot also holds an Ann Eliza (1888), James Charles (1890), George Thomas (1892), Gilbert Fitzroy (1900) and Elizabeth Ann Wakefield (1917)", "31989295"),
    ("Miriam Wakefield", "burial \u00b7 13 August 1909 \u00b7 Lutwyche Cemetery, GP5 - 42A, plot 78 \u00b7 entered as MIRIAM SNEYD, age 69 \u00b7 the plot also holds a Martha Sneyd (1904)", "31849699"),
    ("Henry Wallace Atkinson", "burial \u00b7 27 April 1938 \u00b7 Balmoral Cemetery, Mon 8, plot 290 \u00b7 age 72, which a birth on 22 April 1866 gives", "31799214"),
]:
    rec(n, says, BCC_SRC, BCC + pid)

# --- Papers Past (New Zealand), 17 December 2026 -------------------------------------------------------------------------------
PP = "https://paperspast.natlib.govt.nz/newspapers/"
rec("John Braidwood Sneyd", "“The Rev. J. B. Sneyd, of Sandgate, Queensland, has accepted the unanimous call of the Mount Eden Baptist Church. He is expected to arrive early in October” · New Zealand Herald, 3 September 1901, page 6 · the Auckland Star of 20 September 1901 reports the church meeting to meet the cost of bringing “the Rev. J. B. Sneyd and his wife” to Auckland",
    "record \u00b7 Papers Past, New Zealand Herald 3 Sep 1901 and Auckland Star 20 Sep 1901", PP + "NZH19010903.2.53")
rec("John Braidwood Sneyd", "DEATH · “On August 13th, at his residence, Mount Eden, the Rev. J. B. Sneyd, late pastor, Mount Eden Baptist Church” (Auckland Star, 13 and 14 August 1908; the age is not read, the text is too corrupt) · the Star of 17 August says he died on Thursday 13 August after an illness that began soon after the opening of the new church, and that on Saturday his remains were taken to Waikumete after a memorial service at the church · so 15 August is the day of the burial, not of the death",
    "record \u00b7 Papers Past, Auckland Star 13, 14 and 17 Aug 1908", PP + "AS19080817.2.46")

# --- The AIF Project (UNSW Canberra), 17 December 2026 ---------------------------------------------------------------
AIFP = "https://aif.adfa.edu.au/showPerson?pid="
for n, says, pid, no in [
    ("Lindesay Atkinson D'Arcy", "AIF 11335 · Sergeant, 12th Depot Unit of Supply, previous service in the 24th AASC · clerk, aged 23, married · enlisted 13 Dec 1915 · embarked Sydney on HMAT A64 Demosthenes 18 May 1916 · returned to Australia 7 Jul 1919 · the Nominal Roll spells him \u201cLindsay Darcy\u201d · his marriage was 18 March 1916, nine weeks before he sailed", "70872", "11335"),
    ("Roy Sneyd", "AIF 50710 · Private, Queensland Reinforcement 1, later the 5th Machine Gun Battalion · engine driver born in Mackay, aged 18, single · next of kin his mother, \u201cMrs J B Sneyd\u201d of North Eton, Mackay \u2014 a Jessie, as the birth index of 6 November 1899 gives, not the Annie of the tree's parents · enlisted 3 Dec 1917 · embarked Sydney on RMS Osterley 8 May 1918 · returned to Australia 8 Jul 1919", "282833", "50710"),
    ("Henry Wallace Atkinson", "his son, AIF 182 \u00b7 Captain James Victor Atkinson, 49th Battalion, killed in action at Dernancourt, France, on 5 April 1918, aged 23 \u00b7 enlisted 22 Aug 1914 in the 9th Battalion, B Company, as a Sergeant of the Citizen Military Forces (a clerk, Brisbane Boys Grammar School, Church of England), embarked from Brisbane on the Omrah on 24 Sep 1914; Egypt, Gallipoli (from 2 Mar 1915) and the Western Front; Regimental Sergeant Major in Mar 1916, 2nd Lieutenant on 5 Apr 1916, Lieutenant on 14 Nov 1916 and Captain on 26 Jul 1917 \u00b7 next of kin Henry Wallace Atkinson, Cavendish Road, Coorparoo, and the cemetery record names his parents as Henry Wallace and Martha Jane Atkinson \u00b7 buried at Dernancourt Communal Cemetery Extension (Albert Road Memorial) \u00b7 the same page names his brother-in-law, Lt Reginald Herbert Verry of the 49th Battalion, killed the same day \u00b7 the page's printed birth date (November 1869) cannot be right beside an age of 19 at embarkation and is not used", "8992", "182"),
]:
    rec(n, says, "record \u00b7 The AIF Project, UNSW Canberra, regimental number " + no, AIFP + pid)

# --- Queensland State Archives, other series -------------------------------
QSA = "https://www.archivessearch.qld.gov.au/"
for n, says, item in [
    ("Arthur Hartley Sneyd", "intestacy file, Public Trust Office, 26 Mar 1916 – 30 Nov 1917 · file 687/1917", "ITM1412361"),
    ("William Hartley Sneyd", "insolvency, Public Curator Office Brisbane · file 230/1873 · 6 Oct – 3 Nov 1873", "ITM1056950"),
    ("Joseph Samuel1 Sneyd", "land selection file, Lands Department · Bundaberg, 879 · approximately 8 Apr 1868 – 31 Mar 1887", "ITM37183"),
    ("Arthur William Hartley Sneyd", "dead farm file, Lands Department · Aramac, 142 · 29 Jun 1892 – 17 Dec 1895", "ITM66395"),
    ("Arthur William Hartley Sneyd", "land purchase file, Lands Department · Gympie · 30 May 1913 – 4 Jan 1915", "ITM82664"),
    ("Arthur William Hartley Sneyd", "will file (Supreme Court Southern District, Brisbane) · item 429 · dated 1922", "ITM2824953"),
    ("Kenneth Seigfried Sneyd", "will file (Supreme Court Southern District, Brisbane) · item 241 · dated 1935 · the index spells him “Seigfred”", "ITM2835988"),
    ("Alice Catherine Irene Sneyd", "intestacy file, Insolvency, Intestacy and Insanity Office, Brisbane · file 295/1914 · 11 Nov 1914 – 11 Mar 1935", "ITM450962"),
    ("Dulcie Equator Sneyd", "Coroner's register entry, 9 Feb 1941 · aged 38 · her father Ernest Ephraim named · the item's subject is “No inquest file” · item 58", "ITM2308107"),
    ("William Hartley Sneyd", "purchaser from Mary Ann Campbell · 21 Apr 1863 · Property Transfer Office item 761", "ITM1958549"),
    ("William Hartley Sneyd", "mortgagor to the Queensland Building Society Number One · 15 Apr 1864 – 14 Mar 1867", "ITM2327485"),
    ("John Braidwood Sneyd", "mortgagor to the Queensland Building Society Number One · 15 Jun 1865 – 12 Mar 1867", "ITM2327475"),
    ("George Lindsay D'Arcy", "Coroner's inquest file · dated 1901 (approximate) · item 293", "ITM2736038"),
    ("Henry Wallace Atkinson", "will file (Supreme Court Southern District, Brisbane) · item 799 · dated 1938", "ITM2839779"),
    ("Lindesay Atkinson D'Arcy", "audit insolvency file, Public Curator Office Brisbane · file 2297 · 15 Oct 1926 – 14 Jul 1928 · the catalogue spells him “Lindsay”", "ITM1055494"),
    ("Lindesay Atkinson D'Arcy", "court transcript, State Reporting Bureau · 13 May – 20 Sep 1927 · control A190/T102 · the catalogue gives no case title, so what it was is not known from it", "ITM1668207"),
    ("Hiram Wakefield", "purchaser from Richard Ash Kingsford · 1 – 17 Jul 1863 · Property Transfer Office item 1048", "ITM1958836"),
    ("Hiram Wakefield", "purchaser from John Downing · 29 Mar – 5 Apr 1864 · Property Transfer Office item 2508", "ITM1960275"),
    ("Hiram Wakefield", "with William John Hamer Cooksley, mortgagors to James Swan · 19 – 26 Feb 1867 · item 13533", "ITM1961081"),
    ("Hiram Wakefield", "purchaser from Julius William Stirke · Portion 86, Parish of Nundah · 23 Mar – 21 Apr 1868 · item 17255", "ITM2324986"),
    ("Hiram Wakefield", "vendor to William Thornton · Lot 5, Allotment 31, Parish of South Brisbane · 1871 – 1886 · item 26424", "ITM3606"),
    ("Hiram Wakefield", "audit file, Public Curator Office Brisbane · file 595 · 31 Jan 1893 – 2 Jan 1895", "ITM1616205"),
    ("Hiram Wakefield", "audit file, Public Curator Office Brisbane · item 816 · 7 Dec 1893 · filed with another man's folder", "ITM1616480"),
    ("William James Fraser \"Bill\" Murdoch", "Coroner's register entry · 26 May 1946 · item 200 · entered as aged 52, a year over what his birth on 25 October 1894 gives · his wife named · the item's own subject is \u201cNo inquest file\u201d, so the register entry is all the catalogue holds", "ITM2311801"),
    ("Samuel Sneyd", "mortgagor to James Gibbon · Subdivision 3, Portions 152–153, Parish of North Brisbane, 1870", "ITM3248152"),
    ("Samuel Sneyd", "mortgagor to the Brisbane Mutual Building and Investment Society · Allotment 293, Parish of North Brisbane, 1872", "ITM3622143"),
    ("Samuel Sneyd", "one of three trustees, with James Voller and William Bell, Parish of Enoggera, 1872", "ITM3621487"),
    ("James Voller", "trustee with Samuel Sneyd and William Bell, Parish of Enoggera, 1872", "ITM3621487"),
    ("William Bell", "trustee with Samuel Sneyd and James Voller, Parish of Enoggera, 1872", "ITM3621487"),
    ("Richard George Petty", "settlor · Resubdivision A, Subdivision 3, Portion 417, Parish of Enoggera, 1872", "ITM3621487"),
    ("Samuel Hanley Stafford Sneyd", "vendor to John Hennessey · Portion 209, Parish of South Brisbane, 1877", "ITM4088729"),
    ("Roy Sneyd", "alias Raymond Smith · photographic record and criminal history, 29 Apr 1922 — NOT published on this site", "ITM86903"),
    ("SNEYD, Hanley", "Queensland Police staff file AF1623 · 7 Dec 1881 – 28 Feb 1883", "ITM564421"),
    ("SNEYD, Samuel Charles", "Queensland Police staff file AF1599 · 8 May 1890 – 30 Sep 1897", "ITM564398"),
]:
    rec(n, says, f"record · QSA {item}", QSA + "items/" + item)

# --- The National Archives (UK) --------------------------------------------
# The two wills, read on the page images, 30 November 2026. What each says of each person, and nothing it does not say.
DW, DW_L = "record · TNA PROB 11/1728/64 (will, read 30 November 2026)", "https://discovery.nationalarchives.gov.uk/details/r/D192027"
for n, says in [
    ("Robert D'Arcy", "will signed 2 May 1823, proved 4 July 1827 · “Major General in the Army and Colonel of the Royal Engineers” of Chatham · names his son Joseph and unmarried daughters Jane, Catherine and Charlotte · £7,500 already in trust for “different branches of my family” · names no parent, brother or birthplace"),
    ("Joseph D'Arcy", "“my Son Joseph D'Arcy” in his father's will of 2 May 1823 · executor, and proved it on 4 July 1827"),
    ("Jane D'Arcy", "one of “my unmarried Daughters” in her father's will of 2 May 1823 · to share the personal estate equally with two sisters · named executrix"),
    ("Catherine D'Arcy", "one of “my unmarried Daughters” in the will of Major-General Robert D'Arcy, 2 May 1823 · to share the personal estate equally with two sisters"),
    ("Charlotte D'Arcy", "one of “my unmarried Daughters” in the will of Major-General Robert D'Arcy, 2 May 1823 · to share the personal estate equally with two sisters"),
]:
    rec(n, says, DW, DW_L)

EW, EW_L = "record · TNA PROB 11/1042/171 (will, read 30 November 2026)", "https://discovery.nationalarchives.gov.uk/details/r/D559305"
for n, says, sur in [
    ("Robert, 4th Earl of Holderness Darcy", "will signed 14 February 1778, proved 20 May 1778 · names no child but Amelia · his estates to her and her descendants, and in the last resort to his sister", "DARCY"),
    ("Mary Doublet", "“my dear Wife the Countess” in the 4th Earl's will of 14 February 1778, and “Maria” Countess Dowager of Holderness proving it on 20 May 1778 (her maiden name is not given) · £2,500 a year for life", None),
    ("Lady Amelia Darcy, 12th Baroness Darcy de Knayth and 9th Baroness Conyers", "“my dear Daughter Amelia Marchioness of Carmarthen” in her father's will of 14 February 1778 · £1,000, and the estates for her life", "DARCY, 12TH BARONESS DARCY DE KNAYTH AND 9TH BARONESS CONYERS"),
    ("Caroline Louisa D'Arcy", "“my Sister the Marchioness of Lothian” in the 4th Earl's will of 14 February 1778, not named by forename · £5,000, charged on the North Riding estate", None),
    ("Friederike Susanna Frederica von Schönburg", "“my late Mother Frederica Countess Fitzwalter” in the will of the 4th Earl, 14 February 1778, which says he held an annuity under her will", "VON SCHÖNBURG"),
]:
    rec(n, says, EW, EW_L, sur=sur)
rec("Robert D'Arcy", "entry 203 · 2nd Lt 17 Jan 1776 → Major-General 12 Aug 1819, C.B. · “Died at Chatham, 13 5 1827”",
    "record · Connolly, Roll of Officers of the Corps of Royal Engineers", "https://archive.org/")
rec("Constantine D'Arcy", "entry 335 · “Died at Chatham, 6 5 1805” · christened St Michael, Barbados, 18 Feb 1786",
    "record · Connolly, Roll of Officers of the Corps of Royal Engineers", "https://archive.org/")
rec("Francis D'Arcey", "alias Francis D'Arcy · born Sovell, Galway · served 39th and 45th Foot — a different man",
    "record · TNA WO 97/1144/236", "https://discovery.nationalarchives.gov.uk/")

# --- FindMyPast, 14 September 2026 ------------------------------------------
rec("Constantine D'Arcy", "burial · 9 May 1805, Chatham St Mary the Virgin · “Lt in the royal engineers” · no age",
    "record · Kent Burials, Medway Archives P85/1/79",
    "https://cityark.medway.gov.uk/wwwopacx/wwwopac.ashx?command=getcontent&server=files&value=P085-01-79(1).pdf")
rec("Constantine D'Arcy", "commission · Gentleman Cadet to Second Lieutenant, Corps of Royal Engineers, 1 Feb 1804, vice Harding",
    "record · London Gazette 15707 p.690, Ordnance-Office 4 June 1804",
    "https://www.thegazette.co.uk/London/issue/15707/page/690")
rec("Constantine D'Arcy", "commission · Second Lieutenant to First Lieutenant, Royal Engineers, 1 Mar 1805, vice Dyson — the same page as his father's lieutenant-colonelcy",
    "record · London Gazette 15789 p.351, Ordnance-Office 18 March 1805",
    "https://www.thegazette.co.uk/London/issue/15789/page/351")
rec("Constantine D'Arcy", "death notice · “the son of Col. D'Arcy, chief engineer of Chatham lines; his remains were interred with military honours”",
    "record · Kentish Gazette, 14 May 1805, p.4", "https://www.findmypast.com.au/")
rec("Robert D'Arcy", "described as “Col. D'Arcy, CHIEF ENGINEER OF CHATHAM LINES” — the only record giving him a post as well as a rank",
    "record · Kentish Gazette, 14 May 1805, p.4", "https://www.findmypast.com.au/")
rec("Jane D'Arcy", "christening · 17 March 1788, St Michael, Barbados · father Robt. D'Arcy, mother Jane — a sixth child of Robert and Jean",
    "record · Caribbean Birth & Baptism Index 1590-1928, film 1157925, batch C51395-3", "https://www.findmypast.com.au/")
rec("Frank Hyde D'Arcy", "marriage · 29 September 1863, Lymington, to ANNA MARIA SIMPSON, daughter of R. Salisbury Simpson, of Bengal",
    "record · Thacker's Overland News for India and the Colonies, 3 Oct 1863, p.25", "https://www.findmypast.com.au/")
rec("Anna Maria Simpson", "married FRANK HYDE D'ARCY at Lymington, 29 September 1863 — residence given as Bengal",
    "record · Thacker's Overland News for India and the Colonies, 3 Oct 1863, p.25", "https://www.findmypast.com.au/")
rec("Joseph D'Arcy", "death duty · grant year 1848 · court “PCC and Country Courts” · of Lymington, Hampshire",
    "record · Index to Death Duty Registers 1796-1903, TNA IR 27/284", "https://discovery.nationalarchives.gov.uk/")
rec("John Sanigar", "will · 1822 · CARPENTER, of Oldbury-on-Severn, Thornbury · Consistory Court of Gloucester 1822/194",
    "record · Gloucestershire Wills & Administrations 1801-1858", "https://www.findmypast.com.au/")
rec("Abraham Synegar", "administration · 1813 · CARDMAKER, of Dursley · Consistory Court of Gloucester 1813/8",
    "record · Gloucestershire Wills & Administrations 1801-1858", "https://www.findmypast.com.au/")

# --- Queensland death index, 14 September 2026 -------------------------------
# Run to test a claim in this archive's own tree, not to find somebody new.
rec("Martha Hurford", "death · 23 April 1899, Maryborough · PARENTS JOHN WAKEFIELD and a HUGHES — NOT James Wakefield and Hannah Saniger",
    "record · Queensland death index 1899/C/3288", "https://www.familyhistory.bdm.qld.gov.au/")
rec("Martha Millingen", "death · 19 July 1898 · parents HENRY WAKEFIELD and CATHERINE DUNCAN · née Wakefield, m. Philip Millingen 31 Jul 1887",
    "record · Queensland death index 1898/B/30782", "https://www.familyhistory.bdm.qld.gov.au/")
rec("Martha Wakefield", "marriage · 31 July 1887, to PHILIP MILLINGEN — the only Martha Wakefield marriage in the Queensland index",
    "record · Queensland marriage index 1887/B/11632", "https://www.familyhistory.bdm.qld.gov.au/")
rec("Catherine D'Arcy", "birth · 30 January 1867, Brisbane · MOTHER ELIZA KEELING, FATHER GEORGE LINDESAY D'ARCY · the tree's 1867 Catherine, so the Telegraph's «30 January 1876» of 1939 is a slip of the year",
    "record · Queensland birth index 1867/B/6573", "https://www.familyhistory.bdm.qld.gov.au/")
rec("Edith Blanche Sneyd", "birth · 26 April 1887, Brisbane · registered as EDITH BLANCH SNEYD · MOTHER ELLEN MARION CORBETT, FATHER JOSEPH SAMUEL SNEYD · a baby of the tree's Joseph Samuel and Ellen Marian Corbett, so the tree's birth year «1867» is a slip for 1887",
    "record \u00b7 Queensland birth index 1887/B/38728", "https://www.familyhistory.bdm.qld.gov.au/")
rec("Edith Blanche Sneyd", "death · 2 November 1887, Brisbane · registered as EDITH BLANCHE CORBETT SNEYD · MOTHER ELLEN MARION CORBETT, FATHER JOSEPH SAMUEL SNEYD · six months after her birth",
    "record \u00b7 Queensland death index 1887/B/20313", "https://www.familyhistory.bdm.qld.gov.au/")
rec("Edith Blanche Sneyd", "birth · 30 June 1867 · MOTHER MARGARET McDOWALL, FATHER SAMUEL SNEYD · the 1867 Edith Blanche, a different child from the baby of 1887",
    "record \u00b7 Queensland birth index 1867/B/7303", "https://www.familyhistory.bdm.qld.gov.au/")
rec("Vivian Ernest William Sneyd", "birth · 15 October 1891 · MOTHER ANNIE SPALDING, FATHER THOMAS GEROGE [sic] SNEYD · inside the tree's range of 1890 to 1892, and a year after the «about October 1890» that his age on 4 December 1915 gives; the two are not reconciled here",
    "record \u00b7 Queensland birth index 1891/C/10781", "https://www.familyhistory.bdm.qld.gov.au/")
rec("Robert Mcdowell Sneyd", "birth · 5 June 1863, Brisbane · registered as ROBERT McDOWELL SNEYD · MOTHER MARGARET HYLAND, FATHER SAMUEL SNEYD · inside the tree's range of 1862 to 1864",
    "record \u00b7 Queensland birth index 1863/B/1885", "https://www.familyhistory.bdm.qld.gov.au/")
rec("Roy Sneyd", "birth · 6 November 1899 (registered 1900) · MOTHER JESSIE STEELE, FATHER ROBERT McDOWALL SNEYD — NOT Thomas George Sneyd and Annie Spalding, the parents the tree gives; the date is the tree's own date. The same index has a ROY REGINALD SNEYD, born 30 June 1900, MOTHER ANNIE SPALDING, FATHER THOMAS GEORGE SNEYD (1900/C/4241)",
    "record \u00b7 Queensland birth index 1900/C/7461", "https://www.familyhistory.bdm.qld.gov.au/")
rec("Francis Claudius \"Frank\" Murdoch", "birth · 29 October 1891 · registered as FRANCIS CLAUDIOUS MURDOCK · MOTHER KATHERINE JANE MATSON, FATHER WILLIAM MURDOCK · the tree has the same day and month in 1892",
    "record \u00b7 Queensland birth index 1891/C/5677", "https://www.familyhistory.bdm.qld.gov.au/")
rec("Eva Maud Sneyd", "birth · 17 June 1875, Brisbane (registered 1876) · registered as EVA MAUD DAVIES · MOTHER ELLEN MARY SNEYD, FATHER CHARLES DAVIES · the surname the tree gives, Sneyd, is her mother's maiden name",
    "record \u00b7 Queensland birth index 1876/B/20747", "https://www.familyhistory.bdm.qld.gov.au/")
rec("Arthur Hartley Sneyd", "death · event date 28 September 1916, registered 1922 under the prefix F; no parents and no place are printed · the tree has 20 August 1916 at Pozières",
    "record \u00b7 Queensland death index 1922/F/8216", "https://www.familyhistory.bdm.qld.gov.au/")

# --- The Sussex sisters, 14 September 2026 -----------------------------------
rec("Charlotte D'Arcy", "death · aged 73 · Brighton district, Sussex, Q2 1869 · vol 2B p.152",
    "record · England & Wales Deaths 1837-2007 (GRO index)", "https://www.findmypast.com.au/")
rec("Jane D'Arcy", "death · aged 87 · Brighton district, Sussex, Q1 1875 · vol 2B p.203 — matching a birth of 15 Dec 1787",
    "record · England & Wales Deaths 1837-2007 (GRO index)", "https://www.findmypast.com.au/")
rec("Catherine D'Arcy", "death · aged 86 · Brighton district, Sussex, Q1 1876 · vol 2B p.164 — matching a birth of 10 Dec 1789",
    "record · England & Wales Deaths 1837-2007 (GRO index)", "https://www.findmypast.com.au/")
rec("Catherine D'Arcy", "death notice · \u201cOn the 23rd ult., at BEDFORD SQUARE, BRIGHTON, MISS CATHARINE D'ARCY, aged 86\u201d",
    "record · Horsham, Petworth, Midhurst and Steyning Express, 8 Feb 1876, p.2", "https://www.findmypast.com.au/")
rec("Catherine D'Arcy", "death duty · grant year 1876 · Court of Probate · of Brighton, Sussex",
    "record · Index to Death Duty Registers 1796-1903, TNA IR 27/396", "https://discovery.nationalarchives.gov.uk/")
rec("Jane D'Arcy", "census 1841 · aged 40 · Western Buildings, Brighton, with her sisters Catharine and Charlotte",
    "record · 1841 census HO107/1122 bk8 f.37 p.22 sch.1912", "https://www.findmypast.com.au/")
rec("Catherine D'Arcy", "census 1841 · aged 39 · Western Buildings, Brighton",
    "record · 1841 census HO107/1122 bk8 f.37 p.22 sch.1912", "https://www.findmypast.com.au/")
rec("Charlotte D'Arcy", "census 1841 · aged 35 · Western Buildings, Brighton",
    "record · 1841 census HO107/1122 bk8 f.37 p.22 sch.1912", "https://www.findmypast.com.au/")
rec("Sarah Harmer", "census 1841 · aged 20, born Sussex · Western Buildings, Brighton — servant to the D'Arcy sisters",
    "record · 1841 census HO107/1122 bk8 f.37 p.22", "https://www.findmypast.com.au/")
rec("Jane D'Arcy", "census 1851 · aged 55 · LODGER, UNMARRIED, \u201cFund holder\u201d · BORN BARBADOES · 22 WESTERN COTTAGES, Brighton",
    "record · 1851 census HO107/1646 f.357 p.59 sch.172 (indexed as ARCY)", "https://www.findmypast.com.au/")
rec("Catherine D'Arcy", "census 1851 · aged 50 · LODGER, UNMARRIED, \u201cFund holder\u201d · BORN BARBADOES · 22 WESTERN COTTAGES, Brighton",
    "record · 1851 census HO107/1646 f.357 p.59 sch.172 (indexed as ARCY)", "https://www.findmypast.com.au/")
rec("Charlotte D'Arcy", "census 1851 · aged 40 · LODGER, UNMARRIED, \u201cFund holder\u201d · BORN LYME REGIS, DORSET · 22 WESTERN COTTAGES, Brighton",
    "record · 1851 census HO107/1646 f.357 p.59 sch.172 (indexed as ARCY)", "https://www.findmypast.com.au/")
rec("James Hayward", "census 1851 · aged 61, born Buckinghamshire · LODGING HOUSE KEEPER · Western Cottages, Brighton — the house next door to the D'Arcy sisters",
    "record · 1851 census HO107/1646 f.358 p.60 sch.173", "https://www.findmypast.com.au/")

# --- The Hyde D'Arcys of Milford, 15 September 2026 ---------------------------
rec("Jean Ward", "death notice · “At Chatham, MRS. D'ARCY, THE WIFE OF MAJOR-GEN. D'ARCY, OF THE ROYAL ENGINEERS”",
    "record · Hampshire Chronicle, 24 March 1823, p.3", "https://www.findmypast.co.uk/")
rec("Robert D'Arcy", "described in March 1823 as “MAJOR-GEN. D'ARCY, OF THE ROYAL ENGINEERS” — the earliest record found naming his corps",
    "record · Hampshire Chronicle, 24 March 1823, p.3", "https://www.findmypast.co.uk/")
rec("Catherine Lucy Jane D'Arcy", "baptism · 23 January 1832, Milford · father JOSEPH, “Lt Col RA of MILFORD HOUSE”, mother KATHERINE LUCY ELIZA",
    "record · Hampshire Baptisms (Hampshire Genealogical Society)", "https://www.findmypast.co.uk/")
rec("John Hyde D'Arcy", "baptism · 30 May 1833, Milford · father JOSEPH, “Lt Col RA of Milford House”, mother KATHERINE LUCY",
    "record · Hampshire Baptisms (Hampshire Genealogical Society)", "https://www.findmypast.co.uk/")
rec("John Hyde D'Arcy", "Harrow School Register 1801-1893 · died 1852",
    "record · Britain, School and University Students", "https://www.findmypast.co.uk/")
rec("John Hyde D'Arcy", "death · 28 June 1852, Southampton, aged 19 · reported as far as Dublin",
    "record · Catholic Telegraph, 10 July 1852, p.8; Hampshire Burials", "https://www.findmypast.co.uk/")
rec("Josephine D'Arcy", "baptism · 1836, Milford · father JOSEPH, mother KATHERINE LUCY ELIZA",
    "record · Hampshire Baptisms (Hampshire Genealogical Society)", "https://www.findmypast.co.uk/")
rec("Frank Hyde D'Arcy", "baptism · 22 June 1839, Milford · BORN 14 DECEMBER 1838 AT MADEIRA · father JOSEPH, mother KATHERINE LUCY ELIZA",
    "record · Hampshire Baptisms (Hampshire Genealogical Society)", "https://www.findmypast.co.uk/")
rec("Frank Hyde D'Arcy", "death · 15 June 1868, Worcester, aged 29 · buried PENNINGTON, Hampshire, 20 June 1868",
    "record · England & Wales Deaths 1837-2007; Hampshire Burials; Western Daily Press, 22 June 1868, p.4",
    "https://www.findmypast.co.uk/")
rec("Joseph William D'Arcy", "baptism · 6 July 1841, Milford · father JOSEPH, mother KATHERINE LUCY ELIZA",
    "record · Hampshire Baptisms (Hampshire Genealogical Society)", "https://www.findmypast.co.uk/")
rec("Frank Hamilton Hyde D'Arcy", "baptism · 26 November 1868, Croydon Common St James, Surrey · father FRANK HYDE, “Gentleman”, mother ANNA MARIA, of St James Road — five months after his father's death",
    "record · Surrey Baptisms, Surrey History Centre 2809/1/2 p.204", "https://www.findmypast.co.uk/")
rec("Frank Hamilton Hyde D'Arcy", "death · 1910, Chelmsford, Essex",
    "record · England, Newspaper Death Notices", "https://www.findmypast.co.uk/")
rec("Margaret Maria Isabella D'Arcy", "marriage notice · “At Chatham, CAPTAIN J. M. JONES, of the ROYAL DENBIGH MILITIA, to MISS D'ARCY, ELDEST DAUGHTER OF COL. D'ARCY, OF THE ROYAL ENGINEERS” — at Chatham Church, by the Rev. I. T. Jones",
    "record · Oxford University and City Herald, 1 Nov 1806, p.2; Chester Courant, 11 Nov 1806, p.3",
    "https://www.findmypast.co.uk/")
rec("Robert D'Arcy", "named in November 1806 as “COL. D'ARCY, OF THE ROYAL ENGINEERS” — the earliest record found anywhere giving his corps",
    "record · Oxford University and City Herald, 1 Nov 1806, p.2", "https://www.findmypast.co.uk/")
rec("John Maddock Jones", "marriage notice · “CAPTAIN J. M. JONES, of the ROYAL DENBIGH MILITIA” — married at Chatham Church by the Rev. I. T. Jones, November 1806",
    "record · Chester Courant, 11 Nov 1806, p.3", "https://www.findmypast.co.uk/")
rec("Joseph D'Arcy", "gazetted · Prince Regent's permission to wear the insignia of the SECOND CLASS OF THE IMPERIAL ORDER OF THE LION AND SUN, conferred by the KING OF PERSIA",
    "record · London Gazette, 30 June 1818, in five newspapers within the week",
    "https://www.thegazette.co.uk/")
rec("Richard D'Arcy", "death notice · “At St Helier's, Jersey, RICHARD, THIRD SON of the late LIEUT. COL. D'ARCY, ROYAL ARTILLERY, and LADY CATHERINE, SISTER OF THE PRESENT EARL DE LA WARR, aged 33” · 13 May 1857",
    "record · Saint James's Chronicle, 23 May 1857, p.1; Clare Journal, 28 May 1857", "https://www.findmypast.co.uk/")
rec("Robert D'Arcy", "death notice · “CAPTAIN ROBERT D'ARCY, late of the INDIA COMPANY'S ARMY, son of the late COLONEL D'ARCY of the ROYAL ARTILLERY and LADY CATHERINE” · died Bangor, North Wales, 14 June 1862",
    "record · London Evening Standard and Morning Herald, 25 June 1862", "https://www.findmypast.co.uk/")
rec("Catherine Georgiana West", "named in two death notices as LADY CATHERINE, DAUGHTER OF THE LATE AND SISTER OF THE PRESENT EARL DE LA WARR · wife of Lieut.-Col. Joseph D'Arcy, married at Bath in 1817",
    "record · Saint James's Chronicle, 23 May 1857; London Evening Standard, 25 June 1862", "https://www.findmypast.co.uk/")

# --- Find a Grave, 15 September 2026 -----------------------------------------
# The archive had ZERO of these. All three are deceased; the memorial pages
# name no living relative, which is checked before anything is copied across.
rec("Kenneth Lindsay D'Arcy", "burial · 17 Aug 1927 – 3 Mar 2010, aged 82 · CENTENARY MEMORIAL GARDENS, 353 Wacol Station Road, Brisbane · plot SECRET GARDEN",
    "record · Find a Grave memorial 286540042 · Centenary Memorial Gardens, Brisbane", "https://www.findagrave.com/memorial/286540042")
rec("Audrey Dell D'Arcy", "burial · 1 Nov 1929 – 1 Aug 2022, aged 92 · Centenary Memorial Gardens, Brisbane · plot GARDEN OF REFLECTION, Section E, Site 20 · the Audrey “Dell” Murdoch who married Kenneth Lindsay D'Arcy at Toowoomba in 1952",
    "record · Find a Grave memorial 242573098 · Centenary Memorial Gardens, Brisbane", "https://www.findagrave.com/memorial/242573098")
rec("Christine Hilda D'Arcy-Evans", "burial · 15 Jan 1930 – 10 Aug 2017 · Centenary Memorial Gardens, Brisbane · plot GARDEN OF REFLECTION, Section C, Site 41 · a D'Arcy-Evans in the family's own cemetery, and unknown to this archive",
    "record · Find a Grave memorial 229072083 · Centenary Memorial Gardens, Brisbane", "https://www.findagrave.com/memorial/229072083")
rec("Catherine Georgiana West", "burial · 22 March 1824, BOURN, Cambridgeshire · AGED 36 · “OF BATH” · the Lady Catherine of her sons' death notices, and Joseph D'Arcy's first wife",
    "record · Cambridgeshire Burials (Cambridgeshire and Huntingdonshire FHS)", "https://www.findmypast.co.uk/")
rec("Charlotte D'Arcy", "burial · died 28 MAY 1869 · ST ANDREW'S OLD CHURCH, HOVE, Sussex · Anglican",
    "record · Sussex Burials, TNA RG 37/65/2 p.47", "https://www.findmypast.co.uk/")
rec("Jane D'Arcy", "burial · died 10 JANUARY 1875 · ST ANDREW'S OLD CHURCH, HOVE, Sussex · Anglican · the same page as both her sisters",
    "record · Sussex Burials, TNA RG 37/65/2 p.47", "https://www.findmypast.co.uk/")
rec("Catherine D'Arcy", "burial · died 23 JANUARY 1876 · ST ANDREW'S OLD CHURCH, HOVE, Sussex · the exact date the Horsham paper printed a fortnight later",
    "record · Sussex Burials, TNA RG 37/65/2 p.47", "https://www.findmypast.co.uk/")
# --- A death notice, 29 November 2026 -----------------------------------------
# The date only. The notice names living relatives; none of that is copied.
rec("Jeffrey Murdoch", "death notice · died 29 August 2026",
    "record · My Tributes death notice (The Courier-Mail), listed 19 September 2026",
    "https://www.mytributes.com.au/notice/death-notices/murdoch-jeff/6377045/")
# --- People this archive has documented and never given a record line -------
# 9 October 2026. Asked whether the research reaches the PEOPLE and not just
# the pages, and three did not: each is written up on a page, graded, and
# carried by nothing that would give them an entry of their own. The evidence
# gate reads register.json and checks that every line reaches its person; it
# cannot see a person who was never given a line.
GRO = "record · GRO index of civil registration, via FreeBMD"
FBMD = "https://www.freebmd.org.uk/"
rec("Catherine Sneyd",
    "died aged FOUR · death registered December quarter 1849, STOKE ON TRENT, Staffordshire · GRO index volume 17, page 114 · born Hanley 1845, Staffordshire BMD HAN/007/057, mother's maiden name BIDDULPH · a control across the whole of England and Wales for every Catherine Sneyd death between 1845 and 1852 returns EXACTLY ONE",
    GRO, FBMD)
rec("James Sanigar",
    "married at BRISTOL, December quarter 1852 · GRO index volume 6a, page 155 · the marriage Bristol Archives mentioned unasked, giving his father Thomas's occupation as LABOURER · son of Thomas Sanigar and Martha Golding, and the eleven-year-old of the 1841 household",
    GRO, FBMD)
rec("Laura Sayer",
    "on the same page of the GRO index as James Sanigar's marriage — BRISTOL, December quarter 1852, volume 6a page 155 · almost certainly his wife: Lydia Sinegar's baptism of 1866 names her mother LAURA and gives no surname · the index does not pair spouses before 1912, so the pairing is inferred from the page and not stated by it",
    GRO, FBMD)

# --- Joseph D'Arcy's first family, Westminster, found 22 September 2026 ------
# The two sons the 1857 death notice implied and never named. They were written
# up on /joseph-darcy the day they were found and did not reach the register for
# a day, which left both their person pages saying no record named them.
WBAP = ("record · England Births & Baptisms 1538-1975 (FamilySearch index), "
        "transcripts read on FindMyPast")
rec("George Abbas Kooli D'Arcy",
    "baptised WESTMINSTER, 31 AUGUST 1818, entered as GEORGE ABBAS KOOLY D'ARCY · father JOSEPH D'ARCY · mother KATHARINE GEORGIANA · ABBAS KOOLY is Abbas Qoli, for Prince Abbas Mirza, whom his father had served five years in Persia · the eldest son, never named in either death notice",
    WBAP, "https://www.findmypast.co.uk/")
rec("Robert West D'Arcy",
    "baptised WESTMINSTER, 16 OCTOBER 1820 · father JOSEPH D'ARCY · mother CATHERINE GEORGIANA · WEST is his mother's maiden surname, standing as his middle name",
    WBAP, "https://www.findmypast.co.uk/")
rec("Catherine Georgiana West",
    "named as the mother in both Westminster baptisms · KATHARINE GEORGIANA in 1818, CATHERINE GEORGIANA in 1820 — one woman under two ordinary spellings · the first record to carry her forenames, which the tree had asserted and nothing had tested",
    WBAP, "https://www.findmypast.co.uk/")
# --- the Gazette on George Abbas Kooli D'Arcy, read 9 October 2026 ---------
# Free, official, and never opened for him. The archive had "military records
# for 1840 and 1841" and a death in Devon; the Gazette carries ten notices
# naming him between 1837 and 1859 and they run from Ensign to the government
# of a colony. The OCR is rough - the search index shows "Qeorge", "D'Aroy",
# "Greorge" - so each quotation below is given as the Gazette prints the name.
GZ = "https://www.thegazette.co.uk/"
rec("George Abbas Kooli D'Arcy",
    "ENSIGN, 94TH REGIMENT OF FOOT, by April 1837 \u00b7 a Gazette memorandum exists only to fix his name: \u201cThe Christian names of Ensign D'Arcy, of the 94th Regiment of Foot, are George Abbas Kooli\u201d \u2014 he was eighteen, and the War Office had got it wrong",
    "record \u00b7 The London Gazette, 27 April 1837, issue 19488, p.1079", GZ)
rec("George Abbas Kooli D'Arcy",
    "LIEUTENANT, 26 SEPTEMBER 1839 \u00b7 \u201cEnsign and Adjutant George Abbas Kooli D'Arcy to have the rank of Lieutenant\u201d",
    "record \u00b7 The London Gazette, 26 September 1839, issue 19773, p.1824", GZ)
rec("George Abbas Kooli D'Arcy",
    "CAPTAIN, 12 NOVEMBER 1846 \u00b7 \u201cLieutenant George Abbas Kooli D'Arcy to be Captain, vice Davenport\u201d",
    "record \u00b7 The London Gazette, 12 November 1846, issue 20664, p.4260", GZ)
rec("George Abbas Kooli D'Arcy",
    "MAJOR, 3RD WEST INDIA REGIMENT, 6 JULY 1852 \u00b7 \u201cCaptain George Abbas Kooli d'Arcy, FROM THE 94TH FOOT, to be Major, by purchase, vice Findlay, promoted\u201d \u2014 fifteen years in one regiment, then a transfer to a West India corps",
    "record \u00b7 The London Gazette, 6 July 1852, issue 21336, p.1890", GZ)
rec("George Abbas Kooli D'Arcy",
    "LIEUTENANT-COLONEL, 7 JULY 1854 \u00b7 \u201c3rd West India Regiment, Major George Abbas Kooli D'Arcy, to be Lieutenant-Colonel, by purchase, vice Murray, who retires\u201d \u00b7 gazetted in London on 7 July and again in Edinburgh on 11 July",
    "record \u00b7 The London Gazette, 7 July 1854, issue 21569, p.2119; The Edinburgh Gazette, 11 July 1854, issue 6402, p.601", GZ)
rec("George Abbas Kooli D'Arcy",
    "LISTED 7 JULY 1857 as \u201cLieutenant-Colonel George Abbas Kooli d'Arcy, 3rd West India Regiment\u201d, among officers of mixed rank each carrying a date \u00b7 THE HEADING OVER THAT LIST HAS NOT BEEN READ, so what it conferred is not stated here \u2014 only that he is a Colonel by 1859",
    "record \u00b7 The London Gazette, 14 August 1857, issue 22031, p.2790; The Edinburgh Gazette, 18 August 1857, issue 6728, p.750", GZ)
rec("George Abbas Kooli D'Arcy",
    "GOVERNOR OF THE GAMBIA, 17 JUNE 1859 \u00b7 \u201cColonel George Abbas Kooli D'Arcy to be Governor and Commander-in-Chief in and over Her Majesty's Settlements in the River Gambia\u201d \u2014 gazetted in the same sentence as the new Governor of Hong Kong",
    "record \u00b7 The London Gazette, 17 June 1859, issue 22275, p.2361; The Edinburgh Gazette, 21 June 1859, issue 6920, p.861", GZ)

# --- Morier's Second Journey through Persia, read 11 October 2026 ---------
# The archive has had Joseph D'Arcy's Persian service only from his own
# obituary of 1848, looking back forty years. This is a contemporary
# eyewitness: James Morier was SECRETARY OF THE EMBASSY and travelled with
# him. And once again THE BOOK'S INDEX FOUND HIM when the text search did not.
MOR = ("record \u00b7 James Morier, A Second Journey through Persia, Armenia, and "
       "Asia Minor, to Constantinople, between the years 1810 and 1816 (1818) "
       "\u2014 read in full text, Internet Archive Travel18101816Morier")
MORL = "https://archive.org/details/Travel18101816Morier"
rec("Joseph D'Arcy",
    "HE SAILED TO PERSIA WITH THE BRITISH EMBASSY, AND HERE IS THE PASSENGER LIST \u00b7 the embassy of SIR GORE OUSELEY, His Majesty's Ambassador Extraordinary \u00b7 \u201cOn board the CHICHESTER STORE-SHIP, which accompanied us, were MAJOR (NOW COLONEL) D'ARCY, and MAJOR STONE, OF THE ARTILLERY, WHO DIED IN PERSIA; and TEN PRIVATES OF THE ARTILLERY\u201d \u00b7 written by the embassy's own secretary, who was aboard \u2014 THE FIRST CONTEMPORARY RECORD OF THE PERSIAN SERVICE this archive has had, against an obituary written forty years later",
    MOR, MORL)
rec("Joseph D'Arcy",
    "AND HE WAS SENT TO LOOK AT RUINS \u00b7 the Ambassador dispatched his suite across Persia to record antiquities: Sir William Ouseley to Fasa for the tomb of Cyrus, the Hon. Mr Gordon to Shouster for ancient Susa, Morier himself to Persepolis \u00b7 \u201cCOLONEL D'ARCY PROCEEDED TO FIROUZABAD, WHERE WE HAD HEARD OF SOME REMARKABLE SCULPTURES\u201d \u00b7 an artillery officer sent to draw rock reliefs, which is not how this archive had pictured him",
    MOR, MORL)
rec("Joseph D'Arcy",
    "HE COMMANDED AN ATTACK ON A RUSSIAN POSITION, AND IT IS THE ONLY ACTION OF HIS THIS ARCHIVE HAS \u00b7 Abbas Mirza collected his army at the end of January and marched towards Mogan; 800 Russians with two guns were posted at the village of SULTANBOOT \u00b7 \u201cTHE ATTACK, UNDER THE COMMAND OF COLONEL D'ARCY, TOOK PLACE IN THE MORNING. The Russians, in negligent confidence, were surprised to see A WELL-DIRECTED FIRE OF GRAPE open upon them, WHICH IN A SHORT TIME KILLED 300 OF THEIR MEN; and finding that they had a more skilful enemy to cope with than before, they shut themselves up within the walls of the village; where, after a little negociation, THEY CAPITULATED. ONE OF THE ARTICLES OF CAPITULATION WAS, THAT THEIR HEADS WERE NOT TO BE CUT OFF\u201d \u00b7 the Persians first reported 2,000 killed and 5,000 taken, and admitted to Morier that they had inflated it because \u201cTHIS IS THE FIRST TIME OUR TROOPS HAVE MADE ANY STAND AT ALL AGAINST THE RUSSIANS\u201d \u00b7 THE PASSAGE AS READ CARRIES NO YEAR: thirty thousand characters before it hold no date, and the book covers 1810 to 1816, so this archive does not put a year on it",
    MOR, MORL)
rec("Joseph D'Arcy",
    "AND THE INDEX FOUND HIM AGAIN, FOR THE SECOND TIME IN ONE DAY \u00b7 a full-text search of Morier matched ONE instance of the surname \u2014 THE INDEX ENTRY \u201cD'Arcy, Colonel, 2. 68. 186\u201d \u00b7 all three body passages were missed because the book sets his name in LOWER CASE, \u201cd'Arcy\u201d, and the pattern required a capital D \u00b7 earlier the same day Porter's Copenhagen page had been missed over a LEFT versus RIGHT single quotation mark \u00b7 TWO DIFFERENT CHARACTERS, TWO MISSED PAGES, AND THE INDEX RIGHT BOTH TIMES",
    MOR, MORL)

# --- Sir William Ouseley's Travels, read 11 October 2026 -----------------
# Three volumes by the Ambassador's own brother, who shared a house with him
# at Tabriz. Thirty-four mentions. They turn a line in an obituary into a man.
OUS = ("record \u00b7 Sir William Ouseley, Travels in Various Countries of the East, "
       "more particularly Persia (1819-1823), vols I-III \u2014 read in full text, "
       "Internet Archive dli.ministry.06851, in.ernet.dli.2015.502888, dli.ministry.06853")
OUSL = "https://archive.org/details/dli.ministry.06851"
rec("Joseph D'Arcy",
    "HE WAS THE EMBASSY'S ARTIST, AND SIX PLATES OF A SCHOLARLY WORK ARE HIS \u00b7 Ouseley's preface: \u201cTHE PLATES WHICH CONTRIBUTE MOST HIGHLY TO THE EMBELLISHMENT OF THIS VOLUME have been engraved from drawings made by MY ACCOMPLISHED AND AMIABLE FRIEND, who, while these pages were in the press, has received the reward of promotion due to his services, and is mentioned in the second volume under the title of COLONEL D'ARCY. Those plates are numbered II. IV. V. XI. XVIII, and XX\u201d \u00b7 the engravings are signed \u201cColonel D'Arcy del.\u201d \u00b7 they are the Ambassador's house at RIO DE JANEIRO, a NAUTCH DANCE, the cave temples at ELEPHANTA \u2014 \u201cportraits of some gentlemen, actually present, which Major D'Arcy has introduced, sufficiently indicate the relative proportions\u201d \u2014 a WELL NEAR BUSHEHR with mount Halilah behind it, the great Sasanian sculpture at SHAPUR, and a mountain pass",
    OUS, OUSL)
rec("Joseph D'Arcy",
    "AND OUSELEY PREFERRED HIS DRAWING TO HIS OWN \u00b7 at the monument he calls the grave of Solomon's Mother: \u201cI sketched its general appearance FROM THE SAME SPOT WHERE COLONEL D'ARCY HAD MADE A VIEW; and he having favoured me with his drawing, the reader will, no doubt, be pleased that I HAVE PREFERRED IT TO MY OWN, as the subject of Pl. LI\u201d \u00b7 elsewhere \u201cMajor D'Arcy, who delineated them on the spot, has been, AS USUAL, MOST SUCCESSFUL\u201d",
    OUS, OUSL)
rec("Joseph D'Arcy",
    "HE DID EPIGRAPHIC FIELDWORK TOO \u00b7 of a Pahlavi inscription cut between a Sasanian prince and queen: \u201cALTHOUGH ASSISTED BY MAJOR D'ARCY IN IMPRESSING EVERY FORM OF THE LETTERS ON PAPER SLIGHTLY WETTED for the purpose, and applied to the very stone, so much effaced and corroded was the inscription that I cannot lay a satisfactory imitation of it before the reader\u201d \u00b7 and at Isfahan he drew the poet KAZEM WALEH, aged eighty and composing his own epitaph, who objected until flattered, then \u201ctried them all on his head, and when satisfied with one as sufficiently becoming, SAT MOST COMPLACENTLY WHILE COLONEL D'ARCY FINISHED AN ADMIRABLE LIKENESS\u201d",
    OUS, OUSL)
rec("Joseph D'Arcy",
    "THE DAY HE ENTERED ABBAS MIRZA'S SERVICE, WHICH IS WHY HIS SON WAS CALLED ABBAS KOOLY \u00b7 NOVEMBER 1811, at Tehran \u00b7 Captain Lindesay arrived from Tabriz, \u201cwhere he had commanded, and admirably trained, according to the English discipline, A TROOP OF PERSIAN HORSE-ARTILLERY, IN THE SERVICE OF ABBAS MIRZA\u201d \u00b7 \u201cIt was the Ambassador's wish, IN CONSEQUENCE OF THAT PRINCE'S REQUEST, to have immediately sent MAJOR D'ARCY AND MAJOR STONE, along with Captain Lindesay to Tabriz; BUT THE KING WOULD NOT CONSENT that any of those officers should leave Tehran WITHOUT KHELAATS, OR DRESSES OF HONOUR\u201d \u00b7 they were duly \u201chonoured by the king with khelaats\u2026 and PROCEEDED TO JOIN THE ARMY OF ABBAS MIRZA, THE PRINCE ROYAL, AT TABRIZ\u201d",
    OUS, OUSL)
rec("Joseph D'Arcy",
    "AND AT TABRIZ HE COMMANDED THE BRITISH OFFICERS \u00b7 Ouseley, June 1812: \u201cI was accommodated with a room at the house of MY FRIEND MAJOR D'ARCY, WHO, AS SENIOR OFFICER, COMMANDED IN THE MILITARY DEPARTMENT\u201d \u00b7 the others at Tabriz were Major Stone, MAJOR CHRISTIE, Captain Lindesay, Lieutenant George Willock and Mr Campbell the Prince's surgeon \u00b7 two RUSSIAN envoys sent to treat with the Ambassador LODGED IN D'ARCY'S HOUSE, as did a French officer \u00b7 on 23 JUNE 1812 an earthquake shook the table Ouseley was writing at in that house, and D'Arcy told him of an earlier one that killed eighty thousand and threw up \u201cseveral hills of sulphur and arsenick\u201d \u00b7 Ouseley left for Constantinople FROM D'ARCY'S HOUSE on 1 JULY 1812",
    OUS, OUSL)
rec("Joseph D'Arcy",
    "ONE DATE IN THESE VOLUMES DOES NOT ADD UP AND IS NOT BEING SMOOTHED \u00b7 a footnote in volume I says the Firuzabad sculptures \u201cwere examined IN THE SUMMER OF 1814, by MAJOR D'ARCY, WHO WENT FROM SHIRAZ TO FIRUZABAD, while Mr Gordon, Major Stone, and I were detached by the Ambassador into different parts of Persia\u201d \u00b7 BUT the narrative places that dispersal in 1811, and OUSELEY HIMSELF LEFT PERSIA ON 1 JULY 1812 \u00b7 either the footnote's year is a slip or a misprint for 1811, or it records a SECOND visit after the embassy had gone \u00b7 THIS ARCHIVE DOES NOT PICK ONE",
    OUS, OUSL)

# --- a candidate marriage for the Oswestry Olivers, 11 October 2026 -------
# Graded as a candidate and nothing more. The forenames and the parish fit,
# the dates fit and the ages fit, and NOTHING LINKS IT TO THE BAPTISMS except
# those fits. David and Mary are two of the commonest names on this border.
LLAN = ("record \u00b7 Shropshire Parish Registers, Diocese of St Asaph \u2014 the printed "
        "Llanyblodwel register, read in full text, Internet Archive "
        "shropshireparish03asapshro")
LLANL = "https://archive.org/details/shropshireparish03asapshro"
rec("David Oliver",
    "A CANDIDATE MARRIAGE, AND IT IS CALLED A CANDIDATE \u00b7 \u201c1772, June 12. DAVID OLIVER OF OSWESTRY P: BAC: & MARY OWENS SP: \u2026 lic: mar\u201d, in the printed register of LLANYBLODWEL \u00b7 WHAT FITS: he is of Oswestry parish, where the Oliver baptisms are; the forename pair matches the \u201cDavid Oliver & Mary\u201d of those baptisms; a marriage in 1772 sits properly before Dianna in 1777, Elizabeth in 1782 and David in 1789; and a man buried at Oswestry in 1808 aged 59 was about twenty-three in 1772 \u00b7 WHAT DOES NOT: NOTHING LINKS THIS ENTRY TO THOSE BAPTISMS EXCEPT THOSE FITS. David Oliver and Mary are two of the commonest names on this border, and the same eight volumes hold David Olivers at Blodwell, Trefyrclawdd, Pentreshanel, Sweeney and Willow Street across a century \u00b7 IF IT IS THE RIGHT MARRIAGE, Elizabeth Margaret Oliver's mother was MARY OWENS and the Sneyd line gains a surname. IT IS NOT YET THE RIGHT MARRIAGE; IT IS THE ONLY CANDIDATE",
    LLAN, LLANL)
rec("David Oliver",
    "AND THE CANDIDATE IS THE ONLY ONE, WHICH IS THE CONTROL \u00b7 all eight printed St Asaph volumes were searched for every marriage of a DAVID OLIVER \u00b7 between 1765 and 1782 there is exactly ONE, the Llanyblodwel entry above \u00b7 the only other in the series is \u201c1799, May 10. David Oliver, bac: & ANNE MORRIS, sp:\u201d, which is the wrong wife and the wrong decade \u00b7 so the shortlist is one long, and that is worth as much as the entry itself",
    LLAN, LLANL)

# --- the Madeley register, located but not read, 11 October 2026 ---------
# The Staffordshire Parish Register Society printed Madeley. The volume is on
# the Internet Archive and is LENDING-RESTRICTED: the text returns 401 and a
# borrow needs an account this archive will not make. What is below came out
# of the PUBLIC SEARCH SNIPPETS, which is all that can be had for nothing, and
# it is recorded with that limit stated because the snippets CARRY NO YEARS.
SPRS = ("record \u00b7 Staffordshire Parish Register Society, the printed Madeley "
        "register \u2014 Internet Archive staffordshirepar0000mrnw, lending-restricted, "
        "read only through its public search snippets")
SPRSL = "https://archive.org/details/staffordshirepar0000mrnw"
rec("William Sneyd",
    "HE IS IN THE PRINTED MADELEY REGISTER, AND DESCRIBED AS THIS ARCHIVE DESCRIBES HIM \u00b7 a public search snippet of the Staffordshire Parish Register Society's Madeley volume reads \u201c13 MARGARET D. OF WILLIAM SNEYD, WEAVER . 26 John Bourne 1 Margaret d. of William Sneyd 6 Thomas s. of\u2026\u201d, and another \u201cbapt. July 19 THOMAS S. OF WILLIAM SNEYD OF GT. MADELEY\u201d \u00b7 THE WORD \u2018WEAVER\u2019 IS THE MATCH: this archive already had Samuel Sneyd baptised at Madeley All Saints on 4 June 1781, father WILLIAM SNEYD, WEAVER \u00b7 CAUTION, AND IT IS NOT A SMALL ONE: the snippets carry NO YEARS, so a Margaret and a Thomas cannot yet be placed as Samuel's sisters and brother, only as children of a William Sneyd, weaver, in the same parish \u00b7 the volume itself returns 401 without a borrow",
    SPRS, SPRSL)
rec("Samuel Sneyd",
    "AND MADELEY HAS TWO HALVES, WHICH NOBODY HERE HAS NOTED \u00b7 the printed register distinguishes GREAT MADELEY from LITTLE MADELEY \u2014 \u201cLeak of L. Madeley\u201d against \u201cWilliam Sneyd of Gt. Madeley\u201d \u00b7 this archive records his baptism at \u201cMadeley All Saints\u201d and has never said which township the family lived in \u00b7 A PLACE THIS ARCHIVE HAS BEEN TREATING AS ONE IS TWO, which is the same trap as the two Ingouvilles and the two Kingswoods",
    SPRS, SPRSL)

# --- Oswestry in print, and two Queensland almanacs, 11 October 2026 ------
# The same method as the D'Arcy run, turned on the Sneyd/Oliver and Wakefield
# lines at David's asking.
OSW = ("record \u00b7 Shropshire Parish Registers, Diocese of St Asaph \u2014 the printed "
       "Oswestry registers, read in full text, Internet Archive shropshireparish06asapshro "
       "and shropshireparish07asapshro")
OSWL = "https://archive.org/details/shropshireparish06asapshro"
rec("David Oliver",
    "A COOPER OF CROSS STREET, OSWESTRY \u00b7 the printed parish register gives him an occupation and an address this archive did not have \u00b7 BURIED AT OSWESTRY 21 JUNE 1808, AGED 59, which puts his birth about 1749",
    OSW, OSWL)
rec("Elizabeth Margaret Oliver",
    "HER BAPTISM IN A SECOND, INDEPENDENT TRANSCRIPTION \u00b7 \u201cMay 19. Elizabeth, d. of DAVID OLIVER, CROSS ST., & MARY, b. 7 \u2026 bap.\u201d, under the year 1782 \u00b7 the baptism date, the parents and the year all match what this archive took from FindMyPast \u2014 BUT THE PRINTED TRANSCRIPT SAYS SHE WAS BORN ON THE 7TH AND FINDMYPAST'S INDEX SAYS THE 17TH \u00b7 one digit, two transcriptions of one entry, and no way to choose between them without the register itself",
    OSW, OSWL)
rec("Elizabeth Margaret Oliver",
    "SIBLINGS, AND THE FIRST THIS ARCHIVE HAS HAD \u00b7 the same parents at Oswestry baptise DIANNA on 23 MARCH 1777 and DAVID on 12 JULY 1789, the latter entered as \u201cs. of David Oliver, COOPER, Cross Street, & Mary\u201d \u00b7 a family of at least three children in one street",
    OSW, OSWL)
rec("Samuel Sneyd",
    "HIS MARRIAGE IS NOT IN THE PRINTED OSWESTRY REGISTER, AND THAT PROVES NOTHING \u00b7 the eight printed St Asaph volumes carry 581 Oswestry marriages, and the only Sneyds in any of them are GENTRY SNEYDS OF BISHTON, Staffordshire, with no connection shown to this family \u00b7 BUT THE PRINTED MARRIAGE RUN ENDS IN 1808 and the marriage to Elizabeth Oliver is placed about 1809 \u2014 THE TRANSCRIPT STOPS ONE YEAR SHORT, so the absence is coverage and not evidence",
    OSW, "https://archive.org/details/shropshireparish07asapshro")

SLAT = "https://archive.org/details/SlatersQueenslandAlmanac1904"
rec("Jabez Wakefield",
    "\u201cAN OLD RESIDENT AND EX-MAYOR OF ROCKHAMPTON\u201d \u00b7 his name stands in the obituary list of Slater's Queensland Almanac for 1904, under the 7th of February, among the deaths of the previous year \u00b7 this archive already held his death as 8 FEBRUARY 1903 from the Queensland register, so the two agree to a day \u2014 WHAT IS NEW IS THE OFFICE: he had been MAYOR OF ROCKHAMPTON, which no page here has ever said",
    "record \u00b7 Slater's Queensland Almanac 1904, obituary list", SLAT)
rec("Hiram Wakefield",
    "A TIMBER MERCHANT WHO TOOK APPRENTICES \u00b7 the Aldine History of Queensland of 1888 twice describes men who \u201centered the employ of HIRAM WAKEFIELD, TIMBER MERCHANT\u201d and \u201clearned his trade with Mr. Hiram Wakefield\u201d in Brisbane \u00b7 and in 1868 Slater's lists him running a TWO-HORSE COACH between BRISBANE AND SANDGATE via German Station",
    "record \u00b7 The Aldine History of Queensland (1888) and Slater's Queensland Almanac 1868",
    "https://archive.org/details/SlatersQueenslandAlmanac1868")
rec("Hiram Wakefield",
    "AND A PUBLIC MAN FOR TWENTY YEARS \u00b7 \u201cHIRAM WAKEFIELD, Esq., J.P.\u201d stands as a TRUSTEE and later DIRECTOR in Slater's Queensland Almanac for 1882, 1883, 1884, 1885, 1886, 1887, 1890 and 1891, beside Hon. James Swan M.L.C., George Hall and JAMES R. DICKSON, later Premier of Queensland \u00b7 in 1889 and 1890 he sits on a board with the Mayor of Brisbane \u00b7 THE 1888 VOLUME CALLS HIM \u201cM.L.A.\u201d AND EVERY OTHER YEAR CALLS HIM \u201cJ.P.\u201d: one reading against eight, recorded as a discrepancy and NOT as a seat in the Assembly",
    "record \u00b7 Slater's Queensland Almanac, the volumes for 1882-1891",
    "https://archive.org/details/SlatersQueenslandAlmanac1887")

# --- Phillimore's printed Gloucestershire marriages, 11 October 2026 ------
PHIL = ("record \u00b7 Phillimore, Gloucestershire Parish Registers: Marriages, "
        "six volumes read in full text \u2014 Internet Archive gloucestershirep15phil "
        "and others")
PHILL = "https://archive.org/details/gloucestershirep15phil"
rec("John Saniger",
    "THE SURNAME'S HOME PARISH LOOKS LIKE STONE, NOT BERKELEY \u00b7 across six printed volumes of Gloucestershire marriage registers the name appears THIRTY-SIX TIMES, and TWENTY of them are at STONE, the parish adjoining Berkeley, in the 1670s to 1690s \u2014 Morice Saniger & Margarett Heskins, Samuell Sanigar & Mary Morgan, William Sanigar & Bridget Bayley, John Cole & Elizabeth Sanigar, Richard Jones & Mary Sanigar \u00b7 the rest are at THORNBURY, CAM and DURSLEY \u00b7 THIS IS SURNAME DISTRIBUTION AND NOT DESCENT: not one of the thirty-six is shown here to be a relative, and none is a John marrying a Lydia",
    PHIL, PHILL)

# --- Porter's History of the Corps of Royal Engineers, read 11 October ----
# The archive already cited "Porter's station list" for the Barbados posting
# and had never read the rest of him. The index alone gives three campaigns.
POR = ("record \u00b7 Whitworth Porter, History of the Corps of Royal Engineers, "
       "vol. I (Longmans, 1889) \u2014 read in full text, Internet Archive "
       "historyofcorpsof0001whit")
PORL = "https://archive.org/details/historyofcorpsof0001whit"
rec("Robert D'Arcy",
    "PORTER'S INDEX GIVES HIM THREE CAMPAIGNS \u00b7 \u201cD'ARCY, ROBERT, at second siege of MINORCA, 209, 216; COPENHAGEN, 243; WALCHEREN, 248\u201d \u00b7 this archive had cited Porter only for a station list and had never read the book \u00b7 all three have now been read; the Copenhagen page took a second pass to find, for the reason given below",
    POR, PORL)
rec("Robert D'Arcy",
    "THE SECOND SIEGE OF MINORCA, 1781-82, AS A LIEUTENANT \u00b7 the Duc de Crillon landed on 19 August 1781 to besiege Fort St Philip's \u00b7 Lieutenant-Colonel Brewse held the post of Chief Engineer in the island, and \u201cunder him were Captain Gilbert Townshend, and LIEUTENANTS ROBERT D'ARCY, W. Johnston, J. R. Douglas, C. Shipley, and J. Fiddes\u201d \u00b7 a garrison of about 3,000 under General Murray as Governor \u2014 ONE OF SIX ENGINEER OFFICERS INSIDE A FORTRESS THAT WAS BESIEGED FOR SIX MONTHS",
    POR, PORL)
rec("Robert D'Arcy",
    "COMMANDING ROYAL ENGINEER AT WALCHEREN, 1809 \u00b7 an army of nearly 40,000 under the Earl of Chatham, divided into five corps, \u201cthe largest and most important\u201d being Sir Eyre Coote's, sent to take Walcheren and the fortress of Flushing \u00b7 \u201cTHE COMMANDING ROYAL ENGINEER WITH THIS CORPS WAS LIEUTENANT-COLONEL R. D'ARCY\u201d \u00b7 HIS SON JOSEPH'S OBITUARY SAYS JOSEPH WAS AT THE TAKING OF WALCHEREN TOO \u2014 the father commanding the Engineers of the main corps, the son a Royal Artillery officer of twenty-nine, and neither record mentions the other",
    POR, PORL)
rec("Robert D'Arcy",
    "PUT UNDER ARREST AT FLUSHING, AND THE REASON IS A CHARACTER PORTRAIT \u00b7 Colonel Fyers, wounded in the chest by a musket ball, ordered the senior engineer in the trenches to deliver a written report each morning \u00b7 the Brigade-Major's account: \u201cThe first morning, COLONEL D., AN OLD MAN BEYOND SIXTY, refused compliance, saying HE HAD OTHER THINGS TO DO, and no solicitation could prevail on him to write a single line\u201d \u00b7 the third morning he declined again, \u201cSAYING IT WAS ALL NONSENSE\u201d, and denied his superior's right to demand a report \u201cBECAUSE SOME THIRTY OR FORTY YEARS PREVIOUSLY HE HAD BEEN SENIOR TO COLONEL F.\u201d \u00b7 arrested, and after the preliminaries of a court-martial \u201cColonel D'Arcy thought better of it, made his apologies, was released, and ever after furnished his report\u201d \u00b7 Porter names him in a footnote; the narrative calls him only Colonel D.",
    POR, PORL)
rec("Robert D'Arcy",
    "AND AN AGE THAT DOES NOT FIT THE TREE \u00b7 the Brigade-Major calls him \u201cAN OLD MAN BEYOND SIXTY\u201d at Flushing in AUGUST 1809, which puts his birth BEFORE ABOUT 1749 \u00b7 THE FAMILY TREE SAYS 1751, which would have made him fifty-eight that summer \u00b7 this is an eyewitness impression recorded by one officer and printed eighty years later, NOT A REGISTER, and it is graded accordingly \u2014 but it is the second thing this archive has found that sits badly with 1751, and the tree's 1751 is itself only arithmetic from an age on a burial register",
    POR, PORL)
rec("Robert D'Arcy",
    "COMMANDING ENGINEER OF THE COPENHAGEN EXPEDITION, 1807, UNDER THE FUTURE DUKE OF WELLINGTON \u00b7 the force sailed from Yarmouth Roads on 27 July with 20,000 men \u201cunder the command of MAJOR-GENERAL SIR ARTHUR WELLESLEY\u201d, and \u201cTHE ENGINEERS CONSISTED OF LIEUTENANT-COLONEL R. D'ARCY, COMMANDING ENGINEER; Captains R. Fletcher, J. F. Birch and S. R. Chapman; Second Captains C. W. PASLEY, H. Goldfinch and C. S. Rhodes; First Lieutenant G. Collyer\u201d \u00b7 Copenhagen was bombarded from 2 September and the Danish fleet seized \u00b7 TWO OF THE MEN UNDER HIM BECAME FAMOUS: Richard Fletcher was Wellington's chief engineer in the Peninsula and died at San Sebastian, and Charles Pasley founded the school of military engineering at Chatham, WHERE D'ARCY HIMSELF DIED AS COMMANDANT TWENTY YEARS LATER",
    POR, PORL)
rec("Robert D'Arcy",
    "AND THE BOOK'S OWN INDEX IS WHAT FOUND IT \u00b7 a first pass over Porter's full text matched seven instances of the surname AND MISSED THIS ONE, because the scanner had set it \u201cD\u2018Arcy\u201d with a LEFT single quotation mark where every other instance uses a right one \u00b7 THE SEARCH WAS WRONG AND THE INDEX WAS RIGHT: Porter's own entry says \u201cCopenhagen, 243\u201d, which is why anybody went looking for a page the text search had already declared absent \u00b7 AN INDEX IS A CONTROL ON A FULL-TEXT SEARCH, and this archive will take that lesson into every book it reads this way",
    POR, PORL)


# --- the Colonial Office List for 1877, read 11 October 2026 ---------------
# A full biographical notice, official and free. One editorial choice is
# recorded here: the 1877 entry describes the Marabout invasion in racial
# language of its period. The military facts are given below and that phrase
# is not reproduced, because nothing in this family's history turns on it.
COL77 = ("record \u00b7 The Colonial Office List for 1877, 16th Publication, "
         "biographical notices \u2014 Internet Archive colonial-office-list-1877")
COL77L = "https://archive.org/details/colonial-office-list-1877"
rec("George Abbas Kooli D'Arcy",
    "HIS WHOLE CAREER, IN THE COLONIAL OFFICE'S OWN WORDS \u00b7 \u201cadjutant of the 94th regiment for three years, IN WHICH CORPS HE SERVED 16 YEARS \u00b7 AUTHOR OF A WORK ON \u2018LIGHT INFANTRY DRILL\u2019 \u00b7 commanded the 3rd West India regiment for several years \u00b7 served in the SOUTHERN MAHRATTA AND SAWANT-WARREE CAMPAIGN, E.I., 1845-6, UNDER BRIGADIER OUTRAM \u00b7 was AIDE-DE-CAMP AND ASSISTANT PRIVATE SECRETARY TO FIVE SUCCESSIVE GOVERNORS OF BOMBAY, and also to General Sir Willoughby Cotton when he commanded the Bombay army \u00b7 SOLD OUT IN 1858\u201d \u2014 and he wrote a book",
    COL77, COL77L)
rec("George Abbas Kooli D'Arcy",
    "GOVERNOR AND COMMANDER-IN-CHIEF OF THE GAMBIA, JUNE 1859, and what he did there \u00b7 \u201corganised a successful expedition against the powerful robber-king of BADDIBOO, on which occasion he received THE THANKS OF THE SECRETARY OF STATE \u00b7 commanded the Gambia militia artillery in the field, and was present at THE BATTLE OF SABBA, 21ST FEB. 1861\u201d \u00b7 he left the Gambia in JANUARY 1867",
    COL77, COL77L)
rec("George Abbas Kooli D'Arcy",
    "TUBABECOLONG, 1866, AND A VICTORIA CROSS WON BESIDE HIM \u00b7 when Marabout forces invaded the ceded mile and besieged a British town, he embarked at FORTY-EIGHT HOURS' NOTICE and carried their entrenched position \u00b7 TWO OFFICERS WERE KILLED AT HIS SIDE, Lieutenants Kelly and Jenkins of the 4th West India Regiment, with four soldiers, two volunteers, four of the native contingent and 61 of all ranks badly wounded \u00b7 \u201cPRIVATE SAMUEL HODGE, WHO FOLLOWED COLONEL D'ARCY THROUGH THE STOCKADE, RECEIVED THE VICTORIA CROSS\u201d \u2014 Hodge was among the first black soldiers to be awarded it \u00b7 on leaving, the European merchants gave him an address and a SWORD OF HONOUR WORTH \u00a3120, \u201cfor devoted bravery at the storming of Tubabecolong\u201d",
    COL77, COL77L)
rec("George Abbas Kooli D'Arcy",
    "GOVERNOR OF THE FALKLAND ISLANDS, 1870 \u00b7 RETIRED, 1876 \u00b7 the Colonial Office's own list of Falkland governors runs \u201cW. F. C. Robinson, 1866 \u00b7 COLONEL D'ARCY, 1870 \u00b7 T. F. Callaghan, 1876\u201d, and its list of Gambia governors \u201c1852 Colonel L. S. O'Connor \u00b7 1859 COLONEL G. A. K. D'ARCY \u00b7 1866 Admiral C. G. E. Patey\u201d \u2014 TWO COLONIES AND AN OCEAN APART, confirmed from the department that appointed him",
    COL77, COL77L)
rec("Robert West D'Arcy",
    "HIS BROTHER WAS IN BOMBAY WHEN HE MARRIED THERE \u00b7 George Abbas Kooli D'Arcy was aide-de-camp and assistant private secretary to five successive GOVERNORS OF BOMBAY and served in the Southern Mahratta campaign of 1845-6 \u00b7 Robert West married ANNIE HEWISH ADAMS AT BOMBAY ON 20 JANUARY 1846 \u00b7 THIS IS AN OBSERVATION AND NOT A RECORD OF ANYTHING: no source yet places the two brothers in the same room, only in the same presidency in the same months",
    COL77, COL77L)

# --- the Army Lists of the American War, read 11 October 2026 -------------
# The 1866 tradition's first checkable claim, tested in the official lists of
# general and field officers. The two SONS are both there and both match. The
# FATHER is not in any of them. Four volumes, each naming colonels 230-312
# times, and no Colonel D'Arcy in any.
AL83 = ("record \u00b7 A List of the Officers of the Army, 1783, read in full text "
        "\u2014 Internet Archive listofofficersof00grea_1")
AL83L = "https://archive.org/details/listofofficersof00grea_1"
ALW = ("record \u00b7 A List of the General and Field-Officers as they rank in the Army, "
       "the volumes for 1775, 1776 and 1778, each read in full text "
       "\u2014 Internet Archive listofgeneralfie00grea_3, _2 and listofgeneralfie00grea")
rec("Robert D'Arcy",
    "IN THE CORPS OF ENGINEERS IN THE ARMY LIST OF 1783, among the lieutenants, in a block of officers all dated 17 JANUARY 1776 \u00b7 the spelling there is D'ARCEY \u00b7 THIS IS THE SAME DATE THIS ARCHIVE ALREADY HELD for his first commission from the Army Lists of 1778 and 1781, printed again seven years later and reached independently",
    AL83, AL83L)
rec("Robert D'Arcy",
    "HIS BROTHER IS REAL, AND THE 1866 TRADITION GOT HIM RIGHT \u00b7 the Army List of 1783 carries CONSTANT[INE] D'ARCEY, 12 July, among the FIRST LIEUTENANTS OF THE ROYAL REGIMENT OF ARTILLERY \u2014 which is exactly what the tradition said: \u201cConstantine, Lieut. R.A.\u201d \u00b7 the two sons it names are therefore both documented, in one volume, in the two corps it gives them",
    AL83, AL83L)
rec("Robert D'Arcy",
    "AND THE COLONEL IS NOT THERE \u00b7 THE FATHER THE SAME TRADITION DESCRIBES \u2014 a Colonel d'Arcy who \u201ccommanded a regiment during the American War\u201d and was \u201ckilled in action\u201d \u2014 DOES NOT APPEAR IN THE ARMY LISTS OF 1775, 1776, 1778 OR 1783. Those volumes are lists of GENERAL AND FIELD OFFICERS and they use the word Colonel 230, 235, 245 and 312 times respectively, so they are not silent about colonels. The only officers of the surname in any of them are FRANCIS D'ARCY, JOHN POMEROY D'ARCY, a GEORGE and a JOHN in the indexes, and the two brothers above. "
    "THREE GAPS KEEP THIS SHORT OF A DISPROOF and are stated rather than buried: a colonel of a PROVINCIAL or LOYALIST corps need not appear in these lists, nor need one on the IRISH ESTABLISHMENT, and \u201cColonel\u201d may have been a local or courtesy rank. What can be said is that the tradition is CORROBORATED EXACTLY WHERE IT NAMES TWO MEN THIS ARCHIVE CAN FIND, and UNSUPPORTED EXACTLY WHERE IT WOULD PROVE THE NOBLE DESCENT",
    ALW, "https://archive.org/details/listofgeneralfie00grea")

# --- Notes and Queries, 1 December 1866, found 11 October 2026 -------------
# A query signed by a correspondent asking who Robert D'Arcy's grandfather
# was, printed with the family's own tradition attached. It is the EARLIEST
# KNOWN STATEMENT of the Yorkshire/Holderness descent the modern tree repeats
# as fact - and in 1866 the family already said the proof had been lost in a
# shipwreck. Nobody answered it: a full-text search of the Internet Archive
# for "Commandant of Chatham" returns this query and no reply.
NQ = ("record \u00b7 Notes and Queries, 3rd Series, Vol. X, 1 December 1866, p.431 "
      "\u2014 read in the open scans, Internet Archive notesqueries310unse")
NQL = "https://archive.org/details/notesqueries310unse"
rec("Robert D'Arcy",
    "\u201cDIED COMMANDANT OF CHATHAM IN 1827\u201d \u00b7 the post, not just the rank, in a printed query of 1866 asking who his grandfather was",
    NQ, NQL)
rec("Robert D'Arcy",
    "THE FAMILY'S OWN TRADITION, PRINTED IN 1866 AND LABELLED AS TRADITION BY THE MAN WHO PRINTED IT \u00b7 \u201cColonel d'Arcy, A BRANCH OF THE HOLDERNESS FAMILY FROM YORKSHIRE, commanded a regiment during the American War. He was KILLED IN ACTION, leaving two sons: 1. Robert, Major-General R.E. 2. CONSTANTINE, Lieut. R.A., DIED S.P. On his voyage to America Colonel d'Arcy and his family were WRECKED. They lost all their baggage and papers, which, it is believed, would have proved their noble descent.\u201d \u00b7 THIS IS LORE AND IS GRADED AS LORE: the correspondent was ASKING for the grandfather because he could not prove it, the excuse for the missing evidence is inside the story, and a search of the Internet Archive's full text finds NO REPLY ever printed. It is the oldest version of the Yorkshire claim this archive has, and it is 159 years older than the family tree that states it as fact",
    NQ, NQL)
rec("Robert D'Arcy",
    "MINORCA, NOVEMBER 1798 · at Citadella «a battery for a few field-pieces was constructed against it in the night by the artificers under Captain D'Arcy, R.E., and after firing a few shots the place surrendered on the 15th November» · the passage gives no forename; the same book lists Captain Robert D'Arcy at Minorca",
    "record · T. W. J. Connolly, The History of the Corps of Royal Sappers and Miners, vol. I (1855), p.113 — read in the open scans, Internet Archive historycorpsroy00conngoog",
    "https://archive.org/details/historycorpsroy00conngoog")
rec("George Abbas Kooli D'Arcy",
    "\u201cTHE PRESENT REPRESENTATIVE OF THE FAMILY \u00b7 Colonel George Abbas Kooli d'Arcy, Governor and Commander-in-Chief of the Gambia, who, THROUGH HIS MOTHER, CLAIMS DESCENT FROM EDWARD III (vide Burke's Royal Families)\u201d \u00b7 his mother was Catherine Georgiana West \u00b7 arms given as \u201cAzure, semee of cross crosslets, and three cinquefoils, argent\u201d, crest \u201ca spear broken or, banded gules\u201d \u2014 a CLAIM reported in 1866, not a pedigree proved",
    NQ, NQL)
rec("George Abbas Kooli D'Arcy",
    "A SECOND GOVERNORSHIP, AND THE ARCHIVE HAD NEITHER \u00b7 \u201cColonel George Abbas Kooli D'Arcy: GOVERNOR OF THE FALKLAND ISLANDS 1870-1876\u201d \u00b7 he is listed again among colonial governors after Luke Smythe O'Connor \u2014 so the Gambia from 1859 and the Falklands from 1870, two colonies and the width of the Atlantic between them",
    "record \u00b7 a Falkland Islands bibliography and Henige, Colonial Governors from the Fifteenth Century to the Present, both indexed in the Internet Archive's full text",
    "https://archive.org/search?query=%22Abbas+Kooli%22&sin=TXT")
rec("George Abbas Kooli D'Arcy",
    "ADJUTANT, 94TH FOOT, in the monthly Army Lists of 1840 \u00b7 \u201cAdj. Geo. Abbas Kooli [D']Arcy\u201d in both the January-June and July-December volumes \u2014 THESE ARE THE \u201cMILITARY RECORDS FOR 1840 AND 1841\u201d this archive had as a bare mention and had never identified",
    "record \u00b7 The Army List [British Army] 1840, monthly, January-June and July-December",
    "https://archive.org/details/monthly-army-list-1840-jan")
rec("George Abbas Kooli D'Arcy",
    "HIS CAPTAINCY PRINTED TWICE \u00b7 \u201cLieutenant George Abbas Kooli D'Arcy to be Captain, vice Davenport\u201d also appears in a trade paper \u2014 an independent printing of the Gazette notice of November 1846",
    "record \u00b7 The Military Magazine, Vol. 1, No. II, December 1846",
    "https://archive.org/details/g5546_201912")

# --- Colonel Veitch and the Hyde Park pedigree, read 30 November 2026 -------
# The 1881 family memorandum names a lawsuit with "Colonel Veitch, the Father of
# the Rev Douglas". The Veitches are in two printed books, read on the page
# images; no lawsuit has been found, and nothing here claims kinship.
SNL = "https://archive.org/details/b31353460"
SN = "record \u00b7 W. Innes Addison, The Snell Exhibitions (1901), p.103 \u2014 read on the page image, Internet Archive b31353460"
rec("Henry Veitch", "of Eliock, Dumfriesshire \u00b7 Lieutenant-Colonel in the 98th Regiment of Foot and a Commissioner of Customs for Scotland \u00b7 father of William Douglas Veitch", SN, SNL, "hornby")
rec("Zepherina Loughnan", "married Henry Veitch of Eliock, 28 June 1796 \u00b7 mother of William Douglas Veitch", SN, SNL, "hornby")
rec("William Douglas Veitch", "of Eliock \u00b7 born at Edinburgh 5 August 1801, second son of Lieutenant-Colonel Henry Veitch \u00b7 he took orders", SN, SNL, "hornby")
WLL = "https://archive.org/details/folkloreandgene00wilsgoog"
WL = "record \u00b7 William Wilson, Folk Lore and Genealogies of Uppermost Nithsdale (1904), pp.208\u2013210 \u2014 read on the page images, Internet Archive folkloreandgene00wilsgoog"
rec("Henry Veitch", "of Eliock \u00b7 Lieutenant-Colonel of the 98th Foot in 1796 \u00b7 died 1 May 1838", WL, WLL, "hornby")
rec("Douglas D'Arcy Wilberforce Veitch", "son of the Reverend William Douglas Veitch \u00b7 died unmarried at Eliock in 1883 \u00b7 the book gives no reason for the name D'Arcy", WL, WLL, "hornby")
rec("Robert D'Arcy", "NOT IN THE HYDE PARK PEDIGREE \u00b7 neither a Robert nor a Constantine is among the eighteenth-century sons and grandsons printed for the D'Arcys of Hyde Park, Westmeath \u00b7 a printed pedigree can leave a son out",
    "record \u00b7 Burke's Landed Gentry of Ireland (1912), p.164 \u2014 read on the page image, Internet Archive genealogicalhera00burkuoft",
    "https://archive.org/details/genealogicalhera00burkuoft")
rec("Robert D'Arcy", "NOR ON THE PLATE \u00b7 plate XLIII of the heraldic pedigrees gives the Hyde Park line without a Robert or a Constantine",
    "record \u00b7 Burke's Heraldic Illustrations, plate XLIII \u2014 read on the page image, Internet Archive heraldicillustra01burk",
    "https://archive.org/details/heraldicillustra01burk")
rec("Robert D'Arcy", "Captain of the Royal Engineers at Mahon, 27\u201329 November 1799: letters to Major-General Sir James St Clair Erskine on the works in Minorca (GD164/1349) \u00b7 the catalogue's description only; the letters have not been seen",
    "record \u00b7 National Records of Scotland catalogue, GD164/1349 \u2014 found by a search of the catalogue",
    "https://catalogue.nrscotland.gov.uk/nrsonlinecatalogue/overview.aspx?st=1&tc=y&tl=n&tn=n&tp=n&k=D%27Arcy&ko=a&r=&ro=s&df=1760&dt=1850&di=n", "hornby")

# --- Berta Ruck's Ancestral Voices, and the Ruck marriage, 11 October 2026 --
# The GEDCOM notes quote "by Berta Ruck" and nobody had ever asked who she
# was. She was a descendant: a D'Arcy daughter married her father in 1877,
# and in 1972 she published the family's portraits. The book is in copyright
# and lending-restricted, so what is recorded here is its LIST OF PLATES,
# which the item page shows without borrowing, and the marriage behind it.
AV = ("record \u00b7 Berta Ruck, Ancestral Voices (London, Hutchinson, 1972), "
      "list of illustrations, plates between pp.128-129 \u2014 Internet Archive "
      "ancestralvoices00ruck_0, catalogued under the subject \u201cDorsey family\u201d")
AVL = "https://archive.org/details/ancestralvoices00ruck_0"
FBMD = "https://www.freebmd.org.uk/"
rec("Elizabeth Eleanor D'Arcy",
    "MARRIED ARTHUR ASHLEY RUCK \u00b7 PENZANCE, September quarter 1877 \u00b7 GRO volume 5c page 381, both parties indexed to the same page \u00b7 the quarter is marked >99% transcribed \u2014 THE TREE ASSERTED THE RUCK CONNECTION AND NOTHING HAD EVER DOCUMENTED IT",
    "record \u00b7 FreeBMD, GRO index of marriages, Sep quarter 1877, 5c 381", FBMD)
rec("Arthur Ashley Ruck",
    "LIEUTENANT PROMOTED TO CAPTAIN, 2nd BATTALION 8th (THE KING'S) REGIMENT, in the Afghan war of 1878-1881 \u00b7 he married Elizabeth Eleanor D'Arcy at Penzance the autumn before it \u00b7 a Ruck child, AMY R., is indexed as BORN IN INDIA IN 1879 and living in Lancashire at the 1881 census",
    "record \u00b7 The British in Afghanistan 1878-1881, and the 1881 census surname index of individuals born in India, both indexed by FIBIS", "https://fibis.ourarchives.online/")
rec("Annie Adams",
    "HER MIDDLE NAME, WHICH THE TREE COULD NOT DECIDE \u00b7 the family tree hedged \u201cAnne Heevish or Hewish Adams\u201d \u00b7 THREE RECORDS NOW AGREE AND NONE OF THEM COPIED THE OTHERS: the India Office ecclesiastical return indexes her ANNE H ADAMS, the Gentleman's Magazine announcement ANNIE ADAMS, and the plate list of her great-niece's book names her ANNIE HEWISH D'ARCY, NEE ADAMS",
    AV, AVL)
rec("Robert D'Arcy",
    "STYLED \u201cMAJOR-GENERAL ROBERT D'ARCY, R.E., C.B.\u201d in the plate list of a family book of 1972 \u00b7 THE C.B. IS NEW TO THIS ARCHIVE and is a caption written by a descendant, not an official list \u2014 it is a lead to test against the Gazette, not an honour this archive has documented",
    AV, AVL)
rec("Joseph D'Arcy",
    "HIS PORTRAIT SURVIVES, with his wife's \u00b7 the plate list names \u201cColonel Joseph D'Arcy, R.A.\u201d and \u201cLady Catherine D'Arcy, nee West\u201d, and separately \u201cone of the Three Aunts D'Arcy in Persian dress BROUGHT HOME BY HER BROTHER JOSEPH\u201d \u2014 the Persian service that named his son is there in a photograph caption",
    AV, AVL)
rec("Jane D'Arcy",
    "PHOTOGRAPHED WITH HER SISTERS \u00b7 the plate list calls them \u201cThe Three Aunts D'Arcy, Jane, Kate and Charlotte\u201d \u2014 the three daughters this archive follows to Sussex, named together in a caption by a descendant",
    AV, AVL)

# --- FIBIS, read 10 October 2026 ------------------------------------------
# The Families in British India Society database is free, indexes India Office
# material, and this archive had never opened it. The 1846 Bombay marriage
# below was already here as a bare fact with its transcript behind a paywall;
# FIBIS names the bride twice over, from two separate indexes, for nothing.
FIB = "https://fibis.ourarchives.online/"
rec("Robert West D'Arcy",
    "MARRIED ANNIE ADAMS at BOMBAY, 20 JANUARY 1846 \u00b7 the bride this archive could not afford to see \u2014 the transcript was paywalled even on a paid trial, and the free index gives her name and the day",
    "record \u00b7 Gentleman's Magazine marriage announcements, indexed by the Families in British India Society", FIB)
rec("Robert West D'Arcy",
    "THE SAME MARRIAGE IN THE INDIA OFFICE'S OWN RETURN \u00b7 \u201cPresidency of Marriage BOMBAY \u00b7 Marriage Year 1846 \u00b7 Husband ROBT WEST D'ARCY \u00b7 Wife ANNE H ADAMS\u201d \u2014 an independent index of the IOR ecclesiastical returns, which spells her ANNE H where the magazine prints ANNIE",
    "record \u00b7 Index of Ecclesiastical returns, IOR Bombay Marriages, indexed by FIBIS", FIB)
rec("Annie Adams",
    "MARRIED ROBERT WEST D'ARCY at BOMBAY in 1846 \u00b7 ANNIE in the Gentleman's Magazine, ANNE H in the India Office return \u00b7 nothing else about her is known to this archive \u2014 no parents, no birthplace, no death",
    "record \u00b7 Gentleman's Magazine marriage announcements and IOR Bombay Marriages, both indexed by FIBIS", FIB)
rec("Robert West D'Arcy",
    "HIS DEATH REPORTED BACK TO INDIA \u00b7 Allen's Indian Mail, the Anglo-Indian paper of record, carries \u201cD'ARCY, Robert \u00b7 BANGOR, N.WALES \u00b7 1862\u201d \u2014 the same periodical had printed his Bombay marriage twice in 1846, as Robert W. and as Robert West",
    "record \u00b7 Periodical: Allen's Indian Mail, indexed by FIBIS", FIB)

rec("Robert West D'Arcy", "marriage · 1846, BOMBAY · carries his mother's family name — Lady Catherine Georgiana WEST · indexed, transcript paywalled even on a paid trial",
    "record · British India Office Marriages", "https://www.findmypast.co.uk/")
rec("William Sneyd", "burial · 13 MAY 1827, MADELEY ALL SAINTS, Staffordshire · AGED 84, born about 1743 · the better of two candidates for the weaver, and not proved",
    "record · National Burial Index for England & Wales (Midland Ancestors)", "https://www.findmypast.co.uk/")
rec("William Sneyd", "burial · 1819, Madeley All Saints, Staffordshire · aged 88, born about 1731 · the other candidate for the weaver",
    "record · National Burial Index for England & Wales (Midland Ancestors)", "https://www.findmypast.co.uk/")
rec("Charlotte Cathcart D'Arcy", "marriage · 1859, PARRAMATTA, New South Wales · to ROBERT MEAD PEARSON · registration 2618",
    "record · New South Wales Marriages 1788-1945", "https://www.findmypast.co.uk/")
rec("Robert Mead Pearson", "marriage · 1859, Parramatta, New South Wales · to CHARLOTTE CATHCART D'ARCY · registration 2618",
    "record · New South Wales Marriages 1788-1945", "https://www.findmypast.co.uk/")

# --- Trove ------------------------------------------------------------------
for n, says, art in [
    ("George Pitt D'Arcy", "obituary · died Parramatta 22 Jul 1849, aged 69 · verdict “gout which had flown to the head”", "59769271"),
    ("Lindsay Atkinson D'Arcy", "obituary · died suddenly 10 Nov 1936, aged 44, of Botany Street, Clayfield", "37013266"),
    ("Arthur Sneyd", "“Q.M.S. Arthur Sneyd, killed in action at Pozières” · memorial notice, 20 Aug 1919", "20379031"),
    ("Ruby", "signed a memorial notice for Q.M.S. Arthur Sneyd, 20 Aug 1919 — surname unknown", "20379031"),
    ("Samuel Charles Sneyd", "obituary, The Queenslander, 11 Jul 1885", "19799164"),
    ("J. A. McIntyre", "wrote the letter to the Brisbane Courier, 7 Jul 1885, from which the obituary was taken", "3443970"),
    # --- Trove, full-name sweep of the people with an Australian life, 17 December 2026 (research week) ---
    ("George Lindsay D'Arcy", "sudden death · fell backwards on the wood paving after alighting from a tram near the Treasury Building, Brisbane, on Saturday morning 13 July 1901; taken home to Sussex Street, South Brisbane, and died; “71 years of age”, a clerk in the correspondence branch of the Home Secretary's Department, in the public service since 1 April 1863 · Brisbane Courier, 15 Jul 1901, p.2", "19097372"),
    ("Catherine D'Arcy", "death · Miss Catherine D'Arcy, “eldest daughter of the late Mr. G. L. D'Arcy of the Home Secretary's Department”, died 24 Sep 1939; the notice says she was born in Brisbane on 30 January 1876 (the family tree has 1867, and the Queensland birth index settles it: registered with the event date 30 January 1867, so the notice's year is a slip) and was survived by her brother, E. F. D'Arcy, secretary of the Royal Queensland Yacht Club, and a sister, Miss Ida D'Arcy · Telegraph (Brisbane), 25 Sep 1939, p.12", "191599139"),
    ("Ida Grace D'Arcy", "obituary · died early on Wednesday 11 Jun 1941; “youngest daughter of the late Mr. George Lindsay D'Arcy of the Home Secretary's Office”; totally blind after an operation on her eyes in early childhood; educated at the Deaf, Dumb and Blind Institution, Newtown, Sydney, in piano, singing and braille; knitted comforts for soldiers in both wars · Telegraph (Brisbane), 13 Jun 1941, p.4", "186642222"),
    ("Florence Isabel D'Arcy", "funeral notices · “Florence Isabel (Jim)”, daughter of Mr and Mrs G. P. D'Arcy and sister of Mrs P. N. Chambers, from her parents' residence, Robinson Street, Eagle Junction, to Nundah Cemetery on Friday 23 Aug 1918; a second notice from her uncle and aunt, Mr and Mrs E. F. D'Arcy · Brisbane Courier, 23 Aug 1918, p.6", "20248708"),
    ("Edwin Francis D'Arcy", "“Edwin Francis D'Arcy, adjutant 8th Infantry,” brought the Defence Act prosecutions heard in the South Brisbane Summons Court on 2 Oct 1913 · Telegraph (Brisbane), 3 Oct 1913, p.4", "175464330"),
    ("Lindesay Atkinson D'Arcy", "insolvency · “of Sandgate, who formerly carried on a grocery business at Cavendish Road, Coorparoo”; examination of witnesses continued before Mr Justice Macrossan in the Supreme Court; the trustee and the Bank of New South Wales, South Brisbane branch, gave evidence about when the debtor knew he was insolvent (July 1927) · Telegraph (Brisbane), 20 Sep 1927, p.12", "182244281"),
    ("Vivian Claude Sneyd", "fire · a fire on 1 Sep 1926 destroyed his house at the corner of Dean and Horace Streets, Toowong, and damaged the butcher's shop next door, also his; he was on holiday at Maroochydore and had been paid £1,800 insurance; the police found nothing suspicious and the inquiry was closed · Brisbane Courier, 8 Oct 1926, p.19", "21092643"),
    ("Arthur Oliver Sneyd", "death notice · “On September 16, Arthur Oliver (Olley) Sneyd, aged 39 years” · Telegraph (Brisbane), 17 Sep 1896, p.4", "172142748"),
    ("Thomas George Sneyd", "funeral notice · “the late Thomas George Sneyd (late of Red Hill)”, to the Toowong Cemetery on Wednesday 19 Oct 1927 · Telegraph (Brisbane), 18 Oct 1927, p.8", "180768143"),
    ("Arthur Hartley Sneyd", "in memoriam · “killed in action at Pozieres, 20th August, 1916”, inserted by his father, sisters and brothers · Telegraph (Brisbane), 20 Aug 1918, p.4", "174828526"),
    ("Aaron Wakefield", "obituary · a plumber in Elizabeth Street for thirty-two years; died about 1 a.m. on 21 Sep 1896 at his home in Ann Street, off Cooksley Street, Breakfast Creek, aged 56, “a sufferer from Bright's disease”; came to Brisbane in the General Hewitt in 1854 · Telegraph (Brisbane), 21 Sep 1896, p.4", "172145224"),
    ("Henry Wallace Atkinson", "probate granted · Coorparoo, architect; realty £3,597, personalty £13,793 (gross) · Courier-Mail, 3 Dec 1938, p.9", "38730487"),
    ("Kenneth Seigfried Sneyd", "marriage · “Mr. Kenneth Siefreid Sneyd (second son of the late Mr. and Mrs. Sneyd, Toowong)” to Miss Alys Maud Farrow, only daughter of Mr and Mrs E. Farrow, Nash Street, Gympie, at St Peter's Church of England, Gympie, on Wednesday 7 May 1924, the Rev. Hobbs officiating · Brisbane Courier, 17 May 1924, p.22", "20732770"),
    ("Cecil George Sneyd", "marriage · “only son of Mr. and Mrs. T. Sneyd, Brisbane”, to Miss Evelyn Clark, second daughter of Mr and Mrs R. Clark, Albion, at Holy Trinity Church, Fortitude Valley, on 30 June 1923, the Rev. S. Watkins officiating · Brisbane Courier, 20 Jul 1923, p.14", "20633833"),
    ("Greville William Sneyd", "marriage · “only son of Mr. E. E. and the late Mrs. Sneyd, of Wynnum South, Brisbane”, to Miss Lavillia Kirk, eldest daughter of Mr A. E. Kirk and the late Mrs Kirk of Newcastle, N.S.W., at St John's Church of England, Port Moresby, on a Saturday in early November 1931 · Papuan Courier, 13 Nov 1931, p.7", "250504897"),
    ("Alice Catherine Irene Sneyd", "administration · “late of East Brisbane, spinster”, named in the Supreme Court's orders to administer, 12 Nov 1914; she died 12 Oct 1914 intestate · Telegraph (Brisbane), 12 Nov 1914, p.2", "176414261"),
    ("Hugh Herbert Hanley Sneyd", "funeral notice · cremation service at the Crematorium Chapel, Mount Thompson, at 11 a.m. on Monday 22 Apr 1935; private cremation, no flowers · Courier-Mail, 22 Apr 1935, p.1", "35885648"),
    ("James Joseph Newell", "obituary \u00b7 \u201cMr. James Newell (80)\u201d of Bimbi died in the Sacred Heart Hospital on Thursday 26 March 1936; retired farmer and grazier, born at Forbes, began farming at Carcoar and went to Bimbi in 1913; survived by his second wife (nee Rose O'Reilly), married at Blayney, and by children of both marriages \u00b7 Cowra Free Press, 30 Mar 1936, p.5", "262331375"),
    ("Lawrence Benjamin Newell", "obituary \u00b7 Police Sergeant Newell, aged 46, died on duty at Liverpool on the night of Thursday 13 September 1945; a native of Bimbi near Blayney, he joined the police in 1921 (No. 4 station, Sydney; then Warren, Gilgandra and Picton), came to Liverpool as a constable and was told of his promotion to sergeant, third class, in June 1942; full police funeral from All Saints\u2019 Catholic Church \u00b7 Biz, Fairfield, 20 Sep 1945, p.3", "76281130"),
    ("Francis Edgar Eales", "obituary \u00b7 died on Saturday 12 June 1943 in the Wondai District Hospital, after five weeks there; born at Maryborough on 10 May 1879, married Miss Mary Taylor 28 years later, lived in the Childers-Booyal district until 1922 and then at Kinbombi, in the timber industry; a Mason and a Boer War veteran; funeral from the Goomeri Methodist Church \u00b7 Isis Recorder, 22 Jun 1943, p.2", "287954125"),
    ("Charles Joseph Rode", "plaintiff and executor, with William John Rode, in the Supreme Court suit to establish the will (5 August 1915) of Maria Homann, late of Hamilton, Brisbane, who died on 8 August 1915; questioned in the witness box on the second day \u00b7 Daily Mail, Brisbane, 2 Dec 1916, p.3", "215512602"),
    ("Henry George Weaber", "probate notice \u00b7 late of Buccan, farmer; realty \u00a31,894, personalty \u00a3932 \u00b7 Courier-Mail, 20 Dec 1934, p.10", "35645612"),
    ("Joseph Samuel1 Sneyd", "obituary \u00b7 died 18 July 1905 aged 58, senior warder at His Majesty's gaol, Brisbane, in the public service 34 years; his father Samuel Sneyd was one of the first superintendents of the old Brisbane gaol for 42 years; brother of the Rev. John B. Sneyd, late of the Sandgate Baptist Church, then in New Zealand; left a wife and a grown family of seven; funeral to Toowong Cemetery from William Street, Woolloongabba \u00b7 Telegraph, Brisbane, 19 Jul 1905, p.6", "174291202"),
    ("William Charles Henry Corbett Sneyd", "estate \u00b7 late of Ipswich, Queensland, carriage builder, died 17 June 1911 intestate; the New South Wales Public Trustee filed his election to administer the estate \u00b7 NSW Government Gazette, 3 Mar 1933, p.943", "223045559"),
    ("James Hyland Corbett Sneyd", "transmission by death \u00b7 late of East Brisbane, died 11 June 1936; claimant Eliza Ann Corbett Sneyd of the same place, spinster; will dated 26 October 1931; sub-divisions 59 and 60, section 3, block B, portion 129, parish of Bulimba \u00b7 Courier-Mail, 11 Apr 1938, p.10", "39748500"),
    ("Eliza Anne Corbett Sneyd", "claimant under the will of James Hyland Corbett Sneyd, of East Brisbane (died 11 June 1936), described as Eliza Ann Corbett Sneyd, spinster, of the same place \u00b7 Courier-Mail, 11 Apr 1938, p.10", "39748500"),
    ("John Edwin Burnard", "probate granted · Kedron, manufacturer; realty £1,135, personalty £1,366 (gross) · Courier-Mail, 24 May 1938, p.5", "41007915"),
    ("William James Fraser \"Bill\" Murdoch", "obituary · died suddenly in Brisbane on Sunday 26 May 1946, collapsing at about 1 p.m. while playing in a return tennis match between veteran players of Toowoomba and Brisbane; in 1924 one of the leading four tennis players in Toowoomba · Toowoomba Chronicle, 27 May 1946, p.4", "286404021"),
    # --- Hiram Wakefield, from the sources David gave on 18 December 2026 ---
    ("Hiram Wakefield", "funeral · Brisbane Courier, 27 Jun 1905, p.4 · held on Monday 26 June 1905 from the house of his daughter Mrs Mackergow, Moray Street, New Farm, with a service by the Rev. G. M. Rice of the City Tabernacle, where he and his family worshipped, and burial at Toowong · his sons William and Ernest followed the hearse; the directors and staff of the Brisbane Permanent Building and Banking Company, two aldermen and many of his employees attended · a member of the Brisbane Fire Brigade Board, and as an employer \u201cheld in the highest esteem\u201d · the paper adds that he sat for some time in the Legislative Council as well as the Assembly; the Blue Books and the by-election of 1885 name only the Assembly, so that is not taken up", "19354631"),
    ("Hiram Wakefield", "funeral notice · Brisbane Courier, 26 Jun 1905, p.4 · to move from the residence of his daughter, Mrs Mackergow, 12 Moray Street, New Farm, on the afternoon of Monday 26 June 1905 at 2.30, for Toowong Cemetery · John Hislop, funeral director", "19328551"),
    ("Hiram Wakefield", "death reported · Brisbane Courier, Summary of News, 26 Jun 1905 · an old resident of Brisbane and at one time member for Moreton in the Legislative Assembly, dead on the morning of Sunday 25 June 1905", "19328520"),
    ("Hiram Wakefield", "the Moreton by-election · returns printed in the Brisbane Courier of 15 May 1885, p.5, under another heading: Wakefield 494, Raff 193, a majority of 301, across eighteen polling places (Brisbane 160 to 95)", "3441997"),
    ("Hiram Wakefield", "mayor of Sandgate · Western Star and Roma Advertiser, 15 Feb 1888, p.3 · he is called M.L.A. and was unanimously re-elected mayor on Saturday 11 February 1888, giving a banquet to his fellow aldermen afterwards", "102551041"),
    # --- the architect and the Rockhampton mayor, from the Wikipedia articles' own Trove citations, 22 December 2026 ---
    ("Henry Wallace Atkinson", "obituary \u00b7 Courier-Mail, 27 Apr 1938, p.3, \u201cLeading City Architect Dead\u201d \u00b7 senior partner of Atkinson and Conrad, died early on Tuesday 26 April 1938 at his home in Cavendish Road, Coorparoo \u00b7 a foundation student of the Brisbane Technical College in 1883, articled to Christian Waagepetersen, a draughtsman in the Colonial Architect's Department from 1882 to 1890, in practice under his own name from 1890 to 1907, then with Charles McLay (who died in 1918), and from June 1918 with A. H. Conrad \u00b7 designs named: the head Fire Brigade Station at Ann and Wharf Streets, the Empire Theatre (now St James), the Turbot Street fruit markets, the offices of Dalgety and Company; and, as Atkinson and Conrad, the Southport School, the Church of England Grammar School at East Brisbane, the Trades Hall and the Courier-Mail premises \u00b7 his wife, a daughter of the late James Hipwood, a former Mayor of Brisbane, died before him; a daughter and two sons, William and Charles, survived him, and a son, Captain J. V. Atkinson, was killed in the war \u00b7 Queensland champion cyclist in 1887", "39750314"),
    ("Henry Wallace Atkinson", "a new firm \u00b7 Brisbane Courier, 5 Jan 1907, p.5, \u201cA New Firm of Architects\u201d \u00b7 a partnership with C. McLay; he had been in continuous practice for sixteen years and had left the Colonial Architect's Department to build the present fire brigade station, and the new firm's first work was the new head station for the Brisbane Fire Brigade at the north-west corner of Wharf and Ann Streets", "19472484"),
    ("Jabez Wakefield", "obituary \u00b7 Morning Bulletin (Rockhampton), 10 Feb 1903, p.5, \u201cDeath of Mr. J. Wakefield\u201d \u00b7 for many years a plumber in Rockhampton, living at Emu Park for the last few years, where he died at 8 p.m. on Sunday 8 February 1903 of a cerebral haemorrhage \u00b7 the funeral on Monday afternoon went from Rockhampton with the Oddfellows' and Foresters' bands and the Oddfellows, Masons and firemen marching \u00b7 an alderman of Rockhampton for several years and Mayor in 1885, chairman of the Gogango Divisional Board, and for many years superintendent of the Rockhampton Fire Brigade", "52980041"),
]:
    rec(n, says, "record · Trove, Australian newspapers", f"https://nla.gov.au/nla.news-article{art}")

# Hiram Wakefield: two local-history texts, 18 December 2026 (secondary, read at the page)
rec("Hiram Wakefield", "apprentice plumber's master · James Ross Wyllie, born 16 December 1858, began work in 1875 as an apprentice plumber with him (a family history by David Teague in the society's journal)",
    "record \u00b7 Windsor & Districts' Historical Society Journal, August 2020, pp.15-16", "https://windsorhistorical.org.au/wp-content/uploads/2021/03/2020-August-Part-2.pdf")
rec("Hiram Wakefield", "bought a plumber's business · a local-history text on Brisbane street names says Henry Howard Payne, who reached Moreton Bay in January 1851, kept a plumber's shop in Queen Street and then Elizabeth Street for about ten years and \u201cdisposed of his business to Hiram Wakefield\u201d \u00b7 no source and no year of sale are given",
    "record \u00b7 The Streets of Brisbane (a transcribed local-history text on a family-history site)", "https://www.chapelhill.homeip.net/FamilyHistory/Other/QueenslandHistory/TheStreetsofBrisbane.htm")


BCM = "Berkeley Castle Muniments, via TNA Discovery"
L = "https://discovery.nationalarchives.gov.uk/"

# --- The Berkeley deeds, 1260s-1402, read 15 September 2026 -------------------
# /who exists for "the people this archive met in documents and never had
# anywhere to put", and says that leaving them out "would be editing" the
# record. These are met in documents. NONE of them is shown to be a relative —
# /swonhungre states in terms that no descent joins them to the Sanigers of the
# registers — and that is a question about the TREE, not about whether the
# archive admits it read their names.
for _n, _says, _src in [
    ("Thomas de Asshelworth",
     "granted 7 acres in the manor of Hamme by Maurice de Berkeley, rent 2s. 11d. a year "
     "and one bezant, before 1272 \u00b7 BCM/A/1/24/67", BCM),
    ("Thomas de Swonhungre",
     "\u201cson of Thomas de Esshelesworth\u201d, granting land in Alilonde to Henry le Grout of "
     "Berkeley, 1272\u20131307 \u2014 the surname in the act of forming \u00b7 BCM/A/1/24/266", BCM),
    ("Robert de Stone",
     "enfeoffed by Sir Thomas de Berkeley at \u00a311 a year; grandfather of Thomas de Stone "
     "\u00b7 BCM/A/1/24/190", BCM),
    ("Juliana de Stone",
     "mother of Thomas de Stone, and among those on whose advice he surrendered his holding "
     "about 1304 \u00b7 BCM/A/1/24/190", BCM),
    ("Thomas de Stone",
     "\u201cson and heir of Robert son of Robert de Stone\u201d; surrendered a holding he could not "
     "pay \u00a311 for and took Wanswell at \u00a34 10s.; died 1316 \u00b7 BCM/A/1/24/189\u2013190", BCM),
    ("Elyanora de Stone",
     "\u201cmother of the aforesaid Alice and Joan\u201d, holding land at Kingscote, 1329 \u00b7 printed "
     "in TBGAS vol. 22 (1899)", "TBGAS vol. 22, 1899",),
    ("Alice de Stone",
     "younger daughter and coheir of Thomas de Stone; married John de Swonhungre and brought "
     "WANSWELL into the family, 1329 \u00b7 TBGAS vol. 22", "TBGAS vol. 22, 1899"),
    ("Joan de Stone",
     "elder daughter and coheir of Thomas de Stone; married John Serjeant and took Stone and "
     "Woodford \u00b7 TBGAS vol. 22", "TBGAS vol. 22, 1899"),
    ("John de Swonhungre",
     "\u201chis father, son and heir of John Swonhungre\u201d \u2014 the generation above the printed "
     "pedigree, named in an inspeximus of 1356 \u00b7 BCM/A/1/24/184", BCM),
    ("Alice de Swonhongre",
     "named in 1346 as \u201cancestor\u201d of Thomas de Swonhongre and one of three coheirs of JOHN "
     "DE WYKE of Ham \u00b7 DE/M/95, Hertfordshire Archives", "Hertfordshire Archives"),
    ("John de Wyke",
     "of Ham; his inheritance divided in 1346 between three coheirs \u2014 Joan Capel, Alice de "
     "Swonhongre and Agnes de Lorewynge \u00b7 DE/M/95", "Hertfordshire Archives"),
    ("Thomas Swonhungre of Wanswell",
     "died without issue before 1356; his brother William was his heir \u00b7 BCM/A/1/24/184", BCM),
    ("William Swonhungre",
     "\u201cbrother and heir of Thomas Swonhungre of Wanswell\u201d; partitioned the family lands in "
     "1353, excepting the fishery in Severn \u00b7 BCM/A/1/24/184, TBGAS vol. 22", BCM),
    ("Isabella Swonhungre",
     "wife of William Swonhungre, named in a grant in fee tail by the vicar of Berkeley "
     "\u00b7 MS 3549/4, Library of Birmingham", "Library of Birmingham, MS 3549"),
    ("Alienor Swanhangre",
     "\u201cWilliam son of William Swanhangre, and ALIENOR his mother\u201d, prayed for in the chantry "
     "of Our Lady at Stone founded 1356 \u00b7 Letters Patent 30 Edw. III pt 3 m.22",
     "TBGAS, the Gloucestershire chantries"),
    ("Edith Swonhongre",
     "wife of John Swonhongre, in a deed of 24 January 1377 \u00b7 BCM/A/1/12/243", BCM),
    ("Maud Swonhongre",
     "wife of Thomas son of William de Swonhongre, in a lease of a messuage and half-virgate "
     "in Hinton \u00b7 BCM/A/1/36/24", BCM),
    ("Elias Swonhonger",
     "held of Thomas lord Berkeley by knight service; died 13 Richard II, 1389/90 \u00b7 "
     "BCM/A/4/2/22, TBGAS vol. 10", BCM),
    ("John Swonhonger",
     "\u201cson and heir of Elias\u201d; his marriage sold by the lord in December 1390; aged 18 in "
     "1393; died 1401/2 without issue \u00b7 BCM/A/4/2/22, TBGAS vol. 10", BCM),
    ("Isabel Swonhunger",
     "sister and eventual heir of John; married JOHN THORPE, burgess of Bristol, and the estate "
     "passed out of the name in 1402 \u00b7 TBGAS vol. 6", "TBGAS vol. 6, 1881\u201382"),
    ("Elizabeth Swonhunger",
     "sister of John; married James Gaynor of Kingsholm and died without issue \u00b7 TBGAS vol. 6",
     "TBGAS vol. 6, 1881\u201382"),
]:
    rec(_n, _says, _src, L if _src == BCM else "")


# --- People read in running prose, entered 18 October 2026 --------------------
# The linking standard (kit/docs/linking-standard.md, L2) asks that every person the archive names from a record it has read has an
# entry, so a name quoted from a record is never a dead end. These are people whom a narrative page names from a document it cites
# and who had no page. EVERY ONE IS SHOWN DEAD BY ARITHMETIC: the record that names them is dated 1900 or earlier, and the estate's
# living rule (kit/tools/living_rule.py: 80 or younger with no death recorded is living) cannot reach anyone named as an adult,
# or as an infant, in a record that old. Each line says only what the page says, in the page's words, and names the page.
# NOT entered, on purpose, and listed in ~/Downloads/audit-briefs/links/darcy-editorial.md: a name two different men could bear on
# the same page (two Johns, two Georges, two Thomases in one pedigree), a name that is also another page's (Elizabeth Pitt, Sarah
# Jones, Mary Owens), a phrase that is a fragment, and the twentieth-century people on /great-war/ whose living status is undecided.
SW = "/swonhungre/"
HERTS = "record · Hertfordshire Archives, DE/M/95 (14 March 1346), the Berkeley copy BCM/A/1/24/297"
TBG10 = "record · TBGAS vol. 10, the Daubeney pedigree (inquisitions of 16 and 18 Richard II)"
SMY = "record · John Smyth of Nibley, Hundred of Berkeley (the Berkeley pedigree), as read on /swonhungre/"
COO = "record · Cooke, the Swonhungers' descent (Transactions of the Bristol & Gloucestershire Archaeological Society)"
for _n, _says, _src, _link, _pg in [
    ("Agnes de Lorewynge",
     "named in 1346 as the ancestor of John de Lorewynge, and one of the three coheirs among whom John de Wyke's inheritance in Ham was divided · DE/M/95",
     HERTS, "", SW),
    ("John de Lorewynge",
     "the heir of Agnes de Lorewynge, and one of the three parties (with John Capel and Thomas de Swonhongre) to the division of John de Wyke's inheritance in Ham in 1346 · DE/M/95",
     HERTS, "", SW),
    ("Joan Capel",
     "mother of John Capel and his predecessor in one of the three shares of John de Wyke's inheritance in Ham, divided in 1346 · DE/M/95",
     HERTS, "", SW),
    ("Elizabeth Wauton",
     "late wife of Andrew Wauton; an inquisition of 18 Richard II (no. 81) asked who were the heirs of her grandparents John and Cecilia Daubeney, whose lands at Kingsholme and Hinton Daubeney had fallen in, and the Daubeney pedigree names John Swonhonger as her coheir in 1394",
     TBG10, "", SW),
    ("John de Albiniaco",
     "“lord of Kingsholm by Gloucester”, whose name is the Latin of Daubeney (“alias Albeny”); the father of Isabel, through whom a fourth part of the manor of Kingsholm came to the Swonhunger family",
     SMY, "", SW),
    ("Isabel Daubeney",
     "“daughter and coheir of John de Albiniaco”, died before 1393; Smyth has her marry Elias and Cooke has her marry John, so the two printed pedigrees differ by a generation on which man took the Daubeney heiress",
     TBG10, "", SW),
    ("Joan Bill",
     "written Jone Bill in Smyth (“Jone, daughter of John Bill”) and Joan Bill in Cooke: the wife of an Elias Swonhonger and, in both, the mother of John Swonhonger who died in 1401–2",
     COO, "", SW),
    ("John Coueleye",
     "to whom Thomas de Berkeley granted the marriage of John Swonhongre, son and heir of Elias Swonhongre, in 1390 (Monday before St Nicholas, 14 Richard II) · BCM/A/4/2/22",
     BCM, "", SW),
    ("Robert de Bradeston",
     "a witness to Berkeley charters beside Thomas de Swonhungre from the mid-13th century to about 1311; one of the friends on whose advice Thomas de Stone gave up his holding · BCM/A/1/24/190",
     BCM, "", SW),
    ("Robert Wyther",
     "a witness to Berkeley charters beside Thomas de Swonhungre from the mid-13th century to about 1311; one of the friends on whose advice Thomas de Stone gave up his holding · BCM/A/1/24/190",
     BCM, "", SW),
    ("John de Crawleye",
     "a witness to Berkeley charters beside Thomas de Swonhungre, in the witness lists that make up most of the 175 other Berkeley Castle records on the name",
     BCM, "", SW),
    ("John Sewaker",
     "a witness to Berkeley charters beside Thomas de Swonhungre, in the witness lists that make up most of the 175 other Berkeley Castle records on the name",
     BCM, "", SW),
    ("Peter de Wika",
     "among the witnesses to the grant of 7 acres in the manor of Ham to Thomas de Asshelworth, before 1272 · BCM/A/1/24/67",
     BCM, "", SW),
    ("Thomas de Wike",
     "among the witnesses to the grant of 7 acres in the manor of Ham to Thomas de Asshelworth, before 1272 · BCM/A/1/24/67",
     BCM, "", SW),
    ("Walter Bellamy",
     "the tenant to whom Thomas lord Berkeley let Bellamy's Place at Southend in Nibley for 40s. a year, early in the reign of Edward II · Smyth's survey of about 1639",
     SMY, "", SW),
    ("Nicholas Thorpe",
     "his death, seised of the manor of Wanswell, was presented by the Homage of the manor of Ham on 26 May 1600 (42 Elizabeth) · court roll of the manor of Ham",
     COO, "", SW),
    ("Richard Holliday",
     "cooper, of Berkeley; the mortgagee of Edward Saniger of Saniger, clothier, in 1692 · D2957/41/126, Gloucestershire Archives",
     GA, "", "/saniger-place/"),
    ("William Panyter",
     "the grantee of a messuage and land in Swanhanger from Elias de Swonhongre, for two lives, on 11 April 1377 · BCM/A/1/24/185, and a copy MS 3549/20 at Birmingham",
     BCM, "", "/saniger-place/"),
    ("Henry Mallett",
     "a minor at his death; his inquisition post mortem of 6 April 1626 names messuages and land at Peddington, Matford and Swanhanger · MS 3549/187, Library of Birmingham",
     "record · Library of Birmingham, MS 3549/187", "", "/saniger-place/"),
    ("John Gifford",
     "the subject of an inquisition of 16 Richard II, one of the records John Smyth cites “for proofe of the pedegree” of the Swonhungers",
     SMY, "", "/saniger-place/"),
    ("Mary Millard",
     "defendant in CHRISTIAN SANIGER v. MARY MILLARD, a defamation suit in the consistory court at Gloucester, 1768 · GDR/B4/1/387",
     "record · Gloucestershire Archives, GDR/B4/1/387 (catalogue description)", "", "/saniger-place/"),
]:
    rec(_n, _says, _src, _link, _pg)

AL78 = "record · A List of the Officers of the Army, 1778"
AL78_L = "https://archive.org/details/alistofficersar00offigoog"
for _n in ["Benjamin Slack", "Charles Holloway", "James Fiddes", "James Lees", "John Humfrey", "John Johnson", "Lewis Hay",
           "Richard Hockings", "Robert Beatson", "Thomas Whelpdale"]:
    rec(_n, "listed among the Practitioner Engineers and Second Lieutenants of the Corps of Engineers in the printed Army List of 1778, in the seniority run with Robert D'Arcy; the 1781 list prints the same men with their dates",
        AL78, AL78_L, "/the-corps/")

rec("Abbas Mirza", "the Persian prince in whose service Joseph D'Arcy spent five years: the obituary of 1848 names him, and Sir William Ouseley names him outright and dates the moment, November 1811, when the Shah gave D'Arcy a robe of honour and he went to join the army of Abbas Mirza",
    OUS if "OUS" in dir() else "record · Sir William Ouseley, Travels in Various Countries of the East", "", "/joseph-darcy/")
rec("James Morier", "Secretary of the British Embassy to Persia; his Second Journey through Persia names Joseph D'Arcy, and between him and William Ouseley the two name D'Arcy thirty-eight times",
    "record · James Morier, A Second Journey through Persia, Armenia, and Asia Minor, to Constantinople (1818)", "https://archive.org/details/Travel18101816Morier", "/joseph-darcy/")
rec("William Ouseley", "brother of the Ambassador, who travelled with the embassy and named Joseph D'Arcy in his Travels in Various Countries of the East (1819–1823); the prince Joseph D'Arcy served is named outright there",
    "record · Sir William Ouseley, Travels in Various Countries of the East, more particularly Persia (1819–1823)", "https://archive.org/details/dli.ministry.06851", "/joseph-darcy/")

for _n, _says, _src, _link, _pg in [
    ("John Biddulph", "head of the house in Queen Street, Stoke upon Trent, on census night 1851: coal dealer, aged 53, born at Bermondsey, Surrey; his daughter Anne Sneyd, aged 31, was enumerated in his house",
     "record · 1851 census, Queen Street, Stoke upon Trent (FindMyPast)", "", "/sneyds/"),
    ("Ann Biddulph", "married James Sneyd at Stoke, St Peter, in 1842 (local register reference 31/03/214); enumerated as Ann, Anne and Anne Sneyd in the censuses, aged 31 in 1851, and the daughter of John and Julia Biddulph of Queen Street, Stoke",
     "record · Staffordshire Name Indexes, marriage 1842, Stoke St Peter; 1851 census, Queen Street, Stoke", "", "/sneyds/"),
    ("Thomas Chubb", "a runaway convict, one of three men (with Frederick Knowles and a man named Rees) who robbed the house of a settler named Brown near the Vale of Clwydd on 29 October 1839; the Monitor's report of 8 November 1839 is of their taking, in which Serjeant Sneyd and a trooper went out",
     "record · The Sydney Monitor and Commercial Advertiser, 8 November 1839, p.2", "https://nla.gov.au/nla.news-article32166178", "/sergeant-sneyd/"),
    ("Frederick Knowles", "a runaway convict, one of three men (with Thomas Chubb and a man named Rees) who robbed the house of a settler named Brown near the Vale of Clwydd on 29 October 1839; the Monitor's report of 8 November 1839 is of their taking, in which Serjeant Sneyd and a trooper went out",
     "record · The Sydney Monitor and Commercial Advertiser, 8 November 1839, p.2", "https://nla.gov.au/nla.news-article32166178", "/sergeant-sneyd/"),
    ("Ann Dissington", "married a second William Sneyd at Madeley on 4 October 1779; his children are interleaved with those of the first William Sneyd in the same register",
     "record · FreeREG, Madeley All Saints parish register", FR, "/sneyd/"),
    ("Mary Sannigar", "an index entry at Stroud in 1794, one of the six rows of a wildcard search of Gloucestershire for 1793–1803 (S*N*G*, 122 rows, all read) that are really this surname",
     "record · England Births & Baptisms / England Marriages (FindMyPast), wildcard search of Gloucestershire 1793–1803", "", "/hannah-baptism/"),
    ("James Senigar", "an index entry at Bristol in 1795, one of the six rows of a wildcard search of Gloucestershire for 1793–1803 (S*N*G*, 122 rows, all read) that are really this surname",
     "record · England Births & Baptisms / England Marriages (FindMyPast), wildcard search of Gloucestershire 1793–1803", "", "/hannah-baptism/"),
    ("Daniel Sinigar", "an index entry at Gloucester in 1800, one of the six rows of a wildcard search of Gloucestershire for 1793–1803 (S*N*G*, 122 rows, all read) that are really this surname",
     "record · England Births & Baptisms / England Marriages (FindMyPast), wildcard search of Gloucestershire 1793–1803", "", "/hannah-baptism/"),
    ("Sarah Sinigor", "an index entry at Stinchcombe in 1801, one of the six rows of a wildcard search of Gloucestershire for 1793–1803 (S*N*G*, 122 rows, all read) that are really this surname",
     "record · England Births & Baptisms / England Marriages (FindMyPast), wildcard search of Gloucestershire 1793–1803", "", "/hannah-baptism/"),
]:
    rec(_n, _says, _src, _link, _pg)


# ── The two grafts, so the register can say which people hang on them ─────────
HORNBY_ROOT = "@I1872@"     # Thomas (Francis) D'Arcy — unevidenced
KEELE_ROOT  = "@I501870@"   # Ralph Sneyd of Keele, b. 10 Dec 1723 — disproved


def ancestors_of(pid, people, families):
    """pid and everyone above it."""
    seen, stack = set(), [pid]
    while stack:
        x = stack.pop()
        if x in seen or x not in people:
            continue
        seen.add(x)
        for fid in people[x].get("famc", []):
            fam = families.get(fid, {})
            for role in ("husb", "wife"):
                if fam.get(role):
                    stack.append(fam[role])
    return seen


def kebab(s):
    import unicodedata
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def slugs_for(recs):
    """Reproduce site/src/lib/people.js exactly, so every link resolves."""
    counts = collections.Counter(kebab(r["name"]) for r in recs)
    used, out = set(), {}
    for r in recs:
        base = kebab(r["name"]) or "unnamed"
        slug = base
        if counts[base] > 1:
            m = re.search(r"\d{4}", (r.get("born") or "") + (r.get("died") or ""))
            slug = f"{base}-{m.group(0)}" if m else base
        while slug in used:
            slug += "-2"
        used.add(slug)
        out[r["id"]] = slug
    return out


ROMAN = re.compile(r"^(?=[IVXLC]+$)M*(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$", re.I)


def surname_of(rec):
    """The tree's own surname field, except where it holds a regnal number —
    the royal graft carries people as “Christian V” with V in the surname."""
    s = (rec.get("surname") or "").strip()
    if s and (ROMAN.match(s) or len(s) < 2):
        s = ""
    if not s:
        n = re.sub(r"\([^)]*\)", " ", rec.get("name") or "")
        n = re.sub(r",.*$", "", n)
        parts = [x for x in n.split() if x and not ROMAN.match(x)]
        s = parts[-1] if parts else ""
    s = re.sub(r"[?)(,.]+$", "", s.strip())
    return (s or "—").upper()


# ── Relationships a record actually asserts ──────────────────────────────────
# Every one of these is a parent/child or marriage link written down in a
# document this archive has read, not inferred from the tree. The person pages
# draw these edges solid and everything else dotted, so a reader can see at a
# glance how much of any pedigree is evidence and how much is belief.
#   (person, relative, what the record is)
REL = [
    # Checked 11 October 2026, and the check is the point. Four relationships
    # documented this week were added here on the assumption the charts had
    # missed them. Every one was refused, and the refusal was right: an edge
    # needs two people the TREE knows, and in each pair the second party --
    # Annie Adams, Arthur Ashley Ruck, David Oliver, John Maddock Jones --
    # exists only in a document. A record line is not an edge, and the cure
    # for a relationship whose other end is document-only is the record line
    # it already has, not an edge no chart can draw. The entries are gone; the
    # reporter below now says WHY each name fails, so the next person does not
    # spend an afternoon re-learning this.
    # Queensland death registrations name the deceased's parents outright.
    ("William Hartley Sneyd", "Samuel Charles Sneyd|1810", "Qld death reg. 1902/B/2776"),
    ("William Hartley Sneyd", "Catherine Margaret Mulcahy", "Qld death reg. 1902/B/2776"),
    ("William Hartley Sneyd", "Miriam Wakefield", "her sworn deposition, DR103140"),
    ("Miriam Wakefield", "James Wakefield", "Qld death reg. 1909/C/1054"),
    ("Miriam Wakefield", "Hannah Saniger", "Qld death reg. 1909/C/1054"),
    ("Thomas George Sneyd", "William Hartley Sneyd", "Qld death reg. 1927/B/2729"),
    ("Thomas George Sneyd", "Miriam Wakefield", "Qld death reg. 1927/B/2729"),
    ("Arthur William Hartley Sneyd", "William Hartley Sneyd", "Qld death reg. 1922/B/37152"),
    ("Arthur William Hartley Sneyd", "Miriam Wakefield", "Qld death reg. 1922/B/37152"),
    ("Ernest Ephraim Sneyd", "William Hartley Sneyd", "Qld death reg. 1946/B/8931"),
    ("Ernest Ephraim Sneyd", "Miriam Wakefield", "Qld death reg. 1946/B/8931"),
    ("Vivian Claude Sneyd", "Arthur William Hartley Sneyd", "Qld death reg. 1949/B/20695"),
    ("Vivian Claude Sneyd", "Martha Blum", "Qld death reg. 1949/B/20695"),
    ("Kenneth Seigfried Sneyd", "Arthur William Hartley Sneyd", "Qld death reg. 1935/B/26753"),
    ("Kenneth Seigfried Sneyd", "Martha Blum", "Qld death reg. 1935/B/26753"),
    ("Beryl Marie Sneyd", "Arthur William Hartley Sneyd", "Qld death reg. 1905/C/3798"),
    ("Beryl Marie Sneyd", "Martha Blum", "Qld death reg. 1905/C/3798"),
    ("Vivian Ernest William Sneyd", "Thomas George Sneyd", "Qld death reg. 1920/B/31382"),
    ("Gladys Beryl Sneyd", "Thomas George Sneyd", "Qld death reg. 1897/C/1623"),
    ("Martha Blum", "John Blum|1842", "Qld death reg. 1904/C/1454"),
    ("Martha Blum", "Mary Ann O'Brien", "Qld death reg. 1904/C/1454"),
    # The service records name a next of kin in the man's own hand.
    ("Vivian Ernest William Sneyd", "Thomas George Sneyd", "NAA B2455 attestation, next of kin"),
    ("Arthur Hartley Sneyd", "Miriam Wakefield", "NAA B2455 8088453, next of kin"),
    ("Ivy Miriam Sneyd", "Lindesay Atkinson D'Arcy", "NAA J34 C34558, pension beneficiary"),
    ("Frederick Robert D'Arcy", "George Pitt D'Arcy|1783", "baptism, Chatham, 2 Jul 1811"),
    # 9 October 2026. The charts were drawing «tree, untested» over parentage
    # this archive has a record for. 30 of 58 record lines that name a parent
    # belonged to people with no edge at all, because REL is hand-kept while
    # the record lines are generated — so a new record never becomes an edge
    # unless somebody writes one.
    #
    # Only DISTINCTIVE FULL NAMES are added here. The automatic pass also
    # offered «Mary», «Elizabeth» and «MARY» as parents resolving to exactly
    # one tree person, and this family reuses forenames without mercy; an edge
    # drawn onto the wrong woman is the single failure ids_for() exists to
    # prevent. Those stay undrawn and are counted instead.
    # Joseph D'Arcy's SECOND family, baptised at Milford and documented one by
    # one — five children whose charts drew «tree, untested» over a father
    # their own baptism names. The mother is KATHERINE LUCY ELIZA in the
    # register and is not in the tree under that spelling, so only the father
    # is drawn; naming her would be guessing which of the tree's women she is.
    ("Catherine Lucy Jane D'Arcy", "Joseph D'Arcy|1780", "baptism, Milford, 23 Jan 1832"),
    ("John Hyde D'Arcy", "Joseph D'Arcy|1780", "baptism, Milford, 30 May 1833"),
    ("Josephine D'Arcy", "Joseph D'Arcy|1780", "baptism, Milford, 1836"),
    ("Frank Hyde D'Arcy", "Joseph D'Arcy|1780", "baptism, Milford, 22 Jun 1839"),
    ("Joseph William D'Arcy", "Joseph D'Arcy|1780", "baptism, Milford, 6 Jul 1841"),
    # CORRECTED 30 November 2026. This edge was drawn from «Charlotte D'Arcy», a name only the General's daughter
    # (born 1794) bears exactly, so the 1826 baptism made her a child of a man born about 1780. The register's girl
    # was born 29 April 1825: she is the tree's Charlotte Maria, and the year settles which Charlotte Maria.
    ("Charlotte Maria D'Arcy|1825", "George Pitt D'Arcy|1783", "baptism, Chatham, 31 Mar 1826"),
    ("Jane D'Arcy", "Robert D'Arcy|1751", "christening, St Michael, Barbados, 17 Mar 1788"),
    ("George Pitt D'Arcy|1864", "Eliza Keeling", "Qld death reg. 1931, parents named"),
    ("George Pitt D'Arcy|1864", "George Lindsay D'Arcy", "Qld death reg. 1931, parents named"),
    ("James Atwell|1853", "Maria Rossiter", "Qld death reg. 1907/C/..., parents named"),
    ("James Atwell|1853", "John Atwell|1824", "Qld death reg. 1907/C/..., parents named"),
    ("Paul Cole Atkinson", "Ann Kent", "Qld death reg. 1906, parents named"),
    ("Paul Cole Atkinson", "Richard Atkinson|1801", "Qld death reg. 1906, parents named"),
    ("Eliza Wakefield", "James Wakefield", "baptism, Bristol, 14 Oct 1832"),
    ("Ellen Wakefield", "James Wakefield", "baptism, Bristol, 26 Oct 1834"),
    # Westminster, 1818 and 1820. Both baptisms name BOTH parents, but only the
    # father can be drawn: the tree holds Catherine Georgiana West as a name on a
    # marriage rather than as a person, so there is no node to draw an edge to.
    # She is one of 77 name-only partners in 130 marriages. Her record line is
    # still written above, and reaches /register and /people.
    ("George Abbas Kooli D'Arcy", "Joseph D'Arcy|1780", "baptism, Westminster, 31 Aug 1818"),
    ("Robert West D'Arcy|1820", "Joseph D'Arcy|1780", "baptism, Westminster, 16 Oct 1820"),
    ("Samuel Sneyd|1769", "William Sneyd|1746", "baptism, Madeley, 4 Jun 1781; marriage, Madeley, 27 Mar 1769"),
    ("Samuel Charles Sneyd|1810", "Samuel Sneyd", "baptism, Hanley, 28 Apr 1811"),
    ("William Sneyd|1746", "Mary Blackbourne", "marriage, Madeley, 27 Mar 1769"),
    ("Hiram Wakefield", "Margaret Birch", "Qld marriage reg. 1861/B/129"),
    ("Aaron Wakefield", "Elizabeth Ann Birch", "Qld marriage reg. 1861/B/142"),
    ("Miriam Wakefield", "William Hartley Sneyd", "Qld marriage reg. 1859/B/255"),
    ("Hiram Wakefield", "James Wakefield", "Qld death reg. 1905/B/5782"),
    ("Aaron Wakefield", "James Wakefield", "Qld death reg. 1896/C/3402"),
    ("Jabez Wakefield", "James Wakefield", "Qld death reg. 1903/C/5058"),
    ("Zillah Wakefield", "James Wakefield", "Qld death reg. 1900/C/3322"),
    ("Ephraim Wakefield", "James Wakefield", "Qld death reg. 1868/B/4544"),
    ("Miriam Wakefield", "James Wakefield", "Qld death reg. 1909/C/1054"),
    ("Miriam Wakefield", "Hannah SANIGER", "Qld death reg. 1909/C/1054"),
    ("Hiram Wakefield", "Hannah SANIGER", "Qld death reg. 1905/B/5782 — “Hannah Sanigar”"),
    ("Aaron Wakefield", "Hannah SANIGER", "Qld death reg. 1896/C/3402 — “Hannah Sanegar”"),
    ("Zillah Wakefield", "Hannah SANIGER", "Qld death reg. 1900/C/3322 — “Hannah Saniger”"),
    ("Ephraim Wakefield", "Hannah SANIGER", "Qld death reg. 1868/B/4544 — “Anna Sanniger”"),
    ("Hannah SANIGER", "John Saniger", "Qld death reg. 1873/C/603 — entered “John Jenniger”"),
    ("Hannah SANIGER", "James Wakefield", "named together on five children's death registrations"),
    ("Joseph D'Arcy", "Robert D'Arcy", "baptism, Portsea St Mary, 19 Mar 1780"),
    # The General's will names these four as his son and daughters. George Pitt is not named in it: no edge.
    ("Joseph D'Arcy|1780", "Robert D'Arcy|1751", "his father's will, 2 May 1823, TNA PROB 11/1728/64"),
    ("Jane D'Arcy", "Robert D'Arcy|1751", "her father's will, 2 May 1823, TNA PROB 11/1728/64"),
    ("Catherine D'Arcy|1789", "Robert D'Arcy|1751", "her father's will, 2 May 1823, TNA PROB 11/1728/64"),
    ("Charlotte D'Arcy", "Robert D'Arcy|1751", "her father's will, 2 May 1823, TNA PROB 11/1728/64"),
    ("Joseph D'Arcy", "Jean Ward", "baptism, Portsea St Mary, 19 Mar 1780"),
    ("Robert D'Arcy", "Jean Ward", "named together as parents, Portsea, 19 Mar 1780"),
    # Deliberately NOT here: George Pitt D'Arcy to Robert D'Arcy. Connolly's
    # Roll documents both men's whole careers and records no parentage for
    # either — see /hornby. The tree asserts the link; no record this archive
    # has read does, and drawing it solid would be exactly the error /register
    # was built to expose.
]


def main():
    people, families = load()

    # the published set, decided once, in site/src/lib/people.js's own terms
    by_id = {}
    src = json.load(open(os.path.join(ROOT, "site/src/data/ancestors.json"), encoding="utf-8"))
    fams = json.load(open(os.path.join(ROOT, "site/src/data/families.json"), encoding="utf-8"))
    for r in src:
        if not r.get("living"):
            by_id.setdefault(r["id"], {}).update(r)
    for f in fams:
        for r in f["members"]:
            if not r.get("living"):
                by_id.setdefault(r["id"], {}).update(r)
    # The relatives (parents, brothers and sisters, spouses named beside someone)
    # have pages of their own, so the register lists them as tree people too, each
    # row marked `relative`. THE MARK MATTERS: records are joined to people by NAME,
    # this family reuses names without mercy, and a record read about a man in the
    # research must not be handed to a namesake who was only named beside someone.
    # So every name-join below (a recorded relationship, a dossier, a record line
    # delivered to a person) ignores the relatives, exactly as it did before they
    # had pages.
    relative_ids = set()
    for r in json.load(open(os.path.join(ROOT, "site/src/data/relatives.json"), encoding="utf-8")):
        if not r.get("living") and r["id"] not in by_id:
            by_id[r["id"]] = dict(r)
            relative_ids.add(r["id"])

    recs = sorted(by_id.values(), key=lambda r: (
        int((re.search(r"\d{4}", r.get("born") or "") or ["9999"])[0]
            if re.search(r"\d{4}", r.get("born") or "") else 9999),
        r["name"]))
    slug = slugrule.slugs()      # people.js's own rule, in one place

    hornby = ancestors_of(HORNBY_ROOT, people, families)
    keele = ancestors_of(KEELE_ROOT, people, families)
    # 243 direct ancestors; the spine is the 15 of them the site walks page by page
    direct = {r["id"] for r in src}
    spine = {r["id"] for r in json.load(
        open(os.path.join(ROOT, "site/src/data/line.json"), encoding="utf-8"))}

    entries = []
    for r in recs:
        bits = []
        life = (r.get("life") or "").strip()
        if life:
            bits.append(life)
        if r.get("occupation"):
            bits.append(r["occupation"])
        place = r.get("bornPlace") or r.get("diedPlace") or ""
        if place:
            bits.append(place)
        if not bits:
            bits.append("no dates, no place — a name and a position in the tree")

        if r["id"] in hornby:
            source = "family tree · above the Hornby graft"
        elif r["id"] in keele:
            source = "family tree · above the Keele graft"
        elif r["id"] in direct:
            source = "family tree · direct line"
        else:
            source = "family tree"

        row = {"name": r["name"], "says": " · ".join(bits),
               "source": source, "link": "/people/" + slug[r["id"]],
               "kind": "tree", "sur": surname_of(r)}
        if r["id"] in relative_ids:
            row["relative"] = True
        entries.append(row)

    for e in R:
        if e.get("sur"):
            continue
        n = re.sub(r"\([^)]*\)", " ", e["name"])
        n = re.sub(r",.*$", "", n)
        parts = [x for x in n.split() if x and not ROMAN.match(x)]
        e["sur"] = re.sub(r"[?)(,.]+$", "", parts[-1] if parts else "—").upper()
    entries.extend(R)

    groups = collections.defaultdict(list)
    for e in entries:
        groups[e.pop("sur")].append(e)
    ordered = sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))

    data = {
        "entries": len(entries),
        "distinct": len({e["name"] for e in entries}),
        "records": sum(1 for e in entries if e["kind"] == "record"),
        "tree": sum(1 for e in entries if e["kind"] == "tree"),
        "grafted": sum(1 for e in entries if "graft" in e["source"]),
        "linked": sum(1 for e in entries if e["link"]),
        "surnames": len(ordered),
        "groups": [{"surname": s, "n": len(v),
                    "rows": sorted(v, key=lambda e: (e["kind"] != "record", e["name"]))}
                   for s, v in ordered],
    }

    # ── provenance, keyed by slug, for the pedigree charts ──────────────────
    by_name = collections.defaultdict(list)
    by_rec = {r["id"]: r for r in recs}
    for r in recs:
        if r["id"] not in relative_ids:      # a recorded relationship names a tree person, not a relative
            by_name[r["name"].lower()].append(r["id"])

    def ids_for(name):
        """Exactly one person, or nothing. This family reuses forenames without
        mercy — two George Pitt D'Arcys, three Conyers, two Samuel Charles
        Sneyds — and an ambiguous match here would draw a recorded edge onto
        the wrong man, which is the one failure this whole page exists to
        prevent. Write "Name|1810" to name the year and settle it."""
        name, _, hint = name.partition("|")
        n = name.strip().lower()
        hits = by_name.get(n, [])
        if hint:
            hits = [i for i in hits
                    if hint in ((by_rec[i].get("born") or "") + (by_rec[i].get("died") or ""))]
        return hits if len(hits) == 1 else []

    prov = {}
    unmatched = []
    for a, b, why in REL:
        ia, ib = ids_for(a), ids_for(b)
        if not ia or not ib:
            # BOTH ends, not just the first. Reporting one name per failed pair
            # hid the second failure behind the first and made a two-ended
            # problem look like a one-ended one.
            unmatched.extend(x for x, i in ((a, ia), (b, ib)) if not i)
            continue
        for x, y in ((ia, ib), (ib, ia)):
            for i in x:
                e = prov.setdefault(slug[i], {"rel": {}, "graft": None, "line": False, "spine": False})
                for j in y:
                    e["rel"].setdefault(slug[j], []).append(why)

    for r in recs:
        e = prov.setdefault(slug[r["id"]], {"rel": {}, "graft": None, "line": False})
        e["line"] = r["id"] in direct
        e["spine"] = r["id"] in spine
        if r["id"] in hornby:
            e["graft"] = "Hornby"
        elif r["id"] in keele:
            e["graft"] = "Keele"

    with open(os.path.join(ROOT, "site/src/data/provenance.json"), "w", encoding="utf-8") as f:
        json.dump(prov, f, ensure_ascii=False, indent=0)
    if unmatched:
        # A LIST OF NAMES IS NOT A DIAGNOSIS. This printed nine bare names for
        # weeks, and the three reasons behind them want three different
        # answers: an ambiguous name is fixed here with "Name|year", a
        # document-only name can never be an edge and wants a record line
        # instead, and an absent name is a typo. Saying which turns a list
        # into instructions.
        recnames = {e["name"] for e in entries if e["kind"] == "record"}
        print("  REL names that drew no edge, and why:")
        for x in sorted(set(unmatched)):
            n = x.partition("|")[0].strip().lower()
            hits = by_name.get(n, [])
            if len(hits) > 1:
                lives = ", ".join(sorted(
                    (by_rec[i].get("life") or by_rec[i].get("born") or "?") for i in hits))
                why = f"ambiguous: {len(hits)} in the tree ({lives}) — add |year"
            elif x.partition("|")[0].strip() in recnames:
                why = "document-only, not a tree person — no edge is possible; use a record line"
            else:
                why = "absent from tree and records — check the spelling"
            print(f"   · {x:34} {why}")
    edges = sum(len(v["rel"]) for v in prov.values()) // 2
    print(f"provenance: {edges} recorded relationships across "
          f"{sum(1 for v in prov.values() if v['rel'])} people")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=0)
    print(f"entries {data['entries']} · distinct {data['distinct']} · "
          f"records {data['records']} · tree {data['tree']} "
          f"(of which grafted {data['grafted']}) · surnames {data['surnames']}")


if __name__ == "__main__":
    main()
