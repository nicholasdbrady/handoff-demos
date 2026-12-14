<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, useSlots } from 'vue'

type Demo = 'skills' | 'oauth' | 'egress' | 'snapshot' | 'routines'
type Tab = 'code' | 'flow' | 'response'
type State = 'checking' | 'ready' | 'unavailable' | 'running' | 'done' | 'failed' | 'stopped'
type Tone = 'ok' | 'info' | 'warn'
type SdkEvent =
  | { kind: 'start'; demo: Demo }
  | { kind: 'line'; text: string; tone?: Tone }
  | { kind: 'done'; total_s: number }
  | { kind: 'error'; message: string }

const props = defineProps<{ demo: Demo; renderContext: string }>()
const OFFLINE = 'Adapter offline. Start snippets/sdk_live.py (README, SDK desk).'

const slots = useSlots()
const root = ref<HTMLElement>()
const head = ref<HTMLElement | null>(null)
const logEl = ref<HTMLElement>()
const tab = ref<Tab>('code')
const state = ref<State>('checking')
const note = ref('')
const lines = ref<Array<{ text: string; tone: Tone }>>([])
const detail = ref('')
const total = ref('')
let controller: AbortController | undefined

const tabs = computed(() => (['code', 'flow', 'response'] as const).filter(t => t !== 'flow' || slots.flow))
const label: Record<Tab, string> = { code: 'Code', flow: 'Flow', response: 'Output' }
const canRun = computed(() => state.value === 'running' || ['ready', 'done', 'failed', 'stopped'].includes(state.value))
const primary = computed(() => {
  if (state.value === 'running') return 'Stop'
  if (['done', 'failed', 'stopped'].includes(state.value)) return 'Run again'
  return 'Run live'
})

async function check() {
  try {
    const response = await fetch(`/api/sdk/status?demo=${props.demo}`)
    if (!response.ok) throw new Error()
    const found: { ready: boolean; note: string } = await response.json()
    if (state.value === 'checking' || state.value === 'unavailable') state.value = found.ready ? 'ready' : 'unavailable'
    note.value = found.ready ? '' : found.note
  } catch {
    if (state.value === 'checking') state.value = 'unavailable'
    note.value = OFFLINE
  }
}

function show(event: SdkEvent) {
  if (event.kind === 'line') {
    lines.value.push({ text: event.text, tone: event.tone ?? 'info' })
    nextTick(() => logEl.value?.scrollTo({ top: logEl.value.scrollHeight }))
  }
  if (event.kind === 'done') {
    state.value = 'done'
    total.value = `Completed · ${event.total_s.toFixed(1)} s`
  }
  if (event.kind === 'error') {
    state.value = 'failed'
    detail.value = event.message
  }
}

async function run() {
  if (state.value === 'running') {
    controller?.abort()
    state.value = 'stopped'
    detail.value = 'You stopped this run. Cleanup continues in the adapter.'
    return
  }
  if (props.renderContext !== 'slide' || !canRun.value) return
  tab.value = 'response'
  controller = new AbortController()
  state.value = 'running'
  lines.value = []
  detail.value = ''
  total.value = ''
  try {
    const response = await fetch(`/api/sdk/run?demo=${props.demo}`, { method: 'POST', headers: { 'X-Sdk-Demo': '1' }, signal: controller.signal })
    if (response.status === 429) return show({ kind: 'error', message: 'Another SDK demo is still running.' })
    if (response.status === 409) return show({ kind: 'error', message: note.value || 'This demo is not ready.' })
    if (!response.ok || !response.body) return show({ kind: 'error', message: OFFLINE })
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
    let pending = ''
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      pending += value
      const parts = pending.split('\n')
      pending = parts.pop() ?? ''
      for (const part of parts) if (part) show(JSON.parse(part))
    }
    if (state.value === 'running') show({ kind: 'error', message: 'The run ended early.' })
  } catch {
    if (!controller?.signal.aborted) show({ kind: 'error', message: OFFLINE })
  } finally {
    controller = undefined
  }
}

onMounted(() => {
  head.value = root.value?.closest('.release-note')?.querySelector<HTMLElement>('.rn-head') ?? null
  if (props.renderContext === 'slide') check()
})
onBeforeUnmount(() => controller?.abort())
</script>

<template>
  <section ref="root" class="freehand-live sdk-live" :data-state="state" :aria-label="`Live SDK demo: ${demo}`">
    <Teleport :to="head || 'body'" :disabled="!head">
      <div class="sdk-toolbar">
        <div class="hf-tabs sdk-tabs" role="group" aria-label="Demo content">
          <button v-for="t in tabs" :key="t" type="button" :aria-pressed="tab === t" @click.stop="tab = t">{{ label[t] }}</button>
        </div>
        <button type="button" class="freehand-primary" :disabled="!canRun" :title="note || undefined" @click.stop="run">{{ primary }}</button>
      </div>
    </Teleport>

    <div class="freehand-panel sdk-workspace" role="region" tabindex="0" :aria-label="label[tab]"
      :aria-busy="tab === 'response' && state === 'running'">
      <div v-show="tab === 'code'" class="sdk-view sdk-code"><slot /></div>
      <div v-if="$slots.flow" v-show="tab === 'flow'" class="sdk-view sdk-flow"><slot name="flow" /></div>
      <div v-show="tab === 'response'" class="sdk-view sdk-response">
        <div class="freehand-caption">
          <span>Live run</span>
          <span v-if="state === 'running'" class="freehand-live-state" role="status">LIVE · running</span>
          <span v-else>{{ total }}</span>
        </div>
        <ol ref="logEl" class="sdk-log" aria-live="polite">
          <li v-for="(line, i) in lines" :key="i" :data-tone="line.tone"><span v-if="line.tone === 'warn'" class="sr-only">Warning: </span>{{ line.text }}</li>
          <li v-if="!lines.length && state !== 'failed' && state !== 'stopped'" class="sdk-empty" data-tone="info">
            <template v-if="state === 'running'">Starting…</template>
            <template v-else-if="state === 'unavailable'">Not ready: {{ note }}</template>
            <template v-else>Ready. Run live executes this code now.</template>
          </li>
        </ol>
        <div v-if="state === 'failed' || state === 'stopped'" class="sdk-feedback" :role="state === 'failed' ? 'alert' : 'status'">
          <strong>{{ state === 'failed' ? 'Run failed' : 'Run stopped' }}</strong> {{ detail }}
        </div>
      </div>
    </div>
  </section>
</template>
