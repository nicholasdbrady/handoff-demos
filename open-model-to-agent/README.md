# Open model to working agent

Deck for The Handoff, Monday, December 14, 2026, 8:00–9:00 AM PT (aired).
A 20-slide deck, plus two hidden slides, with three demo segments: Hugging
Face's hf-azure on Microsoft Foundry, Freehand in Microsoft Agent Framework, and
this week's SDK and sample updates. The SDK desk reads like release notes: each
item shows a status badge, a scenario, a benefit, and a Code / Flow / Output
panel whose **Run live** button runs the snippet against your own Foundry
project.

The deck follows the Broadcast frame rules in the repository's `DESIGN.md`:
one assertion headline per slide, text and code at 33 canvas px (36px at 1080p
in the Side-by-side scene), and 6–10 code lines. Notes run `SAY:`, `DEMO:`,
`FALLBACK:`, `SCENE:`, then caveats, `CHECK:` items to verify before you
present, and dated sources.

That floor is a house target for the landscape 1080p stream, not a phone
guarantee: on a 360px-wide portrait view, code renders at about 7px. Phone
viewers need landscape or full screen; the full runnable files are in
`snippets\`.

The December 13 rehearsal ran the .NET Freehand ledger and the GA Skills
create/read flow. The ledger passed 10/10 tests with zero transcript edits;
the temporary skill was deleted. Each slide's notes keep its dated results.

## Present the slides

From the repository root, use Node.js 22.12 or later:

```powershell
Set-Location open-model-to-agent
npm ci --registry=https://packagefeedproxy.microsoft.io/npm/
npm run dev
```

Open the URL that Slidev prints, normally <http://localhost:3140/>. Add
`/presenter` for notes. On Windows the server can bind to IPv6 `::1`, so use
`localhost`, not `127.0.0.1`. Stop with Ctrl+C. Viewing the deck needs no
Python or Azure sign-in; slide 11's opt-in live run uses the runner below.

| Slides | Segment | Show time (PT) | Slides with a live dependency |
| --- | --- | --- | --- |
| 1 | Cold open | 08:00–08:03 | None |
| 2–5 | hf-azure: choose, then deploy live (lead demo) | 08:03–08:13 | 3–5 (slide 5 starts a billable deployment) |
| 6–11 | Freehand in Agent Framework (the deployment finishes meanwhile) | 08:13–08:28 | 9, 10, 11, hidden acceptance-check slide |
| 12 | hf-azure return: call the live deployment | 08:28–08:33 | 12, hidden coding-agent slide |
| 13–18 | SDK and sample desk | 08:33–08:45 | 14–18 (Run live: `snippets\sdk_live.py`) |
| 19 | Close | 08:58–09:00 | None |

The 08:45–08:58 audience-question and Q&A segments are not in this deck.

Slides 1, 2, 6, 13, and 19 also clear the Standout scene's ticker band
and provisional facecam box. The others carry `SCENE: Side-by-side` in their
notes.

Three slides use `hide: true` and do not appear in the presentation or presenter
view until you change them to `hide: false`:

- **Only a delete stops the billing.** (after slide 5). Cut from the live
  show; cleanup is in section 8.
- **You can put a coding agent on it.** (after slide 12). Show it only if
  rehearsal confirms a tool-calling model works with the chosen harness.
- **Our rehearsal answers three questions.** (after slide 12 and the coding-agent slide). Show it only
  with values from a real rehearsal run.

Slide numbers after a hidden slide increase by one when you show it.

## Run the live demos yourself

The live slides call your own Azure resources through small loopback adapters
in `snippets\`. Each adapter reads one local `.env` file; nothing is typed into
a slide, and the browser never sees a key or endpoint.

You need Python tooling [`uv`](https://docs.astral.sh/uv/) (it builds each
adapter's pinned environment on first run), the Azure CLI signed in with
`az login`, and, for slide 11, Docker in Linux-container mode.

```powershell
# Inside open-model-to-agent
Copy-Item .env.example .env   # then fill in only the groups you want to run
npm run dev                   # the slides, http://localhost:3140/
```

Start the adapters you need, each in its own terminal, from the same folder:

| Slides | Start | Fill in `.env` | Port |
| --- | --- | --- | --- |
| 9–11 Freehand | `docker pull python:3.13-slim`, then `npm run live:freehand` | `FOUNDRY_PROJECT_ENDPOINT`, `FOUNDRY_MODEL` | 3141 |
| 12 hf-azure call | `npm run live:hf` | `AZURE_SUBSCRIPTION_ID`, `FOUNDRY_ACCOUNT_NAME`, `HF_LIVE_DEPLOYMENT` (and optional `HF_BACKUP_DEPLOYMENT`); the adapter fetches the account's endpoint and key itself | 3142 |
| 14–18 SDK desk | `npm run live:sdk` | `FOUNDRY_PROJECT_ENDPOINT`; plus `FOUNDRY_AGENT_CONTAINER_IMAGE` (16) and `FOUNDRY_AGENT_NAME`, `FOUNDRY_OAUTH_CONNECTION_NAME` (15) | 3143 |

`.env.example` explains every variable. A demo whose variables are missing
shows that on its slide instead of failing silently, and the others still run.
`vite.config.ts` proxies `/api/freehand/run`, `/api/hf`, and `/api/sdk` to
these ports; all of them listen on `127.0.0.1` only. Live runs can incur
charges: slide 5 creates a GPU deployment, slides 11–12 make model calls, and
slides 14 and 16 create (then delete) disposable resources. Section 8 lists
what to clean up.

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
| `<DEPLOYMENT_NAME>` | hf-azure deployment name; slides 5 and 12 and the hidden coding-agent slide use `gemma-4-live` (`HF_LIVE_DEPLOYMENT`); the optional prepared backup is `HF_BACKUP_DEPLOYMENT` |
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
      If the package mirror cannot serve hf-azure 0.4.0, use the verified
      official v0.4.0 source in an isolated `uv` environment. Run the same
      subcommands after:
      `uv run --no-project --isolated --with 'hf-azure @ git+https://github.com/huggingface/hf-azure@3281edd9cda6ee5c304df9e8337b0873450f387d' hf-azure`.
- [ ] Disable telemetry in every demo shell: `$env:HF_HUB_DISABLE_TELEMETRY = "1"`.
- [ ] Browse and compare: `hf azure microsoft-foundry models list --search "<family>"`,
      then `hf azure microsoft-foundry models <HF_MODEL_ID> deployment-templates`.
- [ ] Check `hf azure microsoft-foundry quota` and `capacity` (confirm arguments
      with `--help`). If their output shows subscription or tenant IDs, run them
      off screen. Request quota or choose another template or region if needed.
- [ ] If you plan to show the hidden coding-agent slide, choose a model that supports tool calling.
- [ ] Record model, template, accelerator, context length, estimated hourly
      price, and region in slide 4's notes. Replace the authors' example model
      and the deployment name on slides 5 and 12 and the hidden coding-agent slide.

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

- [ ] In the same off-screen shell, set `HF_DEPLOYMENT_NAME` to the prepared
      deployment name. From this deck directory, run the slide 12 request:
      `uv run --no-project --isolated --with openai==3.65.0 snippets\hf_chat.py`.
      This makes one real, bounded request. Optionally launch a coding
      agent on a disposable toy project. If it works, set the coding-agent slide
      to `hide: false`. Never use this repository or a work account.
- [ ] Delete after rehearsal unless you accept overnight billing:
      `hf azure microsoft-foundry deployments delete <DEPLOYMENT_NAME> --wait`.

### 5. Pre-provisioning on Monday

Billing runs from deployment until deletion. Budget about 2.5 hours if
deploying in the morning, or the full elapsed time if keeping it overnight.

- [ ] **By 06:45 PT:** if the rehearsal deployment was kept overnight, check
      it rather than creating another. Otherwise start the deployment, earlier
      if the rehearsal took much longer than 20 minutes.
- [ ] **By 07:30 PT:** smoke-test the slide 12 request off screen against the backup.
- [ ] **By 07:30 PT:** off screen, confirm A100_80GB quota has room for a
      second instance (`hf azure microsoft-foundry quota`; Dec 14 00:30 PT:
      1 of 8 used) and that `gemma-4-live` is not already a deployment name.
- [ ] **On air, slide 5, by 08:11 PT:** run the deploy command on the slide
      (`--no-wait`). It is billable and keeps the backup up.
- [ ] **Before the show:** start the slide 12 adapter (below) off screen.
- [ ] **On air, slide 12, about 08:28 PT:** the slide's chips show each
      deployment's state. Review the Python call, then click **Call live** when
      `live · Ready`; the slide switches to the model response as it streams.
      Otherwise say so, select the `backup` chip, and click **Call backup**.

**Slide 12 adapter (off screen, same host as Slidev).** It keeps the
endpoint URL and key in its own process, accepts only the two deployment names,
sends one fixed synthetic status-update prompt, and streams the structured reply
to the slide through the Vite proxy on loopback port 3142. Never show this terminal.

```powershell
npm run live:hf
```

It reads `.env`. When `OPENAI_BASE_URL` and `OPENAI_API_KEY` are empty, it
asks the pinned hf-azure for them once at start (`AZURE_SUBSCRIPTION_ID`,
`FOUNDRY_ACCOUNT_NAME`) and never prints them. It checks each deployment's
status every 15 seconds (override the CLI with `HF_AZURE_CMD="hf azure"`).
`HF_LIVE_DEPLOYMENT` defaults to `gemma-4-live`; leave `HF_BACKUP_DEPLOYMENT`
empty to show the backup chip as "Not set". Restart Slidev after changing
`vite.config.ts`.

### 6. Freehand model deployment, pricing, and runs

**Slide 11 (Python, Windows PowerShell or a shell on the same host as
Slidev):** Start Docker in Linux-container mode, then run the following in a
separate terminal from `open-model-to-agent`. It reads `FOUNDRY_PROJECT_ENDPOINT`
and `FOUNDRY_MODEL` from `.env` and uses the existing Azure CLI sign-in. Do not
expose the runner or enable remote Slidev access.

```powershell
docker pull python:3.13-slim
npm run live:freehand
```

In the Slidev dev server, open slide 11 and click **Run live** to make a bounded
billable inference run. The browser sends no prompts or credentials. The model
chooses commands in an offline disposable container; a host-side answer key
checks the exact total and citations. Input tokens are provider-reported and
include cached input. No side-by-side performance claim. The runner is a
standalone Python illustration, not the upstream Agent Framework sample. Stop
the runner with Ctrl+C after the show. A static export does not have the dev
proxy; use the presenter-note fallback there.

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
      `DockerShellTool` default container flags before slide 10 calls them
      framework defaults.
- [ ] **Acceptance check (hidden slide after slide 12):** Did the model edit `transcript.jsonl`?
      Did the ledger tests pass? What did it cost? The .NET sample prints
      `Transcript edits: N (reverted: M)`. For Python, inspect the bash commands
      that touch the transcript. Record model, date, and prices. Fill the slide,
      then set it to `hide: false`.
- [ ] Optionally record one run as a fallback. Label it as recorded.

### 7. SDK desk: sources and snippets

- [ ] Before presenting again, recheck the package registries and release
      notes; the slides describe azure-ai-projects 2.12.0 (December 2026).
- [ ] Each slide's `LIVE RUN` note records the last real result. The JS Skills
      flow (`snippets\skills.ts`) has not been verified against Azure.

#### Live runs in the slides (slides 14–18)

Each SDK slide has a Code / Flow / Output panel with a **Run live** button.
The button calls a loopback adapter that runs the snippet code for real and
streams its output into the slide; nothing is replayed. Fill in the SDK desk
group in `.env`, sign in with `az login`, then start the adapter from this
folder:

```powershell
npm run live:sdk
```

It listens on `127.0.0.1:3143` only; `vite.config.ts` proxies `/api/sdk` to
it (restart `npm run dev` after changing the proxy). On start it pre-installs
the snapshot and Routines environments; each slide's button is disabled until
its demo reports ready. One run at a time; every run requires the
`X-Sdk-Demo: 1` header the slide sends.

| Slide | What Run live does | Leaves behind |
| --- | --- | --- |
| 14 Skills | Creates `product-support-<random>` v1, then v2 as the default; lists versions; shows that no `Foundry-Features` header was sent (GA); deletes the skill | Nothing |
| 15 OAuth consent | Reads the agent's Blueprint and the connection type. With `AZURE_TENANT_ID` and `CLIENT_APP_ID` set, signs in a test user for `api://<blueprint>/access_agent`, calls `get_authorization`, and opens the grant link in the browser if required (never printed). Without them it stops before sign-in and says so | A user grant, only if consented: revoke it |
| 16 Egress | Builds the definition from `egress_rules.py`, shows the rule, and calls `create_version` on `handoff-egress-<random>`; if created, reads the stored rule and deletes the agent. On December 13 the service answered 400 "Credential rules are not enabled for this subscription", which the panel shows | Nothing |
| 17 Snapshot hooks | Starts `snapshot_hooks.py` on `127.0.0.1:8098` and calls `/responses`, `/_agent/before-snapshot`, `/_agent/after-restore`, `/responses`; shows the hooks closing and reopening clients. The snapshot itself happens only in Foundry | Nothing; the child process tree is stopped |
| 18 Routines | Runs `routines_mention.py` over six synthetic Teams activities | Nothing |

Slides 15 and 16 call preview APIs that the service enables per subscription.
On a subscription that isn't enabled, the panel shows the real service reply
rather than a fake success:

- **16 Egress credential rules:** the Foundry Agent Service team must enable
  the feature for your subscription and region (azd agents README, "Hosted
  agent token protection"). The panel then shows the stored rule.
- **15 Connection authorization:** the subscription must be enabled for
  `ConnectionAuthorizations=V1Preview`. A Blueprint owner or tenant admin
  must also pre-authorize your client app for `access_agent`. Then allow the
  AgentBlueprint scheme on the agent endpoint, as described in
  [Configure agent endpoint authorization](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-agent-endpoint-authorization).

#### Run a snippet on its own

Each snippet reads placeholders from environment variables and signs in with
`DefaultAzureCredential` (or `InteractiveBrowserCredential` for the user in
slide 15). Set the variables in your shell or `.env`, never on a slide. From
this folder, `uv run` builds a temporary environment with the pins shown, so
nothing is installed into the repository:

| Slide | Snippet | Run | Also needs | Creates (clean up) |
| --- | --- | --- | --- | --- |
| 14 | `snippets\skills.py` | `uv run --no-project --python 3.13 --with azure-ai-projects==2.12.0 --with azure-identity snippets\skills.py` | `FOUNDRY_PROJECT_ENDPOINT` | Skill `product-support`: `project.skills.delete("product-support")` |
| 14 | `snippets\skills_beta.py` (the "before") | Same, with `azure-ai-projects==2.11.0` | Same | Same skill |
| 14 | `snippets\skills.ts` | In a temporary folder outside the repo: `npm init -y`, set `"type": "module"`, `npm install @azure/ai-projects@2.12.0 @azure/identity`, copy the file, then `node skills.ts` (Node.js 23.6 or later strips the types) | Same | Same skill |
| 15 | `snippets\connection_authorization.py` | `uv run --no-project --python 3.13 --with azure-ai-projects==2.12.0 --with azure-identity snippets\connection_authorization.py` | `FOUNDRY_AGENT_NAME`, `FOUNDRY_OAUTH_CONNECTION_NAME`, `AGENT_BLUEPRINT_CLIENT_ID`, `AZURE_TENANT_ID`, `CLIENT_APP_ID`; a test user and a test OAuth connection | A user grant: `project.agents.revoke_authorization(agent, connection)` |
| 16 | `snippets\egress_rules.py` | `uv run --no-project --python 3.13 --with azure-ai-projects==2.12.0 --with azure-identity snippets\egress_rules.py` | `FOUNDRY_HOSTED_AGENT_NAME`, `FOUNDRY_AGENT_CONTAINER_IMAGE`; a test hosted-agent image; credential rules enabled on the subscription; responses protocol 2.0.0 or later | An agent version: `project.agents.delete_version(agent, version)` |
| 17 | `snippets\snapshot_hooks.py` | `uv run --no-project --python 3.13 --with azure-ai-agentserver-responses==2.4.0 --with azure-ai-agentserver-core==2.3.0 --with azure-ai-projects==2.11.0 --with azure-identity snippets\snapshot_hooks.py` with `$env:AGENT_HOST='127.0.0.1'` (it binds 0.0.0.0 otherwise), then POST to `http://127.0.0.1:8088/responses` | `FOUNDRY_PROJECT_ENDPOINT`. To test the hooks for real, deploy with snapshots enabled as the foundry-samples #1226 README describes | A local server; stop it. Delete any hosted agent you deploy |
| 18 | `snippets\routines_mention.py` | `uv run --no-project --python 3.13 --with microsoft-agents-activity==1.10.0 --with pyjwt snippets\routines_mention.py` (1.10.0 imports `jwt` without declaring PyJWT; the sample gets it through azure-identity) | Nothing; it prints the routing table offline | Nothing |

- [ ] Record each result (pass or the exact error) in the slide's notes.
- [ ] Slide 14's Monaco diff shows an excerpt of `skills_beta.py` and
      `skills.py` (the version pin and the `create` call). If you edit those
      lines in either file, edit the diff in `slides.md` too; `npm run dev`
      and `npm run build` stop with an error while a shown line is missing
      from its file.
- [ ] `snippets\egress_rules.py` omits the `enableVnextExperience` metadata that
      the 2.12.0 from-image sample passes. Check whether the service needs it.

### 8. Cleanup after the show

- [ ] Delete the hf-azure deployments you created (`HF_LIVE_DEPLOYMENT` and,
      if set, `HF_BACKUP_DEPLOYMENT`):
      `hf azure microsoft-foundry deployments delete <DEPLOYMENT_NAME> --wait`.
      Verify each exact name off screen first. Closing the terminal is not cleanup.
- [ ] Run `hf azure microsoft-foundry deployments list` to confirm deletion.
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
start if slide 14's inline diff shows a line that is not in the snippet files.
Slidev 53 logs a known Twoslash/FloatingVue `Popper` error in development; other
console errors are failures.

Slide 14's diff is read-only: a click or Tab into it returns focus to the slide
(`setup\monaco.ts`), so arrow keys, PageDown, and Space keep navigating.
Editable Monaco editors keep focus as usual.

If Monaco on slide 14 shows the wrong colours after you add or change a file in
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
