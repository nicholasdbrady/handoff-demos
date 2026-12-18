<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

type Key = 'baseline' | 'skill'
type Variant = {
  key: Key
  label: string
  version: string
  buildSeconds: number
  totalTokens: number
  hostedStatus: string
  hostedSeconds: number
  hostedSearches: number
  hostedSuccess: boolean
  responseId: string
  sessionId: string
  excerpt: string
  participants: string[]
}

const keys: Key[] = ['baseline', 'skill']
const variants = ref<Variant[]>([])
const model = ref('')
const prompt = ref('')
const limitations = ref<string[]>([])
const originalVerdict = ref('')
const timestamp = ref('')
const error = ref('')
const loading = ref(true)
const maxTokens = computed(() => Math.max(1, ...variants.value.map(v => v.totalTokens)))
const tokenCut = computed(() => {
  const [a, b] = variants.value
  return a && b && a.totalTokens ? Math.round((1 - b.totalTokens / a.totalTokens) * 100) : 0
})
const allSuccess = computed(() => variants.value.length === 2 && variants.value.every(v => v.hostedSuccess))
const root = `${import.meta.env.BASE_URL}demos/writers-room-skill-compare/`

function object(value: unknown, what: string): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error(`Invalid ${what} in comparison.json.`)
  return value as Record<string, unknown>
}
function num(value: unknown, what: string): number {
  if (typeof value !== 'number' || !Number.isFinite(value)) throw new Error(`Missing ${what} in comparison.json.`)
  return value
}
function text(value: unknown, what: string): string {
  if (typeof value !== 'string') throw new Error(`Missing ${what} in comparison.json.`)
  return value
}
function strings(value: unknown): string[] {
  return Array.isArray(value) ? value.filter((s): s is string => typeof s === 'string') : []
}
function firstSentence(value: string): string {
  const body = value
    .split(/\r?\n/)
    .filter(line => !line.trim().startsWith('#'))
    .join(' ')
    .replace(/^\s*\d+[.)]\s*/, '')
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/\s+/g, ' ')
    .trim()
  return body.match(/^.*?[.!?](?=\s|$)/)?.[0] ?? body
}
function parse(data: Record<string, unknown>): Variant[] {
  const builds = object(data.variants, 'build variants')
  const hosted = object(data.hosted, 'hosted runs')
  const runs = object(hosted.variants, 'hosted variants')
  return keys.map(key => {
    const build = object(object(builds[key], key).build, `${key} build`)
    const tokens = object(build.tokens, `${key} tokens`)
    const run = object(runs[key], `${key} hosted run`)
    return {
      key,
      label: key === 'baseline' ? 'no skill' : '+ Python builder skill',
      version: text(run.served_version, `${key} hosted version`),
      buildSeconds: num(build.latency_s, `${key} build time`),
      totalTokens: num(tokens.total_tokens, `${key} build tokens`),
      hostedStatus: text(run.status, `${key} hosted status`),
      hostedSeconds: num(run.latency_s, `${key} hosted time`),
      hostedSearches: num(run.web_search_calls, `${key} hosted searches`),
      hostedSuccess: run.success === true,
      responseId: text(run.response_id, `${key} response ID`),
      sessionId: text(run.session_id, `${key} session ID`),
      excerpt: typeof run.final === 'string' ? firstSentence(run.final) : '',
      participants: strings(run.participants),
    }
  })
}
async function load() {
  loading.value = true
  error.value = ''
  try {
    const response = await fetch(root + 'comparison.json', { cache: 'no-store' })
    if (!response.ok) throw new Error(`Comparison returned HTTP ${response.status}.`)
    if (response.headers.get('content-type')?.includes('text/html')) throw new Error('Writers-room comparison is not exported yet.')
    const data = object(await response.json(), 'comparison')
    const execution = object(data.execution, 'execution context')
    if (execution.builder !== 'foundry-copilot-harness' || execution.workflow !== 'local' || execution.hosted_workflow !== 'foundry-hosted') {
      throw new Error('Hosted comparison evidence is missing or has an unsupported execution context.')
    }
    variants.value = parse(data)
    const builds = object(data.variants, 'build variants')
    const originals = keys.map(key => object(builds[key], key).original_run)
    originalVerdict.value = originals.every(value =>
      value && typeof value === 'object' && !Array.isArray(value) &&
      (value as Record<string, unknown>).success === false
    ) ? 'Both original local runs failed unaided.' : 'Original local outcomes are not both recorded as failures.'
    model.value = text(data.model, 'model')
    prompt.value = text(data.prompt, 'prompt').replace(/\r\n/g, '\n').trim()
    limitations.value = strings(data.limitations)
    const runs = object(object(data.hosted, 'hosted').variants, 'hosted variants')
    const at = new Date(text(object(runs.baseline, 'baseline').started_at, 'hosted run time'))
    if (Number.isNaN(at.valueOf())) throw new Error('Invalid capture time.')
    timestamp.value = at.toLocaleDateString('en-US', { timeZone: 'America/Los_Angeles', month: 'short', day: '2-digit' })
  } catch (cause) { error.value = cause instanceof Error ? cause.message : String(cause) }
  finally { loading.value = false }
}
onMounted(load)
</script>

<template>
  <section class="writers-room" aria-label="Two versions of one Foundry-hosted writers-room agent">
    <div class="capture-toolbar">
      <span class="badge">{{ loading ? 'Loading experiment' : error ? 'Experiment unavailable' : 'Foundry hosted · one run per version' }}</span>
      <span class="capture-time">{{ timestamp }}</span>
      <button class="brief-button brief-secondary" @click="load">Refresh</button>
    </div>
    <p v-if="loading">Loading recorded runs…</p>
    <p v-else-if="error" role="alert" class="brief-error">{{ error }}</p>
    <template v-else>
      <p class="writers-room-setup">Same <code>{{ model }}</code>, prompt and web search. Only v2's coding build used the Python skill.</p>
      <div class="writers-room-columns">
        <article v-for="v in variants" :key="v.key" :class="['writers-room-card', `writers-room-${v.key}`]">
          <h2>v{{ v.version }} <span>{{ v.label }}</span></h2>
          <div class="writers-room-stage">Foundry coding-agent build</div>
          <dl class="writers-room-stats">
            <div><dt>Build tokens</dt><dd>{{ v.totalTokens.toLocaleString('en-US') }}</dd></div>
            <div><dt>Build time</dt><dd>{{ v.buildSeconds.toFixed(0) }} s</dd></div>
          </dl>
          <div class="writers-room-bar" role="img" :aria-label="`${v.totalTokens.toLocaleString('en-US')} build tokens`">
            <span :style="{ width: `${(v.totalTokens / maxTokens) * 100}%` }" />
          </div>
          <div class="writers-room-stage">Hosted writers-room run</div>
          <p :class="['writers-room-exit', v.hostedSuccess ? 'is-pass' : 'is-fail']">
            {{ v.hostedSuccess ? 'Completed' : v.hostedStatus }} · {{ v.hostedSeconds.toFixed(1) }} s · {{ v.hostedSearches }} web searches
          </p>
          <p class="writers-room-chain">{{ v.participants.join(' → ') }}</p>
          <p class="writers-room-result-label">Editor's result · first sentence</p>
          <blockquote v-if="v.excerpt" class="writers-room-final">{{ v.excerpt }}</blockquote>
        </article>
      </div>
      <p class="writers-room-verdict">
        <strong>{{ originalVerdict }} {{ allSuccess ? 'Both hosted runs completed with the shared fix.' : 'The hosted runs did not both complete.' }}</strong>
        v2 used {{ tokenCut }}% fewer build tokens in this pair. One run each is not a reliability test.
      </p>
      <div class="writers-room-more">
        <details class="writers-room-detail"><summary>Exact build prompt</summary><pre tabindex="0">{{ prompt }}</pre></details>
        <details class="writers-room-detail"><summary>Run IDs and limitations</summary>
          <div class="writers-room-detail-body" tabindex="0">
            <p v-for="v in variants" :key="v.key"><strong>v{{ v.version }} hosted response:</strong> <code>{{ v.responseId }}</code><br>
              <strong>Session:</strong> <code>{{ v.sessionId }}</code></p>
            <ul class="writers-room-limits"><li v-for="(item, i) in limitations" :key="i">{{ item }}</li></ul>
          </div>
        </details>
      </div>
    </template>
  </section>
</template>
