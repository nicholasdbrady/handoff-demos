<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { isRecord } from '../src/contracts'
import { parseBrowserStatus, milliseconds, type BrowserStatus } from '../src/demo-contracts'
import { publicError, useRuntime } from '../src/runtime'

const { liveAvailable, requestRuntime } = useRuntime()
const status = ref<BrowserStatus | null>(null)
const error = ref('')
const connectionError = ref('')
const pending = ref('')
const captured = ref(!liveAvailable.value)
let generation = 0
let polling = false
let interval: ReturnType<typeof setInterval> | undefined
const controller = new AbortController()
const canRun = computed(() => !pending.value && !error.value && !connectionError.value && status.value?.state === 'READY'
  && status.value.lanes.length === 2 && status.value.lanes.every(lane => lane.state === 'READY' && lane.viewer === 'available'))
const canPrepare = computed(() => !pending.value && !connectionError.value && status.value
  && ['IDLE', 'STOPPED', 'COMPLETE', 'ERROR'].includes(status.value.state))
const canStop = computed(() => ['prepare', 'run'].includes(pending.value)
  || ['PREPARING', 'READY', 'RUNNING', 'STOPPING'].includes(status.value?.state ?? ''))
const viewerPending = ref('')
// The runtime reports a viewer as available only after this control opens its window, so a parked session must stay openable.
const viewerOpenable = (lane: BrowserStatus['lanes'][number]) => !viewerPending.value && !connectionError.value
  && !['available', 'missing'].includes(lane.viewer) && ['READY', 'RUNNING', 'DRAINING', 'COMPLETE'].includes(lane.state)

async function refresh() {
  if (polling || pending.value || controller.signal.aborted || !liveAvailable.value) return
  polling = true
  const epoch = generation
  try {
    const value = parseBrowserStatus(await requestRuntime('/browser/status', undefined, controller.signal))
    if (epoch === generation) {
      status.value = value
      connectionError.value = ''
    }
  } catch (reason) {
    if (!controller.signal.aborted && epoch === generation) connectionError.value = publicError(reason)
  } finally { polling = false }
}

async function command(action: 'prepare' | 'run' | 'stop' | 'reset') {
  const epoch = ++generation
  pending.value = action
  error.value = ''
  try {
    const result = await requestRuntime(`/browser/${action}`, null, controller.signal)
    if (epoch === generation) {
      status.value = parseBrowserStatus(result)
      connectionError.value = ''
    }
  } catch (reason) {
    if (epoch === generation) error.value = publicError(reason)
  } finally {
    if (epoch === generation) {
      pending.value = ''
      await refresh()
    }
  }
}

async function viewer(lane: 'a' | 'b') {
  error.value = ''
  viewerPending.value = lane
  try {
    const result = await requestRuntime('/browser/viewer', { lane }, controller.signal)
    if (!isRecord(result) || result.opened !== true) throw new Error('Viewer did not open')
  }
  catch (reason) { error.value = publicError(reason) }
  finally {
    viewerPending.value = ''
    await refresh()
  }
}

onMounted(() => {
  if (!liveAvailable.value) return
  void refresh()
  interval = setInterval(() => { void refresh() }, 1000)
})
onUnmounted(() => {
  generation++
  controller.abort()
  clearInterval(interval)
})
</script>

<template>
  <section class="browser-comparison" aria-label="Browser controls and telemetry. Browser video opens in separate Live View windows.">
    <div class="controls mode-controls">
      <button class="secondary" :aria-pressed="!captured" :disabled="!liveAvailable" @click="captured = false">Live comparison</button>
      <button class="secondary" :aria-pressed="captured" @click="captured = true">Captured replay</button>
      <span class="state-label">SYNTHETIC STOREFRONT · STATUS ONLY</span>
    </div>
    <EvidencePanel v-if="captured || !liveAvailable" demo="browser-comparison" />
    <template v-else>
      <div class="controls">
        <button :disabled="!canPrepare" @click="command('prepare')">Prepare / New browsers</button>
        <button :disabled="!canRun || !!connectionError" @click="command('run')">Run both</button>
        <button class="secondary" :disabled="!canStop || pending === 'stop'" @click="command('stop')">Stop both</button>
        <button class="secondary" :disabled="!!pending || !status || ['PREPARING', 'RUNNING', 'STOPPING'].includes(status.state)" @click="command('reset')">Reset</button>
        <span class="state-label" role="status">{{ pending ? `${pending.toUpperCase()} REQUESTED` : status?.state ?? 'UNAVAILABLE' }}</span>
      </div>
      <p v-if="error || connectionError" class="demo-error" role="alert">
        <template v-if="connectionError">Status unavailable; displayed measurements may be stale. {{ error ? 'The action also failed. ' : '' }}Check the local runtime and retry.</template>
        <template v-else>{{ error }}</template>
      </p>
      <div v-if="status" class="browser-lanes">
        <article v-for="lane in status.lanes" :key="lane.id" class="browser-lane">
          <header><h2>{{ lane.name }}</h2><span class="state-label">{{ lane.state }}</span></header>
          <span class="state-label" :class="{ 'live-signal': lane.label === 'LIVE INFERENCE' }">{{ lane.label }}</span>
          <div class="viewer-state">
            <p v-if="lane.viewer === 'available'">Managed Live View open.</p>
            <p v-else-if="lane.viewer === 'stale' || lane.viewer === 'missing'">Live View {{ lane.viewer }}. Do not treat this lane as observable.</p>
            <p v-else-if="viewerOpenable(lane)">Session parked. Open its Live View before Run.</p>
            <p v-else>No verified Live View.</p>
            <button class="demo-button" :disabled="!viewerOpenable(lane)" @click="viewer(lane.id)">{{ viewerPending === lane.id ? 'Opening' : 'Open' }} {{ lane.id === 'b' ? 'left' : 'right' }} Live View</button>
          </div>
          <dl class="browser-metrics">
            <div><dt>Task elapsed</dt><dd>{{ milliseconds(lane.elapsedMs) }}</dd></div>
            <div><dt>Terra requests</dt><dd>{{ lane.terraCalls ?? 'N/A' }}</dd></div>
            <div><dt>Decision requests</dt><dd>{{ lane.decisionCalls ?? 'N/A' }}</dd></div>
            <div><dt>Browser calls</dt><dd>{{ lane.browserCalls ?? 'N/A' }}</dd></div>
          </dl>
          <p class="lane-step">{{ lane.step }}</p>
          <p class="terminal-state">Review verified: <strong>{{ lane.verified === null ? 'Not checked' : lane.verified ? 'Yes' : 'No' }}</strong></p>
        </article>
      </div>
      <details v-if="status" class="browser-task">
        <summary>Task &amp; timing{{ status.blockers.length ? ` · ${status.blockers.length} blocker${status.blockers.length === 1 ? '' : 's'}` : '' }} · setup {{ milliseconds(status.setupMs) }} · start skew {{ milliseconds(status.startSkewMs) }}</summary>
        <p v-if="status.blockers.length" class="browser-blockers" role="status">
          Not ready: {{ status.blockers.map(code => code.replaceAll('_', ' ')).join('; ') }}.
        </p>
        <p>{{ status.task }}</p>
      </details>
    </template>
  </section>
</template>
