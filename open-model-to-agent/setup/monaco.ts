import { defineMonacoSetup } from '@slidev/types'

// Broadcast frame: 33px code. The Skills diff renders inline: one column,
// removed text struck through, added text underlined (style.css).
export default defineMonacoSetup(() => ({
  editorOptions: {
    fontSize: 33,
    lineHeight: 44,
    fontFamily: "'IBM Plex Mono', 'Cascadia Code', monospace",
    tabSize: 4,
    renderLineHighlight: 'none',
    scrollbar: { vertical: 'hidden', horizontal: 'hidden', alwaysConsumeMouseWheel: false },
    padding: { top: 8, bottom: 8 },
    glyphMargin: false,
    folding: false,
    renderSideBySide: false,
    renderMarginRevertIcon: false,
    renderOverviewRuler: false,
    guides: { indentation: false },
  },
}))
