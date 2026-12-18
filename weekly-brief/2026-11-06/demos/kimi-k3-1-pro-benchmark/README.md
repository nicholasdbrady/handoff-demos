# Kimi K3.1 Pro: large-code, image, and multi-hop benchmark

A standalone multimodal benchmark setup for Kimi K3.1 Pro. It is not part of
the weekly deck; the deck keeps only the three.js sculpture comparison. Use this
folder to replay the captured results or to rerun the benchmark against your own
deployment. It is a **bespoke functional benchmark**, not a standard leaderboard
result.
Three independent seeded trials each send **373,132 service-reported input
tokens**: a complete public Azure AI Projects model source file, its changelog
and license, distributed planted records, and a routing-policy image.

The model must read the image, choose a route, follow three links across the
large corpus, exclude stale epochs, compute a checksum, and find real SDK type
facts. It returns 11 fields, automatically graded for exact values and types.
Every route has a valid text chain, so the corpus cannot reveal which route
the image selects. The source code is real; planted routing records are
explicitly fictional.

## Results captured November 9, 2026

All three attempted trials are included in the denominator. No retries, tools,
code execution, answer repair, baseline model, or replay fallback were used.

| Trial | Exact answers | Input tokens | Output tokens | Reasoning within output | Total tokens | Time | Uncached cost estimate |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 11/11 | 373,132 | 740 | 647 | 373,872 | 37.273 s | $0.866714 |
| 2 | 11/11 | 373,132 | 547 | 454 | 373,679 | 26.563 s | $0.864494 |
| 3 | 11/11 | 373,132 | 775 | 682 | 373,907 | 24.967 s | $0.867116 |

**Trial pass rate: 3/3 (100%). Item pass rate: 33/33.**
Median latency: **26.563 seconds**. Total conservative uncached estimate:
**$2.598324**. Reasoning effort was `high`; the completion allowance was 4,096
tokens. Reasoning tokens are included in output, not added to total.

Each input contains 1,595,059 characters. The independent `cl100k_base` estimate
is 378,911 tokens, but that is **not Kimi's tokenizer**. The reported size comes
from the live response's token usage. Fixtures occur near the early, middle, and late sections of the corpus;
consult each provenance file for exact character offsets.
All code is present once; there is no repeated padding to inflate the size.

A three-trial success is not evidence of universal reliability, a model
ranking, or one-million-token performance. The common code corpus is shared,
while the seeds, tickets, routing image, epochs, values, and expected joins
change. This tests long-input use, visual policy reading, and deterministic
multi-hop answers, not code synthesis or execution.

## Rerun in a disposable copy

The committed files are the November 9 capture. Do not rerun in this checkout:
`build_corpus.py` rewrites the input SVGs and provenance, `run.py --record`
rewrites the trial files, and `build_report.py` rewrites
`recorded-results.json`, `manifest.json`, and `benchmark.html`. Every script
resolves its paths from its own location, so a copy keeps all outputs in the
copy. To replay the capture without Azure, see the next section.

Prerequisites: Python 3.12+, uv, a public `Azure/azure-sdk-for-python` clone,
Azure CLI login, and Entra inference access to a Kimi K3.1 Pro deployment with
quota for at least 374K input tokens per request. A full rerun makes three paid
long-context calls; the November 9 calls cost about $2.60 uncached. ImageMagick
is needed only if you rebuild the input PNGs.

From `weekly-brief/2026-11-06`, create the copy. It needs the benchmark source,
its public assets, and the sculpture demo's shared Foundry client. The
commands create a new directory for each rerun and do not copy `.env` files:

```powershell
$run = Join-Path $env:TEMP ("kimi-benchmark-rerun-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory "$run\demos\kimi-k3-1-pro", "$run\demos\kimi-k3-1-pro-benchmark", "$run\public\demos" -Force -ErrorAction Stop | Out-Null
Copy-Item demos\kimi-k3-1-pro\run.py "$run\demos\kimi-k3-1-pro" -ErrorAction Stop
Copy-Item demos\kimi-k3-1-pro-benchmark\*.py, demos\kimi-k3-1-pro-benchmark\visual-template.html "$run\demos\kimi-k3-1-pro-benchmark" -ErrorAction Stop
Copy-Item public\demos\kimi-k3-1-pro-benchmark "$run\public\demos" -Recurse -ErrorAction Stop
Set-Location -LiteralPath $run -ErrorAction Stop
```

Keep `$run` in the same shell and use it for every command below. Put the configuration in
`$run\demos\kimi-k3-1-pro-benchmark\.env` or export it in the shell:

```dotenv
KIMI_ENDPOINT=https://YOUR-RESOURCE.cognitiveservices.azure.com/openai/v1/
KIMI_DEPLOYMENT=kimi-k3-1-pro
KIMI_AUTH=cli
```

Omit `KIMI_AUTH=cli` to use `DefaultAzureCredential`. No keys are needed.
Exported values take precedence. Credentials stay server-side; the visual
contains none. If the scripts' inline dependencies are already installed,
replace `uv run` with `python`. Offline corpus building also requires a cached
`cl100k_base` tokenizer.

1. Rebuild the corpora from the captured public commit (no model call):

   ```powershell
   $commit = (Get-Content "$run\public\demos\kimi-k3-1-pro-benchmark\provenance-1.json" -Raw | ConvertFrom-Json).source_commit
   uv run "$run\demos\kimi-k3-1-pro-benchmark\build_corpus.py" --source .\azure-sdk-for-python --commit $commit --trials 3
   uv run "$run\demos\kimi-k3-1-pro-benchmark\test_benchmark.py"
   ```

   Replace `.\azure-sdk-for-python` with your clone. The builder reads
   tracked committed source, not local drafts; omitting `--commit` selects the
   clone's current HEAD. It writes the large corpora and oracles beside the
   scripts. Each SVG carries an explicit fictional-data label.

2. Optional: render the SVG inputs to PNG. The PNGs used on November 9 are
   already present, and rasterizer font fallback can differ by machine:

   ```powershell
   1..3 | ForEach-Object { magick "$run\public\demos\kimi-k3-1-pro-benchmark\input-$_.svg" "$run\public\demos\kimi-k3-1-pro-benchmark\input-$_.png" }
   ```

3. Run the three paid trials, then build the report:

   ```powershell
   1..3 | ForEach-Object { uv run "$run\demos\kimi-k3-1-pro-benchmark\run.py" --json --trial $_ --effort high --max-tokens 4096 --record "$run\public\demos\kimi-k3-1-pro-benchmark\trial-$_.json" }
   uv run "$run\demos\kimi-k3-1-pro-benchmark\build_report.py"
   ```

One JSON object is printed for each real call. The process exits nonzero for
API error, incomplete output, any grading failure, or fewer than 200K measured
input tokens. The default timeout is 180 seconds. There is no automatic retry.
uv uses inline dependency metadata. Approved feed fallback:
`https://packagefeedproxy.microsoft.io/pypi/simple`.

Keep new results separate from the November 9 capture. The report builder embeds
the original capture's environment, pricing, and source notes; review those
fixed details before presenting a new run.

## Show the captured benchmark without Azure access

Serve the weekly `public` directory:

```powershell
uv run python -m http.server 8794 --bind 127.0.0.1 --directory public
```

Open `/demos/kimi-k3-1-pro-benchmark/benchmark.html`. It is a self-contained
authored visual with inline data, an embedded input image, and embedded
licensed fonts. It makes no fetch or inference calls. It was designed to run in
a unique-origin `sandbox="allow-scripts"` iframe without `allow-same-origin`,
and it also opens directly in a browser. The document's CSP blocks network calls
and forms.

The overview uses navy/cobalt, IBM Plex, and labels at least 24px. Expand the
prompt/grading and usage/model-status sections for the full evidence.
The image-policy table is an authored transcription for projector legibility,
not a model response. The unmodified actual input image is in its own
expandable section. Essential text and all three evidence controls fit within
1280 x 620; the layout originally reserved the bottom 80px of a 1280 x 720 slide for a toolbar;
mobile and expanded evidence scroll vertically. `overview.png` and
`browser-validation.json` preserve the observed browser checks.
The single font family is intentional; 52px headings, 30px result text,
24px labels, and bold weights provide the hierarchy without shrinking labels.

## Grading and reproducibility

The exact output keys are:
`route`, `ticket`, `epoch`, `change_id`, `shard`, `release`, `checksum`,
`snapshot_field`, `snapshot_optional`, `soundscape_type`, and
`first_release_heading`. JSON types matter: `true` does not equal integer `1`;
extra keys fail the trial. The checksum is `(17*x + 31*y + z) % 997`.

The builder parses the full committed `_models.py` with Python AST and the
changelog with a level-two-heading parser. It derives the source facts instead
of accepting model assertions. The fictional fixture oracle is deterministic
from each seed. Three valid routes and stale versions are deliberately
included, with their joins separated across the source corpus.

The recorded results include the raw answer, expected answer, individual
field flags, actual token usage, latency, uncached cost inputs, prompt, seed,
source URLs, source SHA, fixture offsets, and corpus hashes. Failed calls are
not omitted by the report builder. The cost calculation is an estimate, not a
billing receipt; caching and agreement pricing may reduce or change the bill.

## Model and resource evidence

Primary sources retrieved **Nov 9, 2026**:

- [Nov 5 Microsoft announcement](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/moonshot-ai%E2%80%99s-kimi-k3-1-pro-comes-to-microsoft-foundry/4570292):
  text and image understanding, up to one million context tokens, $2.30/M input,
  $0.23/M cached input, and $11.50/M output.
- [Current catalog](https://ai.azure.com/catalog/models/Kimi-K3.1-Pro):
  **Generally available (GA)**; text/image input; 1048.576k context.
- [Learn retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule#foundry-models-sold-by-azure):
  `Kimi-K3.1-Pro | 2026-11-04 | GA | 2027-11-04`.

The supplied weekly draft said preview. We have not established a historical
lifecycle label by the **Nov 6, 12:01 PST** reporting cutoff. Preserve the dates
instead of treating the current GA label as historical proof.
The deployment model is `Kimi-K3.1-Pro`; the service response calls itself
`Kimi-K3.1`. Both are retained.

No new benchmark Azure resources were created. The earlier tagged
`example-kimi-account` Foundry resource in `example-kimi-resource-group`, East US,
was reused. Its `kimi-k3-1-pro` Global Standard deployment was increased from
100 to **1,000 capacity units (1M TPM)** to admit these long requests.
Only this session-created resource was changed. No marketplace terms,
provisioned commitment, extra RBAC, or existing unrelated resource was touched.

Leave it available until the show ends. Cleanup remains the earlier demo's
scoped resource-group cleanup, after the presenter is finished.
