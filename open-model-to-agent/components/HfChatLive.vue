<script setup lang="ts">
import { createHighlighter } from 'shiki'
import { createJavaScriptRegexEngine } from 'shiki/engine/javascript'
import shikiSetup from '../setup/shiki'
import { computed, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue'

type Key = 'live' | 'backup'
type State = 'ready' | 'running' | 'done' | 'failed' | 'stopped'
type DeploymentState = 'Checking' | 'Ready' | 'Provisioning' | 'Not deployed' | 'Not set' | 'Failed' | 'Status unavailable'
type HfEvent =
  | { kind: 'start'; name: string }
  | { kind: 'delta'; text: string }
  | { kind: 'done'; first_token_s: number; total_s: number }
  | { kind: 'error'; message: string }

const props = defineProps<{ renderContext: string }>()
const OFFLINE = 'Adapter offline. Start snippets/hf_live.py (README, slide 12).'
// The adapter owns the deployment names (HF_LIVE_DEPLOYMENT, HF_BACKUP_DEPLOYMENT in .env).
const names = ref<Record<Key, string>>({ live: 'gemma-4-live', backup: '' })
const prompt = 'JSON: service, status, impact, action, evidence. Newest wins; flag conflicts; do not guess. Checkout recovering; search 12m -> 4m; payment duplicates.'
const deployment = ref<Key>('live')
const states = ref<Record<Key, DeploymentState>>({ live: 'Checking', backup: 'Checking' })
const state = ref<State>('ready')
const activeTab = ref<'code' | 'response'>('code')
const reply = ref('')
const detail = ref('')
const meter = ref('')
const replyEl = ref<HTMLElement>()
let controller: AbortController | undefined
let timer: ReturnType<typeof setInterval> | undefined

const code = computed(() => `from openai import OpenAI
prompt = ${JSON.stringify(prompt)}
for c in OpenAI().chat.completions.create(
    model="${names.value[deployment.value]}", messages=[{"role":"user","content":prompt}],
    max_completion_tokens=300, stream=True):
    print(c.choices[0].delta.content or "", end="")`)
const fenced = computed(() => reply.value.match(/```\w*\n([\s\S]*?)```/)?.[1].trim())
const body = computed(() => state.value === 'done' && fenced.value ? fenced.value : reply.value.replace(/^```\w*\n?|\n?```\s*$/gm, '').trim())
const selectedState = computed(() => states.value[deployment.value])
const canCall = computed(() => state.value === 'running' || selectedState.value === 'Ready')
const primary = computed(() => {
  if (state.value === 'running') return 'Stop'
  if (state.value === 'ready') return `Call ${deployment.value}`
  return 'Call again'
})

let highlighterPromise: Promise<{ highlighter: Awaited<ReturnType<typeof createHighlighter>>; themes: { light: string; dark: string } }> | undefined
function highlighting() {
  highlighterPromise ??= (async () => {
    const { themes } = await shikiSetup({} as never) as { themes: { light: string; dark: string } }
    const highlighter = await createHighlighter({ themes: [themes.light, themes.dark], langs: ['python', 'json'], engine: createJavaScriptRegexEngine() })
    return { highlighter, themes }
  })()
  return highlighterPromise
}
const shiki = shallowRef<Awaited<ReturnType<typeof highlighting>>>()
const html = (text: string, lang: 'python' | 'json' = 'python') => shiki.value?.highlighter.codeToHtml(text, { lang, themes: shiki.value.themes, defaultColor: false })
const codeHtml = computed(() => html(code.value))
const replyHtml = computed(() => {
  if (state.value !== 'done') return undefined
  try {
    JSON.parse(body.value)
    return html(body.value, 'json')
  } catch {
    return undefined
  }
})

async function check(key: Key) {
  try {
    const response = await fetch(`/api/hf/status?deployment=${key}`)
    if (!response.ok) {
      states.value[key] = 'Status unavailable'
      return
    }
    const found: { name: string; state: string } = await response.json()
    names.value[key] = found.name
    const state = found.state
    if (state === 'Succeeded') states.value[key] = 'Ready'
    else if (['Creating', 'Updating', 'Provisioning', 'Running'].includes(state)) states.value[key] = 'Provisioning'
    else if (state === 'Not found') states.value[key] = 'Not deployed'
    else if (state === 'Not set') states.value[key] = 'Not set'
    else if (state === 'Failed') states.value[key] = 'Failed'
    else states.value[key] = 'Status unavailable'
  } catch {
    states.value[key] = 'Status unavailable'
  }
}

function pick(key: Key) {
  if (state.value === 'running') return
  deployment.value = key
  if (props.renderContext === 'slide') check(key)
}

function show(event: HfEvent) {
  if (event.kind === 'start') detail.value = ''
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
    state.value = 'stopped'
    detail.value = 'You stopped this call.'
    return
  }
  if (props.renderContext !== 'slide') return
  if (selectedState.value !== 'Ready') return
  activeTab.value = 'response'
  controller = new AbortController()
  state.value = 'running'
  reply.value = ''
  meter.value = ''
  detail.value = ''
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
    <div class="hf-toolbar">
      <div class="hf-tabs" role="group" aria-label="Call content">
      <button id="hf-code-tab" type="button" :aria-pressed="activeTab === 'code'"
        @click.stop="activeTab = 'code'">Code</button>
      <button id="hf-response-tab" type="button" :aria-pressed="activeTab === 'response'"
        @click.stop="activeTab = 'response'">Response</button>
      </div>
      <div class="freehand-bar">
        <button type="button" class="freehand-primary" :disabled="!canCall" @click.stop="call">{{ primary }}</button>
        <div class="freehand-actions hf-deployments" role="group" aria-label="Deployment">
          <button
            v-for="key in (['live', 'backup'] as const)" :key="key" type="button"
            :aria-pressed="deployment === key" :aria-label="`${key} deployment: ${states[key]}`"
            :data-state="states[key].toLowerCase().replaceAll(' ', '-')"
            :title="names[key] || 'Set HF_BACKUP_DEPLOYMENT in .env'" @click.stop="pick(key)"
          ><span>{{ key === 'live' ? 'Live' : 'Backup' }}</span><span>{{ states[key] }}</span></button>
        </div>
      </div>
    </div>

    <div id="hf-workspace" class="freehand-panel hf-workspace" role="region" tabindex="0"
      :aria-label="activeTab === 'code' ? 'Python code' : 'Model response'"
      :aria-busy="activeTab === 'response' && state === 'running'">
      <div v-show="activeTab === 'code'" class="hf-code-view">
        <div v-if="codeHtml" class="freehand-code" v-html="codeHtml" />
        <pre v-else class="freehand-code"><code>{{ code }}</code></pre>
      </div>
      <div v-show="activeTab === 'response'" class="hf-response-view">
        <div class="freehand-caption">
          <span>{{ state === 'done' ? 'Response' : 'Model response' }}</span>
          <span v-if="state === 'running'" class="freehand-live-state" role="status">LIVE · streaming</span>
          <span v-else>{{ meter }}</span>
        </div>
        <div ref="replyEl" class="freehand-code hf-reply" aria-live="polite">
          <div v-if="state === 'failed' || state === 'stopped'" class="hf-feedback" :role="state === 'failed' ? 'alert' : 'status'">
            <strong>{{ state === 'failed' ? 'Call failed' : 'Call stopped' }}</strong>
            <p>{{ detail }}</p>
            <p class="hf-recovery">Check the deployment status or select a ready deployment, then try again.</p>
          </div>
          <p v-else-if="!reply" class="hf-empty">
            <template v-if="state === 'running'">Waiting for the first token…</template>
            <template v-else-if="selectedState === 'Ready'">Ready. Call {{ deployment }} to stream a reply here.</template>
            <template v-else>Not ready yet. Select the ready backup or wait for this deployment to finish.</template>
          </p>
          <div v-else-if="replyHtml" v-html="replyHtml" />
          <pre v-else><code>{{ body }}</code></pre>
        </div>
      </div>
    </div>

  </section>
</template>
