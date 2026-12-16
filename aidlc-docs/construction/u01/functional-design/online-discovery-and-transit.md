# U01 design change — online discovery, map and transit

**Status:** Discovery, map display, local time zones and a limited NYC transit pilot are implemented. Source availability and verification against the trip schedule remain limited. See the dated refinements and Build and Test evidence.

## Experience and sources

Replace the fixed NYC/DC picker with search and explicit selection of a destination with a distinguishable name, region, country, coordinates and IANA time zone. Use free Photon search for destinations and named attractions. On selecting interests, use bounded Overpass queries over OpenStreetMap data to show a separate recommendation carousel. The must-see search can find places online within the selected destination and add or remove them. Prevent stale results and deduplicate by stable provider identity. Public services may be unavailable or throttle usage; debounce, cache where permitted, bound queries and provide useful errors. The public Nominatim service must not be used for autocomplete. Preserve the existing local NYC/DC catalog when online discovery is unavailable.

Show the selected attractions together on an interactive map, and the scheduled stops by day once planned. Markers need labels and accessible list equivalents, not color alone. Identify places with missing coordinates. Use an OpenStreetMap-compatible tile source with visible attribution and applicable provider and caching terms. Preserve verified local photos; use additional imagery only when reuse permission and attribution are known. Missing imagery receives a labeled placeholder.

For consecutive stops, display public-transit and walking options inside the app where an applicable router produces a result. Evaluate local OpenTripPlanner with permitted, current OSM and GTFS data for NYC first, then DC if feasible. Test actual memory and startup with Ollama on the demo laptop; no region is supported until an actual route, data rights and requested date are verified. Display route steps, origin/destination, scheduled departure and arrival, transfers, source, freshness and realtime status. For unsupported regions, dates or service failures, offer a labeled Google Maps directions link. A link does not supply an internal route or verified duration. No paid AI model or paid service is required by this design; public services have no guaranteed availability.

## Contracts and planner

Use a versioned destination object with provider, stable identifier, display name, coordinates, region/country, IANA time zone and source stamp. Migrate or map existing NYC/DC saved trips without silent loss or rewriting. Represent attractions with stable provider identity, destination, name, optional coordinates, categories, source timestamp, optional photo and credit, and independently sourced nullable fee, opening hours and duration. Missing fee is unknown, never free. Missing hours remain unknown. Estimated duration must be labeled. Treat existing explicit user confirmations as user-provided and known closures as authoritative.

Represent each leg with stop identifiers, mode, local date/time and zone, ordered steps, duration and source/coverage status when available. Link-only and unavailable are explicit states without fabricated times. When route times are used for scheduling, request them for the relevant stop order and departure window, then revalidate activity windows, hours, costs and revisions. If a leg cannot be verified or supported by an acceptable disclosed estimate, show its feasibility as unknown and request review. Bound candidate sets and route requests so combinatorial searches cannot create unlimited external queries. Do not claim optimality or real-time routing without evidence.

Preserve trip-wide no-repeat constraints, pace caps, partial-plan explanations, saved plans, protected stops and unaffected revision days. Use destination-local IANA zones and DST-safe comparisons. Cornell events and TCAT retain their appropriate local service dates. Do not imply Cornell intercity transit to newly searched destinations. Keep the existing USD budget explicitly labeled pending separate design of foreign currencies and conversion; unknown foreign prices cannot become invented USD values.

## Safety and failure behavior

Providers return untrusted content. Validate IDs, coordinates, dates, text, URLs, response size and timeouts through configured allowlisted adapters. The model may call bounded typed tools, never unrestricted URLs. Preserve source identity and status; neither model nor provider data alone makes missing hours, fares or routes confirmed. Store only permitted normalized trip data and necessary provenance under existing local encryption and authorization; no raw searches, chats or credentials in logs. Online requests may expose search text and selected route endpoints to providers. Explain the online dependency and identify external Google Maps links. Do not request device location automatically. Update CSP for reviewed map resources without weakening HTTPS, sessions, CSRF, audit or storage safeguards.

## Validation

Confirm provider and photo licenses, attribution, query limits and caching rights. Test NYC, DC and a non-US destination, same-name ambiguity, no results, missing data, timeout/rate limits, offline behavior and map accessibility. Verify date-specific NYC transit using an authorized feed and actual stop-to-stop route before labeling it supported; test unsupported dates and fallback. Evaluate DC after confirming feeds and resources. Test time zones/DST, old-trip migration, save/reopen/revise, source changes and no repeats. Update Build and Test only with actual observed results. Document current endpoint and map-provider selection at implementation time.

Sources: https://photon.komoot.io/ ; https://wiki.openstreetmap.org/wiki/OSM_Server_Side_Script ; https://operations.osmfoundation.org/policies/nominatim/ ; https://operations.osmfoundation.org/policies/tiles/ ; https://www.opentripplanner.org/ ; https://docs.opentripplanner.org/en/latest/Container-Image/ ; https://developers.google.com/maps/documentation/urls/get-started

## Implementation refinement

The first provider adapter uses a five-kilometer recommendation radius, a maximum of 50 returned raw elements, a maximum of ten Photon search results and five-minute cache buckets. These are initial bounded implementation choices, not guarantees of complete coverage. The current fallback constructs Google Maps transit/walking links from stop names and the supported city label. Those links can be ambiguous and do not validate the displayed travel estimate. Online venue use in planning, mapping and actual in-app routing remain to be implemented. This refinement does not add a new requirement or user story.

## Provider response and recommendation refinement

Provider responses are capped at 1 MiB and retrieved with explicit connection and total-read limits. The existing local itinerary editor displays a separate carousel of catalog attractions matching selected interests while online planning integration is being developed. Selecting a recommendation uses the same must-see selection as the catalog. This is an incremental implementation and does not change requirements or stories.

## Implementation refinement — explicit time zone and place snapshots

For newly searched destinations, a traveler selects the destination IANA time zone explicitly until a verified coordinate-to-time-zone provider is integrated. This prevents silent use of Eastern time and is labeled as user-provided. Online selections are stored as bounded trip-specific snapshots with source, coordinates, an estimated visit duration and unknown fee/hours. Hours require explicit traveler confirmation before scheduling. The backend validates snapshot data and does not treat it as verified source evidence. Existing NYC/DC records remain valid. These choices refine FR-02, FR-11 and US-25, rather than establishing the automatic time-zone resolution originally planned.

## Map implementation choice

The implementation uses Leaflet with OpenStreetMap standard tiles, visible attribution and an accessible place list. Only saved, user-selected online places with coordinates are mapped until existing catalog coordinates are verified. The map requests tiles from OpenStreetMap and works only with network access. This is an incremental design choice affecting presentation, not a new requirement or story.

## Transit adapter refinement

The optional OpenTripPlanner adapter calls only a fixed loopback GraphQL endpoint when an operator explicitly configures feed coverage and source metadata. It is disabled by default. Route results are displayed on demand as guidance and do not change or validate planner travel estimates. No transit area is claimed supported before a live graph and its data are verified. A directions link remains available on failure. This refines transit presentation but does not add a requirement or story.

## Travel estimate limitation

During the initial integration, inter-stop gaps remain coarse planner estimates. Any day with multiple stops including an online place explicitly warns that the gap and feasibility are unverified. An OpenTripPlanner display does not replace the gap or certify the plan. This preserves the existing requirement to disclose estimates and limitations.

## NYC pilot startup refinement

The approved local NYC pilot stores its reviewed OpenTripPlanner graph, verified router binary and feed metadata in the local application-support directory. When present, the app launcher starts a loopback-only router, waits for its port, and terminates only the router it started on shutdown. A conflicting port or failed router leaves transit unavailable and preserves the directions fallback. The regular MTA feed is scheduled data and excludes most temporary changes. This implements the existing transit stories and does not add a new requirement.

## Existing catalog map coordinates

For existing NYC/DC places, map coordinates are maintained separately from the historical catalog so old saved plans remain valid. Only name- and city-matched OpenStreetMap results are included. Locations that could not be confidently matched stay unmapped and are identified to the user. The map and optional transit lookup use these coordinates as approximate location data, not as guarantees of entrances or route feasibility. This implements existing map/transit requirements and adds no new requirements or stories.

## Model boundary refinement

Natural-language interpretation may not replace the selected destination, its coordinates, its time zone or the online place snapshots. These fields must come from the traveler and the bounded discovery flow. The user may explicitly edit them in the structured form before planning. This enforces the existing provenance and anti-hallucination requirements and does not add a new story.

## Recommendation fallback

When Overpass times out or returns an HTTP error, use a single location-biased Photon search based on the first selected interest, restrict results to ten kilometers, and label the result as a limited fallback. This keeps requests bounded but can return fewer or less complete matches than category-based discovery. This refinement affects the existing US-25 recommendation behavior without adding a new story.

## Automatic destination time zone

The destination selector no longer asks the traveler to choose a time zone. The backend resolves an IANA time zone from selected destination coordinates using the locally installed timezonefinder data and returns it with search results. If a zone cannot be resolved, selection is disabled with a clear error rather than assuming Eastern time. Existing saved time zones and the two bundled cities remain compatible. Geographic boundary data can be approximate and should be verified for border cases.

## Traveler feedback — departure, duplicates, attraction information and model reliability

Trip details capture outbound travel date, earliest departure time and origin. Cornell mode uses the selected campus in Ithaca, while General mode accepts an origin. Return travel date and earliest return departure are optional. The existing destination and activity windows stay distinct. Provider links and source-supported local TCAT schedules support travel research, but without reliable date-specific flight and intercity inventory the system must explicitly mark the bus/flight combination unverified and must not invent segments or availability. Broader actual multimodal routing remains incomplete until licensed APIs and compatible data are available.

Deduplicate online attraction results using normalized names and proximity while preserving similarly named places far apart. Do not duplicate an already-selected attraction from a separate result or local catalog when confidently matched. For the High Line, add a curated free-admission entry with the NYC government source; its hours remain unknown until the traveler verifies them because the official current schedule was not accessible. More generally keep online missing hours and admission unknown and show a source link for verification. The user requests automatic admission lookup, which needs a source adapter beyond simple search and remains an open task.

Model readiness should tolerate one transient tool-probe failure and must distinguish a model outage from an invalid interpretation. Food requests are interpreted only through validated preferences and sourced suggestions; never claim meal recommendations have been delivered when no such list exists. Preserve structured fallback and bounded model tool calls.

## Daily food request refinement

A narrow request for food or restaurant suggestions for each day triggers bounded nearby OpenStreetMap recommendations near the first scheduled stop on each day. Results are suggestions, not reservations, scheduled meals or costs. Failures and missing coordinates are reported per day. Other natural-language requests continue through the local model. This refines the requested US-25 behavior without implying that unverified meal schedules are known.

## Catalog compatibility after admission update

The High Line admission addition changes the catalog hash. Recognize the immediately previous catalog hash by computing it without the newly added entry, so unchanged saved plans can still be validated and revised. Continue checking every saved visit against the current catalog and all existing source and security checks. This preserves FR-20 and US-19; no new requirements or stories are added.

## Food suggestions persistence

A recognized request for daily food suggestions persists the preference with the saved trip. Suggestions are looked up anew and may vary or be unavailable. No restaurant, price or opening time is saved as verified solely from a search result. This implements the updated food-request story and does not add a new requirement.

## Model output repair refinement

+If a model response is not a valid proposal, the single allowed repair requests JSON constrained by the proposal schema from the local model. The original deadline and validation boundaries remain, and structured output does not authorize invented destination or venue facts. This supports existing FR-15 and US-03 without adding a requirement.

## Attraction detail lookup

When a traveler adds an online place, retrieve the corresponding public OpenStreetMap feature by validated element type and numeric ID. Preserve bounded opening_hours, fee and charge tags with the place snapshot and source link. Show reported values as community-contributed, possibly stale information, not verified official hours or a universally applicable price. The traveler must confirm a date-specific usable window before scheduling. Missing or unavailable tags remain unknown. Do not fetch arbitrary websites, interpret complex hours as a schedule or convert a currency without verified rules. This refines FR-11 and US-10/US-25.

## Travel input integrity

The model may not silently modify the traveler-provided origin, travel dates or departure times. These values remain explicit form inputs. This preserves the existing requirements for user-confirmed travel facts and does not add a new story.

## Optional scheduled intercity journey provider

Evaluate the free Trip Topology API for dated air and ground combinations. When an operator supplies an API key privately in the application process environment, a user-triggered request sends the chosen city-level origin, destination, date and earliest departure to the provider. The backend uses a fixed HTTPS endpoint, validates and bounds requests and responses, and never exposes or logs the key. Display actual returned ride labels, modes, endpoints and local times, and disclose that the results are best-effort scheduled patterns with unknown fares, live availability and final airport access. Empty or ambiguous results do not prove no service. If no key or provider error occurs, explain unavailability and retain provider links. Cornell campus-to-city/airport access is not assumed by a city-level result. This refines FR-05 and US-06 without replacing existing TCAT source checks.

## Free journey credential storage

The team approved creating the free Trip Topology account. Store its access token and refresh identity in the existing macOS Keychain. The backend reads the access token for user-initiated journey search and does not disclose it to the browser or log. An environment variable remains an optional override. If Keychain access or token refresh is unavailable, report that journey search is unconfigured. This refines FR-05, FR-19 and US-06 without adding a new requirement.


## Form feedback, food requests and transit presentation (December 14)

Report specific actionable invalid fields and known constraint violations without disclosing internal errors. Recognize ordinary requests for food or restaurants without requiring a daily qualifier; show sourced nearby suggestions for each itinerary day, with loading and unavailable states, and label them as unscheduled and excluded from estimates. Do not silently claim other free-text instructions were applied. Present available intercity and local transit as readable, accessible route cards with distinct legs, origin and destination, source and limitations; preserve unavailable states and provider caveats.


## Availability warnings and requested activities

Show availability in place-selection cards using the same date, opening-hours freshness, closure, duration and activity-window rules as the planner; distinguish known conflicts from unavailable or unverified information. Online details require source checks. For food requests, try to add a sourced restaurant to each requested day as an actual visit, using interpretable reported hours, the existing windows, estimated duration, capacity, travel and budget rules. Never present uncertain hours as user verification or invent an open time. Clearly identify days where no suitable sourced place could be scheduled. Other natural-language requests still require validated model interpretation; explain requests that could not be applied.

The meal lookup considers at most 24 nearby candidates per day within three kilometers of its search center, checks bounded public place details, and only interprets a limited weekday/time subset of OpenStreetMap hours (including 24/7). Unsupported syntax, stale hours, source failures, unavailable capacity and conflicting constraints produce explicit unscheduled-day notices. Hours and estimated travel still require confirmation. Candidate search broadens the Photon fallback to 50 results; no claims of global coverage or live availability are made.

## Approved submission-readiness design · December 15, 2026

**Status: design approved December 15, 2026; implementation and test status are recorded separately.** This section supersedes earlier conflicting design descriptions, including suggestions-only meals, mandatory user-entered destination time zones and unqualified claims that transit validates a schedule. Retain earlier entries as historical decisions.

### Outbound and return journeys

Capture each direction separately: origin, destination, local travel date and earliest departure time. Cornell outbound starts at the chosen campus area in Ithaca and return ends there; General uses the entered origin. Display that city-level provider journeys do not include a verified campus-to-station or airport leg. Search each direction independently using the approved fixed provider integration, without inventing route legs, fares, seats, real-time status or connections. Identify the provider, date and source limitations, and show a useful external fallback when the source is unavailable or returns no matches. Empty results do not establish that no service exists.

For any chosen provider option, show the actual endpoints, dated departure and arrival with their applicable offsets or named local time zones. A choice is a provisional source-backed option, not a booking. Ask the traveler explicitly to confirm which arrival and departure anchors apply to sightseeing before using them. Preserve manual activity windows when no supported choice exists. Detect inconsistent dates, reversed chronology, a first activity before confirmed arrival plus the existing after-arrival buffer, or a last activity after confirmed departure minus the existing before-departure buffer. Explain the affected field or date and the available adjustments. Never silently alter a confirmed window, a selected route or an existing saved plan. Cross-midnight and zone changes require aware timestamp conversion; if a local time cannot be resolved unambiguously, request correction.

An outbound travel date and a sightseeing start date are distinct; similarly, a return date may be later than the last sightseeing date. Do not assume that the outbound and return legs begin or end in the same local time zone. Retain the user's explicitly entered activity windows and the default 60-minute arrival and 90-minute departure margins, or larger user choices. Source schedules are not asserted to be real-time, and selecting an option does not prove campus access or transfer feasibility.

### Discovery, map and source safety

Keep destination and must-see search, approximate place coordinates, date/window availability warnings, and sourced restaurant requests. An unavailable warning requires supported hours and a known conflict; unknown, stale or unsupported hours remain unknown. Online facts carry a source and checked date; unknown prices remain unknown. The NYC local transit pilot and external walking/transit links remain in the map section. A displayed inter-stop route is guidance until its source, date and travel duration have been used by an explicit validation flow; otherwise the itinerary must disclose that its gaps are estimates. Other destinations degrade to labeled directions links. No global data coverage or guaranteed routing is promised.

### Acceptance examples

- For a confirmed noon arrival and 60-minute buffer, the first day's activities begin no earlier than 13:00; for a 17:00 confirmed departure and 90-minute buffer, the last activity ends by 15:30. Intersect both restrictions on a single-day trip.
- A return search sends the reversed endpoints and the entered return date/time; an empty response offers a fallback and does not imply no service.
- A route crossing midnight or a time-zone boundary displays the correct local dates and compares aware instants; ambiguous local input is not silently guessed.
- A place with no reliable hours is labeled unknown; a source-supported conflict is warned on its selection card. No selected place appears twice in a new itinerary.


## Approved tool-grounded revision direction · December 15, 2026

For a saved itinerary, the traveler selects one day and may ask the local model to add a place from the existing permitted catalog or selected-place snapshot. The model must call the registered attractions tool and choose an identifier returned by a successful call in the same request. The tool returns bounded source records; their text is untrusted data. An invented or unreturned identifier, absent tool result, malformed response, timeout or unavailable model must not be presented as a successful grounded revision. Show a clear structured fallback. Do not silently reinterpret unsupported parts of a request.

A grounded choice is a proposal, not a verified schedule. Deterministic revision and validation enforce the selected day, confirmed windows, hours, budget, pace, duplicate prevention, protected stops, unchanged other days and travel anchors. Unknown source data remain unknown. Display the real tool outcome and source information, the before/after diff and unresolved issues. A preview does not save: explicit traveler confirmation is required. Never claim the model used a tool when it did not. Existing structured operations and deterministic meal behavior remain available.

The local gateway and allowlisted registry retain their deadlines, six-call limit, one repair and existing privacy boundaries. The existing validate tool checks the baseline only and must not be portrayed as validating a proposed revision. Initial scope is a place already present in the permitted catalog or selected trip places; online discovery remains a separate user-triggered operation.


### Model interaction and structured recovery detail

For the narrow saved-day addition, use a small place-choice response contract instead of asking Qwen to reproduce the whole trip. Expose the bounded attractions lookup as a no-argument tool in that interaction; the model can request existing candidates without knowing their IDs. The backend still checks every proposed ID against successful request-local results. A traveler can instead select an existing catalog or selected place directly through a structured revision control; deterministic validation and save confirmation are identical. These details refine FR-15/16/18 and US-03/15–18/23 without adding requirements or stories.


## Selected route gap check — implementation review
For a source-backed returned route, the server compares dated route times and duration with the submitted adjacent-stop gap and configured feed coverage, reporting fits, conflicts or unverified. This does not change the itinerary, guarantee service, validate every leg of the trip, or persist a route. Missing or inconsistent data is unverified. UI results are invalidated if stop context changes. Live feed and device acceptance remain open.
