# Map workspace redesign and verification

## Delivered behavior

The application now uses a light, full-viewport 45/55 planning-and-map layout. Explore, My Itinerary and Saved stay mounted so navigation preserves form values, search, filters and independent scroll state. The map stays mounted separately. The desktop panel can be resized with pointer or arrow keys and collapsed. Mobile uses a draggable, three-position sheet with click/keyboard alternatives and safe-area support. The primary action stays visible in the half and expanded sheet.

Explore defaults to Cornell/Ithaca and uses the existing discovery service. New York and Washington retain their actual catalogs and credited photographs. Compact cards support same-panel details/back, bookmarking, selection and undo. Autocomplete uses the existing authenticated search endpoint. Filters cover known admission cost, visit duration, category and straight-line campus distance; sorting uses relevance, cost, distance or visit duration. Unknown costs are not treated as free. Live Ithaca discovery returned Museum of the Earth and Johnson Museum of Art during verification, with unverified costs and estimated visit durations explicitly identified.

The persistent Leaflet map uses the existing OpenStreetMap tile provider, muted/standard light styles, category markers, numbered selections/stops, zoom-based clustering, card/marker highlighting, previews, zoom/recenter/fullscreen and area search. Area results are filtered to the selected map area. Dotted connections are labeled as schematic; they are not claimed as street routes. Attribution stays visible above the mobile sheet.

My Itinerary retains the existing date, party, budget, food, interest, pace, ranking, schedule, hour-confirmation and travel-anchor controls. Detailed forms, source evidence, travel queries and revision tools use progressive disclosure. Day tabs expose the original timeline; a map selection reveals the matching day. Cost/time summaries use existing plan values. Confirmation and protected save/reopen remain unchanged. Copy trip summary copies plain text, never the private launch URL. Saved contains existing stored trips and session-only place bookmarks. Session opening also uses the light design.

## Preserved boundaries

No backend, API contract, database, migration, domain scheduler, source catalog, identity or credential code changed. Existing cancellation, provisional model preferences, grounded revisions, wider-scope confirmation, pagination, delete/reset confirmation, recovery receipts, food suggestions, TCAT/provider references and source/partial-plan warnings remain available. New frontend code uses the existing React, Leaflet and Icon component; no repository dependency or lockfile changes.

## Verification

| Check | Observed result |
|---|---|
| Production build / TypeScript | Passed with `npm run build` |
| Frontend suite | 36 passed across 13 files |
| Backend suite | 103 passed, 2 optional live checks skipped; existing TestClient deprecation warning |
| Planner domain coverage | 93.59%, above the existing 80% threshold |
| Formatting / whitespace | Targeted Prettier check and `git diff --check` passed; package has no separate lint script |
| Interaction regressions | Tab/form/map retention, selection add/remove/undo, bookmarks, filtering, keyboard tabs/resizing and cross-day map selection passed |
| Property tests | Cluster partition conservation and distance invariants: fast-check, seed 5940, 100 runs each, shrinking retained |
| Browser engine | Installed Chrome via temporary Playwright; no browser dependency added to the project |
| Desktop/tablet viewports | 1440×1000, 1280×1000, 1024×1000 and 768×1000 checked |
| Phone viewport | 390×844; half, expanded, collapsed and drag transitions checked |
| Overflow | Document dimensions matched each viewport; no page-level vertical or horizontal overflow |
| Map interactions | City recenter, markers/cards, clusters, style, zoom, Cornell recenter, drag/area search, fullscreen, panel collapse/expand and keyboard resize passed |
| Synthetic round trip | Generated a one-day D.C. itinerary, confirmed, saved and reopened the same four stops through actual APIs and SQLite |
| Text sharing | Copy trip summary succeeded in Chrome |
| Accessibility | axe-core WCAG 2 A/AA and 2.1 AA scan found zero violations on the tested Explore, My Itinerary and Saved views |
| Browser runtime errors | None in completed checks |

The backend launch/socket test initially failed inside the execution sandbox and passed outside it. Browser recentering was corrected to avoid competing Leaflet animations. Responsive assertions allow normal subpixel map rounding after resizing; tab changes do not recreate the map.

Browser checks used isolated temporary synthetic databases and the real FastAPI application through a local TestClient bridge supplying the secure production origin. No real saved trips, Keychain entries, trust settings or production security checks were changed. This does not establish a fresh-laptop install, native browser TLS trust, live model reliability, VoiceOver acceptance or the outstanding performance benchmark. Live model and qualified-feed optional tests were not enabled for this run.

## Screenshots

- [Before: original long-form application](screenshots/before-1440.png)
- [After: Cornell/Ithaca default](screenshots/after-cornell-1440.png)
- [After: desktop 1440](screenshots/after-1440.png)
- [After: desktop 1280](screenshots/after-1280.png)
- [After: desktop 1024](screenshots/after-1024.png)
- [After: tablet 768](screenshots/after-768.png)
- [After: phone expanded](screenshots/after-390.png)
- [After: phone half-sheet](screenshots/mobile-half-390.png)
- [After: itinerary and map](screenshots/itinerary-1440.png)

Screenshots show real application content and synthetic test selections. They do not claim provider completeness or independent schedule verification.

## Integration limits

- The current API cannot persist arbitrary stop order, per-stop arrival/departure edits, custom trip names or public share links. These controls are not simulated. Existing validated revision and trip-window controls remain; the interface explains these limits. “Less travel” is the existing ranking preference, not a globally optimal route guarantee.
- Transportation schedules, campus travel times, indoor/outdoor classification, student discounts and car-free accessibility are not present as reliable per-place filter data. They are not invented. Existing TCAT and transit/provider tools remain available in the itinerary details.
- “Between classes” limits the estimated visit itself to 60 minutes; travel time is additional. “Under $20” filters known admission only. The existing daily trip-budget minimum remains $25 per person. Straight-line distance is not a walking distance or travel-time estimate.
- Place bookmarks last for the current signed-in UI session. Persisted itineraries continue to use protected server storage; no localStorage copies were introduced.
- OSM tiles, autocomplete and nearby discovery require provider/network availability. Catalog planning and explicit errors remain available during provider failures. Some catalog entries lack coordinates and cannot have map markers.

## Local release

The final build is staged at `~/Library/Application Support/BigRedRoutes/releases/candidate-map-workspace-20261216-final`. Its release manifest was verified. The previously running release is preserved and has not been switched or terminated to avoid losing unsaved browser work.

After saving any current work and stopping the old launcher with Control-C, run from the activated repository terminal:

```sh
export PYTHONPATH="$PWD/src:$PWD"
python scripts/switch_release.py "$HOME/Library/Application Support/BigRedRoutes/releases/candidate-map-workspace-20261216-final"
python scripts/launch.py
```

## Extension applicability for this change

| Rules | Result and scope |
|---|---|
| SECURITY-01, 03–09, 11–15 | Compliant within UI scope: protected persistence and secure API boundary retained; no browser storage copies or credential disclosure; existing CSP tile allowlist, confirmation, source labels, error handling and integrity checks retained |
| SECURITY-02 | N/A: no production network intermediary introduced; bridge is temporary test equipment |
| SECURITY-10 | Compliant: no repository dependency changes; existing lockfiles retained |
| RESILIENCY-01, 03–07, 10, 15 | Compliant within scope: local workload unchanged; checklist/evidence, existing release verification/rollback mechanism and health controls retained; discovery failure states and existing deadline-bound API adapters reused |
| RESILIENCY-02, 08–09, 11–14 | N/A to this UI change: no availability target, cloud topology, scaling, recovery architecture or data-lifecycle change; existing restore limitations remain |
| PBT-01, 03, 07–10 | Compliant: new geometric/partition invariants identified and tested with constrained generators, fixed seed, shrinking and example-based interaction coverage using existing fast-check/Vitest |
| PBT-02, 04–06 | N/A: no new inverse serialization, idempotent service, replacement algorithm or persistent state-machine contract; bookmark/undo transitions have example regressions |

No claim of universal compliance or new team approval is made. The pre-existing merge conflict in `aidlc-docs/audit.md` remains unresolved, with both histories preserved. No commit, push or Operations work was performed.
