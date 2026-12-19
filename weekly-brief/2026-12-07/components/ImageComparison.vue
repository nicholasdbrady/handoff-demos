<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { parseFixtures, parseImageResult, milliseconds, type ImageFixture, type ImageLane } from '../src/demo-contracts'
import { useRuntime, publicError } from '../src/runtime'

const { liveAvailable, requestRuntime } = useRuntime()
const fixtures = ref<ImageFixture[]>([])
const selectedId = ref('')
const fixture = computed(() => fixtures.value.find(item => item.id === selectedId.value))
const lanes = ref<ImageLane[]>([])
const loading = ref(false)
const running = ref(false)
const error = ref('')
const captured = ref(!liveAvailable.value)

async function load() {
  if (running.value || loading.value) return
  loading.value = true
  error.value = ''
  try {
    fixtures.value = parseFixtures(await requestRuntime('/images/fixtures'))
    if (!fixture.value) selectedId.value = fixtures.value[0].id
  } catch (reason) {
    fixtures.value = []
    selectedId.value = ''
    error.value = publicError(reason)
  } finally { loading.value = false }
}

async function run() {
  const input = fixture.value
  if (!input || running.value) return
  running.value = true
  lanes.value = []
  error.value = ''
  try {
    lanes.value = parseImageResult(await requestRuntime('/images/run', { fixture_id: input.id }), input)
  } catch (reason) { error.value = publicError(reason) }
  finally { running.value = false }
}

onMounted(() => { if (!captured.value) void load() })
</script>

<template>
  <section class="image-comparison" aria-label="Image model comparison">
    <div class="controls mode-controls">
      <button class="secondary" :aria-pressed="!captured" :disabled="running || !liveAvailable" @click="captured = false">Live comparison</button>
      <button class="secondary" :aria-pressed="captured" :disabled="running" @click="captured = true">Captured results</button>
      <span class="state-label">SYNTHETIC INPUT</span>
    </div>
    <EvidencePanel v-if="captured || !liveAvailable" demo="image-decisions" />
    <template v-else>
      <div class="controls fixture-controls">
        <label for="image-fixture">Image</label>
        <select id="image-fixture" v-model="selectedId" :disabled="running || loading || !fixtures.length" @change="lanes = []; error = ''">
          <option v-if="!fixtures.length" value="">No fixture loaded</option>
          <option v-for="item in fixtures" :key="item.id" :value="item.id">{{ item.title }}</option>
        </select>
        <button :disabled="!fixture || running || loading" @click="run">{{ running ? 'Running both models...' : 'Run both models' }}</button>
        <button class="secondary" :disabled="running || loading" @click="load">{{ loading ? 'Loading...' : 'Refresh inputs' }}</button>
      </div>
      <p v-if="error" class="demo-error" role="alert">{{ error }}</p>
      <div v-if="fixture" class="image-workbench">
        <figure>
          <img :src="`/demo-api${fixture.imagePath}`" :alt="fixture.title">
          <figcaption>{{ fixture.bytes.toLocaleString() }} bytes · SHA-256 {{ fixture.sha256.slice(0, 12) }}</figcaption>
        </figure>
        <div class="image-contract">
          <h2>{{ fixture.question }}</h2>
          <p class="allowed-choices">{{ fixture.options.map(option => option.label).join(' / ') }}</p>
          <div class="image-lanes" aria-live="polite">
            <article v-for="(model, index) in ['Microsoft-Decision-1.1', 'gpt-6-luna']" :key="model">
              <h3>{{ model }}</h3>
              <template v-if="lanes[index]">
                <span class="state-label" :class="{ 'live-signal': lanes[index].label === 'LIVE INFERENCE' }">{{ lanes[index].label }}</span>
                <output>{{ lanes[index].choice ?? (lanes[index].status === 'ok' ? 'No selected choice' : lanes[index].status.toUpperCase()) }}</output>
                <dl>
                  <div><dt>Call latency</dt><dd>{{ milliseconds(lanes[index].latencyMs) }}</dd></div>
                  <div><dt>Schema</dt><dd>{{ lanes[index].schemaValid === null ? 'N/A' : lanes[index].schemaValid ? 'Valid' : 'Invalid' }}</dd></div>
                  <div><dt>Verifier</dt><dd>{{ lanes[index].verdict }}</dd></div>
                </dl>
              </template>
              <p v-else class="lane-empty">{{ running ? 'Waiting for the real response.' : 'Not run.' }}</p>
            </article>
          </div>
        </div>
      </div>
      <p v-else-if="!loading && !error" class="demo-empty">Load an input from the local runtime. No model has been called.</p>
    </template>
  </section>
</template>
