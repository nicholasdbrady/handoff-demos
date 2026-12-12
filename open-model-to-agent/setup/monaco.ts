import { defineMonacoSetup } from '@slidev/types'

export default defineMonacoSetup(() => ({
  editorOptions: {
    fontSize: 16,
    lineHeight: 20,
    fontFamily: "'IBM Plex Mono', 'Cascadia Code', monospace",
    tabSize: 4,
    renderLineHighlight: 'none',
    scrollbar: { vertical: 'hidden', horizontal: 'hidden', alwaysConsumeMouseWheel: false },
  },
}))
