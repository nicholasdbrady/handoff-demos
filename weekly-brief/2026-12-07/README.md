# The Handoff: vision, browser automation, and speech

Archived deck from the December 7, 2026 show. Eleven demo-first Slidev slides
with presenter notes. The show opens with MAI streaming and a recording,
continues through image decisions and browser automation, then returns to
finalize and transcribe the recording. There is no assumed show length.

The captured replays need no cloud credentials. The live controls need the
private loopback runtime described below, which is not published here; without
it they report a missing backend rather than substituting a capture.

See [RUNBOOK.md](RUNBOOK.md) for the archived operator sequence, failure
handling and show-day acceptance record.

## Run the presentation

Node.js 22.12 or later and npm are required.

```powershell
git clone https://github.com/nicholasdbrady/handoff-demos.git
Set-Location handoff-demos\weekly-brief\2026-12-07
npm ci --registry=https://packagefeedproxy.microsoft.io/npm/
npm run dev
```

Open **http://127.0.0.1:3087**; presenter notes are at
**http://127.0.0.1:3087/presenter**. Stop this process with Ctrl+C.
The server binds only to loopback and fails rather than taking another port.

```powershell
npm test
npm run typecheck
npm run build
```

`dist` is the portable static presentation. Static mode cannot initiate live
runtime actions. It uses only bundled evidence and explicitly selected
captures; no inference credentials are required.

Run `npm run preview` to serve that build at **http://127.0.0.1:3088**.
The static preview has no runtime proxy. `npm run export` creates
`exports\handoff.pdf`; PDF pages do not execute the interactive controls.
Slidev's native exporter runs a development server, so the client also checks
Slidev's print/export mode: exporting never polls the runtime or enables live
controls, even though Vite reports a development build.

## Two repositories, one runtime

This repository contains the presentation and its thin client only. Reusable
model, browser, recording and transcription logic lives in the private
`agent-factory` project, which is not published in this repository:

- `demos\image-decisions`
- `demos\browser-decision-comparison`
- `demos\mai-transcription`
- `demos\handoff-runtime-api`

The local presentation proxy targets **127.0.0.1:8767** through fixed
`/demo-api/` routes. The separate Gradio app uses **127.0.0.1:7867**.
Keep configuration and credentials in the runtime's private server-side
environment. There is no private checkout path or cloud endpoint in the
presentation bundle, and no `VITE_*` secret configuration.

Live operation requires separately verified deployments, access and browser
prerequisites. A reachable loopback server is not evidence that a cloud path
works. The synthetic storefront needs a separately approved cloud-reachable
origin; do not expose these local control servers through a public tunnel.

The speech app opens in a persistent separate tab. Returning to it focuses
the same window without navigating or replacing it. If that window reference
is unavailable, the closing slide instructs the operator to switch manually;
it never silently creates a replacement recording session.

## Evidence and backups

`public\captures\manifest.json` is the presentation's evidence index.
It distinguishes **LIVE VERIFIED**, **CAPTURED VERIFIED**, **OFFLINE FIXTURE**
and **BLOCKED**. An authentic prior run is labeled **CAPTURED** during playback,
even when the live path was previously verified.

Capture entries require a timestamp, exact model/deployment, fixture SHA-256
and a public-safe receipt. Media and receipts must be bundled under `captures`;
remote bearer URLs, traversal paths and query strings are rejected. Live
errors remain errors. No captured result automatically replaces a failed call.

The image path is verified through the actual deck controls: four synthetic
inputs, identical bytes within each pair, and eight valid/correct answers.
Both models abstained on the obscured quantity. All four fresh videos, input
PNGs, result screenshots and redacted receipts are bundled in
`public\captures\image-decisions`; **Page state** and **Ambiguous** are selected
in the replay panel. Timings are warm-runtime examples with service-reported
cache usage preserved, not a general model benchmark.

The MAI backup is a real synthetic hour-file browser request (33.023 seconds
click-to-render), plus normal streaming-rotation and timeout receipts. Thirteen
sanitized receipt/excerpt pairs retain the successful and failed trials.
Receipt-only entries are explicitly identified; they do not imply a video.
Fast Speech selects a model in the API, not an ARM model deployment. The
streaming deployment's private server binding is not copied into public assets.
Microphone and host-plus-remote routing remain an operator verification gate.

Inputs and execution have separate provenance: a synthetic picture can be
used in a real model call. An input fixture alone is not a recorded execution.
Do not put private project IDs, endpoints, credentials, raw telemetry, private
messages, people or signed browser URLs in this directory.

## Presentation contract

The deck inherits `shared\handoff-theme.css`: IBM Plex Sans/Mono, light
workbench and navy stage, cobalt actions, and amber only for explicitly labeled
live state. Body text stays at the 24px briefing baseline; demo controls have
a measured separate fit scale. The 18px capture controls, fixture label and
browser-step text are intentional live-demo fit debt under DESIGN.md, not the
briefing body baseline. Source dates, caveats, prompts and operating
instructions belong in notes, not a wall of on-slide text.

This deck is archived as presented. It aired before the `DESIGN.md` Broadcast
frame was measured on December 12, 2026, so it does not meet the 33px broadcast
floors and its notes carry no `SCENE:` cues. Re-airing it would need that pass.

`tests\presentation.py` checks both themes at 1280x720 and 1920x1080 with
isolated, explicitly OFFLINE FIXTURE responses; it never initiates model
inference or microphone access. Its headless contexts disable Slidev's optional
wake-lock setting, which Chromium denies without a display. The real presenter's
setting is unchanged. UI screenshots are not captured demo evidence.

The native Slidev MCP authoring server and this deck both use **53.0.0**.
The previous deck was inspected read-only with the installed 52.18.0 server;
the new deck was authored through its own 53.0.0 native MCP tools. Browser
access to the mutable MCP endpoint is disabled in headmatter.

Implementation guidance was refreshed against Microsoft Docs and
[`microsoft/azure-skills` at 75b5f57](https://github.com/microsoft/azure-skills/tree/75b5f57cb2aa5334e2fa704bedc746c3fb93d71b).
All 232 installed Microsoft Foundry skill files matched that upstream revision
(1.2.39). The older installed Azure AI guide was not relied on: the current
1.2.7 guide and its relevant references are the Speech implementation baseline.
These are authoring-tool versions, not model release or GA-status evidence.
