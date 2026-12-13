import { defineMermaidSetup } from '@slidev/types'

// Diagrams render in a shadow root. CSS custom properties inherit into it, so
// these deck tokens make one SVG follow light and dark mode. Mermaid strips
// child combinators from themeCSS, so the selectors use descendants only.
// Mermaid 12 defaults to the "neo" look (drop shadows, gradient borders);
// "classic" keeps diagrams flat, as DESIGN.md requires. Labels sit at the
// 33px broadcast floor; line breaks are explicit, so wrapping stays wide.
// The focal node (class "focus") gets a heavier stroke as well as a tint.
// Edges are 3px; the end arrowhead scales 1.5x about its tip so it keeps
// Mermaid's default 4:1 head-to-stroke ratio without moving the tip.
export default defineMermaidSetup(() => ({
  theme: 'base',
  look: 'classic',
  fontFamily: "'IBM Plex Sans', 'Segoe UI', sans-serif",
  themeVariables: { fontSize: '33px' },
  flowchart: { curve: 'basis', padding: 14, nodeSpacing: 36, rankSpacing: 56, diagramPadding: 4, wrappingWidth: 640 },
  themeCSS: [
    '.node rect, .node polygon, .node circle, .node path { fill: var(--surface-raised); stroke: var(--accent); stroke-width: 1.5px; }',
    '.node.focus rect, .node.focus polygon { fill: var(--surface-hover); stroke: var(--accent-strong); stroke-width: 3px; }',
    '.nodeLabel, .nodeLabel p, .label text { color: var(--ink); fill: var(--ink); }',
    '.flowchart-link { stroke: var(--ink-soft); stroke-width: 3px; }',
    '.marker, .arrowheadPath { fill: var(--ink-soft); stroke: var(--ink-soft); }',
    'marker { overflow: visible; }',
    '[id$="flowchart-v2-pointEnd"] .arrowMarkerPath { transform: scale(1.5); transform-origin: 10px 5px; }',
    '.edgeLabel, .edgeLabel p, .edgeLabel span { color: var(--ink-soft); background-color: var(--surface-ground); }',
    '.edgeLabel rect, .labelBkg { fill: var(--surface-ground); background-color: var(--surface-ground); opacity: 1; }',
  ].join(' '),
}))
