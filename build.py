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
VER = "8"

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

def anno(im, w, h, marks):
    """Photo with short labels. marks: (text, label x, label y, target x, target y) in percent; the leader leaves the label's lower or upper edge."""
    ln = "".join(f'<path d="M{lx*w/100:.0f} {ly*h/100:.0f}L{x*w/100:.0f} {y*h/100:.0f}"/><circle cx="{x*w/100:.0f}" cy="{y*h/100:.0f}" r="{w*.008:.1f}"/>' for _, lx, ly, x, y in marks)
    tx = "".join(f'<span class="{"up" if ly < y else "dn"}" style="left:{lx}%;top:{ly}%">{m}</span>' for m, lx, ly, x, y in marks)
    return f'<div class="anno">{im}<svg viewBox="0 0 {w} {h}" aria-hidden="true">{ln}</svg>{tx}</div>'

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
<div class="wrap">
<h2>{t("Hör av dig","Get in touch")}</h2>
<p>{t("Snabbast når du mig på mejl. Jag berättar gärna mer om projekten.","Email is the quickest way to reach me. I am happy to tell you more about the projects.")}</p>
<ul class="ways">
<li><a class="btn solid" href="mailto:{MAIL}">{MAIL}</a></li>
<li><a class="btn" href="tel:{TEL}">{t("073-268 41 98","+46 73 268 41 98")}</a></li>
<li><a class="btn" href="{LINKEDIN}">LinkedIn</a></li>
<li><a class="btn" href="{GITHUB}">GitHub</a></li>
</ul>
<p class="fine">{t("Sajten är byggd med hjälp av Claude Code. Anonym besöksstatistik utan kakor.","This site was built with help from Claude Code. Anonymous visitor statistics, no cookies.")}</p>
</div></footer>
</body></html>
"""

# ---------------------------------------------------------------- start page

def tile(p, slug, size, media, title, text, facts, href=None):
    href = href or f"{p.home}{slug}/"
    return f'<li class="tile {size} {slug}"><a href="{href}"><div class="media">{media}</div><div class="txt"><h3>{title}</h3><p>{text}</p><p class="ft">{facts}</p></div></a></li>'

def plane(p, sizes, eager=False):
    t = p.t
    return anno(img(p, "sd1", t("Mitt andra RC-flygplan ovanifrån, vitt med svarta roder och svart nos, med radiosändaren bredvid", "My second RC aircraft from above, white with black control surfaces and nose, next to its transmitter"), sizes, eager), 1242, 951, [
        (t("Roder i PETG","PETG ailerons"), 21, 20, 22.5, 41),
        (t("Kolfiberstav inuti","Carbon rod inside"), 77, 20, 64, 46),
        (t("Vinge i LW-PLA","LW-PLA wing"), 80, 68, 80, 49)])

def home(p):
    t = p.t
    body = f"""
<section class="hero wrap">
<div class="lead">
<div class="who"><img src="{p.up}assets/img/philip.webp" width="468" height="468" alt="{t("Porträtt av Philip","Portrait of Philip")}"><h1>Philip Tängerstad</h1></div>
<p class="big">{t("Jag ritar i CAD och bygger själv.","I design things in CAD and build them myself.")}</p>
<p>{t("Jag läser tredje året på civilingenjör i maskinteknik vid Linköpings universitet, med examen 2029. I LiU Formula Student leder jag fem studenter som konstruerar det som bär bilens vingar. På ABB sommaren 2026 gjorde jag CAD-modeller och tillverkningsritningar i Creo och Windchill.","I am in the third year of a five-year MSc in Mechanical Engineering at Linköping University, graduating in 2029. At LiU Formula Student I lead five students designing the structure that carries the car’s wings. At ABB in summer 2026 I made CAD models and manufacturing drawings in Creo and Windchill.")}</p>
<p class="acts"><a class="btn solid" href="cv/">{t("Läs CV","Read CV")}</a><a class="btn" href="{p.up}assets/philip-tangerstad-portfolio-{p.lang}.pdf">{t("Portfolio som PDF","Portfolio as PDF")}</a></p>
</div>
<figure><a href="rc-flygplan/">{plane(p,"(min-width:1000px) 640px, 100vw",True)}</a><figcaption>{t("Mitt andra RC-flygplan. Ritat i CAD, 3D-printat och byggt av mig.","My second RC aircraft. Designed in CAD, 3D-printed and built by me.")}</figcaption></figure>
</section>

<section class="wrap block" id="projekt">
<h2>{t("Projekt","Projects")}</h2>
<div class="feat">
<a class="paper" href="ritningsverktyg/">{img(p,"ritning-detalj",t("Måttsatt ritning av ett bockat plåtfäste, gjord av ritningsverktyget","Dimensioned drawing of a bent sheet-metal bracket, made by the drawing tool"),"(min-width:900px) 560px, 100vw")}</a>
<div><h3>LiU Formula Student</h3>
<p>{t("Jag ansvarar för att det som bär vingarna klarar regelbokens krav på nedböjning. För teamets plåtdetaljer tog jag fram ett verktyg som gör ritning och skärfil direkt ur CAD-filen.","I am responsible for making sure the structure carrying the wings meets the deflection limits in the rules. For the team’s sheet-metal parts I created a tool that makes the drawing and the cutting file straight from the CAD file.")}</p>
<p class="ft">{t("Aerodynamics Mechanical Design Lead · Creo, FEM","Aerodynamics Mechanical Design Lead · Creo, FEA")}</p>
<p class="acts"><a class="btn" href="formula-student/">{t("Min roll i teamet","My role in the team")}</a><a class="btn" href="ritningsverktyg/">{t("Ritningsverktyget","The drawing tool")}</a></p>
<p class="fine">{t("Ritningen visar en demodetalj, inte en del från bilen.","The drawing shows a demo part, not a part from the car.")}</p></div>
</div>
<ul class="grid">
{tile(p,"rc-flygplan","w6",img(p,"viggen",t("Vitt Viggen-inspirerat RC-flygplan på en våg","White Viggen-inspired RC aircraft on a scale"),"(min-width:900px) 550px, 100vw"),t("Två RC-flygplan","Two RC aircraft"),t("Det första kraschade strax efter start. Det andra fick större vinge, vanlig flygkropp och en kolfiberstav.","The first crashed just after take-off. The second got a bigger wing, a conventional fuselage and a carbon-fibre rod."),"LW-PLA, PETG · 2025–2026")}
{tile(p,"simracing-ratt","w6",img(p,"ratt-fram",t("Svart egenbyggd simracingratt med färgade knappar","Black home-built sim racing wheel with coloured buttons"),"(min-width:900px) 550px, 100vw",vt="ratt"),t("Simracingratt","Sim racing wheel"),t("Ritad i Fusion, 3D-printad och lödd. Handtagen är separata och går att byta.","Designed in Fusion, 3D-printed and soldered. The grips are separate and can be replaced."),t("Fusion, Arduino · 12 knappar, 2 potentiometrar","Fusion, Arduino · 12 buttons, 2 potentiometers"))}
{tile(p,"radiostyrd-bil","w6",img(p,"bil-fram",t("Röd målad radiostyrd bil med blixtar på sidan","Red painted radio-controlled car with lightning bolts on the side"),"(min-width:620px) 50vw, 100vw",vt="bil"),t("Radiostyrd bil","Radio-controlled car"),t("Gymnasiearbete med Lego-stomme. Växellåda och kaross ritade jag själv.","Upper-secondary school project with a Lego frame. I designed the gearbox and body myself."),t("3D-printning, Arduino","3D printing, Arduino"))}
{tile(p,"robotben","w6",img(p,"robotben-poster",t("Robotben med tre axlar, servomotorer och länkarmar","Robot leg with three axes, servos and linkages"),"(min-width:620px) 50vw, 100vw"),t("Robotben","Robot leg"),t("Prototyp med tre axlar. Nästa steg är att räkna ut vinklarna från fotens position.","Three-axis prototype. The next step is to calculate the angles from the foot position."),t("Arbetsvolym ca 200 × 130 × 60 mm","Working volume approx. 200 × 130 × 60 mm"))}
</ul>
<p class="also">{t('Jag har också gjort två små webbverktyg med hjälp av Claude Code: <a href="mugg-projekt/">Mug Stacker</a>, som ritar en 3D-printbar ring så att muggar går att stapla, och <a href="https://philip4500.github.io/lediga-salar/">Lediga datorsalar</a>, som visar när nio datorsalar på LiU är bokade.','I have also made two small web tools with help from Claude Code: <a href="mugg-projekt/">Mug Stacker</a>, which designs a 3D-printable ring so that mugs can be stacked, and <a href="https://philip4500.github.io/lediga-salar/">Free computer labs</a>, which shows when nine computer labs at LiU are booked.')}</p>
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

<section class="wrap block" id="kunskaper">
<h2>{t("Kunskaper","Skills")}</h2>
<dl class="skills">
<div><dt>CAD</dt><dd>PTC Creo, Windchill, Fusion, CATIA, Inventor</dd></div>
<div><dt>{t("Beräkning och test","Analysis and testing")}</dt><dd>{t("FEM, materialprovning, MATLAB","FEA, material testing, MATLAB")}</dd></div>
<div><dt>{t("Tillverkning","Making")}</dt><dd>{t("3D-printning, lödning, tillverkningsritningar","3D printing, soldering, manufacturing drawings")}</dd></div>
<div><dt>{t("Elektronik och kod","Electronics and code")}</dt><dd>KiCad, Arduino, Python, Ada, PLC (AC500)</dd></div>
</dl>
</section>
"""
    return shell(p, t("Philip Tängerstad, civilingenjörsstudent i maskinteknik","Philip Tängerstad, mechanical engineering student"),
        t("Civilingenjörsstudent i maskinteknik vid LiU. Leder den mekaniska konstruktionen av aeropaketet i LiU Formula Student. CAD, FEM, 3D-printning och egna verktyg.","Mechanical engineering student at Linköping University. Leads the mechanical design of the aerodynamics package at LiU Formula Student. CAD, FEA, 3D printing and custom tools."),
        body, cls="start")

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
<section class="wrap text"><h2>{t("Kravet vi konstruerar mot","The requirement we design for")}</h2>
<p>{t("Regel T 8.3.1 säger att varje aerodynamisk del ska klara 200 N på en yta av minst 225 cm² och får böjas ner högst 10 mm. Därför måste styvheten i infästningen kontrolleras, inte bara hållfastheten.","Rule T 8.3.1 says every aerodynamic device must withstand 200 N over at least 225 cm² and deflect no more than 10 mm. So the stiffness of the mounting has to be checked, not only its strength.")}</p></section>
<section class="wrap text"><h2>{t("Mitt ansvar","What I am responsible for")}</h2>
<p>{t("Formula Student är en tävling där studentteam konstruerar, bygger och kör en egen racerbil. Jag började i aeroteamet i september 2025 och leder sedan september 2026 den mekaniska konstruktionen: allt som bär upp vingarna och fäster dem i bilen.","Formula Student is a competition where student teams design, build and race their own car. I joined the aero team in September 2025 and have led its mechanical design since September 2026: everything that carries the wings and fixes them to the car.")}</p>
<ul>
<li>{t("Konstruerar lätta strukturer och infästningar i kolfiber och aluminium i PTC Creo.","I design light structures and mounts in carbon fibre and aluminium in PTC Creo.")}</li>
<li>{t("Ansvarar för att delarna dimensioneras med FEM mot regelbokens krav på nedböjning och att modellerna kontrolleras med materialprovning.","I am responsible for sizing the parts with FEA against the deflection limits in the rules, and for checking the models with material tests.")}</li>
</ul></section>
<section class="wrap text"><h2>{t("Ritning och skärfil ur samma CAD-fil","Drawing and cutting file from one CAD file")}</h2>
<p>{t(f'Varje plåtdetalj behöver en ritning och en skärfil. Därför tog jag fram ett <a href="{p.home}ritningsverktyg/">verktyg som gör båda</a> och stoppar detaljer som bryter mot ritningsreglerna.',f'Every sheet-metal part needs a drawing and a cutting file. So I created a <a href="{p.home}ritningsverktyg/">tool that makes both</a> and stops parts that break the drawing rules.')}</p>
<p class="note">{t("Teamets CAD och resultat visas inte här, eftersom bilen fortfarande är under utveckling.","Team CAD and results are not shown here, because the car is still being developed.")}</p></section>""",
        nxt=("ritningsverktyg", t("Ritningsverktyget","The drawing tool")))

FLAT = """<svg class="flat" viewBox="-14 -12 150 92" role="img" aria-label="ARIA">
<rect class="z" x="70" y="0" width="5.71" height="60"/>
<path d="M8 0H112.71A8 8 0 0 1 120.71 8V52A8 8 0 0 1 112.71 60H8A8 8 0 0 1 0 52V8A8 8 0 0 1 8 0Z"/><circle cx="15" cy="15" r="2.65"/><circle cx="15" cy="45" r="2.65"/><circle cx="45" cy="30" r="8"/>
<g class="d"><path d="M0 63V72M120.71 63V72M0 70H120.71M123.7 0H132M123.7 60H132M130 0V60"/></g>
<text x="60" y="78">LEN</text><text x="72.9" y="-3">BEND</text><text transform="translate(135.5 30) rotate(-90)">60</text></svg>"""

def drawing(p):
    t = p.t; S = "(min-width:1100px) 1080px, 100vw"
    return case(p, t("Ritningsverktyget","The drawing tool"),
        t("Gör en måttsatt A3-ritning och en skärfil till vattenskäraren av en STEP-fil.","Turns a STEP file into a dimensioned A3 drawing and a cutting file for the waterjet."),
        [(t("Min roll","My role"),t("Krav, ritningsregler, test","Requirements, drawing rules, testing")),(t("Kod","Code"),t("Python, skriven med Claude Code","Python, written with Claude Code")),(t("Används till","Used for"),t("Plåtdetaljer i Formula Student","Sheet-metal parts in Formula Student")),(t("Period","Period"),t("November 2026 – nu","November 2026 – present"))],
        f"""
<section class="wrap full">{fig(f'<a href="{p.up}assets/img/ritning-2000.webp">'+img(p,"ritning",t("A3-ritning av ett plåtfäste med tre vyer, mått, hål, bockradie och ifyllt ritningshuvud","A3 drawing of a sheet-metal bracket with three views, dimensions, holes, bend radius and a filled-in title block"),S,True)+"</a>",t("Direkt ur verktyget. Vyer, mått, skala och ritningshuvud fylls i automatiskt. Ytterkonturen måttsätts inte, den tas från DXF-filen. Öppna ritningen för att se den i full storlek.","Straight from the tool. Views, dimensions, scale and title block are filled in automatically. The outer contour is not dimensioned; it comes from the DXF file. Select the drawing to view it full size."),"paper")}</section>
<section class="wrap split wideimg"><div class="text"><h2>{t("Bockad detalj, platt skärfil","Bent part, flat cutting file")}</h2>
<p>{t("Vattenskäraren skär plan plåt, så en bockad detalj måste vecklas ut först. Verktyget följer plåten yta för yta och räknar ut hur mycket material varje bock tar.","A waterjet cuts flat sheet, so a bent part has to be unfolded first. The tool walks along the sheet face by face and works out how much material each bend uses.")}</p>
<p>{t("För det här fästet: 70 + 5,71 + 45 = 120,71 mm.","For this bracket: 70 + 5.71 + 45 = 120.71 mm.")}</p></div>
{fig(FLAT.replace("ARIA", t("Platt kontur, 120,71 × 60 mm","Flat outline, 120.71 × 60 mm")).replace("BEND", t("bock 5,71","bend 5.71")).replace("LEN", t("120,71","120.71")),t("Konturen i skärfilen, ritad från DXF-filen. Mått och bockzon är tillagda här.","The outline in the cutting file, drawn from the DXF. Dimensions and bend zone are added here."),"paper")}</section>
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
<li>{t("Hörn utanför bockarna med mindre radie än 0,2 mm stoppar detaljen, tills någon har rättat modellen. Gränsen är verkstadens riktlinje.","Corners outside the bends with a radius below 0.2 mm stop the part until someone has corrected the model. The limit is the workshop’s guideline.")}</li>
<li>{t("Om en detalj har en tjocklek som teamet aldrig använder flaggas den, och även detaljerna den sitter ihop med.","If a part has a thickness the team never uses, it is flagged, along with the parts it fits into.")}</li>
<li>{t("Höger- och vänsterdetaljer jämförs så att de är lika tjocka.","Left and right parts are compared so that they have the same thickness.")}</li>
<li>{t("”Checked by” lämnas alltid tomt. Den som granskar ritningen skriver under själv.","“Checked by” is always left empty. Whoever checks the drawing signs it.")}</li>
</ul>
<h2>{t("Så är verktyget byggt","How it was built")}</h2>
<p>{t("Jag bestämde vad verktyget ska göra, satte reglerna och granskade resultaten mot riktiga detaljer. Reglerna bygger på teamets egna ritningar av 41 detaljer från förra årets bil.","I decided what the tool should do, set the rules and reviewed the results against real parts. The rules are based on the team’s own drawings of 41 parts from last year’s car.")}</p>
<p>{t("Teamet kan använda det utan att installera något: ladda upp en STEP-fil på GitHub och hämta ritningarna som en zip-fil.","Teammates can use it without installing anything: upload a STEP file to GitHub and download the drawings as a zip file.")}</p>
<p class="note">{t("Fästet på den här sidan är en påhittad demodetalj som har körts genom verktyget. Kontaktuppgifterna i ritningshuvudet och en rubrikrad på den stoppade ritningen är borttagna.","The bracket on this page is a made-up demo part that was run through the tool. The contact details in the title block and a heading line on the stopped drawing have been removed.")}</p></section>""",
        nxt=("rc-flygplan", t("Två RC-flygplan","Two RC aircraft")))

def planes(p):
    t = p.t; S = "(min-width:900px) 540px, 100vw"
    return case(p, t("Två RC-flygplan","Two RC aircraft"),
        t("Det första var snyggt men svårt att bygga, och kraschade. Det andra är ritat för mer lyftkraft och bättre kontroll i låg fart.","The first looked good but was hard to build, and it crashed. The second is designed for more lift and better control at low speed."),
        [(t("Period","Period"),"2025 – 2026"),(t("Material","Material"),t("LW-PLA, PETG, kolfiber","LW-PLA, PETG, carbon fibre")),(t("Mitt arbete","My work"),t("CAD, 3D-printning, elektronik, montering","CAD, 3D printing, electronics, assembly"))],
        f"""
<section class="wrap full">{fig(plane(p,"(min-width:1100px) 1080px, 100vw",True),t("Det andra flygplanet, färdigbyggt.","The second aircraft, fully built."))}</section>
<section class="wrap text"><h2>{t("Plan 1: inspirerat av Viggen","Aircraft 1: inspired by the Viggen")}</h2>
<p>{t("I januari 2025 började jag rita ett flygplan inspirerat av Viggen, runt en fläktmotor på 50 mm. Flygplanet 3D-printades i 12 delar i LW-PLA, en plast som skummar i skrivaren och blir lätt.","In January 2025 I started designing an aircraft inspired by the Saab Viggen, around a 50 mm ducted fan. The aircraft was 3D-printed in 12 parts in LW-PLA, a plastic that foams in the printer and comes out light.")}</p></section>
<section class="wrap pair">
{fig(img(p,"viggen",t("Vitt Viggen-inspirerat flygplan på ett bord","White Viggen-inspired aircraft on a table"),S),t("Flygklart, på vågen.","Ready to fly, on the scale."))}
{fig(img(p,"viggen-delar",t("Utskrivna skrov- och vingdelar bredvid en telefon","Printed fuselage and wing parts next to a phone"),S),t("Utskrivna delar, med en telefon som storleksreferens.","Printed parts, with a phone for scale."))}
</section>
<section class="wrap split"><div class="text"><h2>{t("Problemen och kraschen","The problems and the crash")}</h2>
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
        t("Jag hittade ingen ratt som passade mina behov och min budget, så jag byggde en egen.","I could not find a wheel that fitted my needs and my budget, so I built my own."),
        [(t("Period","Period"),t("Juni 2025","June 2025")),("CAD","Fusion"),(t("Elektronik","Electronics"),"Arduino Pro Micro"),(t("Reglage","Controls"),t("12 knappar, 2 potentiometrar","12 buttons, 2 potentiometers"))],
        f"""
<section class="wrap full">{fig(anno(img(p,"ratt-fram",t("Den färdiga ratten framifrån","The finished wheel from the front"),"(min-width:1100px) 1080px, 100vw",True,vt="ratt"),3024,2140,[
 (t("Potentiometer","Potentiometer"),54,11,66,37),(t("Separat handtag","Separate grip"),64,86,84,66)]),t("Den färdiga ratten.","The finished wheel."))}</section>
<section class="wrap text"><h2>{t("Ritad runt hårdvaran","Designed around the hardware")}</h2>
<p>{t("Jag valde elektronik och rattbas först och ritade sedan ratten så att allt fick plats. Skrivarens byggvolym räckte inte till hela ratten, så handtagen 3D-printades separat. Det gör också att de går att byta när de slits.","I chose the electronics and wheel base first and then designed the wheel so that everything fitted. My printer was too small for the whole wheel, so the grips were printed separately. That also means they can be replaced when they wear out.")}</p></section>
<section class="wrap pair">
{fig(img(p,"ratt-prototyp",t("Ratten i blå plast med monterade knappar","The wheel in blue plastic with buttons fitted"),S),t("Under bygget, med knapparna på plats.","During the build, with the buttons in place."))}
{fig(img(p,"ratt-bak",t("Rattens baksida med guldfärgat snabbfäste","The back of the wheel with a gold quick release"),S),t("Baksidan med snabbfästet mot rattbasen.","The back, with the quick release for the wheel base."))}
</section>
<section class="wrap split"><div class="text"><h2>{t("Elektroniken","The electronics")}</h2><p>{t("En Arduino Pro Micro läser av reglagen och skickar signalerna till datorn.","An Arduino Pro Micro reads the controls and sends the signals to the computer.")}</p></div>
{fig(img(p,"ratt-el",t("Ratten öppen på arbetsbänken med lödda kablar","The wheel open on the bench with soldered wiring"),S),t("Lödning av knappar och potentiometrar.","Soldering the buttons and potentiometers."))}</section>""", nxt=("robotben", t("Robotben","Robot leg")))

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
<section class="wrap text"><h2>{t("Körs i webbläsaren","Runs in your browser")}</h2><p>{t("Uppladdade filer lämnar aldrig datorn. Koden är skriven med Claude Code; idé och krav är mina.","Uploaded files never leave your computer. The code was written with Claude Code; the idea and requirements are mine.")}</p></section>""", nxt=("formula-student","LiU Formula Student"))

def robot(p):
    t = p.t
    return case(p, t("Robotben","Robot leg"),
        t("En prototyp med tre axlar, så att foten kan röra sig fritt inom sin arbetsvolym.","A three-axis prototype whose foot can move freely within its working volume."),
        [("Status",t("Prototyp","Prototype")),(t("Arbetsvolym","Working volume"),t("ca 200 × 130 × 60 mm","approx. 200 × 130 × 60 mm")),(t("Styrning","Control"),"Arduino")],
        f"""
<section class="wrap split"><div class="text"><h2>{t("Hittills","So far")}</h2><p>{t("En Arduino kör servomotorerna genom rörelser. Den räknar ännu inte ut vilka vinklar en viss fotposition kräver.","An Arduino runs the servos through movements. It does not yet calculate the angles needed for a given foot position.")}</p>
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
{fig(clip(p,"kaross","kaross-poster",t("En utskriven karossdel vrids runt i handen","A printed body part being turned around by hand")))}</section>""", scripts=("video",), nxt=("mugg-projekt","Mug Stacker"))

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

def deck(p):
    """The printed portfolio: A4 landscape, one project per page. Only used by tools_pdf.py."""
    t = p.t; I = lambda n, a="": img(p, n, a, "1600px", True)
    pg = lambda h, sub, txt, art, facts: f'<section class="sheet"><div class="tx"><h2>{h}</h2><p class="sub">{sub}</p>{txt}<p class="ft">{facts}</p></div><div class="art">{art}</div></section>'
    ps = lambda *a: "".join(f"<p>{x}</p>" for x in a)
    b = f"""<section class="sheet cover"><div class="tx"><div class="who"><img src="{p.up}assets/img/philip.webp" alt=""><h1>Philip Tängerstad</h1></div>
<p class="sub">{t("Jag ritar i CAD och bygger själv.","I design things in CAD and build them myself.")}</p>
{ps(t("Tredje året på civilingenjör i maskinteknik vid Linköpings universitet, med examen 2029.","Third year of a five-year MSc in Mechanical Engineering at Linköping University, graduating in 2029."),
 t("LiU Formula Student: leder fem studenter som konstruerar det som bär bilens vingar.","LiU Formula Student: I lead five students designing the structure that carries the car’s wings."),
 t("ABB, sommaren 2026: CAD-modeller och tillverkningsritningar i Creo och Windchill, kretskort i KiCad till egna testriggar.","ABB, summer 2026: CAD models and manufacturing drawings in Creo and Windchill, circuit boards in KiCad for my own test rigs."))}
<p class="ct"><a href="mailto:{MAIL}">{MAIL}</a><br><a href="tel:{TEL}">{t("073-268 41 98","+46 73 268 41 98")}</a><br><a href="{SITE}/{t("","en/")}">philip4500.github.io</a></p></div><div class="art">{plane(p,"1200px",True)}</div></section>"""
    b += pg("LiU Formula Student", "Aerodynamics Mechanical Design Lead", ps(
        t("Jag ansvarar för att det som bär vingarna klarar regelbokens krav: 200 N får böja en aerodynamisk del högst 10 mm nedåt. Delarna konstrueras i kolfiber och aluminium och dimensioneras med FEM.","I am responsible for making sure the structure carrying the wings meets the rules: 200 N may deflect an aerodynamic device no more than 10 mm downwards. The parts are designed in carbon fibre and aluminium and sized with FEA."),
        t("För teamets plåtdetaljer tog jag fram ett verktyg som gör ritning och skärfil ur CAD-filen. Jag satte reglerna och jämförde tre utfällda detaljer med Creo: högst 0,001 mm skillnad. Koden är skriven med Claude Code.","For the team’s sheet-metal parts I created a tool that makes the drawing and cutting file from the CAD file. I set the rules and compared three unfolded parts with Creo: 0.001 mm difference at most. The code was written with Claude Code."),
        t("Bilden visar en demodetalj, inte en del från bilen.","The picture shows a demo part, not a part from the car.")),
        f'<div class="paper">{I("ritning-detalj")}</div>', t("September 2025 – nu · Creo, FEM","September 2025 – present · Creo, FEA"))
    b += pg(t("Två RC-flygplan","Two RC aircraft"), t("Det första kraschade. Det andra fick rak vinge och propeller.","The first crashed. The second got a straight wing and a propeller."), ps(
        t("Plan 1 ritades runt en 50 mm fläktmotor och skrevs ut i 12 delar. Två roder styrdes med stötstänger, vilket gjorde det svårbyggt och mindre pålitligt. Det kraschade kort efter start.","Aircraft 1 was designed around a 50 mm ducted fan and printed in 12 parts. Two control surfaces were driven by pushrods, which made it hard to build and less reliable. It crashed shortly after take-off."),
        t("Plan 2 fick stor, rak vinge för mer lyftkraft i låg fart, propeller, kolfiberstav längs vingen och roder i PETG.","Aircraft 2 got a large, straight wing for more lift at low speed, a propeller, a carbon-fibre rod along the wing and PETG control surfaces.")),
        f'<div class="four">{I("viggen-delar")}{I("viggen")}{I("viggen-krasch")}{I("sd1-cad")}</div>', t("2025 – 2026 · CAD, 3D-printning, elektronik","2025 – 2026 · CAD, 3D printing, electronics"))
    b += pg(t("Simracingratt","Sim racing wheel"), t("Ritad, printad och lödd av mig.","Designed, printed and soldered by me."), ps(
        t("Jag valde elektronik och rattbas först och ritade ratten runt dem.","I chose the electronics and wheel base first and designed the wheel around them."),
        t("Handtagen fick inte plats i skrivaren tillsammans med resten, så de skrevs ut separat. Därför går de också att byta.","The grips did not fit in the printer with the rest, so they were printed separately. That also makes them replaceable.")),
        f'<div class="four">{I("ratt-fram")}{I("ratt-bak")}{I("ratt-prototyp")}{I("ratt-el")}</div>', t("Juni 2025 · Fusion, Arduino Pro Micro, 12 knappar, 2 potentiometrar","June 2025 · Fusion, Arduino Pro Micro, 12 buttons, 2 potentiometers"))
    b += pg(t("Mindre projekt","Smaller projects"), t("Radiostyrd bil och robotben.","Radio-controlled car and robot leg."), ps(
        t("<b>Radiostyrd bil.</b> Gymnasiearbete med Lego-stomme. Jag ritade och skrev ut växellåda och kaross. Styrs av en Arduino.","<b>Radio-controlled car.</b> Upper-secondary school project with a Lego frame. I designed and printed the gearbox and body. Controlled by an Arduino."),
        t("<b>Robotben.</b> Prototyp med tre axlar och en arbetsvolym på ca 200 × 130 × 60 mm. Invers kinematik är nästa steg.","<b>Robot leg.</b> Three-axis prototype with a working volume of approx. 200 × 130 × 60 mm. Inverse kinematics is the next step."),
        t("<b>Mug Stacker.</b> Webbverktyg som ritar en 3D-printbar ring så att muggar går att stapla. Idé och krav är mina, koden är skriven med Claude Code.","<b>Mug Stacker.</b> A web tool that designs a 3D-printable ring so that mugs can be stacked. The idea and requirements are mine; the code was written with Claude Code.")),
        f'<div class="four">{I("bil-fram")}{I("bil-bak")}{I("bil-cad")}{I("robotben-poster")}</div>', f'<a href="{SITE}/{t("","en/")}">philip4500.github.io</a>')
    return f'<!doctype html><html lang="{p.lang}"><meta charset="utf-8"><title>Portfolio – Philip Tängerstad</title><link rel="stylesheet" href="{p.up}assets/style.css"><link rel="stylesheet" href="{p.up}assets/deck.css"><body>{b}</body></html>'

PAGES = {"": home, "formula-student/": formula, "ritningsverktyg/": drawing, "rc-flygplan/": planes, "simracing-ratt/": wheel, "mugg-projekt/": mug, "robotben/": robot, "radiostyrd-bil/": car, "cv/": cv}

def tidy(h):
    """Keep '3D-' words and number + unit on one line."""
    h = re.sub(r"\b(3D|CAD|AI|FEM|STEP)-(?=[a-zåäö])", "\\1\u2011", h).replace(" × ", "\u00a0×\u00a0")
    return re.sub(r"(\d) (mm|cm²|N|%|g)\b", "\\1\u00a0\\2", h)

if __name__ == "__main__":
    for lang in ("sv", "en"):
        for path, fn in PAGES.items():
            out = ROOT / ("en" if lang == "en" else "") / path / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True); out.write_text(tidy(fn(Page(lang, path))), encoding="utf-8")
        out = ROOT / "_pdf" / lang / "index.html"; out.parent.mkdir(parents=True, exist_ok=True)
        q = Page(lang, "x/" if lang == "en" else "x/y/"); out.write_text(tidy(deck(q)), encoding="utf-8")
    urls = "".join(f"<url><loc>{SITE}/{l}{p}</loc></url>" for l in ("", "en/") for p in PAGES)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(len(PAGES) * 2, "pages")
