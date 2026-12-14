<script setup lang="ts">
import { createHighlighter } from 'shiki'
import { createJavaScriptRegexEngine } from 'shiki/engine/javascript'
import shikiSetup from '../setup/shiki'
import { computed, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue'

type Key = 'live' | 'backup'
type State = 'ready' | 'running' | 'done' | 'failed'
type HfEvent =
  | { kind: 'start'; name: string }
  | { kind: 'delta'; text: string }
  | { kind: 'done'; first_token_s: number; total_s: number; completion_tokens: number | null }
  | { kind: 'error'; message: string }

const props = defineProps<{ renderContext: string }>()
const OFFLINE = 'Adapter offline. Start snippets/hf_live.py (README, slide 12).'
const names: Record<Key, string> = { live: 'gemma-4-live', backup: 'handoff-dec14-gemma4' }
const deployment = ref<Key>('live')
const states = ref<Record<Key, string>>({ live: '…', backup: '…' })
const state = ref<State>('ready')
const reply = ref('')
const detail = ref('')
const meter = ref('')
const replyEl = ref<HTMLElement>()
let controller: AbortController | undefined
let timer: ReturnType<typeof setInterval> | undefined

const code = computed(() => `q = "Group words by first letter. Python code only."
stream = OpenAI().chat.completions.create(
    model="${names[deployment.value]}", stream=True,
    messages=[{"role": "user", "content": q}])`)
const fenced = computed(() => reply.value.match(/```\w*\n([\s\S]*?)```/)?.[1].trim())
const body = computed(() => state.value === 'done' && fenced.value ? fenced.value : reply.value.replace(/^```\w*\n?|\n?```\s*$/gm, '').trim())
const primary = computed(() => state.value === 'running' ? 'Stop' : state.value === 'ready' ? 'Call it live' : 'Call again')

let highlighterPromise: Promise<{ highlighter: Awaited<ReturnType<typeof createHighlighter>>; themes: { light: string; dark: string } }> | undefined
function highlighting() {
  highlighterPromise ??= (async () => {
    const { themes } = await shikiSetup({} as never) as { themes: { light: string; dark: string } }
    const highlighter = await createHighlighter({ themes: [themes.light, themes.dark], langs: ['python'], engine: createJavaScriptRegexEngine() })
    return { highlighter, themes }
  })()
  return highlighterPromise
}
const shiki = shallowRef<Awaited<ReturnType<typeof highlighting>>>()
const html = (text: string) => shiki.value?.highlighter.codeToHtml(text, { lang: 'python', themes: shiki.value.themes, defaultColor: false })
const codeHtml = computed(() => html(code.value))
const replyHtml = computed(() => state.value === 'done' ? html(body.value) : undefined)

async function check(key: Key) {
    try {
    const response = await fetch(`/api/hf/status?deployment=${key}`)
    const found: string = response.ok ? (await response.json()).state : 'Unknown'
    states.value[key] = found === 'Succeeded' ? 'Ready' : found
  } catch {
    states.value[key] = 'Unknown'
  }
}

function pick(key: Key) {
  if (state.value === 'running') return
  deployment.value = key
  if (props.renderContext === 'slide') check(key)
}

function show(event: HfEvent) {
  if (event.kind === 'start') detail.value = 'streaming'
  if (event.kind === 'delta') {
    reply.value += event.text
    requestAnimationFrame(() => replyEl.value?.scrollTo({ top: replyEl.value.scrollHeight }))
  }
  if (event.kind === 'done') {
    state.value = 'done'
    meter.value = `${event.first_token_s.toFixed(1)} s to first token · ${event.total_s.toFixed(1)} s total`
    detail.value = ''
    requestAnimationFrame(() => replyEl.value?.scrollTo({ top: 0 }))
  }
  if (event.kind === 'error') {
    state.value = 'failed'
    detail.value = event.message
  }
}

async function call() {
  if (state.value === 'running') {
    controller?.abort()
    state.value = 'failed'
    detail.value = 'Stopped.'
    return
  }
  if (props.renderContext !== 'slide') return
  controller = new AbortController()
  state.value = 'running'
  reply.value = ''
  meter.value = ''
  detail.value = 'calling'
  try {
    const response = await fetch(`/api/hf/chat?deployment=${deployment.value}`, { method: 'POST', headers: { 'X-Hf-Demo': '1' }, signal: controller.signal })
    if (response.status === 409) return show({ kind: 'error', message: 'A call is already running.' })
    if (!response.ok || !response.body) return show({ kind: 'error', message: OFFLINE })
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
    let pending = ''
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      pending += value
      const lines = pending.split('\n')
      pending = lines.pop() ?? ''
      for (const line of lines) if (line) show(JSON.parse(line))
    }
    if (state.value === 'running') show({ kind: 'error', message: 'The stream ended early.' })
  } catch {
    if (!controller?.signal.aborted) show({ kind: 'error', message: OFFLINE })
  } finally {
    controller = undefined
  }
}

onMounted(() => {
  highlighting().then(result => { shiki.value = result }, () => {})
  if (props.renderContext === 'slide') {
    const both = () => { check('live'); check('backup') }
    both()
    timer = setInterval(both, 5000)
  }
})
onBeforeUnmount(() => {
  controller?.abort()
  clearInterval(timer)
})
</script>

<template>
  <section class="freehand-live hf-live" :data-state="state" aria-label="Live call to an hf-azure deployment">
    <div class="freehand-panel hf-call">
      <div v-if="codeHtml" class="freehand-code" v-html="codeHtml" />
      <pre v-else class="freehand-code"><code>{{ code }}</code></pre>
    </div>

    <div class="freehand-panel">
      <div class="freehand-caption">
        <span>{{ state === 'done' && fenced ? 'Reply · its code' : 'Reply' }}</span>
        <span>{{ meter }}</span>
      </div>
      <div ref="replyEl" class="freehand-code hf-reply" tabindex="0" aria-live="polite">
        <div v-if="replyHtml" v-html="replyHtml" />
        <pre v-else><code>{{ body }}</code></pre>
      </div>
    </div>

    <div class="freehand-bar">
      <button type="button" class="freehand-primary" @click.stop="call">{{ primary }}</button>
      <div class="freehand-actions" role="group" aria-label="Deployment">
        <button
          v-for="key in (['live', 'backup'] as const)" :key="key" type="button"
          :aria-pressed="deployment === key" :title="names[key]" @click.stop="pick(key)"
        >{{ key }} · {{ states[key] }}</button>
      </div>
      <p v-if="state === 'running'" class="freehand-live-state" role="status">LIVE · {{ detail }}</p>
      <p v-else role="status" class="hf-detail" :class="{ 'freehand-error': state === 'failed' }">{{ detail }}</p>
    </div>
  </section>
</template>
