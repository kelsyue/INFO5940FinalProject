# BigRedRoutes

## INFO 5940 final presentation script

**For the new 6:35 Washington demo**, use the [updated passages for slides 1, 4, 6 and 7](presentation-handoff.md) with slides 2, 3, 5 and 8 below. The original script follows for reference.

**Target time 6 minutes and 6 seconds.** The speaking order below is a suggestion. Each person has two slides. Times start with the title slide. Allow a short pause at each handoff.

## 1. BigRedRoutes

**Sarah Park**  (0:00–0:27)

You’ve picked three stops for a Saturday in New York. A friend wants to add the Museum of Modern Art. Can you keep all three visits, take a real lunch break and stay under seventy-five dollars?

We built BigRedRoutes to answer that question before anyone changes a trip they already like.

## 2. A Cornell trip starts before the first attraction

**Sarah Park**  (0:27–1:14)

We chose travel because a small change can upend a student’s entire day. Leaving Ithaca means getting from campus to a departure point, allowing time to board and working around Cornell’s calendar. Even a published break can’t tell you whether you have an exam.

Our goal was to let travelers change one part of a trip without rebuilding the rest. Cornell mode adds campus and calendar context. General mode starts with the destination and available hours. Both give the traveler a schedule to review. Dyllan will explain what the model contributes.

## 3. When does Qwen need a tool?

**Dyllan Hofflich**  (1:14–1:59)

People say things like, “Take it easy and keep the museum.” A language model can interpret a preference and connect a place name to a specific record. We chose local Qwen through Ollama so trip instructions stay on the laptop. Optional online searches still send query details to providers.

In an early test, Qwen took forty-three seconds to interpret a relaxed pace. We asked for a tool call and got none. Pace could be set directly. For place additions, we decided to require evidence from the attractions tool.

## 4. Why the planner declined the D.C. request

**Dyllan Hofflich**  (1:59–2:51)

We built one application with seven work packages. React collects requests. FastAPI queues them for Qwen. A separate scheduler prevents a model error from overriding a budget or timing check. A small catalog keeps the lookup manageable, but it can miss places. The backend checks that the selected ID came from that request.

In the recording, two lookups found the Smithsonian museum. Its listed closing time was five, just five minutes after our last visit. The planner searched for a schedule that kept the stops, hours and budget intact. It found none. We discarded the preview. Ananya will explain why we also changed how the planner uses time.

## 5. Why three stops left the afternoon empty

**Ananya Jajodia**  (2:51–3:41)

We used Codex as our coding agent and followed AWS AI-DLC version one point zero point one. One design review started with a simple observation. The morning looked great, but the afternoon was empty. Our old rules capped a balanced day at three stops, even when there was room for more.

We reopened requirement twelve and user story eleven. We approved a design that compares how much usable time each schedule covers. Codex then regenerated the affected files. A balanced day now allows up to five visits and includes rest time. We show long gaps because the search can still miss alternatives.

## 6. Where the traveler took over in New York

**Ananya Jajodia**  (3:41–4:23)

Our vision was to turn an everyday request into a revision the traveler could approve. We delivered that only in part. In the recorded New York trip, Qwen couldn’t verify MoMA. The traveler had to select it directly and protect the original visits.

Moving Grand Central to ten forty-five opened time for lunch at noon and a hundred minutes at MoMA. We confirmed the change and reopened the trip. It came to fifty-five dollars for food and admission. Kelly will explain what we verified separately.

## 7. What the corrected build established

**Kelly Yue**  (4:23–5:16)

The corrected build passed twenty-seven frontend tests and a hundred and three Python tests. Python skipped two checks and issued one warning. A simulated test covered saving and reopening.

We also tested the corrected API with live Qwen and a different Washington trip. After two lookups, the preview added a fifth stop in thirty-nine seconds. The original held until we confirmed. We reopened all five stops in a temporary database. The video shows the earlier browser run.

We also caught a problem with our benchmark. Every Washington attraction in our catalog was free, so ten requests for cheaper visits were impossible. We stopped before scoring. Our response-time target remains unverified.

## 8. What we would change about AI-DLC

**Kelly Yue**  (5:16–6:06)

The best part of AI-DLC was the pause before generation. It made us decide what a useful day meant and gave us a way to test it.

The hardest part of the process to track was which documents were current. We approved the fuller-day design, but the user story still said it was a proposal. Next time, we’d test one real request while writing the story. We’d also change the framework so each approval flags conflicting documents and records which build the team tested.

In the demo, watch who finds the museum, who checks the schedule and who decides to save.

---

*At the end of slide 8, switch directly to the 6:22 Chrome demo. The combined recording should run about 12:28.*
