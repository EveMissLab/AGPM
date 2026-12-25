# AGPM — Algebraic-Geometric Proof Methodology

幾何代數證明方法論 · by Neo.K（許筌崴）, [EveMissLab](https://evemisslab.com/) · website: <https://agpm.evemisslab.com/> (launching)

AGPM is a research framework for translating mathematical statements into geometric and algebraic constraints, producing replayable certificates, and composing proof obligations across domains. Everything here is exact (rational arithmetic, `Fraction`) and checked by independent checkers.

## What is in this repository

| Folder | What it is | Source line |
|---|---|---|
| [`methodology/`](methodology/) | The methodology, milestones M0–M28: proof domains, symbolic bridges, micro-cell intersections, adaptive hyperbox search, fiber quantifiers, CAD (cylindrical algebraic decomposition) stages, cross-domain proof graphs, obligation proof core, incremental recertification and a formal IR kernel bridge. | M28 |
| [`moser/`](moser/) | Application to Moser's worm problem (convex universal covers): exact finite placement, robust tubes, net exhaustion, Cayley-interval search (W0–W20), and the Kakeya-transfer research round KT-R01 with its cross-audits. | Moser KT-R01 |
| [`moser-record/`](moser-record/) | The Moser convex-cover certificate package: three exact certificates (best area 0.2456899954…), their pure-rational verifier, the Lean 4 export, and Open Problem 6.7 (t* > 6.85°). Audit status: [AUDIT.md](moser-record/AUDIT.md). | Moser sub-0.2457 record (`e9c5678`) |
| [`moser-q02452/`](moser-q02452/) | A Lean 4 proof, including the continuous reduction, that a quadrilateral of area 0.2452000020… is a convex universal cover. The reduction is adapted from Keller's Lean code; see its [README](moser-q02452/README.md) for scope and for lower claimed bounds. | Added 2026-12-25 |
| [`audits/`](audits/) | Independent audit reports and checker scripts. | — |
| [`site/`](site/) | Source of the website (static, Python standard library). `python build.py` builds it into `site/dist/`. | — |

Each folder is a complete snapshot of its line and runs on its own; `methodology/` and `moser/` share the M0–M12 base, so that part appears in both.

## Running the tests

```sh
cd methodology    # or: cd moser
python -m pytest -q tests
```

Python 3.10+; the core uses only the standard library. See each folder's own README for its replay and verification scripts.

## What is not here yet

- **Papers and manuscripts.** The papers are withheld until the second, independent verification is complete; some READMEs still list their titles.
- **Release archives (`.zip`).** The packaged releases duplicate the source and are not included.
- **Other application lines** are kept private for now.

See [PUBLIC_EDITION.md](PUBLIC_EDITION.md) for exactly how this public edition was derived.

## License

Author: Neo.K（許筌崴）. Copyright 2026 EveMissLab.

- **Code** — Python sources, tests, scripts, shell and PowerShell runners, Lean files and the website build: [Apache License 2.0](LICENSE).
- **Documentation, evidence and figures** — Markdown documents, JSON evidence and certificate records, text logs and images: [Creative Commons Attribution 4.0 International](LICENSE-CC-BY-4.0).

When you reuse AGPM results, please cite Neo.K（許筌崴）, "AGPM — Algebraic-Geometric Proof Methodology", EveMissLab, 2026, with a link to this repository ([CITATION.cff](CITATION.cff)).
