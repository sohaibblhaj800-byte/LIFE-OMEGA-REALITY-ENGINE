# Changelog
## Unreleased
- Merged PR #1: enforce integer-only simulation ticks in scheduling, clock advancement, and wait actions.
- Added regression coverage proving float/boolean tick inputs are rejected without mutating simulation state.
- Corrected an HTML-escaped comparison operator that prevented Python module import in CI.
- GitHub Actions passed on the PR merge test run: 18 tests, Python 3.11.18, commit tested via PR merge ref `2551a5d65dc96011e19c9bb2a4c37890d54d1545`.
- Created the private LIFE-OMEGA-REALITY-ENGINE repository.
- Added initial project map and engineering status.
- Recorded the distinction between design specifications and implemented engine code.
- R24 source exists locally but has not been transferred.
- R21–R23 source files were not found in the active runtime and are not falsely reconstructed.
