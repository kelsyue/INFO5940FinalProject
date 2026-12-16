# Proposed NFR-02 targeted-revision workload amendment

**Review status:** The user approved this design amendment and numbered implementation plan at 2026-12-16T06:32:13Z, with changes limited to benchmark scripts, fixtures, tests and documents, and a stop after step 4 for code review. This proposal preserves the separate original NFR-02 cheaper-workload record; only the alternative targeted workload is approved for implementation. The original cheaper-revision workload remains **blocked and not passed**. No benchmark has been scored under this proposal.

## Why a separate workload is proposed

The frozen D.C. catalog has 12 venues with a recorded admission of zero. The original ten D.C. revision cases ask for a cheaper same-count swap with a protected visit and a fixed food allowance. Under the current cost and revision rules those baselines have no paid admission to reduce. The existing preflight reports 30 feasible and 10 blocked. Do not change catalog prices or invent costs. Preserve the original fixture byte-for-byte and retain the earlier blocked result and its reason.

The alternative below tests a **different** targeted revision: an explicitly authorized optional removal. It exercises model interpretation, tool use, preservation of the protected visit and unaffected days, deterministic validation and preview publication. It does **not** establish that a cheaper swap works, and the relative difficulty versus a cheaper swap is unverified. The original cheaper workload remains blocked and not passed even if this proposed workload later passes.

## Proposed case set

Retain the other 30 scored cases, their ordering and the existing 10/10 D.C./NYC split for each operation. Replace the intent for the ten D.C. revision positions below with: “Use the constraints tool. Reduce day two from four visits to three. Optional removals are approved. Preserve the protected stop and all other dates.” Use the existing three-day baseline setup and catalog. Freeze each baseline and protected ID before the run; if regeneration differs from these observations, stop and review rather than silently changing expectations.

| Original case ID | Start | Pace | Budget cents | Protected venue ID | Structured preflight observed |
|---:|---|---|---:|---|---|
| 4 | 2027-01-08 | Relaxed | 9000 | fdr | 4 → 3 |
| 8 | 2027-01-09 | Balanced | 9100 | asia | 4 → 3 |
| 12 | 2027-01-10 | Packed | 9200 | asia | 4 → 3 |
| 16 | 2027-01-11 | Relaxed | 9300 | fdr | 4 → 3 |
| 20 | 2027-01-12 | Balanced | 9400 | asia | 4 → 3 |
| 24 | 2027-01-13 | Packed | 9500 | asia | 4 → 3 |
| 28 | 2027-01-14 | Relaxed | 9600 | fdr | 4 → 3 |
| 32 | 2027-01-15 | Balanced | 9700 | asia | 4 → 3 |
| 36 | 2027-01-16 | Packed | 9800 | asia | 4 → 3 |
| 40 | 2027-01-17 | Relaxed | 9900 | fdr | 4 → 3 |

The read-only structured check used current data and validation; it did not use Qwen or demonstrate timing. A scored hit must contain a successful model tool call, a changed valid day-two proposal with exactly three visits and the protected ID, and unchanged trip fields and days one and three. Reject pending, partial, fallback, fabricated, invalid or late results as misses. The original ten impossible cheaper requests remain separately documented and may be exercised as negative safety cases; they must never be represented as successful cheaper swaps or counted as substituted scored hits.

## Unchanged timing, security and scoring

Keep 20 generation and 20 revision attempts with at least **19/20 valid hits within 120 seconds separately for each operation**, a 150-second hard deadline, six tool attempts, 15 seconds per tool and one repair. Capture queue time, tool outcomes, repairs, failures and timing for each attempt; no silent retry or replacement. Preserve unscored warmups and separate source/outage observations. No new prices, catalog mutations, mocked model results or real user data. The existing additional cold/saturation and two-second lookup obligations remain open unless actually measured.

Original fixture SHA-256: `8c5bffb0fc5d9fb839dde4b40f092d9cb75095d833f559e0c196cae64a7cdf4b`; D.C. catalog SHA-256: `76100120e5bd354e7c35b4766286492136d7c95c41e91ad49156aed7f5a8bfae`. Verify again before any run. Any result must identify the amended workload and remain separate from the blocked original.


## Post-failure preference workload amendment — 2026-12-16T07:06:29Z

Approved after the targeted-v2 live run failed: generation 0/20, revision 0/20. Preserve that run and its criteria unchanged. A separately identified targeted-v3 removes the artificial tool instruction and successful-tool requirement only for generation preference cases; require actual local-model interpretation, correct validated preference, unchanged protected fields, an effective reviewable proposal, and no fallback. Revision expectations, successful-tool requirement, frozen fixture, catalog and 19/20 within 120 seconds for each operation and 150-second hard limit stay unchanged. The original cheaper workload remains blocked and not passed. Whether the routing change addresses revision tool-call misses is undetermined. No new live run is approved by this design decision.

## Current result clarification

The opening status and “No benchmark has been scored” statement describe the proposal before the subsequent run. The separately identified targeted-v2 live run later completed and failed generation 0/20 and revision 0/20; its complete case record is `../../build-and-test/nfr02-targeted-v2-live-20261216.md`. Targeted-v3 was designed and implemented after that failure; its live run passed generation 20/20 and failed revision 0/20, with the full record at `../../build-and-test/nfr02-targeted-v3-live-20261216.md`. The original cheaper workload remains independently blocked and not passed. Neither amendment establishes an overall NFR-02 pass.
