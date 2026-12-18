import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { defineConfig, searchForWorkspaceRoot, type Plugin } from 'vite'

// Slidev can import one snippet file into a code block, but {monaco-diff}
// needs its two sides inline. The slide shows a focused excerpt; fail fast if
// any shown line drifts from the checked files in snippets/ (same lines, same
// order, indentation ignored).
function skillsDiffGuard(): Plugin {
  const read = (file: string) =>
    readFileSync(new URL(file, import.meta.url), 'utf8').replace(/\r\n/g, '\n').trimEnd()
  const isExcerpt = (shown: string, file: string) => {
    const want = shown.split('\n').map(l => l.trim()).filter(Boolean)
    const have = file.split('\n').map(l => l.trim())
    let at = 0
    for (const line of want) {
      at = have.indexOf(line, at)
      if (at < 0)
        return false
      at++
    }
    return want.length > 0
  }
  return {
    name: 'handoff:skills-diff-guard',
    buildStart() {
      const block = read('./slides.md').match(/^```python \{monaco-diff\}[^\n]*\n([\s\S]*?)^```$/m)
      if (!block)
        return this.error('slides.md: the Skills {monaco-diff} block is missing.')
      const [before = '', after = ''] = block[1].split(/^~~~\n/m)
      const sides: Array<[string, string]> = [['skills_beta.py', before], ['skills.py', after]]
      for (const [file, shown] of sides) {
        if (!isExcerpt(shown, read(`./snippets/${file}`)))
          this.error(`slides.md: the Skills diff shows a line that is not in snippets/${file}, in order.`)
      }
    },
  }
}

export default defineConfig({
  plugins: [skillsDiffGuard()],
  server: {
    host: '127.0.0.1',
    strictPort: true,
    proxy: {
      '/api/freehand/run': 'http://127.0.0.1:3141',
      '/api/hf': 'http://127.0.0.1:3142',
      '/api/sdk': 'http://127.0.0.1:3143',
    },
    fs: {
      allow: [
        searchForWorkspaceRoot(process.cwd()),
        fileURLToPath(new URL('../shared', import.meta.url)),
      ],
    },
  },
})
