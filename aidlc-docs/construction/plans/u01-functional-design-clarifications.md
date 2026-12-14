# BigRedRoutes · U01 follow-up

Reviewed in Construction. Q1 matches A, Q2 selects B and Q3 matches C. The local-only decision supersedes the earlier cross-device request. All reasons are present.

## Question 1 — Getting a trip on a second device (original Q3)

Signing in on a second laptop requires access to the trip data there. The approved MVP keeps data and credentials on one laptop. Which scope should we build?

A) Keep the final project local. After local authentication, show only that owner’s saved trips with city, dates and last update. Defer cross-device access. This preserves the current deployment and recovery plan.

B) Require account sign-in and automatic access across devices in this release. Reopen the single-laptop requirements and architecture first, including where shared data lives, authorization, deletion, recovery and offline behavior.

C) Support a manual encrypted transfer between laptops instead. This requires new import, copy ownership and deletion rules. It does not provide automatic sign-in access.

X) Other (please describe)

[Answer]: Keep the final project local for now. User should be able to see their saved trips and seitch between them. We want to keep things simple for the MVP.

## Question 2 — What makes a TCAT transfer reasonable? (original Q2)

A) Within the traveler’s time window, minimize elapsed journey time, then prefer fewer transfers. Require every leg, interchange location and minimum connection time to be supported by applicable data. Allow any number of verified changes within the search deadline. Exclude loops and unverifiable connections. If needed, show a verified direct ride or, when none exists, show unknown and link to TCAT.

B) Apply the same checks, but prefer fewer transfers when the trip takes at most 10 minutes longer than the fastest verified journey. This can trade a little travel time for easier navigation.

X) Other (please specify the tradeoff and the evidence required)

[Answer]: We prefer option B since we want to maximize the traveller's experience. If the trip can be completed within 10 minutes of the fastest time, just with fewer transfers then this would be more preferrable.

## Question 3 — When a traveler skips the ranking preference (original Q4)

Both choices offer “More of my interests” and “Less travel.” Hard constraints always come first. This preference ranks activity plans, separately from the campus bus search.

A) Require an explicit choice before generating a plan. Explain each choice in the form.

B) Allow skipping. Show the suggested default of less travel for relaxed days and more interest coverage for balanced or packed days. Let the traveler override it.

C) Allow skipping. Default to interest coverage, then shorter travel for all paces.

X) Other (please describe)

[Answer]: Allow skipping, but default to covering interests first. We want to make sure the traveller's interests get covered to the best of your ability unless they say that they don't want that.
