AGPM-M27 complete UTF-8 source package (2026-11-18)
- Canonical manuscript: M27_DELTA_ONLY/paper/AGPM_M27_增量證明維護依賴差分與跨版本證書再認證_正式UTF8.md
- Parent: M26 dd59a03e62b0abeef12d71e389a4c4b92a2e69c4
- New tests: 363; Windows expected M0-M27 total: 4,176
- Full clean verification: M27_DELTA_ONLY/scripts/run_local_validation.ps1 -RepoRoot <M27 worktree> -FullHistory
- Never reuse historical PASS records as trusted persistent cache.
- Research guards: RH=false GRH=false BSD=false LEAN=false GENERAL_CAD=false
