# Presentation handoff for the new Chrome demo

The original PowerPoint and the earlier video remain unchanged. These are suggested adjustments for the presentation team. Keep the earlier D.C. rejection and New York fallback labeled as prior experiments if discussing them. The new video follows one different Washington itinerary throughout.

**Slide 1 · Sarah Park · 0:00–0:27**

Imagine you’ve planned a day of architecture in Washington. You’ve got four stops and lunch. Now a friend wants to add the National Museum of Natural History. You finish at five thirty, and the museum closes at five. Can you still fit it in? We built BigRedRoutes to answer that question before you change a trip you like.

**Slide 4 · Dyllan Hofflich · 1:59–2:51**

Suggested slide heading — “A lookup and a schedule answer different questions”

React collects the request. FastAPI queues it for a local model. The model calls a tool to find a candidate, and the server checks that its identifier really came from that lookup. A separate planner checks what fits.

We learned why we needed both steps. On an earlier Washington trip, the tool found the museum, but the planner couldn’t keep all our constraints. We discarded that preview. In the demo you’ll see a different day with room to rearrange four visits. The model still has to find the museum. The planner still has to make the numbers work. Ananya will explain how our definition of a useful day changed.

**Slide 6 · Ananya Jajodia · 3:41–4:23**

Suggested slide heading — “What worked and where we needed a fallback”

Our goal was to let someone change a trip with one sentence. Earlier, on a New York trip, Qwen couldn’t verify the Museum of Modern Art. We selected it by hand and used the structured planner. That fallback is useful, but it didn’t meet our goal for natural language.

In this Washington demo, Qwen finds the museum through the tool. The planner moves Lincoln to the morning and Jefferson to the evening. The traveler gets a choice before anything is saved. Kelly will explain what one success can tell us.

**Slide 7 · Kelly Yue · 4:23–5:16**

Suggested slide heading — “What we verified on one Mac”

The corrected build passed twenty-seven frontend tests and a hundred and three Python tests. Two optional checks were skipped, and Python issued one warning.

We tested confirmation separately with a temporary database. It kept the original until confirmation. In Chrome, we also saw the real model call the attractions tool twice. We saved the five-stop preview and reopened an identical day. That took about thirty-nine seconds to reach the preview. It tells us that one request worked.

We couldn’t score the benchmark. Every Washington admission in our catalog was free, so ten requests for a cheaper swap were impossible. The performance target and fresh-laptop check are still open.

**After slide 8**

Use the new 6:35 demo. At the original presentation target of 6:06, the combined runtime would be about 12:41. Check each part after recording the actual speakers. Keep each within 5–7 minutes. Confirm the team’s own reflections, review the final recording and check its link signed out before submission.
