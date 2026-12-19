# Handoff operator runbook

**Archived show runbook, December 7, 2026.** Do not treat the deck build as
verification of the cloud demos. The evidence manifest remains the authority
for demonstrated readiness. Presentation checks do not run model inference or
record audio. The runtime services below belong to the private `agent-factory`
project and are not published in this repository.

## Workspaces and local surfaces

Use the presentation checkout and one scoped `agent-factory` runtime checkout.
Do not start a second runtime copy or use another checkout's unrelated work.

| Surface | Local address | Purpose |
| --- | --- | --- |
| Live presentation | `http://127.0.0.1:3087` | Allowlisted demo controls |
| Presenter view | `http://127.0.0.1:3087/presenter` | Notes; keep off the broadcast |
| Runtime API | `http://127.0.0.1:8767` | Private model/browser adapter |
| MAI app | `http://127.0.0.1:7867` | Persistent captions and recording owner |
| Static replay | `http://127.0.0.1:3088` | Bundled captures only; no runtime proxy |

From `handoff-demos\weekly-brief\2026-12-07`:

```powershell
npm run dev
```

For the portable, non-live presentation:

```powershell
npm run build
npm run preview
```

For a PDF:

```powershell
npm run export
```

The PDF is `exports\handoff.pdf`. It cannot execute interactive controls.
Stop each owned server with Ctrl+C in its own terminal. Never stop processes
by executable name. From the canonical runtime checkout, the tested MAI command is:

```powershell
.\demos\mai-transcription\.venv\Scripts\python.exe demos\mai-transcription\mai_transcription_factory.py
```

Its scoped environment keeps credentials in `demos\mai-transcription\.env`,
never the deck. Run exactly one instance on 7867 during a show; do not launch a
duplicate. Stop it only after finalizing and preserving all audio.

The live deck (3087) and static replay (3088) also run as single instances.
Verify that all three listeners bind to `127.0.0.1`, not a public interface.

The image and browser runtime API is a loopback-only Python server. From the
canonical runtime checkout:

```powershell
uv run --no-project --with httpx --with azure-identity --with openai --with python-dotenv --with "azure-ai-projects>=2.8.0" python demos\handoff-runtime-api\server.py
```

It listens on `127.0.0.1:8767` and accepts browser requests only from the
3087 presentation origins. Its Foundry, Speech and browser bindings stay in the
runtime checkout's ignored private configuration, never the deck. Check
`GET /health` before the show: images and browser should each report `READY`.
Stop it with Ctrl+C in its own terminal, or `Stop-Process -Id <its PID>`.
Never stop it by executable name. Stop only after the
browser trial is reset, so its owned managed sessions are closed first.

## Before going on air

- Confirm the exact approved model deployments and current endpoint access.
  Configured capacity is not a measured performance result.
- Open the MAI app before the broadcast, but do not grant microphone access or
  record until the approved audio source is explicitly selected.
- Confirm host **and** remote-guest audio are present. A host microphone alone
  does not record a remote guest.
- Run a 30-second operator test in the MAI app with the approved source:
  captions appear, the recording indicator stays on beyond ten seconds, and
  Stop yields a download. Click **Clear** before air; the next Record starts
  a fresh show recording, and the test file stays in the app's recordings.
- Prepare both actual managed browser sessions and check their lane/run
  markers. Left is **Decision-1.1 + Terra**; right is **Terra**.
- Test both real Live View windows while the deck is foregrounded. A dashboard
  status update is not evidence that the remote video is fresh.
- Prepare within roughly ten minutes of Run, unless healthy READY keepalives
  are confirmed. An untouched session survived 12.5 minutes but expired by
  24.2 minutes; a read-only snapshot every minute kept a session alive for
  62.3 minutes. These are observed samples, not a service lifetime guarantee.
- Use the runtime's **InPrivate Edge app windows**, not a personal browser
  profile: profile/sync dialogs can expose account identity. Official Live View
  framing policy blocks embedding in this deck. For covered windows, use
  **Window Capture (Windows Graphics Capture)**, not Display Capture.
- Capture only approved application content. Crop browser chrome and any
  session controls containing signed URLs or identifiers. Keep consoles,
  credentials, private research, portal pages and presenter notes off stream.
- Verify each backup opens without the runtime. Only authentic prior runs
  belong under CAPTURED; UI test images do not.
- Reserve the final hour for rehearsal; finalize the operator handoff
  15 minutes before the broadcast.

## Flexible run of show

There is no assumed show length. Reduce discussion or repeat trials if needed,
not the recording-finalization and results-inspection steps.

| Moment | Presenter action | Evidence the audience should see |
| --- | --- | --- |
| Open: live transcription | Briefly inspect the public Forgebook recipe; open the app; explicitly start approved audio/captions and recording | Incremental real captions and the app's recording indicator |
| Image decisions | Show the picture and bounded question, then run both models; include the ambiguous input | Identical input hash, actual typed answers, measured latency and verifier verdicts |
| Browser preparation | Click Prepare / New browsers; when both lanes show READY, click Open left Live View and Open right Live View; tile both windows | Distinct trial markers, both parked READY, both viewers "Managed Live View open", no shopping actions yet. Run both stays disabled until both viewers are open |
| Browser run | Release one shared start; keep the unfinished lane visible | Real navigation, cart/field changes, timers, actual calls, independent review-state verification |
| Browser reset | Click Reset after the result has been inspected, and always after Stop | Both lanes return to IDLE; only this trial's sessions and viewer windows close |
| Return to speech | Return to the **same** app window; stop, finalize and preserve audio | Actual file duration/size and inclusion of the final spoken words |
| Fast transcription | Select MAI-Transcribe-2 or 2.5; enable diarization, timestamps and phrase list together | Anonymous speaker clusters, timestamps, requested terminology and the complete measured wait |
| Close | Inspect real results and tradeoffs, including failures/slower runs | No preset winner or unmeasured speed claim |

The MAI app owns the recording. Slide navigation does not start, stop, replace
or clear it. If the deck is reloaded and loses its window reference, manually
switch to the existing recording tab; do not open a replacement.

## Timing and comparison discipline

Browser setup and viewer preparation are separate from warm task execution.
Include every post-start model, Decision, queue, browser and verification wait
in end-to-end timing. Record start skew. Use the same Terra deployment,
reasoning configuration, tools, observations, task, data and viewport.
Alternate paired trials and disclose concurrent capacity contention.

The deck labels model counters as **API requests**. One native Terra Responses
request can contain multiple model/tool turns; it is not one inference pass.
Use N/A for internal model-turn counts unless the service exposes them.
Report token usage and end-to-end time separately. Receipts must distinguish
setup counters from post-start work. Native Terra session binding is
prompt-based and checked after dispatch, not a pre-execution code gate.

Use the stopped show's actual duration. Use the separate genuinely
60-minute, rights-cleared multi-speaker fixture for the hour-long claim.
Show model, features, encoding and bytes. Separate request latency from
stop/finalize/encode/upload/request/parse/render and full user wait.
**Under ten seconds is a target until a full-feature run demonstrates it.**
Preserve unsuccessful trials and retain the audio even if transcription fails.

### Measured Speech rehearsal

The under-ten-second hour target was **not met**. Four successful MAI-Transcribe-2.5
hour Opus browser runs took **37.015, 33.956, 31.153 and 33.023 seconds**
click-to-render. The **323.546-second timeout** is retained, not retried or
replaced. All successes requested diarization, anonymous speaker labels, word
timestamps and the same phrase hints together; the latest returned two clusters,
104 phrases and 7,952 timestamped words. Five of six hints were recognized;
`Decision` was not. Do not frame synthetic speech as a human-meeting benchmark.

The genuine file-fed hour stream exercised normal 55-minute rotation with two
final completions and all 86,400,000 PCM frames preserved. A forced reconnect
test disclosed a caption gap and retained the audio. These checks do **not**
verify browser microphone permission or host-plus-remote audio routing.

A separate **synthetic browser input** rehearsal fed the same rights-cleared
WAV to an isolated headless Chromium as a fake microphone, on a temporary app
instance; the show's app was never touched. A 90-second run passed in one
window: captions, stop, preserved audio, verified download and a 2.16-second
fast transcription. A browser-recorded hour kept one recording through 60 deck
navigations and a normal rotation, with no transcript gap; 3,600.5 seconds and
every received chunk were preserved. That run's same-window download was not
verified because the check fired while the app still showed `processing`. A
separate download matched by SHA-256, and fast transcription took 31.8 seconds.
This still says nothing about the physical microphone or guest routing.

The hour fixture is an original CC0-dedicated fictional script with stock local
TTS, no voice cloning, loops or silence padding. It is exactly 3,600 seconds.
The Opus input is 6,942,295 bytes and lossy; its separate 31.087-second fixture
encoding preparation is not hidden in the request timing. Live recording encodes
incrementally and preserves the original WAV. The recorded-hour finale took
32.284 seconds server-side; browser timing is N/A for that CLI trial.

The scheduled **integrated live rehearsal at 06:45 PT failed**. It used
synthetic input on a separate test instance; the show's app was not touched.
About 0.5 seconds after Record, while the UI read `Connecting...`, the harness
reported that the recording indicator had disappeared and stopped the test.
The 0.48-second partial WAV was preserved.

Rehearsal 2 (synthetic input, same separate test instance) **diagnosed it as a
harness false negative**. In installed Gradio 5.50.0, the Stop control is
briefly replaced by a `Waiting` spinner while the stream connects. The 06:45
check failed on a single missing-Stop sample, and a healthy diagnostic run
reproduced that pattern. Only the private harness check changed. The original
FAILED report is kept, but the exact missing frame from 06:45 was never
captured, so this is a reproduced mechanism, not proof of what that frame
showed.

The follow-up **same-window run, 07:01-07:09 PT, passed with caveats**.
- First caption 6.6 seconds after Record; captions kept updating throughout,
  with no stall over ten seconds and no reconnect or gap text.
- Stop to download-ready in 1.344 seconds, with no Refresh. 473 seconds of
  audio preserved, including the final 20 ms chunk. The downloaded WAV
  matched by SHA-256.
- MAI-Transcribe-2.5 with all four features rendered in **5.456 seconds**
  click-to-render (request 5.249 seconds). It returned two clusters and 1,051
  timestamped words; `Decision` was again the one hint not found.

Caveats: this was an eight-minute recording, not an hour; the browser comparison
was also scheduled during it, but load was not measured. Microphone and
host-plus-guest routing remain unverified. On air, press Record once, then wait
for `Live transcript updates are arriving.` before speaking important content.
A brief Waiting state is normal.

The bundled **Hour run** video is the fresh 33.023-second browser request, with
five seconds of final-result viewing afterward. Video duration is not request
latency. **Stream rotation** and **Timeout** are receipt-only captures.
Captured entries support keyboard activation; Escape closes playback and
returns focus to the selected entry.

### Measured browser rehearsal

Four paired runs on the hosted synthetic storefront reached the same
independently verified review page in **both** lanes (8 code checks on one
read-only final snapshot per lane). Elapsed time runs from the shared start
barrier to each lane's terminal return. Setup is reported separately (7.2 to
12.4 s); the ~1 s verification snapshot is excluded.

| Run | Viewer order | Start skew | Decision-1.1 + Terra | Terra |
| --- | --- | --- | --- | --- |
| 59EF7F | runtime owner | 0 ms | 55.5 s | 56.7 s |
| A9F274 | left, then right | 1 ms | 59.5 s | 61.8 s |
| EA16F1 | right, then left | 0 ms | 56.3 s | 65.5 s |
| FB4218 | left, then right (integrated rehearsal) | 0 ms | 55.4 s | 61.4 s |

Each lane performed 14 browser actions. The call mix differs. The hybrid made
15 Decision requests, 6 bounded Terra text requests and 44 toolbox calls,
including fresh snapshots. Terra made one streaming Responses request with
20 native browser tool calls and reported 0 reasoning tokens. Both used
structured page snapshots, no screenshots. Four concurrent pairs on shared
capacity are a small live sample: **make no "faster" claim**.

Stop trial 91F1A0 returned 202 DRAINING, then STOPPED; neither stopped lane is
verified. Reset returned IDLE with both viewers closed. Always Reset after Stop.
Not exercised live: a missing or stale viewer mid-run, mid-run session loss and
a model error. The UI harness covers those states with intercepted responses,
and the viewer probe showed a closed session as connection loss in only its
own window. The combobox safety filter checks control names, not option labels.
The demo store has no order, payment or email capability.

For the live scene, use **Window Capture (Windows Graphics Capture)** on each
942x1115 InPrivate viewer window and crop to the page: left 417, top 484,
right 34, bottom 346. That hides the Live View sidebar and the remote address
bar, which shows the storefront host. Open both viewers before **Run both**;
it stays disabled until both report open.

### Measured image rehearsal

Four fresh comparisons through the actual deck controls returned eight valid,
correct typed answers. Both models chose `cannot_tell` on the obscured quantity.
Each pair used identical verified PNG bytes; no expected label was in the
displayed question. These are warm-runtime examples, not an accuracy or
cold-start benchmark. Service-reported cache usage remains in the receipts.
The image browser wait starts when automation initiates the click and ends
after two rendered frames; it includes driver overhead. It is not service-only
latency or a more precise in-page event timer.

| Input | Decision call | Luna call | Full browser wait |
| --- | --- | --- | --- |
| Page state | 1.941 s | 3.411 s | 3.512 s |
| Form error | 1.675 s | 2.881 s | 2.946 s |
| Exact cart contents | 1.727 s | 3.034 s | 3.106 s |
| Obscured quantity | 1.770 s | 3.394 s | 3.495 s |

All four videos, screenshots, input PNGs and redacted receipts are bundled in
`public\captures\image-decisions`. The deck offers **Page state** and
**Ambiguous** as compact backup choices. The first integration attempt's
successful model receipt was retained privately when the presentation rejected
the service's lowercase Decision model ID; the client now accepts that exact
ID while still rejecting other models and versions.

## Failure and backup actions

| Failure | Operator response |
| --- | --- |
| Live inference fails | Keep ERROR visible. Inspect the runtime console off stream; do not silently substitute a capture. |
| Either viewer is missing, expired or stale | Do not start an observable comparison. Stop safely if already running; report uncertainty, reset and prepare a clean trial. |
| A tool may already have changed state | Do not blindly retry it. Reconcile from fresh state or reset the owned trial. |
| Stop is still draining | Keep STOPPING/uncertain status visible; do not claim remote cancellation completed. |
| Manual browser takeover | Label the trial assisted; exclude it from unassisted comparisons. |
| Recording reconnect/rotation has a gap | Preserve the recording and disclose the gap. Do not silently join transcript fragments into a continuous claim. |
| Recording indicator disappears after Record | A brief **Waiting** spinner in place of Stop while connecting is normal. Wait for `Live transcript updates are arriving.` If Record reappears or errors persist, say so on air; do not claim the show is being recorded. Keep any working captions. Do not close the tab or stop the app. For the closing segment, explicitly choose the CAPTURED hour run and announce its date and model. |
| App shows `processing` after Stop | Wait; a long recording takes time to hand back. If no download appears, use **Refresh audio download**. Never stop the app or close its tab to recover; the server keeps every received chunk. |
| Fast transcription lacks speaker/timestamp metadata | Report an incomplete full-feature result. Do not relabel plain text as success. |
| Live path cannot recover | Explicitly choose CAPTURED, announce its date/model and play only a verified local asset. If none exists, say it is unavailable. |
| Live browser comparison cannot recover | In **Captured replay**, play **Paired run 1** or **Paired run 2**: uncut, cropped recordings of both real Live Views from the shared start to the verified review page. Announce CAPTURED, the date and both lane models. **Stop + reset** shows the stop proof. **Seam step** and **Speculative heads** are receipt-only teaching evidence, not comparisons. |
| After any Stop or error | Click **Reset** before the next **Prepare**. Reset closes only this trial's sessions and viewer windows; a late Terra action can then only reach the closed session. |

## Local presentation checks

```powershell
npm test
npm run typecheck
npm run build
```

With the live presentation running, this isolated UI test intercepts the demo
API and performs **no model calls or audio capture**:

```powershell
python tests\presentation.py --output .\artifacts\ui-check
python tests\static-preview.py --export
```

With the static preview running:

```powershell
python tests\static-preview.py
```

The UI harness covers both themes/resolutions, partial model failure,
unavailable captures, start/stop/reset controls, viewer failure and recording
window continuity. It does **not** substitute for live cloud rehearsals.

## Current acceptance record

| Area | State |
| --- | --- |
| Deck build, typecheck and contract tests | Verified locally |
| Static replay boundary and disabled live controls | Verified locally |
| Eleven-page PDF export | Verified locally |
| GA native Terra reuse of a pre-created session | LIVE VERIFIED; owner probe and four paired storefront runs |
| Two official Live Views, occluded freshness and isolated session-loss display | LIVE VERIFIED; owner probe, then two uncut cropped paired captures through the deck |
| Live image inference and authentic backup | LIVE VERIFIED; four actual deck runs, identical bytes, eight correct typed answers; captures bundled |
| Two real GA BAT sessions, launch, terminal verification and uncut capture | LIVE VERIFIED; paired runs 59EF7F, A9F274, EA16F1 and FB4218 verified in both lanes, 0-1 ms start skew; uncut cropped captures and stop/reset proof 91F1A0 bundled as CAPTURED |
| Integrated deck rehearsal (four live image runs, then Reset, Prepare, both viewers, Run both, verify, Reset) | LIVE VERIFIED 06:51-06:54 PT: eight correct typed answers; FB4218 verified in both lanes; Reset returned IDLE with both viewer windows closed |
| One hybrid step on the hosted storefront: fresh observation, one batched Decision request, validation, one code-dispatched click | CAPTURED VERIFIED, receipt only (no video); one step, not a paired comparison or a finished task |
| Speculative heads: three live batched Decision requests on real catalog, product and checkout snapshots; unused heads never dispatched; 27/27 forged unsafe decisions rejected | CAPTURED VERIFIED, receipt only; the Decision answers are LIVE, the guard tests are OFFLINE FORGED, and nothing was dispatched |
| File-fed streaming, final chunk and normal rotation/reconnect | LIVE VERIFIED; genuine hour and interrupted short trial |
| One-hour full-feature fast transcription and measured timings | LIVE VERIFIED; 31-37 seconds for successful browser runs; timeout retained |
| Same-window finalize after a long recording: Stop, download, then full-feature fast transcription in one browser window | LIVE VERIFIED with synthetic input on a separate test instance: 1,201-second recording, download ready 1.3 s after Stop with no Refresh, bytes matched the preserved audio, MAI-Transcribe-2.5 rendered in 11.3 s with two clusters and word timestamps. Caveat: the app shows duration only after transcription |
| Authentic MAI browser backup and sanitized receipts | CAPTURED VERIFIED; bundled in the presentation |
| Integrated live captions and recording with the other demos running (06:45 PT, synthetic input, separate test instance) | FAILED as recorded; rehearsal 2 reproduced it as a harness false negative (Gradio's transient Waiting control) |
| Same-window live captions → Stop → download → full-feature fast transcription (rehearsal 2, 07:01-07:09 PT, synthetic input, separate test instance) | LIVE VERIFIED WITH CAVEAT: first caption 6.6 s, no stall over 10 s, 473 s preserved with matching SHA-256, download-ready 1.344 s, MAI-Transcribe-2.5 5.456 s click-to-render with two clusters and 1,051 timestamped words. Eight minutes, not an hour; routing not tested |
| Operator microphone, host-plus-remote routing and show-tab recording | BLOCKED on explicit operator setup and verification |

Replace pending rows with concrete receipts and measurements only after they
exist. Provisioning approval is not execution evidence.
