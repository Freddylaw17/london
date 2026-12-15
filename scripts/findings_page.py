"""The findings page: the ten findings of the December 2026 missiological briefing, as plain text.

The briefing itself is an 89-slide deck. A slide cannot be read by a search engine or an AI assistant,
so the findings, their figures and their limits are written out here, one question per heading.

The text is fixed (it reports an analysis made on one date), but every figure that can be recomputed
from data/wards.csv and data/churches.csv is recomputed by check() each time the pages are built.
If the data moves away from a figure printed here, the build stops instead of publishing a stale number.
"""
import csv
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EDITION = "December 2026"
DATA_DATE = "10 December 2026"


def _f(x):
    return float(x) if x not in ("", None) else 0.0


def check():
    """Recompute the figures the page states as fact. Returns a list of mismatches (empty = all agree)."""
    W = list(csv.DictReader(open(ROOT / "data/wards.csv", encoding="utf-8")))
    C = list(csv.DictReader(open(ROOT / "data/churches.csv", encoding="utf-8")))
    pop = sum(_f(w["pop"]) for w in W)
    share = lambda k: sum(_f(w[k]) * _f(w["pop"]) for w in W) / pop
    chc = sum(_f(w["chc"]) for w in W)
    den = {}
    for c in C:
        den[c["denom_group"]] = den.get(c["denom_group"], 0) + 1
    top10 = [w["n"] for w in sorted(W, key=lambda w: -_f(w["idx"]))[:10]]
    got = {
        "churches": len(C), "wards": len(W), "residents": round(pop),
        "christian 2021 %": round(share("chr"), 1), "no religion %": round(share("none"), 1),
        "other religion %": round(share("oth"), 1),
        "wards where Christian share rose": sum(1 for w in W if _f(w["dchr"]) > 0),
        "average ward change 2001-21": round(statistics.mean(_f(w["d0121"]) for w in W), 1),
        "average ward change 2011-21": round(statistics.mean(_f(w["dchr"]) for w in W), 1),
        "steepest ward fall": round(min(_f(w["d0121"]) for w in W)),
        "confirmed worship places": round(chc), "residents per confirmed church": round(pop / chc),
        "wards with no confirmed church": sum(1 for w in W if _f(w["chc"]) == 0),
        "robust high-gap wards": sum(1 for w in W if w["rob"] == "true"),
        "Church of England": den.get("Church of England"), "Pentecostal": den.get("Pentecostal"),
        "Catholic": den.get("Catholic"), "Baptist": den.get("Baptist"), "Methodist": den.get("Methodist"),
        "Independent evangelical": den.get("Independent evangelical"),
        "African Initiated (Aladura)": den.get("African Initiated (Aladura)"),
        "no denomination group": den.get(""),
        "founding year known": sum(1 for c in C if c["founded"].strip()),
        "registration date known": sum(1 for c in C if c["reg_date"].strip()),
        "top 10 gap wards": top10,
    }
    want = {
        "churches": 5090, "wards": 684, "residents": 8799689,
        "christian 2021 %": 40.7, "no religion %": 27.1, "other religion %": 25.3,
        "wards where Christian share rose": 27, "average ward change 2001-21": -17.3,
        "average ward change 2011-21": -7.8, "steepest ward fall": -47,
        "confirmed worship places": 3335, "residents per confirmed church": 2639,
        "wards with no confirmed church": 15, "robust high-gap wards": 25,
        "Church of England": 1088, "Pentecostal": 797, "Catholic": 357, "Baptist": 344, "Methodist": 224,
        "Independent evangelical": 387, "African Initiated (Aladura)": 178, "no denomination group": 1182,
        "founding year known": 625, "registration date known": 3586,
        "top 10 gap wards": ["St Dunstan's", "Southall Broadway", "Southall West", "Poplar", "Norwood Green",
                             "Lansbury", "Bromley South", "Hounslow Heath", "Bromley North", "Loxford"],
    }
    return [f"{k}: page says {want[k]}, data gives {got[k]}" for k in want if want[k] != got[k]]


def table(head, rows, note=""):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>' + \
        (f'<p class="note">{note}</p>' if note else "")


# (question, answer in one or two sentences that can be quoted alone, extra html)
QA = [
    ("Is Christianity declining in London?",
     "Yes. 58% of Londoners said they were Christian in the 2001 Census and 40.7% in 2021: about 600,000 fewer "
     "Christians (4.18 million to 3.58 million) while London grew by 1.6 million people. The average ward fell "
     "17.3 percentage points in 20 years and the steepest fell 47 points.",
     table(["London", "2001", "2011", "2021"],
           [["Christian, % of residents", "58.2", "48.4", "40.7"], ["Christians", "4.18m", "3.96m", "3.58m"]])
     + "<p>The falls are largest in outer, mainly white suburbs (Bromley, Bexley, Havering, Sutton). A ward-level "
       "model explains two-thirds of the difference between wards (R² 0.66, 682 wards): decline is steepest where "
       "nominal Christian identity was highest in 2011, and slower in wards with more older residents, more recent "
       "arrivals to the UK and more Black residents. What is being lost is mostly inherited, nominal identity.</p>"),
    ("Where in London is Christianity growing?",
     "The Christian share of residents rose between 2011 and 2021 in 27 of London's 684 wards, clustered in Brent (7 wards), "
     "Harrow (6), Hounslow (6) and Ealing (3). Migration is the reason: 61% of residents of those wards were born "
     "outside the UK, against 41% for London.",
     "<p>The largest rises were Hounslow West (+11.3 points) and Wembley Hill (+10.8 points). Across all wards, change "
     "in Christian share rises with the share born abroad (Spearman ρ 0.65) and with recent arrival (ρ 0.55).</p>"),
    ("What are London's two mission fields?",
     "A secular field in the centre and inner north, where 27% of Londoners overall and up to 51% in some wards have "
     "no religion, and a multi-faith field in the east and west, where 25% of Londoners follow another religion. The gap "
     "between people and churches follows the multi-faith field, not the secular one.",
     "<p>Across 684 wards the Church Presence Gap Index correlates +0.75 with the share of other religions and −0.43 "
     "with the share of no religion. In the 50 wards with the largest gap, 51% of residents follow other faiths "
     "(32% Muslim, 8% Hindu) and only 15% have no religion.</p>"),
    ("Which language communities in London have few or no churches?",
     "Bengali has 101,976 speakers and 1 church tagged with that language; Urdu and Panjabi have 138,112 speakers and none; "
     "Turkish 69,642 and 1; Somali 37,348 and none. Chinese is the exception, with 50 churches for 59,626 speakers.",
     table(["Main language (Census 2021)", "Speakers", "Churches tagged"],
           [["Romanian", "159,333", "16"], ["Urdu or Panjabi", "138,112", "0"], ["Spanish", "117,459", "13"],
            ["Polish", "112,067", "3"], ["Bengali", "101,976", "1"], ["Portuguese", "94,203", "13"],
            ["Turkish", "69,642", "1"], ["Chinese", "59,626", "50"], ["Somali", "37,348", "0"],
            ["Amharic or Tigrinya", "14,854", "13"]],
           "Language tags exist for only 551 churches, so 0 often means “not in the index”, not “none exists”.")),
    ("How many Chinese churches are there in London?",
     "The map lists 50 Chinese-language churches, 45 of them with a confirmed meeting place, for 59,626 residents whose "
     "main language is Chinese: one church for every 1,193 speakers, against one for every 2,639 residents across London.",
     "<p>Of 43 churches with language detail, 28 hold services in Cantonese and 26 in Mandarin (16 in both). The churches "
     "are concentrated in the centre (Camden 6, Westminster 5) and in Sutton (5, one for every 308 speakers), while nine "
     "boroughs with 14,001 Chinese speakers have none: Lewisham, Kensington and Chelsea, Ealing, Haringey, Wandsworth, "
     "Hackney, Richmond, Waltham Forest and Hounslow. The Census counted main language in March 2021, so most Hong Kong "
     "BN(O) arrivals are not included.</p>"),
    ("Are there fewer churches where need is greatest?",
     "Yes. When London's wards are split into five equal groups by the Church Presence Gap Index, churches per 10,000 "
     "residents fall from 4.42 in the smallest-gap group to 2.72 in the largest-gap group (38% fewer), and church "
     "spending per resident falls from £68 to £31 (54% less).",
     table(["Wards by Gap Index", "Residents", "Churches per 10,000", "Church spend per resident", "Christian %"],
           [["Smallest gap (fifth 1)", "1.66m", "4.42", "£68", "48.5"], ["Fifth 2", "1.77m", "3.92", "£60", "46.0"],
            ["Fifth 3", "1.68m", "4.58", "£114", "41.6"], ["Fifth 4", "1.78m", "3.48", "£48", "37.9"],
            ["Largest gap (fifth 5)", "1.91m", "2.72", "£31", "30.7"]],
           "Fifth 3 is lifted by a few very large central churches. Spend is the three-year average of 3,148 churches "
           "with accounts; Catholic and Methodist spending is largely held at diocese or circuit level and is understated.")),
    ("Where in London is the gap between people and churches largest?",
     "In the East End, Southall and the Heathrow corridor. The ten wards with the highest Church Presence Gap Index are "
     "St Dunstan's, Poplar, Lansbury, Bromley South and Bromley North (Tower Hamlets), Southall Broadway, Southall West "
     "and Norwood Green (Ealing), Hounslow Heath (Hounslow) and Loxford (Redbridge).",
     "<p>The index gives equal weight to four measures: residents who are not Christian, deprivation, people per church "
     "within a 15-minute walk, and projected growth. 25 wards stay in the top 50 under every weighting tested: Tower "
     "Hamlets 10, Ealing 5, Redbridge 3, Hillingdon 2, Hounslow 2 and three others. Gaps cluster regionally (Global "
     "Moran's I 0.656), 15 wards have no confirmed worship place, and 135,515 people live in small areas with no "
     "confirmed church within 1 km.</p>"),
    ("How many more churches does London need?",
     "To give every ward the London average of one confirmed church per 2,639 residents, London is 978 churches short "
     "today and about 1,300 short by 2041 (1,292, range 972 to 1,369) once projected population growth is included.",
     table(["Borough", "Short today", "Needed by 2041", "Confirmed churches now", "Increase needed"],
           [["Ealing", "49", "84", "112", "+75%"], ["Barnet", "50", "75", "120", "+62%"],
            ["Hillingdon", "52", "73", "78", "+94%"], ["Tower Hamlets", "48", "69", "81", "+85%"],
            ["Redbridge", "49", "64", "91", "+70%"], ["Brent", "44", "64", "100", "+64%"],
            ["Hounslow", "50", "61", "84", "+73%"], ["Enfield", "45", "60", "103", "+58%"],
            ["Harrow", "48", "58", "67", "+87%"], ["Havering", "28", "45", "88", "+51%"]],
           "Ten boroughs, nine of them in Outer London, hold half of the need (653 of 1,292). Parity with the London "
           "average is a planning yardstick, not a statement of how many churches are enough.")
     + "<p>London is projected to gain 883,000 people between 2021 and 2036, and 37% of that growth falls in 43 wards "
       "growing by 40% or more. Those wards have 2.2 confirmed churches per 10,000 future residents, against 3.8 for "
       "London. Nine Elms (Wandsworth) is projected to grow 154% and has no confirmed church; Wembley Park (Brent) "
       "136% with one; North Acton (Ealing) 89% with one.</p>"),
    ("Which churches are least visible in the data?",
     "The fastest-growing ones. Half of London's 797 Pentecostal churches and about 70% of its 178 African Initiated (Aladura) "
     "churches have no confirmed meeting place, against 2% of Church of England and Catholic churches.",
     table(["Denomination group", "Churches", "Meeting place not confirmed", "Median yearly spend"],
           [["Church of England", "1,088", "2%", "£209k"], ["Pentecostal", "797", "50%", "£50k"],
            ["Independent evangelical", "387", "32%", "£58k"], ["Catholic", "357", "2%", "held by dioceses"],
            ["Baptist", "344", "12%", "£130k"], ["Methodist", "224", "5%", "£188k"],
            ["African Initiated (Aladura)", "178", "70%", "£27k"], ["No denomination group", "1,182", "73%", "£17k"]])
     + "<p>1,689 churches (33%) are shown at the centre of their ward because the registered address looks like a home "
       "or office; most meet in hired halls or houses. Ward counts therefore measure buildings better than "
       "congregations, and gaps in areas with many migrant churches may look larger than they are.</p>"),
    ("How is church money distributed in London?",
     "It is concentrated where need is lowest. The 100 highest-spending churches (2% of churches) spend £206 million of "
     "the £556 million total (37%), and only 4 of them stand in the fifth of wards with the largest gap. "
     "The median London church spends £66,000 a year.",
     "<p>57% of the 3,158 churches with accounts take in under £100,000 a year, and 39% spent more than they received "
     "in their latest year. The median church gets 83% of its income from donations. The Church of England is 21% of "
     "churches and 42% of spending; Pentecostal churches are 16% of churches and 17% of spending, on a median budget "
     "one quarter the size. The Top 100 hold £177 million of London's £315 million church reserves.</p>"),
    ("When were London's churches founded?",
     "Of the 625 churches with a known founding year, 42% were founded between 1837 and 1913, when London grew from 2 to "
     "7 million people. Since 1980 most founders have been Pentecostal, independent and network churches, and about 120 "
     "new church charities still register each year, 59% of them in Outer London.",
     table(["Founded", "Churches", "Of which Church of England", "In Inner London"],
           [["Before 1700", "101", "92", "58%"], ["1700–1836", "62", "48", "73%"], ["1837–1913", "263", "197", "52%"],
            ["1914–44", "32", "21", "9%"], ["1945–79", "29", "1", "48%"], ["1980–99", "48", "0", "44%"],
            ["2000 onwards", "90", "13", "54%"]],
           "Founding year is known for only 12% of churches and skews to historic, well-documented ones; foundations "
           "since 1980 are heavily under-counted. Charity registration dates (3,586 churches) show 293 registrations in "
           "the 1990s, 940 in the 2000s and 1,451 in the 2010s, though Church of England parishes had to register "
           "from 2009, which inflates those two decades.")),
    ("Is the gap the fault of one denomination?",
     "No. Every tradition has only 12% to 19% of its churches in the fifth of wards with the largest gap: Church of "
     "England 14%, Pentecostal 19%, Catholic 17%, Baptist 17%, Methodist 12%. The gap is a shared blind spot.",
     "<p>The briefing therefore names 35 wards to watch, chosen by seven published rules of five wards each: the core "
     "gap, the growth frontier, wards with no confirmed church, rising Christian share, fastest fall in Christian "
     "share, deprived and violent wards with thin presence, and the daytime mission field. 17 boroughs are "
     "represented; Ealing and Hounslow have five wards each.</p>"),
    ("How large is the typical London church?",
     "Among the 224 churches that publish a Sunday attendance figure, the median is 92 people and three in four gather "
     "fewer than 150. Only 4% of churches publish a figure and two-thirds of those are Church of England, "
     "so this describes church size, not total attendance in London.",
     "<p>A model built on these 224 figures gives about 388,000 attenders, roughly half of the 721,500 counted by the "
     "2012 London Church Census. The briefing reports this as a failed test: published attendance is too sparse and "
     "too Anglican to estimate a London total.</p>"),
    ("How far can these findings be trusted?",
     "The population figures match the Office for National Statistics exactly (8,799,689 residents; 40.7% Christian), "
     "and the gap ranking is stable: 41 of the top 50 wards stay in the top 50 when churches without a confirmed "
     "meeting place are handled differently. The main limits are below.",
     "<ul><li>Census religion is identity, not attendance. About 9% of Londoners attended church in 2012 when 48% said "
     "they were Christian.</li><li>One-third of churches have no confirmed meeting place; migrant churches are "
     "under-counted.</li><li>Language tags cover 551 churches and founding years 625.</li><li>Churches just outside "
     "Greater London are not counted, which affects wards on the edge.</li><li>Spending is not attendance, and "
     "diocesan and circuit accounts hide local spending.</li><li>A hand check of 30 church points that had been moved "
     "found 25 correct (about 83%).</li></ul>"),
]


def build(page, e, BASE, upd_iso):
    bad = check()
    if bad:
        raise SystemExit("findings page disagrees with the data:\n  " + "\n  ".join(bad))
    url = f"{BASE}findings/"
    title = "Where London's church is and is not: findings from 5,090 churches | Church Maps"
    desc = ("Christian identity in London fell from 58% to 41% in 20 years. The city is 978 churches short of an even "
            "spread today and about 1,300 short by 2041. Fourteen findings with figures, sources and limits.")
    toc = "".join(f'<li><a href="#q{i + 1}">{e(q)}</a></li>' for i, (q, _, _) in enumerate(QA))
    items = "".join(f'<h2 id="q{i + 1}">{e(q)}</h2><p><b>{e(a)}</b></p>{x}' for i, (q, a, x) in enumerate(QA))
    body = f"""<nav class="crumbs"><a href="https://churchmaps.org/">Church Maps</a> › <a href="{BASE}">London</a> › Findings</nav>
<h1>Where London's church is, and where it is not</h1>
<p>Findings from a study of 5,090 churches, 684 wards and 20 years of Census data, read from a missiology
perspective. By Freddy Law. {EDITION} edition; church data updated {DATA_DATE}.</p>
<p class="note">Each heading is a question and the bold sentence under it is the answer. The figures that can be
recomputed from the open data (25 of them) are checked each time this page is built; the rest come from the briefing. Please cite: Freddy Law, <i>Where London's church is, and
where it is not: a missiological briefing</i> ({EDITION}), churchmaps.org/london/findings.</p>
<ol class="toc">{toc}</ol>
{items}
<h2 id="sources">Sources and method</h2>
<p>Church data: The London Church Index (<a href="https://doi.org/10.5281/zenodo.25258058">doi:10.5281/zenodo.25258058</a>; <a href="{BASE}data/churches.csv">churches.csv</a>,
<a href="{BASE}data/wards.csv">wards.csv</a>; Open Database License), built from the Charity Commission register,
Catholic diocesan directories, OpenStreetMap, A Church Near You and the UK Chinese church directory.
Population: ONS Census 2001, 2011 and 2021; GLA 2024-based housing-led projections; English Indices of Deprivation 2025.
Schools: Department for Education register. Attendance benchmark: London Church Census 2012 (Brierley).</p>
<p>Methods: two-step floating catchment for people per nearby church (Luo and Wang 2003); a composite index with
uncertainty analysis (OECD/JRC 2008); Local Moran's I with 999 permutations; Spearman correlations across 684 wards;
ordinary least squares at ward level with each borough left out in turn. The models describe wards, not individuals.</p>
<p><a class="btn" href="{BASE}">Open the map</a><a class="btn alt" href="{BASE}facts/">Key facts</a><a class="btn alt" href="{BASE}borough/">All 33 boroughs</a></p>"""
    person = {"@type": "Person", "name": "Freddy Law", "url": "https://linktr.ee/freddylaw"}
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Report", "@id": url + "#report", "url": url, "headline": "Where London's church is, and where it is not",
         "name": title, "description": desc, "inLanguage": "en", "datePublished": "2026-12-11", "dateModified": upd_iso,
         "author": person, "publisher": {"@type": "Organization", "name": "Church Maps", "url": "https://churchmaps.org/"},
         "license": "https://opendatacommons.org/licenses/odbl/1-0/",
         "about": [{"@type": "Place", "name": "London"}, {"@type": "Thing", "name": "Churches in London"},
                   {"@type": "Thing", "name": "Religion in London"}],
         "isBasedOn": {"@id": BASE + "#dataset"},
         "isPartOf": {"@type": "WebSite", "name": "Church Maps", "url": "https://churchmaps.org/"}},
        {"@type": "Dataset", "@id": BASE + "#dataset", "name": "The London Church Index: 5,090 churches and 684 wards",
         "description": "Every church found in Greater London with denomination, location, languages and Charity "
                        "Commission finances, and for each of 684 wards the Census 2001, 2011 and 2021 religion "
                        "figures, deprivation, population projections and the Church Presence Gap Index.",
         "url": BASE, "identifier": "https://doi.org/10.5281/zenodo.25258058", "license": "https://opendatacommons.org/licenses/odbl/1-0/", "isAccessibleForFree": True,
         "creator": person, "dateModified": upd_iso, "temporalCoverage": "2001/2026",
         "spatialCoverage": {"@type": "Place", "name": "Greater London, United Kingdom"},
         "keywords": ["churches", "London", "Census 2021", "religion", "wards", "denominations", "missiology"],
         "variableMeasured": ["denomination", "location", "languages", "annual spending", "Christian share of residents",
                              "Church Presence Gap Index", "churches per 10,000 residents"],
         "distribution": [
             {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": BASE + "data/churches.csv"},
             {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": BASE + "data/wards.csv"},
             {"@type": "DataDownload", "encodingFormat": "application/geo+json",
              "contentUrl": BASE + "data/churches_points.geojson"}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q,
                                             "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a, _ in QA]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Church Maps", "item": "https://churchmaps.org/"},
            {"@type": "ListItem", "position": 2, "name": "London", "item": BASE},
            {"@type": "ListItem", "position": 3, "name": "Findings", "item": url}]}]}
    return page(title, desc, url, body, ld)


# ---------------------------------------------------------------- borough profiles (briefing appendix)
# The briefing's appendix has one slide per borough. The same figures are computed here from the open data,
# so all 33 boroughs are covered and the numbers move with the data. DECK holds the "short today, needed by
# 2041" pair printed in the briefing for eleven boroughs; profiles() stops the
# build if the computed pair differs, which keeps this code tied to the briefing's method.
DECK = {"Barking and Dagenham": (24, 34), "Barnet": (50, 75), "Brent": (44, 64), "Camden": (16, 18),
        "City of London": (0, 1), "Ealing": (49, 84), "Enfield": (45, 60), "Hillingdon": (52, 73),
        "Hounslow": (50, 61), "Harrow": (48, 58), "Havering": (28, 45)}
LENS = {"A": "one of the five core high-gap wards", "B": "among the wards needing most new churches by 2041",
        "C": "no confirmed church", "D": "among the largest rises in Christian share, 2011–21",
        "E": "among the largest falls in Christian share, 2001–21",
        "F": "deprived, high violence and three churches or fewer", "G": "among the most daytime workers per church"}
WATCH = {"St Dunstan's": "A", "Southall Broadway": "A", "Southall West": "A", "Poplar": "A", "Norwood Green": "A",
         "North Acton": "B", "Blackwall & Cubitt Town": "B", "Hounslow Heath": "B", "Fairlop": "B",
         "Greenwich Peninsula": "B", "Syon & Brentford Lock": "C", "Evelyn": "C", "Barnehurst": "C", "Roxbourne": "C",
         "Heath": "C", "Hounslow West": "D", "Wembley Hill": "D", "Southall Green": "D", "Cranford": "D",
         "Hounslow Central": "D", "Longbridge": "E", "Charville": "E", "Chadwell": "E", "Mayfield": "E",
         "Hillingdon West": "E", "Shepherd's Bush Green": "F", "Hammersmith Broadway": "F", "Finsbury Park": "F",
         "Northbury": "F", "Spitalfields & Banglatown": "F", "Regent's Park": "G", "Brimsdown": "G",
         "Stratford Olympic Park": "G", "Underhill": "G", "Wembley Park": "G"}
WATCH_B = {"Heath": "Barking and Dagenham", "Regent's Park": "Westminster", "Mayfield": "Redbridge",
           "Chadwell": "Redbridge", "Fairlop": "Redbridge", "Evelyn": "Lewisham", "Underhill": "Barnet"}


def _ord(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def profiles(e, BASE):
    """Return {borough: (html, [(question, answer), ...])} for all 33 boroughs."""
    import json
    W = list(csv.DictReader(open(ROOT / "data/wards.csv", encoding="utf-8")))
    C = [c for c in csv.DictReader(open(ROOT / "data/churches.csv", encoding="utf-8")) if c["scope"] != "National body"]
    t = (ROOT / "ur7.js").read_text(encoding="utf-8")
    U = json.JSONDecoder().raw_decode(t[t.index("window.UR7=") + 11:])[0]["w"]
    LR = json.loads((ROOT / "data/ward_languages.json").read_text(encoding="utf-8"))["rows"]

    def stats(ws, cs):
        pop = sum(_f(w["pop"]) for w in ws)
        sh = lambda k: sum(_f(w[k]) * _f(w["pop"]) for w in ws) / pop
        chc = sum(_f(w["chc"]) for w in ws)
        p21 = sum(_f(w["p21"]) for w in ws)
        den = {}
        for c in cs:
            if c["denom_group"]:
                den[c["denom_group"]] = den.get(c["denom_group"], 0) + 1
        return dict(pop=pop, chc=chc, per=pop / chc, none=sh("none"), oth=sh("oth"), abroad=sh("abroad"), imd=sh("imd"),
                    chr=sh("chr"), gr=(100 * (sum(_f(w["p36"]) for w in ws) / p21 - 1)) if p21 else None,
                    spend=sum(_f(c["spend3"]) for c in cs) / pop, n=len(cs),
                    unc=100 * sum(1 for c in cs if c["location_precision"] == "ward_centroid") / len(cs),
                    schools=round(sum(_f(w["cschools"]) for w in ws)),
                    short=sum(U[w["c"]][0] for w in ws), short41=sum(U[w["c"]][1] for w in ws),
                    trad=sorted(den.items(), key=lambda x: -x[1])[:3])

    names = sorted({w["b"] for w in W})
    S = {b: stats([w for w in W if w["b"] == b], [c for c in C if c["borough"] == b]) for b in names}
    L = stats([w for w in W if w["b"] != "City of London"], C)  # growth: the City has one GLA figure only
    Lall = stats(W, C)
    Lall["gr"] = L["gr"]
    bad = [f"{b}: briefing {DECK[b]}, data {(S[b]['short'], S[b]['short41'])}" for b in DECK
           if DECK[b] and DECK[b] != (S[b]["short"], S[b]["short41"])]
    if (Lall["short"], Lall["short41"], round(Lall["per"])) != (978, 1292, 2639):
        bad.append(f"London totals: {(Lall['short'], Lall['short41'], round(Lall['per']))}")
    if bad:
        raise SystemExit("borough profiles disagree with the briefing:\n  " + "\n  ".join(bad))
    by_thin = sorted(names, key=lambda b: -S[b]["per"])
    by_need = sorted(names, key=lambda b: -S[b]["short41"])
    pc = lambda v: f"{v:.1f}%"
    out = {}
    for b in names:
        s = S[b]
        ws = [w for w in W if w["b"] == b]
        thin, need = by_thin.index(b) + 1, by_need.index(b) + 1
        per = f"{round(s['per']):,}"
        nm = 'the City of London' if b == 'City of London' else b
        Nm = nm[0].upper() + nm[1:]
        thin_t = 'the densest of the 33 boroughs' if thin == 33 else 'the thinnest of the 33 boroughs' if thin == 1 else f'{_ord(thin)} thinnest of 33 boroughs'
        need_t = 'the smallest need' if need == 33 else 'the largest need' if need == 1 else f'the {_ord(need)} largest need'
        cmp_ = "thinner than" if s["per"] > Lall["per"] * 1.03 else "denser than" if s["per"] < Lall["per"] * 0.97 else "close to"
        q1 = (f"How many more churches does {nm} need?",
              f"{Nm} has one confirmed church for every {per} residents, {cmp_} the London average of one per 2,639 "
              f"({thin_t}). To match the London average it is {s['short']} "
              f"church{'es' if s['short'] != 1 else ''} short today and would need {s['short41']} more by 2041, "
              f"{need_t} of the 33 boroughs.")
        field = ("mainly people of other religions" if s["oth"] > s["none"] else "mainly people of no religion")
        q2 = (f"What is the religious make-up of {nm}?",
              f"{s['chr']:.1f}% of residents of {nm} said they were Christian in the 2021 Census, {s['none']:.1f}% said they had no "
              f"religion and {s['oth']:.1f}% followed another religion. Residents who are not Christian are {field}. "
              f"{s['abroad']:.1f}% were born outside the UK (London: {Lall['abroad']:.1f}%).")
        langs = sorted([r for r in LR if r[0] == b], key=lambda r: -r[2])[:3]
        lt = "; ".join(f"{r[1]} ({r[2]:,} speakers, {r[4]} church{'es' if r[4] != 1 else ''} tagged with that language)" for r in langs)
        q3 = (f"Which languages other than English are most spoken in {nm}?",
              f"{lt}. Language tags exist for only about one church in nine, so 0 can mean that a church is not "
              f"tagged, not that none exists.")
        tr = ", ".join(f"{k} ({v})" for k, v in s["trad"])
        q4 = (f"Which church traditions are largest in {nm}?",
              f"{tr}, of {s['n']:,} churches indexed. {s['unc']:.0f}% of them have no confirmed meeting place "
              f"(London: {Lall['unc']:.0f}%), and churches with accounts spend £{round(s['spend']):,} per resident a year "
              f"(London: £{round(Lall['spend'])}).")
        qa = [q1, q2, q3, q4]
        watch = [(w["n"], WATCH[w["n"]]) for w in ws if w["n"] in WATCH and WATCH_B.get(w["n"], b) == b]
        wt = ""
        if watch:
            wt = ("<h3>Wards to watch</h3><ul>" + "".join(
                f'<li><a href="{BASE}#w{[w for w in ws if w["n"] == n][0]["c"]}">{e(n)}</a>: {LENS[k]}</li>'
                for n, k in watch) + f'</ul><p class="note">From the 35 wards to watch in the '
                f'<a href="{BASE}findings/#q12">London findings</a>.</p>')
        gr = lambda v: "—" if v is None else f"{v:+.1f}%"
        rows = [["Residents per confirmed church", per, "2,639"], ["Churches short today", s["short"], "978"],
                ["More churches needed by 2041", s["short41"], "1,292"],
                ["Christian, % (2021)", pc(s["chr"]), pc(Lall["chr"])], ["No religion, %", pc(s["none"]), pc(Lall["none"])],
                ["Other religions, %", pc(s["oth"]), pc(Lall["oth"])],
                ["Born outside the UK, %", pc(s["abroad"]), pc(Lall["abroad"])],
                ["Deprivation (IMD 2025 score)", f"{s['imd']:.1f}", f"{Lall['imd']:.1f}"],
                ["Population growth 2021–36 (GLA)", gr(s["gr"]), gr(Lall["gr"])],
                ["Church spend per resident (3-year average)", f"£{round(s['spend']):,}", f"£{round(Lall['spend'])}"],
                ["Churches without a confirmed meeting place", f"{s['unc']:.0f}%", f"{Lall['unc']:.0f}%"],
                ["Schools with a Christian character", s["schools"], Lall["schools"]]]
        html_ = (f"<h2>{e(b)} in the London findings</h2>"
                 + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in qa) + wt
                 + table(["Measure", e(b), "London"], rows,
                         f"Computed from the map's open data, by the method of the December 2026 briefing "
                         f"(<a href=\"{BASE}findings/\">all London findings</a>). Parity with the London average is a "
                         f"planning yardstick, not a statement of how many churches are enough."))
        out[b] = (html_, qa)
    assert sum(h.count('<li>') for h, _ in out.values()) == 35, 'the watch list should place 35 wards'
    return out
