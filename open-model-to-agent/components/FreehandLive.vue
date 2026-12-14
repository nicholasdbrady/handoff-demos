<script setup lang="ts">
import { ShikiMagicMove } from '@shikijs/magic-move/vue'
import { annotate } from '@slidev/rough-notation'
import '@shikijs/magic-move/style.css'
import { createHighlighter } from 'shiki'
import { createJavaScriptRegexEngine } from 'shiki/engine/javascript'
import shikiSetup from '../setup/shiki'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, shallowRef, watch } from 'vue'

type State = 'ready' | 'running' | 'passed' | 'failed' | 'stopped'
type Answer = { total_cents: number | null; evidence: string[] }
type DemoEvent =
  | { kind: 'status' | 'observation' | 'error'; message: string }
  | { kind: 'action'; command: string }
  | { kind: 'turn'; turn: number; tokens: number }
  | { kind: 'result'; passed: boolean; message: string; answer?: Answer }

const MAX_TURNS = 8
const OFFLINE = 'Runner offline. Start snippets/freehand_live.py (README, slide 11), then run again.'
// invoices.csv is 567,849 characters: about 140k tokens at the meter's chars / 4.
const FILE_TOKENS = '≈ 140k'
const alternatives = [`Paste all 18,005 invoices into the prompt · ${FILE_TOKENS} tokens`, 'Write a tool for every step: filter, void, correct, sum']

const state = ref<State>('ready')
const detail = ref('')
const trace = ref<{ command: string; observation: string }[]>([])
const selected = ref(0)
const pinned = ref(false)
const turn = ref(0)
const tokens = ref(0)
const answer = ref<Answer>()
let controller: AbortController | undefined

function parse(command: string) {
  const lines = command.split('\n')
  const fence = lines[0].match(/<<-?\s*['"]?(\w+)['"]?/)
  const end = fence ? lines.findIndex((line, i) => i > 0 && line.trim() === fence[1]) : -1
  const body = end > 1 ? lines.slice(1, end).join('\n') : command
  const file = lines[0].match(/^cat\s*>\s*(\S+)/)?.[1]
  const verb = (file ?? lines[0].trim().split(/\s+/)[0] ?? '').slice(0, 10)
  const lang = /python|\.py\b/.test(lines[0]) && end > 1 ? 'python' : 'bash'
  return { body, verb, lang, lines: body.split('\n').length, script: end > 1 || lines.length > 1 }
}

const views = computed(() => trace.value.map(entry => ({ ...entry, ...parse(entry.command) })))
const view = computed(() => views.value[selected.value])
const caption = computed(() => {
  if (!view.value) return 'The task'
  return view.value.script ? `The script it wrote · ${view.value.lines} lines` : 'The command it ran'
})
const observation = computed(() => view.value?.observation.split('\n').find(Boolean) || (state.value === 'running' ? 'Running in the offline sandbox…' : ''))
const dollars = (cents: number) => (cents / 100).toLocaleString('en-US', { style: 'currency', currency: 'USD' })
const primary = computed(() => state.value === 'running' ? 'Stop' : state.value === 'ready' ? 'Run live' : 'Run again')

const props = defineProps<{ clicks: number; renderContext: string; goToClick: (click: number) => void }>()
const isMain = computed(() => props.renderContext === 'slide')
const struck = computed(() => props.clicks >= 1)

// Same engine (JavaScript regex) and themes as the deck's own code blocks.
let highlighterPromise: Promise<{ highlighter: Awaited<ReturnType<typeof createHighlighter>>; themes: { light: string; dark: string } }> | undefined
function highlighting() {
  highlighterPromise ??= (async () => {
    const { themes } = await shikiSetup({} as never) as { themes: { light: string; dark: string } }
    const highlighter = await createHighlighter({ themes: [themes.light, themes.dark], langs: ['python', 'bash'], engine: createJavaScriptRegexEngine() })
    return { highlighter, themes }
  })()
  return highlighterPromise
}

// Magic Move morphs each shell action into the next (DESIGN.md: code steps <= 0.8 s).
const MAGIC_MOVE = { duration: 800, lineNumbers: false, enhanceMatching: true }
const shiki = shallowRef<Awaited<ReturnType<typeof highlighting>>>()
const dark = ref(false)
let observer: MutationObserver | undefined
onMounted(() => {
  const root = document.documentElement
  dark.value = root.classList.contains('dark')
  observer = new MutationObserver(() => { dark.value = root.classList.contains('dark') })
  observer.observe(root, { attributes: true, attributeFilter: ['class'] })
  highlighting().then(result => { shiki.value = result }, () => { shiki.value = undefined })
})
const theme = computed(() => shiki.value && (dark.value ? shiki.value.themes.dark : shiki.value.themes.light))

// Slidev's v-mark engine, drawn once when a verified total appears.
const totalEl = ref<HTMLElement>()
let mark: ReturnType<typeof annotate> | undefined
function unmark() {
  mark?.remove()
  mark = undefined
}
watch(() => state.value === 'passed' && answer.value?.total_cents != null, async (show) => {
  unmark()
  if (!show) return
  await nextTick()
  if (!totalEl.value) return
  mark = annotate(totalEl.value, { type: 'underline', class: 'freehand-mark', strokeWidth: 4, padding: 6, animationDuration: 800 })
  mark.show()
})

watch(() => props.clicks, (clicks, previous) => {
  if (!isMain.value) return
  if (clicks === 2 && previous < 2 && state.value === 'ready') run()
  if (clicks === 3 && previous < 3) {
    pinned.value = false
    settle()
    if (views.value.length) pinned.value = true
  }
})

function press() {
  if (state.value === 'running') return stop()
  // The button drives the same click beats as the clicker: strike (1), run (2), script (3).
  if (state.value === 'ready' && props.clicks < 2) {
    props.goToClick(2)
    return
  }
  if (isMain.value) run()
}

function pick(index: number) {
  selected.value = index
  pinned.value = true
}

function settle() {
  if (pinned.value || !views.value.length) return
  selected.value = views.value.reduce((best, item, i) => item.body.length > views.value[best].body.length ? i : best, 0)
}

function show(event: DemoEvent) {
  switch (event.kind) {
    case 'status':
      detail.value = event.message
      break
    case 'action':
      trace.value.push({ command: event.command, observation: '' })
      if (!pinned.value) selected.value = trace.value.length - 1
      detail.value = 'Running in the offline sandbox'
      break
    case 'observation': {
      const last = trace.value.at(-1)
      if (last) last.observation = event.message
      detail.value = 'Model chooses the next action'
      break
    }
    case 'turn':
      turn.value = event.turn
      tokens.value = event.tokens
      break
    case 'result':
      state.value = event.passed ? 'passed' : 'failed'
      answer.value = event.answer
      detail.value = event.message
      settle()
      if (isMain.value && props.clicks === 2) props.goToClick(3)
      break
    case 'error':
      state.value = 'failed'
      detail.value = event.message
      settle()
      break
  }
}

function stop() {
  controller?.abort()
  state.value = 'stopped'
  detail.value = 'Stopped. The runner removes its sandbox.'
  settle()
}

async function run() {
  if (state.value === 'running') return
  controller = new AbortController()
  state.value = 'running'
  detail.value = 'Connecting to the Python runner'
  trace.value = []
  selected.value = 0
  pinned.value = false
  turn.value = 0
  tokens.value = 0
  answer.value = undefined
  try {
    const response = await fetch('/api/freehand/run', {
      method: 'POST',
      headers: { 'X-Freehand-Demo': '1' },
      signal: controller.signal,
    })
    if (response.status === 409) {
      show({ kind: 'error', message: 'A run is already active. Run again when it ends.' })
      return
    }
    if (!response.ok || !response.body || !response.headers.get('content-type')?.includes('application/x-ndjson')) {
      show({ kind: 'error', message: OFFLINE })
      return
    }
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
    let pending = ''
    try {
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        pending += value
        const lines = pending.split('\n')
        pending = lines.pop() ?? ''
        for (const line of lines) {
          if (line) show(JSON.parse(line))
        }
      }
    } finally {
      reader.releaseLock()
    }
    if (state.value === 'running')
      show({ kind: 'error', message: 'The stream ended without a verified result.' })
  } catch {
    if (!controller?.signal.aborted)
      show({ kind: 'error', message: OFFLINE })
  } finally {
    controller = undefined
  }
}

onBeforeUnmount(() => {
  controller?.abort()
  observer?.disconnect()
  unmark()
})
</script>

<template>
  <section class="freehand-live" :data-state="state" aria-label="Live Freehand-inspired Python demo">
    <div class="freehand-tool">
      <code class="freehand-signature"><b>bash</b>(command, timeout_s)</code>
      <div v-if="views.length" class="freehand-actions" role="group" aria-label="Shell actions">
        <button
          v-for="(item, index) in views" :key="index" type="button"
          :aria-pressed="index === selected" :title="item.command"
          @click.stop="pick(index)"
        >{{ views.length <= 3 ? `${index + 1} ${item.verb}` : index + 1 }}</button>
      </div>
      <span v-else class="freehand-note">is the only tool</span>
    </div>

    <div class="freehand-panel">
      <div class="freehand-caption"><span>{{ caption }}</span><span>Synthetic data</span></div>
      <div v-if="!view" class="freehand-task">
        <p class="freehand-question">What do we owe Northwind?</p>
        <p>18,005 invoices. Skip voided ones; the latest correction wins.</p>
        <p class="freehand-instead">Instead of:</p>
        <ul class="freehand-ghost">
          <li v-for="item in alternatives" :key="item" :class="{ 'freehand-struck': struck }">{{ item }}</li>
        </ul>
      </div>
      <template v-else>
        <div v-if="shiki && theme" class="freehand-code" tabindex="0" :aria-label="caption">
          <ShikiMagicMove :key="theme" :highlighter="shiki.highlighter" :lang="view.lang" :theme="theme" :code="view.body" :options="MAGIC_MOVE" />
        </div>
        <pre v-else class="freehand-code" tabindex="0" :aria-label="caption"><code>{{ view.body }}</code></pre>
        <div class="freehand-foot">
          <pre class="freehand-observation" :aria-label="'Shell output'">{{ observation }}</pre>
          <span class="freehand-meter">{{ turn }} {{ turn === 1 ? 'turn' : 'turns' }} · {{ tokens.toLocaleString('en-US') }} tokens, not {{ FILE_TOKENS }}</span>
        </div>
      </template>
    </div>

    <div class="freehand-bar">
      <button type="button" class="freehand-primary" @click.stop="press">{{ primary }}</button>
      <p v-if="state === 'running'" class="freehand-live-state" role="status">LIVE · turn {{ Math.max(turn, 1) }} of {{ MAX_TURNS }} · {{ detail }}</p>
      <div v-else-if="state === 'passed' && answer?.total_cents != null" class="freehand-answer" role="status">
        <strong ref="totalEl" class="freehand-total">{{ dollars(answer.total_cents) }}</strong>
        <span class="freehand-verified">Verified</span>
        <span v-for="row in answer.evidence" :key="row" class="freehand-chip">{{ row }}</span>
      </div>
      <p v-else-if="state === 'failed' && answer?.total_cents != null" role="status">
        Model answered {{ dollars(answer.total_cents) }} · {{ detail }}
      </p>
      <p v-else role="status" :class="{ 'freehand-error': state === 'failed' }">{{ detail }}</p>
    </div>
  </section>
</template>

