# Source and asset notices

The Decisions and Copilot harness demo code was imported from the private
`nbrady_microsoft/agent-factory` project. The source root did not contain a
code license. The rights holder explicitly authorized public redistribution of
these imported demos under MIT and specified **Nick Brady** as the copyright
holder on 4 November 2026.

This authorization covers the imported demo source, not third-party dependencies
or artwork. The repository MIT license must not be interpreted as relicensing
those materials.

## Import provenance

- Decisions: frozen export prepared from the `decisions-api-and-agent-obo-demos`
  source at `1c92a83` plus its local authentication fixes. Export commit:
  `1a473293666b428fce89f178e6e0241c01188501`; original `demos/` tree:
  `5c1b2dea13973d26deaada990e374d06b285689e`.
  The imported copy has local environment-loading and portable onboarding fixes.
- Copilot harness: allowlisted files from `demos/copilot-harness-livestream`
  in the `copilot-harness-livestream-deck` working tree. Adapted for standalone
  use without the source repository's `lib`, hosted runner, or Fusion backend.
  Original recordings were excluded and replaced with labeled synthetic fixtures.
- Source Git histories, credentials, deployment state, and runtime records were
  not imported.
- Open model to working agent (Dec 14, 2026): new draft deck written in this
  repository. Its code slides quote short, attributed excerpts from
  [huggingface/hf-azure](https://github.com/huggingface/hf-azure),
  [microsoft/agent-framework](https://github.com/microsoft/agent-framework)
  (Python commit `70243ae1fd36da432cd62a6885abfabeb4cac40b`, .NET commit
  `334885d2aa6cd94f3ab546df1edcd072417a5908`), and
  [Azure/azure-sdk-for-python](https://github.com/Azure/azure-sdk-for-python)
  (`azure-ai-projects_2.12.0`). Each is MIT licensed by its own copyright
  holder; the excerpts retain those terms. No recordings, captures, or
  deployment output are included.
- Foundry weekly brief (Nov 9, 2026): created in this repository. The archived
  replays retain measured results, with deployment identifiers and local paths
  redacted; raw hosted log streams are not included.
- The Handoff: vision, browser automation, and speech (Dec 7, 2026): created in
  this repository. Its bundled captures are authentic runs on synthetic inputs:
  the fictional "Lumen & Pine" storefront with dummy customer details, and an
  original fictional script dedicated to CC0-1.0 and read by stock local TTS
  with no voice cloning. Browser Live View recordings are cropped to page
  content; receipts are redacted to model and deployment aliases. The private
  runtime source, credentials, audio fixtures, raw logs and UI test screenshots
  are not included.

## Artwork and dependencies

- Decisions catalog photographs retain their
  [Unsplash source and license notice](decisions/demos/livestream-updates/public/catalog/CREDITS.md).
- Synthetic [mug fixtures](decisions/demos/livestream-updates/public/decision-images/README.md)
  and [packing fixtures](decisions/demos/livestream-updates/public/packing/README.md)
  retain generation provenance. They are teaching illustrations, not real
  customer evidence or evaluation datasets.
- The slide-3 harness Orbit diagram is original artwork made for this deck by
  the repository owner. The README SVG is
  original code-native artwork for this repository. Campaign avatar/title art
  and corporate logos were not imported.
- Dependencies retain their own licenses. Package installation does not grant
  rights to Microsoft brands or imply endorsement.
- Weekly brief recap artwork is attributed in its
  [icon source list](weekly-brief/2026-11-06/public/recap-icons/SOURCES.md).
  Third-party marks are not covered by the repository's MIT license.
- The decks self-host IBM Plex Sans and IBM Plex Mono through Fontsource
  packages. These fonts retain their SIL Open Font License 1.1; the license
  files ship with `@fontsource-variable/ibm-plex-sans` and
  `@fontsource/ibm-plex-mono`. They are not relicensed under this repository's MIT
  license.
