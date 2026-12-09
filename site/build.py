"""AGPM research sub-site. Standard-library-only, deterministic static build."""
from fractions import Fraction as F
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import json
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
            gzip_sha256='68f8f60a7932c7f460ee9190c9d2452f47f7e6cf192f2b987686367528f46e15')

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
 sister='AMRAL — autonomous mathematical research archive', lab='EveMissLab', pending='Site launch draft · publication review pending'),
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
 sister='AMRAL｜AI 自主數學研究封存庫', lab='EveMissLab', pending='網站初版草案 · 待發布審查')}

CSS = '''@charset "UTF-8";
:root{--paper:#f6f4ed;--ink:#202c30;--muted:#52636a;--line:#c8d2cc;--accent:#17685d;color-scheme:light dark}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.7 system-ui,sans-serif}a{color:var(--accent);text-underline-offset:3px}a:focus-visible{outline:2px solid var(--accent);outline-offset:4px}main,header,footer{max-width:1080px;margin:auto;padding:24px 5vw}header{display:flex;flex-wrap:wrap;gap:12px 24px;align-items:center;border-bottom:1px solid var(--line)}header strong{letter-spacing:.14em}nav{display:flex;flex-wrap:wrap;gap:16px}nav a{font-size:.86rem}header .lang{margin-left:auto}h1,h2,h3{line-height:1.2}h1{font-family:Georgia,serif;font-size:clamp(2.4rem,7vw,5.5rem);font-weight:normal;letter-spacing:-.04em;margin:22px 0}h2{font-size:1.65rem}h3{font-size:1rem}.eyebrow,.muted,small{color:var(--muted)}.eyebrow{letter-spacing:.08em;text-transform:uppercase;font-size:.8rem}.hero{display:grid;grid-template-columns:1.6fr 1fr;gap:36px;align-items:center;padding:36px 0 45px}.hero p{max-width:63ch}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.tile{padding:16px 0;border-top:1px solid var(--line)}section{border-top:1px solid var(--line);padding:28px 0}.number{font:clamp(1.65rem,5vw,3.4rem)/1.2 ui-monospace,monospace;letter-spacing:-.045em;color:var(--accent);overflow-wrap:anywhere}code{overflow-wrap:anywhere;font-size:.9em}.fig{border:1px solid var(--line);padding:16px}.fig svg{width:100%;height:auto;display:block}.stats{display:flex;gap:24px;flex-wrap:wrap}.stats strong{display:block;font-size:1.3rem}.boundary{padding:12px 18px;border-left:3px solid var(--accent);background:rgba(23,104,93,.06)}footer{border-top:1px solid var(--line);font-size:.85rem}footer a{margin-right:12px}@media(max-width:700px){.hero{grid-template-columns:1fr}.grid{grid-template-columns:1fr}header .lang{margin-left:0}}@media(prefers-color-scheme:dark){:root{--paper:#172125;--ink:#edf2ef;--muted:#b0c0bf;--line:#394d4d;--accent:#8fd9c4}}'''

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
    return vs

def diagram(label):
    # Floats are for pixels only, after the exact rational geometry check.
    vs=polygon(); pts=' '.join(f'{75+240*float(x):.3f},{200-240*float(y):.3f}' for x,y in vs)
    return f'<figure class="fig"><svg viewBox="0 0 300 240" role="img" aria-label="{escape(label)}"><path d="M20 200H280 M75 220V20" stroke="currentColor" opacity=".3" fill="none"/><polygon points="{pts}" fill="#17685d" fill-opacity=".14" stroke="currentColor" stroke-width="1.8"/><path d="M25 225H265" stroke="currentColor" stroke-width="1.2"/><text x="145" y="237" text-anchor="middle" font-size="9" fill="currentColor">unit length</text></svg><figcaption><small>{escape(label)}</small></figcaption></figure>'

def page(lang, path, title, body):
    t=TEXT[lang]; alt='zh' if lang=='en' else 'en'; suffix=path[len(lang)+1:]; canonical=f'{ORIGIN}/{path}'; other=f'/{alt}/{suffix}'
    nav=''.join(f'<a href="/{lang}/#{key}">{escape(label)}</a>' for key,label in zip(('method','cases','science','evidence'),t['nav']))
    return f'''<!doctype html><html lang="{t['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{escape(t['intro'],quote=True)}"><title>{escape(title)} | AGPM</title><link rel="canonical" href="{canonical}"><link rel="alternate" hreflang="{TEXT[alt]['lang']}" href="{ORIGIN}{other}"><link rel="alternate" hreflang="{t['lang']}" href="{canonical}"><link rel="stylesheet" href="/assets/style.css"></head><body><header><a href="/{lang}/"><strong>AGPM</strong></a><nav>{nav}</nav><a class="lang" href="{other}">{'繁體中文' if lang=='en' else 'English'}</a></header><main>{body}</main><footer><p><a href="https://evemisslab.com/">{t['lab']}</a><a href="https://amral.evemisslab.com/">{t['sister']}</a></p><p>{t['pending']}</p></footer></body></html>'''

def write(path, data):
    target=DIST/path; target.parent.mkdir(parents=True,exist_ok=True); target.write_text(data,encoding='utf-8',newline='\n')

def build():
    polygon()
    if DIST.exists(): shutil.rmtree(DIST)
    write('assets/style.css',CSS)
    write('data/cases.json',json.dumps({'schema':'agpm-site-case-v1','cases':[CASE]},ensure_ascii=False,indent=2)+'\n')
    write('index.html',f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AGPM</title><link rel="canonical" href="{ORIGIN}/"><link rel="alternate" hreflang="en" href="{ORIGIN}/en/"><link rel="alternate" hreflang="zh-Hant" href="{ORIGIN}/zh/"><link rel="stylesheet" href="/assets/style.css"><body><main><p class="eyebrow">EveMissLab</p><h1>AGPM</h1><p>Algebraic-Geometric Proof Methodology · 幾何代數證明方法論</p><p><a href="/en/">English →</a></p><p><a href="/zh/">繁體中文 →</a></p></main></body></html>')
    for lang,t in TEXT.items():
        steps=''.join(f'<div class="tile"><h3>{a}</h3><p>{b}</p></div>' for a,b in t['steps']); science=''.join(f'<div class="tile">{a}</div>' for a in t['science_items'])
        stats=f'<div class="stats"><div><strong>{CASE["leaves"]:,}</strong>{t["leaf"]}</div><div><strong>{CASE["lean_modules"]}/{CASE["lean_modules"]}</strong>{t["modules"]}</div></div>'
        sources=f'<p><a href="{SOURCE}">AGPM Moser W0–W20</a> · <a href="{M28}">AGPM M1–M28</a> · <a href="{CASE["literature_url"]}">Keller / arXiv:2609.21968</a> · <a href="/data/cases.json">JSON</a></p><p>{t["source_note"]}</p>'
        case=f'<p>{t["result"]}</p><div class="number">{CASE["area_display"]}</div>{stats}<p class="boundary">{t["evidence"]}</p>'
        home=f'<div class="hero"><div><p class="eyebrow">{t["eyebrow"]}</p><h1>{t["title"]}</h1><h2>{t["subtitle"]}</h2><p>{t["intro"]}</p><p><a href="#{"method"}">{t["method"]} ↓</a></p></div>{diagram(t["geometry"])}</div><section id="method"><h2>{t["method"]}</h2><div class="grid">{steps}</div><p class="boundary">{t["milestone"]}</p></section><section id="cases"><h2>{t["cases"]}</h2>{case}<p><a href="/{lang}/cases/moser/">{t["details"]} →</a></p><p>{t["next_case"]}</p></section><section id="science"><h2>{t["science"]}</h2><p>{t["science_intro"]}</p><div class="grid">{science}</div><p class="boundary">{t["science_boundary"]}</p></section><section id="evidence"><h2>{t["sources"]}</h2>{sources}</section>'
        write(f'{lang}/index.html',page(lang,f'{lang}/',t['subtitle'],home))
        details=f'<p><a href="/{lang}/">← {t["home"]}</a></p><h1>{t["case_title"]}</h1>{case}{diagram(t["geometry"])}<section><h2>{t["exact"]}</h2><p><code>{CASE["area_exact"]}</code></p><p>σ = <code>{", ".join(CASE["sigmas"])}</code></p><p>h = <code>{", ".join(CASE["offsets"])}</code></p><p>SHA-256 (gzip): <code>{CASE["gzip_sha256"]}</code></p><p>Open Problem 6.7: t* &gt; 6.85° — certificate package <code>{PIN[:7]}</code>, released after the independent replay.</p></section><section><h2>{t["references"]}</h2>{sources}</section>'
        write(f'{lang}/cases/moser/index.html',page(lang,f'{lang}/cases/moser/',t['case_title'],details))
    urls=['/','/en/','/zh/','/en/cases/moser/','/zh/cases/moser/']
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{ORIGIN}{p}</loc></url>' for p in urls)+'</urlset>\n')
    write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+ORIGIN+'/sitemap.xml\n')
    write('llms.txt','# AGPM\n\nResearch methodology; finite certificate checks do not constitute full source theorem formalization.\n\n- [English](/en/)\n- [Traditional Chinese](/zh/)\n- [Moser case](/en/cases/moser/)\n- [Case data](/data/cases.json)\n')
    write('_headers','/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n  Content-Security-Policy: default-src \'self\'; style-src \'self\'; img-src \'self\'; object-src \'none\'; frame-ancestors \'none\'; base-uri \'self\'\n')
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
            path,_,fragment=link.partition('#'); target=DIST/path.lstrip('/') if path else f
            if target.is_dir(): target=target/'index.html'
            if not target.is_file() or (fragment and (target not in parsed or fragment not in parsed[target].ids)): raise ValueError(f'Broken link {f}: {link}')
    print(f'PASS: exact polygon area, {len(parsed)} HTML pages, internal links and anchors')

if __name__=='__main__': build()
