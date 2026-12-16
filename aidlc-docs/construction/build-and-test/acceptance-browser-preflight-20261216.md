# Playwright verification preflight and independent backend checks — 2026-12-16

## Approved scope and stop condition

The user approved the [real-application Playwright plan](../plans/acceptance-playwright-verification-plan.md). At preflight, `lsof -nP -iTCP:8443 -sTCP:LISTEN` reported a Python process, PID 62700, listening on both 127.0.0.1:8443 and [::1]:8443. Per the approved plan, the isolated browser application was **not launched**, port/origin was not changed and the existing process was not stopped. A sandboxed `ps` identification attempt returned `operation not permitted`; the process identity beyond the lsof listing is not established. No screenshot, Playwright run, application harness, product build, Ollama call, network provider call or native-trust verification was performed. Installed Chrome/Ollama directory presence and missing project Playwright packages were planning observations, not runtime readiness evidence.

User-requested independent, isolated backend checks were feasible without binding port 8443. The test module below used FastAPI TestClient and synthetic fixtures, **not** a browser or a production protected launch. HEAD was `cf50c3a901a0273ca78adf35ce20a8c1d81380fc` with acceptance documentation changes only. `git diff --name-only 28d0d4a HEAD -- src tests config scripts requirements.lock package-lock.json` returned no paths. Environment: macOS 26.5.2 (25F84), Python 3.11.15, Node 26.11.1 and npm 11.20.0. Source SHA-256: `28973206c11595edeedab50fea40fc9af8b7459e3a583fef2f68512e631f9fb8`.

## Independent test execution

From the repository root, a temporary test module was run with:

```sh
env PYTHONPATH=/Users/jellies/Desktop/INFO5940FinalProject/src:/Users/jellies/Desktop/INFO5940FinalProject PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider --rootdir=/private/tmp/brr-acceptance-independent-2218 /private/tmp/brr-acceptance-independent-2218/test_independent.py
```

Result: **6 passed, 2 warnings in 0.34s**. One warning is the existing Starlette/httpx TestClient deprecation. The other is a duplicate `stop_times.txt` warning generated while creating an unused intermediate synthetic archive; the tested `25h.zip` was rebuilt with a single entry for each file. No genuine GTFS feed was used. None of these results verifies actual provider data, screen rendering, a production security control or a real model.

| Scenario | Case | Observation and limits |
| --- | --- | --- |
| US-12.2 | `test_scenario_12_2_null_fee_incomplete` | Null fee remains null; known food subtotal and group subtotal are returned with incomplete status. UI presentation remains unverified. |
| US-07.2 | `test_scenario_07_2_oversize_archive_preserves_prior` | A sparse test file exceeding the 64 MiB archive limit was rejected and a previously imported synthetic database remained byte-identical. Other unsafe/corrupt/missing cases retain earlier evidence. |
| US-08.3 | `test_scenario_08_3_25h_and_missing_feed_info` | Synthetic 25:00/25:20 trip, no feed_info, retains service date and resolves to expected aware UTC instants from service data. This is not a live qualified feed. |
| US-08.3 | `test_scenario_08_3_dst_invalid_local_times` | Ambiguous and nonexistent Eastern local clock inputs are rejected. |
| US-22.2 | `test_scenario_22_2_denies_cross_origin_and_no_csrf` | Cross-origin and no-CSRF reset requests rejected in TestClient; full threat and actual protected-machine controls remain unverified. |
| US-20.2 | `test_scenario_20_2_reset_requires_confirmation` | Invalid reset confirmation rejected, valid confirmation accepted and synthetic API remains usable. No browser cancel or physical restore exercised. |

## Remaining work and review

The [acceptance matrix](acceptance-scenario-matrix.md) links these observations and distinguishes full scenario evidence from partial. The original NFR-02 workload remains blocked; historical targeted-v2 and initial targeted-v3 failures and the later corrected amended pass remain distinct. Real UI, actual live-model browser use, native browser trust, fresh-Mac installation, qualified feed, protected restore and human accessibility remain unverified. No product changes or Operations work occurred.

To continue the approved browser plan, the owner should save any work in the process using 8443 and stop its own launcher normally (for the documented launcher, sign out and press Control-C in its Terminal). Do not kill an unidentified process. Then from the repository root run `lsof -nP -iTCP:8443 -sTCP:LISTEN`; an empty result means no listener was reported at that moment, not a reservation. Re-run the port preflight and the approved plan, including loopback binding, before starting the isolated harness. Access to a temporary Playwright install, browser process or loopback may require separate sandbox permission; do not use the existing application as a synthetic workspace.

## Exact synthetic test module

```python
from datetime import date,datetime,timezone
from pathlib import Path
from types import SimpleNamespace as N
import sqlite3,zipfile
import pytest
from backend.domain.costs import totals
from backend.domain.inputs import local
from backend.sources.gtfs_import import build
from backend.sources.connections import legs
from tests.fixtures.gtfs_builder import feed
from tests.backend.strategies import trip
from tests.backend.api.test_sessions import client


def test_scenario_12_2_null_fee_incomplete():
    visit=N(venue=N(fee=None)); t=trip(adults=2,food=2500)
    known,group,complete=totals(t,[visit])
    assert visit.venue.fee is None and (known,group,complete)==(2500,5000,False)


def test_scenario_07_2_oversize_archive_preserves_prior(tmp_path):
    good=feed(tmp_path/'good.zip'); build(good,tmp_path)
    before=(tmp_path/'feed.sqlite').read_bytes()
    bad=tmp_path/'oversize.zip'
    with bad.open('wb') as fp: fp.truncate(64*1024**2+1)
    with pytest.raises(ValueError,match='Archive size'): build(bad,tmp_path)
    assert (tmp_path/'feed.sqlite').read_bytes()==before


def test_scenario_08_3_25h_and_missing_feed_info(tmp_path):
    zpath=feed(tmp_path/'feed.zip')
    with zipfile.ZipFile(zpath,'a') as z:
        z.writestr('stop_times.txt','trip_id,stop_id,stop_sequence,arrival_time,departure_time\nt,a,1,25:00:00,25:00:00\nt,b,2,25:20:00,25:20:00')
    # Rebuild a fixture with a single stop_times entry instead of duplicate archive entries.
    original=feed(tmp_path/'original.zip')
    with zipfile.ZipFile(original) as src, zipfile.ZipFile(tmp_path/'25h.zip','w') as dest:
        for name in src.namelist():
            data=src.read(name)
            if name=='stop_times.txt': data=b'trip_id,stop_id,stop_sequence,arrival_time,departure_time\nt,a,1,25:00:00,25:00:00\nt,b,2,25:20:00,25:20:00'
            dest.writestr(name,data)
    build(tmp_path/'25h.zip',tmp_path)
    with sqlite3.connect(tmp_path/'feed.sqlite') as db:
        found=list(legs(db,date(2026,12,14)))
        assert len(found)==1 and found[0][-1]==date(2026,12,13)
        assert found[0][2]==datetime(2026,12,14,6,0,tzinfo=timezone.utc)
        assert found[0][3]==datetime(2026,12,14,6,20,tzinfo=timezone.utc)
        assert not db.execute('select * from bounds').fetchall()


def test_scenario_08_3_dst_invalid_local_times():
    with pytest.raises(ValueError):local(date(2026,3,8),'02:10')
    with pytest.raises(ValueError):local(date(2026,11,1),'01:20')


def test_scenario_22_2_denies_cross_origin_and_no_csrf(tmp_path):
    c=client(tmp_path)
    assert c.post('local-plans/reset',json={'confirmation':'bad'},headers={'origin':'https://attacker.invalid'}).status_code==403
    c.headers.pop('x-csrf')
    assert c.post('local-plans/reset',json={'confirmation':'bad'}).status_code==403


def test_scenario_20_2_reset_requires_confirmation(tmp_path):
    c=client(tmp_path)
    assert c.post('local-plans/reset',json={'confirmation':'bad'}).status_code==409
    assert c.post('local-plans/reset',json={'confirmation':c.get('health').json()['reset']}).is_success
    assert c.get('itineraries').status_code==200

```
