---
theme: default
title: "From open model to working agent."
author: Nick Brady
info: |
  The Handoff, Monday 14 December 2026, 08:00-09:00 PT.
  hf-azure on Microsoft Foundry, Freehand in Microsoft Agent Framework,
  and Foundry SDK and sample updates. Sources checked 11-12 December 2026.
  DRAFT: no live demo rehearsed, no endpoint provisioned, no recording made.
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

<div class="display">From open model<br>to working agent.</div>
<p class="lede">Hugging Face's hf-azure. Freehand in Agent Framework.<br>This week's SDKs.</p>
<p class="caption">The Handoff · December 14, 2026</p>

<!--
SAY (cold open, from the Dec 14 editorial brief):
"Today we're taking an open model from selection to a working agent on Foundry.
As promised, we'll use Hugging Face's hf-azure extension, compare the deployment
choices, and make the cost of keeping that deployment running visible.
Then we'll open the new Freehand samples in Agent Framework. You'll see how a
shell, editable conversation history, and a meter fit together using existing
framework components.
We'll also cover the Foundry SDK updates and the new samples you can learn from
this week. I'll distinguish a published package from merged source, and a
generally available SDK surface from a preview feature."

Ask chat: "Are you building in Python, .NET, JavaScript, or Java?"

08:00-08:03 (3 min). Show: Monday, December 14, 2026, 8:00-9:00 AM PT.
Full names, moved from screen: Hugging Face's hf-azure on Microsoft Foundry;
Freehand in Microsoft Agent Framework.

TODO (prep): if the hf-azure preparation gate has not passed, say
"I'll walk through" instead of "we'll use".
DRAFT STATUS: no demo rehearsed, no endpoint provisioned, no recording made.
-->

---
class: chapter
---

<div class="display">Open model<br>to Foundry.</div>
<p class="lede">Choose. Deploy. Call. Delete.</p>
<p class="caption">hf-azure: an open-source CLI extension by Hugging Face.</p>

<!--
SAY: "hf-azure is an open-source extension for the Hugging Face CLI, built by
Hugging Face. We'll choose a model, deploy it, call it, and delete it."

SAY: "A model endpoint, a harness, and agent hosting are three separate
choices. The model endpoint is where the model runs; hf-azure deploys it to
Foundry Managed Compute. The harness is what gives the model tools, files, and
a session. Agent hosting is where the agent process runs. This demo covers the
first choice."

08:03-08:21 (18 min). Lead demo. Nick promised this demo publicly on Dec 9,
after the Dec 8 Microsoft Developer spotlight.

Demo thesis from the brief: a model endpoint, a coding harness, and an agent
hosting service are three different components. hf-azure handles the
model-deployment path. Do not imply it deploys the whole hosted-agent
architecture.

Transition later into Freehand: "We've chosen where the model runs. Now let's
look at the process that gives it tools, files, and a session. Those are
separate choices."

Dates: Hugging Face published the author walkthrough on Dec 2. PyPI hf-azure
0.4.0 was uploaded Dec 1 12:56:21 UTC. The Dec 8 post was a spotlight, not a
launch. Do not call this a new December 8 product launch.

Attribute the extension and its deployment templates to Hugging Face.
No new GA transition is claimed.

Hard rule: at 08:08, switch to the prepared endpoint or the static walkthrough.
No live provisioning wait. Hard out 08:21.

Sources:
https://huggingface.co/blog/alvarobartt/hf-azure-cli (Dec 2, 2026)
https://github.com/huggingface/hf-azure
https://pypi.org/pypi/hf-azure/json
-->

---
class: code-slide
---

# Install, then sign in off-screen.

```bash
hf extensions install huggingface/hf-azure
export HF_HUB_DISABLE_TELEMETRY=1   # opt out of anonymous usage events

az login                            # off-screen
# AZURE_SUBSCRIPTION_ID and FOUNDRY_ACCOUNT_NAME: set off-screen
```

<p class="caption">Or <code>uv tool install hf-azure</code>, then run <code>hf-azure</code>.</p>

<!--
SAY: "You can also install it from PyPI with uv tool install hf-azure, and run
hf-azure instead of hf azure."

The hf-azure README: run az login and set AZURE_SUBSCRIPTION_ID and
FOUNDRY_ACCOUNT_NAME. Keep sign-in, subscription IDs, tenant IDs, keys, and
terminal history off capture.

Telemetry, from the README: the CLI sends anonymous usage events with public
catalog metadata only (models, templates, regions used). Disable with
HF_HUB_DISABLE_TELEMETRY=1. PowerShell: $env:HF_HUB_DISABLE_TELEMETRY = "1"

TODO (prep): confirm the installed hf-azure version and that `hf azure --help`
still lists models, deploy, deployments, accounts, capacity, quota.

Source: https://github.com/huggingface/hf-azure#installation
-->

---
class: code-slide
---

# Compare templates before you spend.

```bash
hf azure microsoft-foundry models list --search "gemma 4"
hf azure microsoft-foundry models google/gemma-4-26B-A4B-it deployment-templates
hf azure microsoft-foundry quota
hf azure microsoft-foundry capacity
```

<p class="caption">Hugging Face's Foundry collection. Quota, region, and model terms apply.</p>

<!--
SAY: "Hugging Face's extension shows the supported templates, context length,
GPU, and estimated hourly price before you deploy."

SAY (moved from screen): "Each template sets the accelerator: NVIDIA A100,
H100, H200, or AMD MI300X configurations. The context length is set by the
serving engine in each template. And you get an hourly price estimate before
you deploy. These are models in Hugging Face's collection on Foundry, not every
Hub model. Check quota and capacity first. Quota, region, subscription, and
model terms still apply."

Today's pick, moved from screen (a table of placeholders, all "from
rehearsal"): Model · Template · Accelerator · Context · Est. $/hour · Region.
Values come from the deployment-templates output. Estimates, not a quote.

Hugging Face builds the optimized deployment templates (A100, H100, H200,
MI300X). The model on screen is the authors' README example.
Both quota and capacity appear in `hf azure --help` in the README:
"quota: Show the managed compute quota" (comment moved from screen: managed
compute quota) and "capacity: Show the available accelerators" (comment moved
from screen: available accelerators).

TODO (live result): replace "gemma 4" and google/gemma-4-26B-A4B-it with the
model chosen in rehearsal, on this slide, slides 5-7, and the hidden
coding-agent slide. Recheck current templates; do not promise arbitrary Hub
models or fixed capacity. If the chooser is unavailable, use the authors'
static example and say so.
TODO (prep): run quota and capacity with --help on the work laptop and confirm
arguments. Check whether their output prints subscription or tenant
identifiers. If it does, run them off-screen and show only the redacted
conclusion.
TODO (live result): record the region and remaining quota for the chosen
accelerator in the runbook before Monday.
TODO (live result): fill today's pick (model, template, accelerator, context,
estimated $/hour, region) from the `deployment-templates` output captured
during rehearsal. Keep "Estimated" wording; the price is the CLI's hourly
estimate, not a contract price. Do not show the subscription.

Acceptance check for this segment: the chosen template fits quota in the
chosen region, and the model supports tool calling if the coding-agent beat is
used.

Source: https://huggingface.co/blog/alvarobartt/hf-azure-cli (Dec 2, 2026)
-->

---
class: code-slide
---

# Deploy. Then wait about 20 minutes.

```bash
hf azure microsoft-foundry deploy google/gemma-4-26B-A4B-it --name my-gemma-4
```

<p class="lede mt-4">Bills until you delete it.</p>

<!--
SAY: "On air, I'm using a deployment we prepared earlier, plus a short
provisioning recording."

SAY (moved from screen): "Deploy is one command and one deployment name. Then
it takes about 20 minutes. That's the authors' estimate, and it can vary.
Billing runs until you delete the deployment."

README: "Deploying takes around 20 minutes, and you can stop billing with
`hf azure microsoft-foundry deployments delete my-gemma-4` once you're done."
Blog: "The command waits until the deployment is ready, which usually takes
around 20 minutes."

Show the recording, not a waiting spinner. Never provision live on air.

TODO (live result): insert the provisioning recording (sanitized, no IDs).
TODO (prep): pre-provision Monday morning per the runbook timing. Replace
my-gemma-4 with the real deployment name.
-->

---
class: code-slide
---

# Call it with an OpenAI-compatible client.

```python
from openai import OpenAI

# OPENAI_BASE_URL and OPENAI_API_KEY are set off-screen.
client = OpenAI()
completion = client.chat.completions.create(
    model="my-gemma-4",  # the deployment name
    messages=[{"role": "user",
               "content": "Write a Python function to group words by their first letter."}],
    max_completion_tokens=1024,
)
print(completion.choices[0].message.content)
```

<p class="caption">Chat Completions. Responses where supported.</p>

<!--
SAY (moved from screen): "Chat Completions works. Responses works where the
model and template support it."

Uses OpenAI's Python SDK as an OpenAI-compatible client (OpenAI's library).
Prompt from the Hugging Face blog example; harmless and synthetic.

NEVER render the README's endpoint/key export commands or their output on
screen or stream. Set OPENAI_BASE_URL and OPENAI_API_KEY off-screen.

Chat Completions compatibility is documented; Responses support depends on the
model and template. One reply is not evidence that every API or tool works.

TODO (live result): run once against the prepared endpoint in rehearsal and
on air. If it fails, show the request/response shape and say so. Do not claim
a live run from a recording.
Source: https://github.com/huggingface/hf-azure#use-the-endpoint
-->

---
class: code-slide
hide: true
---

# Optional: put a coding agent on it.

```bash
hf azure microsoft-foundry opencode my-gemma-4
# Also: pi · hermes · codex
```

<p class="caption mt-4">Use a tool-calling model and a disposable toy project.</p>

<!--
HIDDEN BY DEFAULT. This optional beat appears only after you set hide: false.

SAY (moved from screen): "hf-azure configures the endpoint and key for Pi,
OpenCode, Hermes Agent, or OpenAI's Codex."

Optional beat; skip if behind time. The README's launchers: pi, opencode,
hermes, codex. Codex is OpenAI's coding agent; Pi, OpenCode, and Hermes Agent
are third-party projects. Credit them, not Microsoft.

Never run a shell agent against this repository, a work account, or private
files. Use a disposable synthetic project.

TODO (live result): decide whether to include this beat after rehearsal.
Verify the chosen model supports tool calling with the chosen harness.
TODO (live result): if rehearsal passes, change this slide's frontmatter to
hide: false.
-->

---
class: code-slide
---

# Delete it when you're done.

```bash
hf azure microsoft-foundry deployments delete my-gemma-4 --wait
```

<p class="lede mt-4">Closing the terminal is not cleanup.</p>

<!--
SAY: "This deployment continues to incur compute charges until it is
deleted. Closing the terminal is not cleanup."

SAY (moved from screen): "Deployments bill until you delete them."

The --wait form is from the Hugging Face blog.
Do not improvise destructive commands on stream. Verify the exact resource
name off-screen before deleting.

TODO (live result): after the show, run the delete, confirm the deployment is
gone with `hf azure microsoft-foundry deployments` (check list syntax with
--help), and record the time in the runbook.
-->

---
class: chapter
---

<div class="display">Freehand in<br>Agent Framework.</div>
<p class="lede">A shell. Its own memory. A meter.</p>
<p class="caption">New Python and .NET samples. Existing framework components.</p>

<!--
SAY: "We've added Freehand-inspired samples to Agent Framework. The Python
announcement went out December 10, and a .NET sample has now merged too. They
combine a shell, model-editable conversation history, and a usage meter using
existing framework building blocks. This is a new example of composition, not
a new Freehand SDK API or a production-ready harness."

SAY (three levers, moved from screen): "Freehand gives the model three levers.
A shell: one bash tool, and the model picks each command's timeout. Memory:
the model can read, prune, or condense transcript.jsonl. A meter: every tool
result ends with turn, context, tokens, cost, and time. The host keeps the
boundaries: sandbox, default timeout, output cap, context limit, and cost
budget."

08:21-08:33 (12 min). Featured block. Source walkthrough is the default:
no install, cloud call, or Docker run on air unless rehearsed separately.

Four separate events, do not merge them:
- Paper v1 Dec 1, revised Dec 9 (arXiv:2612.02442).
- Python sample merged Dec 8 01:52:02 PT, microsoft/agent-framework#10631,
  commit 70243ae1fd36da432cd62a6885abfabeb4cac40b; in tag python-1.27.0.
- Announcement blog Dec 10 07:15:07 PT.
- .NET sample merged Dec 11 08:57:44 PT, microsoft/agent-framework#10676,
  commit 334885d2aa6cd94f3ab546df1edcd072417a5908.

0:00-1:00 of the block. The three-levers wording follows the Python sample
docstring: "Freehand gives the model three levers and nothing else" and "The
host keeps only the boundaries: a sandbox, a default command timeout, a cap on
command output, a context limit, and a total cost budget."
The ~200-word prompt describes the runtime only; it prescribes no workflow.

Sources:
https://devblogs.microsoft.com/agent-framework/freehand-with-maf/
https://github.com/microsoft/agent-framework/pull/10631
https://github.com/microsoft/agent-framework/pull/10676
https://arxiv.org/abs/2612.02442
Python sample (pinned): https://github.com/microsoft/agent-framework/blob/70243ae1fd36da432cd62a6885abfabeb4cac40b/python/samples/02-agents/harness/freehand_harness.py
-->

---
class: code-slide
---

# Compose the agent.

```python {all|5-8|9-10}
agent = Agent(
    client=client,
    name="Freehand",
    instructions=FREEHAND_PROMPT,
    context_providers=[
        FileHistoryProvider(workspace),
        FreehandContextProvider(shell, meter),
    ],
    require_per_service_call_history_persistence=True,
    default_options={"store": False},
)
```

<p class="caption">The model edits <code>transcript.jsonl</code>. The next call sees it.</p>

<!--
SAY (moved from screen): "This is a plain Agent with two context providers.
It does not call create_harness_agent."

[click] SAY: "FileHistoryProvider writes transcript.jsonl into the workspace.
FreehandContextProvider is defined in the sample."

[click] SAY (moved from screen): "The model edits transcript.jsonl with bash.
History reloads before every model call. With store=False, no service-side copy
overrides the edit. For these requests, the local file is the history. This is
not a zero-retention guarantee."

Sample code comments, moved from screen (verbatim):
`# Reload history for every service call so edits from the previous tool call take effect.`
`# store=False: the service must not keep its own copy of the conversation,`
`# otherwise the model's edits to the history file would have no effect.`

1:00-3:00 of the block. Code from freehand_harness.py lines 336-349 at
commit 70243ae, with its three comment lines moved to these notes.

require_per_service_call_history_persistence=True reloads edits before each
model call. store=False makes local edited history authoritative for these
requests; it is not a universal zero-retention guarantee (brief wording).

The Python sample is intentionally not defensive: an invalid edit to
transcript.jsonl fails the run. Do not attribute the .NET sample's
revert-to-last-valid-snapshot behavior to Python.

Source: https://github.com/microsoft/agent-framework/blob/70243ae1fd36da432cd62a6885abfabeb4cac40b/python/samples/02-agents/harness/freehand_harness.py#L336-L352
-->

---
class: code-slide
---

# One tool, added by a context provider.

```python
class FreehandContextProvider(ContextProvider):
    def __init__(self, shell: DockerShellTool, meter: Meter) -> None:
        super().__init__("freehand")
        self.meter = meter
        # The bash tool uses @tool(approval_mode="never_require").
        self.bash_tool = self._create_bash_tool(shell)

    async def before_run(self, *, agent, session, context, state) -> None:
        context.extend_tools(self.source_id, [self.bash_tool])
        context.extend_middleware(self.source_id, self.meter)
```

<p class="caption">No per-command approval. Abbreviated.</p>

<!--
SAY (moved from screen): "There's no per-command approval. Docker is the
boundary. This code is abbreviated from the sample."

3:00-5:00 of the block. Abbreviated from lines 250-295; type annotations on
before_run removed for fit. The bash tool is created with
@tool(approval_mode="never_require"); the sample comment says "Docker is the
sandbox, so the model can run commands without console approval."
This is not a per-command human approval demo. The host still sets isolation
and limits. Each bash result ends with meter.status_line().

Source: https://github.com/microsoft/agent-framework/blob/70243ae1fd36da432cd62a6885abfabeb4cac40b/python/samples/02-agents/harness/freehand_harness.py#L250-L324
-->

---
class: code-slide
---

# The meter checks before it spends.

```python
class Meter(ChatMiddleware):
    async def process(self, context, call_next) -> None:
        if self.cost >= BUDGET_USD:                    # $1.00 in the sample
            context.result = ChatResponse(
                messages=[Message(role="assistant", contents=["Budget limit reached."])])
            return
        # About four characters per token: stop before a call that is too large.
        if len(pending) // 4 > CONTEXT_LIMIT_TOKENS:   # 32,000 in the sample
            ...                                        # "Context limit reached"
            return
        await call_next()
        self.turn += 1
        self.record_usage(context.result.usage_details or {})
```

<p class="caption">A list-price estimate, not a billing cap. Abbreviated.</p>

<!--
SAY (moved from screen): "The meter is an estimate at list prices, not a
billing cap. One request can cross it."

5:00-7:00 of the block. Abbreviated from lines 161-247: the `pending` string is
the serialized options plus messages; usage handling is condensed.

The $1 setting is not a provider-enforced billing cap; one request can cross
it. Context admission uses a character-based estimate. DEFAULT_COSTS_PER_MILLION
in the sample uses OpenAI's public gpt-6-astra standard rates checked
2026-12-07; the sample itself says to adjust for your Foundry deployment and
pricing tier. Meter dollars are list-price estimates.

TODO (prep): set the meter's pricing constants for the Freehand deployment
(see runbook). Do not present meter output as an invoice.

Source: https://github.com/microsoft/agent-framework/blob/70243ae1fd36da432cd62a6885abfabeb4cac40b/python/samples/02-agents/harness/freehand_harness.py#L161-L247
-->

---
class: code-slide
---

# Docker is the sandbox.

```python
shell = DockerShellTool(
    docker_binary=shutil.which("docker") or "docker",
    image="python:3.14-slim",
    host_workdir=workspace,
    mount_readonly=False,  # the model must be able to edit its own transcript
    user=container_user,  # so the container can write the mounted folder
    timeout=DEFAULT_TIMEOUT_S,
    unsafe_extra_run_args=["--cpus", "2"],
    max_stdout_bytes=OUTPUT_LIMIT_BYTES,
    max_stderr_bytes=OUTPUT_LIMIT_BYTES,
)
```

<p class="caption">Settings from the Python sample.</p>

<!--
SAY (moved from screen): "The sample's intent: no network, no host
environment, only the workspace."

Lines 305-321, condensed (the --cpus list is on one line). Values in the
sample: DEFAULT_TIMEOUT_S = 600, OUTPUT_LIMIT_BYTES = 16,000 per stream,
--cpus 2 ("a CPU limit; it does not weaken the sandbox").
The sample comment: "The sandbox is a host boundary: no network, no host
environment, only the workspace."

TODO (prep): verify DockerShellTool's default container flags (network,
filesystem, user) in agent-framework-tools source or Microsoft Learn before
stating them as framework defaults. Until then, attribute them to the sample.

Workspace files are model-written. Inspect them in a container, not on the
host. Leftover containers: docker ps --filter name=af-shell-
-->

---

# .NET: the same three levers.

<span class="badge">New sample</span>
<p class="lede">Invalid transcript edits roll back to the last valid snapshot.</p>
<p class="caption">Sample: <code>Harness_Step06_Freehand</code></p>

<!--
SAY (moved from screen): "In .NET, you get the same three levers. The .NET
history provider reverts invalid edits to the last valid snapshot."

SAY (what the samples do not prove, moved from a cut slide): "Three things
these samples don't prove. A new API: they compose existing Agent Framework
components. A production sandbox: both are educational samples with tight,
illustrative limits. A savings number: we're not quoting a cost reduction
today."

Ask chat: "Which should your harness control, and which can the model choose:
tools, working memory, stopping conditions, or all three?"

9:00-12:00 of the block. Show Program.cs and the README in the browser.
Direct ChatClientAgent; sample-defined FileChatHistoryProvider and
UsageMeterChatClient (DelegatingChatClient registered with .UseUsageMeter),
plus existing shell/framework APIs (DockerShellExecutor in
Microsoft.Agents.AI.Tools.Shell, running mcr.microsoft.com/dotnet/sdk:11.0
with --network none). New merged source, not another released SDK version.
Don't attribute the .NET snapshot-revert behavior to the Python sample.

Evidence limits from the brief (moved from the cut "do not prove" slide):
- The blog says 49% lower cost; the revised paper abstract says 45%. Use
  neither until the experiment/version scope is resolved.
- The blog's five-run bug-fix example is an anecdote, not a controlled
  cross-model benchmark.
- The .NET README's small author-run evaluation (40 trials, 4 tasks, 3 setups)
  reports 0 transcript edits in all 12 Freehand trials (6-15 turns), so it
  does not show that editable history caused those cost results.
- Meter dollars are list-price estimates with illustrative pricing.
- The paper, the Python anecdote, and the .NET ledger evaluation are
  different evidence sets. Do not combine them.
- The synthetic scenario (buggy ledger, 150,000-row export) is the authors'.
  Label any printed output "the author's example".

Run it on your machine (moved from a cut setup slide; also in the runbook):
- Sample: Python harness/freehand_harness.py · .NET Harness/Harness_Step06_Freehand
- Host: Python in WSL with Docker · .NET on Windows with Docker Desktop, Linux containers
- Runtime: Python 3.11+ with uv run · .NET 11 SDK + .NET 10 runtime with dotnet run
- Settings: FOUNDRY_PROJECT_ENDPOINT · FOUNDRY_MODEL · az login
- Prices: Python DEFAULT_COSTS_PER_MILLION · .NET ModelPricing.Default
Python requires POSIX UID/GID support: on Windows, run in WSL with Docker.
.NET documents the .NET 11 SDK (repo global.json), the .NET 10 runtime for the
net10.0 host, and Linux containers including Docker Desktop on Windows.
Both use az login (Python: AzureCliCredential; .NET: DefaultAzureCredential).

TODO (prep): resolve Python package guidance first. The Agent Framework
repository advisory still says to pin agent-framework==1.26.0 until further
guidance, while python-1.27.0 contains this sample. Reconcile before
recommending a Python install on air.
https://devblogs.microsoft.com/agent-framework/microsoft-agent-framework-repository-update/
TODO (prep): set FOUNDRY_PROJECT_ENDPOINT, FOUNDRY_MODEL, and pricing
constants per the runbook.
TODO (live result): the acceptance-check slide after this one is hidden until
a rehearsal run fills its three values.

Sources:
https://github.com/microsoft/agent-framework/blob/334885d2aa6cd94f3ab546df1edcd072417a5908/dotnet/samples/02-agents/Harness/Harness_Step06_Freehand/Program.cs
https://github.com/microsoft/agent-framework/blob/334885d2aa6cd94f3ab546df1edcd072417a5908/dotnet/samples/02-agents/Harness/Harness_Step06_Freehand/README.md

Reference code, moved from screen (Program.cs at commit 334885d; ChatOptions
condensed to one line with a target-typed new()):

```csharp
IChatClient meteredChatClient = projectClient
    .GetProjectOpenAIClient()
    .GetResponsesClient()
    .AsIChatClientWithStoredOutputDisabled(deploymentName)
    .AsBuilder()
    .UseUsageMeter(meter)
    .Build();

ChatClientAgent agent = meteredChatClient.AsAIAgent(new ChatClientAgentOptions
{
    Name = "Freehand",
    ChatHistoryProvider = historyProvider,  // FileChatHistoryProvider
    RequirePerServiceCallChatHistoryPersistence = true,
    ChatOptions = new() { Instructions = BuildFreehandPrompt(), Tools = [bashTool] },
});
```
-->

---
hide: true
---

# Our acceptance check.

<ul class="check-list">
<li><strong>Did the model edit <code>transcript.jsonl</code>?</strong><span class="tbd">from our run</span></li>
<li><strong>Did the ledger tests pass?</strong><span class="tbd">from our run</span></li>
<li><strong>What did it cost?</strong><span class="tbd">list-price estimate</span></li>
</ul>

<p class="caption mt-4">Our rehearsal run.</p>

<!--
HIDDEN BY DEFAULT. Show this slide only with real rehearsal results.

SAY (moved from screen): "The .NET authors saw zero transcript edits in all 12
of their Freehand trials."

TODO (live result): fill all three from our own rehearsal run, with model,
date, and pricing constants recorded in the runbook, then change this slide's
frontmatter to hide: false. If no rehearsal run exists, keep it hidden. Never
present the authors' sample output as our run.

Python: count edits by diffing transcript.jsonl against the message log, or
by inspecting the bash commands that touch it. .NET prints
"Transcript edits: N (reverted: M)" at the end of the run.

The .NET README's small author-run evaluation (40 trials, 4 tasks, 3 setups)
reports 0 transcript edits in all 12 Freehand trials (6-15 turns), so it does
not show that editable history caused those cost results.

Audience question: "Which should your harness control, and which can the
model choose: tools, working memory, stopping conditions, or all three?"
-->

---
class: chapter
---

<div class="display">SDK and<br>sample desk.</div>
<p class="lede">AI Projects: Python &amp; JS 2.12.0 · Java 2.11.0</p>
<p class="caption">Stable packages. Feature stages vary.</p>

<!--
SAY: "We've shipped AI Projects 2.12.0 for Python and JavaScript, and
Projects and Agents 2.11.0 for Java. Skills management has moved out of the
beta SDK surface. Attaching skills to agents still has a preview opt-in."

SAY (moved from screen): "Published packages, merged samples. Preview
qualifiers stay attached. These are stable packages, and feature stages vary
inside each one."

08:33-08:45 (12 min). Brief allocation: 5 min AI Projects 2.12.0 and its
GA/preview split; 3 min Agent Framework package migrations and release ledger;
4 min snapshot hooks vs updated Routines sample, plus Foundry Local sample.

This week's releases, moved from a cut table slide (package · version · on the
registry, PT):
- Python azure-ai-projects · 2.12.0 · Dec 10
- JavaScript @azure/ai-projects · 2.12.0 · Dec 10
- Java com.azure:azure-ai-projects · 2.11.0 · Dec 11
- Java com.azure:azure-ai-agents · 2.11.0 · Dec 11

Registry evidence, separate from changelog dates:
- PyPI azure-ai-projects 2.12.0: first upload Dec 10 13:41:43 PT
  (21:41:43 UTC). Tagged changelog header says Dec 11.
- npm @azure/ai-projects 2.12.0: Dec 10 15:57:14 PT (23:57:14 UTC), latest.
- Maven Central azure-ai-projects and azure-ai-agents 2.11.0: artifact
  Last-Modified Dec 11 11:36:16 PT (19:36:16 UTC). Metadata, not an
  announcement.

A stable package version does not make every endpoint, region, agent
attachment, or preview model in its schema generally available.
Do not include the JS realtime startup-close fix (Azure/azure-sdk-for-js#41072,
merged after npm publication) as shipped in 2.12.0.
.NET Azure.AI.Projects: no new release in the window (3.0.0 latest).

TODO (prep): this draft covers AI Projects and the two foundry-samples items
only. Decide whether to add the Agent Framework migration ledger (Python
1.27.0 / .NET 1.29.0, Foundry 2.0.0, A2A 1.29.0-rc1) and the .NET Foundry
Local sample (microsoft/agent-framework#10644) from the brief.

Sources:
https://pypi.org/project/azure-ai-projects/2.12.0/
https://registry.npmjs.org/@azure%2fai-projects/2.12.0
https://repo1.maven.org/maven2/com/azure/azure-ai-projects/2.11.0/azure-ai-projects-2.11.0.pom
https://repo1.maven.org/maven2/com/azure/azure-ai-agents/2.11.0/azure-ai-agents-2.11.0.pom
-->

---
class: code-slide
---

# Skills move to `.skills`.

```python
# Before 2.12.0: beta surface
project_client.beta.skills.create(name=skill_name, inline_content=content)

# azure-ai-projects 2.12.0: generally available
project_client.skills.create(name=skill_name, inline_content=content)
```

<div class="split mt-4">
<div class="rule"><h2>JavaScript 2.12.0</h2><p><code>project.beta.skills</code> → <code>project.skills</code></p></div>
<div class="rule"><h2>Java 2.11.0</h2><p><code>BetaSkillsClient</code> → <code>SkillsClient</code></p></div>
</div>

<p class="caption">Attaching skills to agents still requires the preview opt-in.</p>

<!--
SAY: "We've moved skills management to the GA SDK surface in this week's
Python, JavaScript and Java releases. Agent attachment is still
preview-gated."

Python 2.12.0 changelog: "Skills are generally available through `.skills`."
Breaking change in beta methods: "Moved `.beta.skills` to `.skills`, and
renamed `BetaSkillsOperations` to `SkillsOperations`." Skills samples, and
toolbox samples that create skills, were updated (not new).

JS 2.12.0: "Move Skills operations from `project.beta.skills` to
`project.skills`. These operations no longer send the `Skills=V1Preview`
header; attaching skills to agents still requires the preview opt-in."

Java 2.11.0: skill management promoted to GA through SkillsClient /
SkillsAsyncClient (AIProjectClientBuilder.buildSkillsClient()); removed
BetaSkillsClient; allowPreview(true) not needed for skill operations.

Scope: skills-management SDK surface, not every agent skill feature or a
service/region rollout.

Sources:
https://github.com/Azure/azure-sdk-for-python/blob/azure-ai-projects_2.12.0/sdk/ai/azure-ai-projects/CHANGELOG.md
https://github.com/Azure/azure-sdk-for-python/blob/azure-ai-projects_2.12.0/sdk/ai/azure-ai-projects/samples/skills/sample_skills_crud.py
https://github.com/Azure/azure-sdk-for-js/blob/893c3337eac8ede4f1abd09dec623bce57b56181/sdk/ai/ai-projects/CHANGELOG.md
https://github.com/Azure/azure-sdk-for-java/blob/54e8637980f647ebcd9b3d7700e75549e6a25c61/sdk/ai/azure-ai-projects/CHANGELOG.md
-->

---

# New, and in preview.

<div class="split">
<div class="rule"><span class="badge">Preview</span><h2>Connection authorization</h2><p>Python and JS: manage a user's OAuth grant.</p></div>
<div class="rule"><span class="badge">Preview</span><h2>Egress credential rules</h2><p>Credentials for hosted-agent outbound requests.</p></div>
</div>

<!--
SAY (moved from screen): "In Python and JavaScript, you can now get, grant,
and revoke a user's authorization for an agent's OAuth connection. It requires
a user token issued for the agent's Blueprint. And hosted agents can attach
credentials to outbound requests by rule. Mask keeps credentials out of sandbox
code; real passes the token. Both are in preview. A stable package can contain
preview features."

Python 2.12.0: preview .agents.get_authorization(), .grant_authorization(),
.revoke_authorization(); sends Foundry-Features:
ConnectionAuthorizations=V1Preview; "the service accepts only a user token
issued for the agent's Blueprint". JS 2.12.0 adds the same preview operations.
Do not infer this flow exists in Java 2.11.0 from parity alone.

Egress: preview HostedAgentDefinition.egress_policy / EgressPolicy with
Entra, Entra wildcard, and connection credential rules (Python, JS); Java
azure-ai-agents 2.11.0 adds preview hosted-agent egress rules.
Neither mode is a blanket isolation claim.

Explain the methods; do not start an OAuth flow on air.
TODO (prep): confirm Learn docs for both features before air; cite them here.
-->

---

# From foundry-samples.

<div class="split">
<div class="rule"><span class="badge">New sample · preview feature</span><h2>Memory-snapshot hooks</h2><p>Rebuild app clients around snapshots.</p></div>
<div class="rule"><span class="badge">Updated sample · preview API</span><h2>Routines Autopilot</h2><p>Adds group chats and channel threads.</p></div>
</div>

<!--
SAY: "We've added a sample showing how to release and rebuild
application-owned state around a startup memory snapshot. The snapshot
feature is in preview, and the sample doesn't enable it by default."
"We've updated the existing Routines Autopilot sample for Teams group chats
and channel threads. It uses the preview Routines API; we're showing source,
not connecting to work data."

Moved from screen: "Release and rebuild app-owned clients around a startup
memory snapshot. Snapshots are in preview. The sample defaults to the
cold-start path. foundry-samples #1226." "Adds Teams group chats and channel
threads, with @mention routing. Uses the preview Routines API.
foundry-samples #1234." The old heading was "New and updated samples."

#1226: new Python Responses sample, merged Dec 7 02:45:52 PT, after the Dec 7
brief cutoff but before that show. Covers application-owned resources, not
whole-process freshness or a new snapshots launch. README: committed
azure.yaml is the cold-start compatibility path; enabling snapshots with azd
needs azd 1.37.0+ and azure.ai.agents 1.0.0-beta.23+.
#1234: update to the existing sample, merged Dec 11 07:57:56 PT. Per-person /
per-conversation ownership. Creation/status is not proof of delivery. No
Teams or work-account data on stream.

Sources:
https://github.com/microsoft-foundry/foundry-samples/pull/1226
https://github.com/microsoft-foundry/foundry-samples/blob/34a6cdbc803d7da90596064baec149593669a427/samples/python/hosted-agents/bring-your-own/responses/memory-snapshot-hooks/README.md
https://github.com/microsoft-foundry/foundry-samples/pull/1234
https://github.com/microsoft-foundry/foundry-samples/blob/ccdca55ace2625801e60eb3ecc9f699895aa6f19/samples/python/autopilot-agents/routines/README.md
-->

---
class: chapter
---

<div class="display">Choose one task.<br>Define a passing result.<br>Measure the full cost.</div>
<p class="lede">Bring your results and questions to aka.ms/foundryhandoff.</p>

<!--
SAY: "Choose one task, define a passing result, and measure the full cost.
Bring that result and your questions to aka.ms/foundryhandoff."

08:58-09:00 close. The 08:45-08:58 Q&A segments (retention versus network
isolation, live Q&A) are not drafted in this deck; see the editorial brief.

TODO (prep): confirm the hf-azure deployment is deleted after the show.
-->
