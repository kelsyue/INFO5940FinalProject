# Browser workspace

## Current review · December 15, 2026

AppShell.tsx keeps pending preferences separate. Apply transfers pace, interests and ranking only. Discard and fallback leave the original editor intact. Workspace.test.tsx covers each path. AssistantRevision.tsx explains the lookup limit. RevisionReview.tsx submits Keep selections for every visit.

## Earlier implementation record

AppShell.tsx holds the active selection and ephemeral credentials. SessionGate opens the private client. SavedTrips and TripEditor share a responsive grid with JourneyPanel and DayCards. RevisionReview previews a single day. ConfirmationDialog uses the browser dialog and focuses Cancel. Status text reports a pending snapshot. See tests/frontend for component and state checks. Interactive controls use data-testid attributes. The real keyboard, mobile zoom, screen reader and focus after browser shutdown still require observation.

## Interface changes · December 14, 2026

The trip editor uses a full-width layout, with a collapsible vertical navigation and a compact trip-details area when the itinerary is shown. The must-see section supports text search, suggested area filters, a carousel and selection controls. Location cards and itinerary stops show a locally stored, credited photograph where one is mapped; otherwise they show a labeled city illustration. Only NYC and DC are supported. The standalone confirmation checkbox was removed from the form, while the existing activity-window contract still needs separate acceptance verification.

The source checkout contains seven mapped photos, including a Lincoln Memorial image added after the active candidate-design-06 release. The staged candidate-design-07 includes that image. Most locations still use the shared illustration; more accurately matched photos remain outstanding.

## Location photography update

All 24 current NYC and DC catalog venues now have a distinct local image mapping in the source checkout. Images are individually credited with a source and license in image-credits.json and displayed with source links in the app. The files obtained from Wikimedia are resized previews. The city illustration remains a fallback for future unmapped venues. Existing requirements and user stories are unaffected by this presentation change.

## Startup update · December 14, 2026

The startup screen automatically exchanges the one-use credential supplied by the launcher in a URL fragment and clears that fragment. If the credential is missing or expired, the user is instructed to restart. The approved tradeoffs and operating instructions appear in the infrastructure design and operator guide.

## In-progress directions fallback

The checkout contains external transit and walking directions links between consecutive stops, with an explicit unverified-route notice. The running release does not include this change. These links do not represent in-app transit routing or verified travel durations.

## Online search and map implementation

The checkout includes Photon destination/place search, Overpass recommendation retrieval, selection of online must-sees, traveler-selected time zones, an attributed Leaflet map, confirmation of online-place windows, and Google Maps directions links. Selected online places with coordinates appear on maps; the original catalog entries lack map coordinates. The optional in-app transit button is available for stops with coordinates, but no local graph or regional feed is yet verified. Online-provider and visual browser reliability remain unverified.

## Destination and travel layout update

Destination search is at the top of trip details, with quick city choices. The must-see search wording no longer uses the word online. In-app transit lookup and external transit/walking directions appear together between stops, retaining unverified-route warnings. This is a presentation refinement of US-25 and US-26; requirements and stories do not require changes.

## Map travel and automatic time zone

The traveler no longer selects a time zone. The server resolves the destination zone using local geographic data. Inter-stop travel options are grouped by day below the map instead of inside the day cards. The automatic-zone change affects FR-02, NFR-03 and US-25, and those documents were updated. The placement change does not add a new requirement or story.

## Travel, food and attraction feedback

The checkout adds optional outbound/return travel dates and earliest times, with Ithaca campus or a General-mode origin. Provider links are references only; no actual intercity bus/flight combination is produced. Search removes nearby duplicate names and filters matching local catalog results. A recognized request for food suggestions every day looks up suggestions near each day's first stop; the preference is saved, suggestions are unscheduled, and hours/prices must be checked. The revised UI and live provider availability still require browser verification.

## Attraction details and intercity journey integration

Selecting an online place retrieves its OpenStreetMap hours and admission tags when available. Those community-reported values are displayed with uncertainty and do not replace user-confirmed scheduling windows. The journey panel can request scheduled air and ground combinations from Trip Topology when TRIP_TOPOLOGY_KEY is provided privately to the application process. It identifies provider limitations and actual endpoint names. The no-key state offers existing provider links. A key has not been configured and no real provider journey has been verified.


## Current workspace and review state — December 16, 2026

The frontend uses a persistent map and responsive workspace, request status and explicit proposal review. Route cards report checks against the supplied stop gap where data supports it; they do not establish real-time service or validate the entire trip. Session bookmarks disappear after the session, and arbitrary stop ordering, direct stop-time editing, persistent trip names and public share links are unavailable. A full current-build rendered-browser, keyboard and VoiceOver acceptance check remains open.


## Readable proposed changes — code review pending

Proposal review renders supported changed fields with readable labels and before/after values, resolves place names only when sources agree, labels unknown IDs and preserves unknown detail as escaped text. Duplicate effect/diff entries are displayed once. This changes presentation only; confirmation, underlying planner results, model and persisted data are unchanged. Generated-code and Build and Test decisions remain pending.
