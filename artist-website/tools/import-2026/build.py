# Builds Draft 6's 2026 content from the artist's folder "MY WEB- 2026".
# Writes web images, the two data files and the catalogue PDFs into the repository.
import os, re, json, glob, sys
from PIL import Image, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from works_meta import M

SRC = "/mnt/user-data/uploads/AjayDhandare_Works/untitled folder/MY WEB- 2026"
TXT = "/home/claude/web2026/text"
PDFIMG = "/home/claude/web2026/pdfimg"
REPO = "/home/claude/repository/artist-website"
OUT_W = "images/2026/works"; OUT_S = "images/2026/shows"; OUT_C = "files/catalogues"
for d in (OUT_W, OUT_S, OUT_C, "data/2026"): os.makedirs(os.path.join(REPO, d), exist_ok=True)
sources = {}

def save(src, rel, maxside):
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    im.thumbnail((maxside, maxside), Image.LANCZOS)
    im.save(os.path.join(REPO, rel), "JPEG", quality=80, optimize=True, progressive=True)  # no EXIF written
    sources[rel] = os.path.relpath(src, os.path.dirname(SRC)) if src.startswith(SRC) else "catalogue: " + os.path.basename(src)
    return im.size

def para(name):
    t = open(os.path.join(TXT, name)).read().strip()
    return [p.strip() for p in t.split("\n\n") if p.strip()]

def statement(name):
    ps = para(name); title = ps.pop(0).strip("'’‘\" ").strip("''").strip(); sub = None
    if ps and ps[0].startswith("Ajay Dhandre |"): ps.pop(0)
    elif ps and len(ps[0]) < 80 and not ps[0].endswith("."): sub = ps.pop(0)
    return {"title": title, "subtitle": sub, "text": ps}

def num(f):
    b = os.path.basename(f); m = re.match(r"\D*?(\d+)", b)
    return (int(m.group(1)) if m else 999, b)

EXPAND = {"d/": "2011-2013/drawing-2012,2013/", "panting/": "2011-2013/panting/", "sculpture/": "2011-2013/sculpture/",
          "drawing-2014/": "2014-2015/drawing-2014/", "painting-2014-2015/": "2014-2015/painting-2014-2015/",
          "drawing-2020/": "2020-2024/drawing-2020/"}
def meta(rel):
    best = None
    for k, v in M.items():
        kk = k
        for a, b in EXPAND.items():
            if k.startswith(a): kk = b + k[len(a):]
        if rel.startswith(kk) and (best is None or len(kk) > len(best[0])): best = (kk, v)
    return best[1] if best else None

# ---- Periods and groups (folder order as the artist made it)
P = [
 dict(id="2004", label="2004", groups=[dict(dir="2004", cat="Drawings", st="WORKS__2004__statement-2004.txt",
      d=("Waterproof ink pen on paper", "27 × 20 in", 2004))]),
 dict(id="2005", label="2005", groups=[dict(dir="2005", cat="Works on paper", st="WORKS__2005__statement_-2005.txt",
      d=("Watercolour on paper", "16 × 12 in", 2005))]),
 dict(id="2006", label="2006", groups=[dict(dir="2006", cat="Works on paper", st="WORKS__2006__statement_-2006.txt",
      d=("Watercolour on paper", None, 2006))]),
 dict(id="2007", label="2007", groups=[dict(dir="2007", cat="Works on paper", st=None, d=(None, None, 2007))]),
 dict(id="2008-2010", label="2008–2010", groups=[dict(dir="2008-2010", cat="Works on paper", st="WORKS__2008-2010__statement-2008_to_2010.txt", d=(None, None, None))]),
 dict(id="2011-2013", label="2011–2013", groups=[
   dict(dir="2011-2013/drawing-2012,2013", key="drawings", label="Drawings, 2012–2013", cat="Drawings", st="WORKS__2011-2013__drawing-2012,2013__drawing_statement__-2011_to_2013.txt", d=(None, None, None)),
   dict(dir="2011-2013/panting", key="paintings", label="Paintings, 2011–2013", cat="Paintings", st="WORKS__2011-2013__panting__painting_statement-2011_to_2013.txt", d=(None, None, None)),
   dict(dir="2011-2013/sculpture", key="sculpture", label="Sculpture, 2011–2013", cat="Sculpture", st="WORKS__2011-2013__sculpture__statement_sculpture-2013to_2014.txt", d=(None, None, None))]),
 dict(id="2014-2015", label="2014–2015", groups=[
   dict(dir="2014-2015/drawing-2014", key="drawings", label="Drawings, 2013–2014", cat="Drawings", st=None, d=(None, None, None)),
   dict(dir="2014-2015/painting-2014-2015", key="paintings", label="Paintings, 2014–2015", cat="Paintings", st="WORKS__2014-2015__painting-2014-2015__painting__statement-2014to2015.txt", d=(None, None, None))]),
 dict(id="2016-2019", label="2016–2019", groups=[dict(dir="2016-2019", cat="Installations", st="WORKS__2016-2019__2020_-Installation.txt", d=(None, None, None))]),
 dict(id="2020-2024", label="2020–2024", groups=[dict(dir="2020-2024/drawing-2020", cat="Drawings", st="WORKS__2020-2024__drawing-2020__drawing_statement-2020.txt", d=("Drawing on paper", "12 × 8 in", 2020))]),
 dict(id="2025-2026", label="2025–2026", groups=[dict(dir="2025-2026", cat="Paintings", st="WORKS__2025-2026__Statement-_2025.txt", d=(None, None, 2025))]),
]
ORDER_2016 = ["The Found & the Made -01", "The Found & the Made -detail", "012", "011", "010", "09", "013-2017"]

works = []; periods = []
for p in P:
    pout = dict(id=p["id"], label=p["label"], groups=[])
    for g in p["groups"]:
        files = [f for f in glob.glob(os.path.join(SRC, "WORKS", g["dir"], "*")) if f.lower().endswith((".jpg", ".jpeg"))]
        if p["id"] == "2016-2019":
            files.sort(key=lambda f: next(i for i, k in enumerate(ORDER_2016) if os.path.basename(f).startswith(k)) * 100 + num(f)[0])
        elif p["id"] == "2008-2010":
            files.sort(key=lambda f: (os.path.basename(f)[3:7], num(f)))
        else:
            files.sort(key=num)
        gkey = g.get("key", "")
        gid = p["id"] + ("-" + gkey if gkey else "")
        ids = []
        for i, f in enumerate(files, 1):
            rel = os.path.relpath(f, os.path.join(SRC, "WORKS"))
            wid = f"{gid}-{i:02d}"
            m = meta(rel)
            dm, ds, dy = g["d"]
            title, medium, size, year = (m or (None, None, None, None))
            if size is None and p["id"] == "2006":
                mm = re.search(r"size (\d+)''x ?(\d+)", rel); size = f"{mm.group(1)} × {mm.group(2)} in" if mm else None
            if title is None and p["id"] == "2020-2024":
                mm = re.match(r"cov-c(\d+)", os.path.basename(rel), re.I); title = f"COV-C{mm.group(1)}" if mm else None
            w, h = save(f, f"{OUT_W}/{wid}.jpg", 1400)
            rec = {"id": wid, "period": p["id"], "group": gid, "category": g["cat"], "year": year or dy,
                   "medium": medium or dm, "src": f"{OUT_W}/{wid}.jpg", "w": w, "h": h}
            if title: rec["title"] = title
            if size or ds: rec["size"] = size or ds
            rec = {k: v for k, v in rec.items() if v is not None}
            works.append(rec); ids.append(wid)
        gout = dict(id=gid, label=g.get("label"), count=len(ids))
        if g["st"]: gout["statement"] = statement(g["st"])
        pout["groups"].append({k: v for k, v in gout.items() if v is not None})
    periods.append(pout)
byTitle = {}
for w in works:
    byTitle.setdefault(w.get("title"), w["id"])

# ---- Exhibition pictures
EX = os.path.join(SRC, "EXHIBITIONS")
def shot(show, n, path, kind, cap=None, from_pdf=False):
    src = os.path.join(PDFIMG, path) if from_pdf else os.path.join(EX, path)
    rel = f"{OUT_S}/{show}-{n:02d}.jpg"
    w, h = save(src, rel, 1600)
    d = {"src": rel, "w": w, "h": h, "kind": kind}
    if cap: d["cap"] = cap
    return d

def shots(show, items):
    out = []
    for i, it in enumerate(items, 1):
        out.append(shot(show, i, *it))
    return out

A20 = "ART MUSING-20TH ANNIVERSARY-2019/"
exhibitions = [
 dict(id="ephemeral", year=2026, kind="Two-person exhibition", title="Ephemeral", with_="Krishnendu Porel",
      venue="Art Musings", address="1 Admiralty Building, Colaba", city="Mumbai", dates="5 June – 31 July 2026",
      text=["Ephemeral explores what it means to be human in a time where nothing, neither the past nor the present, are ours to hold. The exhibit fosters dialogue between the works of Ajay Dhandre and Krishnendu Porel, who ask the questions that bind all of us together, questions about our very existence.",
            "Ajay Dhandre’s practice reflects his philosophical musings on the dichotomy between the objective and the subjective, culminating in a desire to find his own language. This particular series uses the language of the natural and the artificial, juxtaposed against one another to draw pressing inquiries into what is to become of us, and at whose hands. The fleshy softness of the brain is placed next to the clean, mechanical perfection of the apparatus, the germinating plants fragment into circuit-like nodes and equations, and the line between man and machine blur ever so subtly.",
            "Perhaps, in the midst of this journey, you may find your own language with which to answer these questions."],
      source="From the gallery’s text for the exhibition",
      catalogue=("EXHIBITIONS/EPHEMERAL-2026/EPHEMERAL-CATALOGUE.pdf", "ephemeral-2026.pdf"),
      pics=[("EPHEMERAL-2026/2026-02.jpg", "print", "Exhibition card, Ephemeral, Art Musings, 2026"),
            ("EPHEMERAL-2026/2026-03.jpg", "view"), ("EPHEMERAL-2026/2026-04.jpg", "view"), ("EPHEMERAL-2026/2026-05.jpg", "view"), ("EPHEMERAL-2026/2026-06.jpg", "view"),
            ("eph-002-002.jpg", "work", "Architects of the Living Structure, 2011. Watercolour and graphite on paper | 22 × 30 in", True),
            ("eph-003-005.jpg", "work", "Portal of the Proto-Mechanisms, 2011. Watercolour and graphite on paper | 22 × 30 in", True),
            ("eph-004-008.jpg", "work", "The Cognitive Reactor, 2011. Watercolour and graphite on paper | 22 × 30 in", True),
            ("eph-005-011.jpg", "work", "The Emergence of Synthetic Consciousness, 2011. Watercolour and graphite on paper | 22 × 30 in", True),
            ("eph-006-014.jpg", "work", "Cellular Cosmos in Bloom, 2019. Graphite on paper | 8 × 11 in", True),
            ("eph-007-017.jpg", "work", "Germination of the Inner Pulse, 2019. Graphite on paper | 8 × 11 in", True),
            ("eph-008-020.jpg", "work", "Ontology of Mutation, 2023. Drawing on paper | 60 × 60 in", True)]),
 dict(id="monsoon-ensemble", year=2025, kind="Group exhibition", title="Monsoon Ensemble ’25",
      venue="Art Musings", city="Mumbai", dates="August 2025",
      text=["Monsoon Ensemble ’25 brings together works by a group of 16 diverse artists. The varied body of works in a palette of monochrome grays and browns complement each other, drawing from various sources and coming together in a smooth synthesis of disparate styles.",
            "The aura of science fiction surrounds Ajay Dhandre’s meticulously detailed painting in pencil."],
      source="From the gallery’s text for the exhibition",
      catalogue=("EXHIBITIONS/Monsoon Ensemble-2025/Monsoon-Ensemble-25.pdf", "monsoon-ensemble-2025.pdf"),
      pics=[("mon-019-000.jpg", "view", None, True),
            ("mon-020-003.jpg", "work", "Ontology of Mutation, 2023. Drawing on paper | 60 × 60 in", True),
            ("mon-044-005.jpg", "work", "The Involution Sphere, 2020. Drawing on paper | 84 × 54 in", True)]),
 dict(id="showkeen", year=2025, kind="Group exhibition", title="Showkeen", subtitle="An exhibition of modern and contemporary Indian art",
      venue="Nehru Centre", address="2nd floor, Worli", city="Mumbai", dates="18–20 April 2025", credit="Presented by AstaGuru",
      pics=[("SHOWKEEN-2025/2024-01.jpg", "print", "Invitation, Showkeen, presented by AstaGuru, 2025"),
            ("SHOWKEEN-2025/2024-02.jpg", "view"), ("SHOWKEEN-2025/2024-03.jpg", "view"),
            ("SHOWKEEN-2025/2024-04.jpg", "people"), ("SHOWKEEN-2025/2024-05.jpg", "people"), ("SHOWKEEN-2025/2024-06.jpg", "people"),
            ("SHOWKEEN-2025/2024-07.jpg", "people"), ("SHOWKEEN-2025/2024-08.jpg", "people")]),
 dict(id="the-book-project", year=2025, kind="Group exhibition", title="The Book Project", credit="Curated by Shijo Jacob. Presented by Apparao Galleries",
      venue="Shridharani Gallery", address="Triveni Kala Sangam, 205 Tansen Marg", city="New Delhi", dates="25 February – 5 March 2025",
      also="Earlier shown as part of ‘Imprint: The Paper and Book Project’ at Apparao Galleries, Chennai, 22 January – 15 February 2025.",
      text=["Sketchbooks and book art provide intimate glimpses into the creative process. Sketchbooks, often seen as personal diaries, are spaces where raw ideas first take shape. They contain fragmented thoughts, spontaneous sketches, and intricate studies, capturing the energy and fluidity of an evolving vision. These pages are not mere rough drafts but reflections of a dynamic process, offering a rare opportunity to witness creativity at its most unfiltered.",
            "Book art transforms traditional books into sculptural and narrative works that challenge conventional boundaries. Artists reimagine books through cutting, layering, and folding, blending text, imagery, and structure to explore themes of identity, memory, and culture. Together, sketchbooks and book art reveal the contradictions and complexities of creativity—personal yet universal, experimental yet intentional."],
      source="From the curator’s text for the exhibition",
      pics=[("THE BOOK PROJECT-2025/2025-08.jpg", "print", "Invitation, The Book Project, Shridharani Gallery, New Delhi, 2025"),
            ("THE BOOK PROJECT-2025/2025-09.jpg", "print", "A page from the artist’s sketchbook, The Book Project, 2025"),
            ("THE BOOK PROJECT-2025/2025-05.jpg", "print", "Invitation, The Book Project at Apparao Galleries, Chennai, 2025"),
            ("THE BOOK PROJECT-2025/2025-01.jpg", "print", "Invitation, Imprint: The Paper and Book Project, Apparao Galleries, Chennai, 2025"),
            ("THE BOOK PROJECT-2025/2025-010.jpg", "view"), ("THE BOOK PROJECT-2025/2025-011.jpg", "view"), ("THE BOOK PROJECT-2025/2025-012.jpg", "view"),
            ("THE BOOK PROJECT-2025/2025-013.jpg", "view"), ("THE BOOK PROJECT-2025/2025-06.jpg", "view"), ("THE BOOK PROJECT-2025/2025-07.jpg", "view"),
            ("THE BOOK PROJECT-2025/2025-04.jpg", "people")]),
 dict(id="castle-of-crossed-destinies", year=2019, kind="Group exhibition", title="The Castle of Crossed Destinies",
      with_="Baiju Parthan, Chittrovanu Mazumdar and Nandan Purkayastha",
      venue="Art Musings", address="1 Admiralty Building, Colaba", city="Mumbai", dates="From 5 March 2019",
      credit="Part of ‘The 20th’, curated by Ranjit Hoskote",
      text=["The first of the five exhibitions, The Castle of Crossed Destinies, featuring four artists whose individually distinctive oeuvres intersect at key points. All of them are devoted to a consideration of the unpredictable convergence of past and future. All are held in rapture by the simultaneity of fossil, trace, engine and dream. All, in different ways, reflect pensively on what it means to be human as well as animal or machine, to belong to several species or categories of being at the same time.",
            "Ajay Dhandre is a time-traveller, shuttling between an evocation of rediscovered pasts and imagined futures. In his works, such as ‘The Found and the Made’ and ‘Back to the Future 1 and 2’, he combines natural and human-made objects into a record of the interaction between a species and its habitat. In his art, he has often brought together fossils and relics suggesting geological deep time, as well as composite forms signalling epochs to come, such as cyborgs, robots, prosthetic devices and interstellar probes."],
      source="From the gallery’s text for the exhibition",
      catalogue=("EXHIBITIONS/The Castle of Crossed Destinies-2019/E-CatalogueThe-Castle-of-Crossed-Destinies2019 (2).pdf", "castle-of-crossed-destinies-2019.pdf"),
      pics=[(A20 + "2019-02.jpg", "print", "Exhibition card, The Castle of Crossed Destinies, Art Musings, 2019"),
            ("The Castle of Crossed Destinies-2019/2019-03.jpg", "view"), ("The Castle of Crossed Destinies-2019/2019-04.jpg", "view"),
            ("The Castle of Crossed Destinies-2019/2019-02.JPG", "work", "The Found & the Made, 2018. Natural and man-made objects on canvas | 64 × 115 in"),
            ("The Castle of Crossed Destinies-2019/2019-06.JPG", "work", "Back to the Future-1, 2018. Natural and man-made objects | 12 × 36 × 8 in"),
            ("The Castle of Crossed Destinies-2019/2019-05.JPG", "work", "Back to the Future-2, 2018. Natural and man-made objects | 12 × 32 × 8 in")]),
 dict(id="art-musings-20", year=2019, kind="Group exhibition", title="The 20th: The Opening Plenary", credit="Curated by Ranjit Hoskote",
      venue="Jehangir Art Gallery", address="Mahatma Gandhi Road, Kala Ghoda", city="Mumbai", dates="12–18 February 2019",
      text=["2019 marked the 20th anniversary of the founding of Gallery Art Musings, one of the earliest galleries to have been established in South Mumbai’s Colaba area. The occasion was celebrated through a year-long cycle of exhibitions, collectively titled The 20th, curated by Ranjit Hoskote. The first event of this cycle, ‘The Opening Plenary’, showed works by 20 artists, all created especially for the occasion.",
            "Ajay Dhandre showed ‘The Found & the Made’ (2018), natural and man-made objects on canvas, in a glass vitrine; an arrangement of fossil-bearing stones in concentric circles on a cement platform; and a set of framed drawings."],
      source="Adapted from the gallery’s text for the exhibition",
      catalogue=("EXHIBITIONS/ART MUSING-20TH ANNIVERSARY-2019/E-Catalogue-The-20th2019 (1).pdf", "the-20th-2019.pdf"),
      pics=[(A20 + "2019-01.jpg", "print", "Invitation, The 20th, Jehangir Art Gallery, 12 February 2019")]
         + [(A20 + f"The 20th, Jehangir  art Gallery View - {n}.jpg", "view") for n in (24, 25, 23, 22, 21)]
         + [(A20 + f"2019-{n}.JPG", "view") for n in ("05", "06", "07", "08", "09", "12")]
         + [(A20 + "2019-04.jpg", "people")] + [(A20 + f"2019-{n}.JPG", "people") for n in ("10", "11", "013", "014", "015", "016", "017", "018", "019", "020", "021", "022", "023", "024")]),
 dict(id="the-creator-series", year=2017, kind="Solo exhibition", title="The Creator Series",
      venue="Art Musings", address="1 Admiralty Building, Colaba", city="Mumbai", dates="From 20 April 2017",
      text=["Dhandre’s concept is the revolution of a future language that is being generated by technological progress. The aura of science fiction surrounds his meticulously detailed paintings. His frames are populated by mechanical-organic composite forms: cyborgs, robots, prosthetic devices that extend the reach of body as well as consciousness, and interstellar probes.",
            "In this series, Dhandre investigates the dawn of an era of revolutionary experiments. Humans become more machine-like and morph into cyborgs, the line between biology and technology starts to blur. The seamless merging of intelligent machines with organic life gives rise to a new hybrid reality, a new knowledge, indicating an evolutionary step into the future of human history."],
      source="From the gallery’s text for the exhibition",
      pics=[("THE CREATOR SERIES-2017/2017-02.JPG", "view")]),
 dict(id="troika", year=2016, kind="Group exhibition", title="Troika", with_="Gopikrishna and Raghava K K",
      venue="Art Musings", address="1 Admiralty Building, Colaba", city="Mumbai", dates="2–31 May 2016",
      text=["Art Musings presented ‘Troika’, a group exhibition of recent paperworks by Raghava K K, Gopikrishna and Ajay Dhandre.",
            "Ajay Dhandre’s meticulously detailed paintings have the aura of science fiction. His interest in chimeras, hybrids and devices is significant. It articulates his understanding of the future as an outcome of crossovers, genetic experiments, laboratory side effects and the confluences of diverse impulses."],
      source="From the gallery’s text for the exhibition",
      catalogue=("EXHIBITIONS/Troika-2016/E-Catalogue-Troika-2016.pdf", "troika-2016.pdf"),
      pics=[("Troika-2016/2016-02.jpg", "view"), ("Troika-2016/2016-03.jpg", "view")]),
 dict(id="india-art-fair", year=2014, kind="Art fair", title="India Art Fair", credit="Presented by Art Musings",
      city="New Delhi", dates="January–February 2014",
      text=["For the India Art Fair 2014, Art Musings showed the works of six artists: S H Raza, Baiju Parthan, Smriti Dixit, Raghava K K, Nilofer Suleman and Ajay Dhandre.",
            "The aura of science fiction surrounds Ajay Dhandre’s meticulously detailed paintings. His frames are populated by mechanical-organic composite forms: cyborgs, robots, prosthetic devices that extend the reach of body as well as consciousness and interstellar probes. Dhandre’s interest in hybrids and devices is significant."],
      source="From the gallery’s text for the exhibition",
      pics=[("INDIA ART FAIR-2014/2014-02.JPG", "view"), ("INDIA ART FAIR-2014/2014-03.JPG", "view"), ("INDIA ART FAIR-2014/2014-04.JPG", "people")]),
 dict(id="black-white", year=2013, kind="Group exhibition", title="Black/White",
      venue="Art Musings", address="1 Admiralty Building, Colaba", city="Mumbai", dates="3 June – 15 July 2013",
      text=["A group show of leading artists working in black and white, including Paresh Maity, Jayasri Burman, Laxma Goud, T. Vaikuntam, Raghava K K, Lalu Prasad Shaw and Nandan Purkayastha.",
            "The aura of science fiction surrounds Ajay Dhandre’s delightful, meticulously detailed paintings. The mechanisms and habitats that he conjures up are presented as jewel-like specimens in a museum of predictions."],
      source="From the gallery’s text for the exhibition",
      catalogue=("EXHIBITIONS/Black-White-2013/E-Catalogue-Black-White (1).pdf", "black-white.pdf"),
      pics=[("bw-026-001.jpg", "work", "Bio-Ship-BI36. Drawing on paper | 12 × 15 in", True),
            ("bw-026-002.jpg", "work", "Molecule Robot-R66. Drawing on paper | 12 × 15 in", True),
            ("bw-027-003.jpg", "work", "Cyber Infant-C83. Drawing on paper | 12 × 15 in", True)]),
 dict(id="quarto", year=2012, kind="Group exhibition", title="Quarto 2012", with_="Pradeep PP, Shruti Nelson and Viveek Sharma",
      venue="Art Musings", address="1 Admiralty Building, Colaba", city="Mumbai", dates="28 April – 20 May 2012",
      text=["Ajay Dhandre investigates the dawning of an era of revolutionary experiments. Humans morph into cyborgs, the line between biology and technology starts to blur. The seamless merging of intelligent machines with organic life gives rise to a new hybrid reality, indicating an evolutionary step into the future of human history."],
      source="From the gallery’s text for the exhibition", pics=[]),
 dict(id="group-show-2011", year=2011, kind="Group exhibition", title="A Group Show", with_="Raghava K K, Shibu Natesan and Viveek Sharma",
      venue="Art Musings", address="1 Admiralty Building, Colaba", city="Mumbai", dates="12 January – 1 February 2011",
      text=["Works on display included recent watercolour paintings. Ajay Dhandre’s works investigate the revolution of a future visual language that is being generated by technological progress, with reference to a new hyper-technological research in natural organism and artificial material investigation."],
      source="From the gallery’s text for the exhibition",
      pics=[("A Group Show -2011/Ajay-Dhandre-Cyborg-C60-Watercolour-Pencil-on-Paper-60-x-66-400x400.jpg", "work", "Cyborg-C60. Watercolour and pencil on paper | 60 × 66")]),
 dict(id="hyper-bio-nano-materialism", year=2007, kind="Solo exhibition", title="Hyper-Bio-Nano Materialism",
      venue="Max Mueller Bhavan, Museum Gallery", city="Mumbai", dates="2007",
      text=["His first solo exhibition: drawings and watercolours of spacecraft, habitats and hybrid creatures, including reworkings of Michelangelo’s David and The Creation of Adam as androids."],
      credit="Catalogue essay by Ranjit Hoskote",
      pics=[("HYPER - BIO- NANO- MATERIALISM-2007/2007-" + n + ".JPG", "people") for n in ("04", "05", "06", "07", "08", "09", "010", "011", "012", "013", "014", "015", "016", "017", "018", "019", "020", "021", "022", "023")]
         + [("HYPER - BIO- NANO- MATERIALISM-2007/2007-03.jpg", "press", "Abhijeet Tamhane, ‘Ajay Dhandre Confronts the Coexistence of Science and Emotion’, Art & Deal, 2008"),
            ("HYPER - BIO- NANO- MATERIALISM-2007/2007-02.jpg", "press", "Art & Deal, 2008 (continued)")]),
]

out_ex = []
for x in exhibitions:
    pics = x.pop("pics"); cat = x.pop("catalogue", None)
    if "with_" in x: x["with"] = x.pop("with_")
    x["images"] = shots(x["id"], [tuple(list(p) + [None] * (4 - len(p))) if len(p) < 4 else p for p in pics])
    if cat:
        x["catalogue"] = f"{OUT_C}/{cat[1]}"
        sources[x["catalogue"]] = "MY WEB- 2026/" + cat[0]
    out_ex.append(x)

# Hoskote's full essay for the 2007 show
hos = para("2007-01- RANJIT HOSKOTE.txt")
essay = [p for p in hos if len(p) > 200]
out_ex[-1]["essay"] = {"title": "Whispering in the Robot’s Ears", "by": "Ranjit Hoskote", "place": "Bombay, December 2007",
                       "text": [p.replace("'", "’").replace(" - ", " – ") for p in essay]}

# ---- About: the artist's essay and biography
ess = para("ABOUT__Final_essay_for_website_2026.txt")
site = {
 "artist": "Ajay Dhandre",
 "gallery": {"entrance": "images/home/found-and-made.jpg",
             "entranceTitle": "The Found & the Made, 2018. Natural and man-made objects on canvas, 64 × 115 in",
             "entranceFocus": "58% 38%", "aboutBanner": "images/2026/works/2025-2026-01.jpg"},
 "essay": {"title": ess[1], "text": ess[2:]},
 "bio": {
  "title": "An Odyssey Through Artistic Evolution",
  "intro": ["Ajay Dhandre, born on 12 June 1977, stands at the confluence of traditional artistic disciplines and futuristic thinking, merging organic forms with futuristic visions. His educational foundation — a Bachelor of Fine Arts in Painting from the Government College of Art, Nagpur, in 2001, and a Master of Fine Arts from CISFA College of Art, Nagpur, in 2018 — provided him with the technical prowess and theoretical grounding to explore and express complex narratives through his art."],
  "sections": [
   {"heading": "Solo exhibitions", "items": [
     ["2017", "‘The Creator Series’, Art Musings, Mumbai, a significant exploration of creation and existential synergy"],
     ["2009", "Artist of the Month, Saffronart, Mumbai"],
     ["2007", "Max Mueller Bhavan, Museum Gallery, Mumbai, an early glimpse into his evolving vision"]]},
   {"heading": "Two-person exhibition", "items": [
     ["2026", "‘Ephemeral’, Art Musings, 1 Admiralty Building, Colaba, Mumbai"]]},
   {"heading": "Group exhibitions", "intro": "His participation in group shows reflects his engagement with the broader artistic community and his contribution to various thematic explorations.", "items": [
     ["2025", "‘Showkeen’, an exhibition of modern and contemporary Indian art presented by AstaGuru, Nehru Centre, Mumbai"],
     ["2025", "‘The Book Project’, curated by Shijo Jacob, Shridharani Gallery, New Delhi, presented by Apparao Galleries"],
     ["2024", "‘Cosmic Duality’, Apparao Galleries, Delhi"],
     ["2019", "‘The Castle of Crossed Destinies’, Art Musings, 1 Admiralty Building, Colaba, Mumbai"],
     ["2019", "‘The 20th’, the 20th anniversary exhibition of Art Musings, Jehangir Art Gallery, Mumbai"],
     ["2014–2017", "The ‘Black/White’ and ‘Quarto’ series, Art Musings, Mumbai"],
     ["2016", "‘Troika’, Art Musings, 1 Admiralty Building, Colaba, Mumbai"],
     ["2014", "India Art Fair, presented by Art Musings"],
     ["2012", "‘Quarto 12’, Art Musings, 1 Admiralty Building, Colaba, Mumbai"],
     ["2010", "‘The Evolution of the Species’, ICIA Gallery, Mumbai, where his work delved into themes of growth and the future of species"]]},
   {"heading": "Residency and national workshop", "items": [
     ["2018", "National Masters Artists’ Workshop, State University of Performing and Visual Arts, Rohtak"],
     ["2011", "Artist residency, Centre d’Art Marnay Art Centre (CAMAC), France"]]},
   {"heading": "Art camps and research tours", "items": [
     ["2011", "Art research tour through France, Spain and Italy, deepening his connection to European art and culture"],
     ["2007–2009", "RPG’s Annual Art Camp, Mumbai, and an art camp in the Maldives"],
     ["2003", "Art camps including at the City Palace, Jaipur"]]},
   {"heading": "Grants, auctions and participations", "items": [
     ["2015–2024", "AstaGuru online auctions of contemporary Indian art (2015, 2016, 2019, 2021, 2023, 2024)"],
     ["2011", "Ratan Tata Foundation travel grant"],
     ["2009", "Sotheby’s auction of Indian art, London"],
     ["2004", "6th Bharat Bhavan International Biennial of Print, Bhopal"]]}]},
 "critics": [
  {"lead": True, "show": "hyper-bio-nano-materialism", "by": "Ranjit Hoskote", "source": "‘Whispering in the Robot’s Ears’, catalogue essay, Bombay, December 2007",
   "quote": "The aura of science fiction surrounds Ajay Dhandre’s delightful, meticulously detailed paintings. The mechanisms and habitats that he conjures up are presented as jewel-like specimens in a museum of predictions."},
  {"lead": True, "show": "hyper-bio-nano-materialism", "by": "Abhijeet Tamhane", "source": "‘Ajay Dhandre Confronts the Coexistence of Science and Emotion’, Art & Deal, 2008",
   "quote": "What looked like spaceships and space-stations could also be seen as exotic beetle-like creatures for the non-organic age."},
  {"show": "castle-of-crossed-destinies", "by": "Art Musings", "source": "The Castle of Crossed Destinies, 2019",
   "quote": "Ajay Dhandre is a time-traveller, shuttling between an evocation of rediscovered pasts and imagined futures."}],
 "periods": periods,
 "exhibitions": out_ex,
 "contact": {"email": "dhandre2ajay@yahoo.co.in", "location": "Wardha, Maharashtra, India"},
}

def js(name, var, obj):
    with open(os.path.join(REPO, "data/2026", name), "w") as f:
        f.write(f"// Generated from the artist's folder \"MY WEB- 2026\" by tools/import-2026. Edit freely: the site only reads this file.\n")
        f.write(f"window.{var} = " + json.dumps(obj, ensure_ascii=False, indent=1) + ";\n")
js("site.js", "SITE", site)
js("works.js", "SITE_WORKS", works)
json.dump(sources, open(os.path.join(REPO, "docs/image-sources-2026.json"), "w"), ensure_ascii=False, indent=1)
print(len(works), "works;", sum(len(x["images"]) for x in out_ex), "exhibition images;", len(out_ex), "shows")
print("untitled:", [w["id"] for w in works if "title" not in w])
print("dup titles:", sorted({w.get("title") for w in works if w.get("title") and sum(1 for v in works if v.get("title") == w.get("title")) > 1}))
