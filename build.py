#!/usr/bin/env python3
"""Builds the whole site (Swedish at /, English at /en/) from the content in this file.

    uv run --with pillow build.py
"""
import html, pathlib, re
from PIL import Image

ROOT = pathlib.Path(__file__).parent
SITE = "https://philip4500.github.io"
MAIL, TEL = "philip.tangerstad@gmail.com", "+46732684198"
LINKEDIN, GITHUB = "https://www.linkedin.com/in/philip-t%C3%A4ngerstad/", "https://github.com/philip4500"
VER = "6"

class Page:
    def __init__(s, lang, path): s.lang, s.path = lang, path
    def t(s, sv, en): return sv if s.lang == "sv" else en
    @property
    def depth(s): return len([x for x in s.path.split("/") if x]) + (s.lang == "en")
    @property
    def up(s): return "../" * s.depth or "./"                       # to the site root
    @property
    def home(s): return "../" * len([x for x in s.path.split("/") if x]) or "./"  # to this language's start page

def img(p, name, alt, sizes="100vw", eager=False, cls="", vt=""):
    fs = sorted((ROOT / "assets/img").glob(f"{name}-[0-9]*.webp"), key=lambda f: int(f.stem.rsplit("-", 1)[1]))
    dims = [Image.open(f).size for f in fs]; w, h = dims[-1]
    srcset = ", ".join(f"{p.up}assets/img/{f.name} {d[0]}w" for f, d in zip(fs, dims))
    a = ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
    st = f' style="view-transition-name:{vt}"' if vt else ""
    c = f' class="{cls}"' if cls else ""
    return f'<img src="{p.up}assets/img/{fs[0].name}" srcset="{srcset}" sizes="{sizes}" width="{w}" height="{h}" alt="{html.escape(alt)}"{a}{c}{st}>'

def clip(p, name, poster, label):
    w, h = Image.open(ROOT / f"assets/img/{poster}-720.webp").size
    return (f'<div class="clip"><video muted loop playsinline preload="none" width="{w}" height="{h}" poster="{p.up}assets/img/{poster}-720.webp" aria-label="{label}">'
            f'<source src="{p.up}assets/video/{name}.mp4" type="video/mp4"></video>'
            f'<button type="button" hidden data-play="{p.t("Spela klippet","Play clip")}" data-pause="{p.t("Pausa klippet","Pause clip")}"><i></i></button></div>')

def fig(inner, cap="", cls=""): return f'<figure class="{cls}">{inner}' + (f"<figcaption>{cap}</figcaption>" if cap else "") + "</figure>"

def shell(p, title, desc, body, scripts=(), og=None, cls=""):
    og = og or ("og.png" if p.lang == "sv" else "og-en.png")
    t = p.t; other = ("en/" if p.lang == "sv" else "") + p.path
    sv, en = f"{SITE}/{p.path}", f"{SITE}/en/{p.path}"; me = sv if p.lang == "sv" else en
    js = "".join(f'<script type="module" src="{p.up}assets/js/{s}.js?v={VER}"></script>' for s in scripts)
    return f"""<!doctype html>
<html lang="{p.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{me}">
<link rel="alternate" hreflang="sv" href="{sv}"><link rel="alternate" hreflang="en" href="{en}"><link rel="alternate" hreflang="x-default" href="{sv}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="{me}"><meta property="og:image" content="{SITE}/assets/img/{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="{p.up}assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{p.up}assets/style.css?v={VER}">
{js}
<noscript><style>.tunnel,.demo .panel,.js,.air{{display:none!important}}.demo{{grid-template-columns:1fr!important}}.hero{{min-height:0!important;grid-template-rows:auto!important}}</style></noscript>
<script data-goatcounter="https://tangerstad-portfolio.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</head>
<body class="{cls}">
<a class="skip" href="#main">{t("Till innehållet","Skip to content")}</a>
<header class="bar"><nav aria-label="{t("Huvudmeny","Main")}">
<a class="me" href="{p.home}">Philip&nbsp;<span>Tängerstad</span></a>
<a href="{p.home}#projekt">{t("Projekt","Projects")}</a>
<a class="wide" href="{p.home}#erfarenhet">{t("Erfarenhet","Experience")}</a>
<a href="{p.home}cv/">CV</a>
<a href="{p.home}#kontakt">{t("Kontakt","Contact")}</a>
<a class="lang" href="{p.up}{other}" hreflang="{t("en","sv")}" lang="{t("en","sv")}" aria-label="{t("English version","Svensk version")}">{t("EN","SV")}</a>
</nav></header>
<main id="main">
{body}
</main>
<footer class="foot" id="kontakt">
<div class="wrap"><div class="hello"><div>
<h2>{t("Hör av dig","Get in touch")}</h2>
<p>{t("Snabbast når du mig på mejl. Jag berättar gärna mer om projekten.","Email is the quickest way to reach me. I am happy to tell you more about the projects.")}</p>
<ul class="ways">
<li><a class="btn solid" href="mailto:{MAIL}">{MAIL}</a></li>
<li><a class="btn" href="tel:{TEL}">{t("073-268 41 98","+46 73 268 41 98")}</a></li>
<li><a class="btn" href="{LINKEDIN}">LinkedIn</a></li>
<li><a class="btn" href="{GITHUB}">GitHub</a></li>
</ul></div><img src="{p.up}assets/img/philip.webp" width="468" height="468" loading="lazy" alt="{t("Porträtt av Philip","Portrait of Philip")}"></div>
<p class="fine">{t("Sajten är byggd med hjälp av Claude Code. Anonym besöksstatistik utan kakor.","This site was built with help from Claude Code. Anonymous visitor statistics, no cookies.")}</p>
</div></footer>
</body></html>
"""

# ---------------------------------------------------------------- start page

def tile(p, slug, size, media, title, text, href=None, more=None):
    ext = href is not None; href = href or f"{p.home}{slug}/"
    more = more or p.t("Läs om projektet", "Read about the project")
    return f'<li class="tile {size} {slug}"><a href="{href}"><div class="media">{media}</div><div class="txt"><h3>{title}</h3><p>{text}</p><span class="more">{more}</span></div></a></li>'

BEAM_ART = """<svg viewBox="0 0 620 330" aria-hidden="true" class="beamart">
<g class="ghost"><path d="M70 150H550"/></g>
<path class="bm" d="M70 150Q310 262 550 150"/>
<g class="sup"><path d="M70 158l-20 34h40zM550 158l-20 34h40z"/></g>
<g class="ld"><path d="M235 40V158M285 40V168M335 40V168M385 40V158"/><path d="M235 40H385"/></g>
<g class="hd"><path d="M235 172l-8-17h16zM285 182l-8-17h16zM335 182l-8-17h16zM385 172l-8-17h16z"/></g>
<text x="310" y="26" text-anchor="middle">200 N</text>
<g class="dm"><path d="M310 150V206M296 150h28M296 206h28"/></g><text x="310" y="246" text-anchor="middle">≤ 10 mm</text>
</svg>"""

def home(p):
    t = p.t
    body = f"""
<section class="hero" data-flow>
<canvas aria-hidden="true"></canvas>
<div class="lead">
<h1>Philip Tängerstad</h1>
<p class="big">{t("Jag leder fem studenter som konstruerar det som bär vingarna på LiU:s formelbil. Sommaren 2026 tog jag fram CAD-modeller och tillverkningsritningar på ABB.","I lead five students designing the structure that carries the wings on LiU’s Formula Student car. In summer 2026 I made CAD models and manufacturing drawings at ABB.")}</p>
<p>{t("Jag läser tredje året på civilingenjör i maskinteknik vid Linköpings universitet, med examen 2029. Hemma ritar och 3D-printar jag egna flygplan.","I am in the third year of a five-year MSc in Mechanical Engineering at Linköping University, graduating in 2029. At home I design and 3D-print my own aircraft.")}</p>
<p class="acts"><a class="btn solid" href="#projekt">{t("Se projekten","See the projects")}</a><a class="btn" href="cv/">{t("Läs CV","Read CV")}</a></p>
</div>
<div class="air" aria-hidden="true"></div>
<div class="tunnel" role="group" aria-label="{t("Interaktiv vingprofil","Interactive wing section")}">
<fieldset class="seg"><legend class="vh">{t("Vinge på","Wing on")}</legend><label><input type="radio" name="mode" value="-1" checked><span>{t("Racerbil","Race car")}</span></label><label><input type="radio" name="mode" value="1"><span>{t("Flygplan","Aircraft")}</span></label></fieldset>
<button type="button" class="pause" data-pause="{t("Pausa luftflödet","Pause the airflow")}" data-play="{t("Starta luftflödet","Start the airflow")}" aria-label="{t("Pausa luftflödet","Pause the airflow")}"><i></i></button>
<label class="ang"><span>{t("Anfallsvinkel","Angle of attack")} <b data-out="angle">6°</b></span><input type="range" min="0" max="12" step="1" value="6"></label>
<p class="read"><span data-out="force" data-up="{t("Lyftkraft","Lift")}" data-down="{t("Marktryck","Downforce")}">{t("Marktryck","Downforce")}</span> <b>C<sub>L</sub> <span data-out="cl">{t("1,39","1.39")}</span></b></p>
<p class="fine">{t("Racerbilens vinge är samma profil, uppochner. Ideal strömning, utan friktion, överstegring och markeffekt.","The race car wing is the same airfoil, upside down. Ideal flow, without friction, stall or ground effect.")}</p>
<p class="vh" role="status"></p>
</div>
</section>

<section class="wrap block" id="projekt">
<h2>{t("Projekt","Projects")}</h2>
<ul class="grid">
{tile(p,"formula-student","w7",BEAM_ART,"LiU Formula Student",t("En aerodynamisk del får böjas högst 10 mm vid 200 N. Se vad min grupp ansvarar för och testa själv en platta mot regeln.","An aerodynamic device may deflect no more than 10 mm under 200 N. See what my group is responsible for and test a plate against the rule yourself."))}
{tile(p,"ritningsverktyg","w5",img(p,"ritning-detalj",t("Måttsatt ritning av ett plåtfäste, gjord av verktyget","Dimensioned drawing of a sheet-metal bracket, made by the tool"),"(min-width:900px) 460px, 100vw"),t("Ritningsverktyget","The drawing tool"),t("CAD-fil in, ritning och skärfil ut. Jag satte reglerna och testade mot Creo, koden är skriven med Claude Code.","CAD file in, drawing and cutting file out. I set the rules and tested against Creo; the code was written with Claude Code."))}
</ul>
</section>

<section class="wrap block" id="erfarenhet">
<h2>{t("Erfarenhet och meriter","Experience and achievements")}</h2>
<ol class="xp">
<li><div class="when">{t("Sep 2025 – nu","Sep 2025 – present")}</div><div><h3>LiU Formula Student</h3><p class="role">Aerodynamics Mechanical Design Lead {t("sedan september 2026","since September 2026")}</p><p>{t("Ansvarar för att aeropaketets strukturer och infästningar uppfyller regelbokens krav, från Creo-modell och FEM till materialprovning. Började som konstruktör i samma team.","Responsible for making sure the aerodynamic structures and mounts meet the rules, from Creo model and FEA to material testing. Started as a design engineer in the same team.")}</p></div></li>
<li><div class="when">{t("Jun – aug 2026","Jun – Aug 2026")}</div><div><h3>ABB, Västerås</h3><p class="role">{t("Sommarjobb","Summer job")}</p><p>{t("Tog fram CAD-modeller och tillverkningsritningar i Creo och Windchill för detaljer som saknade digitalt underlag. Konstruerade kretskort i KiCad till egna testriggar och 3D-printade prototyper för passningskontroll.","Created CAD models and manufacturing drawings in Creo and Windchill for parts that had no digital documentation. Designed circuit boards in KiCad for my own test rigs and 3D-printed prototypes for fit checks.")}</p></div></li>
<li><div class="when">{t("Aug 2024 – jun 2029","Aug 2024 – Jun 2029")}</div><div><h3>{t("Linköpings universitet","Linköping University")}</h3><p class="role">{t("Civilingenjör, maskinteknik. Beräknad examen 2029","MSc in Mechanical Engineering. Expected graduation 2029")}</p></div></li>
<li><div class="when">2021 – 2024</div><div><h3>Hitachigymnasiet, Västerås</h3><p class="role">{t("Produktionsteknik, inriktning teknisk design","Upper-secondary school: production technology, specialising in technical design")}</p></div></li>
<li class="champ"><div class="when">2023</div><div><h3>{t("Svensk mästare i MiniGP","Swedish MiniGP champion")}</h3><p>{t("Jag har tävlat i roadracing-SM sedan 2021.","I have raced in the Swedish road racing championship since 2021.")}</p></div></li>
</ol>
</section>

<section class="wrap block">
<h2>{t("Fler projekt","More projects")}</h2>
<ul class="grid">
{tile(p,"rc-flygplan","w12",img(p,"sd1",t("Vitt och svart RC-flygplan ovanifrån med radiosändare bredvid","White and black RC aircraft from above next to its transmitter"),"(min-width:900px) 700px, 100vw",vt="sd1"),t("Två RC-flygplan","Two RC aircraft"),t("Det första kraschade strax efter start. Det andra byggdes på vad jag lärde mig: större vinge, mer traditionell flygkropp och förstärkning av kolfiber.","The first crashed just after take-off. The second was built on what I learned: a bigger wing, a more conventional fuselage and carbon-fibre reinforcement."))}
{tile(p,"simracing-ratt","w12 flip",img(p,"ratt-fram",t("Svart egenbyggd simracingratt med färgade knappar","Black home-built sim racing wheel with coloured buttons"),"(min-width:900px) 560px, 100vw",vt="ratt"),t("Simracingratt","Sim racing wheel"),t("Från första skiss i Fusion till färdig ratt, med egen elektronik: 12 knappar, 2 potentiometrar och en Arduino.","From first sketch in Fusion to finished wheel, with its own electronics: 12 buttons, 2 potentiometers and an Arduino."))}
{tile(p,"mug-stacker","w3",img(p,"mugg",t("3D-modell av ett runt mellanlägg med hjärtformad utskärning","3D model of a round spacer with a heart-shaped cut-out"),"(min-width:900px) 560px, 100vw",vt="mugg"),"Mug Stacker",t("Ett webbverktyg som ritar ett 3D-printbart mellanlägg så att muggar går att stapla.","A web tool that designs a 3D-printable spacer so that mugs can be stacked."))}
{tile(p,"robotben","w3",img(p,"robotben-poster",t("Robotben med tre axlar, servomotorer och länkarmar","Robot leg with three axes, servos and linkages"),"(min-width:1100px) 270px, 50vw"),t("Robotben","Robot leg"),t("Prototyp med tre axlar och en arbetsvolym på cirka 200 × 130 × 60 mm.","Three-axis prototype with a working volume of about 200 × 130 × 60 mm."))}
{tile(p,"radiostyrd-bil","w3",img(p,"bil-fram",t("Röd målad radiostyrd bil med blixtar på sidan","Red painted radio-controlled car with lightning bolts on the side"),"(min-width:900px) 360px, 100vw",vt="bil"),t("Radiostyrd bil","Radio-controlled car"),t("Gymnasiearbete med stomme av Lego och 3D-printad växellåda och kaross.","Upper-secondary school project with a Lego frame and a 3D-printed gearbox and body."))}
{tile(p,"salar","w3",img(p,t("salar","salar-en"),t("Mobilvy som visar vilka datorsalar som är bokade","Phone view showing which computer labs are booked"),"(min-width:900px) 300px, 60vw"),t("Lediga datorsalar","Free computer labs"),t("Visar när nio datorsalar på LiU är bokade, direkt ur TimeEdit.","Shows when nine computer labs at LiU are booked, straight from TimeEdit."),"https://philip4500.github.io/lediga-salar/",t("Öppna sidan","Open the site"))}
</ul>
</section>

<section class="wrap block" id="kunskaper">
<h2>{t("Kunskaper","Skills")}</h2>
<dl class="skills">
<div><dt>PTC Creo, Windchill</dt><dd>{t("Kolfiber- och aluminiumstrukturer i Formula Student. Modeller och ritningar på ABB.","Carbon-fibre and aluminium structures in Formula Student. Models and drawings at ABB.")}</dd></div>
<div><dt>{t("FEM och materialprovning","FEA and material testing")}</dt><dd>{t("Dimensionering mot krav på nedböjning i Formula Student.","Sizing against deflection limits in Formula Student.")}</dd></div>
<div><dt>Fusion</dt><dd>{t("Simracingratten.","The sim racing wheel.")} {t("Kan även CATIA och Inventor.","I also know CATIA and Inventor.")}</dd></div>
<div><dt>{t("3D-printning","3D printing")}</dt><dd>{t("LW-PLA och PETG i flygplanen, funktionella prototyper på ABB.","LW-PLA and PETG in the aircraft, functional prototypes at ABB.")}</dd></div>
<div><dt>{t("Elektronik","Electronics")}</dt><dd>{t("Kretskort i KiCad på ABB. Arduino i ratten, robotbenet och bilen.","Circuit boards in KiCad at ABB. Arduino in the wheel, the robot leg and the car.")}</dd></div>
<div><dt>{t("Programmering","Programming")}</dt><dd>Python, MATLAB, Ada {t("och PLC (AC500). Bygger egna verktyg med AI-stöd.","and PLC (AC500). I build my own tools with AI assistance.")}</dd></div>
</dl>
</section>
"""
    return shell(p, t("Philip Tängerstad, civilingenjörsstudent i maskinteknik","Philip Tängerstad, mechanical engineering student"),
        t("Civilingenjörsstudent i maskinteknik vid LiU. Leder den mekaniska konstruktionen av aeropaketet i LiU Formula Student. CAD, FEM, 3D-printning och egna verktyg.","Mechanical engineering student at Linköping University. Leads the mechanical design of the aerodynamics package at LiU Formula Student. CAD, FEA, 3D printing and custom tools."),
        body, ("flow",), cls="start")

# ---------------------------------------------------------------- project pages

def case(p, title, intro, facts, body, desc=None, scripts=(), nxt=None):
    t = p.t
    f = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in facts)
    n = f'<nav class="next wrap" aria-label="{t("Nästa projekt","Next project")}"><a href="{p.home}{nxt[0]}/"><span>{t("Nästa projekt","Next project")}</span><b>{nxt[1]}</b></a></nav>' if nxt else ""
    return shell(p, f"{title} – Philip Tängerstad", re.sub("<.*?>", "", desc or intro),
        f'<article class="case"><header class="wrap"><h1>{title}</h1><p class="big">{intro}</p><dl class="facts">{f}</dl></header>{body}</article>{n}', scripts)

def formula(p):
    t = p.t
    return case(p, "LiU Formula Student",
        t("Vingarna ska ge marktryck utan att böjas för mycket. Jag leder gruppen som konstruerar det som bär upp dem.","The wings have to generate downforce without bending too much. I lead the group that designs the structure carrying them."),
        [(t("Roll","Role"),"Aerodynamics Mechanical Design Lead"),(t("Min grupp","My group"),t("5 ingenjörsstudenter","5 engineering students")),(t("Period","Period"),t("September 2025 – nu","September 2025 – present")),(t("Verktyg","Tools"),t("PTC Creo, FEM","PTC Creo, FEA"))],
        f"""
<section class="wrap text"><h2>{t("Mitt ansvar","What I am responsible for")}</h2>
<p>{t("Formula Student är en tävling där studentteam konstruerar, bygger och kör en egen racerbil. Jag började i aeroteamet i september 2025 och leder sedan september 2026 den mekaniska konstruktionen: allt som bär upp vingarna och fäster dem i bilen.","Formula Student is a competition where student teams design, build and race their own car. I joined the aero team in September 2025 and have led its mechanical design since September 2026: everything that carries the wings and fixes them to the car.")}</p>
<ul>
<li>{t("Konstruerar lätta strukturer och infästningar i kolfiber och aluminium i PTC Creo.","I design light structures and mounts in carbon fibre and aluminium in PTC Creo.")}</li>
<li>{t("Ansvarar för att delarna dimensioneras med FEM mot regelbokens krav på nedböjning och att modellerna kontrolleras med materialprovning.","I am responsible for sizing the parts with FEA against the deflection limits in the rules, and for checking the models with material tests.")}</li>
</ul></section>
<section class="wrap demo" data-beam>
<div class="dtext"><h2>{t("Kravet: 200 N, högst 10 mm","The rule: 200 N, no more than 10 mm")}</h2>
<p>{t("Regel T 8.3.1 säger att varje aerodynamisk del ska klara 200 N på en yta av minst 225 cm² och får böjas ner högst 10 mm.<span class='js'> Prova själv på en enkel platta mellan två fästen.</span>","Rule T 8.3.1 says every aerodynamic device must withstand 200 N over at least 225 cm² and deflect no more than 10 mm.<span class='js'> Try it on a simple plate between two mounts.</span>")}</p>
<p>{t("Med 400 mm mellan fästena klarar 3 mm aluminium inte kravet, men 3,5 mm gör det. Vid 3,5 mm klarar även kolfiberplattan i exemplet kravet. Den böjs mer än aluminiumplattan men väger 43 % mindre.","With 400 mm between the mounts, 3 mm aluminium fails but 3.5 mm passes. At 3.5 mm the carbon-fibre plate in this example also passes. It bends more than the aluminium one but weighs 43% less.")}</p></div>
<div class="panel">
<svg viewBox="0 0 720 172" role="img" aria-label="{t("Plattan böjs av lasten mellan två stöd","The plate bending under load between two supports")}">
<g class="sup"><path data-svg="a" d="M0 1l-12 22h24z"/><path data-svg="b" d="M0 1l-12 22h24z"/></g>
<g class="limit"><path data-svg="limit" d=""/><text data-svg="lab">10 mm</text></g>
<polygon data-svg="beam" class="bm" points=""/>
<g data-svg="load" class="ld"><path data-svg="stem" d=""/><path data-svg="head" class="hd" d=""/><text x="340" y="34" text-anchor="middle">200 N</text></g>
</svg>
<fieldset class="seg three"><legend class="vh">Material</legend><label><input type="radio" name="mat" value="al" checked><span>Aluminium</span></label><label><input type="radio" name="mat" value="st"><span>{t("Stål","Steel")}</span></label><label><input type="radio" name="mat" value="cf"><span>{t("Kolfiber","Carbon fibre")}</span></label></fieldset>
<label class="sl"><span>{t("Avstånd mellan fästen","Distance between mounts")} <b data-out="span"></b></span><input type="range" name="span" min="200" max="600" step="10" value="400"></label>
<label class="sl"><span>{t("Tjocklek","Thickness")} <b data-out="t"></b></span><input type="range" name="t" min="1" max="8" step="0.5" value="3"></label>
<dl class="res"><div><dt>{t("Nedböjning","Deflection")}</dt><dd data-out="d"></dd></div><div><dt>{t("Vikt","Weight")}</dt><dd data-out="m"></dd></div><div><dt>{t("Regelkrav","Rule")}</dt><dd class="verdict" data-out="verdict" data-ok="{t("Klarar","Passes")}" data-fail="{t("Klarar inte","Fails")}"></dd></div></dl><p class="vh" role="status"></p>
<p class="fine">{t("Förenklat räkneexempel med balkteori: fritt upplagd platta, 150 mm bred, last på de mittersta 150 mm. E-modul 70, 210 och 50 GPa (antaget kvasiisotropt laminat). Bara nedböjningen kontrolleras, inte hållfastheten. Inte teamets data.","Simplified example using beam theory: simply supported plate, 150 mm wide, load on the middle 150 mm. Young’s modulus 70, 210 and 50 GPa (assumed quasi-isotropic laminate). Only deflection is checked, not strength. Not team data.")}</p>
</div></section>
<section class="wrap text"><h2>{t("Ritning och skärfil ur samma CAD-fil","Drawing and cutting file from one CAD file")}</h2>
<p>{t(f'Varje plåtdetalj behöver en ritning och en skärfil. Därför tog jag fram ett <a href="{p.home}ritningsverktyg/">verktyg som gör båda</a> direkt från CAD-filen och stoppar detaljer som bryter mot ritningsreglerna.',f'Every sheet-metal part needs a drawing and a cutting file. So I created a <a href="{p.home}ritningsverktyg/">tool that makes both</a> straight from the CAD file and stops parts that break the drawing rules.')}</p>
<p class="note">{t("Teamets CAD och resultat visas inte här, eftersom bilen fortfarande är under utveckling.","Team CAD and results are not shown here, because the car is still being developed.")}</p></section>""",
        scripts=("beam",), nxt=("ritningsverktyg", t("Ritningsverktyget","The drawing tool")))

def drawing(p):
    t = p.t; S = "(min-width:1100px) 1080px, 100vw"
    return case(p, t("Ritningsverktyget","The drawing tool"),
        t("En STEP-fil in. En måttsatt A3-ritning och en skärfil till vattenskäraren ut.","One STEP file in. A dimensioned A3 drawing and a waterjet cutting file out."),
        [(t("Min roll","My role"),t("Krav, ritningsregler, test","Requirements, drawing rules, testing")),(t("Kod","Code"),t("Python, skriven med Claude Code","Python, written with Claude Code")),(t("Används till","Used for"),t("Plåtdetaljer i Formula Student","Sheet-metal parts in Formula Student")),(t("Period","Period"),t("November 2026 – nu","November 2026 – present"))],
        f"""
<section class="wrap full">{fig(f'<a href="{p.up}assets/img/ritning-2000.webp">'+img(p,"ritning",t("A3-ritning av ett plåtfäste med tre vyer, mått, hål, bockradie och ifyllt ritningshuvud","A3 drawing of a sheet-metal bracket with three views, dimensions, holes, bend radius and a filled-in title block"),S,True)+"</a>",t("Direkt ur verktyget. Vyer, mått, skala och ritningshuvud fylls i automatiskt. Öppna ritningen för att se den i full storlek.","Straight from the tool. Views, dimensions, scale and title block are filled in automatically. Select the drawing to view it full size."),"paper")}</section>
<section class="wrap demo" data-unfold>
<div class="dtext"><h2>{t("Bockad detalj, platt skärfil","Bent part, flat cutting file")}</h2>
<p>{t("Vattenskäraren skär plan plåt, så en bockad detalj måste vecklas ut först. Verktyget följer plåten yta för yta och räknar ut hur mycket material varje bock tar.","A waterjet cuts flat sheet, so a bent part has to be unfolded first. The tool walks along the sheet face by face and works out how much material each bend uses.")}</p>
<p>{t("För det här fästet: 70 + 5,71 + 45 = 120,71 mm, där 5,71 mm är bockens utvecklade längd.","For this bracket: 70 + 5.71 + 45 = 120.71 mm, where 5.71 mm is the developed length of the bend.")}</p></div>
<div class="panel"><canvas role="img" aria-label="{t("Plåtfäste som vecklas ut","Sheet-metal bracket unfolding")}"></canvas>
<label class="sl"><span>{t("Bockningsvinkel","Bend angle")} <output>90°</output></span><input type="range" min="0" max="90" step="1" value="90"></label></div></section>
<section class="wrap text"><h2>{t("Hur jag vet att det räknar rätt","How I know the numbers are right")}</h2>
<p>{t("Utfälld längd och bredd är jämförda med Creo på tre detaljer från förra årets bil. Skillnaden var högst 0,001 mm.","The unfolded length and width were compared with Creo on three parts from last year’s car. The difference was 0.001 mm at most.")}</p>
<p>{t("Det visar att verktyget räknar som Creo, inte att den bockade detaljen blir exakt rätt. Det beror också på materialet och bockverktyget.","This shows that the tool calculates like Creo, not that the bent part comes out exactly right. That also depends on the material and the bending tools.")}</p></section>
<section class="wrap split wideimg">
<div class="text"><h2>{t("Stoppar fel innan de når verkstaden","Catches errors before the workshop does")}</h2>
<p>{t("Varje detalj får en status och en rapport som börjar med problemen.","Every part gets a status and a report that starts with the problems.")}</p></div>
{fig(img(p,"ritning-stopp",t("Samma detalj stoppad, med ett skarpt hörn inringat i rött och stämpeln Not for manufacture","The same part stopped, with a sharp corner circled in red and stamped Not for manufacture"),"(min-width:900px) 700px, 100vw"),t("Ett hörn saknar radie. Ingen skärfil skapas och felet ringas in.","One corner has no radius. No cutting file is made and the fault is circled."),"paper")}
</section>
<section class="wrap text"><h2>{t("Reglerna","The rules")}</h2>
<ul>
<li>{t("Hörn utanför bockarna med mindre radie än 0,2 mm stoppar detaljen, tills någon har rättat modellen.","Corners outside the bends with a radius below 0.2 mm stop the part until someone has corrected the model.")}</li>
<li>{t("Om en detalj har en tjocklek som teamet aldrig använder flaggas den, och även detaljerna den sitter ihop med.","If a part has a thickness the team never uses, it is flagged, along with the parts it fits into.")}</li>
<li>{t("Höger- och vänsterdetaljer jämförs så att de är lika tjocka.","Left and right parts are compared so that they have the same thickness.")}</li>
<li>{t("”Checked by” lämnas alltid tomt. Den som granskar ritningen skriver under själv.","“Checked by” is always left empty. Whoever checks the drawing signs it.")}</li>
</ul>
<h2>{t("Så är verktyget byggt","How it was built")}</h2>
<p>{t("Jag bestämde vad verktyget ska göra, satte reglerna och granskade resultaten mot riktiga detaljer. Reglerna bygger på teamets egna ritningar av 41 detaljer från förra årets bil. Koden är skriven med Claude Code.","I decided what the tool should do, set the rules and reviewed the results against real parts. The rules are based on the team’s own drawings of 41 parts from last year’s car. The code was written with Claude Code.")}</p>
<p>{t("Teamet kan använda det utan att installera något: ladda upp en STEP-fil på GitHub och hämta ritningarna som en zip-fil.","Teammates can use it without installing anything: upload a STEP file to GitHub and download the drawings as a zip file.")}</p>
<p class="note">{t("Fästet på den här sidan är en påhittad demodetalj som har körts genom verktyget. Kontaktuppgifterna i ritningshuvudet och en rubrikrad på den stoppade ritningen är borttagna.","The bracket on this page is a made-up demo part that was run through the tool. The contact details in the title block and a heading line on the stopped drawing have been removed.")}</p></section>""",
        scripts=("unfold",), nxt=("rc-flygplan", t("Två RC-flygplan","Two RC aircraft")))

def planes(p):
    t = p.t; S = "(min-width:900px) 540px, 100vw"
    return case(p, t("Två RC-flygplan","Two RC aircraft"),
        t("Det första var snyggt men svårt att bygga, och kraschade. Det andra är ritat för mer lyftkraft och bättre kontroll i låg fart.","The first looked good but was hard to build, and it crashed. The second is designed for more lift and better control at low speed."),
        [(t("Period","Period"),"2025 – 2026"),(t("Material","Material"),t("LW-PLA, PETG, kolfiber","LW-PLA, PETG, carbon fibre")),(t("Mitt arbete","My work"),t("CAD, 3D-printning, elektronik, montering","CAD, 3D printing, electronics, assembly"))],
        f"""
<section class="wrap full">{fig(img(p,"sd1",t("Det andra flygplanet ovanifrån med radiosändare","The second aircraft from above with its transmitter"),"(min-width:1100px) 1080px, 100vw",True,vt="sd1"),t("Det andra flygplanet, färdigbyggt.","The second aircraft, fully built."))}</section>
<section class="wrap text"><h2>{t("Plan 1: inspirerat av Viggen","Aircraft 1: inspired by the Viggen")}</h2>
<p>{t("I januari 2025 började jag rita ett flygplan inspirerat av Viggen, runt en fläktmotor på 50 mm. Skrovet 3D-printades i 12 delar i LW-PLA, en plast som skummar i skrivaren och blir lätt.","In January 2025 I started designing an aircraft inspired by the Saab Viggen, around a 50 mm ducted fan. The airframe was 3D-printed in 12 parts in LW-PLA, a plastic that foams in the printer and comes out light.")}</p></section>
<section class="wrap pair">
{fig(img(p,"viggen",t("Vitt Viggen-inspirerat flygplan på ett bord","White Viggen-inspired aircraft on a table"),S),t("Flygklart.","Ready to fly."))}
{fig(img(p,"viggen-delar",t("Utskrivna skrov- och vingdelar bredvid en telefon","Printed fuselage and wing parts next to a phone"),S),t("Utskrivna delar, med en telefon som storleksreferens.","Printed parts, with a phone for scale."))}
</section>
<section class="wrap split"><div class="text"><h2>{t("Kraschen","The crash")}</h2>
<p>{t("Planet hade bara två roder, styrda av servon i vingarna via stötstänger. Det gjorde planet både svårare att bygga och mindre pålitligt. Vid testflygningen kraschade det kort efter start.","The aircraft had only two control surfaces, driven by servos in the wings through pushrods. That made it both harder to build and less reliable. On the test flight it crashed shortly after take-off.")}</p></div>
{fig(img(p,"viggen-krasch",t("Det havererade planet i en bagagelucka","The crashed aircraft in the boot of a car"),"(min-width:900px) 440px, 100vw"),t("Efter testflygningen.","After the test flight."),"tall")}
</section>
<section class="wrap split"><div class="text"><h2>{t("Plan 2: det jag ändrade","Aircraft 2: what I changed")}</h2>
<ul><li>{t("Stor, rak vinge: mer lyftkraft och bättre kontroll i låg fart.","A large, straight wing: more lift and better control at low speed.")}</li><li>{t("Propeller och traditionell flygkropp i stället för fläkt i ett deltaskrov.","A propeller and conventional fuselage instead of a ducted fan in a delta airframe.")}</li><li>{t("Kolfiberstav längs vingen som förstärkning.","A carbon-fibre rod along the wing as reinforcement.")}</li><li>{t("PETG i roder och delar som ska tåla värme och last, LW-PLA i resten för låg vikt.","PETG for control surfaces and parts that must take heat and load, LW-PLA elsewhere to save weight.")}</li></ul></div>
{fig(img(p,"sd1-cad",t("CAD-modell med genomskinlig vinge som visar kolfiberstav, servo och roder","CAD model with a see-through wing showing the carbon rod, servo and control surface"),S),t("Vingens inre: kolfiberstav, servo och roder.","Inside the wing: carbon rod, servo and control surface."))}
</section>""", nxt=("simracing-ratt", t("Simracingratt","Sim racing wheel")))

def wheel(p):
    t = p.t; S = "(min-width:900px) 540px, 100vw"
    return case(p, t("Simracingratt","Sim racing wheel"),
        t("Ingen ratt på marknaden passade både mina behov och min budget. Så jag byggde en egen.","No wheel on the market fitted both my needs and my budget. So I built my own."),
        [(t("Period","Period"),t("Juni 2025","June 2025")),("CAD","Fusion"),(t("Elektronik","Electronics"),"Arduino Pro Micro"),(t("Reglage","Controls"),t("12 knappar, 2 potentiometrar","12 buttons, 2 potentiometers"))],
        f"""
<section class="wrap full">{fig(img(p,"ratt-fram",t("Den färdiga ratten framifrån","The finished wheel from the front"),"(min-width:1100px) 1080px, 100vw",True,vt="ratt"))}</section>
<section class="wrap text"><h2>{t("Ritad runt hårdvaran","Designed around the hardware")}</h2>
<p>{t("Jag valde elektronik och rattbas först och ritade sedan ratten så att allt fick plats. Skrivarens byggvolym räckte inte till hela ratten, så handtagen 3D-printades separat. Det gör också att de går att byta när de slits.","I chose the electronics and wheel base first and then designed the wheel so that everything fitted. My printer was too small for the whole wheel, so the grips were printed separately. That also means they can be replaced when they wear out.")}</p></section>
<section class="wrap pair">
{fig(img(p,"ratt-prototyp",t("Ratten i blå plast med monterade knappar","The wheel in blue plastic with buttons fitted"),S),t("Under bygget, med knapparna på plats.","During the build, with the buttons in place."))}
{fig(img(p,"ratt-bak",t("Rattens baksida med guldfärgat snabbfäste","The back of the wheel with a gold quick release"),S),t("Baksidan med snabbfästet mot rattbasen.","The back, with the quick release for the wheel base."))}
</section>
<section class="wrap split"><div class="text"><h2>{t("Elektroniken","The electronics")}</h2><p>{t("En Arduino Pro Micro läser av reglagen och skickar signalerna till datorn.","An Arduino Pro Micro reads the controls and sends the signals to the computer.")}</p></div>
{fig(img(p,"ratt-el",t("Ratten öppen på arbetsbänken med lödda kablar","The wheel open on the bench with soldered wiring"),S),t("Lödning av knappar och potentiometrar.","Soldering the buttons and potentiometers."))}</section>""", nxt=("mug-stacker","Mug Stacker"))

def mug(p):
    t = p.t; S = "(min-width:900px) 540px, 100vw"
    return case(p, "Mug Stacker",
        t("Muggar som inte går att stapla behöver bara en ring emellan. Verktyget ritar den åt dig.","Mugs that will not stack just need a ring in between. The tool designs it for you."),
        [(t("Period","Period"),"December 2026"),(t("Format","Formats"),"STL, 3MF, STEP, DXF, SVG"),(t("Teknik","Built with"),t("JavaScript, skriven med Claude Code","JavaScript, written with Claude Code")),(t("Licens","Licence"),t("MIT, öppen källkod","MIT, open source"))],
        f"""
<section class="wrap full"><p class="acts"><a class="btn solid" href="https://philip4500.github.io/mug-stacker/">{t("Öppna verktyget","Open the tool")}</a><a class="btn" href="https://github.com/philip4500/mug-stacker">{t("Se koden på GitHub","View the code on GitHub")}</a></p>
{fig(img(p,t("mugg-ui","mugg-ui-en"),t("Verktygets gränssnitt med 3D-vy och inställningar","The tool’s interface with 3D view and settings"),"(min-width:1100px) 1080px, 100vw",True,vt="mugg"))}</section>
<section class="wrap split"><div class="text"><h2>{t("Två mått räcker","Two measurements are enough")}</h2>
<p>{t("Mät muggens öppning och fot. Mellanlägget ritas om direkt och visas mellan två muggar innan något skrivs ut.","Measure the opening and the foot of the mug. The spacer updates instantly and is shown between two mugs before anything is printed.")}</p>
<ul><li>{t("Färdiga mönster eller egen DXF eller SVG.","Ready-made patterns, or your own DXF or SVG.")}</li><li>{t("Lösa bitar i mönstret binds ihop med bryggor.","Loose pieces in the pattern are joined by bridges.")}</li><li>{t("Varnar för detaljer som är för tunna att skriva ut.","Warns about features too thin to print.")}</li><li>{t("Med en liten provring kan du testa passformen först.","A small test ring lets you check the fit first.")}</li></ul></div>
{fig(img(p,"mugg-staplad",t("Två genomskinliga muggar staplade med mellanlägget emellan","Two see-through mugs stacked with the spacer in between"),S))}</section>
<section class="wrap text"><h2>{t("Körs i webbläsaren","Runs in your browser")}</h2><p>{t("Uppladdade filer lämnar aldrig datorn. Koden är skriven med Claude Code; idé och krav är mina.","Uploaded files never leave your computer. The code was written with Claude Code; the idea and requirements are mine.")}</p></section>""", nxt=("robotben", t("Robotben","Robot leg")))

def robot(p):
    t = p.t
    return case(p, t("Robotben","Robot leg"),
        t("En prototyp med tre axlar, så att foten kan röra sig fritt inom sin arbetsvolym.","A three-axis prototype whose foot can move freely within its working volume."),
        [("Status",t("Prototyp","Prototype")),(t("Arbetsvolym","Working volume"),t("ca 200 × 130 × 60 mm","approx. 200 × 130 × 60 mm")),(t("Styrning","Control"),"Arduino")],
        f"""
<section class="wrap split"><div class="text"><h2>{t("Hittills","So far")}</h2><p>{t("En Arduino kör servomotorerna genom rörelser. Den räknar ännu inte ut var foten hamnar.","An Arduino runs the servos through movements. It does not yet calculate where the foot ends up.")}</p>
<h2>{t("Nästa steg","Next step")}</h2><p>{t("En Raspberry Pi ska räkna ut vilka vinklar servomotorerna behöver för en viss fotposition, alltså invers kinematik.","A Raspberry Pi will work out which servo angles are needed for a given foot position, in other words inverse kinematics.")}</p></div>
{fig(clip(p,"robotben","robotben-poster",t("Robotbenet rör foten fram och tillbaka","The robot leg moving its foot back and forth")))}</section>""", scripts=("video",), nxt=("radiostyrd-bil", t("Radiostyrd bil","Radio-controlled car")))

def car(p):
    t = p.t; S = "(min-width:900px) 540px, 100vw"
    return case(p, t("Radiostyrd bil","Radio-controlled car"),
        t("Uppgiften krävde en stomme av Lego. Resten var fritt, så jag 3D-printade större delen.","The brief required a Lego frame. The rest was open, so I 3D-printed most of it."),
        [(t("Sammanhang","Context"),t("Gymnasiearbete, Hitachigymnasiet","Final project, Hitachigymnasiet")),(t("Styrning","Control"),"Arduino"),(t("Tillverkning","Made with"),t("Lego och 3D-printning","Lego and 3D printing"))],
        f"""
<section class="wrap full">{fig(img(p,"bil-fram",t("Den färdiga bilen framifrån, röd med gula blixtar","The finished car from the front, red with yellow lightning"),"(min-width:1100px) 1080px, 100vw",True,vt="bil"))}</section>
<section class="wrap text"><h2>{t("Växellådan","The gearbox")}</h2><p>{t("Att skriva ut delarna gav mycket större frihet än att bygga i Lego. Det gjorde det möjligt att konstruera en fungerande växellåda.","Printing the parts gave far more freedom than building in Lego. That made it possible to design a working gearbox.")}</p></section>
<section class="wrap pair low">
{fig(img(p,"bil-cad",t("CAD-modell med genomskinlig kaross som visar Lego-stomme och växellåda","CAD model with a see-through body showing the Lego frame and gearbox"),S),t("CAD utan motorer, batteri och Arduino.","CAD without motors, battery and Arduino."))}
{fig(img(p,"bil-bak",t("Den färdiga bilen bakifrån","The finished car from behind"),S),t("Målad och monterad.","Painted and assembled."))}
</section>
<section class="wrap split"><div class="text"><h2>{t("Karossen","The body")}</h2><p>{t("Jag ritade karossen själv, med Blixten McQueen som förebild. Den är delad i flera delar, med fästen på insidan som passar mot Lego-stommen.","I modelled the body myself, based on Lightning McQueen. It is split into several parts, with mounts on the inside that match the Lego frame.")}</p></div>
{fig(clip(p,"kaross","kaross-poster",t("En utskriven karossdel vrids runt i handen","A printed body part being turned around by hand")))}</section>""", scripts=("video",), nxt=("formula-student","LiU Formula Student"))

def cv(p):
    t = p.t
    li = lambda *a: "<ul>" + "".join(f"<li>{x}</li>" for x in a) + "</ul>"
    row = lambda h, w, r, b="": f'<div class="r"><h3>{h}</h3><span>{w}</span><p>{r}</p>{b}</div>'
    pdf = f"philip-tangerstad-cv-{p.lang}.pdf"
    body = f"""<article class="cv wrap">
<p class="acts noprint"><a class="btn solid" href="{p.up}assets/{pdf}" download>{t("Ladda ner som PDF","Download as PDF")}</a></p>
<header><h1>Philip Tängerstad</h1><p>{t("Civilingenjörsstudent i maskinteknik, årskurs 3, Linköping","Third-year Mechanical Engineering student (five-year MSc), Linköping, Sweden")}</p>
<p class="ct"><a href="mailto:{MAIL}">{MAIL}</a> <a href="tel:{TEL}">{t("073-268 41 98","+46 73 268 41 98")}</a> <a href="{LINKEDIN}"><span class="scr">LinkedIn</span><span class="prt">linkedin.com/in/philip-tängerstad</span></a> <a href="{SITE}/{t("","en/")}">philip4500.github.io</a></p></header>
<section><h2>{t("Erfarenhet","Experience")}</h2>
{row("LiU Formula Student", t("Sep 2025 – nu","Sep 2025 – present"), "Aerodynamics Mechanical Design Lead, Linköping", li(
 t("Leder sedan september 2026 fem ingenjörsstudenter och ansvarar för aeropaketets bärande strukturer och infästningar.","Have led five engineering students since September 2026, with responsibility for the structure and mounting of the aerodynamics package."),
 t("Konstruerar lätta strukturer och infästningar i kolfiber och aluminium i PTC Creo.","Design light structures and mounts in carbon fibre and aluminium in PTC Creo."),
 t("Ansvarar för dimensionering med FEM mot regelbokens krav på nedböjning, och för att modellerna valideras med materialprovning.","Responsible for sizing parts with FEA to meet the deflection limits in the rules, and for validating the models through material testing."),
 t("Tog fram ett verktyg (Python, kodat med Claude Code) som gör ritningar och skärfiler från CAD-filer.","Created a tool (Python, coded with Claude Code) that makes drawings and cutting files from CAD files."),
 t("Började som Mechanical Design Engineer i aeroteamet i september 2025.","Started as Mechanical Design Engineer in the aero team in September 2025.")))}
{row("ABB", t("Jun – aug 2026","Jun – Aug 2026"), t("Sommarjobb, Västerås","Summer job, Västerås"), li(
 t("Skapade CAD-modeller och tillverkningsritningar i PTC Creo och Windchill för detaljer som saknade digitalt underlag.","Created CAD models and manufacturing drawings in PTC Creo and Windchill for parts that had no digital documentation."),
 t("Konstruerade kretskort i KiCad för egna testriggar.","Designed circuit boards in KiCad for my own test rigs."),
 t("3D-printade funktionella prototyper för tester och passningskontroller.","3D-printed functional prototypes for tests and fit checks.")))}
</section>
<section><h2>{t("Utbildning","Education")}</h2>
{row(t("Linköpings universitet","Linköping University"), t("Aug 2024 – jun 2029 (beräknad)","Aug 2024 – Jun 2029 (expected)"), t("Civilingenjör, maskinteknik","MSc in Mechanical Engineering"))}
{row("Hitachigymnasiet, Västerås", "2021 – 2024", t("Produktionsteknik, inriktning teknisk design","Upper-secondary school: production technology, specialising in technical design"))}</section>
<section><h2>{t("Projekt","Projects")}</h2>
{row(t("RC-flygplan","RC aircraft"), "2025 – 2026", t("Två egna flygplan, ritade i CAD och 3D-printade. Det första kraschade vid testflygningen. Det andra fick större vinge, kolfiberstav och roder i PETG.","Two aircraft designed in CAD and 3D-printed. The first crashed on its test flight. The second got a larger wing, a carbon-fibre rod and PETG control surfaces."))}
{row(t("Simracingratt","Sim racing wheel"), t("Jun 2025","Jun 2025"), t("Konstruerad i Fusion och byggd med Arduino, 12 knappar och 2 potentiometrar.","Designed in Fusion and built with an Arduino, 12 buttons and 2 potentiometers."))}
</section>
<section><h2>{t("Kunskaper","Skills")}</h2><dl>
<div><dt>{t("Programvara","Software")}</dt><dd>PTC Creo, CATIA, Inventor, Fusion, Windchill, KiCad, Excel, FluidSIM, Multisim</dd></div>
<div><dt>{t("Programmering","Programming")}</dt><dd>Python, MATLAB, Ada, PLC (AC500)</dd></div>
<div><dt>{t("Teknik","Engineering")}</dt><dd>{t("FEM, 3D-printning, tekniska ritningar, automation, Arduino, kretskort","FEA, 3D printing, technical drawings, automation, Arduino, circuit boards")}</dd></div>
<div><dt>{t("Körkort","Driving licence")}</dt><dd>B</dd></div></dl></section>
<section><h2>{t("Meriter","Achievements")}</h2>
{row(t("Svensk mästare, MiniGP","Swedish champion, MiniGP"), "2023", "")}
{row(t("Tävlingsförare, roadracing-SM","Competitor, Swedish road racing championship"), t("2021 – nu","2021 – present"), "")}
{row(t("3:e bästa UF-företag i Västmanland","Third-best Junior Achievement (UF) student company in Västmanland"), "2023", t("Crizpy Chipz UF, inköpschef","Crizpy Chipz UF, purchasing manager"))}</section>
</article>"""
    return shell(p, "CV – Philip Tängerstad", t("CV för Philip Tängerstad, civilingenjörsstudent i maskinteknik vid Linköpings universitet.","CV of Philip Tängerstad, mechanical engineering student at Linköping University."), body, cls="cvpage")

PAGES = {"": home, "formula-student/": formula, "ritningsverktyg/": drawing, "rc-flygplan/": planes, "simracing-ratt/": wheel, "mug-stacker/": mug, "robotben/": robot, "radiostyrd-bil/": car, "cv/": cv}

def tidy(h):
    """Keep '3D-' words and number + unit on one line."""
    h = re.sub(r"\b(3D|CAD|AI|FEM|STEP)-(?=[a-zåäö])", "\\1\u2011", h).replace(" × ", "\u00a0×\u00a0")
    return re.sub(r"(\d) (mm|cm²|N|GPa|%|g)\b", "\\1\u00a0\\2", h)

if __name__ == "__main__":
    for lang in ("sv", "en"):
        for path, fn in PAGES.items():
            out = ROOT / ("en" if lang == "en" else "") / path / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True); out.write_text(tidy(fn(Page(lang, path))), encoding="utf-8")
    urls = "".join(f"<url><loc>{SITE}/{l}{p}</loc></url>" for l in ("", "en/") for p in PAGES)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(len(PAGES) * 2, "pages")
