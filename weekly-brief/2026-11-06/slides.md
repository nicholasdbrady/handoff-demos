---
theme: default
title: "The Handoff: weekly Foundry news brief"
author: Nick Brady
info: |
  Microsoft Foundry developer briefing for Nov 09.
  Reporting window: Oct 30 to Nov 06.
class: chapter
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
---

<div class="display">The Handoff.<br>Weekly Foundry brief.</div>
<p class="lede">A more complete path from agent code<br>to a result we can verify.</p>
<div class="brief-window"><strong>Oct 30</strong><span>through</span><strong>Nov 06</strong></div>

<!--
I am covering the reporting window from October 30 at 1:01 p.m. Pacific Daylight Time through November 6 at 12:01 p.m. Pacific Standard Time. That precise boundary matters because daylight saving time ended during this week. I will keep product releases, preview models, implementation guidance, and research separate. For developers, the useful question is what changes the next build, test, or deployment decision. Our demos identify captured and live results explicitly. Where our environment cannot run a model, the diagrams and walkthroughs still explain how it works, the developer tradeoff, and the prerequisites for trying it.

Sources, reporting window supplied by editorial brief; announcements dated 2026-11-05 and 2026-11-06, checked 2026-11-09:
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/improve-production-agents-with-closed-loop-evaluations-in-microsoft-foundry/4569762
https://commandline.microsoft.com/thinkingbox-part-two-expanded-model-evals-reinforcement-learning-rewards/
-->

---
class: weekly-recap-slide
---

# This week in Microsoft Foundry.

<div class="weekly-recap">
<div class="recap-lead"><span class="recap-icon recap-icon-lead"><img src="/recap-icons/azd.svg" alt="Azure Developer CLI"></span><p><b>Foundry azd bundle is GA.</b> Agent setup, local Inspector testing, and reviewed deployment configuration.</p></div>
<ul class="recap-updates">
<li><span class="recap-icon"><img src="/recap-icons/foundry-local.svg" alt="Foundry Local"></span><p><b>Foundry Local</b> adds a shared model cache and inference improvements.</p></li>
<li><span class="recap-icon recap-icon-group"><img class="recap-icon-ink" src="/recap-icons/fal.svg" alt="fal"><img src="/recap-icons/ltx.png" alt="Lightricks LTX"><img src="/recap-icons/minimax.svg" alt="MiniMax"></span><p><b>fal video models</b> arrive in preview: Kling, LTX-2.5, MiniMax H3.</p></li>
<li><span class="recap-icon"><img src="/recap-icons/kimi.svg" alt="Kimi"></span><p><b>Kimi K3.1 Pro</b> brings text, images, and ~1M tokens of context.</p></li>
<li><span class="recap-icon"><img src="/recap-icons/agent-framework.png" alt="Microsoft Agent Framework"></span><p><b>Agent Framework skills</b> help coding agents build .NET and Python apps.</p></li>
<li><span class="recap-icon"><img src="/recap-icons/foundry-agent-service.svg" alt="Foundry Agent Service"></span><p><b>Improvement loop</b> links traces, reviewed outcomes, and canary promotion.</p></li>
<li><span class="recap-icon"><img src="/recap-icons/foundry-toolkit.png" alt="Foundry Toolkit"></span><p><b>Foundry Toolkit</b> improves project connections, policy visibility, and build progress.</p></li>
<li><span class="recap-icon"><img src="/recap-icons/github-copilot.svg" alt="GitHub Copilot"></span><p><b>Foundry Canvas</b> adds harness preview, a prompt gallery, and resource refresh.</p></li>
<li><span class="recap-icon"><img src="/recap-icons/commandline.png" alt="Microsoft Command Line blog"></span><p><b>ThinkingBox research</b> checks the final state, not the completion claim.</p></li>
</ul>
</div>

<!--
Here is the week at a glance. Foundry's azd bundle is GA, joining agent setup, local Inspector testing, and reviewed deployment configuration. Foundry Local adds a shared model cache and inference improvements. fal video models from Kling, LTX, and MiniMax enter public preview, and Kimi K3.1 Pro brings text, images, and roughly one million tokens of context. Agent Framework adds development-time builder skills. We also cover the production improvement loop, Foundry Toolkit, and Foundry Canvas. ThinkingBox research checks whether the final state satisfies the task. Migration notes cover Python support, Redis indexes, azd provisioning and RBAC, and SDK and REST contracts.

Sources, 2026-11-02/06, checked 2026-11-09; details and lifecycle distinctions follow on each update slide:
https://devblogs.microsoft.com/foundry/microsoft-foundry-azure-developer-cli-ga/
https://github.com/microsoft/Foundry-Local/releases/tag/v2.3.0
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/building-the-next-generation-of-multimodal-ai-experiences-with-fal-in-microsoft-/4570032
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/moonshot-ai%E2%80%99s-kimi-k3-1-pro-comes-to-microsoft-foundry/4570292
https://devblogs.microsoft.com/agent-framework/give-your-coding-agent-a-head-start-with-microsoft-agent-framework-skills-for-net-and-python/
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/improve-production-agents-with-closed-loop-evaluations-in-microsoft-foundry/4569762
https://marketplace.visualstudio.com/items?itemName=ms-windows-ai-studio.windows-ai-studio
https://github.com/microsoft/foundry-dev-tools/blob/main/microsoft-foundry/changelog.md
https://commandline.microsoft.com/thinkingbox-part-two-expanded-model-evals-reinforcement-learning-rewards/

Icon sources, copied locally 2026-11-09: see public/recap-icons/SOURCES.md.
-->

---
class: azd-command-slide
---

# 1. Foundry azd bundle is GA.

<div class="brief-status"><span class="badge">microsoft.foundry 1.0</span><span class="badge">azd 1.37.0+</span></div>
<div class="azd-workflow">
<div class="azd-commands">

<p class="azd-step">Sign in, install, and initialize. Replace the URL placeholder.</p>

```bash
azd auth login
azd ext install microsoft.foundry
azd ai agent init --template "<sample-azure.yaml-url>" \
  --deploy-mode code --src .
```

<p class="azd-step">Review azure.yaml, then provision.</p>

```bash
azd provision
```

<p class="azd-step">Run locally and keep it running. Invoke from a second terminal.</p>

```bash
azd ai agent run
azd ai agent invoke --local \
  "Write a haiku about deploying cloud applications."
```

<p class="azd-step">Deploy, then invoke the hosted agent.</p>

```bash
azd deploy
azd ai agent invoke \
  "Write a haiku about deploying cloud applications."
```

</div>
<svg class="azd-illustration" viewBox="0 0 330 440" role="img" aria-label="Agent code and azure.yaml are uploaded as a source ZIP to Microsoft Foundry for a remote build and hosted execution.">
<path class="azd-paper" d="M75 135c-33 0-51-20-51-45 0-26 20-45 46-45 12-30 46-37 73-20 27-24 70-9 77 21 35-5 62 18 62 45 0 26-19 44-47 44Z"/>
<text class="azd-cloud-label" x="157" y="84">Foundry</text>
<text x="157" y="118">Remote build + host</text>
<path class="azd-line" d="M165 202v-48m-10 12 10-12 10 12"/>
<text class="azd-source-label" x="165" y="230">Upload source ZIP</text>
<path class="azd-paper" d="M91 250h103l46 46v98H91Z"/>
<path class="azd-line" d="M194 250v46h46M126 319l-15 16 15 16m77-32 15 16-15 16m-30-39-15 46"/>
<text class="azd-file-name" x="165" y="430">azure.yaml + code</text>
</svg>
</div>

<!--
First, I sign in with azd auth login and install microsoft.foundry. I initialize the basic sample, review azure.yaml, then provision resources. I run azd ai agent run to open Agent Inspector and leave it running; a second terminal invokes the agent with --local. I deploy with azd deploy, then invoke the hosted agent. Foundry builds remotely; no local container build is required. Prerequisites are azd 1.37.0 or later, an Azure subscription, Foundry permissions, model quota, and billable resources. This Python sample also needs current uv and Python 3.13+. The microsoft.foundry 1.0 bundle is GA; individually flagged README capabilities remain preview.

Sources, announcement 2026-11-05, checked 2026-11-09:
https://devblogs.microsoft.com/foundry/microsoft-foundry-azure-developer-cli-ga/
https://github.com/Azure/azure-dev/tree/main/cli/azd/extensions/azure.ai.agents
https://github.com/Azure/azure-dev/blob/8e1a9ec2ca506e3bccf6b612af56d4408be9751c/cli/azd/extensions/azure.ai.agents/README.md
https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent?pivots=azd

The on-slide <sample-azure.yaml-url> is a replacement placeholder for this full sample URL. Run all commands from the initialized project directory. Keep the local agent running and use a second terminal for the local invocation.

azd auth login
azd ext install microsoft.foundry
azd ai agent init --template https://github.com/microsoft-foundry/foundry-samples/blob/main/samples/python/hosted-agents/agent-framework/responses/01-basic/azure.yaml --deploy-mode code --src .
Review azure.yaml before provisioning; this is a review step, not a command.
azd provision
azd ai agent run
azd ai agent invoke --local "Write a haiku about deploying cloud applications."
azd deploy
azd ai agent invoke "Write a haiku about deploying cloud applications."

The GA article requires azd 1.37.0 or later; the quickstart still lists an older azd minimum. For this release walkthrough, I follow the GA article. A new Foundry project requires Owner at resource group scope; an existing project requires Foundry Project Manager. Verify Application Insights and trace-reading access before remote invocation. Local execution still makes Azure model calls.

Optional follow-ups from the announcement: azd up combines packaging, provisioning, and deployment; azd deploy --preview reviews supported hosted-agent configuration; azd ai agent monitor --follow streams logs; azd ai agent doctor diagnoses setup. The Agents README's individually switched capabilities stay preview; the GA bundle does not change those labels.

Illustration provenance: hand-authored inline SVG showing source upload, remote build, and hosting, based on the announcement's deployment step and the quickstart's azd deployment step. It represents the architecture, not a screenshot or captured output. The three official announcement screenshots were inspected; their UI text is too small beside the complete command sequence, so none is displayed.
-->

---
class: local-setup-slide
---

# 2. Foundry Local adds a shared model cache and inference improvements.

<div class="brief-status"><span class="badge">SDK 2.3.0</span><span class="badge">CLI 0.13.0 · preview</span></div>
<div class="local-setup">
<div class="local-terminal">
<LocalTutorialTabs>
<template #windows>
<p>Install Foundry Local, then follow the tutorial.</p>

```powershell
winget install Microsoft.FoundryLocal
node --version
foundry --version
copilot --version
git clone `
  https://github.com/leestott/copilotsdk_foundrylocal.git
cd copilotsdk_foundrylocal
.\setup.ps1
npm run demo
```

</template>
<template #macos>
<p>Apple Silicon macOS; Homebrew required.</p>

```bash
brew tap microsoft/foundrylocal
brew install foundrylocal
node --version
foundry --version
copilot --version
git clone \
  https://github.com/leestott/copilotsdk_foundrylocal.git
cd copilotsdk_foundrylocal
chmod +x setup.sh
./setup.sh
npm run demo
```

</template>
<template #linux>
<h2>Check the runtime prerequisite first</h2>
<p>The tutorial labels its shell script “macOS / Linux”, but that script requires Foundry Local to be installed already.</p>
<p>The current official CLI install guide documents Windows and Apple Silicon macOS, not a native Linux installer.</p>
<p>Use a documented host for this walkthrough. Do not treat <code>setup.sh</code> as a Linux runtime installer.</p>
</template>
</LocalTutorialTabs>
</div>
<div class="local-app">
<h2>Local Repo Patch Agent</h2>
<p><strong>Copilot SDK + Foundry Local</strong><br>Not desktop-app provider settings.</p>
<p>First install <strong>Git</strong>, <strong>Node.js LTS</strong> (18+), and <strong>Copilot CLI</strong>.</p>
<p>Review the setup script: it installs packages, starts the service, and downloads <code>qwen2.5-coder-1.5b</code>.</p>
<p class="local-setup-check"><strong>Plan → edit → verify → summarize</strong><br>Works on the tutorial's <code>demo-repo</code>. Inspect the diff and test results.</p>
<p class="local-tutorial-link"><a href="https://techcommunity.microsoft.com/blog/educatordeveloperblog/agentic-code-fixing-with-github-copilot-sdk-and-foundry-local/4493967" target="_blank" rel="noopener noreferrer">Open the Tech Community tutorial ↗</a></p>
</div>
</div>

<!--
Start with installation, not an already configured machine. These tabs follow the Tech Community Local Repo Patch Agent tutorial: install Foundry Local, verify prerequisites, clone its repository, inspect the setup script, and run the terminal example. On macOS, the current install guide adds Microsoft's Homebrew tap and specifies Apple Silicon. Linux is a separate prerequisite check, not an invented installer. The tutorial uses the Copilot SDK and CLI, not desktop-app provider settings. Its agent plans fixes, edits the sample repository, runs tests, and summarizes changes. Setup downloads packages and a model; this is a walkthrough, not a validated run on this machine.

Sources, releases 2026-11-02/05, setup guidance checked 2026-11-10:
https://github.com/microsoft/Foundry-Local/releases/tag/v2.3.0
https://github.com/microsoft/Foundry-Local/releases/tag/cli-preview-0.13.0
https://techcommunity.microsoft.com/blog/educatordeveloperblog/agentic-code-fixing-with-github-copilot-sdk-and-foundry-local/4493967
https://github.com/leestott/copilotsdk_foundrylocal/blob/main/setup.ps1
https://github.com/leestott/copilotsdk_foundrylocal/blob/main/setup.sh
https://github.com/leestott/copilotsdk_foundrylocal/blob/main/package.json
https://learn.microsoft.com/en-us/azure/foundry-local/reference/reference-cli
https://docs.github.com/en/copilot/how-tos/set-up/install-copilot-cli

Operator detail: user explicitly selected the SDK tutorial instead of retaining the desktop-app BYOM workflow. Commands reproduce its setup-script path; the macOS tap comes from the current official CLI install reference. Node.js, Git, Copilot CLI, Homebrew (macOS), install permissions, sufficient memory/disk, and compatible model hardware are prerequisites. Reopen the terminal after installation if PATH has not refreshed. First-time setup requires internet. Review scripts before execution; do not bypass PowerShell policy or OS trust warnings. The tutorial's setup scripts may print completion despite service/model errors: verify actual readiness and model availability before running the agent. Linux setup.sh is not evidence that a native Linux Foundry CLI installer is available.

Version boundary: the February tutorial repository currently declares foundry-local-sdk ^0.5.0 and @github/copilot-sdk ^0.1.23; its setup scripts use foundry service start/model run. Our installed CLI 0.13 uses foundry server commands. Do not imply the old SDK sample has been validated against SDK 2.3.0/CLI 0.13, nor silently replace its integration with an unrelated modern SDK example. Check compatible tutorial versions before execution. Optional npm run ui is the tutorial's dashboard, not the GitHub Copilot desktop app. Do not repeat the article's absolute offline, zero-telemetry, security, or production-ready claims as verified facts.

Release context: SDK 2.3.0 adds shared cache and inference improvements; CLI 0.13 remains preview. This example does not validate those changes. The Qwen3.8-27B GPU walkthrough is separate and its NVIDIA/CUDA requirements are not universal. Model support and context budgets still matter; the historical desktop-app request exceeded Qwen2.5 7B's context before generation (demos/foundry-local-slugify/copilot-app-route.json). No tutorial execution, installation, service change, or new inference was performed for this revision.
-->

---
class: fal-compare-slide
---

# 3. fal video models arrive in preview: Kling, LTX-2.5, MiniMax H3.

<div class="brief-status"><span class="badge">fal in Foundry · public preview</span><span class="badge">Initial portfolio hosted in the US</span></div>
<div class="model-compare" role="table" aria-label="fal video model families compared">
<section class="model-col" role="rowgroup">
<header class="model-name"><span class="model-mark model-mark-ink"><img src="/recap-icons/fal.svg" alt=""></span><h2>Kling v3</h2><span class="model-variants">Pro</span></header>
<figure class="model-hero"><img src="/demos/fal-video/kling-v3-pro-glass-tide.png" alt="Frame from a Kling v3 Pro clip: a glass manta ray inside a round brass doorway before a city window."><figcaption>Kling v3 Pro render</figcaption></figure>
<p class="model-pitch">Directed scenes from a still image.</p>
<dl class="model-spec"><dt>Inputs</dt><dd>Text, start + end image</dd></dl>
<dl class="model-spec"><dt>Audio</dt><dd>Native audio</dd></dl>
<dl class="model-spec"><dt>Resolution</dt><dd>≤1080p on fal</dd></dl>
<dl class="model-spec"><dt>Duration</dt><dd>3–15 s</dd></dl>
<dl class="model-spec"><dt>Offering</dt><dd>US Data Zone</dd></dl>
<dl class="model-spec model-price"><dt>Foundry USD/s</dt><dd>$0.1232–$0.2156</dd></dl>
</section>
<section class="model-col" role="rowgroup">
<header class="model-name"><span class="model-mark"><img src="/recap-icons/ltx.png" alt=""></span><h2>LTX-2.5</h2><span class="model-variants">Fast · Pro</span></header>
<figure class="model-hero"><img src="/demos/fal-video/ltx-2.5-pro-paper-city.png" alt="Frame from an LTX-2.5 Pro clip: an orange origami fox walking under a glowing paper lantern in the rain."><figcaption>LTX-2.5 Pro render</figcaption></figure>
<p class="model-pitch">Fast drafts, high-fidelity finals.</p>
<dl class="model-spec"><dt>Inputs</dt><dd>Text, start + end image</dd></dl>
<dl class="model-spec"><dt>Audio</dt><dd>Synchronized audio</dd></dl>
<dl class="model-spec"><dt>Resolution</dt><dd>720p–2160p · Pro ≤1080p</dd></dl>
<dl class="model-spec"><dt>Duration</dt><dd>6–20 s · Pro ≤10 s</dd></dl>
<dl class="model-spec"><dt>Offering</dt><dd>Global Standard</dd></dl>
<dl class="model-spec model-price"><dt>Foundry USD/s</dt><dd>$0.09–$0.30</dd></dl>
</section>
<section class="model-col" role="rowgroup">
<header class="model-name"><span class="model-mark"><img src="/recap-icons/minimax.svg" alt=""></span><h2>MiniMax H3</h2><span class="model-variants">Max · Max Turbo</span></header>
<figure class="model-hero"><img src="/demos/fal-video/minimax-h3-max-clockwork-bloom.png" alt="Frame from a MiniMax H3 Max clip: an open turquoise glass flower with an amber center on dark blue velvet."><figcaption>MiniMax H3 Max render</figcaption></figure>
<p class="model-pitch">Prompt adherence, aesthetics, speed.</p>
<dl class="model-spec"><dt>Inputs</dt><dd>Text, image · Max: references</dd></dl>
<dl class="model-spec"><dt>Audio</dt><dd>Native synchronized audio</dd></dl>
<dl class="model-spec"><dt>Resolution</dt><dd>480P–1080P</dd></dl>
<dl class="model-spec"><dt>Duration</dt><dd>0.92–15 s</dd></dl>
<dl class="model-spec"><dt>Offering</dt><dd>Global Standard</dd></dl>
<dl class="model-spec model-price"><dt>Foundry USD/s</dt><dd>$0.025–$0.16</dd></dl>
</section>
</div>

<!--
I am treating model selection as a workflow decision: when do I need a fast draft, and when is another quality pass worth the time and cost? Read across each row. Kling v3 Pro turns a start image, and an optional end image, into a directed scene with native audio. LTX-2.5 pairs a fast draft variant with a quality-focused Pro. MiniMax H3 Max adds reference-to-video, while Max Turbo has the lowest launch price. Kling runs in US Data Zone; the others use Global Standard. Prices are launch rates per video second; confirm them before you budget. The banner frames are our own renders, not a controlled comparison.

Sources, 2026-11-04/05, checked 2026-11-10:
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/building-the-next-generation-of-multimodal-ai-experiences-with-fal-in-microsoft-/4570032
https://learn.microsoft.com/azure/foundry/how-to/fal-ai-models/enable-fal-models
https://fal.ai/kling-3 (Kling 3.0 output up to 1080p on fal)
https://ai.azure.com/catalog/models/Fal-MiniMax-H3-Max (native synchronized audio)
https://ai.azure.com/catalog/models/Fal-MiniMax-H3-Max-Turbo (native synchronized audio)

Reference detail behind the cells. Kling v3 Pro: 16:9, 9:16 and 1:1; multi-shot prompts; fal states 1080p output; the Microsoft Learn API schema does not specify resolution, so the cell says on fal. LTX Fast: 720p to 2160p, up to 20 seconds at 720p or 1080p and 24 or 25 FPS, otherwise 10 seconds; LTX Pro: 720p or 1080p, up to 10 seconds. Both LTX variants accept an optional end image. MiniMax Max and Max Turbo: default 5 seconds at 768P; 1080P is refined from a native 768P source; output can run about 0.7 seconds long. Max takes up to 12 reference images, videos or audio files. The Foundry catalog entries for both Max and Max Turbo state native synchronized audio; the announcement and Learn guide do not mention it.

Prices are the Foundry launch table in USD per video second, by resolution or, for Kling, audio mode: Kling 0.1232 audio off, 0.1848 audio on, 0.2156 with voice control. LTX Fast 0.09 to 0.30; Pro 0.12 to 0.17. MiniMax Max Turbo 0.025 to 0.08; Max 0.05 to 0.16. The announcement says pricing moves to the Azure pricing page within weeks; confirm before you budget. The banner frames come from our own Foundry renders on Nov 9, one prompt each; they are examples, not a controlled comparison. Fal services run outside Microsoft facilities, under fal terms. Kling mark: the shared fal catalog mark (see public/recap-icons/SOURCES.md).
-->

---
class: demo-slide
---

# Choose the right video model.

<DemoCapture slug="fal-video" asset-match=".mp4" clip-label="Microsoft Foundry · fal · public preview" no-live no-metrics />

<!--
These five clips use different briefs, not a ranking. Prompts name subjects and cameras; LTX and H3 include sound or timing cues. Select a model to see its exact prompt. Kling's manta passes a doorway; flooding and bubbles are unclear, the camera follows frontally, and the wings stretch. LTX Fast's marble rolls past rods; chime impacts and vibration are not visible, and the texture shifts. LTX Pro cuts to the same fox; stepping out and looking up are not clear. H3 Max's petals open; three gears are indistinct, the subject drifts, and the final pulse is unconfirmed. Turbo shows a warm desk. LTX and MiniMax contain audio; synchronization was not assessed.

Sources, 2026-11-05; five clips captured 2026-11-09: estimated $2.126 for the four new clips plus $0.125 for Turbo, total $2.251; Azure Monitor cost metrics were empty and no invoice was available.
Request IDs: Kling 06f64fca-2ef2-4fcc-a677-2630af739e72; LTX Fast 740643d2-7598-42db-84c2-9f045bcf7cfa; LTX Pro 839f265e-599c-444b-aaa5-a77c48ce5f7c; H3 Max e9476e3d-41e9-428a-bfd4-ab13a026a85d. The Turbo request ID was not captured.
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/building-the-next-generation-of-multimodal-ai-experiences-with-fal-in-microsoft-/4570032
https://blog.fal.ai/kling-3-0-prompting-guide/
https://fal.ai/learn/tools/how-to-use-ltx-2-5
https://fal.ai/learn/tools/how-to-use-minimax-h3-max
-->

---
class: kimi-card-slide
---

# 4. Kimi K3.1 Pro brings text, images, and ~1M tokens of context.

<div class="brief-status"><span class="badge">Moonshot AI · Direct from Azure</span><span class="badge">GA · version 2026-11-04</span></div>
<div class="kimi-card">
<section class="kimi-identity">
<header class="model-name"><span class="model-mark"><img src="/recap-icons/kimi.svg" alt=""></span><h2>Kimi K3.1 Pro</h2><span class="model-variants">Kimi-K3.1-Pro</span></header>
<ContextScale />
<p class="model-pitch">Open-weight, multimodal, built for long-horizon agentic work.</p>
<table class="kimi-price" aria-label="Foundry token prices for Kimi K3.1 Pro and two peer models">
<thead><tr><th scope="col">Model</th><th scope="col">Input</th><th scope="col">Cached input</th><th scope="col">Output</th></tr></thead>
<tbody>
<tr class="kimi-price-current"><th scope="row">Kimi K3.1 Pro</th><td>$2.30</td><td>$0.23</td><td>$11.50</td></tr>
<tr><th scope="row">GPT-6.1 Sol</th><td>$2–4</td><td>$0.10–0.20</td><td>$10–15</td></tr>
<tr><th scope="row">Claude Sonnet 5.5</th><td>$2</td><td>$0.10</td><td>$10</td></tr>
</tbody>
</table>
<p class="kimi-price-note">Foundry USD / 1M tokens · GPT-6.1: short–long context</p>
</section>
<section class="kimi-specs">
<dl class="model-spec"><dt>Modalities</dt><dd>Text + image → text</dd></dl>
<dl class="model-spec"><dt>Type</dt><dd>Chat completion + reasoning</dd></dl>
<dl class="model-spec"><dt>Tool calling</dt><dd>Yes</dd></dl>
<dl class="model-spec"><dt>Languages</dt><dd>en · zh</dd></dl>
<dl class="model-spec"><dt>Lifecycle</dt><dd>GA · retires 2027-11-04</dd></dl>
<dl class="model-spec"><dt>Architecture</dt><dd>MoE · 2.8T total · 104B active</dd></dl>
<dl class="model-spec"><dt>Vision</dt><dd>MoonViT-V2 encoder</dd></dl>
<dl class="model-spec kimi-last"><dt>Weights</dt><dd>Open · Kimi K3.1 Pro License</dd></dl>
</section>
</div>

<!--
Kimi K3.1 Pro is Moonshot AI's open-weight model for long-horizon agentic work, sold directly from Azure. It accepts text and images and produces text, with about one million context tokens and up to 262,144 output tokens. Our original brief described preview; the current catalog labels version 2026-11-04 GA, checked November 10. We cannot confirm when the label changed. Launch pricing is two thirty input, twenty-three cents cached, and eleven fifty output per million tokens. Compare the peer prices by the same input, cached-input, and output columns. Check region, quota, and cost per successful task. A large window does not guarantee the model uses the relevant evidence.

Sources, 2026-11-05, checked 2026-11-10:
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/moonshot-ai%E2%80%99s-kimi-k3-1-pro-comes-to-microsoft-foundry/4570292 (announcement and launch price table)
https://ai.azure.com/catalog/models/Kimi-K3.1-Pro (Direct from Azure, version 2026-11-04, GA, text and image input, text output, 1048.576k context, 262.144k output)
https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#moonshot-ai-models-sold-by-azure (chat completion with reasoning content, tool calling, en and zh, text response format)
https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule#foundry-models-sold-by-azure (GA, retirement 2027-11-04)
https://huggingface.co/moonshotai/Kimi-K3.1-Pro (vendor model card: MoE 2.8T total and 104B activated parameters, MoonViT-V2, Kimi K3.1 Pro License)
https://ai.azure.com/explore/models/leaderboard (quality leaderboard, checked 2026-11-10: GPT-6.1 Sol and Claude Sonnet 5.5 0.85, FW-Kimi-K3 0.83)
https://learn.microsoft.com/azure/foundry/concepts/model-benchmarks (quality index combines reasoning, knowledge, QA, math, coding, and agentic/tool selection benchmarks)
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/introducing-gpt-6-1-sol-in-microsoft-foundry-advanced-intelligence-optimized-for/4560811 (GPT-6.1 Sol availability and Global Standard context tiers)
https://azure.microsoft.com/en-us/pricing/details/azure-openai/ (Azure OpenAI pricing)
https://prices.azure.com/api/retail/prices?$filter=contains%28meterName%2C%276.1%27%29%20and%20armRegionName%20eq%20%27eastus2%27 (GPT-6.1 Sol retail meters, checked 2026-11-10)
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/claude-sonnet-5-5-is-now-available-in-microsoft-foundry/4559774 (Foundry availability and input/output launch prices)
https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models-billing (Claude Consumption Units and current token-rate basis)
https://platform.claude.com/docs/en/about-claude/pricing (Claude Sonnet 5.5 input, cache-read, cache-write, and output rates)

Peer-selection basis: the user requested the newer GPT-6.1 Sol and Claude Sonnet 5.5. The live Foundry quality leaderboard lists each at a rounded 0.85 and FW-Kimi-K3 at 0.83. It does not list Kimi K3.1 Pro; FW-Kimi-K3 is a different model and offering, not a measured score for K3.1 Pro. These are comparison candidates, not a claim of equivalent performance on the audience's workload.

Price basis: Kimi K3.1 Pro shows the November 5 Direct from Azure launch rates, not Fireworks pricing; the catalog's View pricing link leads to that announcement, and a separate current K3.1 retail meter was not verified. GPT-6.1 Sol shows Global Standard on-demand short/long-context prices per 1M tokens: input $2/$4, cached input $0.10/$0.20, output $10/$15. Claude Sonnet 5.5 shows Global rates of $2 input, $0.10 cache read, and $10 output per 1M tokens; Foundry bills new Claude deployments through Azure Marketplace Claude Consumption Units using Anthropic's published rates. Existing deployments may retain per-model billing. Cache writes are separate: Claude lists $2.50 for 5-minute and $4 for 1-hour cache writes per 1M tokens. GPT-6.1 Sol lists $2.50/$5 short/long cache writes. The GPT context-tier threshold was not confirmed. Other deployment types, data zones, private offers, tools, images, and cache behavior can change the bill; confirm the applicable price before deployment.

Reference detail. Context: the Foundry catalog and the vendor card both state 1,048,576 tokens; the Learn models table lists 1,000,000 input tokens and 262,144 output tokens. The bars are proportional: output is one quarter of the window. The announcement's price table names the model "Kimi 3.1 Pro"; the catalog links to aka.ms/Kimi-k3-Pricing; confirm before you budget. The catalog adds that the model activates 16 of 896 experts and uses Kimi Delta Attention and Attention Residuals. The vendor API accepts reasoning_effort low, high, or max; Foundry support for those values is not verified here. The Learn region-availability tables did not list K3.1 Pro at check time, so the slide shows no region or deployment type. Vendor benchmarks are omitted. A separate Fireworks on Foundry offering, FW-Kimi-K3.1-Pro, announced November 10, has its own prices of 2.05, 0.20, and 10.35 dollars per 1M tokens; this slide shows only the November 5 Direct from Azure offering (https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/introducing-kimi-k3-1-pro-through-fireworks-on-microsoft-foundry/4571875). The three.js demo follows on the next slide. A separate long-context, image, and multi-hop benchmark is preserved outside the deck in demos/kimi-k3-1-pro-benchmark.
-->

---
class: demo-slide
---

# Kimi: build a three.js scene.

<KimiComparison />

<!--
I sent the identical kinetic-sculpture prompt at none, low, and high reasoning effort, with a twelve-thousand completion-token cap. The generated three.js documents are unedited; our wrapper provides the pinned runtime and an isolated frame, not code repairs. These captured calls used 4,833, 6,263, and 10,965 total tokens and took 18.78, 32.55, and 62.33 seconds. Reasoning tokens are included in output tokens, not an additional charge category. I will switch the setting, pause the scene, reset its view, and reveal the exact shared prompt. One sample per setting shows the work performed; it does not establish a causal quality ranking.

Source, 2026-11-05, checked 2026-11-09:
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/moonshot-ai%E2%80%99s-kimi-k3-1-pro-comes-to-microsoft-foundry/4570292
Capture measurements: 2026-11-09T09:00:40.715333Z; public/demos/kimi-k3-1-pro/manifest.json and recorded-results.json.
-->

---
class: demo-slide
---

# 5. Builder skills guide the coding agent.

<WritersRoomComparison />

<!--
One Foundry coding agent built two versions of the same writers room. Both used gpt-6-luna, web search, and the same prompt; only v2 received the Python builder skill. Builder skills guide .NET and Python development; they are not runtime skills in the shipped app. Both original local runs failed because they collected streamed text twice. A shared adapter fixed the defect, added hosted identity and web search, and preserved the generated code. Each version then completed one Foundry-hosted run: v1 in 35.1 seconds and v2 in 59.6 seconds. v2 used 59 percent fewer build tokens in this pair. One run each does not establish reliability or writing quality; hosted compute, model, and search use incur charges.

Sources, guide 2026-11-04, checked 2026-11-09:
https://devblogs.microsoft.com/agent-framework/give-your-coding-agent-a-head-start-with-microsoft-agent-framework-skills-for-net-and-python/
https://learn.microsoft.com/agent-framework/get-started/build-with-coding-agents
https://learn.microsoft.com/agent-framework/agents/skills
https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-code
https://azure.microsoft.com/pricing/details/foundry-agent-service/
Experiment recorded 2026-11-11, one build and one hosted run per version, with original and corrected local runs retained as recovery evidence. The skill is pinned to microsoft/agent-framework commit f1456440 (skills/agent-framework-builder-python); public/demos/writers-room-skill-compare/comparison.json and demos/writers-room-skill-compare/README.md.
-->

---
class: demo-slide
---

# Builder skills: from guidance to checked code.

<DemoCapture slug="maf-skills" />

<!--
I will follow the coding agent from the builder instructions into the application it produces. The captured Python application called the add tool once with nineteen and twenty-three, then returned forty-two. Its measured live run took 10.602 seconds. I can inspect the installed guidance, generated code, and execution transcript separately. The skill helps the coding assistant choose framework patterns and checks; it is not imported by the shipped application. The application configures its own Foundry client, instructions, and function tool. For developers, that gives us two review boundaries: check the assistant's development work, then check what the deployed application actually does.

Sources, guide 2026-11-04, checked 2026-11-09:
https://devblogs.microsoft.com/agent-framework/give-your-coding-agent-a-head-start-with-microsoft-agent-framework-skills-for-net-and-python/
https://learn.microsoft.com/agent-framework/get-started/build-with-coding-agents
https://github.com/microsoft/agent-framework/tree/main/skills
-->

---
class: improvement-loop-slide
---

# 6. Improvement loop links traces, reviewed outcomes, and canary promotion.

<ImprovementLoop />

<!--
I am presenting an implementation pattern, not a turnkey product launch. The production loop starts with traces and human-reviewed outcomes, tests tools in isolation, and evaluates a candidate against held-out regression cases before canary promotion. Agent Optimizer is preview. The guidance connects optimization to engineer review rather than granting the optimizer authority to ship its own changes. Developers should keep training and validation separate from the held-out release gate and measure production outcomes after the canary. The animation illustrates those boundaries; it is not live telemetry. The important change is making evidence and release controls part of one repeatable improvement process.

Source, 2026-11-06, checked 2026-11-09:
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/improve-production-agents-with-closed-loop-evaluations-in-microsoft-foundry/4569762
-->

---

# 7. Foundry Toolkit improves project connections, policy visibility, and build progress.

<div class="brief-status"><span class="badge">Foundry Toolkit for VS Code · 1.6.19</span></div>
<div class="brief-cards">
<div><h2>Connect</h2><p>Project-connection models in builders and playgrounds.</p></div>
<div><h2>Inspect policy</h2><p>Findings before model deployment.</p></div>
<div><h2>Watch the build</h2><p>Hosted-agent container progress in Output.</p></div>
</div>

<!--
I am focusing on the three Toolkit 1.6.19 changes that reduce friction while building. Project-connection models become available in Agent Builder, hosted-agent creation, and Model Playground. Policy findings appear in model details and before deployment, giving developers a chance to inspect governance constraints earlier. Audit findings are non-blocking; that does not make every policy effect advisory. Hosted-agent container build progress is visible in the Toolkit Output channel, which makes waiting easier to diagnose. The release also contains other improvements, but these cards isolate one useful story: discover the right model, inspect the deployment conditions, and observe the build.

Sources, release 2026-11-04, checked 2026-11-09:
https://microsoft.github.io/foundry-dev-tools/
https://marketplace.visualstudio.com/items?itemName=ms-windows-ai-studio.windows-ai-studio
-->

---

# 8. Foundry Canvas adds harness preview, a prompt gallery, and resource refresh.

<div class="brief-cards">
<div><h2>Choose a harness</h2><p>Prompt agents with harness.<br><span class="badge">Preview</span></p></div>
<div><h2>Start from a prompt</h2><p>Agent prompt gallery.</p></div>
<div><h2>Refresh resources</h2><p>Models, tools, toolboxes, skills.</p></div>
</div>

<!--
I am separating recently documented features from the version synchronization record. Foundry Canvas notes describe prompt agents with harness in preview, an agent prompt gallery, and resource refresh for models, tools, toolboxes, and skills. Those features make the Copilot-side workflow more practical without turning a version number into a feature announcement. The plugin repository has a 1.0.19 sync record, but the detailed published changelog does not yet provide a 1.0.19 feature section. I will not assign undocumented changes to that version. For developers, use the available feature notes to understand behavior and the sync record only to identify the plugin version.

Sources, recent notes and sync checked 2026-11-09:
https://github.com/microsoft/foundry-dev-tools/blob/main/microsoft-foundry/changelog.md
https://github.com/microsoft/foundry-dev-tools/tree/main/microsoft-foundry
https://github.com/microsoft/foundry-dev-tools/commit/bba484bffc275cc9640f61b7b7357be0f943e16b (1.0.19 sync, 2026-11-05T07:06:01Z)
https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/ (2026-10-28 preview announcement; pre-window context)
-->

---

# 9. ThinkingBox research checks the final state, not the completion claim.

<VerifiedState />

<!--
I am using a deliberately illustrative interaction to show why a completion message is weaker than checking the resulting state. ThinkingBox evaluates executable tasks in stateful environments. In this research, reinforcement learning on tasks outside the benchmark increased the number of tasks passed on every one of twenty attempts from thirty-eight to one hundred seven out of five hundred seven. That is a research-trained Qwen checkpoint, not a claim about the stock local model. Passing twenty recorded attempts also does not guarantee attempt twenty-one. For developers, the lesson is to verify the artifact or business record and measure repeatability, not merely collect a convincing transcript.

Source, 2026-11-06, checked 2026-11-09:
https://commandline.microsoft.com/thinkingbox-part-two-expanded-model-evals-reinforcement-learning-rewards/
-->

---

# Migration: check the runtime and deployment.

<div class="brief-migrations">
<div><section><h2>Agent Framework</h2><span class="badge">Python 1.24.0</span></section><p>Supported baseline: Python 3.11+.<br>3.10 can install, but is unsupported.<br>Beta Redis: rebuild legacy indexes and re-ingest.</p></div>
<div><section><h2>Foundry azd agents</h2><span class="badge">Extension 1.0</span></section><p>A bare image no longer suppresses registry provisioning.<br>Developer RBAC warnings are opt-in.<br>Role checks and automatic assignment stay enabled.</p></div>
</div>

<!--
I am grouping the changes that can alter an existing environment. Agent Framework Python 1.24.0 supports Python 3.11 and later; installability on 3.10 is not a support commitment. The beta Redis provider rejects legacy indexes, so I would schedule a controlled index rebuild and re-ingestion rather than discover it during a production request. In the azd agents extension, supplying a bare image no longer prevents registry provisioning. Developer RBAC warnings become opt-in, but role checks and automatic role assignment remain enabled. Developers should review their existing deployment configurations and permissions before upgrading, especially when their automation assumes previous provisioning behavior.

Sources, release notes checked 2026-11-09:
https://github.com/microsoft/agent-framework/releases/tag/python-1.24.0
https://github.com/Azure/azure-dev/blob/main/cli/azd/extensions/azure.ai.agents/CHANGELOG.md
-->

---

# Migration: update the client contract.

<div class="brief-migrations">
<div><section><h2>Python Projects</h2><span class="badge">2.10.0</span></section><p>Simulation-seed generation exposes service-required <code>max_samples</code>.</p></div>
<div><section><h2>.NET betas</h2></section><p>Review required <code>maxSamples</code> in Projects.<br>Use <code>BrowserAutomationToolboxTool</code> instead of the preview-named toolbox type.</p></div>
<div><section><h2>REST specifications</h2></section><p>OpenAPI + voice-schema update merged Nov 04.</p></div>
</div>

<!--
I am treating these as client-contract migration notes, not a service rollout announcement. Python azure-ai-projects 2.10.0 exposes the service-required max_samples field for simulation-seed generation and updates the sample to pass it directly. For .NET beta users, the current Projects and Agents changelogs are the upgrade authority: review the required sample-count parameter and the replacement BrowserAutomationToolboxTool name. An unreleased changelog entry must not be described as a shipped package. Finally, the November 4 OpenAPI and voice-schema merge is evidence of a specification update only. Developers must separately confirm that the endpoint, model, and region they intend to call are available.

Sources, changelogs/specification checked 2026-11-09:
https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/ai/azure-ai-projects/CHANGELOG.md
https://github.com/Azure/azure-sdk-for-net/blob/main/sdk/ai/Azure.AI.Projects/CHANGELOG.md
https://github.com/Azure/azure-sdk-for-net/blob/main/sdk/ai/Azure.AI.Projects.Agents/CHANGELOG.md
https://github.com/Azure/azure-rest-api-specs/tree/main/specification/ai-foundry
https://github.com/Azure/azure-rest-api-specs/pull/47288 (merged 2026-11-04T03:45:45Z)
https://github.com/Azure/azure-rest-api-specs/pull/47196 (merged 2026-11-04T19:17:30Z)
-->

---

# A cutoff is not a calendar date.

<div class="brief-window"><strong>Published before cutoff</strong><span>│</span><strong>Oct 30</strong><span>│</span><strong>This week's window</strong></div>
<div class="brief-quad">
<div><h2>JavaScript Projects 2.10.0</h2><p>Already published before the precise boundary.</p></div>
<div><h2>Agent Framework .NET 1.27.0</h2><p>Already published before the precise boundary.</p></div>
</div>

<!--
I am keeping these versions visible because developers may still need the migration context, but I am not counting them as new within this reporting window. JavaScript Projects 2.10.0 and Agent Framework .NET 1.27.0 were published before the precise October 30 cutoff. A date-only release summary can make a same-day package appear new when its publication time falls outside the window. The distinction is editorial, not a judgment about the importance of the release. I would still inspect the changelog before upgrading; I simply will not inflate this week's news count with packages already available at the start.

Sources, package/release records checked 2026-11-09:
https://github.com/Azure/azure-sdk-for-js/releases/tag/%40azure/ai-projects_2.10.0 (published 2026-10-30T17:10:46Z)
https://github.com/microsoft/agent-framework/releases/tag/dotnet-1.27.0 (published 2026-10-30T18:55:48Z)
Reporting cutoff: 2026-10-30T20:01:00Z.
-->

---
class: chapter
---

<div class="display">What belongs<br>in azure.yaml?</div>
<p class="lede">Conversation 1 · From code to hosted agent.</p>
<div class="brief-window"><strong>Code</strong><span>→</span><strong>Reviewed config</strong><span>→</span><strong>Local test</strong><span>→</span><strong>Deploy</strong></div>

<!--
I will ask what we can keep in a reviewed azure.yaml instead of configuring by hand. That question leads naturally to application code, deployment configuration, local Agent Inspector testing, and hosted deployment. I will use the GA walkthrough as the educational path even if our live environment is not ready. Before any real deployment, I need the required permissions, quota, azd 1.37 or later, and an understanding of the billable resources. The demo panel distinguishes captured evidence from live execution. Developers can reuse the review boundary immediately, without assuming that every viewer has the same Azure access or deployment environment.

Sources, announcement 2026-11-05, checked 2026-11-09:
https://devblogs.microsoft.com/foundry/microsoft-foundry-azure-developer-cli-ga/
https://github.com/Azure/azure-dev/tree/main/cli/azd/extensions/azure.ai.agents
-->

---
class: demo-slide
---

# azd: inspect configuration and execution.

<DemoCapture slug="azd-agent" />

<!--
I will start with the reviewed azure.yaml: agent code, project dependency, model version, deployment type, and runtime resources. The recorded Agent Inspector screenshot shows a real local request that took 396.8 seconds; I will show that as recorded evidence, not repeat it as our live path. The captured hosted invocation took about 11.9 seconds. The Run live button makes a new hosted request using our server-side configuration and Azure CLI identity. Source upload and remote build avoid requiring a local container build. For developers, configuration review, local inspection, and hosted execution are distinct checks; none substitutes for the others.

Sources, workflow checked 2026-11-09:
https://github.com/Azure/azure-dev/tree/main/cli/azd/extensions/azure.ai.agents
https://devblogs.microsoft.com/foundry/microsoft-foundry-azure-developer-cli-ga/
-->

---
class: chapter
---

<div class="display">Which coding tasks<br>fit your hardware?</div>
<p class="lede">Conversation 2 · Local coding with Copilot.</p>
<div class="brief-window"><strong>Model size</strong><span>→</span><strong>GPU + provider</strong><span>→</span><strong>Task + verification</strong></div>

<!--
I will use the Qwen walkthrough to discuss which coding tasks are practical on a developer's own hardware. I am not running this example on our machine because its hardware requirements exceed what we have. The example uses an approximately eighteen-gigabyte model and an NVIDIA GPU with at least twenty-four gigabytes of VRAM; CUDA and cuDNN require separate setup. Those are example-specific constraints, not a blanket requirement for every local model. Local inference describes where model execution happens, not whether every surrounding Copilot operation is offline. Developers should check the execution provider, memory fit, network boundaries, and code-validation path before selecting this workflow.

Sources, Local releases checked 2026-11-09:
https://github.com/microsoft/Foundry-Local/releases/tag/v2.3.0
https://github.com/microsoft/Foundry-Local/releases/tag/cli-preview-0.13.0
https://devblogs.microsoft.com/foundry/foundry-local-agentic-coding-qwen3-8-27b/
-->

---

# MAI Image 2.6: check the deployment status.

<div class="brief-cards">
<div><h2>Oct 27</h2><p>Announcement:<br>2.6 + Flash called GA.</p></div>
<div><h2>Nov 05</h2><p>October roundup:<br>2.6 called preview.</p></div>
<div><h2>Learn guide</h2><p>Older guidance:<br>both listed as preview.</p></div>
</div>

<!--
I am preserving the status conflict instead of smoothing it into a more confident story. The October 27 announcement calls MAI Image 2.6 and Flash generally available. The November 5 October roundup describes 2.6 as preview, while the older Microsoft Learn deployment guide labels both as preview. Those statements do not establish a new GA milestone or a downgrade during this reporting week. For developers, the decision point is the actual deployment's current status, supported region, and applicable terms. I would confirm those before making a production recommendation. This is useful context about inconsistent public labels, not another ranked launch.

Sources, 2026-10-27/2026-11-05 and older Learn guide, checked 2026-11-09:
https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-october-2026/
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/mai-image-2-6-and-mai-image-2-6-flash-are-now-generally-available-in-microsoft-f/4566327
https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-image
-->

---

# A roundup is a reference, not this week's launch list.

<div class="brief-quad">
<div><h2>Useful on screen</h2><p>October Foundry roundup.<br>Ignite session list.</p></div>
<div><h2>Keep the boundary</h2><p>October launches are not new this week.</p></div>
<div><h2>RSS was empty</h2><p>Microsoft AI discovery coverage was limited.</p></div>
<div><h2>Sitemap is not proof</h2><p>No newly dated MAI announcement found in the window.</p></div>
</div>

<!--
I will keep the October roundup available as an on-screen reference, especially its Ignite session list. Its publication this week does not move October launches into this week's reporting window. The Microsoft AI RSS feed was empty, and its public sitemap did not reveal a newly dated MAI model announcement in this window. That describes the coverage of those discovery channels, not proof that no other announcement exists. Developers should use the roundup to find sessions and revisit relevant capabilities, while keeping launch dates and model status grounded in the direct sources. I am separating useful navigation from claims of completeness.

Sources, roundup 2026-11-05; RSS/sitemap coverage supplied by editorial brief, checked 2026-11-09:
https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-october-2026/
https://microsoft.ai/
-->

---
class: chapter
---

<div class="display">Build it.<br>Inspect it.<br>Verify the outcome.</div>
<p class="lede">Reviewed configuration. Hardware fit.<br>Model choice. Evidence before promotion.</p>

<!--
I will close with one developer habit: make the next boundary observable. Put deployment intent in reviewed configuration. Check hardware fit before choosing a local coding model. Select video and long-context models according to the task, availability, preview status, and cost. Use builder guidance to improve development without confusing it with runtime capabilities. Finally, verify the resulting artifact or business state and gate improvement on held-out checks. The week's research does not guarantee that an agent succeeds, but it strengthens the case for measuring real completion. Our demo panels keep missing, captured, and live evidence separate so that the show follows that same standard.

Sources, 2026-11-05/06, checked 2026-11-09:
https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/improve-production-agents-with-closed-loop-evaluations-in-microsoft-foundry/4569762
https://commandline.microsoft.com/thinkingbox-part-two-expanded-model-evals-reinforcement-learning-rewards/
-->
