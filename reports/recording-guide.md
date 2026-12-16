# BigRedRoutes final-project recording guide

## Current recording · December 15

Use the [6:35 D.C. walkthrough](chrome-demo-script.md) after the presentation. Update the older slide narration using the [presentation handoff](presentation-handoff.md). The first Qwen request in the new recording produced a five-stop preview. The traveler confirmed the save and reopened the same day. See the [Chrome evidence](../aidlc-docs/construction/build-and-test/build-and-test-summary.md#corrected-chrome-walkthrough) and [fresh Mac checklist](fresh-mac-verification.md). The older New York recording below is historical.

## Earlier recording · presentation first

Use the [eight-slide script](presentation-script.md) with the corrected results on source commit 8e538f8. Target 6:06, then play the 6:22 Chrome recording for about 12:28 in total. Record and check both sections independently against the 5–7 minute limits. Verify the team’s own reflections and use the actual delivery time.

## Release and evidence

The existing video predates 8e538f8. It shows the following Chrome journey. Separate corrected-source checks reached an in-memory preview and, in a different run, a live-model API save and reopen in temporary storage. Never narrate those outcomes as the same run.

## Recording cues

| Start | On screen | What to explain |
|---|---|---|
| 0:00 | Washington, D.C. · Saved day | Three visits are scheduled. The last ends at 4:55 p.m. The traveler wants one more museum before 6 p.m. |
| 0:24 | Local Qwen assistant | Enter “Add the National Museum of Natural History to my day.” The model must choose a place returned by the attractions tool. |
| 1:27 | Two successful tool calls | The Smithsonian reference lists 10 a.m. to 5 p.m. and free admission. The planner cannot add the visit under the existing constraints. It does not identify a single binding constraint. Discard the preview. |
| 1:55 | Switch to New York City | The December 19 architecture trip includes Bethesda Terrace, Grand Central Terminal and Bow Bridge. It has open time after 3:05 p.m. and a $25 food allowance within a $75 budget. |
| 2:27 | Saved-day assistant | Enter “Add the Museum of Modern Art to my day.” Keep the wait visible. |
| 3:15 | Structured fallback | Qwen cannot verify the request. The app shows no applied change. The three original stops remain. |
| 3:36 | Edit trip details | Open Revise a day. Protect each original visit, select Museum of Modern Art and preview the revision. |
| 4:11 | Compare the schedules | The structured planner moves Grand Central to 10:45 a.m. and Bow Bridge to 1:30 p.m. Lunch runs from noon to 12:45 p.m. MoMA runs from 3:15 to 4:55 p.m. |
| 4:48 | Map and travel | The daily estimate is $55 before transport and lodging. Check the first leg. The recorded options include a 43-minute walk and a 29-minute trip using the 6 train. The transit search shows scheduled estimates and does not validate the itinerary. |
| 5:21 | Review and save | Inspect the comparison, confirm the change and check the local save message. |
| 5:47 | Reopen the trip | Leave the trip, select it again and verify four visits, the museum time and the $55 estimate. |

## What the demonstration establishes

The D.C. example shows Qwen using real attraction results and the planner refusing a change. The New York example shows a model fallback followed by a **manually selected, structured revision** that was confirmed, saved and reopened. The model did not produce the saved four-stop revision. The live run does not establish reliability, complete-day coverage or benchmark performance.

For a retake, use a separate synthetic three-stop New York trip. The recorded trip now contains MoMA. If a model response or route differs, narrate what the app actually shows.

## Optional retake using the reviewed source

Follow the [operator guide](../docs/operator-guide.md), verify the newly staged release and protect launch credentials. Use an isolated synthetic trip. Briefly show Cornell context, then switch to General. Choose Washington, D.C., December 15, 2026, one day, one adult, Architecture only, Balanced pace, Interests ranking, 09:00–18:00, $75 budget, $25 food, a 45-minute meal break and no must-sees or travel anchors. Generate and save the baseline.

Ask “Add the National Museum of Natural History to my day.” The preview-only run took 38.83 seconds. A separate API trial produced a five-visit preview in 39.28 seconds and then confirmed and reopened the trip using a temporary database. Neither is browser footage. Only report what happens on screen. Review the source, constraints, time changes and cost. Confirm and reopen if valid. Demonstrate structured correction if necessary. Keep the actual failure visible. Update slide 4, slide 6 and their spoken passages if the footage changes.

The baseline Build and Test approval remains in the audit. The corrections have separate passing automated checks and documented open items including the blocked benchmark. The course stops before operational work.

### If the live flow diverges

Show the actual response. If Qwen is unavailable or cannot interpret the request, label the structured path as fallback. If a tool returns a candidate but validation rejects it, show the source and rejection together. Do not retry with edited wording during the recording to manufacture a success. Never invent tool calls, source facts, validator outcomes or a save.

## Final video checks

- Put the presentation first and demo second in one video. Keep each segment between 5 and 7 minutes. The demo recording created from this guide is the second segment, not the complete combined submission.
- Use audible narration, readable text and enough time to see the live application result. Include the actual model wait or label any edit clearly.
- Verify playback, audio and duration after export. Play the final video signed out. Separately verify the public GitHub repository URL. One team member submits both URLs on Canvas, and every student completes the individual peer evaluation.
