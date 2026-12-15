# BigRedRoutes · Recording guide

One video, presentation first, then a live laptop demo. Aim for six minutes per part. These are rehearsal cues. Only describe features and results verified on the recording laptop.

## Part 1 · Presentation

| Elapsed | Show | Explain |
|---|---|---|
| 0:00–0:50 | A Cornell weekend and a DC day side by side | An Ithaca student must coordinate campus transit, a provider departure and a museum. A DC visitor only needs the destination plan. Explain why these travelers share a planner but see different questions. |
| 0:50–1:45 | “I now arrive at noon. Keep the museum, make Saturday cheaper and leave Sunday alone.” | Separate the new fact, hard preference, optimization goal and scope. A model can interpret the sentence. A time calculation must still reject a noon visit. |
| 1:45–2:45 | One actual model request and a safe summary of its tool result | Follow the request through the UI, local model, tool and validator. Explain why a provider link cannot answer a seat question. Identify the actual model used and what happened on failure. |
| 2:45–3:40 | U01 diagram or the package table | Explain one deployment with shared contracts. Follow a trip from sources to planner, jobs, storage, browser and protected status reporting. Point out where ownership is checked. |
| 3:40–4:45 | Vision compared with the final test summary | Pick one goal met and one limitation. Show the measured result, test conditions, any missing data and what changed. Distinguish deliberate exclusions from unfinished work. |
| 4:45–6:00 | A real question, team rationale and resulting design change | Compare an early answer adopted by approval with a later specific decision. Explain what the workflow caught and what cost time. Suggest one change to how the team would work and one improvement to AI-DLC itself. Use the team’s own experience. |

## Part 2 · Live product demo

| Elapsed | Action | Evidence to keep visible |
|---|---|---|
| 0:00–0:40 | Start in the real local app. Select Cornell, North Campus, NYC and a weekend checked in rehearsal. | Model readiness and source coverage. Distinguish a public break from personal availability. |
| 0:40–1:35 | Ask for a relaxed museum weekend for two under $75 per person per day, including $25 for food. Supply missing dates and windows. | Show the interpreted fields and a real lookup initiated by the model. Point to the two-stop cap and the $50 left for known admissions. |
| 1:35–2:30 | Inspect a campus connection and an official onward provider link. | With genuine covered data, compare the arrival plus boarding margin with a traveler-confirmed departure. Otherwise explain the unknown result. Do not substitute a fixture. |
| 2:30–3:25 | Open a day, inspect hours and cost provenance, then save. | Point to travel allowances, known per-person costs, missing fees and any unresolved visits. Keep ticket prices separate. |
| 3:25–4:40 | Request the Saturday revision from Part 1. Show the original and proposal side by side or in sequence. | Show the actual validation outcome, explain any conflict, then reject or accept. Verify Sunday is unchanged. Reopen the saved version. |
| 4:40–5:20 | Ask for a guaranteed seat or choose a date outside coverage. | Show the limitation and a useful next action. Explain why the app cannot confirm a booking. |
| 5:20–6:00 | Switch to General DC. Navigate with the keyboard and show a one-day window. | Cornell inputs disappear. Point to the intersection of the time constraints and the budget outcome. |

## Before recording

- Check the actual run instructions on a fresh laptop. Time a warmed prompt and revision. Leave room in the recording for real inference.
- Record the model name, source dates, tested input, observed outcome and test summary location. Avoid secrets, session tokens, real bookings and private conversations.
- If a step fails, follow the design correction workflow and rerun it. If unresolved, describe the limitation and show what actually works. Structured fallback alone cannot demonstrate model use.
- Play the uploaded video signed out. Verify audible narration, readable UI and 5–7 minutes **per part**. Check the GitHub link signed out separately. One team member submits both links. Each student completes the individual peer evaluation.


**Code Generation review.** The implementation and isolated checks are recorded in aidlc-docs/construction/u01/code. The live model, secured laptop setup and recorded demo still require verification. See docs/operator-guide.md and the coverage map.
