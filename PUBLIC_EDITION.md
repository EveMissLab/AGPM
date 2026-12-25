# How this public edition was derived

This repository is a public edition derived from EveMissLab's private AGPM research repository. It has its own history; commit identifiers in the documents refer to the private repository.

## Selection

| Folder | Snapshot of | Commit |
|---|---|---|
| `methodology/` | branch `feat/agpm-m28-formal-kernel-bridge` | `836d9ddc2db20120510aa6589c830686ccab7d99` |
| `moser/` | branch `feat/agpm-moser-kt-r01-kakeya-transfer` | `3e0255dfdddf3a339442e392b9c2769964fa242d` |
| `moser-record/` | `research/moser_world_record_2026/` and `tests/test_moser_world_record_smoke.py` on branch `feat/agpm-moser-sub0246-world-record` | `e9c5678265acd251a912361f12dc3c1dcef55882` |
| `site/` | branch `feat/agpm-site`, then edited for the public links | `792f947c8f9a069bb621f23ba98c8bc7d79420b5` |

## Excluded

- every `paper/` directory and `AGPM_M21_PAPER_20261116.md` (papers wait for the second verification);
- every `.zip` release archive;
- compiled Python files.

## Changed

1. **Local workspace paths.** Absolute paths of the authors' local workspace in install and acceptance instructions are replaced by `<WORKSPACE>` (161 places in 50 files). Nothing else in those files changed.
2. **SHA-256 manifests.** Changing those files changes their digests. Where a manifest entry matched in the private repository and no longer did, its digest was updated; [PUBLIC_EDITION_MANIFEST_CHANGES.tsv](PUBLIC_EDITION_MANIFEST_CHANGES.tsv) lists all 26 old and new digests. Entries that were already out of date in the private repository (older milestone manifests that later milestones superseded) are left exactly as they were: the same 54 entries mismatch here as there.
3. **Website links** (`site/build.py`) point at this repository; the record's certificate commit is named but not linked.

Some documents still name the private repository by its former name; they describe where the work was done and are kept as written.

## Added after the 2026-12-10 independent audit

See [audits/2026-12-10/](audits/2026-12-10/README.md).

4. **`moser-record/`** was added once the independent replay was complete. The package files are byte-identical to the private commit and are pinned by the package's own `SHA256_MANIFEST.json`.
   - The smoke test moved to `moser-record/tests/`, and only its package-root line changed.
   - `AUDIT.md` was added next to the authors' README.
5. **M13–M28 release checks** had been broken by this derivation, and are now fixed:
   - The excluded papers were still listed in the 16 milestone manifests. Those entries are removed.
   - The 26 digests rewritten in step 2 had kept their old byte sizes. The sizes are now corrected.
   - Six scripts required a paper file on disk. The `verify_release.py` of M13, M18, M26 and M27 now skip that check when the paper is absent. M23's check, in `M23_DELTA_ONLY/scripts/validate_canonical_math.py`, is switched off. M22's `M22_DELTA_ONLY/scripts/validate_canonical_math.py` validates only the paper, so it now reports SKIPPED when the paper is absent. Each changed line is marked `# public edition: paper withheld`, and its manifest entry is updated.
   - Result: all 16 `verify_release.py` pass, and so do all 16 `run_local_validation.ps1` one-click runs. They were run on Windows; M28's run also builds its Lean files.
6. **Two bugs present in the private repository too** are fixed here:
   - the M15 `run_local_validation.ps1` would not parse (`${LASTEXITCODE}`);
   - `M28_DELTA_ONLY/tests/test_m28.py` read files without `encoding='utf-8'`, so it failed on non-UTF-8 Windows locales.
7. **Second round of fixes after the audit** (same day):
   - **FBE-R00 checker.** It now requires every snapped curve to have length 1 up to the snap rounding, using exact integer square-root bounds. Curves shrunk by 19/20 are rejected, and a regression test covers this. The shipped FBE-R00 to R04 evidence still regenerates byte for byte.
   - **Overclaiming wording.** [moser/AUDIT_NOTES.md](moser/AUDIT_NOTES.md) states what the evidence supports, round by round. The rounds' own documents are unchanged, because several are pinned by SHA-256 in their evidence ledgers. Both folder READMEs open with a public-edition note.
   - **Tests.** A `tests/conftest.py` in both folders drops the stray module-level loop helpers (`test`, `test_poly`, `test_rotation`) that pytest collected as broken tests; unittest never saw them. The two ADS integration tests that asserted a withheld paper or archive now accept the public edition. The pinned test files are not edited.
8. **Kept as is on purpose.** These record provenance in the private repository, which this repository cannot reproduce, so rewriting them would destroy what they record:
   - the cross-milestone upstream pins in M14, M16, M17 and M18, and `verify_parent --repo-root`, which needs the private commits' Git ancestry and the original paper bytes;
   - the parent gates of W13–W20.
9. **Stale-entry count.** The 54 stale entries in step 2 are the total for `methodology/` and `moser/` together; the audit counted 29 in `methodology/` alone.

## Added 2026-12-25

10. **`moser-q02452/`** is new work and is not a snapshot of the private repository. It contains Lean files adapted from Ethan Keller's `moser-worm-improved-bounds` (Apache-2.0); its README lists which. No existing file under `moser/` or `moser-record/` was changed.
