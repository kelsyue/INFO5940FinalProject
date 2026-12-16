# Isolated real-application Playwright run — 2026-12-16

## Scope and environment

After the user reported the app stopped, port 8443 had no listener when checked. The previously blocked preflight is retained in [its own record](acceptance-browser-preflight-20261216.md). A temporary `git archive` export of HEAD `cf50c3a901a0273ca78adf35ce20a8c1d81380fc` was used; acceptance-review documentation was uncommitted in the original workspace and was not included. `npm run build` passed with Vite 7.3.8, Node 26.11.1 and existing linked `node_modules`, reporting ignored `use client` directives and the large JavaScript chunk warning. Built `dist/index.html` SHA-256: `7e1dae21a9842e973ff33e5bccf248c1b19470189783468107aa370d89b4c2c0`. Browser: installed Google Chrome 159.0.8154.60, existing temporary Playwright 1.66.0, macOS 26.5.2; Python 3.11.15. This is not a fresh dependency installation or a Node 22 test.

Uvicorn served the actual built React app and real FastAPI `create`, real SQLite Store, real session/bootstrap and real Gateway. Storage was under a temporary synthetic directory. The harness substituted an in-memory audit adapter and no-op protection check; `planning.lookup`'s default feed path was redirected to an empty temporary path so no real feed or workspace could be read. A temporary self-signed certificate and Playwright `ignoreHTTPSErrors` were used. **The visible “System · Protected” label in screenshots reflects the synthetic adapter and is not proof of production encryption, audit enforcement or native browser trust.** Actual production launcher, Keychain, encrypted volume, protected log, restore and native browser trust were not exercised.

The first harness attempt failed with `[Errno 1] operation not permitted` while binding loopback in the sandbox. An escalated retry started the isolated server. The first headless Chrome attempt failed with a sandbox abort/EPERM; an escalated retry opened it. These are environment failures, not product failures. Only processes created for this run were stopped. The owned bootstrap file, browser session-state file and temporary TLS private key were removed afterward. No existing release was switched or protected workspace modified.

## Scenario observations

| Scenario IDs | Actual observed result | Evidence and limits |
| --- | --- | --- |
| US-01.1, US-01.3 | Selected D.C., chose General and generated without changing the initial starting location. Review displayed `Cornell University`; the isolated saved SQLite record had mode General, origin `Cornell University`, campus null. This conflicts with US-01.1's no-campus-origin-added clause. Later origin-selection refinements should be considered in review. | [Review screenshot](screenshots/playwright-general-review-1440.png); one synthetic path, no product change. |
| US-02.1, US-02.2 | A one-day, one-adult, $75 D.C. trip generated. Setting six days produced the field-specific alert “Enter 1–5 days” and prevented progress. | [Invalid-days screenshot](screenshots/playwright-invalid-days-1440.png); other boundary inputs/dates not exercised in this run. |
| US-04.1, US-10.1, US-11.1–11.3, US-12.1, US-14.1 | D.C. showed 12 catalog entries across four pages. One generated day displayed four visits, 09:00–18:00 window, 45-minute meal break, estimated inter-stop travel, source/status/check date, $25 per adult and excluded transport/lodging. | [Review screenshot](screenshots/playwright-general-review-1440.png); only one synthetic day, no independent current venue-hours or all-pace proof. |
| US-15.3, US-17.1, US-23.2 | Local Gateway probe reported ready. A named-museum revision remained running at 18 seconds when its test context closed. A repeated identical request produced “Refresh the current plan and try again” and `Request · failure`; cause was not diagnosed. A separate “Make this day fuller, keeping all my stops” request completed after about 18 seconds as `Request · failure` and explicit manual-planning fallback, with “No verified changes were proposed.” No successful model revision or actual tool-call outcome was observed. | [Fallback screenshot](screenshots/playwright-model-fallback-1440.png). Gateway was configured to use actual local Ollama, but no per-request transport trace was captured; do not infer a tool call, model cause or benchmark score. |
| US-19.1 | Explicit save confirmation was required. A synthetic plan showed “Saved locally with backup” and the saved-trip list; reopening showed the same four displayed stop names/times. The isolated DB had a single plan at version 1. | [Reopened assistant screenshot](screenshots/playwright-reopened-assistant-1440.png); persistence is synthetic SQLite and backup, not protected-device proof or complete metadata comparison. |
| US-24.1, US-24.3, US-26.1 | At widths 1440, 768 and 390 pixels the document width equaled the viewport; one Tab focused “Skip to results” at each width. The rendered map showed markers, approximate connections and attribution. | [390-pixel screenshot](screenshots/playwright-initial-390.png). No complete keyboard flow, 200% zoom, axe or VoiceOver run. |

Every other scenario remains at its prior matrix status unless its row links one of these observations. The run did **not** complete all 78 scenarios or every approved browser journey: actual Cornell/NYC transport flow, all input combinations, full revision/confirmation paths, deletion/reset via browser, real provider outage and configured routing, external licensed GTFS, full security/error matrix and complete accessibility remain open. The one failed General-mode criterion is an observed test result; its correction and any scope interpretation require separate review and a separately approved product-change plan. Do not silently change requirements to pass it.

## Automation limitations and failed attempts

- The first itinerary script had a JavaScript syntax error and was not executed; the corrected script then timed out looking for an `Architecture` checkbox because the control is a button. A corrected test-id selector proceeded. These were test-script errors, not assertions of product failure.
- An initial save-flow script clicked “Confirm and save,” encountered the actual confirmation dialog, then was manually stopped when it attempted to click behind the modal; no save was claimed from that attempt. A later run clicked the dialog's `Confirm`, received the local-save message and reopened the plan.
- An initial saved-trip selector waited on an incorrect accessible-name pattern and was stopped; the corrected selector reopened the plan. The named-museum run closed its context while still running; its later outcome was not observed. The next same-request conflict and separate fuller-day fallback are recorded above without attributing cause.
- Screenshots contain only synthetic trip data. Playwright browser-state files and short-lived credentials were not retained in the repository. The text `System · Protected` is not meaningful protected-runtime evidence for this harness.

## Reproducible test scripts

These temporary test scripts are reproduced for inspection. They rely on the export, temporary workspace, Chrome and Playwright paths in the approved plan. The harness generates a fresh bootstrap and temporary certificate, and intentionally does not use the production launcher. Session state and bootstrap are temporary secrets and must not be published. The scripts record only synthetic content; recreate the isolated environment rather than reuse any deleted credentials.

### harness.py

```python
from pathlib import Path
import os
os.umask(0o077)
base=Path('/private/tmp/brr-e2e-20261216-run').resolve()
root=(base/'private').resolve()
assert root.parent == base and str(root).startswith('/private/tmp/')
for part in ('live','control','recovery','sources','tls'):
    (root/part).mkdir(exist_ok=True,mode=0o700)
from backend.storage.repository import Store
from backend.identity.sessions import Sessions
from backend.model.gateway import Gateway
from backend.runtime.tls import issue
from backend.readiness.alerts import Alerts
from backend.audit.events import event
from backend.orchestration import planning
from backend.app import create
import uvicorn
planning.lookup.__defaults__=(root/'sources/feed.sqlite',)
class SyntheticLog:
    def __init__(self): self.healthy=True; self.alerts=Alerts()
    def emit(self,code,outcome): event(code,outcome); self.alerts.record(code,outcome)
store=Store(root,'synthetic',True)
sessions=Sessions('synthetic')
gateway=Gateway()
try:
    gateway.probe()
    model='ready'
except Exception:
    gateway.ready=False; model='unavailable'
(base/'model-status').write_text(model)
(base/'bootstrap').write_text(sessions.bootstrap)
cert=root/'tls'/'test'
if not cert.exists(): issue(cert)
app=create(store,sessions,SyntheticLog(),gateway,lambda: None)
uvicorn.run(app,host='127.0.0.1',port=8443,log_level='warning',access_log=False,ssl_keyfile=str(cert/'server.key'),ssl_certfile=str(cert/'cert.pem'))

```

### journey.cjs

```javascript
const {chromium}=require('/private/tmp/brr-ui-browser/node_modules/playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});try{let c=await b.newContext({ignoreHTTPSErrors:true,viewport:{width:1440,height:1000}}),p=await c.newPage(),token=fs.readFileSync('/private/tmp/brr-e2e-20261216-run/bootstrap','utf8');await p.goto('https://localhost:8443/#launch='+token,{waitUntil:'domcontentloaded'});await p.waitForTimeout(1600);console.log('AUTH fragment_removed',!new URL(p.url()).hash,'signout',await p.getByRole('button',{name:'Sign out'}).count());await p.getByText('Washington, DC',{exact:true}).first().click();await p.waitForTimeout(1000);console.log('DISCOVER', (await p.locator('body').innerText()).slice(0,2500));await p.screenshot({path:'/private/tmp/brr-e2e-20261216-run/dc.png'});await p.getByRole('button',{name:'Next: Plan route'}).click();await p.waitForTimeout(700);console.log('PLANNER', (await p.locator('body').innerText()).slice(0,5500));console.log('FORM', JSON.stringify(await p.locator('input,select,textarea').evaluateAll(es=>es.map(e=>({tag:e.tagName,type:e.type,name:e.name,id:e.id,placeholder:e.placeholder,value:e.value,aria:e.getAttribute('aria-label')})))));await p.screenshot({path:'/private/tmp/brr-e2e-20261216-run/planner.png'});await c.storageState({path:'/private/tmp/brr-e2e-20261216-run/private/browser-state.json'});await c.close()}finally{await b.close()}})().catch(e=>{console.error(e.message);process.exitCode=1});

```

### save.cjs

```javascript
const { chromium }=require('/private/tmp/brr-ui-browser/node_modules/playwright');
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
 try {
  const c=await b.newContext({ignoreHTTPSErrors:true,storageState:'/private/tmp/brr-e2e-20261216-run/private/browser-state.json',viewport:{width:1440,height:1000}});
  const p=await c.newPage();
  await p.goto('https://localhost:8443/',{waitUntil:'domcontentloaded'}); await p.waitForTimeout(700);
  await p.getByText('Washington, DC',{exact:true}).first().click();
  await p.getByRole('button',{name:'Next: Plan route'}).click();
  await p.getByLabel('Start date').fill('2027-01-09'); await p.getByLabel('Number of days').fill('1');
  await p.getByText('Destination, campus & travel dates',{exact:true}).click();
  await p.locator('details').filter({hasText:'Destination, campus & travel dates'}).locator('select').first().selectOption('General');
  await p.getByRole('button',{name:'Next settings'}).click();
  await p.getByTestId('interest-architecture').click();
  await p.getByRole('button',{name:'Next settings'}).click();
  console.log('STEP3',(await p.locator('body').innerText()).slice(-2500));
  await p.getByRole('button',{name:'Generate itinerary'}).click(); await p.waitForTimeout(5000);
  console.log('RESULT',(await p.locator('body').innerText()).slice(-6500));
  await p.screenshot({path:'/private/tmp/brr-e2e-20261216-run/result.png'});
  await p.getByRole('button',{name:'Next: Review & save'}).click();
  console.log('REVIEW',(await p.locator('body').innerText()).slice(-3500));
  await p.screenshot({path:'/private/tmp/brr-e2e-20261216-run/review.png'});
  await p.getByRole('button',{name:'Confirm and save'}).click(); await p.getByRole('dialog').getByRole('button',{name:'Confirm',exact:true}).click(); await p.waitForTimeout(2200);
  console.log('SAVED',(await p.locator('body').innerText()).slice(-3500));
  await p.screenshot({path:'/private/tmp/brr-e2e-20261216-run/saved.png'});
  await p.getByText('Profile',{exact:true}).first().click(); console.log('PROFILE',(await p.locator('body').innerText()).slice(0,1500));
  await c.storageState({path:'/private/tmp/brr-e2e-20261216-run/private/browser-state.json'});
  await c.storageState({path:'/private/tmp/brr-e2e-20261216-run/private/browser-state.json'});await c.close();
 } finally {await b.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1});

```

### assist.cjs

```javascript
const {chromium}=require('/private/tmp/brr-ui-browser/node_modules/playwright');
(async()=>{const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});try{const c=await b.newContext({ignoreHTTPSErrors:true,storageState:'/private/tmp/brr-e2e-20261216-run/private/browser-state.json',viewport:{width:1440,height:1000}});const p=await c.newPage();await p.goto('https://localhost:8443/',{waitUntil:'domcontentloaded'});await p.waitForTimeout(1000);await p.getByText('Profile',{exact:true}).first().click();await p.getByText('Saved trips and places',{exact:true}).click();await p.waitForTimeout(1200);console.log('SAVED_LIST',(await p.locator('body').innerText()).slice(-2600));console.log('BUTTONS',JSON.stringify(await p.getByRole('button').allTextContents()));await p.screenshot({path:'/private/tmp/brr-e2e-20261216-run/list.png'});await p.getByRole('button',{name:/Washington, DC/}).click(); await p.waitForTimeout(1200); console.log('REOPEN',(await p.locator('body').innerText()).slice(-4200)); await p.getByText('Ask Qwen to revise a day · AI assistant ready',{exact:true}).click(); console.log('ASSIST',(await p.locator('body').innerText()).slice(0,2600)); console.log('TEXTAREAS',JSON.stringify(await p.locator('textarea').evaluateAll(es=>es.map(e=>({placeholder:e.placeholder,aria:e.getAttribute('aria-label')}))))); await p.screenshot({path:'/private/tmp/brr-e2e-20261216-run/reopen.png'});await c.close()}finally{await b.close()}})().catch(e=>{console.error(e.message);process.exitCode=1});

```

### model.cjs

```javascript
const {chromium}=require('/private/tmp/brr-ui-browser/node_modules/playwright');
(async()=>{const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});try{const c=await b.newContext({ignoreHTTPSErrors:true,storageState:'/private/tmp/brr-e2e-20261216-run/private/browser-state.json',viewport:{width:1440,height:1000}}),p=await c.newPage();await p.goto('https://localhost:8443/',{waitUntil:'domcontentloaded'});await p.waitForTimeout(700);await p.getByText('Profile',{exact:true}).first().click();await p.getByText('Saved trips and places',{exact:true}).click();await p.getByRole('button',{name:/Washington, DC/}).click();await p.getByText('Ask Qwen to revise a day · AI assistant ready',{exact:true}).click();await p.getByRole('textbox',{name:'What would you like to change?'}).fill('Add the National Museum of Natural History to my day.');const start=Date.now();await p.getByRole('button',{name:'Ask Qwen to preview'}).click();await p.waitForTimeout(18000);console.log('AFTER_SECONDS',Math.round((Date.now()-start)/1000));console.log('BODY',(await p.locator('body').innerText()).slice(0,8500));await p.screenshot({path:'/private/tmp/brr-e2e-20261216-run/model.png'});await c.close()}finally{await b.close()}})().catch(e=>{console.error(e.message);process.exitCode=1});

```

### model2.cjs

```javascript
const {chromium}=require('/private/tmp/brr-ui-browser/node_modules/playwright');
(async()=>{const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});try{const c=await b.newContext({ignoreHTTPSErrors:true,storageState:'/private/tmp/brr-e2e-20261216-run/private/browser-state.json',viewport:{width:1440,height:1000}}),p=await c.newPage();await p.goto('https://localhost:8443/',{waitUntil:'domcontentloaded'});await p.waitForTimeout(700);await p.getByText('Profile',{exact:true}).first().click();await p.getByText('Saved trips and places',{exact:true}).click();await p.getByRole('button',{name:/Washington, DC/}).click();await p.getByText('Ask Qwen to revise a day · AI assistant ready',{exact:true}).click();await p.getByRole('textbox',{name:'What would you like to change?'}).fill('Add the National Museum of Natural History to my day.');const start=Date.now();await p.getByRole('button',{name:'Ask Qwen to preview'}).click();await p.waitForTimeout(1000); await p.getByText('Request · running',{exact:false}).waitFor({state:'hidden',timeout:155000}).catch(()=>{});console.log('AFTER_SECONDS',Math.round((Date.now()-start)/1000));console.log('BODY',(await p.locator('body').innerText()).slice(0,8500));await p.screenshot({path:'/private/tmp/brr-e2e-20261216-run/model.png'});await c.close()}finally{await b.close()}})().catch(e=>{console.error(e.message);process.exitCode=1});

```

### model3.cjs

```javascript
const {chromium}=require('/private/tmp/brr-ui-browser/node_modules/playwright');
(async()=>{const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});try{const c=await b.newContext({ignoreHTTPSErrors:true,storageState:'/private/tmp/brr-e2e-20261216-run/private/browser-state.json',viewport:{width:1440,height:1000}}),p=await c.newPage();await p.goto('https://localhost:8443/',{waitUntil:'domcontentloaded'});await p.waitForTimeout(700);await p.getByText('Profile',{exact:true}).first().click();await p.getByText('Saved trips and places',{exact:true}).click();await p.getByRole('button',{name:/Washington, DC/}).click();await p.getByText('Ask Qwen to revise a day · AI assistant ready',{exact:true}).click();await p.getByRole('textbox',{name:'What would you like to change?'}).fill('Make this day fuller, keeping all my stops.');const start=Date.now();await p.getByRole('button',{name:'Ask Qwen to preview'}).click();await p.waitForTimeout(1200); await p.getByText('Request · running',{exact:false}).waitFor({state:'hidden',timeout:155000}).catch(()=>{});console.log('AFTER_SECONDS',Math.round((Date.now()-start)/1000));console.log('BODY',(await p.locator('body').innerText()).slice(0,8500));await p.screenshot({path:'/private/tmp/brr-e2e-20261216-run/model.png'});await c.close()}finally{await b.close()}})().catch(e=>{console.error(e.message);process.exitCode=1});

```

### validation.cjs

```javascript
const {chromium}=require('/private/tmp/brr-ui-browser/node_modules/playwright');
(async()=>{const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});try{const c=await b.newContext({ignoreHTTPSErrors:true,storageState:'/private/tmp/brr-e2e-20261216-run/private/browser-state.json',viewport:{width:1440,height:1000}}),p=await c.newPage();await p.goto('https://localhost:8443/',{waitUntil:'domcontentloaded'});await p.waitForTimeout(600);await p.getByText('Washington, DC',{exact:true}).first().click();await p.getByRole('button',{name:'Next: Plan route'}).click();await p.getByLabel('Number of days').fill('6');await p.getByRole('button',{name:'Next settings'}).click();await p.waitForTimeout(300);console.log('INVALID-DAYS',(await p.locator('body').innerText()).slice(-1800));console.log('alerts',JSON.stringify(await p.getByRole('alert').allTextContents()));await p.screenshot({path:'/private/tmp/brr-e2e-20261216-run/invalid.png'});await c.close()}finally{await b.close()}})().catch(e=>{console.error(e.message);process.exitCode=1});

```

### responsive.cjs

```javascript
const {chromium}=require('/private/tmp/brr-ui-browser/node_modules/playwright');
(async()=>{const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});try{for(const width of [1440,768,390]){const c=await b.newContext({ignoreHTTPSErrors:true,storageState:'/private/tmp/brr-e2e-20261216-run/private/browser-state.json',viewport:{width,height:844}});const p=await c.newPage();await p.goto('https://localhost:8443/',{waitUntil:'domcontentloaded'});await p.waitForTimeout(800);await p.keyboard.press('Tab');console.log('VIEW',width,'focus',await p.evaluate(()=>document.activeElement?.textContent?.trim()),'dimensions',JSON.stringify(await p.evaluate(()=>({viewport:innerWidth,document:document.documentElement.scrollWidth}))));await p.screenshot({path:`/private/tmp/brr-e2e-20261216-run/view-${width}.png`});await c.close()}}finally{await b.close()}})().catch(e=>{console.error(e.message);process.exitCode=1});

```
