import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { defineConfig, searchForWorkspaceRoot, type Plugin } from 'vite'

// Slidev can import one snippet file into a code block, but {monaco-diff}
// needs its two sides inline. Fail fast if that inline copy drifts from the
// checked files in snippets/.
function skillsDiffGuard(): Plugin {
  const read = (file: string) =>
    readFileSync(new URL(file, import.meta.url), 'utf8').replace(/\r\n/g, '\n').trimEnd()
  return {
    name: 'handoff:skills-diff-guard',
    buildStart() {
      const block = read('./slides.md').match(/^```python \{monaco-diff\}[^\n]*\n([\s\S]*?)^```$/m)
      if (!block)
        return this.error('slides.md: the Skills {monaco-diff} block is missing.')
      const [before = '', after = ''] = block[1].split(/^~~~\n/m)
      const sides: Array<[string, string]> = [['skills_beta.py', before], ['skills.py', after]]
      for (const [file, shown] of sides) {
        if (shown.trimEnd() !== read(`./snippets/${file}`))
          this.error(`slides.md: the Skills diff no longer matches snippets/${file}. Copy the file into the block.`)
      }
    },
  }
}

export default defineConfig({
  plugins: [skillsDiffGuard()],
  server: {
    host: '127.0.0.1',
    strictPort: true,
    fs: {
      allow: [
        searchForWorkspaceRoot(process.cwd()),
        fileURLToPath(new URL('../shared', import.meta.url)),
      ],
    },
  },
})
