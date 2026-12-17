---
theme: default
title: "From open model to working agent."
author: Nick Brady
info: |
  The Handoff, Monday 14 December 2026, 08:00-09:00 PT.
  hf-azure on Microsoft Foundry, Freehand in Microsoft Agent Framework,
  and Foundry SDK and sample updates. Sources checked 11-12 December 2026.
  DRAFT: .NET Freehand and GA Skills rehearsed; no provisioning recording made.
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
layout: default
---

<div class="display">Today, an open model<br>becomes a working agent.</div>
<p class="lede">hf-azure · Freehand · This week's SDKs</p>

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

SCENE: Standout or Side-by-side.

Moved from screen (broadcast pass): the old title "From open model to working
agent.", the lede "Hugging Face's hf-azure. Freehand in Agent Framework. This
week's SDKs." and the caption "The Handoff · December 14, 2026". The lower half
stays empty for the Standout facecam.

08:00-08:03 (3 min). Show: Monday, December 14, 2026, 8:00-9:00 AM PT.
Full names, moved from screen: Hugging Face's hf-azure on Microsoft Foundry;
Freehand in Microsoft Agent Framework.

CHECK: if the hf-azure preparation gate has not passed, say
"I'll walk through" instead of "we'll use".
REHEARSAL STATUS (Dec 13): .NET Freehand and GA Skills ran successfully.
Use the prepared hf-azure endpoint only after the show-morning smoke test.
No provisioning recording was made; use the deploy command walkthrough.
-->

---
class: chapter
---

<div class="display">Hugging Face's hf-azure<br>deploys to Foundry.</div>
<p class="lede">Choose. Deploy. Call.</p>

<!--
SAY: "hf-azure is an open-source extension for the Hugging Face CLI, built by
Hugging Face. We'll choose a model and deploy it live. While it spins up,
we'll look at Freehand, then come back and call it."

SAY: "A model endpoint, a harness, and agent hosting are three separate
choices. The model endpoint is where the model runs; hf-azure deploys it to
Foundry Managed Compute. The harness is what gives the model tools, files, and
a session. Agent hosting is where the agent process runs. This demo covers the
first choice."

FALLBACK: the prepared deployment the backup deployment (`HF_BACKUP_DEPLOYMENT`) stays up as the
backup for the return beat. Start the live deploy by 08:11 at the latest;
hard out of this block 08:13.

SCENE: Standout or Side-by-side.

Moved from screen (broadcast pass): the old title "Open model to Foundry." and
the caption "hf-azure: an open-source CLI extension by Hugging Face."

08:03-08:13 (10 min), plus the 08:28-08:33 return beat after Freehand. Lead demo. Nick promised this demo publicly on Dec 9,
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

Sources:
https://huggingface.co/blog/alvarobartt/hf-azure-cli (Dec 2, 2026)
https://github.com/huggingface/hf-azure
https://pypi.org/pypi/hf-azure/json
-->

---
class: code-slide
---

# hf-azure brings Hub models to Foundry.

<div class="flow">
<div class="flow-node"><strong>Hugging Face Hub</strong><span>open model</span></div>
<div class="arrow" aria-hidden="true"></div>
<div class="flow-node"><strong>hf azure</strong><span>CLI extension</span></div>
<div class="arrow" aria-hidden="true"></div>
<div class="flow-node"><strong>Microsoft Foundry</strong><span>your GPU endpoint</span></div>
</div>

```bash
hf extensions install huggingface/hf-azure
```

<!--
SAY: "hf-azure is Hugging Face's open-source extension for their hf CLI. It
takes a model from Hugging Face's collection on Foundry and deploys it to
Foundry Managed Compute: a GPU in your subscription, behind an endpoint you
call like OpenAI. One install, and hf gains an azure command."

SAY (optional): "You can also install it from PyPI with uv tool install
hf-azure, and run hf-azure instead of hf azure."

DEMO: show the install line; you are already signed in. In the real
terminal, az login, AZURE_SUBSCRIPTION_ID, FOUNDRY_ACCOUNT_NAME, and
$env:HF_HUB_DISABLE_TELEMETRY = "1" are set off-screen before the show.

SCENE: Side-by-side (the diagram sits in the Standout facecam box).

Moved from screen (live-demo pass, Dec 14): the telemetry line
"Telemetry off: HF_HUB_DISABLE_TELEMETRY=1". Still set it off-screen.
Telemetry, from the README: anonymous usage events with public catalog
metadata only (models, templates, regions used).

The hf-azure README: run az login and set AZURE_SUBSCRIPTION_ID and
FOUNDRY_ACCOUNT_NAME. Keep sign-in, subscription IDs, tenant IDs, keys, and
terminal history off capture.

Diagram wording: "Hugging Face's collection on Foundry", not every Hub model.
Managed Compute is a dedicated deployment billed per hour, not serverless.

REHEARSAL (Dec 13): hf-azure v0.4.0 from the official tagged source lists
models, deploy, deployments, accounts, capacity, and quota. The regular
package mirror failed on this machine; use the isolated uv command in the
runbook. Do not spend airtime on an installation demonstration.

Sources: https://github.com/huggingface/hf-azure#installation
https://huggingface.co/blog/alvarobartt/hf-azure-cli (Dec 2, 2026)
-->

---
class: code-slide
---

# A template sets the GPU, context, and price.

```bash
hf azure microsoft-foundry models \
  google/gemma-4-26B-A4B-it \
  deployment-templates
```

<div class="chip-row">
<span class="badge">1× A100 80 GB</span>
<span class="badge">256k context</span>
<span class="badge">≈ $3.95 / hour</span>
</div>
<p class="caption">Hugging Face tunes each template. Quota applies.</p>

<!--
SAY: "A deployment template is Hugging Face's tested recipe for running this
model: which GPU, how many, the serving engine, and the context length it
supports. Pick one, and you see the estimated hourly price before you spend
anything. Today's is one A100 with a 256k context, about four dollars an hour."

SAY (moved from screen): "Each template sets the accelerator: NVIDIA A100,
H100, H200, or AMD MI300X configurations. The context length is set by the
serving engine in each template. And you get an hourly price estimate before
you deploy. These are models in Hugging Face's collection on Foundry, not every
Hub model. Check quota and capacity first. Quota, region, subscription, and
model terms still apply."

DEMO: in the real terminal, run in order:
`hf azure microsoft-foundry models list --search "gemma 4"`
`hf azure microsoft-foundry models google/gemma-4-26B-A4B-it deployment-templates`
`hf azure microsoft-foundry quota`
`hf azure microsoft-foundry capacity`
Run quota and capacity off-screen if their output shows subscription or tenant
identifiers.

FALLBACK: if the chooser is unavailable, use the authors' static example and
say so.

SCENE: Side-by-side.

Moved from screen (broadcast pass): the models list, quota, and capacity
commands above, and "Hugging Face's Foundry collection." from the caption.

Today's pick, moved from screen (a table of placeholders, all "from
rehearsal"): Model · Template · Accelerator · Context · Est. $/hour · Region.
Values come from the deployment-templates output. Estimates, not a quote.

Hugging Face builds the optimized deployment templates (A100, H100, H200,
MI300X). The model on screen is the authors' README example.
Both quota and capacity appear in `hf azure --help` in the README:
"quota: Show the managed compute quota" (comment moved from screen: managed
compute quota) and "capacity: Show the available accelerators" (comment moved
from screen: available accelerators).

CHECK: replace "gemma 4" and google/gemma-4-26B-A4B-it with the
model chosen in rehearsal, on this slide, slides 5 and 12, and the hidden
coding-agent slide. Recheck current templates; do not promise arbitrary Hub
models or fixed capacity. If the chooser is unavailable, use the authors'
static example and say so.
CHECK: run quota and capacity with --help on the work laptop and confirm
arguments. Check whether their output prints subscription or tenant
identifiers. If it does, run them off-screen and show only the redacted
conclusion.
REHEARSAL (Dec 13): Gemma 4 26B A4B IT, one NVIDIA A100 80 GB,
256k-nvidia-a100 template (262,144 tokens), Sweden Central, estimated
$3.95/hour as listed by hf-azure. Not a contract price. Do not show the
subscription.

Acceptance check for this segment: the chosen template fits quota in the
chosen region, and the model supports tool calling if the coding-agent beat is
used.

Source: https://huggingface.co/blog/alvarobartt/hf-azure-cli (Dec 2, 2026)
-->

---
class: code-slide
---

# Deploy now. Call it in 20 minutes.

```bash
hf azure microsoft-foundry deploy \
  google/gemma-4-26B-A4B-it \
  --template 256k-nvidia-a100 \
  --name gemma-4-live --no-wait
```

<div class="flow">
<div class="flow-node"><strong>A100 in Foundry</strong><span>your quota</span></div>
<div class="arrow" aria-hidden="true"></div>
<div class="flow-node"><strong>Gemma 4 loads</strong><span>~20 minutes</span></div>
<div class="arrow" aria-hidden="true"></div>
<div class="flow-node"><strong>Endpoint</strong><span>OpenAI API</span></div>
</div>

<!--
SAY: "Here's the deploy. One command: the model, the template we just
picked, and a name. That name is what you'll pass as the model in requests.
Foundry provisions the GPU, Hugging Face's template loads the weights and
starts the server, and you get an OpenAI-compatible endpoint. It takes about
20 minutes, so I'm using --no-wait. We'll go look at Freehand and come back to
call it."

SAY (billing, one line): "It bills by the hour from here until you delete it."

DEMO: LIVE, billable. In the real terminal, run the command exactly as shown.
It returns once the deployment is accepted. Optionally show
`hf azure microsoft-foundry deployments status gemma-4-live` once, then move on.
Note the clock time aloud: "it's 8:10, we'll check back around 8:30."

FALLBACK: the prepared deployment the backup deployment (`HF_BACKUP_DEPLOYMENT`) (same model and
template) stays up as the backup. If the deploy command errors (quota,
capacity, name in use), say what it said and continue; the return slide calls
the backup. Do not retry on air.

SCENE: Side-by-side.

Live-demo pass (Dec 14): Nick chose to deploy on air and come back after the
Freehand block. Replaces "A deployment takes about 20 minutes." and the
no-provisioning rule. `--no-wait` and `--template` (alias of
--deployment-template, accepts the suffix) are from
`hf azure microsoft-foundry deploy --help` (v0.4.0, checked Dec 14).

QUOTA (checked Dec 14 00:30 PT, show account): A100_80GB used 1 of 8 (the
backup), so a second deployment fits. Recheck `quota` off-screen before 07:30.

The name `gemma-4-live` is new; do not reuse the backup's name. Billing runs
until deletion; delete both after the show (runbook section 8).

README: "Deploying takes around 20 minutes". Blog: "usually takes around 20
minutes." The authors' estimate; it can vary.
-->

---
class: code-slide
hide: true
---

# Only a delete stops the billing.

```bash
hf azure microsoft-foundry deployments \
  delete my-gemma-4 --wait
```

<p class="lede">Closing the terminal is not cleanup.</p>

<!--
HIDDEN (live-demo pass, Dec 14): Nick cut the on-air delete; cleanup stays in
the runbook. Set hide: false to restore it.

SAY: "This deployment continues to incur compute charges until it is
deleted. Closing the terminal is not cleanup."

SAY (moved from screen): "Deployments bill until you delete them."

DEMO: show the command. Run it after the show, off-screen, once you have
verified the deployment name.

SCENE: Standout or Side-by-side.

Moved from screen (broadcast pass): the old title "Delete it when you're
done." The command now wraps at 50 characters per line.

The --wait form is from the Hugging Face blog.
Do not improvise destructive commands on stream. Verify the exact resource
name off-screen before deleting.

CHECK: after the show, run the delete, confirm the deployment is
gone with `hf azure microsoft-foundry deployments list`, and record the time.
-->

---
class: chapter
---

<div class="display">Freehand samples give<br>the model three levers.</div>
<p class="lede">A shell. Its own memory. A meter.</p>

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

SCENE: Standout or Side-by-side.

Moved from screen (broadcast pass): the old title "Freehand in Agent
Framework." and the caption "New Python and .NET samples. Existing framework
components."

08:13-08:28 (15 min). Featured block; the live deployment finishes meanwhile. Source walkthrough is the default:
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

# History reloads before every call.

```python {all|4-7|8-9}
agent = Agent(
    client=client,
    instructions=FREEHAND_PROMPT,
    context_providers=[
        FileHistoryProvider(workspace),
        FreehandContextProvider(shell, meter),
    ],
    require_per_service_call_history_persistence=True,
    default_options={"store": False},
)
```

<p class="caption">The model edits <code>transcript.jsonl</code>.</p>

<!--
SAY (moved from screen): "This is a plain Agent with two context providers.
It does not call create_harness_agent."

[click] SAY: "FileHistoryProvider writes transcript.jsonl into the workspace.
FreehandContextProvider is defined in the sample."

[click] SAY (moved from screen): "The model edits transcript.jsonl with bash.
History reloads before every model call. With store=False, no service-side copy
overrides the edit. For these requests, the local file is the history. This is
not a zero-retention guarantee."

DEMO: open freehand_harness.py at commit 70243ae in the editor, lines 336-349.

SCENE: Side-by-side.

Moved from screen (broadcast pass): the old title "Compose the agent.", the
argument `name="Freehand",` (omitted for fit), and "The next call sees it."
from the caption.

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

# A context provider adds one bash tool.

```python
class FreehandContextProvider(ContextProvider):
    def __init__(self, shell, meter):
        super().__init__("freehand")
        self.meter = meter
        self.bash_tool = self._create_bash_tool(shell)

    async def before_run(self, *, context, **kwargs):
        sid = self.source_id
        context.extend_tools(sid, [self.bash_tool])
        context.extend_middleware(sid, self.meter)
```

<p class="caption">No per-command approval. Abbreviated.</p>

<!--
SAY (moved from screen): "There's no per-command approval. Docker is the
boundary. This code is abbreviated from the sample."

DEMO: open freehand_harness.py at commit 70243ae in the editor, lines 250-295.

SCENE: Side-by-side.

Moved from screen (broadcast pass): the old title "One tool, added by a
context provider." and the code comment
`# The bash tool uses @tool(approval_mode="never_require").`
Fit edits: type annotations on __init__ removed; before_run takes **kwargs
for agent, session, and state; `self.source_id` is aliased to `sid` so each
call fits 56 columns.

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
    async def process(self, context, call_next):
        if self.cost >= BUDGET_USD:  # $1.00 in sample
            ...  # reply "Budget limit reached."
            return
        if len(pending) // 4 > CONTEXT_LIMIT_TOKENS:
            ...  # reply "Context limit reached."
            return
        await call_next()
        self.record_usage(context.result.usage_details)
```

<p class="caption">A list-price estimate, not a billing cap.</p>

<!--
SAY (moved from screen): "The meter is an estimate at list prices, not a
billing cap. One request can cross it."

DEMO: open freehand_harness.py at commit 70243ae in the editor, lines 161-247.

SCENE: Side-by-side.

Moved from screen (broadcast pass): "Abbreviated." from the caption, and the
code lines `context.result = ChatResponse(messages=[Message(role="assistant",
contents=["Budget limit reached."])])`, `# About four characters per token:
stop before a call that is too large.`, `# 32,000 in the sample`,
`self.turn += 1`, and the `or {}` fallback after `usage_details`.

5:00-7:00 of the block. Abbreviated from lines 161-247: the `pending` string is
the serialized options plus messages; usage handling is condensed.

The $1 setting is not a provider-enforced billing cap; one request can cross
it. Context admission uses a character-based estimate. DEFAULT_COSTS_PER_MILLION
in the sample uses OpenAI's public gpt-6-astra standard rates checked
2026-12-07; the sample itself says to adjust for your Foundry deployment and
pricing tier. Meter dollars are list-price estimates.

CHECK: set the meter's pricing constants for the Freehand deployment
(see runbook). Do not present meter output as an invoice.

Source: https://github.com/microsoft/agent-framework/blob/70243ae1fd36da432cd62a6885abfabeb4cac40b/python/samples/02-agents/harness/freehand_harness.py#L161-L247
-->

---
class: code-slide
---

# Docker is the sandbox.

```python
shell = DockerShellTool(
    image="python:3.14-slim",
    host_workdir=workspace,
    mount_readonly=False,  # model edits its history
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

DEMO: open freehand_harness.py at commit 70243ae in the editor, lines 305-321.

SCENE: Side-by-side.

Moved from screen (broadcast pass), for fit: the arguments
`docker_binary=shutil.which("docker") or "docker",` and
`user=container_user,  # so the container can write the mounted folder`, and
the full comment `# the model must be able to edit its own transcript`.

Lines 305-321, condensed (the --cpus list is on one line). Values in the
sample: DEFAULT_TIMEOUT_S = 600, OUTPUT_LIMIT_BYTES = 16,000 per stream,
--cpus 2 ("a CPU limit; it does not weaken the sandbox").
The sample comment: "The sandbox is a host boundary: no network, no host
environment, only the workspace."

CHECK: verify DockerShellTool's default container flags (network,
filesystem, user) in agent-framework-tools source or Microsoft Learn before
stating them as framework defaults. Until then, attribute them to the sample.

Workspace files are model-written. Inspect them in a container, not on the
host. Leftover containers: docker ps --filter name=af-shell-
-->

---
clicks: 3
---

# One tool. The model builds the rest.

<FreehandLive :clicks="$clicks" :render-context="$renderContext" :go-to-click="(click) => $nav.go($nav.currentSlideNo, click)" />

<!--
SAY: "Here's the job: what do we owe one vendor, Northwind? We have 18,005
invoices across 30 vendors and a file of corrections. Voided invoices don't
count, and when an invoice was corrected twice, the latest correction wins.
There's a ten-thousand-dollar void and a stale correction hiding in there, so
it's easy to get wrong. The model gets one tool: a shell."

[click] SAY: "Normally you'd do one of two things. Paste every invoice into the
prompt: that's about a hundred and forty thousand tokens. Or write tools for every
step. Freehand does neither. We give it the goal, not the extractor."

[click] SAY: "Watch what it builds." (This click starts the live run.)

[click] SAY: "That's what it built, and the host checked the answer." Point
at the meter: "Five or six thousand tokens across the whole run, not a
hundred and forty thousand. It read the data with code, not with context." Then,
what the samples do not prove (moved from a cut slide): "Three things
these samples don't prove. A new API: they compose existing Agent Framework
components. A production sandbox: both are educational samples with tight,
illustrative limits. A savings number: we're not quoting a cost reduction
today."

Ask chat: "Which should your harness control, and which can the model choose:
tools, working memory, stopping conditions, or all three?"

DEMO: Start the local Python runner beforehand. The clicker drives three beats:
the panel shows the task and the two usual approaches; click 1 strikes
through both (the tools are an illustrative list); click 2 starts the live run; click 3 pins the longest
command, usually the script it wrote. Click 3 is also a buffer: an extra press
during the run stays on this slide. Only the main slide window starts a run;
presenter view and previews never call the model. The Run live button
drives the same beats (it jumps to click 2), and a finished run moves to
click 3. Stop and Run again stay on the current click. The model's actual commands replace the list, with an
amber LIVE turn counter, syntax-highlighted in the deck's code themes. Each new command
Magic Moves out of the previous one (0.8 s), so shared code stays put and the
model's edits animate in. The numbered chips switch between shell actions with
the same morph, and the mouse wheel scrolls long scripts. The total and evidence chips
are the model's own answer (the total gets Slidev's hand-drawn underline); "Verified" means the host checked both the total
and exact source rows. The runner asks for short, readable scripts because they
appear on screen. It is a synthetic task with real inference, not
a head-to-head harness comparison. "≈ 140k" is invoices.csv's 567,849
characters divided by 4, the meter's own estimate; the meter's token count
is cumulative input tokens across all turns. The model may solve it without writing a
reusable file or editing its transcript; describe only what it actually does.

FALLBACK: Show the pinned Python sample's labeled example output, or recap
the .NET rehearsal results below. Do not imply either is a new run.

SCENE: Side-by-side.

PYTHON REHEARSAL (Dec 13): GPT-6 Luna ran the synthetic expense packet from
the Vue slide, chose to write a Python CSV inspection script, and returned
$2,397.50 with all four correct source IDs. Observed: 4 model turns and 2,458
input tokens. These are one run's observations, not a benchmark.

Moved from screen (broadcast pass): the old title ".NET: the same three
levers."

9:00-12:00 of the block. The slide uses a standalone Python Responses API
runner inspired by the sample; it does not import Agent Framework. The .NET
sample and its transcript rollback are reference material, not slide behavior.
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

CHECK: resolve Python package guidance first. The Agent Framework
repository advisory still says to pin agent-framework==1.26.0 until further
guidance, while python-1.27.0 contains this sample. Reconcile before
recommending a Python install on air.
https://devblogs.microsoft.com/agent-framework/microsoft-agent-framework-repository-update/
CHECK: set FOUNDRY_PROJECT_ENDPOINT, FOUNDRY_MODEL, and pricing
constants per the runbook.
REHEARSAL (Dec 13): GPT-6 Luna (Data Zone Standard), pinned .NET sample:
all 10 ledger tests passed; transcript edits 0 (reverted 0); 11 turns,
1m52s; 131,551 input tokens (111,879 cached) and 5,179 output tokens. The
sample meter printed $0.155 using its unchanged illustrative rates, not
verified Azure rates. Use token totals on air; leave the acceptance slide
hidden rather than presenting that dollar figure as the deployment cost.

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
class: code-slide
---

# It's ready. You call it like OpenAI.

<HfChatLive :render-context="$renderContext" />

<!--
SAY: "Twenty minutes ago we started a deployment. Let's see if it's up."
Then: "It's the OpenAI client you already use. Only the base URL, the key,
and the model name change. Chat Completions works; Responses works where the
model and template support it."

DEMO: LIVE, in the slide. The two chips show each deployment's real state
from `hf azure microsoft-foundry deployments status` (the adapter rechecks every
15 seconds; the chips refresh while the slide is open). The Python call tab
shows the full OpenAI-compatible client request and a synthetic status-update
prompt. With "live · Ready", click "Call live": the slide switches to Model
response and streams from gemma-4-live. The meter shows first-token and total
time. The model= line names the selected deployment. Requires snippets/hf_live.py
running (README).

FALLBACK: if live is not Ready, say what it shows ("still loading"),
select the backup chip, and say "here's the one I started before the show."
The Python call then names the backup deployment (`HF_BACKUP_DEPLOYMENT`). Never present the backup as
the new one. Terminal fallback: snippets/hf_chat.py.

SCENE: Side-by-side.

Return beat (live-demo pass, Dec 14): moved here from after the deploy slide
so the deployment has the Freehand block (about 20 minutes) to finish.

Uses OpenAI's Python SDK as an OpenAI-compatible client (OpenAI's library).
The synthetic prompt reconciles service updates into a JSON handoff, asks
the model to prefer the newest state, flag conflicts, and avoid guessing.

NEVER render the README's endpoint/key export commands or their output on
screen or stream. Set OPENAI_BASE_URL and OPENAI_API_KEY off-screen.

The code tab shows the Python import, prompt, streaming request, and output
loop. The deployment endpoint and key come from environment variables set
off-screen; the request uses Chat Completions with stream=True.

Chat Completions compatibility is documented; Responses support depends on the
model and template. One reply is not evidence that every API or tool works.

CHECK: run once against the prepared endpoint in rehearsal and
on air. If it fails, show the request/response shape and say so. Do not claim
a live run from a recording.
Source: https://github.com/huggingface/hf-azure#use-the-endpoint
-->

---
class: code-slide
hide: true
---

# You can put a coding agent on it.

```bash
hf azure microsoft-foundry opencode gemma-4-live
```

<p class="lede">Also: pi · hermes · codex</p>
<p class="caption">Use a tool-calling model and a disposable toy project.</p>

<!--
HIDDEN BY DEFAULT. This optional beat appears only after you set hide: false.

SAY (moved from screen): "hf-azure configures the endpoint and key for Pi,
OpenCode, Hermes Agent, or OpenAI's Codex."

DEMO: launch it in a disposable synthetic project, never this repository.

FALLBACK: skip the beat if behind time or if rehearsal failed.

SCENE: Standout or Side-by-side.

Moved from screen (broadcast pass): the old title "Optional: put a coding
agent on it." and the code comment `# Also: pi · hermes · codex`.

Optional beat; skip if behind time. The README's launchers: pi, opencode,
hermes, codex. Codex is OpenAI's coding agent; Pi, OpenCode, and Hermes Agent
are third-party projects. Credit them, not Microsoft.

Never run a shell agent against this repository, a work account, or private
files. Use a disposable synthetic project.

CHECK: decide whether to include this beat after rehearsal.
Verify the chosen model supports tool calling with the chosen harness.
CHECK: if rehearsal passes, change this slide's frontmatter to
hide: false.
-->

---
hide: true
---

# Our rehearsal answers three questions.

<ul class="check-list">
<li><strong>Did the model edit <code>transcript.jsonl</code>?</strong><span class="tbd">from our run</span></li>
<li><strong>Did the ledger tests pass?</strong><span class="tbd">from our run</span></li>
<li><strong>What did it cost?</strong><span class="tbd">list-price estimate</span></li>
</ul>

<!--
HIDDEN BY DEFAULT. Show this slide only with real rehearsal results.

SAY (moved from screen): "The .NET authors saw zero transcript edits in all 12
of their Freehand trials."

SCENE: Standout or Side-by-side.

Moved from screen (broadcast pass): the old title "Our acceptance check." and
the caption "Our rehearsal run."

CHECK: fill all three from our own rehearsal run, with model,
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

<div class="display">Feature stages vary<br>inside stable SDKs.</div>
<p class="lede">AI Projects: Python &amp; JS 2.12.0 · Java 2.11.0</p>

<!--
SAY: "We've shipped AI Projects 2.12.0 for Python and JavaScript, and
Projects and Agents 2.11.0 for Java. Skills management has moved out of the
beta SDK surface. Attaching skills to agents still has a preview opt-in."

SAY (moved from screen): "Published packages, merged samples. Preview
qualifiers stay attached. These are stable packages, and feature stages vary
inside each one."

SCENE: Standout or Side-by-side.

Moved from screen (broadcast pass): the old title "SDK and sample desk." and
the caption "Stable packages. Feature stages vary."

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

Not included on air (from the brief): the Agent Framework migration ledger
(Python 1.27.0 / .NET 1.29.0, Foundry 2.0.0, A2A 1.29.0-rc1) and the .NET
Foundry Local sample (microsoft/agent-framework#10644).

Sources:
https://pypi.org/project/azure-ai-projects/2.12.0/
https://registry.npmjs.org/@azure%2fai-projects/2.12.0
https://repo1.maven.org/maven2/com/azure/azure-ai-projects/2.11.0/azure-ai-projects-2.11.0.pom
https://repo1.maven.org/maven2/com/azure/azure-ai-agents/2.11.0/azure-ai-agents-2.11.0.pom
-->

---
layout: release-note
status: Generally available
scenario: Roll out v2 of a support skill from code.
benefit: "GA: no preview header, stable to build on."
---

# Skills leave beta.

::code::

<SdkLive demo="skills" :render-context="$renderContext">

```python {monaco-diff} {readonly: true, lineNumbers: 'off', height: 'auto'}
# azure-ai-projects==2.11.0
skill = project.beta.skills.create(
    name="product-support", inline_content=content
)
~~~
# azure-ai-projects==2.12.0
skill = project.skills.create(
    name="product-support", inline_content=content
)
```

</SdkLive>

<!--
SAY: "We've made skills management generally available in AI Projects 2.12.0.
Here's the whole migration: drop `.beta`. Why it matters: a skill is the
reusable instructions your agents share, like how your support team answers
a product question. Now you can version it from CI like any other artifact,
on an API that won't move under you. Attaching skills to agents still needs
the preview opt-in."

DEMO: LIVE. Click Run live. The adapter (snippets/sdk_live.py) runs the GA
call against our Foundry project with a disposable name: it creates
`product-support-<random>` v1, edits the instructions and creates v2 as the
default, lists the versions, then deletes the skill. Point at two lines:
"versions 1, 2 · default v2" (every create is a new version; agents follow
the default) and "Foundry-Features header: not sent (GA)" (captured from the
real request; 2.11.0 sent Skills=V1Preview). About 9 s.

SAY (scenario): "Picture a support bot fleet. You fix how it handles refunds,
ship that as v2, and flip the default. Every agent that pins the skill picks
up v2. Roll back by setting v1 as the default again."

SAY (optional): "In JavaScript 2.12.0 it's the same move, `project.beta.skills`
to `project.skills`. In Java 2.11.0, `BetaSkillsClient` becomes `SkillsClient`."

IF IT FAILS: read the error line aloud; it's the real service reply. The
diff still carries the migration.

SCENE: Side-by-side.

Moved from screen (live pass): the caption "JS 2.12.0 · Java 2.11.0 · Agent
attachment: preview" (now spoken above) and the Scenario/Benefit wording
"Version a support skill from code." / "Stable API, no preview opt-in."

LIVE RUN, Dec 13 (sdk_live.py, AzureCliCredential, azure-ai-projects
2.12.0): created product-support-<random> v1 and v2 (default v2), no
Foundry-Features header on either create, deleted; 9.2 s.

Polish pass: the diff is read-only, so a click or Tab returns focus to the
slide (setup/monaco.ts); arrow keys, PageDown and Space keep navigating.

Broadcast pass: the diff renders inline at 33px and shows a focused excerpt,
the version pin and the `create` call. Removed text is struck through; added
text is underlined in the accent colour.

Moved from screen (old slide "Skills move to `.skills`."): "Before 2.12.0:
beta surface" / "azure-ai-projects 2.12.0: generally available";
"JavaScript 2.12.0: `project.beta.skills` → `project.skills`"; "Java 2.11.0:
`BetaSkillsClient` → `SkillsClient`"; "Attaching skills to agents still
requires the preview opt-in."

Monaco diff, read-only: the original is an excerpt of snippets/skills_beta.py
(pinned 2.11.0), the modified side an excerpt of snippets/skills.py (pinned
2.12.0). The two files are identical except the pin comment and `.beta`.
vite.config.ts fails dev/build start if a shown line is not in those files,
in order.

Python 2.12.0 changelog: "Skills are generally available through `.skills`."
Breaking change in beta methods: "Moved `.beta.skills` to `.skills`, and
renamed `BetaSkillsOperations` to `SkillsOperations`." Skills samples, and
toolbox samples that create skills, were updated (not new).
`SkillsOperations.create(name, body=..., *, inline_content=None, default=None)`
has the same signature as 2.11.0 `BetaSkillsOperations.create`.

JS 2.12.0: "Move Skills operations from `project.beta.skills` to
`project.skills`. These operations no longer send the `Skills=V1Preview`
header; attaching skills to agents still requires the preview opt-in."
JS 2.12.0 also removed `allowed_tools` from `SkillInlineContent`.
snippets/skills.ts is the JS 2.12.0 equivalent (not shown on screen).

Java 2.11.0: skill management promoted to GA through SkillsClient /
SkillsAsyncClient (AIProjectClientBuilder.buildSkillsClient()); removed
BetaSkillsClient; allowPreview(true) not needed for skill operations.

Scope: skills-management SDK surface, not every agent skill feature or a
service/region rollout.

Offline check, Dec 12 (no Azure; fake credential; HTTP intercepted):
- skills_beta.py on azure-ai-projects 2.11.0: POST
  /skills/product-support/versions with Foundry-Features: Skills=V1Preview.
- skills.py on 2.12.0: same POST and body, no Foundry-Features header.
- 2.12.0 has `project.skills` and no `project.beta.skills`; 2.11.0 is the
  reverse.
- skills.ts: `tsc --noEmit` passes against @azure/ai-projects 2.12.0 types;
  the same file with `project.beta.skills` fails (TS2339).
REHEARSAL (Dec 13): Python 2.12.0 GA create and read succeeded with a unique
disposable skill name; deletion was verified. The JS equivalent remains
offline-checked only. Keep the slide's product-support name illustrative.

Sources:
https://github.com/Azure/azure-sdk-for-python/blob/azure-ai-projects_2.12.0/sdk/ai/azure-ai-projects/CHANGELOG.md
https://github.com/Azure/azure-sdk-for-python/blob/azure-ai-projects_2.12.0/sdk/ai/azure-ai-projects/samples/skills/sample_skills_crud.py
https://github.com/Azure/azure-sdk-for-js/blob/893c3337eac8ede4f1abd09dec623bce57b56181/sdk/ai/ai-projects/CHANGELOG.md
https://github.com/Azure/azure-sdk-for-java/blob/54e8637980f647ebcd9b3d7700e75549e6a25c61/sdk/ai/azure-ai-projects/CHANGELOG.md
-->

---
layout: release-note
status: Preview · Python & JS 2.12.0
scenario: An agent needs a user's GitHub consent first.
benefit: Check, grant, or revoke consent from code.
---

# Agents can ask users for OAuth consent.

::code::

<SdkLive demo="oauth" :render-context="$renderContext">

<<< @/snippets/connection_authorization.py#authorize python

<template #flow>

```mermaid {theme: 'base'}
flowchart LR
  G[get_authorization] --> R["grant_authorization<br>if required"]:::focus
  R --> U["User consents<br>in the browser"]
```

</template>

</SdkLive>

<!--
SAY: "You can now check, grant, and revoke a user's authorization for an
agent's OAuth connection, in preview, in Python and JavaScript. Think of it
as the agent's ask-the-user moment: before it opens a pull request as you, it
needs your GitHub consent. Your app asks for the status; if consent is
needed, it opens the grant link in the user's browser. We never print that
link. A stable package can contain preview features."

SAY (benefit): "Before this, consent lived in a portal or a one-off redirect
you built yourself. Now it's three calls in your own app: check before the
tool call, prompt only when required, and revoke when the user leaves."

DEMO: LIVE, first half. Click Run live. The adapter reads our real agent
(FOUNDRY_AGENT_NAME) and finds its Blueprint, then reads the real
connection (FOUNDRY_OAUTH_CONNECTION_NAME) and confirms it is OAuth2. The
user half needs a test user sign-in: with AZURE_TENANT_ID and CLIENT_APP_ID
set, it signs in for `api://<blueprint>/access_agent`, calls
get_authorization, and on `authorization_required` calls
grant_authorization and opens the browser. Without them it stops before
get_authorization and says so in a warning line. Tonight's run
stopped there: no client app registration exists for the user sign-in. Say
that plainly. Click Flow to show the three steps.

IF IT FAILS: read the error line aloud; it's the real service reply.

SCENE: Side-by-side.

LIVE RUN, Dec 13 (sdk_live.py): "agent <FOUNDRY_AGENT_NAME> · Blueprint found",
"connection <FOUNDRY_OAUTH_CONNECTION_NAME> · OAuth2", then "user sign-in: set
AZURE_TENANT_ID, CLIENT_APP_ID" / "stopped before get_authorization".
CHECK: completing the user half needs three things this demo subscription
doesn't have yet (research, Dec 14):
1. The service team allow-lists the subscription for
   ConnectionAuthorizations=V1Preview; the API spec lists a 403 for
   subscriptions without the feature.
2. A Blueprint owner or tenant admin pre-authorizes a client app for
   `access_agent`; Azure CLI is not pre-authorized.
3. The agent endpoint allows the AgentBlueprint scheme. PATCH
   `agent_endpoint.authorization_schemes` to AzureRbac + AgentBlueprint, and
   keep AzureRbac.
Then set AZURE_TENANT_ID and CLIENT_APP_ID. Never use a work account on stream.

Live pass: the diagram moved from a click-switch into the panel's Flow tab;
Scenario was "An agent's OAuth connection needs consent."; Benefit was
"Check, grant, or revoke it from code."

Polish pass: the two SAY blocks are merged into one passage above. The
trim-pass wording it came from, kept for the record (not a second read):
"In Python and JavaScript, you can now get, grant, and revoke a user's
authorization for an agent's OAuth connection. It requires a user token issued
for the agent's Blueprint. A stable package can contain preview features."

Moved from screen (broadcast pass): the old title "Connection authorization.",
the file label `snippets/connection_authorization.py#authorize`, and the
flow's "authorized -> Agent uses the connection" branch (the diagram keeps
three nodes at the 33px floor). The comment now reads "never print the link";
the SDK says to treat the URL as a secret and never print or log it.
Moved from screen (old slide "New, and in preview."): "Connection
authorization: Python and JS: manage a user's OAuth grant."

Python 2.12.0: preview .agents.get_authorization(), .grant_authorization(),
.revoke_authorization(); sends Foundry-Features:
ConnectionAuthorizations=V1Preview; "the service accepts only a user token
issued for the agent's Blueprint". JS 2.12.0 adds the same preview operations.
Do not infer this flow exists in Java 2.11.0 from parity alone.
The Blueprint client ID is `AgentDetails.blueprint.client_id`.
`get_authorization(agent_name, connection)` returns ConnectionAuthorization
(connection, status authorized | authorization_required, expires_at).
`grant_authorization` adds `url`; the SDK says to treat it as a secret and
never log it. `revoke_authorization` returns None and succeeds even when no
authorization exists.

The scope `api://<blueprint-client-id>/access_agent` is the Learn default for
the AgentBlueprint endpoint scheme (preview), and matches
decisions/demos/agent-obo-tools/obo_client.py in this repo. The SDK says the
service accepts only a user token issued for the agent's Blueprint.

On air, start the user half only with a test user, never a work account.
Learn (Dec 14): https://learn.microsoft.com/azure/foundry/agents/how-to/configure-agent-endpoint-authorization
and https://learn.microsoft.com/azure/foundry/agents/concepts/agent-endpoint-authorization.
No Learn how-to for connection authorization itself was found.

Offline check, Dec 12 (no Azure; fake credential; HTTP intercepted;
webbrowser.open patched): GET .../agents/<agent>/endpoint/authorizations/<conn>
then POST ...:grant, both with Foundry-Features:
ConnectionAuthorizations=V1Preview; token requested for
api://<blueprint>/access_agent; browser opened once; link not printed.
OPTIONAL: run snippets/connection_authorization.py against your
subscription with a test user and a test OAuth connection, off stream.

Sources:
https://github.com/Azure/azure-sdk-for-python/blob/azure-ai-projects_2.12.0/sdk/ai/azure-ai-projects/CHANGELOG.md
https://github.com/Azure/azure-sdk-for-python/blob/azure-ai-projects_2.12.0/sdk/ai/azure-ai-projects/azure/ai/projects/operations/_patch_agents.py
https://github.com/Azure/azure-sdk-for-js/blob/893c3337eac8ede4f1abd09dec623bce57b56181/sdk/ai/ai-projects/CHANGELOG.md
https://learn.microsoft.com/azure/foundry/agents/concepts/agent-endpoint-authorization
-->

---
layout: release-note
status: Preview · Python & JS 2.12.0
scenario: A triage agent calls Microsoft Graph.
benefit: Code never holds the token; Foundry adds it.
---

# Egress rules keep tokens out of code.

::code::

<SdkLive demo="egress" :render-context="$renderContext">

<<< @/snippets/egress_rules.py#rule python

<template #flow>

```mermaid {theme: 'base'}
flowchart LR
  C["Agent code<br>gets a placeholder"] --> E["Foundry egress<br>adds the token"]:::focus
  E --> G["graph.microsoft.com<br>only"]
```

</template>

</SdkLive>

<!--
SAY: "You can now attach credentials to a hosted agent's outbound requests by
rule, in preview. In mask mode, your code only gets a placeholder. Foundry
attaches the real Graph token at egress, and only for graph.microsoft.com.
Real mode passes the token itself. To opt in, create the client with
allow_preview=True, then attach the rule to the hosted agent through an
egress policy."

SAY (why): "Agent code runs model-written tool calls. If a prompt injection
tells it to print its token or post it somewhere, mask mode means there's
nothing real to leak, and the token only ever leaves for the host you named."

DEMO: LIVE. Click Run live. The adapter builds the hosted-agent definition
from this exact rule (it imports `graph` and `hosted_agent` from
snippets/egress_rules.py), shows the serialized rule, then calls
create_version on a disposable agent `handoff-egress-<random>`. Tonight our
subscription returned 400 "Credential rules are not enabled for this
subscription": the preview is gated per subscription. The panel says so in
two warning lines after showing the request went out with
`Foundry-Features: EgressCredentialRules=V1Preview`. Say it plainly: this is
the real service answer for our subscription. Where it's enabled, the same
run reads back the stored rule and deletes the agent version. Click Flow to
show where the token is added.

IF IT FAILS: read the error line aloud; it's the real service reply.

SCENE: Side-by-side.

LIVE RUN, Dec 13 (sdk_live.py): first attempt with protocol responses 1.0.0
returned 400 outbound_identity_requires_protocol_2 ("Protocol entry 0 must
have a version greater than or equal to 2.0.0"); the snippet now declares
responses 2.0.0. Second attempt: 400 bad_request "Credential rules are not
enabled for this subscription." No agent was created either time.
CHECK: credential rules are allow-listed per subscription and region by the
service team. There is no feature flag or portal toggle. The azd agents
README ("Hosted agent token protection") says "The service must enable the
feature for the subscription and region." Request enablement, then rerun; the
panel will show the stored rule. A working alternative today is an RAI-policy
egress Transform rule with `managedIdentityRef` (preview): the proxy injects
the agent identity's token, so code never handles it. See
microsoft-foundry/foundry-samples hosted-agents/.../18-egress-control.

Live pass: the diagram moved from a click-switch into the panel's Flow tab;
Scenario was "A hosted agent calls Microsoft Graph."; Benefit was "Code sees
a placeholder, not the token."

Polish pass: the three SAY blocks are merged into one passage above. The
slide shows the `rule` region only, not a whole program. The runnable file
attaches it with `policy = EgressPolicy(credential_rules=[graph])`, builds
the definition in `hosted_agent(image)` with `egress_policy=policy`, and
opts in with `AIProjectClient(endpoint, credential, allow_preview=True)`
under `if __name__ == "__main__":`.
Trim-pass wording it came from, kept for the record (not a second read):
"Hosted agents can attach credentials to outbound requests by rule. Mask keeps
credentials out of sandbox code; real passes the token. Both are in preview."
and "To opt in, create the client with allow_preview=True."

Moved from screen (broadcast pass): the old title "Egress credential rules.",
the file label `snippets/egress_rules.py#rule`, the caption "Opt in:
`allow_preview=True`", and the flow's separate "Sandbox token endpoint" node.
Moved from screen (old slide "New, and in preview."): "Egress credential
rules: Credentials for hosted-agent outbound requests."

Egress: preview HostedAgentDefinition.egress_policy / EgressPolicy with
Entra, Entra wildcard, and connection credential rules (Python, JS); Java
azure-ai-agents 2.11.0 adds preview hosted-agent egress rules.
Neither mode is a blanket isolation claim.

From the 2.12.0 source: `EntraCredentialRule(name, resource, identity, mode,
destinations, scopes)`; `resource` cannot be `*`; `identity` is `agent` or
`agent_on_behalf_of_user`; `mode` is `mask` or `real`; `scopes` only with
on-behalf-of; destinations are required for mask. `CredentialMatch(host,
path, methods)`; host is exact, `*.suffix`, or `*` for wildcard rules. All
rules together allow at most 100 matches. When credential rules are present,
the sandbox token endpoint serves only resources covered by a rule or a
platform audience. `create_version` sends Foundry-Features with
EgressCredentialRules=V1Preview only when the client has allow_preview=True.
The file's full HostedAgentDefinition (cpu, memory, image, responses
protocol) is below the region; the 2.12.0 from-image sample also passes
metadata {"enableVnextExperience": "true"}, which the snippet omits. azd
treats it as a normalization default; it is not the cause of the 400.

Related Learn pages describe RAI-policy network egress controls (GA, except
preview Transform rules) and preview secretRef header injection. They are
separate from SDK egress credential rules; don't conflate them on air.
Learn (Dec 14): https://learn.microsoft.com/azure/foundry/agents/how-to/add-hosted-agent-guardrails
(Transform request headers). No Learn page for
HostedAgentDefinition.egress_policy was found.

Offline check, Dec 12 (no Azure; fake credential; HTTP intercepted): POST
.../agents/<agent>/versions with Foundry-Features including
EgressCredentialRules=V1Preview; body egress_policy.credential_rules[0] is
{"type": "entra", "mode": "mask", "identity": "agent",
"resource": "https://graph.microsoft.com", destinations host
graph.microsoft.com}.

Sources:
https://github.com/Azure/azure-sdk-for-python/blob/azure-ai-projects_2.12.0/sdk/ai/azure-ai-projects/CHANGELOG.md
https://github.com/Azure/azure-sdk-for-python/blob/azure-ai-projects_2.12.0/sdk/ai/azure-ai-projects/azure/ai/projects/models/_models.py
https://github.com/Azure/azure-sdk-for-python/blob/azure-ai-projects_2.12.0/sdk/ai/azure-ai-projects/azure/ai/projects/operations/_patch_agents.py
Related, separate features:
https://learn.microsoft.com/azure/foundry/agents/how-to/add-hosted-agent-guardrails#network-egress-controls
https://learn.microsoft.com/azure/foundry/agents/how-to/configure-hosted-agent-secret-references
https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-egress
-->

---
layout: release-note
status: "New sample · preview feature"
scenario: An agent restores warm, but its sockets are stale.
benefit: Hooks close and reopen clients every restore.
---

# Snapshot hooks close and reopen clients.

::code::

<SdkLive demo="snapshot" :render-context="$renderContext">

<<< @/snippets/snapshot_hooks.py#hooks python

<template #flow>

```mermaid {theme: 'base'}
flowchart LR
  W[Warm up] --> B["before_snapshot<br>close clients"]:::focus
  B --> S[Snapshot]
  S --> A["after_restore<br>reopen clients"]:::focus
```

</template>

</SdkLive>

<!--
SAY: "We've added a sample showing how to release and rebuild
application-owned state around a startup memory snapshot. Close the clients
your app owns before the snapshot, and reopen them after each restore. The
snapshot feature is in preview, and the sample doesn't enable it by default."

SAY (why): "A snapshot freezes a warmed-up process so new sessions start
fast. But a frozen HTTP connection or a cached token is stale the moment it's
restored, maybe hours later, maybe in many copies at once. The hooks are
where you drop those and build fresh ones."

DEMO: LIVE, local. Click Run live. The adapter starts this exact file on
127.0.0.1:8098 with the real agentserver host (azure-ai-agentserver-core
2.3.0) and calls the same lifecycle routes Foundry calls: a request, then
POST /_agent/before-snapshot (close_clients: closed 3), then
POST /_agent/after-restore (open_clients: 3 new, with a different project
id), then a second request that completes on the fresh clients. About 10 s.
Say it plainly: the hooks run for real; the memory snapshot itself happens
in Foundry, not on this laptop. Click Flow for the lifecycle.

IF IT FAILS: read the error line aloud; it's the real local run.

SCENE: Side-by-side.

LIVE RUN, Dec 13 (sdk_live.py): readiness healthy, /responses completed,
before-snapshot 200 (closed 3), after-restore 200 (3 new; project id
changed), /responses completed again; 9.7 s. The adapter forwards only the
file's open_clients/close_clients lines; the host's OpenTelemetry console
records stay in the terminal.

Live pass: the diagram moved from a click-switch into the panel's Flow tab;
Scenario was "A hosted agent restores from a memory snapshot."; Benefit was
"Fresh clients after every restore." The routes and body
({"session_context": {"session_id", "restore_id"}}) are from
azure-ai-agentserver-core 2.3.0.

Polish pass: the PR number moved from the status badge to here:
foundry-samples #1226 (source link below).

Moved from screen (broadcast pass): the old title "Memory-snapshot hooks.",
the file label `snippets/snapshot_hooks.py#hooks`, and the lifecycle's final
"Serve requests" node. The two hook nodes share the one focus tint because
both are code you write. The hook bodies now call open_clients() and
close_clients(), both defined in the file.

Moved from screen: "Release and rebuild app-owned clients around a startup
memory snapshot. Snapshots are in preview. The sample defaults to the
cold-start path. foundry-samples #1226." The old heading was "New and updated
samples." Old card: "New sample · preview feature. Memory-snapshot hooks.
Rebuild app clients around snapshots."

#1226: new Python Responses sample, merged Dec 7 02:45:52 PT, after the Dec 7
brief cutoff but before that show. Covers application-owned resources, not
whole-process freshness or a new snapshots launch. README: committed
azure.yaml is the cold-start compatibility path; enabling snapshots with azd
needs azd 1.37.0+ and azure.ai.agents 1.0.0-beta.23+.
To enable: enableMemorySnapshot: true plus
AZD_ALPHA_ENABLE_AGENTS_MEMORY_SNAPSHOT=true; the REST route uses
"enable_memory_snapshot": true (HostedAgentDefinition.enable_memory_snapshot
in azure-ai-projects 2.12.0, default false).
Hook limits from the sample: before_snapshot must return within 60 s;
after_restore gets up to 30 s per attempt and up to 3 attempts, so both hooks
must be safe to retry.
Learn: snapshots can reduce startup latency but don't remove request-time
work; snapshot-enabled sessions don't preserve $HOME or other local files
across idle suspension and resumption.

snippets/snapshot_hooks.py condenses the sample's main.py, resources.py and
hooks.py into one file with the same pins (azure-ai-agentserver-responses
2.4.0, -core 2.3.0, azure-ai-projects 2.11.0): an echo response handler,
DefaultAzureCredential -> AIProjectClient -> get_openai_client().

Offline check, Dec 12 (no Azure): with a fake credential, open_clients() built
3 clients, before_snapshot() closed and cleared them, after_restore() rebuilt
3, and no HTTP request left the process. Running the file locally served
GET /readiness -> 200 {"status":"healthy"} and POST /responses -> 200
completed (echo) on localhost:8088; the server was stopped afterwards.
OPTIONAL: deploy the snippet or the sample as a hosted agent with
snapshots enabled, off stream, and confirm both hooks run.

Sources:
https://github.com/microsoft-foundry/foundry-samples/pull/1226
https://github.com/microsoft-foundry/foundry-samples/blob/34a6cdbc803d7da90596064baec149593669a427/samples/python/hosted-agents/bring-your-own/responses/memory-snapshot-hooks/README.md
https://github.com/microsoft-foundry/foundry-samples/blob/34a6cdbc803d7da90596064baec149593669a427/samples/python/hosted-agents/bring-your-own/responses/memory-snapshot-hooks/src/memory-snapshot-hooks-python-responses/hooks.py
https://learn.microsoft.com/azure/foundry/agents/how-to/use-hosted-agent-memory-snapshots
-->

---
layout: release-note
status: "Updated sample · preview API"
scenario: "@Routines, remind this channel thread Friday."
benefit: Shared chats act only on an @mention.
---

# Routines now work in group chats.

::code::

<SdkLive demo="routines" :render-context="$renderContext">

<<< @/snippets/routines_mention.py#route python

<template #flow>

```mermaid {theme: 'base'}
flowchart LR
  M[Teams message] --> Q["Personal, or<br>@mentioned?"]
  Q -->|yes| R[Routines agent]:::focus
  Q -->|no| N[Not routed]
```

</template>

</SdkLive>

<!--
SAY: "We've updated the existing Routines Autopilot sample for Teams group
chats and channel threads. In a shared conversation it acts only when you
@mention it, and reminders post back where you asked. It uses the preview
Routines API; we're showing source, not connecting to work data."

SAY (scenario): "Your release channel: someone types '@Routines, remind this
thread Friday at nine to confirm the rollback plan.' The reminder lands in
that thread, owned by that person. Everyone else's chatter in the channel
never reaches the agent, so no surprise replies and no extra model calls."

DEMO: LIVE, local. Click Run live. It runs this exact routing function over
six synthetic Teams activities (personal, group chat, channel; each with and
without an @mention) using the real microsoft-agents-activity types. Read
the pattern: personal always routes; group chat and channel route only with
the mention. About 2 s. No Teams connection and no work data.
Click Flow for the routing rule.

IF IT FAILS: read the error line aloud; it's the real local run.

SCENE: Side-by-side.

LIVE RUN, Dec 13 (sdk_live.py): personal routed with and without a
mention; groupChat and channel "not routed" without and "routed" with
@Routines; 2.3 s.

Live pass: the diagram moved from a click-switch into the panel's Flow tab;
Scenario was "Schedule reminders from Teams channel threads."; Benefit was
"Acts only when @mentioned; replies in place."

Polish pass: the PR number moved from the status badge to here:
foundry-samples #1234 (source link below). The diagram's "no" branch now
reads "Not routed", which is what `routes_to_routines` returns (False). What
happens next is the full sample's behaviour, per its README, not this
function: unmentioned group-chat messages get guidance; unmentioned channel
messages are ignored. Old branch label: "Chat: guidance / Channel: ignored".

Moved from screen (broadcast pass): the old title "Routines in group chats.",
the file label `snippets/routines_mention.py#route`, and the
`mentions_agent()` helper, which stays in the file above the region. The
region drops the earlier draft's missing-conversation guard for fit; message
activities from Teams always carry a conversation.

Moved from screen: "Adds Teams group chats and channel threads, with @mention
routing. Uses the preview Routines API. foundry-samples #1234." Old card:
"Updated sample · preview API. Routines Autopilot. Adds group chats and
channel threads."

#1234: update to the existing sample, merged Dec 11 07:57:56 PT. Per-person /
per-conversation ownership. Creation/status is not proof of delivery. No
Teams or work-account data on stream.
README: one active routine per person per conversation (a pending one-shot
counts as active); a channel holds one routine per member per thread. In
group chats and channels the bot acts only when @mentioned, and the mention is
removed before the model sees the text. Unmentioned group-chat messages get
guidance; unmentioned channel messages are ignored. Reminders post into the
same conversation.
The sample uses microsoft-agents-activity and pins azure-ai-projects 2.5.0;
its Routines calls are preview (`project_client.beta.routines`).

snippets/routines_mention.py condenses agent/activity_routing.py to the
routing decision, with synthetic Activity objects and no Teams connection.

Offline check, Dec 12 (microsoft-agents-activity 1.10.0; no network):
personal -> routed with or without a mention; groupChat and channel -> routed
only when the bot is @mentioned.
OPTIONAL: if you show the full sample, run it in a test tenant off
stream; never on work data.

Sources:
https://github.com/microsoft-foundry/foundry-samples/pull/1234
https://github.com/microsoft-foundry/foundry-samples/blob/ccdca55ace2625801e60eb3ecc9f699895aa6f19/samples/python/autopilot-agents/routines/README.md
https://github.com/microsoft-foundry/foundry-samples/blob/ccdca55ace2625801e60eb3ecc9f699895aa6f19/samples/python/autopilot-agents/routines/agent/activity_routing.py
-->

---
class: chapter
---

<div class="display">Bring your results<br>and questions.</div>
<p class="cta-url">aka.ms/foundryhandoff</p>

<!--
SAY: "Choose one task, define a passing result, and measure the full cost.
Bring that result and your questions to aka.ms/foundryhandoff."

SAY: read the URL aloud and hold this slide for at least 10 seconds.

SCENE: Standout or Side-by-side.

Moved from screen (broadcast pass): the takeaway "Choose one task. Define a
passing result. Measure the full cost." (now spoken) and the lede "Bring your
results and questions to aka.ms/foundryhandoff." The slide keeps one action;
the URL is 52 canvas px (57px at 1080p in Side-by-side, 78px in Standout).

08:58-09:00 close. The 08:45-08:58 Q&A segments (retention versus network
isolation, live Q&A) are not drafted in this deck; see the editorial brief.

After presenting, delete the hf-azure deployments (README, section 8).
-->
