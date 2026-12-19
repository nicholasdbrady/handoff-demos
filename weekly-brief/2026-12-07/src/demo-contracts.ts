import { isRecord, seconds } from './contracts.ts'

const executions = new Set(['LIVE INFERENCE', 'CAPTURED', 'OFFLINE FIXTURE', 'UNAVAILABLE', 'ERROR'])

export interface ImageFixture {
  id: string
  title: string
  bytes: number
  sha256: string
  imagePath: string
  question: string
  options: { id: string; label: string }[]
}

export function parseFixtures(value: unknown): ImageFixture[] {
  if (!isRecord(value) || value.api_version !== '1' || !Array.isArray(value.fixtures)) throw new Error('Invalid fixture list')
  const fixtures: ImageFixture[] = []
  for (const item of value.fixtures) {
    if (!isRecord(item) || typeof item.id !== 'string' || !/^[a-z0-9][a-z0-9_-]{0,63}$/.test(item.id)
      || typeof item.title !== 'string' || typeof item.bytes !== 'number' || !Number.isSafeInteger(item.bytes) || item.bytes <= 0
      || typeof item.sha256 !== 'string' || !/^[a-f0-9]{64}$/.test(item.sha256)
      || item.image_url !== `/images/fixtures/${item.id}.png`
      || typeof item.question !== 'string'
      || !Array.isArray(item.choices)) throw new Error('Invalid image fixture')
    const options: ImageFixture['options'] = []
    for (const option of item.choices) {
      if (!isRecord(option) || typeof option.id !== 'string' || typeof option.label !== 'string') throw new Error('Invalid answer choices')
      options.push({ id: option.id, label: option.label })
    }
    if (!options.length || new Set(options.map(option => option.id)).size !== options.length) throw new Error('Invalid answer choices')
    fixtures.push({
      id: item.id, title: item.title, bytes: item.bytes, sha256: item.sha256,
      imagePath: item.image_url, question: item.question, options,
    })
  }
  if (!fixtures.length || new Set(fixtures.map(fixture => fixture.id)).size !== fixtures.length) throw new Error('No unique fixtures')
  return fixtures
}

export interface ImageLane {
  label: string
  status: string
  model: string
  choice: string | null
  latencyMs: number | null
  schemaValid: boolean | null
  verdict: string
  inputTokens: number | null
  outputTokens: number | null
}

function nullableNumber(value: unknown): number | null {
  return typeof value === 'number' && Number.isFinite(value) && value >= 0 ? value : null
}

function imageLane(value: unknown, model: string, fixture: ImageFixture): ImageLane {
  if (!isRecord(value)
    || (value.model !== model && !(model === 'Microsoft-Decision-1.1' && value.model === 'microsoft-decision-1.1'))
    || typeof value.execution !== 'string'
    || !executions.has(value.execution)
    || typeof value.valid !== 'boolean' || typeof value.abstained !== 'boolean'
    || (value.correct !== null && typeof value.correct !== 'boolean')
    || (value.answer !== null && typeof value.answer !== 'string')) {
    throw new Error('Invalid image lane or unexpected model')
  }
  const choice = value.answer
  if (value.valid && choice !== null && !fixture.options.some(option => option.id === choice)) throw new Error('Choice is not in the offered contract')
  const usage = isRecord(value.usage) ? value.usage : {}
  return {
    label: value.execution,
    status: value.execution === 'ERROR' ? 'error' : value.execution === 'UNAVAILABLE' ? 'unavailable' : 'ok',
    model, choice,
    latencyMs: nullableNumber(value.latency_ms),
    schemaValid: value.valid,
    verdict: !value.valid ? 'invalid' : value.abstained ? 'abstained' : value.correct === null ? 'not verified' : value.correct ? 'correct' : 'incorrect',
    inputTokens: nullableNumber(usage.input_tokens), outputTokens: nullableNumber(usage.output_tokens),
  }
}

export function parseImageResult(value: unknown, fixture: ImageFixture): ImageLane[] {
  if (!isRecord(value) || value.api_version !== '1' || value.fixture_id !== fixture.id
    || value.sha256 !== fixture.sha256 || value.same_bytes !== true
    || !Array.isArray(value.results) || value.results.length !== 2 || !value.results.every(isRecord)) {
    throw new Error('The image result is not bound to the selected bytes')
  }
  return [
    imageLane(value.results.find(item => item.lane === 'decision'), 'Microsoft-Decision-1.1', fixture),
    imageLane(value.results.find(item => item.lane === 'luna'), 'gpt-6-luna', fixture),
  ]
}

const browserStates = ['UNAVAILABLE', 'IDLE', 'PREPARING', 'READY', 'RUNNING', 'STOPPING', 'STOPPED', 'COMPLETE', 'ERROR'] as const
export type BrowserState = typeof browserStates[number]
export interface BrowserLane {
  id: 'a' | 'b'
  name: string
  state: string
  label: string
  elapsedMs: number | null
  browserCalls: number | null
  terraCalls: number | null
  decisionCalls: number | null
  verified: boolean | null
  viewer: string
  step: string
}
export interface BrowserStatus {
  state: BrowserState
  label: string
  runId: string | null
  task: string
  startSkewMs: number | null
  setupMs: number | null
  lanes: BrowserLane[]
  blockers: string[]
}

const browserLaneModels = { b: 'Microsoft-Decision-1.1 + gpt-6.1-terra', a: 'gpt-6.1-terra' } as const

export function parseBrowserStatus(value: unknown): BrowserStatus {
  if (!isRecord(value) || value.api_version !== '1' || typeof value.execution !== 'string' || !executions.has(value.execution)
    || !Array.isArray(value.lanes) || value.lanes.length !== 2 || !value.lanes.every(isRecord)) throw new Error('Invalid browser status')
  const state = browserStates.find(item => item === value.state)
  if (!state) throw new Error('Unknown browser state')
  const lanes: BrowserLane[] = []
  for (const id of ['b', 'a'] as const) {
    const lane = value.lanes.find(lane => lane.id === id)
    if (!isRecord(lane) || lane.model !== browserLaneModels[id] || typeof lane.state !== 'string'
      || typeof lane.execution !== 'string' || !executions.has(lane.execution) || typeof lane.viewer_available !== 'boolean'
      || (lane.verified !== null && typeof lane.verified !== 'boolean')) {
      throw new Error('Missing browser lane')
    }
    const lastEvent = Array.isArray(lane.events) ? lane.events.at(-1) : null
    lanes.push({
      id, name: id === 'b' ? 'Decision-1.1 + Terra' : 'Terra', state: lane.state, label: lane.execution,
      elapsedMs: nullableNumber(lane.elapsed_ms), browserCalls: nullableNumber(lane.browser_calls),
      terraCalls: nullableNumber(lane.terra_calls), decisionCalls: nullableNumber(lane.decision_calls),
      verified: lane.verified,
      viewer: !lane.viewer_available && ['stale', 'missing'].includes(String(lane.viewer_state))
        ? String(lane.viewer_state) : lane.viewer_available ? 'available' : 'none',
      step: isRecord(lastEvent) && typeof lastEvent.summary === 'string' ? lastEvent.summary : 'No action reported.',
    })
  }
  const blockers = Array.isArray(value.blockers) ? value.blockers
    .filter(isRecord)
    .map(blocker => blocker.code)
    .filter((code): code is string => typeof code === 'string' && /^[a-z0-9_]+$/.test(code)) : []
  return {
    state, label: value.execution, runId: typeof value.run_id === 'string' ? value.run_id : null,
    task: typeof value.task === 'string' ? value.task : 'No task prepared.',
    startSkewMs: nullableNumber(value.start_skew_ms), setupMs: nullableNumber(value.setup_ms), lanes, blockers,
  }
}

export function milliseconds(value: number | null): string {
  return value === null ? 'N/A' : seconds(value / 1000)
}
