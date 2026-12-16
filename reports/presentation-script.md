# BigRedRoutes
## INFO 5940 final presentation

**Part 1 runs about 6:10.** Start the clock on the title slide. The 730 spoken words allow time for handoffs at about 125 words per minute. Read only the paragraphs under each slide. The italic cues are for rehearsal.

| Time | Speaker | Slides | Focus |
|---|---|---|---|
| 0:00–1:23 | Sarah Park | 1–2 | The travel problem and our goal |
| 1:23–2:58 | Dyllan Hofflich | 3–4 | How Qwen and the scheduler divide the work |
| 2:58–4:32 | Ananya Jajodia | 5–6 | Design approval and the revised day |
| 4:32–6:10 | Kelly Yue | 7–8 | What we verified and what we would change |

## 1. BigRedRoutes

**0:00–0:31 · Sarah Park**

*Emphasize the closing time. Pause after the question.*

Imagine you’re spending a day exploring Washington’s architecture. You’ve picked four stops, and a friend asks to add the National Museum of Natural History. Your last visit ends at five thirty. The museum closes at five.

Could you still fit in ninety minutes there without losing a stop or skipping lunch? That’s the question we built BigRedRoutes to answer.

## 2. A Cornell trip starts before the first attraction

**0:31–1:23 · Sarah Park**

*Point out the switch to General mode. Hand off to Dyllan.*

We chose travel because a small delay can derail a trip from Cornell. Miss your connection in Ithaca by five minutes and you can lose the whole morning. And a break on Cornell’s calendar doesn’t tell you when your last exam ends.

Our goal was to let someone change one detail without rebuilding the trip. Cornell mode helps you plan the departure from Ithaca. For this trip we’re already in Washington, so we use General mode. We have seventy-five dollars and the time from nine to six. We save the four stops first so we can compare the schedules. Dyllan, how do we turn a sentence into a change we can trust?

## 3. What can Qwen decide?

**1:23–2:07 · Dyllan Hofflich**

*Contrast a preference with a named place. Pronounce Qwen like “Kwen.”*

A language model can translate everyday phrases into the settings our planner understands. If I say “take it easy,” Qwen can suggest a relaxed pace. If I ask for a particular museum, we need evidence that the place exists in our catalog.

We run Qwen three through Ollama to keep model prompts on the Mac. That means speed depends on the laptop. Optional map and travel searches still contact outside providers. For a museum, we give Qwen a tool that can read the catalog but can’t change the trip.

## 4. How the planner checks Qwen’s suggestion

**2:07–2:58 · Dyllan Hofflich**

*Point to the two successful tool calls, then the hours and fee.*

In our local app, React sends the request to FastAPI. It queues the job for Qwen. Chrome shows two successful lookups. The Smithsonian listing says ten to five, with free admission. The server checks that Qwen chose an identifier the tool actually returned.

A separate scheduler checks hours, travel, breaks and cost so a model mistake can’t override those rules. On an earlier Washington trip, the lookup worked, but the planner couldn’t fit the museum. This time we started with a different itinerary. Ananya, how did we decide what makes a good schedule?

## 5. Why we changed the three-stop limit

**2:58–3:46 · Ananya Jajodia**

*Pause on the change from three to five visits.*

We started with a day that passed every timing check and left most of the afternoon empty. We’d capped a balanced day at three visits. We went back to requirement twelve and user story eleven and asked how much of the traveler’s available time the plan actually used.

At the design gate in AWS AI-DLC, we approved a planner that compares schedules and allows up to five visits with rest between them. Then we asked our coding agent, Codex, to change only the affected files. The search has limits, so we flag long gaps.

## 6. How the museum fits without losing a stop

**3:46–4:32 · Ananya Jajodia**

*Follow the revised column from Lincoln to Jefferson. Hand off to Kelly.*

Look at Jefferson. It moves from nine in the morning to five ten. Lincoln moves up, and Natural History takes the twelve thirty slot. Lunch stays at eleven. We finish at five fifty, with all four original visits and the same twenty-five dollars for food and admission.

That meets our goal for this request. On an earlier New York trip, Qwen couldn’t verify the Museum of Modern Art. We had to choose it by hand. Our one-sentence goal still has limits. Kelly, what did we verify after the preview?

## 7. What we verified on one Mac

**4:32–5:20 · Kelly Yue**

*Pause after “one observation” to distinguish it from the benchmark.*

We confirmed the change in Chrome, saw the local save receipt, left the trip and reopened it. The same five visits came back. In a separate API test, we checked that the original stayed intact until confirmation.

Our automated tests passed, with two Python skips and one warning. Chrome took about thirty-nine seconds to show the preview. That’s one observation. Ten benchmark cases asked for cheaper Washington stops, but every admission was free and food cost was fixed. The original workload stopped before timing. Later amended tests included failures and, after a correction, passed 20 of 20 cases in each operation. That does not pass the original requirement. Fresh Mac setup remains unverified.

## 8. What we would change about AI-DLC

**5:20–6:10 · Kelly Yue**

*Finish on the decision to save. Start the separate Chrome demo at 0:00.*

AI-DLC made us explain the empty afternoon before we approved more code. That review changed what we tested. The hardest part was keeping the documents in sync. We later corrected a story that still called the approved design a proposal.

Next time, we’d test one real request at story review. Asking which admission fee we could cut would have exposed the benchmark problem earlier. We’d add a check at each gate that flags conflicting documents and links test results to the build we tested.

Now watch who finds the museum, who makes time for it and who decides to save.

---

**Transition to Part 2.** Start the 6:35 Chrome recording immediately after Kelly’s last line. Its clock starts at zero. The two parts together should run about 12:45. Time the team’s delivery separately and keep each part between five and seven minutes.

**Rehearsal check.** The Chrome recording shows the Washington trip. The earlier Washington and New York attempts are separate examples. The 39 seconds measure one request through preview. The original 40-case benchmark stopped before any timed trials; later amended workload results are separate. Re-time the updated script. Confirm the reflections match your own experience before recording.
