# How this public edition was derived

This repository is a public edition derived from EveMissLab's private AGPM research repository. It has its own history; commit identifiers in the documents refer to the private repository.

## Selection

| Folder | Snapshot of | Commit |
|---|---|---|
| `methodology/` | branch `feat/agpm-m28-formal-kernel-bridge` | `836d9ddc2db20120510aa6589c830686ccab7d99` |
| `moser/` | branch `feat/agpm-moser-kt-r01-kakeya-transfer` | `3e0255dfdddf3a339442e392b9c2769964fa242d` |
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
