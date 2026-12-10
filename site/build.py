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
# The record's certificate package (private commit PIN) is public in moser-record/ since the 2026-12-10 independent audit.
PIN = 'e9c5678265acd251a912361f12dc3c1dcef55882'
SOURCE = f'{REPO}/tree/main/moser'
M28 = f'{REPO}/tree/main/methodology'
RECORD = f'{REPO}/tree/main/moser-record'
AUDIT = f'{REPO}/tree/main/audits/2026-12-10'
CASE = dict(id='moser-convex-cover', source_commit=PIN, source_url=SOURCE,
            area_exact='291423475880985388473079503/1186143031396262074713588712',
            area_display='0.245689995361…', literature_reference='0.2463322372…',
            literature_url='https://arxiv.org/abs/2609.21968',
            leaves=31480, nodes=62959, matrices=526, lean_modules=281,
            finite_certificate_status='INDEPENDENTLY_REPLAYED',
            independent_full_replay='DONE_2026-12-10: supplied verifier, independent checker on all 31480 leaves, Lean 4.36.0 zero-trust rebuild of 281 modules (byte-identical)',
            audit_verdict='CONDITIONAL_PASS',
            continuous_geometry_bridge='KELLER_SECTION_4; FORMALIZED_IN_LEAN_BY_KELLER_ONLY_FOR_HIS_OWN_QUADRILATERAL',
            manuscript_status='NOT_RELEASED', certificate_package='RELEASED',
            certificate_package_url=RECORD, audit_url=AUDIT,
            open_problem_6_7='t* >= 6.8518 deg (claim: t* > 6.85 deg); audit PASS',
            other_certificates=[dict(name='K4-09992x', area_display='0.245938263274…', leaves=11164, lean_modules=158, audit_verdict='CONDITIONAL_PASS'),
                                dict(name='K4-09996x', area_display='0.246135210824…', leaves=7600, lean_modules=113, audit_verdict='CONDITIONAL_PASS')],
            sigmas=['-198/17','-1','21/47','41/62'], offsets=['0','0','9653/18527','6156/13819'],
            certificate_file='cert_hyb50_024569_k45.json.gz',
            certificate_gz_sha256='4e388c482e1f0d2709211b6eedee6d30660ba1e5871353648576480c7b0fab2a',
            certificate_json_sha256='68f8f60a7932c7f460ee9190c9d2452f47f7e6cf192f2b987686367528f46e15')

DEMOS_JSON = ROOT.parent / 'demos' / 'demo_output.json'
DEMOS_URL = f'{REPO}/tree/main/demos'
# Traditional Chinese for the demo titles, statements and scope lines; the exact outputs stay as produced.
DEMO_ZH = {
 'm15_sqrt2': ('M15 精確 Sturm 判定：x² − 2 = 0 在 [0, 2] 中有根', '存在實數 x，0 ≤ x ≤ 2 且 x² − 2 = 0。', '單一變數、有理係數多項式、區間上的單一量詞。不是多變數量詞消去，也不是 Lean／Coq 形式證明。'),
 'm13_farkas': ('M13 Farkas 證書：多面體永遠映不進目標集合', '半平面 x₁ ≥ 1 中沒有任何點會被線性映射 (x₁, x₂) ↦ x₁ 送進目標 y ≤ 0（兩段映射 x₁ ↦ 2x₁ 亦同）。證書是一組非負乘數，把不等式組合成「0 ≤ 負數」。', '只處理有理線性不等式與有理線性映射。乘數隨 fixture 提供，producer 不搜尋乘數。不是一般幾何定理證明器。'),
 'm0_pi_annulus': ('M0／M1 有證書的 π 區間與方格對環形的分類', '用 Machin 公式（12 項）得到 π 的精確有理區間，再把方格對環形 π ≤ |p| < 2π 分類：[4,5)×[0,1) 完全在內（FULL），[0,1)×[0,1) 完全在洞裡（EMPTY），[3,4)×[0,1) 跨過圓 |p| = π，答案是 UNKNOWN。', '受限的公式語言（座標帶、有理仿射不等式、π 環形、AND／OR／NOT）作用在有理方格上。超出範圍或規則判不出時答 UNKNOWN，UNKNOWN 不證明任何事。'),
 'm8_fourier_motzkin': ('M8 精確 Fourier–Motzkin：消去一個實變數', '基底方格 B = [1,2)×[1,2)。(1) ALL_SOME：對 B 中每個 x，都存在 y ∈ [0,2) 使 x₁ − 1 ≤ y < x₁ − 1/2。(2) NO_PAIR：B 中沒有任何 x 與 y ∈ [0,2) 同時滿足 y ≥ x₁ − 1、y ≥ 2 − x₁、y < 1/2。', '一個連續實變數、半開有理區間、有理仿射約束、2 到 5 維的半開有理基底方格。沒有非線性消去，沒有無界纖維，不是一般量詞消去；有界的證明搜尋收不攏時答 UNKNOWN。'),
 'w16_paths': ('Moser W14+W15+W16：1,089 條格點路徑的精確分類', '在一個刻意粗糙的示範模型中：長度 1 的曲線從 (0,0) 出發，在弧長 1/2 與 1 取樣，樣本取整到格點 (1/4)ℤ²。W3 字典的 1,089 條格點路徑中，412 條不可能出現（364 條由兩兩距離排除，48 條由精確二次極小值排除），677 條可以出現，每條都附 1/128 格上的明確有理樣本。這不是 Moser 常數的進展。', '刻意粗糙的示範模型（格距 1/4、兩個樣本），不涉及面積。677 個見證中有 160 個用到取整方格的邊界點，所以分類只在集合值（閉）取整下完備。'),
 'fbe_exclusion': ('Moser FBE-R02：一條單位蟲放不進一個給定多邊形', '這條總長恰為 1 的四段折線，在任何旋轉、鏡射與平移下都放不進這個給定的 9 頂點凸多邊形。每個角度區間，證書指定三條多邊形邊與三個蟲頂點，其正 Farkas 組合抵消平移，剩下一個在整個區間上嚴格為正的 Cayley 角參數二次式。', '一條曲線、一個多邊形。這個多邊形只當作給定的多邊形，不宣稱任何普適覆蓋、Moser 常數或最佳性。不使用 FBE-R00（它的檢查器沒通過審稿）。'),
}

TEXT = {
'en': dict(lang='en', nav=['Method','Case studies','Demonstrations','Scientific computing','Evidence'],
 eyebrow='EveMissLab / Research methods', title='A geometry of proof.',
 subtitle='Algebraic-Geometric Proof Methodology (AGPM)',
 intro='A research framework for translating mathematical statements into geometric and algebraic constraints, producing replayable certificates, and composing proof obligations across domains.',
 method='The methodology', steps=[('Represent','Domains, constraints, quantifiers and projections.'),('Compute','Exact arithmetic, specialized solvers and search.'),('Certify','Finite witnesses, coverage and re-verifying checkers; anything outside the language returns UNKNOWN.'),('Compose','Cross-domain proof graphs, assumption ledgers, incremental recertification and formal IR.')],
 milestone='Methodology development: M0–M28. M28 exposes native mathematical obligations as explicit premises; source-level formal soundness is not yet general.',
 cases='Flagship case / Moser’s worm problem', result='Candidate improved convex universal-cover upper bound',
 evidence='Independently replayed on 2026-12-10 in three ways, all of which pass: the supplied verifier; an independent checker that rechecked all 31,480 leaves; and a zero-trust Lean 4 rebuild of 281/281 modules, byte-identical to the authors’ tree. Verdict: conditional pass. The step from the finite certificate to every unit arc is Keller’s §4. Keller formalized it in Lean only for his own quadrilateral, so for HYB50 it is not yet formalized, and his preprint is not yet peer reviewed. The problem is not solved.',
 details='Read case record', next_case='Universal covering problems and other mathematical cases — future registrations; no new claim.',
 science='From mathematics to scientific computation', science_intro='Research direction: add dimensional types, physical laws, calibration, uncertainty and validated coupling to the geometric state-space representation. Existing simulation engines may serve as specialized operators.',
 science_items=['Physics and materials','Atomic and molecular systems','Chemical and biological modeling','Multiscale digital twins'],
 science_boundary='Research roadmap, not an implemented universal simulator. A mathematical certificate for a model is not experimental validation of the model.',
 sources='Evidence and reproducibility', source_note='The methodology (M0–M28), the Moser search line (W0–W20), this record’s certificate package and the independent audit are all public. The manuscript is not yet released. Code is under Apache-2.0; documents and evidence are under CC BY 4.0.',
 home='Home', case_title='Moser’s worm problem', exact='Exact rational area', geometry='HYB50: exact rational polygon; drawing is illustrative',
 demos='Demonstrations you can run', demos_intro='Six small results that passed the 2026-12-10 independent audit. Each one runs the repository’s own producer and checker, then a negative control: a false statement or a tampered certificate that the checker must reject. All six run in about three seconds with the Python standard library.', demos_cmd='From a clone of the repository:', demos_all='Open all demonstrations', checker='Checker', negative='Negative control', scope='Scope:', demos_title='Demonstrations',
 leaf='Proof leaves', modules='Lean modules', package='Certificate package', audit='Independent audit (2026-12-10)', conditional='conditional pass',
 op67='t* ≥ 6.8518° (claimed t* > 6.85°): exact rational containment plus a 44-leaf Lean proof; audit pass.', references='Source materials', status='Evidence status',
 sister='AMRAL — autonomous mathematical research archive', lab='EveMissLab', pending='Methodology, Moser search line and record certificates public · independently audited 2026-12-10 · manuscript in preparation'),
'zh': dict(lang='zh-Hant', nav=['方法論','實戰案例','示範','科學計算','證據'],
 eyebrow='EveMissLab / 研究方法論', title='讓證明成為可計算的幾何。',
 subtitle='AGPM｜幾何代數證明方法論',
 intro='將數學命題轉換為幾何與代數約束、建立可重播證書，並跨領域組合證明責任的研究框架。',
 method='方法論', steps=[('表徵','條件域、約束、量詞與投影。'),('計算','精確運算、專用求解器與搜尋。'),('認證','有限見證、覆蓋與再驗證檢查器；超出語言範圍的命題回傳 UNKNOWN。'),('組合','跨域證明圖、假設帳本、增量再認證與形式化中介表示。')],
 milestone='方法論已發展至 M0–M28。M28 將原生數學義務保留為明示前提，尚未建立一般性的來源數學語義可靠性。',
 cases='旗艦案例／Moser 蟲問題', result='凸普適覆蓋的候選改進上界',
 evidence='2026-12-10 已完成獨立重播，三種方式全部通過：受審驗證器；逐葉重驗全部 31,480 葉的獨立檢查器；以及 Lean 4 零信任重建，281/281 模組，與作者的樹逐位元相同。裁決：有條件通過。從有限證書推到「每條單位弧都放得進」這一步，依據的是 Keller 第 4 節。Keller 只為他自己的四邊形在 Lean 中形式化了這一步，HYB50 尚未形式化；他的預印本也還沒經過同儕審查。蟲問題並未被完整解決。',
 details='查看案例紀錄', next_case='萬有覆蓋及其他數學問題：後續依證據登錄，尚無新結論。',
 science='從數學走向科學計算', science_intro='研究方向：將量綱型別、物理定律、校準、不確定性與經驗驗證的跨域耦合，加入幾何狀態空間。現有模擬引擎可作為專用計算算子。',
 science_items=['物理與材料科學','原子及分子系統','化學與生物建模','多尺度數位孿生'],
 science_boundary='研究願景，並非已完成的通用模擬器。數學證書可驗證模型內的命題，不能取代模型與現實之間的實驗驗證。',
 sources='證據與可重現性', source_note='方法論（M0–M28）、Moser 搜尋線（W0–W20）、本紀錄的證書包與獨立審稿報告皆已公開；正式論文尚未發布。程式碼採 Apache-2.0，文件與證據採 CC BY 4.0。',
 home='首頁', case_title='Moser 蟲問題', exact='精確有理面積', geometry='HYB50 精確有理四邊形；圖形僅供展示',
 demos='可以自己跑的示範', demos_intro='六個通過 2026-12-10 獨立審稿的小結果。每一個都執行 repo 自己的 producer 與 checker，再跑一個反例對照：錯誤的命題或被竄改的證書，檢查器必須拒絕。全部只用 Python 標準函式庫，約三秒跑完。', demos_cmd='在 repo 的 clone 裡執行：', demos_all='查看全部示範', checker='檢查器', negative='反例對照', scope='適用範圍：', demos_title='示範',
 leaf='證書葉片', modules='Lean 模組', package='證書包', audit='獨立審稿報告（2026-12-10）', conditional='有條件通過',
 op67='t* ≥ 6.8518°（宣稱 t* > 6.85°）：精確有理數包含關係加 44 葉 Lean 證明；審稿通過。', references='來源資料', status='證據狀態',
 sister='AMRAL｜AI 自主數學研究封存庫', lab='EveMissLab', pending='方法論、Moser 搜尋線與紀錄證書已公開 · 2026-12-10 獨立審稿 · 論文準備中')}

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

/* demonstrations */
.demo{border-top:1px solid var(--rule);padding:1.5rem 0 .5rem}
.demo h3{font-family:var(--display);font-stretch:85%;font-weight:800;font-size:1.375rem;margin:0 0 .35rem}
html[lang="zh-Hant"] .demo h3{font-family:"Noto Sans TC",var(--display);font-stretch:100%}
.demo .formula{font-family:var(--mono);font-size:1rem;margin:0 0 .75rem;color:var(--tone)}
.demo p{max-width:46rem}
.demo .boundary{margin-top:1rem}
.demo pre,.cmd{font-family:var(--mono);font-size:.8125rem;background:var(--paper-raised);border:1px solid var(--hair);padding:.6rem .8rem;overflow-x:auto;margin:.75rem 0 0}
.demo-list{list-style:none;margin:0;padding:0;border-top:1px solid var(--rule)}
.demo-list li{padding:.75rem 0;border-bottom:1px solid var(--hair);display:grid;gap:.2rem}
.demo-list a{font-family:var(--display);font-stretch:85%;font-weight:700;font-size:1.0625rem}
html[lang="zh-Hant"] .demo-list a{font-family:"Noto Sans TC",var(--display);font-stretch:100%}
.demo-list code{color:var(--ink-3)}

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
    nav=''.join(f'<a href="/{lang}/#{key}">{escape(label)}</a>' for key,label in zip(('method','cases','demos','science','evidence'),t['nav']))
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


def load_demos():
    d = json.loads(DEMOS_JSON.read_text(encoding='utf-8'))
    if not d.get('all_ok') or set(x['name'] for x in d['demos']) != set(DEMO_ZH):
        raise ValueError('demo_output.json: not all demos passed, or names differ from DEMO_ZH')
    return d


def demo_text(lang, x):
    if lang == 'zh':
        return DEMO_ZH[x['name']]
    return x['title'], x['statement'], x['scope']


def demo_article(lang, t, x):
    title, statement, scope = demo_text(lang, x)
    kv = ''.join(f'<div><dt>{escape(k.replace("_", " "))}</dt><dd>{escape(v)}</dd></div>' for k, v in list(x['key_values'].items())[:6])
    neg = ''.join(f'<div><dt>{t["negative"]}</dt><dd>{escape(n["description"])} → {escape(n["observed"])}{(" [" + escape(n["detail"]) + "]") if n["detail"] else ""}</dd></div>' for n in x['negative_controls'])
    return (f'<article class="demo" id="{x["name"]}"><p class="label">{escape(x["milestone"])}</p><h3>{escape(title)}</h3>'
            f'<p class="formula">{escape(x["formula"])}</p><p>{escape(statement)}</p>'
            f'<dl class="kv">{kv}<div><dt>{t["checker"]}</dt><dd>{escape(x["verdict"])}</dd></div>{neg}</dl>'
            f'<p class="boundary"><strong>{t["scope"]}</strong> {escape(scope)}</p>'
            f'<pre>{escape(x["command"])}</pre></article>')


def write(path, data):
    target=DIST/path; target.parent.mkdir(parents=True,exist_ok=True); target.write_text(data,encoding='utf-8',newline='\n')


def build():
    polygon()
    if DIST.exists(): shutil.rmtree(DIST)
    write('assets/style.css',CSS)
    write('data/cases.json',json.dumps({'schema':'agpm-site-case-v1','cases':[CASE]},ensure_ascii=False,indent=2)+'\n')
    write('index.html',f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AGPM</title><link rel="canonical" href="{ORIGIN}/"><link rel="alternate" hreflang="en" href="{ORIGIN}/en/"><link rel="alternate" hreflang="zh-Hant" href="{ORIGIN}/zh/">{head_links("en")}</head><body><main class="shell chooser"><p class="label">EveMissLab</p><h1>AGPM</h1><p>Algebraic-Geometric Proof Methodology · 幾何代數證明方法論</p><p class="langs"><a href="/en/">English</a><a href="/zh/" lang="zh-Hant">繁體中文</a></p></main></body></html>')
    caption = f'area <b>{CASE["area_display"]}</b>'
    global DEMOS
    DEMOS = load_demos()
    write('data/demos.json', json.dumps(DEMOS, ensure_ascii=False, indent=2) + '\n')
    for lang,t in TEXT.items():
        demo_list=''.join(f'<li><a href="/{lang}/demos/#{x["name"]}">{escape(demo_text(lang,x)[0])}</a><code>{escape(x["formula"])}</code></li>' for x in DEMOS['demos'])
        steps=''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a,b in t['steps']); science=''.join(f'<li>{a}</li>' for a in t['science_items'])
        stats=f'<div class="stats"><div><strong>{CASE["leaves"]:,}</strong>{t["leaf"]}</div><div><strong>{CASE["lean_modules"]}/{CASE["lean_modules"]}</strong>{t["modules"]}</div></div>'
        sources=f'<div class="sources"><p><a href="{RECORD}">{t["package"]}</a> · <a href="{AUDIT}">{t["audit"]}</a> · <a href="{SOURCE}">AGPM Moser W0–W20</a> · <a href="{M28}">AGPM M0–M28</a> · <a href="{CASE["literature_url"]}">Keller / arXiv:2609.21968</a> · <a href="/data/cases.json">JSON</a></p><p>{t["source_note"]}</p></div>'
        case=f'<div><p class="result">{t["result"]}</p><div class="number">{CASE["area_display"]}</div>{stats}</div><div><p class="boundary">{t["evidence"]}</p></div>'
        home=(f'<div class="hero"><div><p class="label">{t["eyebrow"]}</p><h1>{t["title"]}</h1><p class="sub">{t["subtitle"]}</p><p class="intro">{t["intro"]}</p></div>{diagram(t["geometry"], caption)}</div>'
              f'<section id="method"><div class="sec-head"><p class="label">AGPM M0–M28</p><h2>{t["method"]}</h2></div><ol class="steps">{steps}</ol><p class="boundary">{t["milestone"]}</p></section>'
              f'<section id="cases"><div class="sec-head"><p class="label">{t["case_title"]}</p><h2>{t["cases"]}</h2></div><div class="case">{case}</div>'
              f'<p><a class="more" href="/{lang}/cases/moser/">{t["details"]} →</a></p><p class="next">{t["next_case"]}</p></section>'
              f'<section id="demos"><div class="sec-head"><p class="label">{t["demos_title"]}</p><h2>{t["demos"]}</h2></div><p class="lede">{t["demos_intro"]}</p>'
              f'<ul class="demo-list">{demo_list}</ul><p><a class="more" href="/{lang}/demos/">{t["demos_all"]} →</a></p></section>'
              f'<section id="science"><div class="sec-head"><h2>{t["science"]}</h2></div><p class="lede">{t["science_intro"]}</p><ul class="items">{science}</ul><p class="boundary">{t["science_boundary"]}</p></section>'
              f'<section id="evidence"><div class="sec-head"><h2>{t["sources"]}</h2></div>{sources}</section>')
        write(f'{lang}/index.html',page(lang,f'{lang}/',t['subtitle'],home))
        demos_page=(f'<a class="back" href="/{lang}/">← {t["home"]}</a>'
                    f'<section><div class="sec-head"><p class="label">AGPM · {t["demos_title"]}</p><h1 class="wide">{t["demos"]}</h1></div><p class="lede">{t["demos_intro"]}</p>'
                    f'<p>{t["demos_cmd"]}</p><pre class="cmd">git clone {REPO}\ncd AGPM\npython demos/run_demos.py</pre>'
                    f'<p><a href="{DEMOS_URL}">demos/ · README</a> · <a href="{AUDIT}">{t["audit"]}</a></p></section>'
                    + ''.join(demo_article(lang, t, x) for x in DEMOS['demos']))
        write(f'{lang}/demos/index.html',page(lang,f'{lang}/demos/',t['demos_title'],demos_page))
        details=(f'<a class="back" href="/{lang}/">← {t["home"]}</a>'
                 f'<div class="hero"><div><p class="label">{t["cases"]}</p><h1 class="wide">{t["case_title"]}</h1><p class="sub">{t["result"]}</p><div class="number">{CASE["area_display"]}</div>{stats}</div>{diagram(t["geometry"], caption)}</div>'
                 f'<section><p class="boundary">{t["evidence"]}</p></section>'
                 f'<section><div class="sec-head"><h2>{t["exact"]}</h2></div><dl class="kv">'
                 f'<div><dt>area</dt><dd>{CASE["area_exact"]}</dd></div>'
                 f'<div><dt>σ</dt><dd>{", ".join(CASE["sigmas"])}</dd></div>'
                 f'<div><dt>h</dt><dd>{", ".join(CASE["offsets"])}</dd></div>'
                 f'<div><dt>SHA-256 (.json.gz)</dt><dd>{CASE["certificate_gz_sha256"]}</dd></div>'
                 f'<div><dt>SHA-256 (JSON)</dt><dd>{CASE["certificate_json_sha256"]}</dd></div>'
                 f'<div><dt>Open Problem 6.7</dt><dd>{t["op67"]}</dd></div>'
                 + ''.join(f'<div><dt>{c["name"]}</dt><dd>{c["area_display"]} · {c["leaves"]:,} {t["leaf"]} · {c["lean_modules"]} {t["modules"]} · {t["conditional"]}</dd></div>' for c in CASE['other_certificates']) +
                 f'</dl></section><section><div class="sec-head"><h2>{t["references"]}</h2></div>{sources}</section>')
        write(f'{lang}/cases/moser/index.html',page(lang,f'{lang}/cases/moser/',t['case_title'],details))
    urls=['/','/en/','/zh/','/en/cases/moser/','/zh/cases/moser/','/en/demos/','/zh/demos/']
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{ORIGIN}{p}</loc></url>' for p in urls)+'</urlset>\n')
    write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+ORIGIN+'/sitemap.xml\n')
    write('llms.txt','# AGPM\n\nResearch methodology; finite certificate checks do not constitute full source theorem formalization.\n\n- [English](/en/)\n- [Traditional Chinese](/zh/)\n- [Moser case](/en/cases/moser/)\n- [Demonstrations](/en/demos/)\n- [Case data](/data/cases.json)\n')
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
