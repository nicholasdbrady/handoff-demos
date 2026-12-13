# Open model to working agent

**DRAFT for The Handoff, Monday, December 14, 2026, 8:00–9:00 AM PT.**
A 20-slide deck, plus two hidden slides, with three demo segments: Hugging
Face's hf-azure on Microsoft Foundry, Freehand in Microsoft Agent Framework, and
this week's SDK and sample updates. The SDK desk reads like release notes: each
item shows a status badge, a scenario, a benefit, the focused lines of a
runnable file in `snippets\`, and, on the next click, a diagram.

The deck follows the Broadcast frame rules in the repository's `DESIGN.md`:
one assertion headline per slide, text and code at 33 canvas px (36px at 1080p
in the Side-by-side scene), and 6–10 code lines. Notes run `SAY:`, `DEMO:`,
`FALLBACK:`, `SCENE:`, then caveats, TODOs, and dated sources.

That floor is a house target for the landscape 1080p stream, not a phone
guarantee: on a 360px-wide portrait view, code renders at about 7px. Phone
viewers need landscape or full screen; the full runnable files are in
`snippets\`.

No demo has been rehearsed, no Azure resource provisioned, and no recording
made. Every live value on a slide is a labeled placeholder. Presenter notes mark
each one with `TODO (live result)` or `TODO (prep)`.

## Present the slides

From the repository root, use Node.js 22.12 or later:

```powershell
Set-Location open-model-to-agent
npm ci --registry=https://packagefeedproxy.microsoft.io/npm/
npm run dev
```

Open the URL that Slidev prints, normally <http://localhost:3140/>. Add
`/presenter` for notes. On Windows the server can bind to IPv6 `::1`, so use
`localhost`, not `127.0.0.1`. Stop with Ctrl+C. Presenting needs no Python,
Azure sign-in, or adapter.

| Slides | Segment | Show time (PT) | Slides with a live dependency |
| --- | --- | --- | --- |
| 1 | Cold open | 08:00–08:03 | None |
| 2–7 | hf-azure to Foundry (lead demo) | 08:03–08:21 | 3–7, hidden coding-agent slide |
| 8–13 | Freehand in Agent Framework | 08:21–08:33 | 11, 12, 13, hidden acceptance-check slide |
| 14–19 | SDK and sample desk | 08:33–08:45 | 14, 15–19 (snippets checked offline only) |
| 20 | Close | 08:58–09:00 | None |

The 08:45–08:58 audience-question and Q&A segments are not in this deck.

Slides 1–3, 7, 8, 13, 14, and 20 also clear the Standout scene's ticker band
and provisional facecam box. The others carry `SCENE: Side-by-side` in their
notes.

Two slides use `hide: true` and do not appear in the presentation or presenter
view until you change them to `hide: false`:

- **You can put a coding agent on it.** (after slide 6). Show it only if
  rehearsal confirms a tool-calling model works with the chosen harness.
- **Our rehearsal answers three questions.** (after slide 13). Show it only
  with values from a real rehearsal run.

Slide numbers after a hidden slide increase by one when you show it.

## Build-out runbook

Do these steps in order on the work laptop, with your own subscription. Keep
every identifier off screen and out of Git. Replace each `<PLACEHOLDER>` in your
local `.env` or shell only. Deployments, model calls, and Docker runs can incur
charges.

```powershell
# Run inside open-model-to-agent
Copy-Item .env.example .env
```

| Placeholder | Meaning |
| --- | --- |
| `<SUBSCRIPTION_ID>` | Azure subscription for the show |
| `<REGION>` | Region with quota for the chosen template and the Freehand model |
| `<RESOURCE_GROUP>` | Resource group for show resources |
| `<FOUNDRY_ACCOUNT_NAME>` | Foundry resource used by hf-azure and the project |
| `<FOUNDRY_PROJECT_NAME>` | Foundry project for the Freehand model deployment |
| `<HF_MODEL_ID>` | Hugging Face model in the Foundry collection |
| `<DEPLOYMENT_NAME>` | hf-azure deployment name; replaces `my-gemma-4` on slides 4–7 and the hidden coding-agent slide |
| `<FREEHAND_MODEL>` | Model deployment name for the Freehand samples |

### 1. Subscription, resource group, and region

- [ ] Sign in off screen: `az login`, then `az account set --subscription <SUBSCRIPTION_ID>`.
- [ ] Choose `<REGION>`. It must have managed compute quota for the chosen
      template's accelerator and offer a suitable Freehand model.
- [ ] Use an existing resource group or create one:
      `az group create --name <RESOURCE_GROUP> --location <REGION>`.

### 2. Foundry account and project

- [ ] Use an existing Foundry resource, or create one with hf-azure:
      `hf azure microsoft-foundry accounts create <FOUNDRY_ACCOUNT_NAME> --resource-group <RESOURCE_GROUP> --location <REGION>`.
- [ ] Create or select `<FOUNDRY_PROJECT_NAME>` in that resource. Confirm the
      current portal or CLI steps and required role assignments in Microsoft
      Learn (Learn MCP) before you run them.
- [ ] In `.env`, set `AZURE_SUBSCRIPTION_ID`, `FOUNDRY_ACCOUNT_NAME`, and
      `FOUNDRY_PROJECT_ENDPOINT`
      (`https://<FOUNDRY_ACCOUNT_NAME>.services.ai.azure.com/api/projects/<FOUNDRY_PROJECT_NAME>`).

### 3. hf-azure model, template, and quota

- [ ] Install the `hf` CLI, then the extension:
      `hf extensions install huggingface/hf-azure`. Confirm that
      `hf azure --help` lists `models`, `deploy`, `deployments`, `quota`, and `capacity`.
- [ ] Disable telemetry in every demo shell: `$env:HF_HUB_DISABLE_TELEMETRY = "1"`.
- [ ] Browse and compare: `hf azure microsoft-foundry models list --search "<family>"`,
      then `hf azure microsoft-foundry models <HF_MODEL_ID> deployment-templates`.
- [ ] Check `hf azure microsoft-foundry quota` and `capacity` (confirm arguments
      with `--help`). If their output shows subscription or tenant IDs, run them
      off screen. Request quota or choose another template or region if needed.
- [ ] If you plan to show the hidden coding-agent slide, choose a model that supports tool calling.
- [ ] Record model, template, accelerator, context length, estimated hourly
      price, and region in slide 4's notes. Replace the authors' example model
      and `my-gemma-4` on slides 4–7 and the hidden coding-agent slide.

### 4. Rehearsal and recording fallback (Sunday, December 13)

- [ ] Deploy: `hf azure microsoft-foundry deploy <HF_MODEL_ID> --name <DEPLOYMENT_NAME>`.
      Time it. The authors estimate about 20 minutes; it can vary.
- [ ] Record a short, sanitized provisioning clip for slide 5. No IDs, keys,
      or terminal history. Save under `recordings\` (git-ignored).
- [ ] Off screen, set the client variables. This is a PowerShell form of the
      README's `jq` commands; check it once before relying on it. **Never show
      these commands or their output.**

      ```powershell
      $env:OPENAI_BASE_URL = (hf azure microsoft-foundry accounts info -o json | ConvertFrom-Json).openai_base_url
      $env:OPENAI_API_KEY = (hf azure microsoft-foundry accounts keys -o json | ConvertFrom-Json).key1
      ```

- [ ] Run the slide 6 request with a harmless prompt. Optionally launch a coding
      agent on a disposable toy project. If it works, set the coding-agent slide
      to `hide: false`. Never use this repository or a work account.
- [ ] Delete after rehearsal unless you accept overnight billing:
      `hf azure microsoft-foundry deployments delete <DEPLOYMENT_NAME> --wait`.

### 5. Pre-provisioning on Monday

Billing runs from deployment until deletion. Budget about 2.5 hours of the
template's estimated hourly price.

- [ ] **By 06:45 PT:** start the deployment. Start earlier if the rehearsal took
      much longer than 20 minutes.
- [ ] **By 07:30 PT:** smoke-test the slide 6 request off screen.
- [ ] **07:40 PT gate:** if it is not ready, plan to use the recording and the
      static walkthrough, and say "I'll walk through" in the cold open.
- [ ] **On air, 08:08 PT:** switch to the prepared endpoint or static
      walkthrough. Hard out 08:21.

### 6. Freehand model deployment, pricing, and runs

- [ ] Deploy `<FREEHAND_MODEL>` in `<FOUNDRY_PROJECT_NAME>`, then set
      `FOUNDRY_MODEL` in `.env`.
- [ ] Set the meter's pricing constants from current Azure pricing for that
      deployment type and region. Record the source and date. Meter dollars are
      list-price estimates, not an invoice.

      | Sample | Where | Keys |
      | --- | --- | --- |
      | Python | `DEFAULT_COSTS_PER_MILLION` in `freehand_harness.py` | `default`, `input_token_count`, `output_token_count`, `cache_creation_input_token_count`, `cache_read_input_token_count`, `reasoning_output_token_count` |
      | .NET | `ModelPricing.Default` in `UsageMeterChatClient.cs` | Per the sample source |

- [ ] **Python path (WSL with Docker):** Python 3.11+ and `uv`. First reconcile
      the Agent Framework repository advisory, which still says to pin
      `agent-framework==1.26.0`, with `python-1.27.0`, which contains the
      sample. Then, from `python/` in a clone of `microsoft/agent-framework`:
      `uv run samples/02-agents/harness/freehand_harness.py`.
- [ ] **.NET path (Windows):** Docker Desktop with Linux containers, the .NET 11
      SDK, and the .NET 10 runtime. From
      `dotnet/samples/02-agents/Harness/Harness_Step06_Freehand`: `dotnet run --tl:off`.
- [ ] Use the `agent-framework-builder-python` or `agent-framework-builder-dotnet`
      skill with Microsoft Learn MCP to verify APIs. In particular, confirm
      `DockerShellTool` default container flags before slide 12 calls them
      framework defaults.
- [ ] **Acceptance check (hidden slide after slide 13):** Did the model edit `transcript.jsonl`?
      Did the ledger tests pass? What did it cost? The .NET sample prints
      `Transcript edits: N (reverted: M)`. For Python, inspect the bash commands
      that touch the transcript. Record model, date, and prices. Fill the slide,
      then set it to `hide: false`.
- [ ] Optionally record one run as a fallback. Label it as recorded.

### 7. SDK desk: sources and snippets

- [ ] On Sunday or Monday, recheck the registries and official feeds named in
      the editorial brief. Add only verified material changes.
- [ ] Find Microsoft Learn pages for preview connection authorization and
      hosted-agent egress credential rules; add them to the notes of slides 16
      and 17. On December 12, only the AgentBlueprint endpoint page (default
      scope `api://<agent-blueprint-client-id>/access_agent`) and adjacent
      RAI-policy egress pages were found. Slide 16's scope is an inference from
      the SDK wording; verify it.
- [ ] Decide whether to add the Agent Framework migration ledger and the .NET
      Foundry Local sample (microsoft/agent-framework#10644) to slides 14–19.
- [ ] Run each snippet below against your subscription, off stream. Each has
      been checked offline only: no snippet has called Azure.

Each snippet reads placeholders from environment variables and signs in with
`DefaultAzureCredential` (or `InteractiveBrowserCredential` for the user in
slide 16). Set the variables in your shell or `.env`, never on a slide. From
this folder, `uv run` builds a temporary environment with the pins shown, so
nothing is installed into the repository:

| Slide | Snippet | Run | Also needs | Creates (clean up) |
| --- | --- | --- | --- | --- |
| 15 | `snippets\skills.py` | `uv run --no-project --python 3.13 --with azure-ai-projects==2.12.0 --with azure-identity snippets\skills.py` | `FOUNDRY_PROJECT_ENDPOINT` | Skill `product-support`: `project.skills.delete("product-support")` |
| 15 | `snippets\skills_beta.py` (the "before") | Same, with `azure-ai-projects==2.11.0` | Same | Same skill |
| 15 | `snippets\skills.ts` | In a temporary folder outside the repo: `npm init -y`, set `"type": "module"`, `npm install @azure/ai-projects@2.12.0 @azure/identity`, copy the file, then `node skills.ts` (Node.js 23.6 or later strips the types) | Same | Same skill |
| 16 | `snippets\connection_authorization.py` | `uv run --no-project --python 3.13 --with azure-ai-projects==2.12.0 --with azure-identity snippets\connection_authorization.py` | `FOUNDRY_AGENT_NAME`, `FOUNDRY_OAUTH_CONNECTION_NAME`, `AGENT_BLUEPRINT_CLIENT_ID`, `AZURE_TENANT_ID`, `CLIENT_APP_ID`; a test user and a test OAuth connection | A user grant: `project.agents.revoke_authorization(agent, connection)` |
| 17 | `snippets\egress_rules.py` | `uv run --no-project --python 3.13 --with azure-ai-projects==2.12.0 --with azure-identity snippets\egress_rules.py` | `FOUNDRY_HOSTED_AGENT_NAME`, `FOUNDRY_AGENT_CONTAINER_IMAGE`; a test hosted-agent image | An agent version: `project.agents.delete_version(agent, version)` |
| 18 | `snippets\snapshot_hooks.py` | `uv run --no-project --python 3.13 --with azure-ai-agentserver-responses==2.4.0 --with azure-ai-agentserver-core==2.3.0 --with azure-ai-projects==2.11.0 --with azure-identity snippets\snapshot_hooks.py`, then POST to `http://localhost:8088/responses` | `FOUNDRY_PROJECT_ENDPOINT`. To test the hooks for real, deploy with snapshots enabled as the foundry-samples #1226 README describes | A local server; stop it. Delete any hosted agent you deploy |
| 19 | `snippets\routines_mention.py` | `uv run --no-project --python 3.13 --with microsoft-agents-activity==1.10.0 --with pyjwt snippets\routines_mention.py` (1.10.0 imports `jwt` without declaring PyJWT; the sample gets it through azure-identity) | Nothing; it prints the routing table offline | Nothing |

- [ ] Record each result (pass or the exact error) in the slide's notes, and
      remove that slide's `TODO (work laptop)` line only after a real run.
- [ ] Slide 15's Monaco diff shows an excerpt of `skills_beta.py` and
      `skills.py` (the version pin and the `create` call). If you edit those
      lines in either file, edit the diff in `slides.md` too; `npm run dev`
      and `npm run build` stop with an error while a shown line is missing
      from its file.
- [ ] `snippets\egress_rules.py` omits the `enableVnextExperience` metadata that
      the 2.12.0 from-image sample passes. Check whether the service needs it.

### 8. Cleanup after the show

- [ ] `hf azure microsoft-foundry deployments delete <DEPLOYMENT_NAME> --wait`.
      Verify the exact name off screen first. Closing the terminal is not cleanup.
- [ ] List deployments again to confirm deletion (check syntax with `--help`).
- [ ] Review whether `<FREEHAND_MODEL>` should stay deployed.
- [ ] Remove leftover sandbox containers: `docker ps --filter name=af-shell-`,
      then `docker rm -f <id>`. Delete the temporary `freehand-*` workspaces;
      treat their contents as model-written.
- [ ] Delete `<RESOURCE_GROUP>` only if it was created for this show, after
      verifying its name.
- [ ] Delete the test skill, test agent versions, and any snapshot test agent
      from step 7, and revoke test user grants.
- [ ] Keep `.env`, recordings, and captures out of Git.

## Checks

```powershell
npm run typecheck
npm run build
```

The deck has one layout (`layouts\release-note.vue`), Monaco, Mermaid, and
Shiki setup files in `setup\`, and runnable snippets in `snippets\`. It has no
automated tests. `vite.config.ts` adds one local plugin that fails dev and build
start if slide 15's inline diff shows a line that is not in the snippet files.
Slidev 53 logs a known Twoslash/FloatingVue `Popper` error in development; other
console errors are failures.

Slide 15's diff is read-only: a click or Tab into it returns focus to the slide
(`setup\monaco.ts`), so arrow keys, PageDown, and Space keep navigating.
Editable Monaco editors keep focus as usual.

If Monaco on slide 15 shows the wrong colours after you add or change a file in
`setup\`, your browser has cached an old module: hard-reload the page (Ctrl+F5).

## Sources

- [hf-azure](https://github.com/huggingface/hf-azure) and the
  [author walkthrough](https://huggingface.co/blog/alvarobartt/hf-azure-cli) (Dec 2, 2026)
- [Freehand with Agent Framework](https://devblogs.microsoft.com/agent-framework/freehand-with-maf/) (Dec 10, 2026)
- [Python Freehand sample](https://github.com/microsoft/agent-framework/blob/70243ae1fd36da432cd62a6885abfabeb4cac40b/python/samples/02-agents/harness/freehand_harness.py)
  and [.NET Freehand sample](https://github.com/microsoft/agent-framework/blob/334885d2aa6cd94f3ab546df1edcd072417a5908/dotnet/samples/02-agents/Harness/Harness_Step06_Freehand/README.md)
- [azure-ai-projects 2.12.0 changelog](https://github.com/Azure/azure-sdk-for-python/blob/azure-ai-projects_2.12.0/sdk/ai/azure-ai-projects/CHANGELOG.md)
- [foundry-samples#1226](https://github.com/microsoft-foundry/foundry-samples/pull/1226)
  and [foundry-samples#1234](https://github.com/microsoft-foundry/foundry-samples/pull/1234)

Each slide's presenter notes carry its dated sources and qualifiers.
