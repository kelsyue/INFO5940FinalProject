# U01 map workspace redesign

The user explicitly requests direct implementation and verification in this turn. Execute this scoped continuation without intermediate approval pauses. Existing setup-documentation edits and the unresolved audit merge conflict are preserved.

## Intent and existing feature inventory

Replace the long document layout with a light, full-viewport planning workspace. Keep all session/CSRF, health, cancellation, provisional interpretation, confirmation, saved-plan pagination/deletion/reset, grounded revision, travel anchors, TCAT, food, source evidence and validated save/reopen behavior. Existing APIs, database and deterministic scheduler remain unchanged.

Explore owns discovery and selection; My Itinerary owns the existing validated editor and generated timeline; Saved owns saved plans and session-only destination bookmarks. Keep panels mounted to preserve form/filter state. The Leaflet map stays mounted separately. Default geographic view is Cornell, with explicit catalog city choices and honest online Ithaca discovery. No invented local venues or prices.

## Constraints and design

- Desktop: 45/55 split, independent panel scrolling, accessible resize separator and collapse.
- Mobile: persistent map with draggable three-state sheet, safe areas, keyboard alternatives.
- Map: OSM tiles, category/numbered markers, zoom-based clustering, card synchronization, schematic stop connectors labeled as such, fit/recenter, fullscreen, standard/muted light styles, area search using existing recommendation endpoint.
- Discovery: compact cards, details/back, local search, online autocomplete and explicit selection, real catalog fee/duration filters, geometric distance labeled straight-line. Unknown transport, discounts and indoor status are never inferred.
- Itinerary: retain existing editor and revision APIs. Arbitrary saved-stop reorder/time mutation, trip-name persistence and share-link APIs do not exist. Do not simulate validated edits or claim persistence. Use existing budget/time/day/party controls, original protected revision and explicit new-plan flow.
- Bookmarks remain session-only in React memory to respect existing protected-storage design; no localStorage trip copies.
- Accessibility: native controls, tab keyboard navigation, focus visibility, keyboard resizing, reduced motion, status feedback and undo selection changes.

Story impact: discovery US-25, routing US-26, original planning/revision/save stories US-03/04/10–18/23. No new domain model or infrastructure. Existing approved security/resiliency/PBT configurations remain enabled. New pure filtering/clustering behavior needs meaningful regression/property coverage; unrelated cloud and data-migration obligations N/A.

## Execution

- [x] 1. Inspect application, API contracts, current tests and installed dependencies.
- [x] 2. Implement persistent map, compact discovery, session bookmarks and synchronized selection.
- [x] 3. Integrate tabs, responsive sheet, resizing and compact existing planning workflows.
- [x] 4. Add interaction regressions and run frontend build/tests and backend regression suite.
- [x] 5. Run rendered application at 1440, 1280, 1024, 768 and 390 pixels; inspect screenshots and fix issues.
- [x] 6. Record evidence, limitations and final verification in Build and Test and state.

Text workflow: inspect -> scoped UI implementation -> interaction checks -> rendered responsive verification -> report. Operations and publication are outside this request.
