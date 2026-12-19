export const demoIds = ['image-decisions', 'browser-comparison', 'mai-transcription'] as const
export type DemoId = typeof demoIds[number]
export const readinessStates = ['LIVE VERIFIED', 'CAPTURED VERIFIED', 'OFFLINE FIXTURE', 'BLOCKED'] as const
export type Readiness = typeof readinessStates[number]

export interface Capture {
  id: string
  title: string
  execution: 'CAPTURED'
  capturedAt: string
  model: string
  deployment: string
  fixtureSha256: string
  receipt: string
  media?: string
  mediaType?: 'image' | 'video' | 'audio'
}

export interface DemoEvidence {
  id: DemoId
  title: string
  readiness: Readiness
  detail: string
  captures: Capture[]
}

export interface EvidenceManifest {
  schemaVersion: 1
  updatedAt: string
  demos: DemoEvidence[]
}

export function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

export function publicAsset(value: unknown): value is string {
  return typeof value === 'string'
    && /^\/captures\/[A-Za-z0-9][A-Za-z0-9._/-]*$/.test(value)
    && value.split('/').slice(1).every(part => part !== '.' && part !== '..' && part !== '')
}

function isCapture(value: unknown): value is Capture {
  if (!isRecord(value)) return false
  return typeof value.id === 'string'
    && typeof value.title === 'string'
    && value.execution === 'CAPTURED'
    && typeof value.capturedAt === 'string' && Number.isFinite(Date.parse(value.capturedAt))
    && typeof value.model === 'string' && value.model.length > 0
    && typeof value.deployment === 'string' && value.deployment.length > 0
    && typeof value.fixtureSha256 === 'string' && /^[a-f0-9]{64}$/.test(value.fixtureSha256)
    && publicAsset(value.receipt)
    && (value.media === undefined || (publicAsset(value.media) && ['image', 'video', 'audio'].includes(String(value.mediaType))))
}

export function parseEvidence(value: unknown): EvidenceManifest {
  if (!isRecord(value) || value.schemaVersion !== 1 || typeof value.updatedAt !== 'string'
    || !Number.isFinite(Date.parse(value.updatedAt)) || !Array.isArray(value.demos)) {
    throw new Error('Evidence manifest is invalid. No capture is being presented.')
  }
  const seen = new Set<string>()
  const demos: DemoEvidence[] = []
  for (const demo of value.demos) {
    if (!isRecord(demo)) throw new Error('Evidence entry is invalid.')
    const id = demoIds.find(id => id === demo.id)
    const readiness = readinessStates.find(state => state === demo.readiness)
    if (!id || !readiness || typeof demo.title !== 'string'
      || typeof demo.detail !== 'string'
      || !Array.isArray(demo.captures) || !demo.captures.every(isCapture) || seen.has(String(demo.id))
      || (demo.readiness === 'CAPTURED VERIFIED' && demo.captures.length === 0)) {
      throw new Error('Evidence manifest is incomplete or inconsistent. No capture is being presented.')
    }
    seen.add(id)
    demos.push({ id, readiness, title: demo.title, detail: demo.detail, captures: demo.captures })
  }
  if (seen.size !== demoIds.length) throw new Error('Evidence manifest is missing a demonstration.')
  return { schemaVersion: 1, updatedAt: value.updatedAt, demos }
}

const origins = new Set(['http://127.0.0.1:3087', 'http://localhost:3087'])
const routes = new Set([
  'GET /demo-api/health',
  'GET /demo-api/images/fixtures',
  'POST /demo-api/images/run',
  'GET /demo-api/images/results',
  'GET /demo-api/images/captured',
  'GET /demo-api/browser/status',
  'GET /demo-api/browser/results',
  'POST /demo-api/browser/prepare',
  'POST /demo-api/browser/run',
  'POST /demo-api/browser/stop',
  'POST /demo-api/browser/reset',
  'POST /demo-api/browser/viewer',
])

export function allowedRequest(method: string, path: string, origin: string | undefined, client: string | string[] | undefined): boolean {
  if (origin !== undefined && !origins.has(origin)) return false
  if (method === 'GET' && /^\/demo-api\/images\/fixtures\/[a-z0-9][a-z0-9_-]{0,63}\.png$/.test(path)) {
    return client === undefined || client === 'slidev'
  }
  return client === 'slidev' && routes.has(`${method} ${path}`)
}

export function seconds(value: unknown): string {
  return typeof value === 'number' && Number.isFinite(value) && value >= 0 ? `${value.toFixed(2)} s` : 'N/A'
}
