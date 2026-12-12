import { defineMermaidSetup } from '@slidev/types'

// Diagrams render in a shadow root. CSS custom properties inherit into it, so
// these deck tokens make one SVG follow light and dark mode. Mermaid strips
// child combinators from themeCSS, so the selectors use descendants only.
// Mermaid 12 defaults to the "neo" look (drop shadows, gradient borders);
// "classic" keeps diagrams flat, as DESIGN.md requires.
export default defineMermaidSetup(() => ({
  theme: 'base',
  look: 'classic',
  fontFamily: "'IBM Plex Sans', 'Segoe UI', sans-serif",
  themeVariables: { fontSize: '17px' },
  flowchart: { curve: 'basis', padding: 10, nodeSpacing: 22, rankSpacing: 26, diagramPadding: 4, wrappingWidth: 240 },
  themeCSS: [
    '.node rect, .node polygon, .node circle, .node path { fill: var(--surface-raised); stroke: var(--accent); stroke-width: 1.5px; }',
    '.node.focus rect, .node.focus polygon { fill: var(--surface-hover); stroke: var(--accent-strong); }',
    '.nodeLabel, .nodeLabel p, .label text { color: var(--ink); fill: var(--ink); }',
    '.flowchart-link { stroke: var(--ink-soft); stroke-width: 1.5px; }',
    '.marker, .arrowheadPath { fill: var(--ink-soft); stroke: var(--ink-soft); }',
    '.edgeLabel, .edgeLabel p, .edgeLabel span { color: var(--ink-soft); background-color: var(--surface-ground); }',
    '.edgeLabel rect, .labelBkg { fill: var(--surface-ground); background-color: var(--surface-ground); opacity: 1; }',
  ].join(' '),
}))
