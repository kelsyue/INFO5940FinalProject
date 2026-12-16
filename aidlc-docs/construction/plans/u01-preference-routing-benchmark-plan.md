# U01 preference benchmark and revision routing correction

Approved 2026-12-16T07:06:29Z with the conditions recorded in audit.md. The user approved the presented non-UI generated code for Build and Test and authorized the targeted-v3 live run at 2026-12-16T15:54:02Z. Final revised Build and Test approval remains pending.

1. [x] Amend the preference workload design after preserving the failed targeted-v2 score and unchanged limits.
2. [x] Update both revision intent checks in `src/backend/orchestration/planning.py`; retain grounded additions including “I want to visit the Met.”
3. [x] Add separately identified targeted-v3 generation scoring in `scripts/benchmark.py`, preserving original and targeted-v2 historical behavior and frozen inputs.
4. [x] Update backend routing and benchmark tests for protected inputs, reviewable proposals, no fallback, explicit removals and grounded additions.
5. [x] Update performance instructions and summaries to distinguish versions and the unresolved revision miss cause. Run focused tests; do not run the benchmark. Present the diff for separate code review.
