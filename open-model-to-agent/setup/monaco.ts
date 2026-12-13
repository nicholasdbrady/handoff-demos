import { defineMonacoSetup } from '@slidev/types'

// Broadcast frame: 33px code. The Skills diff renders inline: one column,
// removed text struck through, added text underlined (style.css).
export default defineMonacoSetup((monaco) => {
  // Slidev locks slide shortcuts while a Monaco editor has focus, so a click
  // or Tab into the read-only diff stranded next/back. Read-only editors hand
  // focus back to the slide after Slidev's focus handler runs; its blur
  // handler then releases the lock. Editable editors keep focus.
  monaco.editor.onDidCreateEditor((editor) => {
    editor.onDidFocusEditorWidget(() => {
      if (editor.getOption(monaco.editor.EditorOption.readOnly))
        queueMicrotask(() => (document.activeElement as HTMLElement | null)?.blur())
    })
  })

  return {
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
  }
})
