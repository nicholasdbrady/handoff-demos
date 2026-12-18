# Foundry Local: small coding task on this laptop

Slide 4 shows one captured run. Nothing here is rerun during the show.

- Route: direct HTTP request to the existing Foundry Local service at `http://127.0.0.1:55696/v1/chat/completions`. It is not a GitHub Copilot app chat.
- Model: `qwen2.5-7b-instruct-vitis-npu:2` (cached NPU variant), on an AMD Ryzen AI 7 PRO 350 with AMD NPU.
- Runtime: Foundry Local CLI 0.13.0, SDK and runtime 2.3.0 (`runtime.json`).
- Captured Nov 10 03:17 UTC (Nov 09 PST), first generation after model load. One request: 16.002 s, 117 prompt and 46 completion tokens. This is one measurement, not a speed comparison.
- The model wrapped its answer in a Markdown `javascript` fence, although the prompt asked for no Markdown. `verify.mjs` removes only that fence. The code is not changed (`codeChanged: false`, `followedNoMarkdownInstruction: false`).
- `verify.mjs` runs the function in a restricted `node:vm` context against six fixed cases. All six pass (`test-results.json`).
- This run does not test the shared model cache, performance changes, or the Qwen3.8-27B walkthrough setup.
- Copilot app route (Nov 09): the same provider rejected the app's request before generation. It asked for 47,406 tokens (45,358 input + 2,048 output); this model allows 32,768. Use this capture, not a live app chat, on stage. Evidence: `copilot-app-route.json` (provider error from app session `0106aab4`, Nov 10 03:20 UTC).

Files: `request.json` (exact prompt and settings), `copilot-app-route.json` (app-route error), `response.json` (unaltered service response), `capture.json` (time and route), `generated.js`, `test-results.json`, `runtime.json`, `verify.mjs`.

Rerun the verifier offline:

```powershell
node verify.mjs
```
