# Writers room: builder skill on or off

Two versions of one Foundry coding agent built the same Python writers room.
Only v2 received the Python Agent Framework builder skill. Each generated app
then ran once as a version of one **Foundry-hosted agent**, with a shared
adapter and fix. Both hosted requests completed. Both original, unaided local
runs failed; the hosted results are **not** unaided runs.

The coding agent generated each app in one build request. The hosted request
ran the generated workflow; it did **not** build itself. Slide 9 in the deck
shows the hosted results for the ranked update "5. Builder skills".

## Experiment

| | v1: no skill | v2: Python builder skill |
|---|---|---|
| Coding build | completed in 130.2 s | completed in 141.8 s |
| Build tokens | 248,902 | 103,282, 59% fewer in this pair |
| Original local run | failed, exit 1, 25.0 s | failed, exit 1, 20.8 s |
| Local run with shared fix | passed, exit 0, 35.6 s | passed, exit 0, 26.1 s |
| Hosted run with shared adapter | **completed**, 35.1 s | **completed**, 59.6 s |
| Completed hosted web searches | 2 | 3 |
| Hosted participants | Researcher, Writer, Editor | Researcher, Writer, Editor |

Both hosted responses contain three facts, a nonempty draft of at most 120
words, and a nonempty final result of at most 100 words. These are structural
checks, not a writing-quality or factuality evaluation. In particular, v1's
draft and final result are numbered lists rather than prose. A completed
web-search call means the tool returned without an exception; it does not
prove the result was useful. One build and one hosted run per version cannot
establish reliability, causation, or a quality difference.

### Build configuration

Both versions of Foundry-managed Copilot-harness **prompt agent**
`writers-room-1106` used the existing `gpt-6-luna` GlobalStandard deployment,
model version `2026-09-22`, in Canada Central, the same instructions and
declared `web_search` tool, and the same
[`prompt.md`](prompt.md) (SHA-256
`a4623302be509e6d159b2d975f2cf2928cb4d27b3f351e97222335fc3e344f81`).
The only definition difference was v2's skill reference.

The skill was build-time guidance, not a runtime tool. Its source was
`microsoft/agent-framework` commit
`f1456440f6bd458f22ee7d38e4745dcfb4245cb1`, path
`skills/agent-framework-builder-python`. The uploaded ZIP was 21,088 bytes.
The response records show v2 loading the skill.

| Build evidence | v1 | v2 |
|---|---|---|
| Response | `caresp_0c876c2fbc22503700zrvGwHFneynN3XfxJVxz3wqjTOLT7V67` | `caresp_0e4fe4007fa56fdc00KZ65X72C7wMMPRnxSZDj5CMY3BiDeR02` |
| Conversation | `conv_0c876c2fbc2250370038r88pDpmB9ArbiMt18P6VWbyyQhBl8X` | `conv_0e4fe4007fa56fdc001yTkv0ydo23Uq7XDsxRWwBqld9eqCeDK` |
| Observed build tools | 5 web searches, 8 `web_fetch` | skill load, 1 `glob`, 2 `view`, 3 web searches, 4 `web_fetch` |

An earlier v1 setup attempt returned HTTP 400 because it used the wrong
endpoint route; it produced no model response. One successful build response
per version followed. The setup failure is in `evidence/events.jsonl`.

### Original failure and common fix

Each generated app appended streamed text deltas **and** the final full-text
update. The duplicate text failed its three-facts check. The unedited apps
therefore exited 1 on their original local runs. A shared
[`stream_dedupe.py`](stream_dedupe.py) patch drops a final update when it
repeats that message's streamed text. Each corrected local run dropped three
updates and returned successfully. The diagnostic evidence is in
[`evidence/diagnosis.json`](evidence/diagnosis.json).

The hosted versions use the same [`hosted/main.py`](hosted/main.py) adapter.
It applies the deduplication patch, substitutes hosted Entra credentials,
attaches the same toolbox web-search tool to each Researcher, and enforces
UTF-8 output and the result contract. The two generated
`writers_room.py` files remain unchanged, but their behavior is adapted at
runtime. Their original local workflows did not use web search. The earlier
v2 local capture lost two non-ASCII characters; neither hosted output contains
Unicode replacement characters.

The hosted trigger is `Run the writers room for: Why lighthouses still matter
in the age of GPS`. The generated scripts hard-code that topic. The adapter
invokes their entry points; it does not pass arbitrary request text through.

### Hosted configuration and evidence

The hosted agent is `writers-room-hosted-1061a0d9`, versions `1` and `2`.
Both use project toolbox `writers-room-web-1061a0d9` version `1` and the same
`web_search` tool. Source-code deployment used Python 3.13 remote build,
0.5 vCPU, 1 GiB memory, a 120-second idle timeout, and the same pinned
dependencies in [`hosted/requirements.txt`](hosted/requirements.txt).

| Hosted evidence | v1 | v2 |
|---|---|---|
| Response | `caresp_0b9131a239f9c8bf00X3KibYamaB1yXUHrEWWgpo4acsCPlHSa` | `caresp_09c401d690e5474f00aiOrkZfhRRYmuTeMS9X26EAfbtg5WYQz` |
| Session | `writers-room-baseline-014698c8bb8a` | `writers-room-skill-00646dca9aa9` |
| Uploaded source ZIP SHA-256 | `d5e1608a61227ee437185dead26d73d7287c667adff1413df5e2300abe71b866` | `b959d7327e003d81ea7a77c111af91e8c4c64e24bacc655b26f0048fefa27b18` |

Sessions were pinned to the requested versions, the response and session
records confirm the served versions, and both sessions were stopped.
The caller used the signed-in Azure CLI through `AzureCliCredential`.
Hosted code used `DefaultAzureCredential` with the platform identity, which
is distinct from the caller's CLI identity. No API key or role change was
used. A prior read-only lookup showed `Owner` and `Foundry User` assignments
for the caller; group grants and policy restrictions were not inspected.

The hosted log streams timed out after partial capture. Both contain an
OpenAI Agents instrumentation warning, `ModuleNotFoundError: No module named
'agents'`; complete distributed traces were not established. The hosted
response JSON, outputs, events, and state are under
[`evidence/hosted`](evidence/hosted).

## Resources, costs, and cleanup

The experiment reused `example-demo-account` / `example-demo-project` and its
existing model deployment. The user approved creating the toolbox and the two
hosted runs. The hosted agent versions and toolbox remain in that project;
both measured sessions were stopped. Do not delete these shared named
resources without first confirming ownership, dependencies, and authorization.

The published Canada Central rates observed during the experiment were
USD $0.10934 per vCPU-hour and $0.01298 per GiB-hour: about **$0.06765 per
active hour** at 0.5 vCPU and 1 GiB, excluding model and web-search charges.
Actual charges were not verified and depend on active time and the agreement.
Web search is billable, subject to Bing terms, and queries leave the Azure
compliance boundary.

Builder cleanup reported the agent, skill, and the failed-attempt conversation
deleted. Deletes for the two successful-build conversations returned 404, so
their deletion was **not confirmed**. Both errors are preserved in
`evidence/events.jsonl` and the exported summary.

## Evidence and offline export

- `evidence/state.json` and `evidence/events.jsonl`: sanitized build, local
  run, setup-failure, and cleanup records.
- `evidence/{baseline,skill}/response.json` and `response.md`: complete
  sanitized coding responses; `writers_room.py` is the generated app.
- `evidence/{baseline,skill}/run.stderr.txt` and `run.corrected.*.txt`:
  original failures and corrected local outputs.
- `evidence/hosted/`: the hosted state, response payloads, outputs, and events.
  Raw hosted log streams are not included in the public archive.
- `../../public/demos/writers-room-skill-compare/comparison.json`: the
  sanitized summary read by the slide.

The recorder removes GUIDs, email addresses, and common token-shaped strings.
This is not a guarantee that every sensitive value is detected; review all
artifacts before sharing. No Azure credentials or subscription IDs are
intentionally recorded.

To regenerate the slide data from the **captured** evidence without an Azure
call, run from this directory:

```powershell
uv run --no-project --script .\compare.py export `
  --out .\evidence --hosted-state .\evidence\hosted\hosted-state.json
```

## Reproduce with new runs

These commands create new builder and hosted-agent versions and incur model,
search, and hosted-compute charges. Obtain authorization for those resources
and costs first. Reuse an existing project, model deployment, and compatible
web-search toolbox. If no compatible toolbox exists, obtain separate approval
before creating one; see [toolbox integration][hosted-toolbox]. Do not change
role assignments or accept terms on the user's behalf.

Requirements: Python 3.11 or later, `uv`, Azure CLI, a signed-in Entra
identity with effective access to the project, and the skill checked out at
the pinned commit. Use the project package registry when configured.
Otherwise, set `UV_DEFAULT_INDEX` for this shell to
`https://packagefeedproxy.microsoft.io/pypi/simple`.

From this directory, set `FOUNDRY_PROJECT_ENDPOINT` in the shell without
printing it, set `$skillDir` to the checked-out skill directory, and replace
`<existing-web-search-toolbox>` with the approved toolbox name. Do not put
credentials or subscription IDs in files or command arguments.

```powershell
$suffix = (New-Guid).ToString('N').Substring(0, 8)
$buildOut = "..\..\.logs\writers-room-$suffix-build"
$hostedOut = "..\..\.logs\writers-room-$suffix-hosted"
$toolbox = '<existing-web-search-toolbox>'
$skillDir = '<skill-checkout>\skills\agent-framework-builder-python'
$skillSource = 'microsoft/agent-framework@f1456440f6bd458f22ee7d38e4745dcfb4245cb1:skills/agent-framework-builder-python'

function Invoke-Builder {
  uv run --no-project --script .\compare.py @args
  if ($LASTEXITCODE -ne 0) { throw 'Builder phase failed; inspect recorded state before continuing.' }
}
function Invoke-Hosted {
  uv run --no-project --with 'azure-ai-projects==2.10.0' --with 'azure-identity==1.27.0' python .\hosted\experiment.py @args
  if ($LASTEXITCODE -ne 0) { throw 'Hosted phase failed or is unconfirmed; inspect recorded state before continuing.' }
}

Invoke-Builder setup --out $buildOut --agent-name "writers-room-$suffix" `
  --skill-name "framework-builder-$suffix" --skill-dir $skillDir --skill-source $skillSource
Invoke-Builder build --out $buildOut --variant baseline
Invoke-Builder build --out $buildOut --variant skill
```

Review both generated files before deploying. The adapter supports the
captured `run_writers_room` and `run_room` entry-point shapes; a newly generated
app may require review and a common adapter change. Saved text is redacted,
including generated code: if a redaction marker appears in code, stop and
review it rather than assuming it is unchanged.

```powershell
Invoke-Hosted deploy --out $hostedOut --agent-name "writers-room-hosted-$suffix" `
  --toolbox-name $toolbox --model gpt-6-luna --source-dir $buildOut
Invoke-Hosted run --out $hostedOut --variant baseline
Invoke-Hosted run --out $hostedOut --variant skill
```

Each run command records a pending attempt before sending the request and
refuses a second attempt for that variant. Do not retry an uncertain create or
request. Inspect its recorded name, state, and the Foundry project first.
The hosted script stops each measured session; inspect any stop error. If
deployment times out after a version is confirmed, `resume-deploy --out
$hostedOut` verifies the recorded version and source rather than creating a
replacement. It refuses to resume an unconfirmed version creation.

Before export, inspect `$buildOut\state.json` and confirm that the recorded
builder agent and skill are exclusively owned by this experiment. **Cleanup
deletes all versions of that agent and the entire skill**, not just the two
versions. Once explicitly authorized:

```powershell
Invoke-Builder cleanup --out $buildOut --confirm-cleanup
Invoke-Builder export --out $buildOut --hosted-state "$hostedOut\hosted-state.json"
```

If cleanup returns an error, preserve and inspect `state.json` and
`events.jsonl`; export after review so the failure is recorded. Hosted-agent
and toolbox cleanup is separate and is not automated by this script.

For offline tests, use an environment with the pinned hosted dependencies,
`pytest`, and `httpx`, then run:

```powershell
python -m pytest -q test_compare.py test_hosted.py
```

[hosted-cost]: https://azure.microsoft.com/pricing/details/foundry-agent-service/
[source-deploy]: https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-code
[hosted-toolbox]: https://learn.microsoft.com/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent
[web-search]: https://learn.microsoft.com/azure/foundry/agents/how-to/tools/web-search
[permissions]: https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions

Microsoft references: [source deployment][source-deploy], [hosted pricing][hosted-cost],
[toolbox integration][hosted-toolbox], [web search][web-search], and
[permissions][permissions].
