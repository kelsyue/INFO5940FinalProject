# U01 online discovery and transit code-generation plan

The user requested code generation for the files affected by the updated design. Work is scoped to the previously recorded online discovery and transit amendment. Preserve the active release and existing user data. Check off steps as completed; unchecked steps include partially implemented work or missing verification. See the review below.

- [x] Implement bounded Photon and Overpass provider adapters with safe error handling and test them.
- [x] Expose authenticated discovery endpoints and test provider failures, validation and security boundaries.
- [x] Expand destination and attraction contracts with stable IDs, coordinates, local time zones, source metadata and compatible old-plan handling.
- [ ] Implement online destination search, must-see selection and interest-based recommendations in the frontend with accessible loading and failure states.
- [ ] Implement attributed map and selected/scheduled attraction markers with accessible list alternatives.
- [ ] Integrate externally sourced venues into planning, persistence, model tools and revision validation without inventing hours, costs, time zones or route information.
- [ ] Evaluate and implement an actual supported OpenTripPlanner transit pilot with authorized applicable regional feeds; test laptop resources and route validity. Implement labeled Google Maps directions fallback for unsupported legs.
- [ ] Verify old trips, date/time zones, unknowns, offline behavior, privacy, no-repeat scheduling, frontend/build/backend and live source integration.
- [ ] Update code summaries, Build and Test and handoff with actual results and limitations. Stage and verify a release without disrupting active unsaved work.

## Initial partial progress (historical)

Photon and bounded Overpass adapters and authenticated discovery endpoints have been created. The adapters use a five-minute cache bucket and return a safe 503 for HTTP failures. Mocked provider tests pass, but endpoint authorization/error tests, full source behavior, response-size limits and live recommendation reliability remain open, so the first two steps are not checked off. One live Photon search returned 10 results; a live Overpass recommendation request timed out. The existing itinerary cards now offer labeled Google Maps transit and walking links between consecutive NYC/DC stops, with no claim that the schedule has been verified. In-app routing, online trip integration, the map and the rest of the plan remain open. Nothing was deployed or switched.

## Intermediate progress (historical)

Provider response reads are limited to 1 MiB. Tests cover invalid and oversized responses, session authorization and provider failure. The trip editor includes an interest-based carousel using the existing NYC/DC catalog with a shared must-see selection. A full backend run passed 61 tests with two skipped. Fourteen frontend tests and the frontend build passed. Online search and recommendations are still not connected to the editor or planner. Global destinations, map, persistence and in-app routing remain incomplete. The latest checkout has not been staged or switched. The prior Overpass live timeout remains unresolved.


## Current review · December 15, 2026

The source and endpoint paths now have bounded requests, status handling, authorization checks, timezone and snapshot tests. See test_discovery.py, test_sessions.py and test_online_journey.py. The editor, map and transit UI exist. The open boxes retain broader requirements that still lack full evidence, including assistive technology, legacy snapshots on devices, actual routed-duration validation, pilot resource limits and release switching. See the [current coverage map](../u01/code/coverage-map.md#discovery-and-routing-evidence) for the specific gaps.
