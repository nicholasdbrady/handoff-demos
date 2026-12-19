import assert from 'node:assert/strict'
import test from 'node:test'
import { allowedRequest, parseEvidence, publicAsset, seconds } from '../src/contracts.ts'
import { focusRecordingApp } from '../src/speech-window.ts'
import { parseFixtures, parseImageResult, parseBrowserStatus } from '../src/demo-contracts.ts'

test('only fixed same-origin runner actions are accepted', () => {
  assert.equal(allowedRequest('POST', '/demo-api/browser/run', 'http://127.0.0.1:3087', 'slidev'), true)
  for (const [method, path, origin, client] of [
    ['POST', '/demo-api/browser/run', 'https://other.example', 'slidev'],
    ['GET', '/demo-api/browser/run', 'http://127.0.0.1:3087', 'slidev'],
    ['POST', '/demo-api/shell', 'http://127.0.0.1:3087', 'slidev'],
    ['POST', '/demo-api/browser/run?command=reset', 'http://127.0.0.1:3087', 'slidev'],
    ['POST', '/demo-api/browser/run', 'null', 'slidev'],
    ['POST', '/demo-api/browser/run', 'http://127.0.0.1:3087', ''],
  ]) assert.equal(allowedRequest(method, path, origin, client), false)
})

test('captures cannot reference external, traversal or token-bearing URLs', () => {
  assert.equal(publicAsset('/captures/image-decisions/receipt.json'), true)
  for (const path of ['https://viewer.example/?token=secret', '/captures/../private.json', '/captures/%2e%2e/key.json', '/captures/x.json?token=secret', '/captures//x.json']) {
    assert.equal(publicAsset(path), false)
  }
})

const pending = () => ({
  schemaVersion: 1,
  updatedAt: '2026-12-07T09:30:00Z',
  demos: ['image-decisions', 'browser-comparison', 'mai-transcription'].map(id => ({
    id, title: id, readiness: 'BLOCKED', detail: 'Not verified', captures: [],
  })),
})

test('captured verification needs real provenance fields and cannot fabricate availability', () => {
  assert.equal(parseEvidence(pending()).demos.length, 3)
  const falseReady = pending()
  falseReady.demos[0].readiness = 'CAPTURED VERIFIED'
  assert.throws(() => parseEvidence(falseReady))
  const missing = pending()
  missing.demos.pop()
  assert.throws(() => parseEvidence(missing))
  const duplicate = pending()
  duplicate.demos[1].id = duplicate.demos[0].id
  assert.throws(() => parseEvidence(duplicate))
})

test('unavailable timing is never displayed as zero', () => {
  for (const value of [undefined, null, NaN, -1, Infinity, '0']) assert.equal(seconds(value), 'N/A')
  assert.equal(seconds(0), '0.00 s')
  assert.equal(seconds(1.234), '1.23 s')
})

test('returning to speech focuses the existing recording tab without navigating or replacing it', () => {
  let opens = 0
  let focuses = 0
  const popup = { closed: false, opener: {}, focus: () => { focuses++ } }
  const previous = Object.getOwnPropertyDescriptor(globalThis, 'window')
  Object.defineProperty(globalThis, 'window', {
    configurable: true,
    value: { open: () => { opens++; return popup } },
  })

  try {
    assert.equal(focusRecordingApp(false), false)
    assert.equal(opens, 0)
    assert.equal(focusRecordingApp(true), true)
    assert.equal(opens, 1)
    assert.equal(popup.opener, null)
    assert.equal(focusRecordingApp(false), true)
    assert.equal(focusRecordingApp(true), true)
    assert.equal(focuses, 2)
    assert.equal(opens, 1)
    popup.closed = true
    assert.equal(focusRecordingApp(false), false)
    assert.equal(opens, 1)
  } finally {
    if (previous) Object.defineProperty(globalThis, 'window', previous)
    else Reflect.deleteProperty(globalThis, 'window')
  }
})

const imageInput = {
  api_version: '1',
  fixtures: [{
    id: 'review', title: 'Synthetic review fixture', bytes: 42, sha256: 'a'.repeat(64),
    image_url: '/images/fixtures/review.png', question: 'Which state is visible?',
    choices: [{ id: 'review', label: 'Review' }, { id: 'unknown', label: 'Unclear' }],
  }],
}

test('image receipts are bound to identical bytes and the required models', () => {
  const [fixture] = parseFixtures(imageInput)
  const result = {
    api_version: '1', fixture_id: 'review', sha256: fixture.sha256, same_bytes: true,
    results: [
      { lane: 'decision', model: 'Microsoft-Decision-1.1' },
      { lane: 'luna', model: 'gpt-6-luna' },
    ].map(lane => ({
      ...lane, execution: 'OFFLINE FIXTURE', answer: 'review', valid: true,
      correct: true, abstained: false, latency_ms: null, usage: 'N/A',
    })),
  }
  assert.equal(parseImageResult(result, fixture)[0].latencyMs, null)
  assert.throws(() => parseImageResult({ ...result, sha256: 'b'.repeat(64) }, fixture))
  assert.throws(() => parseImageResult({ ...result, same_bytes: false }, fixture))
  result.results[0].model = 'microsoft-decision-1.1'
  assert.equal(parseImageResult(result, fixture)[0].model, 'Microsoft-Decision-1.1')
  result.results[0].model = 'microsoft-decision-1.0'
  assert.throws(() => parseImageResult(result, fixture))
  result.results[0].model = 'microsoft-decision-1.1'
  result.results[1].model = 'substitute-model'
  assert.throws(() => parseImageResult(result, fixture))
})

test('an image abstention and partial model failure remain distinct', () => {
  const [fixture] = parseFixtures(imageInput)
  const result = {
    api_version: '1', fixture_id: 'review', sha256: fixture.sha256, same_bytes: true,
    results: [
      { lane: 'decision', model: 'Microsoft-Decision-1.1', execution: 'OFFLINE FIXTURE', answer: null, valid: true, correct: null, abstained: true },
      { lane: 'luna', model: 'gpt-6-luna', execution: 'ERROR', answer: null, valid: false, correct: null, abstained: false },
    ],
  }
  const lanes = parseImageResult(result, fixture)
  assert.equal(lanes[0].verdict, 'abstained')
  assert.equal(lanes[1].status, 'error')
  assert.equal(lanes[1].latencyMs, null)
})

test('fixture URLs cannot redirect the presentation to a remote or private resource', () => {
  assert.equal(allowedRequest('GET', '/demo-api/images/fixtures/review.png', undefined, undefined), true)
  assert.equal(allowedRequest('GET', '/demo-api/images/fixtures/../secret.png', undefined, undefined), false)
  const remote = { ...imageInput, fixtures: [{ ...imageInput.fixtures[0], image_url: 'https://other.example/image.png' }] }
  assert.throws(() => parseFixtures(remote))
})

test('browser status keeps the hybrid left and never turns unknown verification into success', () => {
  const status = {
    api_version: '1', state: 'UNAVAILABLE', execution: 'UNAVAILABLE', task: 'Synthetic task', run_id: null,
    lanes: ['a', 'b'].map(id => ({
      id, model: id === 'b' ? 'Microsoft-Decision-1.1 + gpt-6.1-terra' : 'gpt-6.1-terra', state: 'UNAVAILABLE', execution: 'UNAVAILABLE',
      verified: null, viewer_available: false, elapsed_ms: null, events: [],
    })),
    blockers: [{ code: 'bat_connection_missing', detail: 'Private diagnostic not exported' }],
  }
  const parsed = parseBrowserStatus(status)
  assert.deepEqual(parsed.lanes.map(lane => lane.id), ['b', 'a'])
  assert.equal(parsed.lanes[0].verified, null)
  assert.equal(parsed.lanes[0].terraCalls, null)
  assert.equal(JSON.stringify(parsed).includes('Private diagnostic'), false)
  status.lanes[1].model = 'gpt-6.1-terra'
  assert.throws(() => parseBrowserStatus(status))
  status.lanes[1].model = 'Microsoft-Decision-1.1 + gpt-6.1-terra'
  status.lanes[0].model = 'substitute-model'
  assert.throws(() => parseBrowserStatus(status))
})
