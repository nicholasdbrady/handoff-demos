<script setup lang="ts">
import { computed, nextTick, onMounted, ref } from 'vue'
import { parseEvidence, type Capture, type DemoId, type EvidenceManifest } from '../src/contracts'

const props = defineProps<{ demo?: DemoId }>()
const manifest = ref<EvidenceManifest | null>(null)
const error = ref('')
const selected = ref<Capture | null>(null)
const closeButton = ref<HTMLButtonElement | null>(null)
let opener: HTMLButtonElement | null = null
const demos = computed(() => manifest.value?.demos.filter(item => !props.demo || item.id === props.demo) ?? [])

async function openCapture(capture: Capture, event: MouseEvent) {
  opener = event.currentTarget instanceof HTMLButtonElement ? event.currentTarget : null
  selected.value = capture
  await nextTick()
  closeButton.value?.focus()
}

async function closeCapture() {
  selected.value = null
  await nextTick()
  opener?.focus()
  opener = null
}

async function load() {
  error.value = ''
  try {
    const response = await fetch('/captures/manifest.json', { cache: 'no-store' })
    if (!response.ok) throw new Error('Evidence manifest is unavailable.')
    manifest.value = parseEvidence(await response.json())
  } catch {
    manifest.value = null
    selected.value = null
    error.value = 'Evidence could not be verified. Captured playback is unavailable.'
  }
}

onMounted(load)
</script>

<template>
  <section class="evidence-panel" aria-label="Verified evidence and captured backups">
    <p v-if="error" class="demo-error" role="alert">{{ error }}</p>
    <p v-else-if="!manifest" role="status">Reading evidence manifest...</p>
    <div v-for="item in demos" :key="item.id" class="evidence-row" :inert="selected !== null">
      <div>
        <h2>{{ item.title }}</h2>
        <span class="state-label">{{ item.readiness }}</span>
      </div>
      <div>
        <p>{{ item.detail }}</p>
        <div class="controls">
          <button v-for="capture in item.captures" :key="capture.id" class="secondary" @click="openCapture(capture, $event)">
            {{ capture.media ? 'Play captured' : 'Inspect captured' }}: {{ capture.title }}
          </button>
          <span v-if="!item.captures.length" class="caption">No verified capture available.</span>
        </div>
      </div>
    </div>
    <div v-if="selected" class="capture-player" role="region" aria-label="Captured playback" @keydown.stop @keydown.esc.prevent="closeCapture">
      <div class="controls">
        <strong class="state-label">CAPTURED</strong>
        <span>{{ selected.model }}</span>
        <time :datetime="selected.capturedAt">{{ new Date(selected.capturedAt).toLocaleString() }}</time>
        <button ref="closeButton" class="secondary" @click="closeCapture">Close playback</button>
      </div>
      <video v-if="selected.mediaType === 'video'" :key="selected.id" :src="selected.media" controls preload="metadata" />
      <img v-else-if="selected.mediaType === 'image'" :src="selected.media" :alt="selected.title">
      <audio v-else-if="selected.mediaType === 'audio'" :key="selected.id" :src="selected.media" controls preload="metadata" />
      <p v-else class="caption">Receipt-only capture. No browser video is attached to this entry.</p>
      <a :href="selected.receipt" target="_blank" rel="noopener noreferrer">Inspect the redacted receipt</a>
    </div>
  </section>
</template>
