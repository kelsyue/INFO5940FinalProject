# U01 · BigRedRoutes functional design plan

> **CR-01 change notice.** Earlier questions and team responses below are historical. The current design uses the existing login, an in-process C15 module and OS-enforced append-only storage. A second account and its verification are retired.

**Functional Design approved · 2026-12-14T03:38:49Z · see [audit](../../audit.md).** One local application, seven internal work packages. [Unit](../../inception/application-design/unit-of-work.md) · [Story map](../../inception/application-design/unit-of-work-story-map.md) · [Requirements](../../inception/requirements/requirements.md)

## Three proposals considered

| Starting point | What it makes easy to demonstrate | What could go wrong alone |
|---|---|---|
| A · Revise a saved weekend in conversation | Show how the model separates a goal, protected stops and timing limits from one sentence. Compare the proposed day with the original. | Fluent wording can conceal an impossible transfer or an unknown price. |
| B · Check the journey before building a day | Establish the service date, campus path, boarding margin and activity window before choosing visits. | A missing bus feed could derail a useful destination-only plan. |
| C · Follow a plan from first save through recovery | Distinguish an unsaved proposal, a committed version and a recoverable copy. Exercise concurrent edits and deletion. | Storage details can obscure how the traveler obtained a useful plan. |

**Combined approach.** Start with the traveler’s request from A. Apply B independently to each claim, so missing feeder data leaves usable destination activities intact. Use C to keep the current plan unchanged until the traveler accepts a revalidated proposal. Follow the same journey in the UI, tests and demo.

## Work sequence

- [x] Check the approved scope, 24 stories, seven packages, component interfaces and extension obligations. Identify missing decisions without reopening settled answers.
- [x] Review all four team answers against requirements, stories, methods and source coverage.
- [x] Resolve follow-up questions and apply confirmed scope changes before drafting.
- [x] In `domain-entities.md`, map TripRequest, confirmed windows, provider references, service dates, evidence, venue visits, food allowance, partial results, jobs, proposal expiry, owner, version and deletion epoch. Separate transient input from permitted stored fields (M01–M05).
- [x] In `business-logic-model.md`, trace General DC and Cornell NYC from mode selection to a feasible or partial plan. Include historical dates, first/last-day intersection, academic coverage, official links, GTFS exceptions and after-midnight service. Compare a 15-minute margin with 14 minutes remaining. Keep unsupported claims unknown (US-01–10).
- [x] In `business-rules.md`, specify deterministic ordering, tie breaks, estimated zone travel, 2/3/4 pace caps, hours, minimum 60/90-minute arrival/departure buffers, null fees, food and group arithmetic. Exercise an impossible must-see request without silently dropping a hard constraint (US-11–14).
- [x] Trace tool selection, argument validation, six-call limit, one repair, queue-inclusive deadline, cancellation and structured fallback. Compare a targeted diff with a wider proposal requiring confirmation. Preserve unrelated days and anchors. Never infer savings from incomplete totals (US-15–18).
- [x] Model save, reopen, stale write, deletion, reset, expired result and latest-state restore. Distinguish commit success from backup failure. Verify that a late job cannot recreate deleted data and that loss of required protection blocks unsafe operations (US-19–23, M05/M07).
- [x] In `frontend-components.md`, map component hierarchy, inputs, state, field errors and endpoints. Specify keyboard focus, announced progress, non-color evidence labels, review/reject and retry flows for both modes (M06, US-24).
- [x] Add Testable Properties for C01–C15. Assess round trips, invariant preservation, idempotence, commutativity, oracle comparison, induction and independent result verification. Include a small exhaustive scheduling oracle and stateful save/reset/restore sequences. Explain any inapplicable component and carry the list into code planning.
- [x] Cross-check all 72 acceptance criteria, FR-01–22 and NFR-01–14 against the four artifacts. Record upstream changes and request explicit Functional Design review before NFR Requirements. Defer operating-system choices and release/incident procedures to their assigned stages.

## Team decisions

Transcribed from Team-review.md. All four answers include reasons. See the [follow-up decisions](u01-functional-design-clarifications.md) before generating artifacts.

## Question 1
A traveler says “Make Saturday cheaper, keep the museum and leave Sunday alone.” With no dollar target and all fees known, what should count as a good revision?

A) Preserve the number of stops and interests first. Ask before dropping an optional visit if no cheaper swap works.

B) Offer the least expensive feasible Saturday even if that means fewer optional stops. Show removals in the review.

C) Ask for a target amount before generating a proposal.

X) Other (please describe)

[Answer]: First ask for target amount or if they want to just make it cheaper in general. Then, if they just want to make it cheaper, preserve the number of stops and interests while asking before dropping optional visits. We want to ensure that stops don't silently get dropped without the user realizing. We also expect some users to not have a target price in mind.

## Question 2
Which campus-to-terminal paths should qualify for a timed TCAT result when the date, stops and terminal access are verified?

A) Direct rides only. Explain unsupported transfers and link to the official planner.

B) Include one transfer if both legs and the interchange time can be verified. Otherwise return unknown.

X) Other (please describe)

[Answer]: We want to prioritize the time it takes to get from one place to another and help naviagte difficult transfers while staying reliable. You can include as many transfers as long as you are sure that they are reasonable and verifiable. In the case that the transfers are not verifiable, return direct ride and explain the unverifiable transfer while linking to the official planner.

## Question 3
How should a traveler find a saved trip after closing the app? The approved interface fetches one trip by ID.

A) Add an authenticated owner-only list of destination, dates and last update. Apply deletion checks before listing and update the interface design.

B) Give a reference on save and require the traveler to enter it after reopening. Still verify ownership.

X) Other (please describe)

[Answer]: We would want to have log in information so the user can access their planned trip even if they switch devices. The planned trip should be accessible after they log in.

## Question 4
Two valid plans satisfy all must-sees, confirmed times, budget and pace caps. Without an explicit preference, how should the planner choose between a broader mix of interests and less travel?

A) Cover more requested interests, then minimize travel. Break remaining ties by stable venue ID.

B) Minimize travel, then maximize interest coverage. Use the same stable tie break.

C) Prefer shorter travel for relaxed pace and broader coverage for balanced or packed days. Use the other measure second, then stable ID.

X) Other (please describe)

[Answer]: Give the users an option to select if they want to focus more on their interests or focus more on minimizing travel. We want to give users customizability and let them be able to choose if they want to travel more or les while letting them fufill their interests to the maximum.

## Initial answer review and upstream impact (before follow-up)

| Original answer | Decision and consequence | Check before approval |
|---|---|---|
| 1 · Cheaper Saturday | Resolved. Ask whether there is a target or just a wish to save. Keep protected visits, interests and count. Ask before removing optional stops. Applies to FR-13–15/17 and US-12/13/15/16. | In a two-day example with $25 food and $40 admissions, swapping a $15 stop for a $5 stop yields $55 per person instead of $65. A $50 target remains unmet. Do not label that target achieved or remove another visit silently. Sunday stays fixed. |
| 2 · Verified transfers | Multiple changes allowed. Check FR-06–08/10, NFR-02/03, US-07–09, C09 and C10. The final boarding margin is distinct from connection time at an intermediate stop. | Follow-up 2 decides how to trade elapsed time against changes. A missing interchange time invalidates that path. A direct fallback also requires evidence. A failed search cannot prove no service exists. |
| 3 · Cross-device login | Conflicts with local scope in requirements §3, NFR-01/07, US-19–22 and U01. An owner-only list alone cannot synchronize devices. | Follow-up 1 determines whether to extend the current local lookup or revisit identity, shared storage, deletion, backup, threat boundaries and affected Inception approvals. Never imply a local login syncs a database. |
| 4 · Choice of ranking | Add the requested interest-versus-travel control to the proposed form and structured trip preferences. Review FR-02/12/17/20 and US-02/11/15/19. | Follow-up 3 settles the missing-choice case. Check the same feasible alternatives under both priorities. A ranking choice must never relax a must-see, budget or closing time. |

## Final clarification review

All seven answers are accounted for. The [three clarifications](u01-functional-design-clarifications.md) resolve the earlier questions. Local owner list replaces cross-device login. Among verified eligible paths within 600 seconds of the fastest choose fewest changes. Use interest coverage first at every pace when skipped. Preserve the original target-or-general savings question. The changes affect FR-02/07/08/12/15/17/20 and US-08/11/15/19. No new unit or remote service.

Review the [entities](../u01/functional-design/domain-entities.md), [workflows](../u01/functional-design/business-logic-model.md), [rules and coverage](../u01/functional-design/business-rules.md) and [browser](../u01/functional-design/frontend-components.md). The feed ceilings require measurement on a permission-reviewed archive before implementation.

- [x] Obtain explicit Functional Design approval before NFR Requirements.
