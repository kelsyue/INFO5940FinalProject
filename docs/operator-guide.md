# BigRedRoutes on the demo Mac

Use the existing macOS account. Verifier is the app owner. The runtime runs as an ordinary user. No second account is needed. This is the setup procedure; a fresh-laptop walkthrough remains unverified. Stop at any failed check. Preserve the original workspace and ledger.

## Prepare the checkout

Use a Mac with Python 3.11, Node 22 and npm. From the repository root, run these in one terminal. Repeat the activation and exports in new shells.

~~~sh
python3.11 -m venv .venv
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD"
export PYTHONDONTWRITEBYTECODE=1
python -m pip install --require-hashes -r requirements.lock
npm ci --ignore-scripts
python scripts/check_environment.py
npm run build
npm test
python -m pytest -q --cov=backend.domain --cov-fail-under=80
~~~

The structured path works without a model. For the live demo install [Ollama for macOS](https://ollama.com/download/mac), start it and run `ollama pull qwen3:4b` once with team authorization. Verify with `ollama list`. For a bundled installation without a shell command, first set `export PATH="/Applications/Ollama.app/Contents/Resources:$PATH"`. The launcher probes the exact model and tool behavior on loopback. Keep Ollama private. Close any external tunnels and avoid recording credentials. Cloud inference is outside scope.

## Existing or interrupted setup

Before one-time provisioning, activate the checkout environment and check the current setup in an ordinary Terminal:

~~~sh
source .venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD"
export PYTHONDONTWRITEBYTECODE=1
python scripts/verify_runtime.py
~~~

If it prints `Storage and certificate checks passed`, skip the one-time setup below. If a release is already selected, run `python scripts/launch.py`. Otherwise stage and switch a first release under [Optional feed and release](#optional-feed-and-release). Verification checks workspace protection, audit prerequisites, the active certificate and storage integrity; it does not establish browser trust, model readiness or a valid selected release.

If verification fails, inspect the existing state before deciding what to retry. Check for `~/Library/Application Support/BigRedRoutes/workspace.sparseimage`, `volume.id`, `/Volumes/BigRedRoutes`, and certificate slots under `/Volumes/BigRedRoutes/private/tls`. Do not print private keys or Keychain passwords. A new Git clone does not reset these machine-level resources.

For a known existing workspace that is unmounted after a reboot, use its existing Keychain item to remount it, then repeat verification:

~~~sh
python -c "from backend.runtime.keychain import unlock; unlock()"
python scripts/verify_runtime.py
~~~

If remounting or verification fails, stop and inspect the reported failure. Do not delete the image, volume ID, databases, certificate slots or Keychain item to make setup run again. Only continue to first setup when there is no prior workspace or certificate state to preserve. Resolve a partial installation with operator review rather than restarting provisioning.

### Generic setup error

`Setup incomplete. Inspect existing workspace, Keychain and permissions before retrying.` is a generic exception message, not a diagnosis. `create --apply` refuses an existing mount, volume ID or image. `issue --slot a --apply` requires a verified workspace and refuses an existing slot directory. Both can therefore fail when setup already exists. `Log checks passed` confirms only the audit check.

Run `python scripts/verify_runtime.py` to check the current setup. If it passes, use the existing installation as described above. If it fails, preserve the resources and investigate that failure. Run each provisioning command separately and stop immediately on failure; do not continue to certificate issuance after a failed create. The generic message alone cannot establish the cause of a previous attempt.

## First setup after operator approval

Use this section only for a genuinely new installation after the [existing setup check](#existing-or-interrupted-setup). Check FileVault, disk space, project-specific paths and the existing login. The following actions change local state. Use a disposable machine or test image for destructive drills. Never run Python or the app with sudo. Default inspection can report incomplete setup on a new machine. Run each command separately and stop on failure.

~~~sh
python scripts/setup_macos.py
python scripts/setup_macos.py audit-instructions
~~~

Review the printed commands individually with the administrator. They create only the project audit directory and file below /Library/Application Support, add the current user’s append ACL and request the system append flag. Stop if any target already exists or has an unexpected owner. Do not grant ordinary write or read permission. Preserve at least 90 days of safe events. Verify denied read, overwrite, truncate, replacement and removal on a disposable equivalent before relying on this setup. Check append success as the ordinary user. An administrator handles retention and incident review separately.

~~~sh
python scripts/check_audit.py --append-test
python scripts/setup_macos.py create --apply
python scripts/setup_macos.py issue --slot a --apply
~~~

The create action provisions an encrypted sparse image in ~/Library/Application Support/BigRedRoutes, mounts it at /Volumes/BigRedRoutes and registers the workspace UUID and Keychain item. If interrupted, inspect image, UUID and Keychain state before retrying. Never regenerate over a prior installation. Check the printed localhost certificate fingerprint and expiry before authorizing user trust.

~~~sh
python scripts/setup_macos.py trust --slot a --apply
python scripts/setup_macos.py activate --slot a --apply
python scripts/verify_runtime.py
~~~

Renew before expiry with the unused slot b, then activate it, test the browser, and run `python scripts/setup_macos.py untrust --slot a --apply` for the old project certificate. Preserve a record of fingerprints. Inspect and retire inactive slot files before reuse. Never bypass a browser trust warning.

## Optional feed and release

The Verifier permits local use only. See [qualification](data-sources.md). While the workspace is mounted and the app stopped, put the authorized archive outside the repository and point TCAT_ZIP to its absolute path. The importer checks the reviewed digest. A changed feed needs renewed stop and applicability review before import. With no feed, continue using provider links.

~~~sh
python scripts/inspect_feed.py "$TCAT_ZIP"
python scripts/import_feed.py --permission-reviewed "$TCAT_ZIP"
~~~

Skip the two feed commands without a qualified feed. From a Git checkout run the following after the required build and tests. For a separate release audit, `python scripts/verify_candidate.py` also runs dependency audits with network access and reinstalls npm dependencies. Use a disposable clean checkout for that audit.

~~~sh
RELEASE="$HOME/Library/Application Support/BigRedRoutes/releases/candidate-$(git rev-parse --short HEAD)"
python scripts/build_release.py "$RELEASE"
python scripts/switch_release.py "$RELEASE"
python scripts/launch.py
~~~

For subsequent starts use only `python scripts/launch.py` in the activated checkout. The origin is https://localhost:8443. The launcher passes a short-lived one-use credential in the browser URL fragment and the app exchanges it automatically. A consumed or expired launch credential needs a restart. Sign out and stop via Control-C. Close a borrowed Ollama service yourself if desired. The encrypted workspace normally remains mounted after shutdown under the approved demo-laptop tradeoff. For offline maintenance remount using `python -c "from backend.runtime.keychain import unlock; unlock()"` and recheck runtime protection.

Verify startup with Ollama borrowed and absent, a port conflict, bad Keychain access, invalid TLS and lost audit rights on isolated resources. Check no other process is stopped. In the browser verify no TLS warning, keyboard focus, 200% zoom, narrow display, VoiceOver announcements and a successful private save. Repeat setup on the second Mac. Run the [demo](demo-scenarios.md).

## Measurements and recovery

- Run `BRR_LIVE_MODEL=yes python -m pytest -q tests/integration/test_model_live.py` with the model already running. Run `python scripts/benchmark.py --live` for warmed trials. Record every case, including fallback and failures. Each operation needs 19 of 20 valid results by 120 seconds with a 150-second ceiling. Measure cold startup and saturation separately. Compare health, catalog, list and selected-plan reads against two seconds at idle and saturation.
- For local data validation set BRR_TEST_INDEX to the absolute isolated qualified feed.sqlite path and run `python -m pytest tests/integration/test_feed_live.py`. This check is specific to the December baseline. Requalify it when data changes.
- Run `python -m pytest tests/backend/storage tests/backend/lifecycle tests/integration/test_faults.py` for isolated recovery. On disposable encrypted equipment save two synthetic plans, delete one, recover and check the survivor. Reset all, recover and check zero. Compare costs, source dates and constraints. Do not test deletion on real user data.
- In maintenance, stop the app. Run `python scripts/restore.py` to check snapshot age. The separate `python scripts/restore.py --replace-live` replaces live contents and may lose later saves. Require explicit operator authorization. Missing ledger, damaged store, changed source versions or invalid keys can block recovery. Preserve the volume for investigation. Never restore an older ledger or promise recovery after laptop loss.
- Stage each update in a new directory. Inspect the manifest and rerun qualification. Use `python scripts/switch_release.py --previous` for a compatible code rollback with the service stopped. Check environment dependencies against the prior lock. No database downgrade is supported.
- For teardown, stop the runtime, remove only project certificate trust as above and detach a remaining mount with `hdiutil detach /Volumes/BigRedRoutes`. Preserve the image, volume ID and Keychain item while recovery may be needed. Only after authorized permanent retirement remove the matching BigRedRoutes.workspace item in Keychain Access and retire the image and release directories. The independent audit retention requirement survives teardown.

## Updated startup flow

The launcher opens the browser with a short-lived one-use credential in the URL fragment. The frontend removes it immediately and exchanges it automatically. Do not share the launch URL. The encrypted workspace remains mounted on app exit so a normal restart can reuse it without another Keychain request. The signed-in macOS account can access the mounted workspace until it is unmounted. macOS may still request permission after reboot, unmount or a Keychain policy change. A logout or expired bootstrap requires restarting the launcher. This supersedes the earlier manual-code and automatic-detach instructions.

## Earlier online discovery and transit configuration (historical)

The following paragraph describes the initial integration; the current behavior is summarized below.

Online search sends destination and place queries to Photon, recommendations to an Overpass server, and map tile requests to OpenStreetMap. A traveler must choose the destination time zone and supply confirmed opening windows for online places. Existing local catalog entries without coordinates are not shown as markers. The optional local transit adapter is disabled by default. When a legally permitted and reviewed OpenTripPlanner graph is running on loopback port 8080 and its actual coverage has been verified, the operator may set BRR_OTP_ENABLED=yes, BRR_OTP_FEED_START, BRR_OTP_FEED_END and BRR_OTP_FEED_SOURCE before launch. Those values must reflect the actual feed. A live routing graph and transit results have not yet been verified; links to Google Maps remain available. Transit results do not automatically replan or validate existing itinerary times.

## NYC transit pilot update

The approved NYC pilot graph and OpenTripPlanner binary are installed locally under the BigRedRoutes application-support transit/nyc directory. When the graph, binary, metadata and Java are available and port 8080 is free, the launcher starts a loopback-only router and stops its own child at shutdown. If it cannot start, directions links remain available. One startup took 9.4 seconds and a scheduled NYC subway route was returned. MTA regular GTFS may omit temporary changes and is not realtime. The graph covers a limited feed interval and requires maintenance and requalification. Do not redistribute the MTA feed or graph without reviewing its terms.

## Optional scheduled journey service

Trip Topology is an optional third-party service for best-effort scheduled intercity journeys. Configure its API key as TRIP_TOPOLOGY_KEY in the local launch process using a private mechanism; never add it to source control, a document or chat. Without a key, search reports unavailable and provider links remain. The service receives the origin, destination, travel date and earliest departure when the user selects Find bus and flight options. It does not provide live fares, seat availability or guaranteed connections. Cornell campus access to the first listed station/airport must be checked separately. The integration includes mocked tests. See the later account update for the limited live evidence.

## Free journey account update

The user authorized a free Trip Topology account, and the anonymous provider identity and access token were stored as BigRedRoutes.TripTopology Keychain entries. The journey adapter reads the local access-token entry unless an environment override is configured. Tokens may expire and the provider's current registration documentation describes refresh and exchange; automatic refresh is not implemented. Do not share or commit credentials. A live Ithaca-to-New York search returned no options, while a Cologne-to-Tokyo test returned rail-and-flight results. An empty response is not evidence that service does not exist.


## Current travel and model behavior

The destination time zone is resolved from its coordinates. Online hours are source-reported and may be unknown or unsupported. Separate outbound and return journey searches use Trip Topology when configured; results are scheduled patterns rather than live prices or seat availability. Explicitly choosing an arrival or return departure carries a source-labeled timestamp to trip details. Review the displayed buffered windows and create a new itinerary to apply them. Existing manual windows remain available. Confirm real provider schedules and first/last-mile access separately.

The local model can propose a supported pace change or target a day revision; place additions must resolve to an existing catalog or selected place and still pass planner checks. Review interpreted changes and save only after confirmation. Unsupported language or unavailable models require correction or structured planning. Tool calls, results and performance must be demonstrated and documented with observed tests; a single passing probe is not the benchmark.


## Check the corrected build

Record the checkout hash, the absolute release directory chosen above and the visible result of launch separately. Compare the release manifest against the built checkout before recording. Never capture a launch token. The app can use the bundled Ollama executable even if check_environment reports a missing PATH entry. Use `python scripts/benchmark.py` for workload preflight. See [timing limitations](../aidlc-docs/construction/build-and-test/performance-test-instructions.md) before trying a live workload.

A fresh-laptop check must use another teammate’s unconfigured Mac. Record the OS, runtime versions, checkout, setup failures, browser trust, model readiness, a synthetic preview, confirmation, save and reopen, test counts and graceful shutdown. A clean dependency directory on the original Mac covers only installation and automated checks.
