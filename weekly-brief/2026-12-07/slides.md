---
theme: default
title: "The Handoff: vision, browser automation, and speech"
author: Nick Brady
info: |
  Three working demonstrations, with evidence kept distinct from fixtures.
  December 7, 2026.
class: demo-slide
colorSchema: auto
aspectRatio: 16/9
canvasWidth: 1280
transition: fade
fonts:
  sans: IBM Plex Sans
  mono: IBM Plex Mono
  provider: none
drawings:
  enabled: false
record: false
download: false
mcp: false
selectable: true
layout: default
---

# Live transcription

<p class="lede">The Handoff: vision, browser automation, and speech.</p>
<SpeechPanel />

<!--
OPEN WITH DEMO 3A. Briefly inspect the public Forgebook MAI notebook, then open the real Gradio app in its own persistent tab. Select approved program audio with an explicit user action; the deck never requests microphone access. Check that the input contains both the host and remote speakers before saying the show is being recorded. Start MAI-Transcribe-2-Streaming incremental captions and recording. Keep the app tab and its owning service alive across the other demos.

MAI streaming is public preview. It is not MAI-Transcribe-2.5 streaming. A recording indicator in the app is evidence of recording state; this slide's link is not. Watch for reconnect or rotation gaps and disclose them.

Sources checked 2026-12-07:
https://github.com/microsoft-foundry/forgebook/blob/main/notebooks/mai-transcribe-2.ipynb
https://github.com/microsoft-foundry/forgebook/tree/main/notebooks/data/mai-transcribe-2
https://learn.microsoft.com/azure/ai-services/speech-service/mai-transcribe-2-streaming-realtime

Verified 2026-12-07: the real file-fed streaming rehearsal lasted 3,600 seconds, exercised normal 55-minute rotation, received two final completions and preserved every audio frame including the final chunk. A separate forced disconnect disclosed a caption gap while preserving audio. These tests did not grant microphone permission or verify host-plus-remote routing; that remains an explicit operator gate. The loopback app is ready, not evidence that the program audio route works.

Integrated rehearsal at 06:45 PT on 2026-12-07 FAILED on a harness check; rehearsal 2 reproduced it as a false negative, because Gradio briefly shows Waiting in place of Stop while connecting. The follow-up same-window run (07:01-07:09 PT, synthetic input, separate test instance) passed: first caption 6.6 s, no stall over 10 s, 473 s preserved, then MAI-Transcribe-2.5 with all features in 5.456 s. Eight minutes, not an hour. On air: press Record once and wait for "Live transcript updates are arriving." before important content. Run a 30-second operator test first. If genuine errors appear, say so and use the CAPTURED hour run for the closing segment.
-->


---

# Across the show

<ol class="show-order"><li><h2>Live transcription</h2><p>Start captions and approved audio recording.</p></li><li><h2>Image decisions</h2><p>Compare typed answers on the same pictures.</p></li><li><h2>Browser automation</h2><p>Watch both lanes reach the same review state.</p></li><li><h2>Fast transcription</h2><p>Finalize the recording and inspect speaker turns.</p></li></ol>

<p class="lede">The recording continues between the opening and closing demos.</p>

<!--
This is a flexible sequence, not a thirty-minute promise. Keep time for both opening and closing speech demonstrations. If time is tight, reduce discussion or repeat trials rather than dropping the recording finalization and transcript inspection. The host can return to the recording app without navigating or replacing its session. Never clear or start a replacement recording before preserving the first file.
-->

---
class: demo-slide
---

# Image decisions

<ImageComparison />

<!--
DEMO 1. Show the actual input before running it. Use the same image bytes and equivalent bounded question and answer contract for Microsoft-Decision-1.1 and GPT-6 Luna. Expected labels belong only to the independent verifier, never to either prompt. Include an ambiguous case; uncertainty and errors are results, not inconveniences to hide. Read the typed answers and actual measured latencies. Decision does not return a prose rationale. Do not narrate one as though it came from the model. Synthetic image input can accompany live inference. A capture is selected explicitly and labeled CAPTURED; never silently replace a failed live call.

Sources checked 2026-12-07:
https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision

Measured image rehearsal, 2026-12-07: four fresh runs through these actual controls produced eight schema-valid, correct answers. Page state: review/review; form error: yes/yes; exact cart contents: no/no; obscured quantity: cannot_tell/cannot_tell, both abstained. Decision/Luna call milliseconds were 1941/3411, 1675/2881, 1727/3034 and 1770/3394. Browser click-to-render waits were 3.512, 2.946, 3.106 and 3.495 seconds. Each pair used the same PNG bytes, verified by hash. These are warm-runtime examples, not a general accuracy or cold-start speed benchmark; service-reported cache usage is preserved in the receipts. The API had already been exercised before these runs. The first client integration rejected the service model ID casing despite successful inference; that receipt was retained and the exact casing compatibility was fixed. Four real videos and receipts are bundled; Page state and Ambiguous are the selected backups.
-->

---

# A bounded answer from a picture

<p class="lede">Define the useful question before calling the model.</p>

<div class="contract-terms"><div><h2>What the model sees</h2><ul><li>The actual image</li><li>A specific question</li><li>Permitted answer choices</li></ul></div><div><h2>What code checks</h2><ul><li>The response contract</li><li>Choice membership and uncertainty</li><li>Correctness against held-out labels</li></ul></div></div>

<p class="minute-note">The same typed selection idea can guide the next browser action.</p>

<!--
Decision-1.1's image capability is the subject, not a comparison with Decision-1. The runtime calls the Microsoft Decision systemone API using an actual deployment name; generative Responses is a different API. Distinguish typed outputs from explanations. Schema-valid is not necessarily correct. This slide is a description of the contract, not an inference receipt. Decision-1.1 is GA; a current article date is not its release date.

Source checked 2026-12-07:
https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision
-->

---
class: demo-slide
---

# Browser automation comparison

<BrowserComparison />

<!--
DEMO 2. First Prepare/New browsers and inspect both real managed sessions with distinct lane/run markers. Each must be parked READY before the single Run both action releases the start barrier. Then click Open left Live View and Open right Live View; Run both stays disabled until the runtime confirms both viewer windows are open on live sessions. Reuse those sessions, not hidden replacements. The left lane is Decision-1.1 + Terra; the right lane is Terra. Both use the SAME GPT-6.1 Terra deployment and GA Browser Automation Tool. The requested shopping workflow stops at review: no order, payment or email.

Use supported Live Views only. Deck embedding is blocked by the official Live View framing policy. Show two tiled InPrivate Live View app windows in the broadcast scene. Crop address bars; keep signed URLs and tokens out of capture. A remote Live View does not prove a local headless:false browser. Never substitute local Playwright, direct computer use or preview remote MCP without approval. Keep the unfinished lane visible. Stop must disclose draining or uncertain actions. Manual takeover invalidates an unassisted trial.

Reference video inspected 2026-12-07: READY 13.12s, start 15.74s, progress 18.37s, first finish 20.99s, both finish 26.24s. It compares Decision-1 + Sol versus Sol; its 13.9s/35.1s model-time counters are not our results or end-to-end targets.
https://commandline.microsoft.com/wp-content/uploads/2026/10/computer-use-demo-narrated-4k-v3.mp4
https://learn.microsoft.com/azure/foundry/agents/how-to/tools/browser-automation
https://learn.microsoft.com/azure/foundry/agents/how-to/tools/browser-automation-prompt-agent-quickstart
https://learn.microsoft.com/azure/foundry/agents/how-to/tools/browser-automation-manage-troubleshoot

Viewer preflight verified 2026-12-07: the official GA Live View blocks deck framing, so use two external InPrivate Edge app windows. InPrivate avoids profile/sync dialogs exposing account identity. Both viewer frame counters and clocks stayed fresh during a 45-60 second occlusion test; closing one session produced connection loss only in that viewer. Use Window Capture (Windows Graphics Capture) for covered windows, not Display Capture. This neutral-page proof is not the final storefront completion or uncut paired-trial receipt. Recheck both lane/run markers before every trial.

Parked-session observation, 2026-12-07: an untouched session remained alive at 12.5 minutes but was dead by 24.2 minutes. Read-only snapshots every minute kept a session alive for 62.3 minutes. Prepare within roughly ten minutes of Run unless healthy READY keepalives are confirmed. These are observed samples, not service lifetime guarantees. If a keepalive fails or a viewer is stale, do not claim readiness; reset the owned trial.

MEASURED PAIRED RUNS, 2026-12-07, hosted synthetic storefront, shared Foundry capacity, n = 4 verified pairs (a small live sample, not a benchmark). Elapsed is shared start barrier to each lane's terminal return; setup (7.2-12.4 s) is reported separately and the ~1 s verification snapshot is excluded.
- 59EF7F (runtime owner run): Decision-1.1 + Terra 55.5 s; Terra 56.7 s.
- A9F274 (deck, viewers opened b then a): 59.5 s; 61.8 s. Start skew 1 ms.
- EA16F1 (deck, viewers opened a then b): 56.3 s; 65.5 s. Start skew 0 ms.
- FB4218 (integrated deck rehearsal after four live image runs): 55.4 s; 61.4 s. Start skew 0 ms.
Both lanes reached the same independently verified review page with 14 browser actions each. The call mix differs, so say so: the hybrid lane made 15 Decision requests (about 22.7k input / 50 output tokens), 6 bounded Terra text requests (about 1.5k input / 119-151 output tokens) and 44 toolbox calls including fresh snapshots; the Terra lane made 1 streaming Responses request (about 10.4-10.5k input / 1.0-1.1k output tokens; reported reasoning tokens 0) with 20 native browser tool calls. Counts are API requests, not internal model turns. Both lanes used structured page snapshots; no screenshots. In these four pairs the hybrid reached verified review first, by 1.2-9.2 s. Four concurrent runs on shared capacity do not support a "faster" claim; describe it as what happened today.

STOP AND RESET, captured 91F1A0: Stop returns DRAINING, then STOPPED; stopped lanes are never verified (verified = unknown). The Terra lane cannot cancel a remote action already in flight, so it may finish one more step. Always Reset after Stop: it closes only this trial's sessions and viewer windows, returns IDLE, and the next Prepare creates two new sessions.

LIVE CAPTURE: crop each 942x1115 viewer window in OBS Window Capture to the page content (left 417, top 484, right 34, bottom 346) so the Live View sidebar and remote address bar, which show the storefront host, never appear on stream. Scale up after cropping.

Fallback if live fails: choose Captured replay and play Paired run 1 or Paired run 2. Each is an uncut, cropped recording of both real Live Views from the shared start to the verified review page, labeled CAPTURED with its date and models. Play Stop + reset for the stop proof. Seam step and Speculative heads remain receipt-only teaching evidence: one live Decision step that code executed, and three live batched Decision requests with unused heads never dispatched, plus 27 OFFLINE forged unsafe decisions that code rejected.
-->

---
class: chapter
---

# The decision boundary

<div class="flow-line"><div><strong>Observe</strong><p>Current controls</p></div><span aria-hidden="true">&rarr;</span><div><strong>Select</strong><p>Typed operation + target</p></div><span aria-hidden="true">&rarr;</span><div><strong>Validate</strong><p>Fresh, allowed, compatible</p></div><span aria-hidden="true">&rarr;</span><div><strong>Execute</strong><p>One GA browser action</p></div></div>

<p class="lede">Terra supplies bounded text or perception when the action needs it.</p>
<p>Observe again after execution. Independently verify completion.</p>

<!--
This is the intended Jev-inspired policy/executor boundary; call it implemented only when the actual GA BAT calls demonstrate it. If native integration exposes only coarser checkpoints, explicitly describe that difference rather than claiming action-level planning offload. Decision must select an allowed operation and compatible target from a fresh observed candidate table. Only the matching speculative target head can execute. Revalidate session/page generation and control state, including after any Terra-generated text. Consume once and record execution before the next fallible observation. DONE is a choice, not proof.

Jev's original loop is primarily structured DOM state, not vision-only. Use structured observations when sufficient, screenshots when needed, and equivalent access in both lanes. Its separate CDP screencast is inspiration, not a GA BAT API guarantee. Its reported 25 percent improvement used the SAME Jev and Mercury models before and after runtime optimization; it is not a predicted Terra speedup. Do not claim access to hidden reasoning.

Pinned MIT source reviewed 2026-12-07:
https://github.com/browser-use/jev-ultrafast/tree/86e0096bf086cc327dccfc365e6cf06af38ac7e6
https://github.com/browser-use/jev-ultrafast/blob/86e0096bf086cc327dccfc365e6cf06af38ac7e6/docs/performance.md

The GA toolbox probe exposes typed session, snapshot and action primitives, allowing code to dispatch a validated hybrid action. The native Terra baseline has separately reused a caller-created session in a real streamed call. Its session binding is prompt-based and checked from streamed tool calls after dispatch; it is NOT a pre-execution code authorization boundary. Abort can leave an action draining or uncertain. The synthetic storefront must contain no order/payment/email capability. The full policy loop has since run end to end in four verified paired runs (receipts A9F274 and EA16F1 are bundled; see slide 5 notes).

Measured seam step, captured 2026-12-07 11:54:59Z on the hosted synthetic storefront (Captured replay on slide 5, receipt only): 11 observed controls; operation and click_target heads answered in ONE Decision request (3382 ms, first request after start; 1302 input / 2 output tokens; service model id microsoft-decision-1.1). It chose click (p 0.9885) on "Trailhead Daypack 28L" (p 0.9975). Code consumed a single-use ticket, revalidated on a fresh snapshot and dispatched exactly one browser_click; Terra was not needed for that step. This proves one step, not the whole loop or any speed comparison.

Speculative heads, captured 2026-12-07 13:05:26Z (receipt only, SYNTHETIC INPUT): three LIVE Decision requests, one per saved real snapshot, each batching the operation question with every target question. Catalog: click "Trailhead Daypack 28L" (6499 ms cold). Product: click radio "Moss" (277 ms); the type head was answered but unused. Checkout: type_text into "Full name" (298 ms); click "Review order" and select State "Washington" were answered but unused. Only the head matching the selected operation could proceed; nothing was dispatched in this probe, and the page progression and Terra text stand-in were scripted. OFFLINE FORGED: 27 deliberately invalid decisions (stale, consumed, incompatible, unsafe, no target, bad text and others) were all rejected for the intended reason. Disclose two limits: the text check proves task provenance, not field fit, and forbidden-name filters do not inspect dropdown option labels. The demo store has no such option, and the final verifier checks every field.
-->

---

# Measure the same finish

<div class="metric-principles"><div><h2>One task and start state</h2><p>Same product, variant, quantity, dummy fields and review boundary.</p></div><div><h2>One shared start</h2><p>Separate setup time. Include every post-start model and browser wait.</p></div><div><h2>Real calls and usage</h2><p>Terra, Decision and code execution are counted separately. Unknown stays N/A.</p></div><div><h2>Verified completion</h2><p>Read back the cart and fields. Keep failed and slower trials in the results.</p></div></div>

<!--
End-to-end time ends at the SAME independently verified checkout review state. Setup, initial session preparation and viewers are reported separately. Include post-start model, Decision, queue, browser and verification waits. A model-only latency sum is a different metric. Record start skew. Alternate paired trial order and reset state; concurrent execution can introduce contention even at equal configured capacity. Keep reasoning settings, observations, tools/batching, viewport and data matched. Changing reasoning effort creates a separately labeled variant, not evidence that Decision alone caused a difference. Show all measured results, including errors and a slower hybrid. This is a workload experiment, not a universal model benchmark.

Verifier-only test state must not enter the agents' inputs. User actions or manual takeover must be disclosed. No finish claim based solely on model prose or a screenshot of a finished dashboard.

The dashboard counts Terra and Decision API requests, not hidden inference passes. One native Terra Responses request can contain several model/tool turns; report internal model-turn counts as N/A unless the service exposes them directly. Do not equate one Responses stream with one inference pass, or infer reasoning time from browser I/O or wall time. Compare reported usage, verified success and end-to-end task time alongside request and browser-call counters. Receipts must identify whether counters include preparation or only post-start work.
-->

---
class: demo-slide
---

# Fast transcription of the recording

<SpeechPanel closing />

<!--
DEMO 3B. Return to the SAME Gradio app session that began recording at the open. Explicitly stop and finalize. Check the last audio chunk and download/preserve the audio before clearing anything. Select MAI-Transcribe-2 or MAI-Transcribe-2.5 by its exact label. Streaming and fast-file models are distinct. Enable diarization, timestamps and the prepared phrase list together. Speaker 1 and Speaker 2 are clusters, not identified people. Inspect actual returned speaker and timestamp fields; plain combined text is not a successful full-feature result. Show recognizable terms and at least two actual speaker turns when present.

Sources checked 2026-12-07:
https://learn.microsoft.com/azure/ai-services/speech-service/mai-transcribe
https://learn.microsoft.com/en-us/rest/api/speechtotext/transcriptions/transcribe?view=rest-speechtotext-2025-10-15
https://github.com/microsoft-foundry/forgebook/tree/main/notebooks/data/mai-transcribe-2

Actual synthetic hour-file browser rehearsals on 2026-12-07 returned all required metadata in 37.015, 33.956, 31.153 and 33.023 seconds click-to-render. The retained failed browser trial timed out after 323.546 seconds. Successful 2.5 results contained two anonymous clusters, 104 phrases and 7,952 timestamped words. Five of six phrase hints were recognized; Decision was not. Do not hide that miss or imply hints force words. The latest authentic browser capture and sanitized receipt are bundled under /captures/mai-transcription/.
-->

---

# One hour, measured honestly

<p class="lede">Use the actual duration of the recording. Keep the separate 60-minute fixture clearly labeled.</p>

<div class="contract-terms"><div><h2>The full-feature run</h2><ul><li>Selected fast-file model</li><li>Speaker labels and timestamps</li><li>Prepared phrase list</li></ul></div><div><h2>The full wait</h2><ul><li>Finalize and encode</li><li>Upload and request</li><li>Parse and render</li></ul></div></div>

<p class="minute-note">One-hour rehearsals: 31-37 seconds. Under-10-second target: not met.</p>

<!--
Display measured duration, encoding, file size, model and enabled features. The show may be shorter than an hour; do not call it an hour. Use the separate genuinely sixty-minute, rights-cleared multi-speaker fixture for that claim. No repeated silence or cached transcript. Show request latency and full user wait separately. Encoding during recording is useful engineering but must be disclosed. Preserve failed trials. If the target is missed, show the full-feature result and actual time.

The original app's 25 MiB upload cap cannot hold an hour of 24 kHz mono PCM16 (about 173 MB). The runtime must use a validated compressed path or bounded limit change within the applicable service limits. Do not bypass requested metadata to win a speed headline. Retain the original audio if fast transcription fails.

MAI-Transcribe-2.5 public preview was announced December 3, 2026. A vendor speed claim is not our measurement.
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/mai-transcribe-2-5-1-on-multilingual-accuracy-and-speed-at-0-10-per-hour-of-audi/4578746
https://learn.microsoft.com/azure/ai-services/speech-service/mai-transcribe

MEASURED OUTCOME: the under-ten-second hour target was not met. The four successful MAI-Transcribe-2.5 Opus hour browser trials took 31.153-37.015 seconds click-to-render; a separate 323.546-second timeout is retained. The input is an exactly 3,600-second original fictional workshop script voiced by stock local TTS, without loops, silence padding or voice cloning. It is not a human-meeting accuracy benchmark.

The 6,942,295-byte Opus fixture is lossy and prepared in advance; its 31.087-second fixture encoding cost is disclosed separately. Live recording instead encodes incrementally while preserving the original WAV. The full real-time hour used 34.780 seconds of encoding work spread over capture, 0.002 seconds of codec flush and 0.266 seconds of stream finalization. A fresh request on that finalized recording took 32.284 seconds server-side; browser timing is N/A for that CLI trial. Upload-feed and request-wall measurements overlap: never add them or label either service-only latency.
-->

---
class: demo-slide
---

# Results and tradeoffs

<EvidencePanel />

<!--
Read only the state the evidence manifest actually supports. LIVE VERIFIED means a real path was verified in this environment, not that playback is live. A prior authentic run is always CAPTURED. OFFLINE FIXTURE means simulated execution; SYNTHETIC INPUT is separate provenance and may still be used with LIVE INFERENCE. BLOCKED and ERROR remain visible. Missing captures are not a cue to invent them. Explicitly select a captured backup and state its capture date and model. Keep the final audio preserved before closing services. Summarize actual correctness, timings and tradeoffs without a preset winner.

The Speech evidence entry is CAPTURED VERIFIED, not a fully ready microphone-based show. It includes a real hour-file browser video, normal streaming rotation receipt and retained timeout. The video is an authentic uncut fresh request with five seconds of result viewing afterward; its total video duration is not transcription latency. The image path is LIVE VERIFIED from four actual deck runs, with authentic local backups; playback remains CAPTURED. The browser comparison is LIVE VERIFIED: four paired runs reached the independently verified review page in both lanes with 0-1 ms start skew, and a stop/reset trial drained to STOPPED and returned to IDLE. Its playback entries are CAPTURED: two uncut cropped dual-Live-View recordings and the stop/reset deck recording. Four pairs on shared capacity are a small sample; state the call-mix differences and make no speed claim.
-->

---

# Sources and recipes

- [Decision-1.1: typed decisions and images](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
- [GA Browser Automation and native quickstart](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/browser-automation-prompt-agent-quickstart)
- [Forgebook: the MAI notebook and app](https://github.com/microsoft-foundry/forgebook/blob/main/notebooks/mai-transcribe-2.ipynb)
- [MAI streaming and fast-file documentation](https://learn.microsoft.com/azure/ai-services/speech-service/mai-transcribe)
- [Jev Ultrafast: pinned implementation precedent](https://github.com/browser-use/jev-ultrafast/tree/86e0096bf086cc327dccfc365e6cf06af38ac7e6)

<p class="caption">First-party claims checked December 7, 2026. Detailed sources and caveats are in presenter notes.</p>

<!--
Optional appendix. Do not open private research artifacts, My IQ history, Azure configuration pages, address bars containing Live View tokens, or credential settings on stream. The public story uses first-party facts, original synthetic fixtures and separately licensed inputs. The previous reference video and Jev report are attributed inspiration, not measured evidence for our models. Decision-1.1 and GA BAT are GA; MAI streaming and MAI-Transcribe-2.5 remain public preview. Direct remote MCP preview is not the selected GA browser route.
-->
