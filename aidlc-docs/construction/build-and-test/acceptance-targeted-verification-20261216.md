# Targeted acceptance verification — 2026-12-16

## Scope and environment

User approved targeted verification across the six groups; no product change was authorized or made. Results are isolated synthetic/backend checks, not formal acceptance or physical-device evidence. Checkout HEAD `cf50c3a901a0273ca78adf35ce20a8c1d81380fc`; only acceptance-review documentation was modified or untracked during the run. The implementation, tests, config, scripts and lockfiles match previously tested submission `28d0d4a`. macOS 26.5.2 (25F84), Python 3.11.15, Node 26.11.1 and npm 11.20.0; dependencies were reused, not a fresh Node 22 installation. Test module SHA-256: `a84082d015ee834eed809a53a98dfdd11bb3af47d4a2e454a26ce405a453272b`. Source is reproduced below for independent review; it was run from an isolated temporary directory with synthetic fixtures and no public-provider calls.

## Execution and results

1. The first command pointed directly at `/private/tmp/test_brr_acceptance_20261216.py` using the repository as the working directory. Pytest collection failed before any test ran: `PermissionError: [Errno 1] Operation not permitted: '/private/tmp/codex-daemon-501'` and `1 error in 0.11s`. This was an environment/collection failure; it is retained and is not a product test pass.
2. Copied the same first 12 cases into an isolated temporary directory and ran:

```sh
env PYTHONPATH=/Users/jellies/Desktop/INFO5940FinalProject/src:/Users/jellies/Desktop/INFO5940FinalProject PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider --rootdir=/private/tmp/brr-acceptance-check-20261216 /private/tmp/brr-acceptance-check-20261216/test_acceptance.py
```

Result: **12 passed, 1 warning in 0.31s**; the warning was Starlette's deprecated httpx TestClient integration. The isolated directory avoided collection of the unrelated protected directory. Paths are the observed machine paths, not portable setup instructions.
3. Added seven distinct focused checks to the temporary module and ran only these new cases:

```sh
env PYTHONPATH=/Users/jellies/Desktop/INFO5940FinalProject/src:/Users/jellies/Desktop/INFO5940FinalProject PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider --rootdir=/private/tmp/brr-acceptance-check-20261216 /private/tmp/brr-acceptance-check-20261216/test_acceptance.py -k g_extra
```

Result: **7 passed, 12 deselected, 1 warning in 0.36s**, same deprecation warning. The final module below includes all 20 checks. The original first-run source did not yet include the seven appended functions; its contents otherwise match the first 12 functions below. Neither run included the skipped qualified feed or live model tests. The frontend suite was not rerun because no frontend changes were made.

4. Added a separate exact scheduling-boundary check and ran:

```sh
env PYTHONPATH=/Users/jellies/Desktop/INFO5940FinalProject/src:/Users/jellies/Desktop/INFO5940FinalProject PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider --rootdir=/private/tmp/brr-acceptance-check-20261216 /private/tmp/brr-acceptance-check-20261216/test_acceptance.py -k scheduled_visits
```

Result: **1 passed, 19 deselected, 1 warning in 0.23s**, with the same deprecation warning. This checks that actual generated and validated synthetic visits stay within the default and increased buffered windows, complementing the earlier window-boundary check.

## Targeted case results

| Case | Result | Direct observation and limitation |
| --- | --- | --- |
| `test_g1_mode_requires_campus_and_general_rejects_campus` | Pass | Three campus values accepted; missing Cornell campus and General campus rejected; General references empty. No complete browser flow. |
| `test_g1_contract_bounds` | Pass | Endpoints and out-of-range counts, budget, empty interests and invalid pace checked. No field-level UI or date-span input coverage. |
| `test_g1_increased_buffers_narrow_intersection` | Pass | One-day 12:00/17:00 boundaries and increased arrival/departure buffers checked in memory. No UI disclosure. |
| `test_g2_registry_rejects_unregistered_names` | Pass | Five synthetic prohibited tool names rejected; not an exhaustive security review. |
| `test_g3_reference_mode_and_known_providers` | Pass | NYC reference entries and DC unsupported connection checked from bundled catalog; not a live source or UI test. |
| `test_g3_transfer_equality_and_unknown` | Pass | 15-minute equality passes, one minute short fails, missing departure/access returns unknown with synthetic legs; no actual feed. |
| `test_g4_catalog_metadata` | Pass | Both catalogs have 12 or more unique IDs with city, name, nonempty tags, duration and source date/HTTPS; no independent source freshness or visible browsing check. |
| `test_g4_budget_and_unknown_fee` | Pass | Known per-person/group totals, unknown-fee incompleteness and food-over-budget contract rejection. No UI labels. |
| `test_g5_unauthorized_reads_and_csrf` | Pass | Authenticated listing, absent-CSRF reset rejection and logged-out listing rejection in TestClient. No physical system permissions. |
| `test_g5_missing_resource_error_has_no_stack` | Pass | One unknown itinerary returns 404 without traceback or `/Users/` path; other errors not covered. |
| `test_g6_duplicate_online_identity_rejected` | Pass | Contract rejects duplicate online place IDs; no provider/browser flow. |
| `test_g6_timezone_validation` | Pass | Invalid zone rejected and New York zone accepted at contract boundary; no real destination-provider check. |
| `test_g_extra_import_corrupt_and_missing_preserve_prior` | Pass | Corrupt archive and missing tables fail while preserving a synthetic previously imported database. |
| `test_g_extra_import_expansion_limit_preserves_prior` | Pass | Archive containing 65 entries fails the entry-count limit and preserves the synthetic prior database; this does not test byte-size expansion or genuine feed permission. |
| `test_g_extra_allowlisted_tools_depend_on_mode` | Pass | General/DC and Cornell/NYC expose the expected registered tool names. Does not demonstrate enforced wall-clock termination. |
| `test_g_extra_registry_rejects_fabricated_id` | Pass | Unknown attraction ID rejected and not grounded. Does not prove all prompt-injection defenses. |
| `test_g_extra_cross_origin_session_mutation_blocked` | Pass | Cross-origin reset attempt receives 403 in TestClient. |
| `test_g_extra_duplicate_selection_rejected` | Pass | Duplicate interest and must-see IDs rejected by contract. |
| `test_g_extra_route_gap_boundaries_and_unknown` | Pass | Synthetic exact stop-gap fit/conflict/missing-deadline cases behave as asserted; not live routing or whole-trip validation. |
| `test_g_extra_scheduled_visits_honor_increased_buffers` | Pass | Generated and validated visits fit both default and increased confirmed-arrival/departure boundaries on synthetic fixtures. |

## Remaining evidence and gates

These checks establish the specified US-04.2 boundary and buffer calculation and narrow other matrix gaps. No status is promoted on an aggregate count; the US-04.2 decision is based on its specific assertion. The original NFR-02 workload remains blocked; historical amended failures and the separate corrected amended pass remain unchanged. Qualified-feed source/permission, live provider and router behavior, actual native TLS trust, complete keyboard/screen-reader journey, separate fresh-Mac setup, physical protected restore and 90-day retention remain unverified. The [human verification instructions](acceptance-human-verification.md) identify prerequisites and exact steps. No Operations work was performed. Product changes require a separately approved plan and code review. The Build and Test results and matrix require separate user/team review; approval of the test record does not itself constitute formal scenario acceptance.

## Reproducible synthetic test module

Save the following as `test_acceptance.py` in an isolated directory and run from the repository root with its virtual environment and `PYTHONPATH=src:.`; replace the observed temporary path in the commands above with the saved file's absolute path. The test module must stay outside production code and uses pytest temporary directories.

```python
from datetime import datetime, timezone
from types import SimpleNamespace
import time
import pytest
from pydantic import ValidationError
from tests.backend.strategies import trip
from backend.domain.windows import window
from backend.domain.transfers import select
from backend.domain.costs import totals
from backend.sources.catalog import catalog, references
from backend.contracts.trip import OnlinePlace
from backend.tools.registry import Registry
from tests.backend.api.test_sessions import client


def test_g1_mode_requires_campus_and_general_rejects_campus():
    with pytest.raises(ValidationError): trip(mode='Cornell',campus=None)
    for campus in ('North','West','Central'):
        assert trip(mode='Cornell',city='NYC',campus=campus).campus == campus
    with pytest.raises(ValidationError): trip(mode='General',campus='West')
    assert references(trip(mode='General',city='DC')) == {'events': [], 'links': [], 'connection': ''}


def test_g1_contract_bounds():
    for patch in ({'days':1,'adults':1,'budget':2500}, {'days':5,'adults':4,'budget':30000}):
        assert trip(food=0, **patch)
    for patch in ({'days':0}, {'days':6}, {'adults':0}, {'adults':5}, {'budget':2499,'food':0}, {'budget':30001}, {'interests':[]}, {'pace':'Fast'}):
        with pytest.raises(ValidationError): trip(**patch)


def test_g1_increased_buffers_narrow_intersection():
    original=trip(arrival='12:00',departure='17:00')
    assert window(original,0)==(780,930)
    assert window(trip(arrival='12:00',departure='17:00',after=75,before=105),0)==(795,915)


def test_g2_registry_rejects_unregistered_names():
    for name in ('shell','exec','book','fetch_url','write_file'):
        r=Registry(trip(), [], {}, lambda: {}, time.monotonic()+5)
        with pytest.raises((ValueError, KeyError)): r.call(name, {})


def test_g3_reference_mode_and_known_providers():
    ref=references(trip(mode='Cornell',city='NYC',campus='West'))
    assert {'TCAT','OurBus','Campus-to-Campus','ITH Airport'} <= {x['name'] for x in ref['links']}
    assert all(x['status']=='reference-link' and x['url'].startswith('https://') and x['checked'] for x in ref['links'])
    assert 'No supported Cornell–DC connection' in references(trip(mode='Cornell',city='DC',campus='West'))['connection']


def test_g3_transfer_equality_and_unknown():
    depart=datetime(2026,12,14,9,25,tzinfo=timezone.utc)
    def leg(minute):
        return [('a','b',datetime(2026,12,14,8,55,tzinfo=timezone.utc),datetime(2026,12,14,9,minute,tzinfo=timezone.utc),'synthetic')]
    assert select([leg(10)],depart,0)==leg(10)
    assert select([leg(11)],depart,0) is None
    assert select([leg(10)],None,0) is None
    assert select([leg(10)],depart,None) is None


def test_g4_catalog_metadata():
    for city in ('NYC','DC'):
        venues=catalog(city)
        assert len(venues)>=12 and len({v.id for v in venues})==len(venues)
        for v in venues:
            assert v.city==city and v.name and v.tags and v.duration>0
            assert str(v.source.url).startswith('https://') and v.source.checked


def test_g4_budget_and_unknown_fee():
    t=trip(adults=2,budget=7500,food=2500)
    assert totals(t,[SimpleNamespace(venue=SimpleNamespace(fee=4000))])==(6500,13000,True)
    assert totals(t,[SimpleNamespace(venue=SimpleNamespace(fee=None))])==(2500,5000,False)
    with pytest.raises(ValidationError): trip(budget=2500,food=2501)


def test_g5_unauthorized_reads_and_csrf(tmp_path):
    c=client(tmp_path)
    assert c.get('itineraries').status_code==200
    csrf=c.headers.pop('x-csrf')
    assert c.post('local-plans/reset',json={'confirmation':'incorrect'}).status_code==403
    c.headers['x-csrf']=csrf
    assert c.delete('session').is_success
    assert c.get('itineraries').status_code==401


def test_g5_missing_resource_error_has_no_stack(tmp_path):
    c=client(tmp_path)
    r=c.get('itineraries/does-not-exist')
    assert r.status_code==404
    assert 'Traceback' not in r.text and '/Users/' not in r.text


def test_g6_duplicate_online_identity_rejected():
    place=OnlinePlace(id='osm_node_1',name='Museum',lat=40.7,lon=-74)
    with pytest.raises(ValidationError): trip(places=[place,place])


def test_g6_timezone_validation():
    with pytest.raises(ValidationError): trip(timezone='Not/A_Zone')
    assert trip(timezone='America/New_York').timezone=='America/New_York'


def test_g_extra_import_corrupt_and_missing_preserve_prior(tmp_path):
    import zipfile
    from tests.fixtures.gtfs_builder import feed
    from backend.sources.gtfs_import import build
    good=feed(tmp_path/'good.zip'); build(good,tmp_path)
    original=(tmp_path/'feed.sqlite').read_bytes()
    corrupt=tmp_path/'corrupt.zip'; corrupt.write_bytes(b'not a zip')
    with pytest.raises(zipfile.BadZipFile): build(corrupt,tmp_path)
    assert (tmp_path/'feed.sqlite').read_bytes()==original
    missing=tmp_path/'missing.zip'
    with zipfile.ZipFile(missing,'w') as z: z.writestr('agency.txt','agency_timezone\nAmerica/New_York\n')
    with pytest.raises(ValueError): build(missing,tmp_path)
    assert (tmp_path/'feed.sqlite').read_bytes()==original


def test_g_extra_import_expansion_limit_preserves_prior(tmp_path):
    import zipfile
    from tests.fixtures.gtfs_builder import feed
    from backend.sources.gtfs_import import build
    good=feed(tmp_path/'good.zip'); build(good,tmp_path)
    before=(tmp_path/'feed.sqlite').read_bytes()
    too_many=tmp_path/'many.zip'
    with zipfile.ZipFile(too_many,'w') as z:
        for n in range(65): z.writestr(f'{n}.txt','header\nvalue\n')
    with pytest.raises(ValueError): build(too_many,tmp_path)
    assert (tmp_path/'feed.sqlite').read_bytes()==before


def test_g_extra_allowlisted_tools_depend_on_mode():
    general=Registry(trip(),[],{},lambda: {},time.monotonic()+5)
    cornell=Registry(trip(mode='Cornell',city='NYC',campus='North'),[],{},lambda: {},time.monotonic()+5)
    assert {x['function']['name'] for x in general.specs()}=={'attractions','constraints','validate'}
    assert {x['function']['name'] for x in cornell.specs()}=={'calendar','providers','transit','attractions','constraints','validate'}


def test_g_extra_registry_rejects_fabricated_id():
    venues=catalog('DC')
    r=Registry(trip(),venues,{},lambda: {},time.monotonic()+5)
    with pytest.raises(ValueError): r.call('attractions',{'ids':['invented-place']})
    assert not r.grounded and r.outcomes[-1]['status']=='rejected'


def test_g_extra_cross_origin_session_mutation_blocked(tmp_path):
    c=client(tmp_path)
    r=c.post('local-plans/reset',json={'confirmation':'anything'},headers={'origin':'https://attacker.invalid'})
    assert r.status_code==403


def test_g_extra_duplicate_selection_rejected():
    with pytest.raises(ValidationError): trip(interests=['art','art'])
    with pytest.raises(ValidationError): trip(must=['natural','natural'])


def test_g_extra_route_gap_boundaries_and_unknown():
    from backend.domain.route_validation import check_route
    d=datetime(2026,12,15,15,0,tzinfo=timezone.utc)
    end=datetime(2026,12,15,15,30,tzinfo=timezone.utc)
    r={'start':'2026-12-15T10:00:00-05:00','end':'2026-12-15T10:30:00-05:00','duration':1800,'legs':[{'mode':'WALK'}]}
    assert check_route(r,d,end,'feed',['2026-12-01','2026-12-31'],'America/New_York')['status']=='fits'
    assert check_route({**r,'end':'2026-12-15T10:31:00-05:00','duration':1860},d,end,'feed',['2026-12-01','2026-12-31'],'America/New_York')['status']=='conflicts'
    assert check_route(r,d,None,'feed',['2026-12-01','2026-12-31'],'America/New_York')['status']=='unverified'


def test_g_extra_scheduled_visits_honor_increased_buffers():
    from backend.domain.schedule import plan
    from backend.domain.validation import validate
    venues=[v.model_copy(update={'fee':0,'tags':['art'],'hours':('09:00','18:00'),'duration':30,'zone':'A'}) for v in catalog('DC')[:8]]
    for after,before,lo,hi in ((60,90,780,930),(75,105,795,915)):
        t=trip(days=1,first=('09:00','18:00'),last=('09:00','18:00'),arrival='12:00',departure='17:00',after=after,before=before,fuller_day=True)
        result=validate(plan(t,venues,{},'v'),venues)
        assert result.days[0].visits
        assert all(lo <= v.start < v.end <= hi for v in result.days[0].visits)

```
