# Acceptance scenario evidence matrix — review pending

**Scope:** 78 scenarios: US-01–24 (72 original, with approved amendments) and US-25–26 (six discovery/routing). This is an evidence assessment; the subsequent team decision on the current implementation is recorded below. Scenario text is preserved from the [coverage map](../u01/code/coverage-map.md#original-story-criteria-with-current-amendments); the [stories and later amendments](../../inception/user-stories/stories.md) govern conflicts. [Requirement ownership](../../inception/application-design/unit-of-work-story-map.md) maps each story to requirements; US-25/26 are traced to their later amendments.

**Status rules:** Passed requires evidence of every stated clause in the applicable environment; Failed requires an observed violation of the scenario, not merely a prior unrelated failure; Partially Verified means one or more relevant clauses have evidence but the complete scenario is not established; Not Tested means no relevant execution evidence was located. An unverified clause is not a pass. A status does not substitute for team approval. A cited test is linked at its actual assertion/function and is supported by the [recorded final suite](build-and-test-summary.md#2026-12-16--revision-correction-build-and-test): 156 passed, 2 skipped, 53 frontend tests passed, on the documented working tree subsequently preserved in submission commit `28d0d4a`; no application/test/config/scripts/lock changes occur from that commit to current HEAD. Aggregate suite results do not prove every clause. Tests use synthetic/mocked conditions unless otherwise stated.

**Benchmark and manual context:** The [original NFR-02 preflight](build-and-test-summary.md#2026-12-16t064323z--loopback-rerun-and-original-benchmark-preflight) was blocked before scoring, [targeted-v2](nfr02-targeted-v2-live-20261216.md) failed 0/20 for each operation, [initial targeted-v3](nfr02-targeted-v3-live-20261216.md) failed revision 0/20, and [corrected targeted-v3](nfr02-targeted-v3-correction-live-20261216.md) passed 20/20 each. Amended results do not pass the original requirement. The [Chrome walkthrough](build-and-test-summary.md#corrected-chrome-walkthrough) and [viewport review](../u01/code/map-workspace-verification.md) are scoped observations, not exhaustive live acceptance. Qualified feed, fully documented fresh provisioning, native trust, physical restore and broader accessibility remain unverified; see the subsequent user-confirmed device update below.

**Additional targeted verification:** [20 isolated synthetic checks](acceptance-targeted-verification-20261216.md#targeted-case-results) passed after an initial collection error. They narrow the specified gaps below but do not establish every scenario clause. [Human/environment-dependent steps](acceptance-human-verification.md) remain open.

**Browser continuation:** [Isolated real-app observations](acceptance-playwright-run-20261216.md) include a General-mode origin mismatch and a model fallback; screenshot “System · Protected” reflects a synthetic audit/readiness adapter and does not verify production protection. Many requested scenarios remain untested by this limited run.

**Team decision, 2026-12-16:** The user stated that the team approved the latest Build and Test results as an accurate record and accepted the current implementation with its documented limitations, including failed and partially verified scenarios. This decision does not mean those scenarios passed or supply missing evidence; see the [audit](../../audit.md).

**Earlier second-Mac installation report (superseded in part by the subsequent launch confirmation):** The user reports unclear dependency, virtual-environment, PYTHONPATH and macOS setup instructions, an observed `ModuleNotFoundError` for `cryptography`, and confusion over requirements.txt versus requirements.lock. The exact environment, commands, cause, correction and retry outcome are not yet recorded; no scenario status changes or successful setup/native-trust claims follow. See the [audit](../../audit.md) and [correction plan](../plans/u01-second-mac-installation-correction-plan.md).

**Earlier installation-correction status (superseded in part by the subsequent launch confirmation):** The approved README Quick Start and dependency helper have been generated and checked on the original Mac in a disposable checkout; the initial sandbox registry failure and successful authorized retry are recorded in the [implementation review](../u01/code/installation-helper-review.md). The reported second-Mac error remains unverified as resolved, and no scenario status has changed. Implementation and results are awaiting review.

**Fresh-device update:** On 2026-12-16 the user confirmed testing the revised installation instructions on a separate Mac and successfully launching the app. This was not independently observed; exact revision, device/OS, prior setup state, individual security steps and browser trust were not reported. It strengthens device-launch evidence for US-22.1 and readiness context for US-23.1 without establishing their full criteria or changing statuses. See the [Build and Test record](build-and-test-summary.md#2026-12-16--user-confirmed-second-mac-installation-and-launch-review-pending).

**Current counts:** 2 Passed, 1 Failed, 73 Partially Verified, 2 Not Tested. These counts record evidence status, not a grade or acceptance decision.

## US-01

### US-01.1 — Failed

**Scenario:** Riley chooses General/DC, **when** completing the form, **then** no campus origin, Cornell login or Ithaca transport is required or added to the plan.

**Requirements:** [FR-01](../../inception/requirements/requirements.md#L40), [FR-02](../../inception/requirements/requirements.md#L41) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/frontend/state.test.ts:4](../../../tests/frontend/state.test.ts#L4) — General mode clears campus/boarding fields

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g1_mode_requires_campus_and_general_rejects_campus`: General references empty; no full browser journey.

**Observed mismatch:** In the isolated real-app browser journey, switching to General and generating D.C. without changing the initial origin left `Cornell University` in the review and stored trip. This conflicts with the scenario’s no-campus-origin-added clause. The later origin-selection refinement should be reviewed alongside this observed result; no product fix has been made. See [browser evidence](acceptance-playwright-run-20261216.md#scenario-observations).

### US-01.2 — Partially Verified

**Scenario:** Avery chooses Cornell/NYC, **when** continuing without an origin, **then** North/West/Central selection is required before Cornell planning proceeds.

**Requirements:** [FR-01](../../inception/requirements/requirements.md#L40), [FR-02](../../inception/requirements/requirements.md#L41) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/api/test_jobs.py:12](../../../tests/backend/api/test_jobs.py#L12) — Job boundary checks the separate travel-origin field and required budget/adults; it does not check campus selection

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g1_mode_requires_campus_and_general_rejects_campus`: all three campuses accepted and missing Cornell campus rejected at contract boundary; UI remains open.

**Gap:** Cornell campus selection and UI progression not demonstrated.

### US-01.3 — Partially Verified

**Scenario:** a populated Cornell form, **when** switching to General, **then** incompatible campus inputs are cleared or explicitly flagged for correction and cannot influence General output.

**Requirements:** [FR-01](../../inception/requirements/requirements.md#L40), [FR-02](../../inception/requirements/requirements.md#L41) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/frontend/state.test.ts:4](../../../tests/frontend/state.test.ts#L4) — Campus and boarding fields are cleared on General switch

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g1_mode_requires_campus_and_general_rejects_campus`: General rejects campus and returns no references; downstream plan still not fully verified.

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — General was selected in the test, but its default Cornell University starting location remained in review and stored data; campus field was null. Full switching behavior is not established.

**Gap:** Downstream generated General plan independence is not directly asserted.

## US-02

### US-02.1 — Partially Verified

**Scenario:** NYC/DC, one to five inclusive consecutive days, one to four adults, one to four supported interests and a supported pace, **when** submitting a $25–$300/person/day budget, **then** the request is accepted subject to other confirmed constraints.

**Requirements:** [FR-02](../../inception/requirements/requirements.md#L41), [FR-03](../../inception/requirements/requirements.md#L42) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/frontend/TripEditor.test.tsx:7](../../../tests/frontend/TripEditor.test.tsx#L7) — Compact settings validation and valid submission tested

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g1_contract_bounds`: boundary day, party and budget combinations accepted; full cross-product and UI remain open.

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — A one-day, one-adult, $75 D.C. General request generated four visits and reached review. This is one valid example, not the boundary matrix.

**Gap:** Full city/day/adult/interest/budget boundary cross-product not asserted.

### US-02.2 — Partially Verified

**Scenario:** a reversed date range, six days, zero/five adults, unsupported city or out-of-range budget, **when** submitting, **then** the app identifies the invalid field and does not silently coerce it into a different trip.

**Requirements:** [FR-02](../../inception/requirements/requirements.md#L41), [FR-03](../../inception/requirements/requirements.md#L42) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_inputs.py:7](../../../tests/backend/domain/test_inputs.py#L7) — DST and unknown must-see rejection tested

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g1_contract_bounds`: several invalid contract values rejected; field-level UI and date-range cases remain open.

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — A six-day input was blocked in the browser with “Enter 1–5 days”; other invalid cases remain.

**Gap:** Listed invalid values and field-level messages not all asserted.

### US-02.3 — Partially Verified

**Scenario:** a past, current or future valid date range, **when** planning, **then** past dates are labeled historical and every source is still checked for that requested date; historical mode cannot expose synthetic transit as real service.

**Requirements:** [FR-02](../../inception/requirements/requirements.md#L41), [FR-03](../../inception/requirements/requirements.md#L42) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_schedule.py:23](../../../tests/backend/domain/test_schedule.py#L23) — A past-date venue is not scheduled

**Gap:** Historical UI labeling and each requested-date source check unverified.

## US-03

### US-03.1 — Partially Verified

**Scenario:** a healthy model and “three relaxed days in DC focused on history and food”, **when** interpretation finishes, **then** the app shows typed candidate fields for DC, three days, relaxed pace and supported interest values, asking for missing dates/windows rather than inventing them.

**Requirements:** [FR-15](../../inception/requirements/requirements.md#L54), [FR-16](../../inception/requirements/requirements.md#L55) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/orchestration/test_planning.py:81](../../../tests/backend/orchestration/test_planning.py#L81) — A mocked relaxed pace proposal remains pending

**Gap:** Exact three-day history-and-food utterance, missing dates/windows and live interpretation unverified.

### US-03.2 — Partially Verified

**Scenario:** ambiguous dates or an unsupported destination, **when** interpretation cannot resolve a valid contract, **then** the app asks for confirmation/correction and does not silently choose a city or date.

**Requirements:** [FR-15](../../inception/requirements/requirements.md#L54), [FR-16](../../inception/requirements/requirements.md#L55) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/orchestration/test_planning.py:38](../../../tests/backend/orchestration/test_planning.py#L38) — Mocked attempt to change city falls back

**Gap:** Ambiguous dates and correction prompt are not fully asserted.

### US-03.3 — Partially Verified

**Scenario:** model-proposed venue IDs, fares or departures not supported by trusted tools, **when** validating the response, **then** those values cannot become confirmed itinerary facts and the structured form remains usable.

**Requirements:** [FR-15](../../inception/requirements/requirements.md#L54), [FR-16](../../inception/requirements/requirements.md#L55) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/orchestration/test_grounded_revision.py:39](../../../tests/backend/orchestration/test_grounded_revision.py#L39) — Ungrounded ID or missing tool call falls back

**Gap:** Untrusted fare/departure proposals and structured UI usability not fully covered.

## US-04

### US-04.1 — Partially Verified

**Scenario:** unknown intercity times, **when** generating the trip, **then** first/last-day scheduling waits for user-confirmed activity windows; intermediate days may use the disclosed 09:00–18:00 default.

**Requirements:** [FR-09](../../inception/requirements/requirements.md#L48), [FR-10](../../inception/requirements/requirements.md#L49) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_windows.py:7](../../../tests/backend/domain/test_windows.py#L7) — Missing windows yield None and intermediate default is 09:00–18:00

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — The review showed the user-visible 09:00–18:00 activity window; missing-window and intermediate-day behavior remain.

**Gap:** Actual user-confirmation UI and prevention of premature generation need observation.

### US-04.2 — Passed

**Scenario:** confirmed arrival at 12:00 and departure at 17:00, **when** applying default buffers, **then** timed sightseeing starts no earlier than 13:00 and finishes no later than 15:30; user increases narrow, never silently widen, the window.

**Requirements:** [FR-09](../../inception/requirements/requirements.md#L48), [FR-10](../../inception/requirements/requirements.md#L49) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_windows.py:7](../../../tests/backend/domain/test_windows.py#L7) — 12:00/17:00 anchors yield 13:00–15:30; increased arrival buffer narrows

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g1_increased_buffers_narrow_intersection` and `test_g_extra_scheduled_visits_honor_increased_buffers`: default and increased bounds and generated visit times checked; display is covered separately.

**Gap:** None for the specified boundary and buffer calculation. Displayed warnings are tracked separately under US-04.1/04.3 and US-11.3; the team decision on the current implementation is recorded above.

### US-04.3 — Partially Verified

**Scenario:** a one-day trip or incompatible first/last-day bounds, **when** evaluating windows, **then** the app uses their intersection and reports an empty window as infeasible/pending rather than scheduling outside it. User-confirmed windows remain user-provided, not a verified transport schedule.

**Requirements:** [FR-09](../../inception/requirements/requirements.md#L48), [FR-10](../../inception/requirements/requirements.md#L49) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_windows.py:7](../../../tests/backend/domain/test_windows.py#L7) — Window intersection and missing window are checked

**Gap:** Empty-window UI and user-provided provenance not established.

## US-05

### US-05.1 — Partially Verified

**Scenario:** a reviewed snapshot covering the requested dates, **when** viewing academic context, **then** event name, applicable dates, official URL and captured date are visible.

**Requirements:** [FR-04](../../inception/requirements/requirements.md#L43), [FR-19](../../inception/requirements/requirements.md#L58) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/sources/test_catalog.py:6](../../../tests/backend/sources/test_catalog.py#L6) — Cornell references include event data in a February fixture

**Gap:** Visible title, dates, source URL, capture and applicability not all asserted.

### US-05.2 — Not Tested

**Scenario:** a published no-classes event, **when** Jordan considers travel, **then** the app explains that individual work/research/exam commitments still need confirmation and never claims access to a personal course calendar.

**Requirements:** [FR-04](../../inception/requirements/requirements.md#L43), [FR-19](../../inception/requirements/requirements.md#L58) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/sources/test_catalog.py:6](../../../tests/backend/sources/test_catalog.py#L6) — Related evidence only: Cornell event response exists; the specified behavior has no identified execution.

**Gap:** No assertion for individual-commitment caveat or personal-calendar access.

### US-05.3 — Partially Verified

**Scenario:** missing/out-of-coverage records, **when** context is requested, **then** the result is unknown with an official source link; the model cannot extrapolate a break from a different year.

**Requirements:** [FR-04](../../inception/requirements/requirements.md#L43), [FR-19](../../inception/requirements/requirements.md#L58) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/sources/test_catalog.py:6](../../../tests/backend/sources/test_catalog.py#L6) — A fixture has Cornell event data

**Gap:** Out-of-range unknown, official link and non-extrapolation not asserted.

## US-06

### US-06.1 — Partially Verified

**Scenario:** Cornell/NYC, **when** opening transport options, **then** OurBus and C2C official pages and ITH airline/airport reference pages show source details and reference-link status, with unknown date-specific fares, flights and seats.

**Requirements:** [FR-05](../../inception/requirements/requirements.md#L44), [FR-19](../../inception/requirements/requirements.md#L58), [FR-21](../../inception/requirements/requirements.md#L60) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/api/test_lookups.py:4](../../../tests/backend/api/test_lookups.py#L4) — Transport-options endpoint returns success for Cornell/NYC

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g3_reference_mode_and_known_providers`: bundled NYC references include the named providers with HTTPS, checked dates and reference-link status; visible UI and fare/seat statements remain open.

**Gap:** All specified providers, source labels and unavailable fare/seat details not asserted.

### US-06.2 — Not Tested

**Scenario:** “book a seat” or “cheapest flight right now”, **when** the request is evaluated, **then** the app explains the unsupported operation and provides an approved official link without confirming a transaction, fare or seat.

**Requirements:** [FR-05](../../inception/requirements/requirements.md#L44), [FR-19](../../inception/requirements/requirements.md#L58), [FR-21](../../inception/requirements/requirements.md#L60) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/api/test_lookups.py:4](../../../tests/backend/api/test_lookups.py#L4) — Related evidence only: Transport lookup responds; the specified behavior has no identified execution.

**Gap:** Booking/cheapest-flight request and unsupported-operation explanation not exercised.

### US-06.3 — Partially Verified

**Scenario:** a DC destination itinerary, **when** viewing its transport context, **then** the app does not imply a supported Cornell–DC corridor or invent a flight/intercity route; General mode adds no Cornell transport.

**Requirements:** [FR-05](../../inception/requirements/requirements.md#L44), [FR-19](../../inception/requirements/requirements.md#L58), [FR-21](../../inception/requirements/requirements.md#L60) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/sources/test_catalog.py:6](../../../tests/backend/sources/test_catalog.py#L6) — General-mode references contain no links

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g3_reference_mode_and_known_providers`: Cornell/DC references report no supported connection; no complete UI observation.

**Gap:** DC Cornell corridor and invented-route behavior not covered.

## US-07

### US-07.1 — Partially Verified

**Scenario:** a permitted genuine archive, **when** using the documented local import command, **then** the app validates required data, records source/version/applicability information and makes valid imported data available locally without committing the raw feed to Git.

**Requirements:** [FR-06](../../inception/requirements/requirements.md#L45) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/sources/test_import.py:6](../../../tests/backend/sources/test_import.py#L6) — Synthetic archive imports to a local database

**Gap:** Permitted genuine archive, metadata, applicability and permission review not demonstrated.

### US-07.2 — Partially Verified

**Scenario:** a corrupt archive, unsafe archive path, oversized content or missing essential structure, **when** importing, **then** safe bounded validation fails, no arbitrary filesystem write occurs and previously usable data is preserved.

**Requirements:** [FR-06](../../inception/requirements/requirements.md#L45) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/sources/test_import.py:6](../../../tests/backend/sources/test_import.py#L6) — Unsafe archive path is rejected and prior database preserved

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g_extra_import_corrupt_and_missing_preserve_prior` and `test_g_extra_import_expansion_limit_preserves_prior`: corrupt, missing tables and 65-entry archives rejected while prior synthetic DB remains; byte-size cases remain.

**Independent backend evidence:** [Preflight record](acceptance-browser-preflight-20261216.md#independent-test-execution) — The independent synthetic test rejected an archive over 64 MiB and preserved the prior DB; prior unsafe-path, corrupt/missing and count-limit observations remain.

**Gap:** Corrupt, oversized and missing-structure cases are not all shown.

### US-07.3 — Partially Verified

**Scenario:** no valid imported archive or unreviewed redistribution permission, **when** preparing the demo, **then** the app reports schedule-unavailable while provider links remain usable; synthetic test fixtures cannot be selected as genuine rider schedules.

**Requirements:** [FR-06](../../inception/requirements/requirements.md#L45) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/integration/test_feed_live.py:7](../../../tests/integration/test_feed_live.py#L7) — Qualified-feed live test is explicitly conditional and was skipped

**Gap:** No-archive/unreviewed permission, fallback link and synthetic exclusion need end-to-end evidence.

## US-08

### US-08.1 — Partially Verified

**Scenario:** imported data with an applicable service date and stop path, **when** searching, **then** weekday/calendar rules, added/removed exceptions, trip direction and stop sequence are checked before publishing scheduled times with source details. Verify every interchange and prefer fewer changes up to and including ten minutes slower than the fastest eligible path.

**Requirements:** [FR-07](../../inception/requirements/requirements.md#L46), [FR-19](../../inception/requirements/requirements.md#L58) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/integration/test_feed_live.py:10](../../../tests/integration/test_feed_live.py#L10) — Qualified index test exists but was skipped in recorded suite

**Gap:** Actual permitted feed, calendar exceptions, paths and interchange checks remain unverified.

### US-08.2 — Partially Verified

**Scenario:** an uncovered date, a removed service, a missing campus/terminal mapping or no usable path, **when** searching, **then** no confirmed trip is returned; the app shows unavailable and the official TCAT link.

**Requirements:** [FR-07](../../inception/requirements/requirements.md#L46), [FR-19](../../inception/requirements/requirements.md#L58) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/sources/test_transit_router.py:4](../../../tests/backend/sources/test_transit_router.py#L4) — Mocked router reports disabled/out-of-coverage

**Gap:** Qualified TCAT absent-service cases, mapping and official-link UI not verified.

### US-08.3 — Passed

**Scenario:** a synthetic service record containing 25:00:00 or a DST-boundary case, **when** resolving the trip, **then** service date is retained and the resulting aware instants are compared correctly. Missing optional `feed_info` is handled from actual service records, not fabricated metadata.

**Requirements:** [FR-07](../../inception/requirements/requirements.md#L46), [FR-19](../../inception/requirements/requirements.md#L58) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/sources/test_connections.py:8](../../../tests/backend/sources/test_connections.py#L8) — Synthetic midnight case checks a leg and reversed path

**Independent backend evidence:** [Preflight record](acceptance-browser-preflight-20261216.md#independent-test-execution) — The independent test built a 25:00 service without feed_info, verified retained service date and expected aware UTC instants, and separately rejected ambiguous/nonexistent Eastern times.

**Gap:** None for the specified synthetic 25:00 service-date, aware-instant and missing-feed_info criterion. Qualified real-feed coverage is separate under US-08.1 and US-08.2; the team decision on the current implementation is recorded above.

## US-09

### US-09.1 — Partially Verified

**Scenario:** a source-valid feeder arriving 09:10, user-confirmed intercity departure 09:25 and 15-minute margin in a synthetic acceptance fixture, **when** checking, **then** the calculation passes exactly at the boundary; arrival at 09:11 fails.

**Requirements:** [FR-08](../../inception/requirements/requirements.md#L47), [FR-10](../../inception/requirements/requirements.md#L49) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_transfers.py:5](../../../tests/backend/domain/test_transfers.py#L5) — Synthetic 15-minute boundary and 10-minute preference are asserted

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g3_transfer_equality_and_unknown`: synthetic exact 15-minute boundary and one-minute-short case checked; actual feed validity not proven.

**Gap:** Source-valid feeder status, displayed explanation and actual route context not established.

### US-09.2 — Partially Verified

**Scenario:** missing departure confirmation or invalid/uncovered feeder data, **when** checking, **then** feasibility is unknown, not true and not an invented replacement departure.

**Requirements:** [FR-08](../../inception/requirements/requirements.md#L47), [FR-10](../../inception/requirements/requirements.md#L49) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_windows.py:7](../../../tests/backend/domain/test_windows.py#L7) — Missing windows produce pending result

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g3_transfer_equality_and_unknown`: missing board/access returns unknown; UI and invalid-source cases remain.

**Gap:** Missing departure or unqualified feeder feasibility and no invented replacement not fully asserted.

### US-09.3 — Partially Verified

**Scenario:** naive timestamps, changed dates or incompatible instants, **when** validating, **then** invalid input is rejected or a corrected confirmation is requested. A passing calculation is labeled scheduled feasibility with a planning heuristic, never guaranteed vehicle reliability or seat availability.

**Requirements:** [FR-08](../../inception/requirements/requirements.md#L47), [FR-10](../../inception/requirements/requirements.md#L49) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_windows.py:27](../../../tests/backend/domain/test_windows.py#L27) — Naive and conflicting anchors are rejected

**Gap:** Changed dates, labeling and non-guarantee UI not fully demonstrated.

## US-10

### US-10.1 — Partially Verified

**Scenario:** the MVP catalog, **when** browsing either city, **then** at least 12 sourced venues per city represent varied interests and expose stable IDs, tags, source URLs, checked dates and estimated visit durations.

**Requirements:** [FR-11](../../inception/requirements/requirements.md#L50), [FR-19](../../inception/requirements/requirements.md#L58) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/sources/test_catalog.py:6](../../../tests/backend/sources/test_catalog.py#L6) — Both city catalogs have at least 12 venues

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g4_catalog_metadata`: all bundled venue entries have unique IDs, correct city, tags, duration and HTTPS source/check date; actual browsing and freshness remain.

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — The browser listed 12 D.C. places, with three on the first page; individual source metadata for every entry remains.

**Gap:** Tags, stable IDs, sources, checked dates and durations not asserted for every venue.

### US-10.2 — Partially Verified

**Scenario:** unknown or date-inapplicable opening hours, **when** considering a venue, **then** it appears only as an unscheduled suggestion with an official verification link until a user confirms a usable activity window.

**Requirements:** [FR-11](../../inception/requirements/requirements.md#L50), [FR-19](../../inception/requirements/requirements.md#L58) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_full_day.py:50](../../../tests/backend/domain/test_full_day.py#L50) — Unknown-hours venues do not generate visits

**Gap:** Unscheduled suggestion and official-link UI not demonstrated.

### US-10.3 — Partially Verified

**Scenario:** source-supported hours or a user-confirmed window, **when** scheduling, **then** the visit fits that window and its status remains published-schedule or user-provided respectively; a NYC venue cannot appear as a DC catalog entry.

**Requirements:** [FR-11](../../inception/requirements/requirements.md#L50), [FR-19](../../inception/requirements/requirements.md#L58) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_online_trip.py:13](../../../tests/backend/domain/test_online_trip.py#L13) — Online place requires a user confirmation and round-trips

**Gap:** All hour/status provenance and cross-city rejection need direct evidence.

## US-11

### US-11.1 — Partially Verified

**Scenario:** valid city venues and confirmed activity windows, **when** generating a day, **then** after required places, time coverage and gaps, preference favors interests or less travel, and each visit has positive duration, belongs to the selected city, fits applicable hours/windows and does not overlap another visit or its travel allowance.

**Requirements:** [FR-09](../../inception/requirements/requirements.md#L48), [FR-10](../../inception/requirements/requirements.md#L49), [FR-12](../../inception/requirements/requirements.md#L51) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_full_day.py:14](../../../tests/backend/domain/test_full_day.py#L14) — Synthetic full-day plans validate and meet meal/rest rules

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — One synthetic D.C. day showed four non-overlapping visits, meal break and estimated inter-stop travel; other constraints and preference rules remain.

**Gap:** Preference ordering, all window/city/non-overlap outcomes and complete UI not independently asserted.

### US-11.2 — Partially Verified

**Scenario:** relaxed, balanced or packed pace, **when** scheduling, **then** new days contain at most 4, 5 or 6 stops respectively (2/3/4 on legacy days), without duplicating a venue within that day or filling space with fabricated places.

**Requirements:** [FR-09](../../inception/requirements/requirements.md#L48), [FR-10](../../inception/requirements/requirements.md#L49), [FR-12](../../inception/requirements/requirements.md#L51) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_full_day.py:14](../../../tests/backend/domain/test_full_day.py#L14) — All pace caps are exercised on generated fuller days

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — One Balanced day showed four unique stops; all pace and legacy cases remain.

**Gap:** Legacy caps, per-day uniqueness and no fabricated fillers need complete scenario evidence.

### US-11.3 — Partially Verified

**Scenario:** travel between zones or confirmed arrival/departure anchors, **when** displaying the schedule, **then** curated travel estimates and 60/90-minute default anchor buffers are disclosed and enforced; infeasible days follow US-13 instead of violating constraints.

**Requirements:** [FR-09](../../inception/requirements/requirements.md#L48), [FR-10](../../inception/requirements/requirements.md#L49), [FR-12](../../inception/requirements/requirements.md#L51) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_windows.py:16](../../../tests/backend/domain/test_windows.py#L16) — Source-anchor timezone and 60/90-minute buffers are calculated

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — The itinerary displayed estimated travel, but anchor buffers and infeasibility were not exercised in this browser run.

**Gap:** Travel-estimate disclosure and all infeasible alternatives not demonstrated.

## US-12

### US-12.1 — Partially Verified

**Scenario:** a $75/person/day budget, $25 food allowance and $40 known estimated admission total, **when** summarizing the day, **then** the known estimate is $65/person/day and $130 for two adults, clearly labeled as estimates rather than a total-trip guarantee.

**Requirements:** [FR-02](../../inception/requirements/requirements.md#L41), [FR-13](../../inception/requirements/requirements.md#L52) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_costs.py:6](../../../tests/backend/domain/test_costs.py#L6) — Known fee plus food produces 65/130 dollar per-person/group totals

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g4_budget_and_unknown_fee`: $65 per-person and $130 two-adult totals verified; display labels remain.

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — The synthetic review showed $25 per adult and excluded transport/lodging; the $65/$130 example is supported separately by unit tests, while full labeling remains.

**Gap:** UI labels and exclusions need direct evidence.

### US-12.2 — Partially Verified

**Scenario:** one unknown admission fee, **when** calculating costs, **then** that fee stays null, known estimated costs are shown separately and the day cannot claim complete within-budget status.

**Requirements:** [FR-02](../../inception/requirements/requirements.md#L41), [FR-13](../../inception/requirements/requirements.md#L52) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_costs.py:6](../../../tests/backend/domain/test_costs.py#L6) — Unknown fee yields incomplete totals without counting it as zero

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g4_budget_and_unknown_fee`: unknown fee returns incomplete totals; UI interpretation remains.

**Independent backend evidence:** [Preflight record](acceptance-browser-preflight-20261216.md#independent-test-execution) — The independent test verified the null fee survives calculation and returns a known subtotal with incomplete status; UI presentation remains open.

**Gap:** Full UI claim and transport presentation not demonstrated.

### US-12.3 — Partially Verified

**Scenario:** food allowance exceeds the daily budget, or known admissions plus food exceed it, **when** planning, **then** invalid allowance is corrected or infeasibility is explained; transport/lodging are excluded and unknown transport fares are never $0.

**Requirements:** [FR-02](../../inception/requirements/requirements.md#L41), [FR-13](../../inception/requirements/requirements.md#L52) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/frontend/MapWorkspace.test.tsx:194](../../../tests/frontend/MapWorkspace.test.tsx#L194) — Unknown admission is not treated as free by filtering

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g4_budget_and_unknown_fee`: food above budget rejected; other infeasibility/exclusion UI remains.

**Gap:** Over-budget allowance and exclusion/unknown-fare statements need direct checks.

## US-13

### US-13.1 — Partially Verified

**Scenario:** must-see venues, hours, catalog capacity or budget cannot all be satisfied, **when** planning, **then** feasible portions remain visible, the result is labeled partial and unscheduled requests have specific reasons.

**Requirements:** [FR-14](../../inception/requirements/requirements.md#L53), [FR-22](../../inception/requirements/requirements.md#L61) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_schedule.py:12](../../../tests/backend/domain/test_schedule.py#L12) — Synthetic unsatisfied must-sees produce issues and a bounded optimum

**Gap:** Every specific cause, partial label and reason shown to user not established.

### US-13.2 — Partially Verified

**Scenario:** proposed changes to cost, pace, dates or visit preferences, **when** viewing alternatives, **then** the app asks which constraints the user wants to change and applies none until confirmation.

**Requirements:** [FR-14](../../inception/requirements/requirements.md#L53), [FR-22](../../inception/requirements/requirements.md#L61) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/orchestration/test_revisions.py:8](../../../tests/backend/orchestration/test_revisions.py#L8) — Removal requires consent in a structured revision

**Gap:** All alternative constraint choices and explicit confirmation UI not demonstrated.

### US-13.3 — Partially Verified

**Scenario:** no confirmed window or a rejected change proposal, **when** continuing, **then** pending days remain pending and prior saved state remains intact; partial/infeasible is distinct from malformed input or source-unavailable.

**Requirements:** [FR-14](../../inception/requirements/requirements.md#L53), [FR-22](../../inception/requirements/requirements.md#L61) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/integration/test_api_journeys.py:36](../../../tests/integration/test_api_journeys.py#L36) — An unconfirmed expanded revision cannot be saved

**Gap:** Missing-window pending and error-category distinctions not fully tested.

## US-14

### US-14.1 — Partially Verified

**Scenario:** an academic, venue or transport observation, **when** inspecting it, **then** its source URL, capture/check date, applicability and semantic status are available beside or through the relevant card.

**Requirements:** [FR-19](../../inception/requirements/requirements.md#L58), [FR-21](../../inception/requirements/requirements.md#L60) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/frontend/Results.test.tsx:7](../../../tests/frontend/Results.test.tsx#L7) — A TCAT reference link and partial-save status render

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — One generated itinerary showed venue source links, checked date and published-schedule labels; other source types/applicability remain.

**Gap:** All observation types, capture dates, applicability and status not asserted.

### US-14.2 — Partially Verified

**Scenario:** model-generated explanation text, **when** rendering, **then** user-provided values stay user-provided, estimates stay estimates and provider links never become published timetables or availability confirmation.

**Requirements:** [FR-19](../../inception/requirements/requirements.md#L58), [FR-21](../../inception/requirements/requirements.md#L60) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/frontend/Results.test.tsx:72](../../../tests/frontend/Results.test.tsx#L72) — Directions are labeled unverified in a synthetic render

**Gap:** Model explanation provenance across all observations not verified.

### US-14.3 — Partially Verified

**Scenario:** a missing source or unsupported claim, **when** validating/displaying it, **then** the app labels it unavailable or omits the unsupported fact and supplies an appropriate approved verification link instead of inventing evidence.

**Requirements:** [FR-19](../../inception/requirements/requirements.md#L58), [FR-21](../../inception/requirements/requirements.md#L60) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/api/test_lookups.py:15](../../../tests/backend/api/test_lookups.py#L15) — Stale/closed availability is reported

**Gap:** Missing source, approved fallback link and unsupported-claim rendering need direct checks.

## US-15

### US-15.1 — Partially Verified

**Scenario:** a three-day plan and “reduce day two to two activities”, **when** revising, **then** changed catalog-backed visits are shown in a diff and days one/three and confirmed travel anchors remain unchanged.

**Requirements:** [FR-12](../../inception/requirements/requirements.md#L51)–14, [FR-17](../../inception/requirements/requirements.md#L56) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/orchestration/test_revisions.py:36](../../../tests/backend/orchestration/test_revisions.py#L36) — Synthetic three-day count revision keeps non-target days

**Gap:** Natural-language request, displayed diff and anchor preservation together unverified.

### US-15.2 — Partially Verified

**Scenario:** a proposed revision, **when** validating, **then** hours, windows, non-overlap, city, provenance, pace and cost completeness are rechecked before a valid revised plan can be saved.

**Requirements:** [FR-12](../../inception/requirements/requirements.md#L51)–14, [FR-17](../../inception/requirements/requirements.md#L56) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_full_day.py:14](../../../tests/backend/domain/test_full_day.py#L14) — Generated fuller day is validated in synthetic tests

**Gap:** Every listed validator on a revision and save boundary not demonstrated together.

### US-15.3 — Partially Verified

**Scenario:** malformed/failed model output, invalid revision or rejected proposal, **when** processing ends, **then** no invalid plan overwrites the original; the user sees a safe explanation or fallback state.

**Requirements:** [FR-12](../../inception/requirements/requirements.md#L51)–14, [FR-17](../../inception/requirements/requirements.md#L56) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/orchestration/test_grounded_revision.py:39](../../../tests/backend/orchestration/test_grounded_revision.py#L39) — Ungrounded and missing-call proposals fall back

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — A fuller-day model request returned an unverified manual-planning fallback and displayed no verified changes; all failure branches and durable preservation remain.

**Gap:** Malformed model, invalid revision, rejected UI and durable-state preservation not fully combined.

## US-16

### US-16.1 — Partially Verified

**Scenario:** day-two constraints can only be satisfied by changing another day or anchor, **when** proposing a revision, **then** the app identifies the additional changes and asks for confirmation before applying them.

**Requirements:** [FR-14](../../inception/requirements/requirements.md#L53), [FR-17](../../inception/requirements/requirements.md#L56) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/integration/test_api_journeys.py:36](../../../tests/integration/test_api_journeys.py#L36) — Expanded anchor proposal requires broader authorization before save

**Gap:** Exact constraint-induced cross-day trigger and full displayed changes not proven.

### US-16.2 — Partially Verified

**Scenario:** the user declines or does not confirm, **when** returning to the plan, **then** all affected saved values remain unchanged and the unsatisfied constraint remains visible.

**Requirements:** [FR-14](../../inception/requirements/requirements.md#L53), [FR-17](../../inception/requirements/requirements.md#L56) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/integration/test_api_journeys.py:36](../../../tests/integration/test_api_journeys.py#L36) — Unconfirmed anchor change leaves saved arrival unchanged

**Gap:** All affected values and remaining unsatisfied constraint not asserted.

### US-16.3 — Partially Verified

**Scenario:** explicit confirmation, **when** applying broader changes, **then** the app reruns every applicable validator and displays the full diff; a failed validation still cannot overwrite valid saved state.

**Requirements:** [FR-14](../../inception/requirements/requirements.md#L53), [FR-17](../../inception/requirements/requirements.md#L56) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/integration/test_api_journeys.py:36](../../../tests/integration/test_api_journeys.py#L36) — Explicit broader proposal updates saved arrival

**Gap:** Every applicable validation, full UI diff and invalid overwrite case not established.

## US-17

### US-17.1 — Partially Verified

**Scenario:** Ollama is unavailable, times out or produces invalid output after at most one repair, **when** a model-dependent action ends, **then** the app offers deterministic planning from structured inputs with explicit fallback status.

**Requirements:** [FR-18](../../inception/requirements/requirements.md#L57), [FR-22](../../inception/requirements/requirements.md#L61) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/orchestration/test_planning.py:8](../../../tests/backend/orchestration/test_planning.py#L8) — Model outage returns structured behavior and pending text

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — A real-gateway fuller-day request returned an explicit manual-planning fallback; the cause and timeout/repair behavior were not observed.

**Gap:** Timeout, repair limit, explicit fallback and UI in one scenario unverified.

### US-17.2 — Partially Verified

**Scenario:** fallback is active, **when** interacting, **then** natural-language interpretation/revision is visibly unavailable while saved-plan reads and references remain usable subject to authorization.

**Requirements:** [FR-18](../../inception/requirements/requirements.md#L57), [FR-22](../../inception/requirements/requirements.md#L61) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/frontend/AssistantRevision.test.tsx:16](../../../tests/frontend/AssistantRevision.test.tsx#L16) — Unavailable model is shown without submission

**Gap:** Saved reads, reference access, authorization and all fallback interactions not checked together.

### US-17.3 — Partially Verified

**Scenario:** fallback planning runs, **when** producing a result, **then** all source, scheduling, budget and security checks remain enforced; an unavailable model cannot make an unknown transfer feasible.

**Requirements:** [FR-18](../../inception/requirements/requirements.md#L57), [FR-22](../../inception/requirements/requirements.md#L61) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/orchestration/test_planning.py:8](../../../tests/backend/orchestration/test_planning.py#L8) — Model outage uses structured planning

**Gap:** All source, budget, security and unknown-transfer safeguards not demonstrated in this scenario.

## US-18

### US-18.1 — Partially Verified

**Scenario:** a healthy model request, **when** tools execute, **then** only registered tools with validated arguments/results can run; no shell, arbitrary URL, booking, scraping or model-controlled file writing is permitted.

**Requirements:** [FR-16](../../inception/requirements/requirements.md#L55), [FR-18](../../inception/requirements/requirements.md#L57); [NFR-02](../../inception/requirements/requirements.md#L77) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/tools/test_registry.py:6](../../../tests/backend/tools/test_registry.py#L6) — Registry rejects invalid calls and enforces a limit

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g2_registry_rejects_unregistered_names` and `test_g_extra_allowlisted_tools_depend_on_mode`: tested names rejected and expected tool lists returned; exhaustive policy properties remain.

**Gap:** Complete allowlist, no shell/URL/writing/booking properties not directly proven.

### US-18.2 — Partially Verified

**Scenario:** injected provider text, an invented tool name/ID or repeated requests, **when** processing, **then** untrusted instructions are treated as data and invalid calls cannot bypass constraints; at most six tool calls and one repair occur within the total budget.

**Requirements:** [FR-16](../../inception/requirements/requirements.md#L55), [FR-18](../../inception/requirements/requirements.md#L57); [NFR-02](../../inception/requirements/requirements.md#L77) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/model/test_gateway.py:41](../../../tests/backend/model/test_gateway.py#L41) — Truncated and injected revision intent is rejected

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g_extra_registry_rejects_fabricated_id`: fabricated ID rejected, not grounded; broader injection and timing requirements remain.

**Gap:** Untrusted provider text, invented name/ID and whole tool/repair/time budgets need full evidence.

### US-18.3 — Partially Verified

**Scenario:** a slow call, **when** its deadline is reached, **then** the tool ends within 15 seconds and the overall request within 150 seconds, returning safe fallback/error without changing prior saved state. A Construction benchmark must assess the separate 95%-within-120-second warmed-model target; non-LLM lookups target two seconds.

**Requirements:** [FR-16](../../inception/requirements/requirements.md#L55), [FR-18](../../inception/requirements/requirements.md#L57); [NFR-02](../../inception/requirements/requirements.md#L77) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/model/test_gateway.py:62](../../../tests/backend/model/test_gateway.py#L62) — Revision tool budget and deadline behavior tested synthetically

**Gap:** Real 15-second tool and 150-second end-to-end deadlines and original NFR-02 remain unverified; see benchmark records.

## US-19

### US-19.1 — Partially Verified

**Scenario:** an authorized local session and a validated complete or labeled partial plan, **when** saving/reopening, **then** the traveler can list and switch between their own undeleted trips on this laptop. The structured itinerary, ranking preference, constraints, provenance and needed revision metadata survive with their original meaning; raw chat transcripts do not persist.

**Requirements:** [FR-20](../../inception/requirements/requirements.md#L59) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/storage/test_repository.py:13](../../../tests/backend/storage/test_repository.py#L13) — Synthetic storage pages and exact plan retrieval are asserted

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — One synthetic D.C. plan was confirmed, saved and reopened with the same four displayed stops; metadata completeness and protected storage remain.

**Gap:** All metadata, raw-chat exclusion and physical encrypted storage are not fully demonstrated.

### US-19.2 — Partially Verified

**Scenario:** another local principal or no valid permission, **when** requesting a saved ID, **then** the app denies access without leaking the plan; guessing an ID is insufficient authorization.

**Requirements:** [FR-20](../../inception/requirements/requirements.md#L59) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/integration/test_api_journeys.py:129](../../../tests/integration/test_api_journeys.py#L129) — Another session cannot revise an owned draft

**Gap:** Complete unauthorized saved-ID non-disclosure across principals needs direct acceptance.

### US-19.3 — Partially Verified

**Scenario:** a database/encryption/write failure, **when** saving, **then** the app gives a safe failure and preserves previous valid saved state, without claiming the new data was durably saved/backed up.

**Requirements:** [FR-20](../../inception/requirements/requirements.md#L59) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/integration/test_faults.py:24](../../../tests/integration/test_faults.py#L24) — Injected purge failure is handled and recovery resumed

**Gap:** Database/encryption/write failure during save and previous-state/UI guarantees not fully shown.

## US-20

### US-20.1 — Partially Verified

**Scenario:** an authorized plan owner, **when** deleting a plan, **then** associated structured data and all app-managed recoverable copies are removed or rewritten so a later restore cannot resurrect it.

**Requirements:** [FR-20](../../inception/requirements/requirements.md#L59); [NFR-12](../../inception/requirements/requirements.md#L87) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/storage/test_recovery.py:8](../../../tests/backend/storage/test_recovery.py#L8) — Synthetic fenced deletion remains deleted after restore

**Gap:** All actual protected recoverable copies and physical restore not verified.

### US-20.2 — Partially Verified

**Scenario:** reset-all, **when** the user cancels confirmation, **then** nothing is removed; after confirmation, all locally saved plan data and applicable recoverable copies are removed while the app remains usable.

**Requirements:** [FR-20](../../inception/requirements/requirements.md#L59); [NFR-12](../../inception/requirements/requirements.md#L87) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/storage/test_recovery.py:8](../../../tests/backend/storage/test_recovery.py#L8) — Synthetic reset fence and restore leaves no plans

**Independent backend evidence:** [Preflight record](acceptance-browser-preflight-20261216.md#independent-test-execution) — The independent API test rejected incorrect reset confirmation, accepted a valid one, and remained usable; browser cancellation and physical recovery remain open.

**Gap:** Cancel confirmation and actual app usability after reset require observation.

### US-20.3 — Partially Verified

**Scenario:** repeated deletion or an unauthorized request, **when** processing, **then** repetition does not recreate state and unauthorized callers cannot delete another principal's plan. Security logs retain only non-sensitive audit events, not recoverable itinerary content.

**Requirements:** [FR-20](../../inception/requirements/requirements.md#L59); [NFR-12](../../inception/requirements/requirements.md#L87) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/api/test_itineraries.py:4](../../../tests/backend/api/test_itineraries.py#L4) — Reset API behavior is exercised

**Gap:** Repeated delete, cross-principal authorization and sensitive log exclusion not fully asserted together.

## US-21

### US-21.1 — Partially Verified

**Scenario:** a successful plan save, **when** creating the approved automated encrypted snapshot, **then** the latest restorable state is retained and the previous valid copy is protected until replacement is verified/committed safely.

**Requirements:** [FR-20](../../inception/requirements/requirements.md#L59); [NFR-12](../../inception/requirements/requirements.md#L87) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/storage/test_recovery.py:8](../../../tests/backend/storage/test_recovery.py#L8) — Synthetic snapshot and restore is exercised

**Gap:** Automatic encrypted snapshot, previous-copy protection and atomic replacement on Mac remain unverified.

### US-21.2 — Partially Verified

**Scenario:** a valid backup and available protected keys, **when** executing the documented restore check before the demo, **then** restored plans preserve constraints/provenance and deleted/reset plans cannot return from any retained copy.

**Requirements:** [FR-20](../../inception/requirements/requirements.md#L59); [NFR-12](../../inception/requirements/requirements.md#L87) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/storage/test_recovery.py:8](../../../tests/backend/storage/test_recovery.py#L8) — Synthetic restore prevents fenced deleted/reset plans returning

**Gap:** Protected-key physical restore and full constraints/provenance comparison unverified.

### US-21.3 — Partially Verified

**Scenario:** corrupt backup, unavailable keys or loss of the laptop and its copies, **when** recovery cannot complete safely, **then** the app reports failure without fabricating data or bypassing encryption. No numeric RTO/RPO, cloud SLA or laptop-loss guarantee is claimed.

**Requirements:** [FR-20](../../inception/requirements/requirements.md#L59); [NFR-12](../../inception/requirements/requirements.md#L87) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/storage/test_recovery.py:27](../../../tests/backend/storage/test_recovery.py#L27) — Corrupt snapshot fails without losing existing plan

**Gap:** Unavailable keys, lost laptop and user-visible failure not demonstrated.

## US-22

### US-22.1 — Partially Verified

**Scenario:** the approved local setup, **when** launching, **then** required services are local/loopback, local HTTPS and required security headers are available, origins are explicitly restricted and no cloud account, Cornell login or public signup is required.

**Requirements:** [FR-20](../../inception/requirements/requirements.md#L59); [NFR-01](../../inception/requirements/requirements.md#L76), [NFR-07](../../inception/requirements/requirements.md#L82)–09 ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/integration/test_launch.py:17](../../../tests/integration/test_launch.py#L17) — TLS-related isolated check exists

**User-confirmed device evidence:** [Second-Mac report](build-and-test-summary.md#2026-12-16--user-confirmed-second-mac-installation-and-launch-review-pending) — The user confirmed a successful app launch on a separate Mac after following the revised instructions. Native browser trust and individual security controls were not reported.

**Gap:** Actual browser trust, loopback-only services, origin/header coverage and account claims not fully established.

### US-22.2 — Partially Verified

**Scenario:** unauthorized/cross-origin mutation or malicious input, **when** accessing the app, **then** local authorization and schema/size/format checks reject it; rendered text is escaped and untrusted input cannot become SQL, shell or model instruction authority.

**Requirements:** [FR-20](../../inception/requirements/requirements.md#L59); [NFR-01](../../inception/requirements/requirements.md#L76), [NFR-07](../../inception/requirements/requirements.md#L82)–09 ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/api/test_sessions.py:15](../../../tests/backend/api/test_sessions.py#L15) — Session helper checks missing auth and CSRF rejection

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g5_unauthorized_reads_and_csrf` and `test_g_extra_cross_origin_session_mutation_blocked`: TestClient blocks missing-CSRF and cross-origin reset; remaining malicious-input and device cases remain.

**Independent backend evidence:** [Preflight record](acceptance-browser-preflight-20261216.md#independent-test-execution) — The independent TestClient check rejected cross-origin and no-CSRF mutations; full input/security and protected-device evidence remain open.

**Gap:** Full cross-origin, malicious input, rendering, SQL/shell and model-injection coverage unverified.

### US-22.3 — Partially Verified

**Scenario:** saved data/backups and security logging, **when** inspecting the configured controls during Construction, **then** encryption/key protection and protected centralized structured logging with request ID/timestamp/level are present, sensitive content is excluded, and security-log retention is at least 90 days without retaining plan content. Exact mechanisms require later design approval.

**Requirements:** [FR-20](../../inception/requirements/requirements.md#L59); [NFR-01](../../inception/requirements/requirements.md#L76), [NFR-07](../../inception/requirements/requirements.md#L82)–09 ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/runtime/test_preflight.py:5](../../../tests/backend/runtime/test_preflight.py#L5) — Missing/denied security prerequisites have isolated checks

**Gap:** Real encryption, log format/content and 90-day retention not independently verified.

## US-23

### US-23.1 — Partially Verified

**Scenario:** an available API but missing model/feed, **when** viewing readiness, **then** each component's state is distinguished and the app points to the usable fallback/reference behavior rather than claiming complete readiness.

**Requirements:** [FR-22](../../inception/requirements/requirements.md#L61); [NFR-02](../../inception/requirements/requirements.md#L77), [NFR-11](../../inception/requirements/requirements.md#L86) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/integration/test_faults.py:16](../../../tests/integration/test_faults.py#L16) — Dependency failure changes health while liveness remains up

**User-confirmed device evidence:** [Second-Mac report](build-and-test-summary.md#2026-12-16--user-confirmed-second-mac-installation-and-launch-review-pending) — A separate-Mac launch was user-confirmed; individual component readiness/fallback states were not reported.

**Gap:** Separate missing-model/feed states and visible fallback not fully demonstrated.

### US-23.2 — Partially Verified

**Scenario:** invalid input, unknown plan, infeasibility or source/model failure, **when** responding, **then** a machine-distinguishable safe code and understandable explanation are supplied without stack traces, keys or internal filesystem paths.

**Requirements:** [FR-22](../../inception/requirements/requirements.md#L61); [NFR-02](../../inception/requirements/requirements.md#L77), [NFR-11](../../inception/requirements/requirements.md#L86) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/api/test_boundary.py:6](../../../tests/backend/api/test_boundary.py#L6) — Request length boundary is checked

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g5_missing_resource_error_has_no_stack`: one missing-ID response is 404 without traceback or /Users/ path; other failures remain.

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — A repeated natural-language request displayed “Refresh the current plan and try again” and failure; the cause is unverified, and other error categories remain.

**Gap:** All listed failure categories, safe codes and absence of sensitive information not verified.

### US-23.3 — Partially Verified

**Scenario:** failure during a revision/import/save, **when** cleanup finishes, **then** resources are released, invalid intermediate state is not committed and previous valid saved data is preserved wherever the operation promised preservation.

**Requirements:** [FR-22](../../inception/requirements/requirements.md#L61); [NFR-02](../../inception/requirements/requirements.md#L77), [NFR-11](../../inception/requirements/requirements.md#L86) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/integration/test_faults.py:24](../../../tests/integration/test_faults.py#L24) — A simulated purge failure resumes without resurrecting plan

**Gap:** Revision/import/save resource cleanup and preserved-state guarantees need direct checks.

## US-24

### US-24.1 — Partially Verified

**Scenario:** keyboard-only navigation, **when** choosing mode, entering constraints, confirming windows, inspecting cards and revising/deleting a plan, **then** labels, logical focus and actionable controls are available without a pointer-only step.

**Requirements:** [FR-01](../../inception/requirements/requirements.md#L40); [NFR-04](../../inception/requirements/requirements.md#L79) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/frontend/Accessibility.test.tsx:5](../../../tests/frontend/Accessibility.test.tsx#L5) — Confirmation dialog focuses cancel and supports keyboard

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — On each of three viewports the first Tab focused “Skip to results”; complete keyboard flow remains unverified.

**Gap:** Full journey keyboard-only navigation, labels and focus not verified.

### US-24.2 — Partially Verified

**Scenario:** unknown data, partial plans, failure or changed activities, **when** presented, **then** status/diff/warnings use readable text, not color alone, and relevant source links have descriptive names.

**Requirements:** [FR-01](../../inception/requirements/requirements.md#L40); [NFR-04](../../inception/requirements/requirements.md#L79) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/frontend/Results.test.tsx:7](../../../tests/frontend/Results.test.tsx#L7) — A status message and labeled source link render

**Gap:** All warnings, diffs and non-color-only states need direct accessibility checks.

### US-24.3 — Partially Verified

**Scenario:** a narrow viewport and screen-reader-oriented inspection, **when** reviewing day/budget cards and confirmations, **then** controls remain usable, content order is meaningful and essential information is not hidden by layout.

**Requirements:** [FR-01](../../inception/requirements/requirements.md#L40); [NFR-04](../../inception/requirements/requirements.md#L79) ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [aidlc-docs/construction/u01/code/map-workspace-verification.md:1](../../../aidlc-docs/construction/u01/code/map-workspace-verification.md#L1) — A prior viewport review and screenshots exist

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — At 390, 768 and 1440 pixels document width matched viewport width; no screen-reader or complete zoom checks were performed.

**Gap:** Full screen-reader inspection, content order and confirmation controls remain unverified.

## US-25

### US-25.1 — Partially Verified

**Scenario:** Given search text, show distinguishable matching destinations and use the traveler’s explicit choice with a valid local time zone (automatically resolved from coordinates).

**Requirements:** [FR-11](../../inception/requirements/requirements.md#L50), [FR-19](../../inception/requirements/requirements.md#L58); US-25 amendment ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/frontend/OnlineDiscovery.test.tsx:6](../../../tests/frontend/OnlineDiscovery.test.tsx#L6) — Mocked destination selection resolves Paris timezone

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g6_timezone_validation`: invalid timezone rejected by contract; real destination/provider cases remain.

**Gap:** Ambiguous live names and unavailable timezone behavior need browser/provider verification.

### US-25.2 — Partially Verified

**Scenario:** Given selected interests, show selectable nearby recommendations and allow named must-see search and addition without duplicate provider identity.

**Requirements:** [FR-11](../../inception/requirements/requirements.md#L50), [FR-19](../../inception/requirements/requirements.md#L58); US-25 amendment ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/sources/test_discovery.py:26](../../../tests/backend/sources/test_discovery.py#L26) — Mocked recommendations constrain and validate results

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g6_duplicate_online_identity_rejected`: duplicate provider IDs are rejected at contract boundary; live and browser behavior remain.

**Gap:** Real provider coverage, interests, duplicate identity and add-to-must-see end-to-end need verification.

### US-25.3 — Partially Verified

**Scenario:** Given missing details, results or provider availability, identify unknown/unavailable, preserve a fallback, and do not portray missing fees as free or unknown hours as confirmed.

**Requirements:** [FR-11](../../inception/requirements/requirements.md#L50), [FR-19](../../inception/requirements/requirements.md#L58); US-25 amendment ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/integration/test_online_journey.py:4](../../../tests/integration/test_online_journey.py#L4) — Unknown online cost stays incomplete through save/reopen

**Gap:** Real provider outage, unknown hours and understandable fallback not all verified.

## US-26

### US-26.1 — Partially Verified

**Scenario:** Show labeled map markers for valid coordinates and an accessible list with attribution; identify unmapped places.

**Requirements:** [FR-10](../../inception/requirements/requirements.md#L49), [FR-19](../../inception/requirements/requirements.md#L58), [FR-21](../../inception/requirements/requirements.md#L60); US-26 amendment ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/frontend/MapWorkspace.test.tsx:160](../../../tests/frontend/MapWorkspace.test.tsx#L160) — Mocked map/card selection synchronizes

**Browser observation:** [Isolated real-app run](acceptance-playwright-run-20261216.md#scenario-observations) — The actual D.C. map displayed numbered stops and attribution; accessible list, missing coordinates and broader coverage remain.

**Gap:** Accessible marker list, attribution across viewports and unmapped identification not fully verified.

### US-26.2 — Partially Verified

**Scenario:** For applicable supported routes, show source-backed transit or walking details and local times between consecutive stops; validate routed durations against trip windows.

**Requirements:** [FR-10](../../inception/requirements/requirements.md#L49), [FR-19](../../inception/requirements/requirements.md#L58), [FR-21](../../inception/requirements/requirements.md#L60); US-26 amendment ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/backend/domain/test_route_validation.py:13](../../../tests/backend/domain/test_route_validation.py#L13) — Synthetic route fits or conflicts with submitted adjacent stop gap

**Additional evidence:** [Targeted synthetic case](acceptance-targeted-verification-20261216.md#targeted-case-results) — `test_g_extra_route_gap_boundaries_and_unknown`: synthetic gap fit, conflict and missing deadline checked; live and whole-trip validation remain.

**Gap:** Live routed result and full itinerary-window revalidation remain unverified.

### US-26.3 — Partially Verified

**Scenario:** For unavailable or unsupported routes/dates, offer external directions and label the leg unverified; preserve unique stops, unaffected days and saved-plan readability.

**Requirements:** [FR-10](../../inception/requirements/requirements.md#L49), [FR-19](../../inception/requirements/requirements.md#L58), [FR-21](../../inception/requirements/requirements.md#L60); US-26 amendment ([trace map](../../inception/application-design/unit-of-work-story-map.md); [requirements](../../inception/requirements/requirements.md)).

**Evidence:** [tests/frontend/Results.test.tsx:72](../../../tests/frontend/Results.test.tsx#L72) — Synthetic render shows directions links and unverified text

**Gap:** Unsupported dates with preserved unique stops, other days and saved-plan readability not verified together.
