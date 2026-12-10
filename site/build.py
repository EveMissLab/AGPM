"""AGPM research sub-site. Standard-library-only, deterministic static build."""
from fractions import Fraction as F
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import hashlib
import json
import math
import shutil

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
ORIGIN = 'https://agpm.evemisslab.com'
REPO = 'https://github.com/EveMissLab/AGPM'
# The record's certificate package (commit PIN) is not public yet; it is released after the independent replay. The
# public links go to the Moser search line and the methodology in the public repository.
PIN = 'e9c5678265acd251a912361f12dc3c1dcef55882'
SOURCE = f'{REPO}/tree/main/moser'
M28 = f'{REPO}/tree/main/methodology'
CASE = dict(id='moser-convex-cover', source_commit=PIN, source_url=SOURCE,
            area_exact='291423475880985388473079503/1186143031396262074713588712',
            area_display='0.245689995361…', literature_reference='0.2463322372…',
            literature_url='https://arxiv.org/abs/2609.21968',
            leaves=31480, nodes=62959, matrices=526, lean_modules=281,
            finite_certificate_status='AUTHOR_REPORTED_PYTHON_AND_LEAN_PASS',
            independent_full_replay='PENDING_FOR_THIS_VERSION',
            continuous_geometry_bridge='LITERATURE_ARGUMENT_NOT_FORMALIZED_IN_LEAN',
            manuscript_status='NOT_RELEASED', certificate_package='NOT_RELEASED_UNTIL_INDEPENDENT_REPLAY',
            sigmas=['-198/17','-1','21/47','41/62'], offsets=['0','0','9653/18527','6156/13819'],
            certificate_file='cert_hyb50_024569_k45.json.gz',
            certificate_gz_sha256='4e388c482e1f0d2709211b6eedee6d30660ba1e5871353648576480c7b0fab2a',
            certificate_json_sha256='68f8f60a7932c7f460ee9190c9d2452f47f7e6cf192f2b987686367528f46e15')

TEXT = {
'en': dict(lang='en', nav=['Method','Case studies','Scientific computing','Evidence'],
 eyebrow='EveMissLab / Research methods', title='A geometry of proof.',
 subtitle='Algebraic-Geometric Proof Methodology (AGPM)',
 intro='A research framework for translating mathematical statements into geometric and algebraic constraints, producing replayable certificates, and composing proof obligations across domains.',
 method='The methodology', steps=[('Represent','Domains, constraints, quantifiers and projections.'),('Compute','Exact arithmetic, specialized solvers and search.'),('Certify','Finite witnesses, coverage and independent checkers.'),('Compose','Cross-domain proof graphs, assumption ledgers, incremental recertification and formal IR.')],
 milestone='Methodology development: M0–M28. M28 exposes native mathematical obligations as explicit premises; source-level formal soundness is not yet general.',
 cases='Flagship case / Moser’s worm problem', result='Candidate improved convex universal-cover upper bound',
 evidence='Author-reported finite-certificate checks: Python PASS and Lean 281/281 modules PASS. Full independent replay of HYB50 is pending. The continuous reduction follows Keller §4 and is not formalized in the supplied Lean package. The problem is not solved.',
 details='Read case record', next_case='Universal covering problems and other mathematical cases — future registrations; no new claim.',
 science='From mathematics to scientific computation', science_intro='Research direction: add dimensional types, physical laws, calibration, uncertainty and validated coupling to the geometric state-space representation. Existing simulation engines may serve as specialized operators.',
 science_items=['Physics and materials','Atomic and molecular systems','Chemical and biological modeling','Multiscale digital twins'],
 science_boundary='Research roadmap, not an implemented universal simulator. A mathematical certificate for a model is not experimental validation of the model.',
 sources='Evidence and reproducibility', source_note='The methodology (M1–M28) and the Moser search line (W0–W20) are public. The certificate package for this record is pinned at commit e9c5678 and will be released after the independent replay, together with the manuscript.No licence is inferred from sibling sites.',
 home='Home', case_title='Moser’s worm problem', exact='Exact rational area', geometry='HYB50: exact rational polygon; drawing is illustrative',
 leaf='Proof leaves', modules='Lean modules', references='Source materials', status='Evidence status',
 sister='AMRAL — autonomous mathematical research archive', lab='EveMissLab', pending='Methodology and Moser search line public · record certificate released after independent replay'),
'zh': dict(lang='zh-Hant', nav=['方法論','實戰案例','科學計算','證據'],
 eyebrow='EveMissLab / 研究方法論', title='讓證明成為可計算的幾何。',
 subtitle='AGPM｜幾何代數證明方法論',
 intro='將數學命題轉換為幾何與代數約束、建立可重播證書，並跨領域組合證明責任的研究框架。',
 method='方法論', steps=[('表徵','條件域、約束、量詞與投影。'),('計算','精確運算、專用求解器與搜尋。'),('認證','有限見證、覆蓋與獨立檢查器。'),('組合','跨域證明圖、假設帳本、增量再認證與形式化中介表示。')],
 milestone='方法論已發展至 M0–M28。M28 將原生數學義務保留為明示前提，尚未建立一般性的來源數學語義可靠性。',
 cases='旗艦案例／Moser 蟲問題', result='凸普適覆蓋的候選改進上界',
 evidence='研究端紀錄：Python 有限證書 PASS、Lean 281/281 模組 PASS。HYB50 的完整第二次獨立重播仍待完成；連續幾何歸約引用 Keller 第 4 節，未在現有 Lean 套件內形式化。並非完整解決蟲問題。',
 details='查看案例紀錄', next_case='萬有覆蓋及其他數學問題：後續依證據登錄，尚無新結論。',
 science='從數學走向科學計算', science_intro='研究方向：將量綱型別、物理定律、校準、不確定性與經驗驗證的跨域耦合，加入幾何狀態空間。現有模擬引擎可作為專用計算算子。',
 science_items=['物理與材料科學','原子及分子系統','化學與生物建模','多尺度數位孿生'],
 science_boundary='研究願景，並非已完成的通用模擬器。數學證書可驗證模型內的命題，不能取代模型與現實之間的實驗驗證。',
 sources='證據與可重現性', source_note='方法論（M1–M28）與 Moser 搜尋線（W0–W20）已公開。本紀錄的證書包固定於提交 e9c5678，將在獨立重播完成後與正式論文一併發布；不沿用姊妹站授權條款。',
 home='首頁', case_title='Moser 蟲問題', exact='精確有理面積', geometry='HYB50 精確有理四邊形；圖形僅供展示',
 leaf='證書葉片', modules='Lean 模組', references='來源資料', status='證據狀態',
 sister='AMRAL｜AI 自主數學研究封存庫', lab='EveMissLab', pending='方法論與 Moser 搜尋線已公開 · 紀錄證書於獨立重播後發布')}

CSS = '''@charset "UTF-8";
/* AGPM on the EveMissLab family base (Swiss / International Typographic Style):
   Archivo (condensed for statements, wide for labels), Newsreader for reading,
   Geist Mono for exact values. AGPM's own voice is the measured plate: the
   certified polygon drawn as the intersection of its four half-planes. */
:root{
  color-scheme:light dark;
  --paper:#f1f2ef;--paper-raised:#f9f9f7;--ink:#121417;--ink-2:#464a50;--ink-3:#5c6066;
  --rule:#c6c8c3;--hair:#dcddd9;--tone:#17685d;--tone-wash:color-mix(in srgb,var(--tone) 9%,var(--paper-raised));
  --display:"Archivo","Helvetica Neue",Arial,sans-serif;--prose:"Newsreader",Georgia,serif;
  --mono:"Geist Mono",ui-monospace,"Cascadia Mono",Menlo,monospace;
  --shell:76rem;--measure:38rem;--gap:clamp(3.5rem,8vw,6rem)
}
@media(prefers-color-scheme:dark){:root{--paper:#0f1012;--paper-raised:#17191c;--ink:#ecebe7;--ink-2:#a9a8a3;--ink-3:#908f8a;--rule:#34363b;--hair:#222428;--tone:#8fd9c4}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:4.5rem}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition-duration:.01ms!important}}
body{margin:0;background:var(--paper);color:var(--ink);font:1.0625rem/1.62 var(--prose);-webkit-font-smoothing:antialiased}
html[lang="zh-Hant"] body{font-family:"Newsreader","Noto Serif TC",Georgia,serif;line-height:1.85}
a{color:inherit;text-decoration-thickness:1px;text-underline-offset:.2em}
a:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
code{font-family:var(--mono);font-size:.86em;overflow-wrap:anywhere}
.shell{max-width:var(--shell);margin:0 auto;padding-inline:1.5rem}
.label{font-family:var(--display);font-stretch:125%;font-weight:600;font-size:.6875rem;letter-spacing:.12em;text-transform:uppercase;color:var(--ink-3);margin:0}
html[lang="zh-Hant"] .label{font-family:var(--display),"Noto Sans TC",sans-serif;letter-spacing:.08em}

/* nameplate */
.plate{position:sticky;top:0;z-index:10;background:color-mix(in srgb,var(--paper) 92%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--rule)}
.plate-in{max-width:var(--shell);margin:0 auto;padding:.7rem 1.5rem;display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem}
.mark{font-family:var(--display);font-stretch:125%;font-weight:800;font-size:.875rem;letter-spacing:.1em;text-decoration:none}
.mark i{font-style:normal;color:var(--tone)}
.nav{display:flex;gap:1.1rem;order:3;flex:1 0 100%;overflow-x:auto;scrollbar-width:none}
@media(min-width:46rem){.nav{order:0;flex:0 1 auto;margin-left:auto}}
.nav a,.lang{font-family:var(--mono);font-size:.6875rem;color:var(--ink-2);text-decoration:none;white-space:nowrap}
.nav a:hover,.lang:hover{color:var(--ink)}
.lang{border:1px solid var(--rule);border-radius:2px;padding:.25rem .5rem;margin-left:auto}
@media(min-width:46rem){.lang{margin-left:0}}

/* hero: the statement and the plate */
.hero{display:grid;grid-template-columns:minmax(0,1fr);gap:2.5rem;padding-block:clamp(2.75rem,7vw,5rem) 0;align-items:end}
@media(min-width:60rem){.hero{grid-template-columns:minmax(0,1fr) minmax(0,27rem);gap:3.5rem}}
.hero h1{font-family:var(--display);font-stretch:72%;font-weight:800;font-size:clamp(3rem,9vw,7rem);line-height:.92;letter-spacing:-.02em;margin:1.2rem 0 0;max-width:9ch}
html[lang="zh-Hant"] .hero h1{font-family:"Noto Sans TC",var(--display);font-stretch:100%;font-weight:700;font-size:clamp(2.4rem,6vw,4.5rem);line-height:1.12;letter-spacing:0;max-width:10em}
.hero h1.wide{max-width:14ch}
.sub{font-family:var(--display);font-stretch:85%;font-weight:700;font-size:1.25rem;margin:1.5rem 0 0;color:var(--tone)}
html[lang="zh-Hant"] .sub{font-family:"Noto Sans TC",var(--display);font-stretch:100%}
.intro{max-width:var(--measure);margin:.9rem 0 0;font-size:1.1875rem;line-height:1.58;color:var(--ink-2)}
html[lang="zh-Hant"] .intro{font-size:1.0625rem;line-height:1.9}

/* the measured plate */
.plate-fig{margin:0}
.plate-fig svg{display:block;width:100%;height:auto;background:var(--paper-raised);border:1px solid var(--rule)}
.plate-fig .grid{stroke:var(--hair);stroke-width:1}
.plate-fig .axis{stroke:var(--rule);stroke-width:1}
.plate-fig .half{stroke:var(--tone);stroke-width:1;stroke-dasharray:3 4;opacity:.75}
.plate-fig .poly{fill:var(--tone);fill-opacity:.14;stroke:var(--tone);stroke-width:2;stroke-linejoin:round}
.plate-fig .vtx{fill:var(--paper-raised);stroke:var(--tone);stroke-width:1.5}
.plate-fig text{font-family:var(--mono);font-size:10px;fill:var(--ink-3)}
.plate-fig figcaption{display:flex;flex-wrap:wrap;justify-content:space-between;gap:.25rem 1rem;padding-top:.6rem;font-family:var(--mono);font-size:.6875rem;color:var(--ink-3)}
.plate-fig figcaption b{font-weight:500;color:var(--ink)}

/* sections */
section{padding-top:var(--gap)}
.sec-head{border-bottom:2px solid var(--ink);padding-bottom:.7rem;margin-bottom:1.75rem;display:grid;gap:.4rem}
h2{font-family:var(--display);font-stretch:85%;font-weight:800;font-size:clamp(1.6rem,3.6vw,2.4rem);line-height:1.05;letter-spacing:-.01em;margin:0}
html[lang="zh-Hant"] h2{font-family:"Noto Sans TC",var(--display);font-stretch:100%;font-weight:700;letter-spacing:0}
.lede{max-width:var(--measure);color:var(--ink-2);margin:0 0 1.5rem}

/* the four steps are a pipeline, so they are numbered */
.steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,14rem),1fr));gap:1.5rem 1.25rem;counter-reset:step}
.steps li{border-top:5px solid var(--tone);background:var(--paper-raised);padding:1rem 1rem 1.15rem;counter-increment:step}
.steps h3{font-family:var(--display);font-stretch:85%;font-weight:800;font-size:1.375rem;margin:0 0 .4rem;display:flex;gap:.6rem;align-items:baseline}
.steps h3::before{content:counter(step,decimal-leading-zero);font-family:var(--mono);font-size:.75rem;font-weight:500;color:var(--tone)}
html[lang="zh-Hant"] .steps h3{font-family:"Noto Sans TC",var(--display);font-stretch:100%;font-weight:700}
.steps p{margin:0;font-size:.9375rem;line-height:1.55;color:var(--ink-2)}
.boundary{margin:1.75rem 0 0;max-width:46rem;padding:.8rem 1rem;border-left:3px solid var(--tone);background:var(--tone-wash);font-size:.9375rem;line-height:1.58}

/* the case */
.case{display:grid;grid-template-columns:minmax(0,1fr);gap:1.5rem 3rem}
@media(min-width:60rem){.case{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr)}}
.result{margin:0;color:var(--ink-2)}
.number{font-family:var(--mono);font-weight:500;font-size:clamp(2.2rem,6vw,4.25rem);line-height:1;letter-spacing:-.04em;color:var(--tone);margin:.5rem 0 0;overflow-wrap:anywhere}
.stats{display:flex;flex-wrap:wrap;gap:0;margin:1.5rem 0 0;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule)}
.stats div{padding:.8rem 1.5rem .8rem 0;margin-right:1.5rem;border-right:1px solid var(--hair);font-family:var(--mono);font-size:.6875rem;color:var(--ink-3);text-transform:uppercase;letter-spacing:.08em}
.stats div:last-child{border-right:0}
.stats strong{display:block;font-family:var(--display);font-stretch:85%;font-weight:800;font-size:1.75rem;letter-spacing:0;color:var(--ink);text-transform:none}
.more{font-family:var(--mono);font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;text-decoration:none;border-bottom:1px solid var(--rule)}
.more:hover{border-color:var(--ink)}
.next{color:var(--ink-3);font-size:.9375rem}

/* science */
.items{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,13rem),1fr));border-top:1px solid var(--rule)}
.items li{padding:.9rem 1rem .9rem 0;border-bottom:1px solid var(--hair);font-family:var(--display);font-stretch:85%;font-weight:700;font-size:1.125rem}
html[lang="zh-Hant"] .items li{font-family:"Noto Sans TC",var(--display);font-stretch:100%}

/* exact values */
.kv{margin:0;border-top:1px solid var(--rule)}
.kv div{display:grid;grid-template-columns:minmax(0,1fr);gap:.2rem 1.5rem;padding:.75rem 0;border-bottom:1px solid var(--hair)}
@media(min-width:52rem){.kv div{grid-template-columns:12rem minmax(0,1fr)}}
.kv dt{font-family:var(--mono);font-size:.6875rem;color:var(--ink-3);text-transform:uppercase;letter-spacing:.08em}
.kv dd{margin:0;font-family:var(--mono);font-size:.875rem;overflow-wrap:anywhere}
.sources p{margin:0 0 .6rem;max-width:46rem}
.back{display:inline-block;margin-top:clamp(2rem,5vw,3rem);font-family:var(--mono);font-size:.75rem;text-decoration:none;color:var(--ink-2)}

/* language chooser at / */
.chooser{min-height:100vh;display:grid;align-content:center;gap:1.25rem}
.chooser h1{font-family:var(--display);font-stretch:72%;font-weight:800;font-size:clamp(4rem,16vw,11rem);line-height:.85;margin:0}
.chooser .langs{display:flex;flex-wrap:wrap;gap:1.5rem}
.chooser .langs a{font-family:var(--display);font-stretch:85%;font-weight:700;font-size:1.5rem;text-decoration:none;border-bottom:3px solid var(--tone)}

footer{margin-top:var(--gap);border-top:1px solid var(--rule);padding-block:1.75rem 2.5rem;font-family:var(--mono);font-size:.6875rem;color:var(--ink-3)}
footer .shell{display:flex;flex-wrap:wrap;justify-content:space-between;gap:.5rem 1.5rem}
footer a{margin-right:1.25rem}
'''

FONTS = ('https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800'
         '&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=Geist+Mono:wght@400;500')
FONTS_ZH = '&family=Noto+Sans+TC:wght@500;700&family=Noto+Serif+TC:wght@400;500'
CSS_URL = '/assets/style.css?v=' + hashlib.sha256(CSS.encode('utf-8')).hexdigest()[:10]


def fonts(lang):
    return FONTS + (FONTS_ZH if lang == 'zh' else '') + '&display=swap'


def head_links(lang):
    return (f'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            f'<link rel="stylesheet" href="{fonts(lang)}"><link rel="stylesheet" href="{CSS_URL}">')


def polygon():
    ns=[((1-s*s)/(1+s*s),2*s/(1+s*s)) for s in map(F,CASE['sigmas'])]
    hs=list(map(F,CASE['offsets'])); vs=[]
    for i in range(4):
        j=(i+1)%4; a,b=ns[i]; c,d=ns[j]; det=a*d-b*c
        vs.append(((hs[i]*d-b*hs[j])/det,(a*hs[j]-hs[i]*c)/det))
    if not all(a*x+b*y<=h for x,y in vs for (a,b),h in zip(ns,hs)):
        raise ValueError('Invalid polygon vertices')
    area=sum(x*v-y*u for (x,y),(u,v) in zip(vs,vs[1:]+vs[:1]))/2
    if area!=F(CASE['area_exact']) or not area<F(2457,10000): raise ValueError('Area mismatch')
    return vs, ns, hs


def diagram(label, caption):
    """The measured plate: a 0.1-unit grid, the four boundary lines n·x = h of the
    half-planes whose intersection is HYB50 (dashed), and the polygon itself.
    The geometry is checked in exact rationals first; floats are for pixels only."""
    vs, ns, hs = polygon()
    xs = [float(x) for x, _ in vs]; ys = [float(y) for _, y in vs]
    pad = 0.12
    x0, x1 = math.floor((min(xs) - pad) * 10) / 10, math.ceil((max(xs) + pad) * 10) / 10
    y0, y1 = math.floor((min(ys) - pad) * 10) / 10, math.ceil((max(ys) + pad) * 10) / 10
    W = 420; s = W / (x1 - x0); H = round((y1 - y0) * s)
    X = lambda x: (x - x0) * s
    Y = lambda y: H - (y - y0) * s
    grid = ''.join(f'<line class="grid" x1="{X(x0 + i / 10):.1f}" y1="0" x2="{X(x0 + i / 10):.1f}" y2="{H}"/>' for i in range(round((x1 - x0) * 10) + 1))
    grid += ''.join(f'<line class="grid" x1="0" y1="{Y(y0 + i / 10):.1f}" x2="{W}" y2="{Y(y0 + i / 10):.1f}"/>' for i in range(round((y1 - y0) * 10) + 1))
    axes = ''
    if x0 <= 0 <= x1: axes += f'<line class="axis" x1="{X(0):.1f}" y1="0" x2="{X(0):.1f}" y2="{H}"/>'
    if y0 <= 0 <= y1: axes += f'<line class="axis" x1="0" y1="{Y(0):.1f}" x2="{W}" y2="{Y(0):.1f}"/>'
    halves = ''
    for (a, b), h in zip(ns, hs):
        a, b, h = float(a), float(b), float(h)
        pts = []
        for x in (x0, x1):
            if abs(b) > 1e-12:
                y = (h - a * x) / b
                if y0 - 1e-9 <= y <= y1 + 1e-9: pts.append((x, y))
        for y in (y0, y1):
            if abs(a) > 1e-12:
                x = (h - b * y) / a
                if x0 - 1e-9 <= x <= x1 + 1e-9: pts.append((x, y))
        if len(pts) >= 2:
            (p, q), (r, t) = pts[0], pts[-1]
            halves += f'<line class="half" x1="{X(p):.1f}" y1="{Y(q):.1f}" x2="{X(r):.1f}" y2="{Y(t):.1f}"/>'
    poly = ' '.join(f'{X(x):.2f},{Y(y):.2f}' for x, y in zip(xs, ys))
    dots = ''.join(f'<circle class="vtx" cx="{X(x):.2f}" cy="{Y(y):.2f}" r="3.2"/>' for x, y in zip(xs, ys))
    tick = f'<text x="{X(x0) + 6:.1f}" y="{H - 6}">0.1</text>'
    return (f'<figure class="plate-fig"><svg viewBox="0 0 {W} {H}" role="img" aria-label="{escape(label)}">'
            f'{grid}{axes}{halves}<polygon class="poly" points="{poly}"/>{dots}{tick}</svg>'
            f'<figcaption><span>{escape(label)}</span><span>{caption}</span></figcaption></figure>')


def page(lang, path, title, body):
    t=TEXT[lang]; alt='zh' if lang=='en' else 'en'; suffix=path[len(lang)+1:]; canonical=f'{ORIGIN}/{path}'; other=f'/{alt}/{suffix}'
    nav=''.join(f'<a href="/{lang}/#{key}">{escape(label)}</a>' for key,label in zip(('method','cases','science','evidence'),t['nav']))
    return (f'<!doctype html><html lang="{t["lang"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="description" content="{escape(t["intro"],quote=True)}"><meta name="author" content="Neo.K（許筌崴）"><title>{escape(title)} | AGPM</title>'
            f'<link rel="canonical" href="{canonical}"><link rel="alternate" hreflang="{TEXT[alt]["lang"]}" href="{ORIGIN}{other}">'
            f'<link rel="alternate" hreflang="{t["lang"]}" href="{canonical}">'
            f'<meta name="theme-color" content="#f1f2ef" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0f1012" media="(prefers-color-scheme: dark)">'
            f'{head_links(lang)}</head><body>'
            f'<header class="plate"><div class="plate-in"><a class="mark" href="/{lang}/">AGPM<i>.</i></a><nav class="nav">{nav}</nav>'
            f'<a class="lang" href="{other}">{"繁體中文" if lang=="en" else "English"}</a></div></header>'
            f'<main class="shell">{body}</main>'
            f'<footer><div class="shell"><p>Neo.K（許筌崴） · <a href="https://evemisslab.com/">{t["lab"]}</a><a href="https://amral.evemisslab.com/">{t["sister"]}</a></p><p>{t["pending"]}</p></div></footer>'
            f'</body></html>')


def write(path, data):
    target=DIST/path; target.parent.mkdir(parents=True,exist_ok=True); target.write_text(data,encoding='utf-8',newline='\n')


def build():
    polygon()
    if DIST.exists(): shutil.rmtree(DIST)
    write('assets/style.css',CSS)
    write('data/cases.json',json.dumps({'schema':'agpm-site-case-v1','cases':[CASE]},ensure_ascii=False,indent=2)+'\n')
    write('index.html',f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AGPM</title><link rel="canonical" href="{ORIGIN}/"><link rel="alternate" hreflang="en" href="{ORIGIN}/en/"><link rel="alternate" hreflang="zh-Hant" href="{ORIGIN}/zh/">{head_links("en")}</head><body><main class="shell chooser"><p class="label">EveMissLab</p><h1>AGPM</h1><p>Algebraic-Geometric Proof Methodology · 幾何代數證明方法論</p><p class="langs"><a href="/en/">English</a><a href="/zh/" lang="zh-Hant">繁體中文</a></p></main></body></html>')
    caption = f'area <b>{CASE["area_display"]}</b>'
    for lang,t in TEXT.items():
        steps=''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a,b in t['steps']); science=''.join(f'<li>{a}</li>' for a in t['science_items'])
        stats=f'<div class="stats"><div><strong>{CASE["leaves"]:,}</strong>{t["leaf"]}</div><div><strong>{CASE["lean_modules"]}/{CASE["lean_modules"]}</strong>{t["modules"]}</div></div>'
        sources=f'<div class="sources"><p><a href="{SOURCE}">AGPM Moser W0–W20</a> · <a href="{M28}">AGPM M1–M28</a> · <a href="{CASE["literature_url"]}">Keller / arXiv:2609.21968</a> · <a href="/data/cases.json">JSON</a></p><p>{t["source_note"]}</p></div>'
        case=f'<div><p class="result">{t["result"]}</p><div class="number">{CASE["area_display"]}</div>{stats}</div><div><p class="boundary">{t["evidence"]}</p></div>'
        home=(f'<div class="hero"><div><p class="label">{t["eyebrow"]}</p><h1>{t["title"]}</h1><p class="sub">{t["subtitle"]}</p><p class="intro">{t["intro"]}</p></div>{diagram(t["geometry"], caption)}</div>'
              f'<section id="method"><div class="sec-head"><p class="label">AGPM M0–M28</p><h2>{t["method"]}</h2></div><ol class="steps">{steps}</ol><p class="boundary">{t["milestone"]}</p></section>'
              f'<section id="cases"><div class="sec-head"><p class="label">{t["case_title"]}</p><h2>{t["cases"]}</h2></div><div class="case">{case}</div>'
              f'<p><a class="more" href="/{lang}/cases/moser/">{t["details"]} →</a></p><p class="next">{t["next_case"]}</p></section>'
              f'<section id="science"><div class="sec-head"><h2>{t["science"]}</h2></div><p class="lede">{t["science_intro"]}</p><ul class="items">{science}</ul><p class="boundary">{t["science_boundary"]}</p></section>'
              f'<section id="evidence"><div class="sec-head"><h2>{t["sources"]}</h2></div>{sources}</section>')
        write(f'{lang}/index.html',page(lang,f'{lang}/',t['subtitle'],home))
        details=(f'<a class="back" href="/{lang}/">← {t["home"]}</a>'
                 f'<div class="hero"><div><p class="label">{t["cases"]}</p><h1 class="wide">{t["case_title"]}</h1><p class="sub">{t["result"]}</p><div class="number">{CASE["area_display"]}</div>{stats}</div>{diagram(t["geometry"], caption)}</div>'
                 f'<section><p class="boundary">{t["evidence"]}</p></section>'
                 f'<section><div class="sec-head"><h2>{t["exact"]}</h2></div><dl class="kv">'
                 f'<div><dt>area</dt><dd>{CASE["area_exact"]}</dd></div>'
                 f'<div><dt>σ</dt><dd>{", ".join(CASE["sigmas"])}</dd></div>'
                 f'<div><dt>h</dt><dd>{", ".join(CASE["offsets"])}</dd></div>'
                 f'<div><dt>SHA-256 (.json.gz)</dt><dd>{CASE["certificate_gz_sha256"]}</dd></div>'
                 f'<div><dt>SHA-256 (JSON)</dt><dd>{CASE["certificate_json_sha256"]}</dd></div>'
                 f'<div><dt>Open Problem 6.7</dt><dd>t* &gt; 6.85° — certificate package <code>{PIN[:7]}</code>, released after the independent replay.</dd></div>'
                 f'</dl></section><section><div class="sec-head"><h2>{t["references"]}</h2></div>{sources}</section>')
        write(f'{lang}/cases/moser/index.html',page(lang,f'{lang}/cases/moser/',t['case_title'],details))
    urls=['/','/en/','/zh/','/en/cases/moser/','/zh/cases/moser/']
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{ORIGIN}{p}</loc></url>' for p in urls)+'</urlset>\n')
    write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+ORIGIN+'/sitemap.xml\n')
    write('llms.txt','# AGPM\n\nResearch methodology; finite certificate checks do not constitute full source theorem formalization.\n\n- [English](/en/)\n- [Traditional Chinese](/zh/)\n- [Moser case](/en/cases/moser/)\n- [Case data](/data/cases.json)\n')
    write('_headers','/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n  Content-Security-Policy: default-src \'self\'; style-src \'self\' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src \'self\'; object-src \'none\'; frame-ancestors \'none\'; base-uri \'self\'\n')
    check()

class Links(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]; self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.add(a['id'])
        if 'href' in a: self.links.append(a['href'])

def check():
    polygon()
    parsed={}
    for f in DIST.rglob('*.html'):
        p=Links(); p.feed(f.read_text(encoding='utf-8')); parsed[f]=p
    for f,p in parsed.items():
        for link in p.links:
            if not link.startswith(('/','#')) or link.startswith('//'): continue
            path,_,fragment=link.partition('#'); path=path.partition('?')[0]; target=DIST/path.lstrip('/') if path else f
            if target.is_dir(): target=target/'index.html'
            if not target.is_file() or (fragment and (target not in parsed or fragment not in parsed[target].ids)): raise ValueError(f'Broken link {f}: {link}')
    print(f'PASS: exact polygon area, {len(parsed)} HTML pages, internal links and anchors')

if __name__=='__main__': build()
