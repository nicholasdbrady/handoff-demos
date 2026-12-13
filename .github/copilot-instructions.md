# Repository instructions

## Structure and working conventions

This repository contains runnable Slidev presentations and Python demos for The
Handoff. Read the relevant deck README and `DESIGN.md` before changing a demo.

- `copilot-harness\`: Slidev deck, Vue chat/demo components, TypeScript stream
  helpers, synthetic fixtures in `public\recordings`, and a Python adapter.
- `decisions\demos\livestream-updates\`: Slidev deck, Vue demo components,
  TypeScript API/code-run helpers, fixtures, and a Python adapter.
- `decisions\demos\decisions-api\` and `decisions\demos\agent-obo-tools\`:
  standalone Python examples imported by the Decisions adapter. Keep these
  sibling directories intact.
- `open-model-to-agent\`: draft Slidev deck for the December 14, 2026 show
  (hf-azure, Freehand, SDK desk) and its Azure build-out runbook README. It has
  no components, adapter, or tests yet.
- `shared\handoff-theme.css`: shared design tokens and semantic classes,
  imported by each deck's `style.css`.
- Within each deck, edit `slides.md` for content and presenter notes,
  `components\*.vue` for live interactions, `setup\` for Slidev integration,
  and `vite.config.ts` for the loopback adapter proxy.
- `NOTICE.md` records provenance, asset credits, and synthetic-image disclosures.
  Preserve these when reusing assets.

There is no root npm project. Each deck has its own `package.json` and
`package-lock.json`; all pin `@slidev/cli` to `53.0.0`. Use npm and the existing
lockfiles, not a new package manager or a global Slidev installation. Use a
supported Node.js LTS release >=22.12.0. Python examples use Python 3.13 and `uv`;
their setup is separate from running the slides.

## Run a deck

Commands use PowerShell. Start each block from the repository root. Restore
dependencies with `npm ci` when needed; do not regenerate the lockfile just to
run a deck. Use the approved registry configuration; the existing README fallback
is shown below. On proxy authentication errors, follow the Decisions README's
npm proxy guidance rather than switching registries or rewriting tarball URLs.

```powershell
# Decisions
Set-Location decisions\demos\livestream-updates
npm ci --registry=https://packagefeedproxy.microsoft.io/npm/
npm run dev
```

```powershell
# Copilot harness
Set-Location copilot-harness
npm ci --registry=https://packagefeedproxy.microsoft.io/npm/
npm run dev
```

```powershell
# Open model to working agent (Dec 14 draft)
Set-Location open-model-to-agent
npm ci --registry=https://packagefeedproxy.microsoft.io/npm/
npm run dev
```

| Deck | Actual `dev` script | HTTP MCP URL, only if enabled |
| --- | --- | --- |
| Decisions | `slidev slides.md --port 3030 --bind 127.0.0.1` | `http://localhost:3030/__mcp` |
| Copilot harness | `slidev slides.md --port 3070 --bind 127.0.0.1` | `http://localhost:3070/__mcp` |
| Open model to working agent | `slidev slides.md --port 3140 --bind 127.0.0.1` | `http://localhost:3140/__mcp` |

Use the presentation URL printed by Slidev; add `/presenter` for notes.
On Windows, `localhost` can bind to IPv6 `::1` even with these scripts, so do not
assume the README's `127.0.0.1` URL is reachable. Slidev documents `--bind` as a
remote-mode option; do not enable `--remote` to work around address selection.
All three Vite configurations use `strictPort: true`. Do not stop an unrelated process
to take its port. Stop servers started for a check when the check is complete.

Starting Slidev alone does not require Python or cloud credentials. Harness
defaults to explicitly synthetic replay; Decisions live panels report a missing
backend. Optional Python adapters use ports 3071 (harness) and 8765 (Decisions).
The open-model deck has no adapter; its Azure steps are a manual runbook.
Do not start credentialed adapters just to edit or inspect slides.

## Slidev AI documentation and skill

Use Slidev's first-party sources rather than guessing current syntax:

- Documentation index: <https://sli.dev/llms.txt>
- AI authoring: <https://sli.dev/guide/work-with-ai.md>
- MCP transports and tools: <https://sli.dev/features/mcp.md>
- CLI options: <https://sli.dev/builtin/cli.md>
- Full documentation, when a focused page is insufficient:
  <https://sli.dev/llms-full.txt>

Use the official `slidev` skill from `slidevjs/slidev` for syntax, layouts,
animations, components, and export questions. It is installed at user scope on
Nick's machine; do not vendor, copy, or reinstall it into this repository.
Older deck README installation notes refer to a source workspace, not a shipped
repo-local skill or lockfile.

Slidev's built-in MCP server works on a local deck; it is not a hosted
documentation-search service. Do not register `https://sli.dev/mcp` as a server.
These instructions do not register a client connection. Do not create
`.mcp.json`, `.github\mcp.json`, or `.vscode\mcp.json`, or change global Copilot
configuration, as an implicit setup step.

### Stdio: use the existing deck files without a dev server

The official docs specify `slidev mcp [entry]` and show `slidev mcp slides.md`.
After installing that deck's dependencies, use its local CLI:

| Working directory, relative to repo root | Stdio command |
| --- | --- |
| `decisions\demos\livestream-updates` | `npm run --silent mcp` |
| `copilot-harness` | `npx --no-install slidev mcp slides.md` |
| `open-model-to-agent` | `npm run --silent mcp` |

Decisions and the open-model deck have `npm run mcp`, which expands to
`slidev mcp slides.md`.
Use `--silent` when launching it from an MCP client so npm's script banner does
not enter protocol stdout. Harness has no `mcp` npm script; its command above
resolves the installed binary without downloading a package named `slidev`.

Have the approved MCP client launch the command with the indicated working
directory, or use an absolute entry path with the local CLI. The client owns the
process's stdin/stdout; this is not a standalone HTTP listener. Stdio reads and
writes the Markdown files directly, needs no dev server, and has no live
navigation tool. The deck's `mcp: false` HTTP setting does not block stdio.

### Streamable HTTP: opt in explicitly

**All committed decks set `mcp: false` in their headmatter.** Keep this default;
do not claim that `npm run dev` alone enables MCP. An `initialize` POST to the
unchanged Decisions deck returns HTTP 403 with:

```text
The Slidev MCP server is disabled (`mcp: false` in the headmatter)
```

If the user explicitly requests HTTP MCP, set `mcp: true` or remove `mcp: false`
in the selected deck's headmatter, then start/restart that deck with `npm run dev`.
Connect an approved client using streamable HTTP to the matching URL in the
table above. Slidev's documented general address is
`http://localhost:<port>/__mcp` (default port 3030). Keep the connection local.
Set `mcp: false` again to disable the endpoint; do not silently persist opt-in.

MCP edits are written back to the Markdown and hot-reloaded by the dev server.
`slidev-goto-slide` is available only in dev-server mode and navigates **all**
connected browsers. Do not use it during a live presentation unless requested.

### Tools and safe editing sequence

| Tool | Purpose |
| --- | --- |
| `slidev-get-info` | Entry file, title, slide count, Markdown files, and live server/position when available |
| `slidev-list-slides` | Rendered slide numbers, titles, layouts, and source files |
| `slidev-get-slide` | One slide's frontmatter, content, and note |
| `slidev-update-slide` | Update content, note, and/or frontmatter |
| `slidev-insert-slide` | Insert after an existing slide |
| `slidev-remove-slide` | Remove a slide |
| `slidev-move-slide` | Move before or after another slide |
| `slidev-goto-slide` | Navigate all connected browsers; dev server only |

Call `slidev-get-info` to confirm the target entry, then list/read the relevant
slides before editing. Numbers are **rendered, 1-based slide numbers**, not source
line numbers. List again after insert/remove/move operations because numbers
shift. Read the client's current tool schemas; do not invent parameter names.
Preserve presenter notes and unrelated frontmatter, and review the resulting
file diff. MCP is a file-editing capability, not a read-only docs connection.

For a connection check, perform `initialize` and `tools/list`, not a mutation.
Slidev 53.0.0 returns the first seven tools over stdio and all eight over enabled
HTTP. A temporary enabled copy of the Decisions deck verified this at
`http://localhost:3030/__mcp`; the committed deck remains disabled.

## Design and content

Follow `DESIGN.md` and the existing shared CSS rather than introducing a new
visual system.

- One point per slide. Favor graphics, plain HTML, shared semantic classes, and
  demo panels over dense prose. Use Vue for live demos, not static decoration.
- Keep the 16:9 canvas, self-hosted IBM Plex Sans/Mono, and 24px/1.45 briefing
  body baseline. Do not shrink general text to match dense live-demo fit debt.
  Decks that air in OBS meet the `DESIGN.md` Broadcast frame floors instead
  (33 canvas px text and code, a `SCENE:` cue in every slide's notes);
  `open-model-to-agent` does.
- Use workbench surfaces for explanations and demos. Chapter/stage slides keep
  their navy ground and indigo top band in light and dark modes.
- Use cobalt for structure and focus; reserve amber for live state and pair it
  with readable state text. Preserve visible focus and native control semantics.
- No slide-local style rules, `style=` attributes, shadows, gradients, blur, or
  decorative textures. Data-driven `:style` meter values are the stated exception.
- Put dated source citations and supporting detail in presenter-note HTML
  comments. Navigational catalog/demo links may remain on slides.
- Check light and dark modes at 1920x1080 and 1280x720 without overflow. Changes
  to shared styling affect every deck.

## Validation

Run checks from the affected deck directory. All three decks have
`npm run typecheck` and `npm run build`; none defines a lint or npm test script.
The open-model deck has no focused tests.

| Scope | Existing focused checks |
| --- | --- |
| Harness frontend | `node --test test_chat.cjs` |
| Decisions frontend | `node --test test_demo_api.cjs` |
| Harness Python, after its README setup | `.\.venv\Scripts\python.exe -m unittest test_demo` |
| Decisions Python, after `decisions\README.md` setup | `..\..\.venv\Scripts\python.exe -m unittest test_demo_server test_catalog_matching test_retail_receiving` |

Use the deck READMEs for `test_browser.py` prerequisites and modes. Offline
browser tests are not proof of live cloud access. Keep billable/live flags off
unless explicitly requested. Harness documents a known Slidev 53
Twoslash/FloatingVue `Popper` development error; preserve that caveat rather than
claiming a clean console or ignoring other errors.

## Safety and truthful demos

- Never put remote-access passwords on command lines or captured screens.
  Do not enable `--remote` or tunnels unless Nick explicitly requests it; never
  expose credentialed loopback adapters publicly.
- Do not run global installs, including `npm i -g pnpm`, without asking.
  Use the repo-local lockfile installation instead.
- Keep `.env`, credentials, sign-in data, runtime captures, and logs out of Git.
  Never put secrets in `VITE_*` variables or client-side code.
- Preserve synthetic/mock labels and unknown metrics. Never replace live errors
  with successful-looking fixtures or imply that replay proves service execution.
- Live inference, code execution, OBO consent, agent creation, and cloud setup
  are separate opt-ins, not build or authoring checks. Do not execute generated
  notebooks' cloud calls during validation.
